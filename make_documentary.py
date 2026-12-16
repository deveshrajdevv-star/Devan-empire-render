"""
Turbo 2K 60FPS Kannada Investigative Documentary Engine (GitHub Actions Optimized ~5 min render)
- Matches Google Drive Reference (1MRxoPp1Dth94E5Gd3jWwafk97pTE4f06) + Upgraded Graphics
- Investigative Mystery Cold Open with 5 Rapid Halftone Proof Flashes
- Halftone Dot-Matrix Spotlight with Live Motion Face-Tracking
- Permanent DEVAN Intact Studio 3D Compositor (zero background removal / cutouts)
"""

import argparse
import base64
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import opentimelineio as otio
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
INTACT_DIR = ASSETS / "devan_intact"
PROOFS_DIR = ASSETS / "proofs"
VO_DIR = ASSETS / "vo"
DL_DIR = ROOT / "_dl_cache"
WORK_DIR = ROOT / "_work"
OUT_DIR = ROOT / "renders"

REF_DRIVE_ID = "1MRxoPp1Dth94E5Gd3jWwafk97pTE4f06"

COLD_OPEN_VO_TEXT = {
    "H01": "ಬೆಳಗ್ಗೆ ಎದ್ದು ಯೂಟ್ಯೂಬ್ ಓಪನ್ ಮಾಡಿದ್ರೆ ಸಾಕು — ಇಡೀ ಕರ್ನಾಟಕದ ಫೀಡ್‌ನಲ್ಲಿ ಒಂದೇ ಸದ್ದು...",
    "H02": "ಒಬ್ಬ ಕ್ಯಾಮೆರಾ ಮುಂದೆ ಅಳ್ತಾವ್ನೆ, ಇನ್ನೊಬ್ಬ ಲೈವ್‌ನಲ್ಲಿ ಬೈತಾವ್ನೆ, ಮತ್ತೊಬ್ಬ ಕಾಲ್ ರೆಕಾರ್ಡ್ ಲೀಕ್ ಮಾಡ್ತಾವ್ನೆ!",
    "H03": "ಸ್ಯಾಮ್ ಸಮೀರ್, ಮಧು ಗೌಡ, ನಿಖಿಲ್ ನಿಶಾ, ಎಸ್.ಎಂ.ಆರ್, ದೂತ ಸಮೀರ್ ಎಂ.ಡಿ, ಡಾಕ್ಟರ್ ಬ್ರೋ — ಪ್ರತೀ ವಾರ ಹೊಸ ಕಾಂಟ್ರವರ್ಸಿ, ಪ್ರತೀ ದಿನ ಕಮೆಂಟ್ ವಾರ್!",
}

# Tuple: (id, start, end, visual_source, chapter_label, overlay_is_animated)
REF_SCENES = [
    ("U01_TITLE", 0.00, 3.20, "proc:red_pulse", "01 // THE 18-DAY WAR", True),
    ("U02_CRINGE_27L", 3.20, 14.80, "clip:dhootha_bogus@1.0", "02 // DOSSIER #01 (27 LAKH)", True),
    ("U03_BOGUS_42L", 14.80, 19.67, "clip:dhootha_bogus@9.0", "03 // DOSSIER #02 (42 LAKH)", True),
    ("PROOF_A_SAM", 1.35, 7.70, "halftone_box:sam_sameer_real", "HALFTONE PROOF A // SAM SAMEER ORIGINAL (-14 LUFS)", False),
    ("U04_PARADOX", 19.67, 24.50, "devan:07_curiosity_thinking->01_suspicion_stop", "04 // THE 114 CRORE PARADOX", False),
    ("U05_BAR_AUDIT", 24.50, 34.80, "proc:teal_grid", "05 // LIVE CHANNEL AUDIT", True),
    ("U06_SHRAVAN_49X", 34.80, 42.47, "proc:crimson_pulse", "06 // 49x ALGORITHM OUTLIER", True),
    ("U07_TWO_CAMPS", 42.47, 49.50, "clip:dr_bro@1.0", "07 // THE TWO CAMPS", False),
    ("U08_EIGHT_CREATORS", 49.50, 58.00, "proc:teal_grid", "08 // 8 CREATORS ONE MATRIX", False),
    ("U09_TIMELINE_18DAY", 58.00, 73.00, "proc:gold_wave", "09 // NOV 26 - DEC 13 WAVE", True),
    ("U10_THREE_QUESTIONS", 73.00, 82.50, "devan:06_shock_surprise", "10 // 3 UNASKED QUESTIONS", False),
    ("U11_Q1_MIRROR", 82.50, 90.50, "proc:blue_scan", "11 // Q1 ALGORITHM MIRROR", False),
    ("PROOF_B_MADHU", 0.30, 8.75, "halftone_box:madhu_nikhil", "HALFTONE PROOF B // NIKHIL & MADHU (-14 LUFS)", False),
    ("U12_Q2_VALUE", 90.50, 96.90, "proc:teal_grid", "12 // Q2 VALUE VS ENTERTAINMENT", False),
    ("U13_Q3_BOOK_MATH", 96.90, 106.00, "proc:gold_wave", "13 // Q3 HIDDEN MONEY LEDGER", False),
    ("U14_ZERO_BIAS", 106.00, 115.50, "devan:02_neutral_serious", "14 // JOURNALISTIC STANDARD", False),
    ("U15_KARNATAKA_MAP", 115.50, 122.20, "proc:blue_scan", "15 // KARNATAKA ECOSYSTEM MAP", True),
    ("U16_VERDICT", 122.20, 125.50, "devan:01_suspicion_stop->09_approval_thumbsup", "16 // YOUR FINAL VERDICT", False),
]

YT_FALLBACK = {
    "sam_sameer_real": ("https://www.youtube.com/watch?v=AHWZCDOvbBI", "*0:07-0:17"),
    "madhu_nikhil": ("ytsearch1:Nikhil Nisha Vlogs Madhu Gowda Emotional Prank", "*0:00-0:12"),
    "smr_controversy": ("ytsearch1:SMR Gaming Kannada live controversy", "*0:10-0:16"),
    "dhootha_bogus": ("ytsearch1:Dhootha Sameer MD Bogus Vloggers Exposed", "*0:03-0:18"),
    "dr_bro": ("ytsearch1:Dr Bro Gagan Kannada latest vlog", "*0:10-0:20"),
}


def log(msg: str) -> None:
    print(msg, flush=True)


def run_cmd(cmd: list[str], quiet: bool = True) -> None:
    kw = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL} if quiet else {}
    subprocess.run(cmd, check=True, **kw)


def probe_dur(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            text=True,
        ).strip()
    )


def ensure_procedural_backdrop(tag: str, dur: float, out_mp4: Path, w: int, h: int, fps: int) -> Path:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    pal = {
        "red_pulse": ("#09040a", "geq=r='12+10*sin(T*2+X/90)':g='5':b='10+8*cos(T+Y/90)'"),
        "crimson_pulse": ("#0a050b", "geq=r='16+12*sin(T*2.4+Y/80)':g='6':b='14'"),
        "gold_wave": ("#08080e", "geq=r='18+10*sin(T+X/110)':g='14+6*sin(T+X/110)':b='12'"),
        "blue_scan": ("#050912", "geq=r='6':g='14+8*cos(T*1.6+Y/85)':b='24+12*sin(T+X/100)'"),
    }.get(tag, ("#050a10", "geq=r='6':g='16+10*sin(T*1.8+X/95)':b='22+10*cos(T+Y/95)'"))
    run_cmd([
        "ffmpeg", "-y", "-f", "lavfi",
        "-i", f"color=c={pal[0]}:s=480x270:r={min(30, fps)}:d={dur:.3f},{pal[1]}",
        "-vf", f"scale={w}:{h}:flags=bilinear,fps={fps},vignette=PI/4.5,format=yuv420p",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "0", "-an", str(out_mp4),
    ])
    return out_mp4


def prepare_media_and_audio(dry_run: bool = False) -> tuple[Path, dict[str, Path]]:
    DL_DIR.mkdir(parents=True, exist_ok=True)
    VO_DIR.mkdir(parents=True, exist_ok=True)
    ref_mp4 = DL_DIR / "ref_video.mp4"
    ref_wav = DL_DIR / "ref_audio_48k_stereo.wav"

    if not dry_run:
        if not ref_mp4.exists():
            log("Downloading Google Drive reference video...")
            run_cmd([sys.executable, "-m", "gdown", REF_DRIVE_ID, "-O", str(ref_mp4)], quiet=False)
        if not ref_wav.exists():
            run_cmd(["ffmpeg", "-y", "-i", str(ref_mp4), "-vn", "-ar", "48000", "-ac", "2", str(ref_wav)])

    clips: dict[str, Path] = {}
    for k, (query, sec) in YT_FALLBACK.items():
        bundled = PROOFS_DIR / f"{k}.mp4"
        if bundled.exists() and bundled.stat().st_size > 10_000:
            clips[k] = bundled
            continue
        dst = DL_DIR / f"{k}.mp4"
        if not dst.exists() and not dry_run:
            try:
                log(f"Downloading fallback clip {k}...")
                subprocess.run(
                    ["yt-dlp", query, "--download-sections", sec, "-f", "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]", "--merge-output-format", "mp4", "-o", str(dst), "--no-warnings"],
                    check=True, timeout=60,
                )
            except Exception as exc:
                log(f"[warn] yt-dlp blocked for {k}: {exc}")
                run_cmd(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=#0f172a:s=960x540:r=30:d=15", "-f", "lavfi", "-i", "sine=frequency=220:sample_rate=48000:duration=15", "-c:v", "libx264", "-c:a", "aac", str(dst)])
        clips[k] = dst

    for key, text in COLD_OPEN_VO_TEXT.items():
        wav = VO_DIR / f"{key}.wav"
        if wav.exists() and wav.stat().st_size > 2000 or dry_run:
            continue
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if api_key:
            import requests
            r = requests.post(
                "https://generativelanguage.googleapis.com/v1beta/interactions",
                headers={"x-goog-api-key": api_key, "Content-Type": "application/json"},
                json={"model": "gemini-3.8-flash-tts", "input": [{"type": "user_input", "content": [{"type": "text", "text": text, "annotations": [{"type": "speech_metadata", "style": "Real human Bengaluru Kannada documentary narrator, urgent cold open"}]}]}], "response_format": {"type": "audio"}, "generation_config": {"speech_config": [{"voice": "Charon"}]}},
                timeout=45,
            )
            if r.status_code == 200:
                raw = wav.with_name(key + "_raw.wav")
                b64 = next(c["data"] for s in r.json().get("outputs", []) for c in s.get("content", []) if c.get("type") == "audio")
                raw.write_bytes(base64.b64decode(b64))
                run_cmd(["ffmpeg", "-y", "-i", str(raw), "-af", "atempo=1.10,highpass=f=75", "-ar", "48000", "-ac", "2", str(wav)])
                raw.unlink(missing_ok=True)
                continue
        mp3 = wav.with_suffix(".mp3")
        run_cmd(["edge-tts", "--voice", "kn-IN-GaganNeural", "--rate=+10%", "--text", text, "--write-media", str(mp3)])
        run_cmd(["ffmpeg", "-y", "-i", str(mp3), "-ar", "48000", "-ac", "2", str(wav)])
        mp3.unlink(missing_ok=True)

    return ref_wav, clips


def make_halftone_dots(w: int, h: int, step: int) -> np.ndarray:
    grid = np.zeros((h, w), dtype=np.float32)
    r = max(2, int(round(step * 0.34)))
    for row, y in enumerate(range(step // 2, h, step)):
        x_off = (step // 2) if (row % 2 == 1) else 0
        for x in range(step // 2 + x_off, w, step):
            cv2.circle(grid, (x, y), r, 1.0, -1, lineType=cv2.LINE_AA)
    return grid


def render_halftone_spotlight(src: Path, ss: float, ee: float, out_mp4: Path, label: str, mode: str, out_w: int, out_h: int, out_fps: int, keep_audio: bool) -> Path:
    """Halftone Dot-Matrix Spotlight + Motion Face Live Tracking rendered cleanly at 720p30 -> scaled Lanczos to 2K60."""
    rw, rh, rfps = 1280, 720, min(30, out_fps)
    tmp_trim = out_mp4.with_name(out_mp4.stem + "_trim.mp4")
    tmp_vid = out_mp4.with_name(out_mp4.stem + "_vid.mp4")
    dur = max(0.4, ee - ss)

    cmd = ["ffmpeg", "-y", "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", str(src), "-vf", f"fps={rfps}"]
    if keep_audio:
        cmd += ["-af", "loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000,aformat=channel_layouts=stereo", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k"]
    else:
        cmd += ["-an"]
    run_cmd(cmd + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16", str(tmp_trim)])

    frontal = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    profile = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
    dots = make_halftone_dots(rw, rh, 16)
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    radial = np.clip(28 - 20 * np.sqrt(((xx / rw - 0.5) ** 2) + ((yy / rh - 0.45) ** 2)), 8, 28)
    bg_base = np.zeros((rh, rw, 3), dtype=np.float32)
    bg_base[:, :, 0] = radial + 10 + dots * 24
    bg_base[:, :, 1] = radial + 4 + dots * 12
    bg_base[:, :, 2] = radial + 22 + dots * 48

    box_h = int(rh * 0.77)
    box_w = int(round(box_h * 1.6))
    x0, y0 = (rw - box_w) // 2, (rh - box_h) // 2 + 16
    mask = np.zeros((box_h, box_w), dtype=np.uint8)
    rad = max(16, box_w // 44)
    cv2.rectangle(mask, (rad, 0), (box_w - rad, box_h), 255, -1)
    cv2.rectangle(mask, (0, rad), (box_w, box_h - rad), 255, -1)
    for cxr, cyr in [(rad, rad), (box_w - rad, rad), (rad, box_h - rad), (box_w - rad, box_h - rad)]:
        cv2.circle(mask, (cxr, cyr), rad, 255, -1)
    mask3 = mask[:, :, None].astype(np.float32) / 255.0
    byy, bxx = np.mgrid[0:box_h, 0:box_w].astype(np.float32)

    cap = cv2.VideoCapture(str(tmp_trim))
    writer = cv2.VideoWriter(str(tmp_vid), cv2.VideoWriter_fourcc(*"mp4v"), rfps, (rw, rh))
    scx, scy, sr = 0.50, 0.42, 0.22
    fi = 0

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        fh, fw = frame.shape[:2]
        if fi % 2 == 0:
            small = cv2.cvtColor(cv2.resize(frame, (480, max(240, int(480 * fh / fw)))), cv2.COLOR_BGR2GRAY)
            sh, sw = small.shape[:2]
            faces = frontal.detectMultiScale(small, 1.15, 4, minSize=(24, 24))
            if len(faces) == 0:
                faces = profile.detectMultiScale(small, 1.15, 4, minSize=(24, 24))
            if len(faces) > 0:
                top = sorted(faces, key=lambda b: b[2] * b[3], reverse=True)[:2]
                scx = 0.82 * scx + 0.18 * float(np.mean([bx + bw * 0.50 for (bx, _, bw, _) in top])) / sw
                scy = 0.82 * scy + 0.18 * float(np.mean([by + bh * 0.46 for (_, by, _, bh) in top])) / sh
                sr = 0.85 * sr + 0.15 * max(0.15, min(0.42, float(np.max([max(bw, bh) * 0.72 for (_, _, bw, bh) in top])) / max(sw, sh)))

        if mode == "fullscreen_spotlight":
            scaled = cv2.resize(frame, (rw, rh), interpolation=cv2.INTER_LINEAR).astype(np.float32)
            fxp, fyp = scx * rw, scy * rh
            spr = max(rh * 0.24, sr * rw * 1.15)
            alpha = np.clip(1.0 - (np.sqrt((xx - fxp) ** 2 + (yy - fyp) ** 2) - spr * 0.65) / (spr * 0.95), 0.18, 1.0)[:, :, None]
            gb = cv2.cvtColor(cv2.cvtColor(scaled.astype(np.uint8), cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR).astype(np.float32)
            ht = gb * (0.30 + 0.45 * dots[:, :, None]) + np.array([12, 8, 36], dtype=np.float32) * dots[:, :, None]
            canvas = np.clip(scaled * alpha + ht * (1.0 - alpha), 0, 255).astype(np.uint8)
            cv2.circle(canvas, (int(round(fxp)), int(round(fyp))), int(round(spr * 0.72)), (92, 198, 255), 3, cv2.LINE_AA)
            cv2.putText(canvas, label, (48, 56), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 224, 130), 2, cv2.LINE_AA)
        else:
            cw = fh * 1.6 if (fw / fh >= 1.6) else fw
            ch = fh if (fw / fh >= 1.6) else fw / 1.6
            cw, ch = int(round(cw)), int(round(ch))
            sx = max(0, min(fw - cw, int(round(scx * fw)) - cw // 2))
            sy = max(0, min(fh - ch, int(round(scy * fh)) - ch // 2))
            res = cv2.resize(frame[sy:sy + ch, sx:sx + cw], (box_w, box_h), interpolation=cv2.INTER_LINEAR).astype(np.float32)
            bfx, bfy = (scx * fw - sx) / cw * box_w, (scy * fh - sy) / ch * box_h
            spr = max(box_h * 0.34, sr * box_w * 0.95)
            gain = np.clip(1.06 - 0.32 * np.clip((np.sqrt((bxx - bfx) ** 2 + (byy - bfy) ** 2) - spr * 0.65) / spr, 0.0, 1.0), 0.74, 1.06)[:, :, None]
            cf = bg_base.copy()
            cf[:, :, 2] += dots * 18.0 * (1.0 + 0.14 * math.sin(2.0 * math.pi * (fi / rfps) * 1.4))
            canvas = np.clip(cf, 0, 255).astype(np.uint8)
            cv2.rectangle(canvas, (x0 - 4, y0 - 4), (x0 + box_w + 4, y0 + box_h + 4), (95, 78, 255), 3, cv2.LINE_AA)
            canvas[y0:y0 + box_h, x0:x0 + box_w] = (res * gain * mask3 + canvas[y0:y0 + box_h, x0:x0 + box_w].astype(np.float32) * (1.0 - mask3)).astype(np.uint8)
            rx, ry, rr = x0 + int(round(bfx)), y0 + int(round(bfy)), int(round(spr * 0.56))
            bl = max(14, int(round(rr * 0.32)))
            for px, py, dx, dy in [(-1, -1, 1, 1), (1, -1, -1, 1), (-1, 1, 1, -1), (1, 1, -1, -1)]:
                vx, vy = rx + px * rr, ry + py * rr
                cv2.line(canvas, (vx, vy), (vx + dx * bl, vy), (110, 225, 255), 2, cv2.LINE_AA)
                cv2.line(canvas, (vx, vy), (vx, vy + dy * bl), (110, 225, 255), 2, cv2.LINE_AA)
            cv2.rectangle(canvas, (x0, max(14, y0 - 48)), (x0 + box_w, y0 - 8), (15, 19, 30), -1)
            cv2.putText(canvas, label, (x0 + 22, y0 - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.56, (242, 246, 255), 2, cv2.LINE_AA)

        writer.write(canvas)
        fi += 1

    cap.release()
    writer.release()
    vf_scale = f"scale={out_w}:{out_h}:flags=lanczos,fps={out_fps},format=yuv420p"
    if keep_audio:
        run_cmd(["ffmpeg", "-y", "-i", str(tmp_vid), "-i", str(tmp_trim), "-map", "0:v:0", "-map", "1:a:0", "-vf", vf_scale, "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "0", "-c:a", "copy", "-shortest", str(out_mp4)])
    else:
        run_cmd(["ffmpeg", "-y", "-i", str(tmp_vid), "-vf", vf_scale, "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "0", "-an", str(out_mp4)])
    tmp_trim.unlink(missing_ok=True)
    tmp_vid.unlink(missing_ok=True)
    return out_mp4


def render_intact_devan_3d(emotion_key: str, dur: float, out_mp4: Path, out_w: int, out_h: int, out_fps: int, zoom=(1.02, 1.08), pan=(-8.0, 8.0)) -> Path:
    """Non-destructive 3D depth camera warp computed at 1080p for speed and scaled Lanczos to 2K60."""
    img = cv2.imread(str(INTACT_DIR / f"{emotion_key}.png"))
    assert img is not None, f"Missing locked intact DEVAN frame: {emotion_key}.png"
    rw, rh, rfps = min(1920, out_w), min(1080, out_h), min(30, out_fps)
    base = cv2.resize(img, (rw, rh), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    soft = cv2.GaussianBlur(base, (0, 0), sigmaX=max(1.2, rw / 640.0))
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    focus = np.clip(0.55 + 0.45 * np.exp(-0.5 * (((xx / rw - 0.5) / 0.28) ** 2 + ((yy / rh - 0.52) / 0.44) ** 2) ** 1.8), 0.55, 1.0)[:, :, None]
    layered = base * focus + soft * (1.0 - focus)

    tmp = out_mp4.with_name(out_mp4.stem + "_3d.mp4")
    n = max(2, int(round(dur * rfps)))
    writer = cv2.VideoWriter(str(tmp), cv2.VideoWriter_fourcc(*"mp4v"), rfps, (rw, rh))
    src_quad = np.float32([[0, 0], [rw, 0], [rw, rh], [0, rh]])
    for i in range(n):
        ep = 0.5 - 0.5 * math.cos(math.pi * i / max(1, n - 1))
        sc = zoom[0] + (zoom[1] - zoom[0]) * ep
        px = (pan[0] + (pan[1] - pan[0]) * ep) * (rw / 1280.0)
        ix, iy = (1.0 - 1.0 / sc) * rw * 0.5, (1.0 - 1.0 / sc) * rh * 0.44
        sh = max(-ix * 0.85, min(ix * 0.85, -px / sc))
        dst = np.float32([[ix + sh, iy], [rw - ix + sh, iy], [rw - ix + sh, rh - (1.0 - 1.0 / sc) * rh * 0.12], [ix + sh, rh - (1.0 - 1.0 / sc) * rh * 0.12]])
        M = cv2.getPerspectiveTransform(dst, src_quad)
        writer.write(np.clip(cv2.warpPerspective(layered, M, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101), 0, 255).astype(np.uint8))
    writer.release()
    run_cmd(["ffmpeg", "-y", "-i", str(tmp), "-vf", f"scale={out_w}:{out_h}:flags=lanczos,fps={out_fps},eq=contrast=1.05:saturation=1.06,vignette=PI/5.2,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "0", "-an", str(out_mp4)])
    tmp.unlink(missing_ok=True)
    return out_mp4


def overlay_html(w: int, chapter: str, css: str, html: str, js: str) -> str:
    sf = w / 1280.0
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0;}}
html,body{{width:1280px;height:720px;overflow:hidden;background:transparent;font-family:'Anek Kannada','Noto Sans Kannada','Inter',sans-serif;color:#f8fafc;transform:scale({sf:.6f});transform-origin:top left;}}
.mono{{font-family:'JetBrains Mono',monospace;}}
.pill{{position:absolute;left:40px;top:26px;display:flex;align-items:center;gap:8px;padding:7px 14px;border-radius:999px;background:rgba(10,14,24,0.88);border:1px solid rgba(251,191,36,0.45);font-size:12px;letter-spacing:1.3px;color:#fde68a;}}
.pill .dot{{width:8px;height:8px;border-radius:50%;background:#ef4444;}}
{css}</style></head><body><div class="pill mono"><span class="dot"></span>{chapter}</div>{html}<script>
function clamp(v,a,b){{return Math.max(a,Math.min(b,v));}}
function easeOut(x){{return 1-Math.pow(1-x,3);}}
function easeBack(x){{const c=1.7,k=c+1;return 1+k*Math.pow(x-1,3)+c*Math.pow(x-1,2);}}
{js}</script></body></html>"""


def build_overlay_map(w: int) -> dict[str, str]:
    return {
        "CO_01": overlay_html(w, "COLD OPEN // FEED AUDIT", ".lt{position:absolute;left:40px;bottom:26px;background:rgba(10,14,24,0.92);border-left:5px solid #fbbf24;border-radius:12px;padding:12px 22px;opacity:0;}", '<div class="lt" id="lt"><div class="mono" style="font-size:11px;color:#fde68a;">INVESTIGATIVE ANCHOR</div><div style="font-size:25px;font-weight:800;">ದೇವನ್ (NAME IS DEVAN)</div></div>', "window.setTime=(t)=>{document.getElementById('lt').style.opacity=easeOut(clamp((t-3.6)/0.3,0,1));};"),
        "CO_02": overlay_html(w, "COLD OPEN // LIVE PROOF FLASHES", ".b{position:absolute;right:40px;bottom:34px;background:rgba(12,16,28,0.92);border-left:5px solid #ef4444;border-radius:10px;padding:10px 18px;opacity:0;}", '<div class="b" id="b0"><div style="font-size:20px;font-weight:800;">VIRAL CONTROVERSY LOOP</div></div>', "window.setTime=(t)=>{document.getElementById('b0').style.opacity=clamp((t-0.3)/0.3,0,1)*(1-clamp((t-4.5)/0.3,0,1));};"),
        "CO_03": overlay_html(w, "COLD OPEN // INVESTIGATION BEGINS", ".c{position:absolute;left:36px;bottom:32px;background:rgba(12,16,28,0.92);border-left:5px solid #fbbf24;border-radius:12px;padding:14px 18px;opacity:0;}", '<div class="c" id="c"><div style="font-size:22px;font-weight:800;">ಪ್ರತೀ ವಾರ ಹೊಸ ಜಗಳ — ಪ್ರತೀ ದಿನ ಕಮೆಂಟ್ ವಾರ್!</div></div>', "window.setTime=(t)=>{document.getElementById('c').style.opacity=easeOut(clamp((t-0.2)/0.3,0,1));};"),
        "U01_TITLE": overlay_html(w, "01 // THE 18-DAY WAR", ".c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;perspective:1200px;background:radial-gradient(circle,rgba(35,8,12,0.5),rgba(4,6,10,0.85));}", '<div class="c"><div class="mono" style="font-size:15px;letter-spacing:4px;color:#fca5a5;">18 DAYS. 13,000,000+ VIEWS. ONE WORD.</div><div id="t" style="font-size:94px;font-weight:900;color:#ff3b30;">ಕ್ರಿಂಜ್!</div><div class="mono" style="font-size:26px;font-weight:800;letter-spacing:5px;color:#fbbf24;">THE 18-DAY WAR</div></div>', "window.setTime=(t)=>{const p=easeBack(clamp(t/0.45,0,1));document.getElementById('t').style.transform=`scale(${0.75+0.25*p})`;};"),
        "U02_CRINGE_27L": overlay_html(w, "02 // DOSSIER #01 (27 LAKH)", ".w{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(6,8,14,0.68);}.card{width:920px;background:#f8fafc;color:#0f172a;border-radius:18px;padding:38px 44px;border-top:8px solid #ef4444;}", '<div class="w"><div class="card"><div class="mono" style="font-size:13px;color:#475569;">YOUTUBE EVIDENCE DOSSIER // #01 • DHOOTHA SAMEER MD</div><div style="font-size:38px;font-weight:900;margin-top:12px;">"STOP THIS NONSENSE | Cringe"</div><div style="display:flex;gap:36px;margin-top:20px;align-items:center;"><div id="n" class="mono" style="font-size:70px;font-weight:900;color:#dc2626;">0 LAKH</div><div style="font-size:24px;font-weight:700;line-height:1.6;">ಕನ್ನಡ YouTube ವ್ಲಾಗ್ಸ್ ವಿರುದ್ಧ 27 ಲಕ್ಷಕ್ಕೂ ಹೆಚ್ಚು ಜನ ನೋಡಿದ ವಿಡಿಯೋ.</div></div></div></div>', "window.setTime=(t)=>{document.getElementById('n').innerText=`${Math.round(easeOut(clamp((t-0.5)/2.4,0,1))*27)} LAKH`;};"),
        "U03_BOGUS_42L": overlay_html(w, "03 // DOSSIER #02 (42 LAKH)", ".w{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(6,8,14,0.7);}.card{width:920px;background:#fefce8;color:#0f172a;border-radius:18px;padding:38px 44px;border-top:8px solid #f59e0b;}", '<div class="w"><div class="card"><div class="mono" style="font-size:13px;color:#78350f;">YOUTUBE EVIDENCE DOSSIER // #02</div><div style="font-size:38px;font-weight:900;margin-top:12px;">"ಬೋಗಸ್ Vloggers Exposed"</div><div style="display:flex;gap:36px;margin-top:20px;align-items:center;"><div id="n" class="mono" style="font-size:70px;font-weight:900;color:#b91c1c;">0 LAKH</div><div style="font-size:22px;font-weight:800;color:#b91c1c;">27L + 42L = 69 LAKH VIEWS</div></div></div></div>', "window.setTime=(t)=>{document.getElementById('n').innerText=`${Math.round(easeOut(clamp((t-0.3)/1.8,0,1))*42)} LAKH`;};"),
        "U04_PARADOX": overlay_html(w, "04 // THE 114 CRORE PARADOX", ".l{position:absolute;left:36px;top:92px;width:310px;background:rgba(12,16,28,0.93);border-left:5px solid #fbbf24;border-radius:14px;padding:18px;}.r{position:absolute;right:36px;top:92px;width:310px;background:rgba(12,16,28,0.93);border-right:5px solid #ef4444;border-radius:14px;padding:18px;text-align:right;}.b{position:absolute;left:40px;right:40px;bottom:24px;text-align:center;font-size:28px;font-weight:900;color:#fbbf24;background:rgba(6,9,16,0.82);padding:8px;border-radius:10px;}", '<div class="l"><div class="mono" style="font-size:11px;color:#fde68a;">EXPOSÉ WAVE</div><div style="font-size:36px;font-weight:900;">69 LAKH</div></div><div class="r"><div class="mono" style="font-size:11px;color:#fca5a5;">VLOGGER REALITY</div><div style="font-size:36px;font-weight:900;color:#ff6b57;">114 CRORE</div></div><div class="b">ವಿರೋಧಾಭಾಸ // THE 114 CRORE PARADOX</div>', "window.setTime=()=>{};"),
        "U05_BAR_AUDIT": overlay_html(w, "05 // LIVE CHANNEL AUDIT", ".w{position:absolute;inset:82px 56px 50px 56px;background:rgba(6,9,16,0.74);border-radius:18px;padding:28px;display:flex;flex-direction:column;gap:18px;}.tr{height:16px;background:rgba(255,255,255,0.08);border-radius:999px;overflow:hidden;margin-top:8px;}.fl{height:100%;}", '<div class="w"><h1>"ಕ್ರಿಂಜ್" ಅಂತ ಬೈದ ಚಾನೆಲ್‌ಗಳ ಅಸಲಿ ನಂಬರ್ಸ್:</h1><div><div style="display:flex;justify-content:space-between;font-size:24px;font-weight:800;"><span>SAM SAMEER</span><span id="v0" class="mono" style="color:#ff5252;">114 CRORE</span></div><div class="tr"><div class="fl" id="b0" style="background:#ef4444;"></div></div></div><div><div style="display:flex;justify-content:space-between;font-size:24px;font-weight:800;"><span>NIKHIL NISHA</span><span id="v1" class="mono" style="color:#fbbf24;">11.9 LAKH</span></div><div class="tr"><div class="fl" id="b1" style="background:#fbbf24;"></div></div></div><div><div style="display:flex;justify-content:space-between;font-size:24px;font-weight:800;"><span>MADHU GOWDA</span><span id="v2" class="mono" style="color:#38bdf8;">10.4 LAKH</span></div><div class="tr"><div class="fl" id="b2" style="background:#38bdf8;"></div></div></div></div>', "window.setTime=(t)=>{const p0=easeOut(clamp((t-0.3)/2,0,1)),p1=easeOut(clamp((t-2.5)/1.8,0,1)),p2=easeOut(clamp((t-4.3)/1.8,0,1));document.getElementById('b0').style.width=`${p0*95}%`;document.getElementById('v0').innerText=`${Math.round(p0*114)} CRORE VIEWS`;document.getElementById('b1').style.width=`${p1*68}%`;document.getElementById('v1').innerText=`${(p1*11.9).toFixed(1)} LAKH SUBS`;document.getElementById('b2').style.width=`${p2*59}%`;document.getElementById('v2').innerText=`${(p2*10.4).toFixed(1)} LAKH SUBS`;};"),
        "U06_SHRAVAN_49X": overlay_html(w, "06 // 49x ALGORITHM OUTLIER", ".bx{position:absolute;left:70px;right:70px;top:110px;bottom:70px;background:rgba(12,17,30,0.92);border:1.5px solid #ef4444;border-radius:20px;padding:34px 44px;display:flex;flex-direction:column;justify-content:space-between;}", '<div class="bx"><h2 style="font-size:32px;font-weight:900;">SHRAVAN BRO // 2.96L Subs &rarr; <span id="cr" style="color:#fbbf24;">1.44 CRORE</span> (49x Velocity)</h2><svg viewBox="0 0 1000 130" style="width:100%;height:140px;"><path id="p" d="M10,115 C300,110 600,90 990,15" fill="none" stroke="#34d399" stroke-width="6" stroke-dasharray="1100"/></svg></div>', "window.setTime=(t)=>{const p=easeOut(clamp((t-0.4)/2.2,0,1));document.getElementById('cr').innerText=`${(p*1.44).toFixed(2)} CRORE`;document.getElementById('p').style.strokeDashoffset=1100*(1-p);};"),
        "U07_TWO_CAMPS": overlay_html(w, "07 // THE TWO CAMPS", ".g{position:absolute;inset:92px 56px 56px 56px;display:grid;grid-template-columns:1fr 1fr;gap:28px;background:rgba(6,9,16,0.65);}.c{background:rgba(15,23,42,0.93);border:1.5px solid #38bdf8;border-radius:18px;padding:28px;}", '<div class="g"><div class="c"><h2>ಮೌಲ್ಯ &amp; ವಿಶ್ಲೇಷಣೆ</h2><p style="margin-top:16px;font-size:22px;">Dr. Bro (3.14M) • Dhootha (1.33M)</p></div><div class="c" style="border-color:#f43f5e;"><h2>ಡೈಲಿ ಎಂಟರ್‌ಟೈನ್‌ಮೆಂಟ್</h2><p style="margin-top:16px;font-size:22px;">Sam • Shravan • Madhu • Nikhil Nisha • Nikhil Ravindra • Varun</p></div></div>', "window.setTime=()=>{};"),
        "U08_EIGHT_CREATORS": overlay_html(w, "08 // 8 CREATORS ONE MATRIX", ".g{position:absolute;inset:88px 56px 48px 56px;display:grid;grid-template-columns:repeat(3,1fr);gap:16px;background:rgba(6,9,16,0.68);}.c{background:rgba(15,23,42,0.92);border:1.5px solid rgba(255,255,255,0.16);border-radius:14px;padding:18px;font-size:22px;font-weight:800;display:flex;align-items:center;justify-content:center;text-align:center;}", '<div class="g"><div class="c">Dr. Bro (3.14M)</div><div class="c">Dhootha (1.33M)</div><div class="c">Sam Sameer (114Cr)</div><div class="c">Shravan (14.4M/30d)</div><div class="c" style="border-color:#ef4444;background:rgba(127,29,29,0.92);font-size:28px;">8 CREATORS<br/>1 ALGORITHM</div><div class="c">Madhu Gowda (1.04M)</div><div class="c">Nikhil Nisha (1.19M)</div><div class="c">Nikhil Ravindra</div><div class="c">Varun Aradhya</div></div>', "window.setTime=()=>{};"),
        "U09_TIMELINE_18DAY": overlay_html(w, "09 // NOV 26 - DEC 13 WAVE", ".w{position:absolute;inset:92px 60px 60px 60px;background:rgba(10,14,24,0.88);border-radius:20px;padding:42px;display:flex;flex-direction:column;justify-content:space-between;}.fl{height:6px;background:linear-gradient(90deg,#fbbf24,#ef4444);width:0%;}", '<div class="w"><div id="t" class="mono" style="font-size:74px;font-weight:900;text-align:center;">0.00 CRORE+ VIEWS</div><div style="font-size:24px;text-align:center;color:#fde68a;">Nov 26 – Dec 13, 2026 • ಕೇವಲ 18 ದಿನಗಳಲ್ಲಿ 6 ವಿಡಿಯೋಗಳು</div><div style="background:rgba(255,255,255,0.12);border-radius:999px;overflow:hidden;"><div class="fl" id="f"></div></div></div>', "window.setTime=(t)=>{const p=easeOut(clamp((t-0.4)/7.0,0,1));document.getElementById('t').innerText=`${(p*1.30).toFixed(2)} CRORE+ VIEWS`;document.getElementById('f').style.width=`${p*100}%`;};"),
        "U10_THREE_QUESTIONS": overlay_html(w, "10 // 3 UNASKED QUESTIONS", ".rc{position:absolute;right:36px;top:92px;width:350px;background:rgba(12,16,28,0.93);border-right:6px solid #ef4444;border-radius:16px;padding:24px;text-align:right;}", '<div class="rc"><div class="mono" style="font-size:84px;font-weight:900;color:#ef4444;line-height:0.9;">?</div><div style="font-size:28px;font-weight:900;margin-top:10px;">ಯಾರೂ ಕೇಳದ <span style="color:#fbbf24;">3 ನಿಜವಾದ</span> ಪ್ರಶ್ನೆಗಳು</div></div>', "window.setTime=()=>{};"),
        "U11_Q1_MIRROR": overlay_html(w, "11 // Q1 ALGORITHM MIRROR", ".c{position:absolute;left:130px;right:130px;top:170px;background:rgba(12,17,30,0.94);border:1.5px solid #38bdf8;border-radius:20px;padding:38px 46px;}", '<div class="c"><div class="mono" style="font-size:13px;color:#7dd3fc;">QUESTION 01</div><h1 style="font-size:38px;font-weight:900;margin-top:12px;">ನಿಜವಾಗಿಯೂ \'ಕ್ರಿಂಜ್\' ಅಂದರೆ ಏನು?</h1><p style="font-size:24px;color:#cbd5e1;margin-top:16px;">ವ್ಲಾಗರ್ಸ್ ಮಾಡುತ್ತಿರುವ ತಪ್ಪಾ, ಅಥವಾ ನಮ್ಮ ಕ್ಲಿಕ್‌ಗಳಿಂದ ನಡೆಯುತ್ತಿರುವ ಆಲ್ಗೋರಿದಂ ಬ್ಯುಸಿನೆಸ್ಸಾ?</p></div>', "window.setTime=()=>{};"),
        "U12_Q2_VALUE": overlay_html(w, "12 // Q2 VALUE VS ENTERTAINMENT", ".g{position:absolute;inset:100px 64px 64px 64px;display:grid;grid-template-columns:1fr 1fr;gap:24px;}.c{background:rgba(15,23,42,0.94);border-radius:18px;padding:28px;border:1.5px solid #10b981;}", '<div class="g"><div class="c"><h3 style="font-size:26px;color:#34d399;">INFORMATIVE VIDEOS</h3><p style="margin-top:14px;font-size:21px;">ಜ್ಞಾನ, ಜಾಗೃತಿ &amp; ದೀರ್ಘ ಕಾಲದ ಮೌಲ್ಯ</p></div><div class="c" style="border-color:#f43f5e;"><h3 style="font-size:26px;color:#fda4af;">DAILY VLOGS</h3><p style="margin-top:14px;font-size:21px;">ಮನರಂಜನೆ vs ಫೇಕ್ ಲಕ್ಸುರಿ ಒತ್ತಡ</p></div></div>', "window.setTime=()=>{};"),
        "U13_Q3_BOOK_MATH": overlay_html(w, "13 // Q3 HIDDEN MONEY LEDGER", ".w{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(6,8,15,0.75);}.bk{width:920px;height:460px;display:grid;grid-template-columns:1fr 1fr;border-radius:16px;overflow:hidden;}.pg{background:#fefce8;color:#0f172a;padding:36px;display:flex;flex-direction:column;justify-content:center;}", '<div class="w"><div class="bk"><div class="pg" style="border-right:4px solid #cbd5e1;"><h2 style="font-size:32px;font-weight:900;">"ವೀವ್ಸ್ ಗೋಸ್ಕರ ತಾನೇ...?"<br/>ಮುಚ್ಚಿಟ್ಟ ದುಡ್ಡಿನ ಸತ್ಯ</h2></div><div class="pg"><div class="mono" style="font-size:12px;color:#dc2626;">15 LAKH VIEWS =</div><div class="mono" style="font-size:66px;font-weight:900;color:#dc2626;">$615</div><div style="font-size:18px;">(~₹51,000 AdSense) vs ₹6L–₹10L Sponsor</div></div></div></div>', "window.setTime=()=>{};"),
        "U14_ZERO_BIAS": overlay_html(w, "14 // JOURNALISTIC STANDARD", ".rc{position:absolute;right:36px;top:92px;width:360px;background:rgba(12,17,30,0.94);border-right:5px solid #38bdf8;border-radius:16px;padding:22px;}", '<div class="rc"><div style="font-size:24px;font-weight:900;color:#fbbf24;">ZERO BIAS • ONLY FACTS</div><div class="mono" style="margin-top:12px;font-size:15px;">✓ 45 VIDEOS DATA<br/>✓ OFFICIAL TRANSCRIPTS<br/>✓ ADSENSE &amp; RPM MATH<br/>✓ BOTH SIDES REPRESENTED</div></div>', "window.setTime=()=>{};"),
        "U15_KARNATAKA_MAP": overlay_html(w, "15 // KARNATAKA ECOSYSTEM MAP", ".b{position:absolute;left:110px;right:110px;top:140px;bottom:60px;background:rgba(10,16,30,0.92);border:1.5px solid #38bdf8;border-radius:20px;transform:perspective(1100px) rotateX(15deg);padding:24px;}", '<div class="b"><svg viewBox="0 0 1040 440" style="width:100%;height:100%;"><polygon points="180,160 520,100 840,140 880,260 540,360 210,300" fill="rgba(16,185,129,0.1)" stroke="#38bdf8" stroke-width="2"/><circle cx="520" cy="240" r="18" fill="#fbbf24"/><text x="520" y="284" fill="#fde68a" text-anchor="middle" font-size="18" font-weight="800">BENGALURU ECOSYSTEM HUB</text><line id="l0" x1="520" y1="240" x2="230" y2="170" stroke="#38bdf8" stroke-width="3" stroke-dasharray="10 6"/><line id="l1" x1="520" y1="240" x2="810" y2="170" stroke="#f43f5e" stroke-width="3" stroke-dasharray="10 6"/></svg></div>', "window.setTime=(t)=>{document.getElementById('l0').style.strokeDashoffset=-t*65;document.getElementById('l1').style.strokeDashoffset=-t*65;};"),
        "U16_VERDICT": overlay_html(w, "16 // YOUR FINAL VERDICT", ".lt{position:absolute;left:46px;right:46px;bottom:24px;background:rgba(8,12,20,0.92);border-top:4px solid #fbbf24;border-radius:14px;padding:14px 28px;display:flex;justify-content:space-between;align-items:center;}", '<div class="lt"><div style="font-size:28px;font-weight:900;">ರಿಮೋಟ್ ಇರೋದು ನಿಮ್ಮ ಕೈಯಲ್ಲಿ!</div><div class="mono" style="font-size:18px;font-weight:800;color:#34d399;">ದೇವನ್ (NAME IS DEVAN)</div></div>', "window.setTime=()=>{};"),
    }


def render_overlay_asset(page, name: str, html: str, dur: float, out_w: int, out_h: int, animated: bool) -> tuple[Path, bool]:
    """Static overlays take 1 PNG screenshot (~0.2s); animated overlays capture 720p@24fps (~10x faster than 2K60)."""
    if not animated:
        png_path = WORK_DIR / f"ov_{name}.png"
        page.set_viewport_size({"width": out_w, "height": out_h})
        page.set_content(html, wait_until="load")
        page.evaluate("window.setTime && window.setTime(1.0)")
        page.screenshot(path=str(png_path), omit_background=True)
        return png_path, True

    ow, oh, ofps = min(1280, out_w), min(720, out_h), 24
    # Re-render HTML scaled cleanly to 720p viewport
    html_720 = html.replace(f"transform:scale({out_w/1280.0:.6f})", f"transform:scale({ow/1280.0:.6f})")
    out_mov = WORK_DIR / f"ov_{name}.mov"
    fdir = WORK_DIR / f"_f_{name}"
    if fdir.exists():
        shutil.rmtree(fdir)
    fdir.mkdir(parents=True)
    page.set_viewport_size({"width": ow, "height": oh})
    page.set_content(html_720, wait_until="load")
    n = max(2, int(round(dur * ofps)))
    for i in range(n):
        page.evaluate(f"window.setTime && window.setTime({i / ofps:.4f})")
        page.screenshot(path=str(fdir / f"f_{i:05d}.png"), omit_background=True)
    run_cmd(["ffmpeg", "-y", "-framerate", str(ofps), "-i", str(fdir / "f_%05d.png"), "-c:v", "png", "-pix_fmt", "rgba", str(out_mov)])
    shutil.rmtree(fdir, ignore_errors=True)
    return out_mov, False


def overlay_compositing(base_mp4: Path, ov_path: Path, is_png: bool, out_mp4: Path, w: int, h: int) -> Path:
    in_flags = ["-loop", "1", "-i", str(ov_path)] if is_png else ["-i", str(ov_path)]
    fc = f"[0:v]scale={w}:{h},format=yuv420p[b];[1:v]scale={w}:{h}:flags=lanczos,format=rgba[o];[b][o]overlay=0:0:shortest=1,format=yuv420p[v]"
    run_cmd(["ffmpeg", "-y", "-i", str(base_mp4), *in_flags, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "0", "-an", str(out_mp4)])
    return out_mp4


def xfade_join(parts: list[Path], xfade_dur: float, out_mp4: Path, fps: int, preset: str = "veryfast") -> Path:
    durs = [probe_dur(p) for p in parts]
    ins: list[str] = []
    for p in parts:
        ins += ["-i", str(p)]
    fc: list[str] = []
    cum, prev = durs[0], "[0:v]"
    pool = ["smoothleft", "wipeleft", "radial", "slideleft"]
    for i in range(1, len(parts)):
        off = max(0.05, cum - xfade_dur)
        tag = "[v]" if i == len(parts) - 1 else f"[x{i}]"
        fmt = ",format=yuv420p" if i == len(parts) - 1 else ""
        fc.append(f"{prev}[{i}:v]xfade=transition={pool[(i-1)%len(pool)]}:duration={xfade_dur:.3f}:offset={off:.3f}{fmt}{tag}")
        cum = off + durs[i]
        prev = tag
    run_cmd(["ffmpeg", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-r", str(fps), "-c:v", "libx264", "-preset", preset, "-crf", "16", "-threads", "0", str(out_mp4)])
    return out_mp4


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--width", type=int, default=2560)
    parser.add_argument("--height", type=int, default=1440)
    parser.add_argument("--fps", type=int, default=60)
    args = parser.parse_args()

    assert len(list(INTACT_DIR.glob("*.png"))) == 9, "Locked 9 DEVAN intact studio PNGs missing!"
    c1 = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    c2 = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
    assert not c1.empty() and not c2.empty(), "OpenCV face cascades missing!"

    ov_htmls = build_overlay_map(args.width)
    if args.dry_run:
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            pg = br.new_page(viewport={"width": args.width, "height": args.height})
            for h_str in ov_htmls.values():
                pg.set_content(h_str, wait_until="load")
                pg.evaluate("window.setTime && window.setTime(1.0)")
            br.close()
        _, clips = prepare_media_and_audio(dry_run=True)
        bundled_cnt = sum(1 for p in clips.values() if p.exists())
        log(f"DRY_RUN_OK: 9_DEVAN_INTACT=True, BUNDLED_PROOFS={bundled_cnt}/5, OVERLAYS={len(ov_htmls)}, TARGET={args.width}x{args.height}@{args.fps}")
        return

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w, h, fps = args.width, args.height, args.fps
    ref_wav, clips = prepare_media_and_audio(dry_run=False)

    timeline: list[dict] = []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)

        co_specs = [
            ("CO_01", [("proc", "blue_scan", 1.80, ""), ("hf", "madhu_nikhil", 1.80, "FLASH 01 // MADHU-NIKHIL"), ("devan", "07_curiosity_thinking", None, "")]),
            ("CO_02", [("hf", "madhu_nikhil", 1.70, "FLASH 02 // CRYING PRANK"), ("hf", "smr_controversy", 1.70, "FLASH 03 // SMR LIVE WAR"), ("hf", "sam_sameer_real", 1.45, "FLASH 04 // SAM SAMEER REPLY"), ("devan", "05_frustration_facepalm", None, "")]),
            ("CO_03", [("hf", "dhootha_bogus", 2.00, "FLASH 05 // @DHOOTHA 4.5M"), ("proc", "crimson_pulse", 2.40, ""), ("devan", "08_concern_nervous", None, "")]),
        ]
        for idx_c, (cid, beats) in enumerate(co_specs, 1):
            log(f"[ColdOpen {idx_c}/3] Rendering {cid} ({w}x{h}@{fps}fps)...")
            vo_wav = VO_DIR / f"{cid.replace('CO_0', 'H0')}.wav"
            tot = probe_dur(vo_wav) + 0.40
            fixed = sum(b[2] for b in beats if b[2] is not None)
            rem = max(1.4, tot - fixed + (len(beats) - 1) * 0.16)
            sub_parts = []
            for bi, (bt, bsrc, bdur, blbl) in enumerate(beats):
                bd = rem if bdur is None else float(bdur)
                sp = WORK_DIR / f"_{cid}_{bi}.mp4"
                if bt == "proc":
                    ensure_procedural_backdrop(bsrc, bd, sp, w, h, fps)
                elif bt == "hf":
                    off_s = 2.5 if bsrc == "sam_sameer_real" else 0.5
                    render_halftone_spotlight(clips[bsrc], off_s, off_s + bd, sp, blbl, "fullscreen_spotlight", w, h, fps, keep_audio=False)
                else:
                    render_intact_devan_3d(bsrc, bd, sp, w, h, fps)
                sub_parts.append(sp)
            base_c = xfade_join(sub_parts, 0.16, WORK_DIR / f"_{cid}_b.mp4", fps)
            ov, is_png = render_overlay_asset(pg, cid, ov_htmls[cid], probe_dur(base_c), w, h, True)
            sc_out = overlay_compositing(base_c, ov, is_png, WORK_DIR / f"{cid}.mp4", w, h)
            for p in sub_parts + [base_c, ov]:
                p.unlink(missing_ok=True)
            timeline.append({"id": cid, "video": sc_out, "wav": vo_wav, "proof": False, "dur": probe_dur(sc_out)})

        for idx_s, (sid, rs, re_t, vb, _chap, anim) in enumerate(REF_SCENES, 1):
            log(f"[Scene {idx_s}/{len(REF_SCENES)}] Rendering {sid} (anim={anim})...")
            sc_out = WORK_DIR / f"{sid}.mp4"
            if vb.startswith("halftone_box:"):
                cname = vb.split(":", 1)[1]
                render_halftone_spotlight(clips[cname], rs, re_t, sc_out, _chap, "box", w, h, fps, keep_audio=True)
                timeline.append({"id": sid, "video": sc_out, "wav": None, "proof": True, "dur": probe_dur(sc_out)})
                continue

            dur = (re_t - rs) + (1.6 if sid == "U16_VERDICT" else 0.0)
            aud_wav = WORK_DIR / f"_{sid}_a.wav"
            run_cmd(["ffmpeg", "-y", "-ss", f"{rs:.3f}", "-t", f"{re_t - rs:.3f}", "-i", str(ref_wav), "-ar", "48000", "-ac", "2", str(aud_wav)])

            b_tmp = WORK_DIR / f"_{sid}_b.mp4"
            if vb.startswith("proc:"):
                ensure_procedural_backdrop(vb.split(":", 1)[1], dur, b_tmp, w, h, fps)
            elif vb.startswith("clip:"):
                cname, ss_s = vb.split(":", 1)[1].split("@")
                run_cmd(["ffmpeg", "-y", "-stream_loop", "-1", "-ss", ss_s, "-t", f"{dur:.3f}", "-i", str(clips[cname]), "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={fps},vignette=PI/5,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "0", "-an", str(b_tmp)])
            elif vb.startswith("devan:"):
                ems = vb.split(":", 1)[1].split("->")
                if len(ems) == 1:
                    render_intact_devan_3d(ems[0], dur, b_tmp, w, h, fps)
                else:
                    hd = dur * 0.5 + 0.08
                    pa = render_intact_devan_3d(ems[0], hd, WORK_DIR / f"_{sid}_da.mp4", w, h, fps, (1.02, 1.07), (-8, 6))
                    pb = render_intact_devan_3d(ems[1], hd, WORK_DIR / f"_{sid}_db.mp4", w, h, fps, (1.02, 1.09), (6, -8))
                    xfade_join([pa, pb], 0.16, b_tmp, fps)
                    pa.unlink(missing_ok=True)
                    pb.unlink(missing_ok=True)

            ov, is_png = render_overlay_asset(pg, sid, ov_htmls[sid], dur, w, h, anim)
            if sid == "U16_VERDICT":
                ov_tmp = overlay_compositing(b_tmp, ov, is_png, WORK_DIR / f"_{sid}_ft.mp4", w, h)
                run_cmd(["ffmpeg", "-y", "-i", str(ov_tmp), "-vf", f"fade=t=out:st={max(1.0, dur-1.6):.2f}:d=1.6,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "0", "-an", str(sc_out)])
                ov_tmp.unlink(missing_ok=True)
            else:
                overlay_compositing(b_tmp, ov, is_png, sc_out, w, h)
            b_tmp.unlink(missing_ok=True)
            ov.unlink(missing_ok=True)
            timeline.append({"id": sid, "video": sc_out, "wav": aud_wav, "proof": False, "dur": probe_dur(sc_out)})

        br.close()

    log("Assembling final 2K 60FPS video timeline and -14 LUFS master mix...")
    xf = 0.22
    c0, c1, c2 = WORK_DIR / "_c0.mp4", WORK_DIR / "_c1.mp4", WORK_DIR / "_c2.mp4"
    xfade_join([x["video"] for x in timeline[:7]], xf, c0, fps)
    xfade_join([x["video"] for x in timeline[7:14]], xf, c1, fps)
    xfade_join([x["video"] for x in timeline[14:]], xf, c2, fps)
    master_v = WORK_DIR / "_mv.mp4"
    xfade_join([c0, c1, c2], xf, master_v, fps, preset="fast")
    total_dur = probe_dur(master_v)

    t_starts, cur = [], 0.0
    tl = otio.schema.Timeline(name="Kannada_Cringe_War_Upgraded_2K60")
    vt = otio.schema.Track(name="V1_Master", kind=otio.schema.TrackKind.Video)
    for it in timeline:
        t_starts.append(cur)
        vt.append(otio.schema.Clip(name=it["id"], media_reference=otio.schema.ExternalReference(target_url=str(it["video"])), source_range=otio.opentime.TimeRange(otio.opentime.RationalTime(0, fps), otio.opentime.RationalTime(it["dur"] * fps, fps))))
        cur += it["dur"] - xf
    tl.tracks.append(vt)
    out_mp4 = OUT_DIR / f"Kannada_Cringe_War_Upgraded_{w}x{h}_{fps}fps.mp4"
    otio.adapters.write_to_file(tl, str(out_mp4.with_suffix(".otio")))

    bgm_wav = WORK_DIR / "_bgm.wav"
    cold_dur = max(2.0, t_starts[3] + 1.0)
    run_cmd(["ffmpeg", "-y", "-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.05:sample_rate=48000:duration={cold_dur:.2f}", "-f", "lavfi", "-i", f"sine=frequency=58:sample_rate=48000:duration={cold_dur:.2f}", "-filter_complex", "[0:a]lowpass=f=240[n];[1:a]volume=0.35[s];[n][s]amix=inputs=2,afade=t=out:st=" + f"{cold_dur-1.2:.2f}:d=1.2", "-ac", "2", str(bgm_wav)])

    ins = ["-i", str(bgm_wav)]
    idx, vo_tags, pr_tags, fc = 1, [], [], []
    for i, it in enumerate(timeline):
        dms = int(round(t_starts[i] * 1000))
        if it["wav"] is not None:
            ins += ["-i", str(it["wav"])]
            fc.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={dms}|{dms}[v{idx}]")
            vo_tags.append(f"[v{idx}]")
            idx += 1
        elif it["proof"]:
            ins += ["-i", str(it["video"])]
            fc.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={dms}|{dms}[p{idx}]")
            pr_tags.append(f"[p{idx}]")
            idx += 1

    fc.append(f"{''.join(vo_tags)}amix=inputs={len(vo_tags)}:duration=longest:normalize=0[vm]")
    fc.append(f"{''.join(pr_tags)}amix=inputs={len(pr_tags)}:duration=longest:normalize=0[pm]")
    fc.append("[vm][pm]amix=inputs=2:duration=longest:normalize=0,asplit=2[key][sp]")
    fc.append("[0:a][key]sidechaincompress=threshold=0.015:ratio=6:attack=20:release=300[bg]")
    fc.append("[sp][bg]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000,aformat=channel_layouts=stereo[aout]")

    master_a = WORK_DIR / "_ma.m4a"
    run_cmd(["ffmpeg", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[aout]", "-t", f"{total_dur:.3f}", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", str(master_a)])
    run_cmd(["ffmpeg", "-y", "-i", str(master_v), "-i", str(master_a), "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", str(out_mp4)])
    log(f"RENDER_COMPLETE: {out_mp4} ({total_dur:.2f}s @ {w}x{h} {fps}fps)")


if __name__ == "__main__":
    main()
