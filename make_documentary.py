"""
DEVAN Fact-Check Investigative Documentary Engine (2K 60FPS Parallel GitHub Actions)
- Original Fact-Check Structure: 52s Mystery Cold Open + Acts 1-5 + 3 Halftone Face-Tracked Proof Clips
- 100% Unique Visual Beats: Enforces zero shot/clip reuse across all 65+ micro-cuts
- Word-by-Word Kinetic Kannada Subtitles + Heavy Animated Canvas/CSS3D VFX
- Intact DEVAN 3D Multi-Layer Studio A-Roll (all 9 emotions, background 100% preserved)
- Real Studio Pack LUTs + Peak-Aligned SFX + Sidechain-Ducked 122 BPM BGM -> -14 LUFS 48kHz Stereo
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import os
import shutil
import subprocess
from pathlib import Path

import opentimelineio as otio

try:
    import cv2
    import numpy as np
    from playwright.sync_api import sync_playwright
except ImportError:
    cv2 = None  # type: ignore[assignment]
    np = None  # type: ignore[assignment]
    sync_playwright = None  # type: ignore[assignment]

from vfx_graphics import get_all_scene_overlays

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
INTACT_DIR = ASSETS / "devan_intact"
SHOTS_DIR = ASSETS / "shots"
VO_DIR = ASSETS / "vo"
SFX_DIR = ASSETS / "sfx"
LUTS_DIR = ASSETS / "luts"
WORK_DIR = ROOT / "_work"
OUT_DIR = ROOT / "renders"

# Each scene maps 1 VO/Proof entry -> fast 1-2s unique beats (ZERO shot reuse allowed!)
# Format: (scene_id, is_proof, [beats: (kind, target, dur_or_rem, lut_or_label)])
SCENES = [
    ("H01", False, [("broll", "phone_01", 1.75, "investigative_teal_slate.cube"), ("hf_flash", "madhu_flash_01", 1.80, "FLASH 01 // VIRAL DRAMA"), ("devan", "07_curiosity_thinking", None, "roaster_punchy_contrast.cube")]),
    ("H02", False, [("hf_flash", "madhu_flash_02", 1.50, "FLASH 02 // TEARS FOR CLOUT"), ("hf_flash", "smr_flash_01", 1.50, "FLASH 03 // LIVE 7,036"), ("hf_flash", "sam_flash_01", 1.45, "FLASH 04 // REPLY WAR"), ("devan", "05_frustration_facepalm", None, "roaster_punchy_contrast.cube")]),
    ("H03", False, [("hf_flash", "dhootha_01", 1.75, "FLASH 05 // @DHOOTHA 4.5M"), ("broll", "drbro_01", 1.75, "investigative_teal_slate.cube"), ("broll", "comm_01", 1.75, "roaster_punchy_contrast.cube"), ("devan", "06_shock_surprise", None, "roaster_punchy_contrast.cube")]),
    ("H04", False, [("devan", "01_suspicion_stop", 2.15, "roaster_punchy_contrast.cube"), ("broll", "lux_01", 2.10, "warm_cinematic_clean.cube"), ("broll", "gavel_01", 2.10, "investigative_teal_slate.cube"), ("devan", "03_confidence_pointing", None, "roaster_punchy_contrast.cube")]),
    ("H05", False, [("broll", "net_01", 2.45, "investigative_teal_slate.cube"), ("broll", "teen_01", 2.45, "warm_cinematic_clean.cube"), ("broll", "net_02", 2.45, "investigative_teal_slate.cube"), ("devan", "08_concern_nervous", 2.20, "roaster_punchy_contrast.cube"), ("devan", "04_confidence_crossed", None, "roaster_punchy_contrast.cube")]),
    ("H06_TITLE", False, [("devan", "02_neutral_serious", 1.55, "roaster_punchy_contrast.cube"), ("broll_rgb", "edit_01", None, "investigative_teal_slate.cube")]),
    ("L01", False, [("broll", "cam_01", 2.20, "roaster_punchy_contrast.cube"), ("devan", "02_neutral_serious", 2.40, "roaster_punchy_contrast.cube"), ("broll", "cam_02", None, "investigative_teal_slate.cube")]),
    ("L02", False, [("broll", "phone_02", 1.80, "investigative_teal_slate.cube"), ("broll", "comm_02", 1.80, "roaster_punchy_contrast.cube"), ("broll", "dhootha_02", 1.80, "investigative_teal_slate.cube"), ("devan", "05_frustration_facepalm", None, "roaster_punchy_contrast.cube")]),
    ("L03", False, [("devan", "01_suspicion_stop", 2.20, "roaster_punchy_contrast.cube"), ("broll", "net_03", 2.10, "investigative_teal_slate.cube"), ("devan", "07_curiosity_thinking", None, "roaster_punchy_contrast.cube")]),
    ("L04", False, [("broll", "lux_02", 2.20, "warm_cinematic_clean.cube"), ("broll", "comm_03", 2.20, "roaster_punchy_contrast.cube"), ("broll", "net_04", 2.20, "investigative_teal_slate.cube"), ("devan", "03_confidence_pointing", None, "roaster_punchy_contrast.cube")]),
    ("PROOF_01", True, [("hf_box", "madhu_proof", None, "PROOF CLIP 01 // NIKHIL NISHA & MADHU GOWDA (-14 LUFS)")]),
    ("L05", False, [("devan", "03_confidence_pointing", 2.50, "roaster_punchy_contrast.cube"), ("broll", "lux_03", 2.60, "warm_cinematic_clean.cube"), ("broll", "dhootha_03", None, "investigative_teal_slate.cube")]),
    ("L06", False, [("devan", "07_curiosity_thinking", 2.45, "roaster_punchy_contrast.cube"), ("broll", "net_05", None, "investigative_teal_slate.cube")]),
    ("L07", False, [("broll", "edit_02", 2.40, "investigative_teal_slate.cube"), ("broll_rgb", "net_06", 4.65, "investigative_teal_slate.cube"), ("devan", "06_shock_surprise", None, "roaster_punchy_contrast.cube")]),
    ("L08", False, [("broll", "comm_04", 2.75, "roaster_punchy_contrast.cube"), ("broll", "net_07", 2.75, "investigative_teal_slate.cube"), ("devan", "02_neutral_serious", None, "roaster_punchy_contrast.cube")]),
    ("PROOF_02", True, [("hf_box", "sam_proof", None, "PROOF CLIP 02 // SAM SAMEER ORIGINAL REPLY (-14 LUFS)")]),
    ("L09", False, [("devan", "02_neutral_serious", 2.55, "roaster_punchy_contrast.cube"), ("broll", "edit_03", 2.55, "investigative_teal_slate.cube"), ("devan", "01_suspicion_stop", None, "roaster_punchy_contrast.cube")]),
    ("PROOF_03", True, [("hf_box", "smr_proof", None, "PROOF CLIP 03 // SMR CONTROVERSY DUAL-FACE (-14 LUFS)")]),
    ("L10", False, [("broll", "lux_04", 2.90, "warm_cinematic_clean.cube"), ("broll", "teen_02", 2.90, "investigative_teal_slate.cube"), ("devan", "04_confidence_crossed", None, "roaster_punchy_contrast.cube")]),
    ("L11", False, [("broll_rgb", "gavel_02", 2.90, "investigative_teal_slate.cube"), ("broll", "gavel_03", 2.90, "warm_cinematic_clean.cube"), ("devan", "08_concern_nervous", None, "roaster_punchy_contrast.cube")]),
    ("L12", False, [("broll_rgb", "teen_03", 5.20, "investigative_teal_slate.cube"), ("devan", "08_concern_nervous", None, "roaster_punchy_contrast.cube")]),
    ("L13", False, [("broll", "net_08", 3.00, "investigative_teal_slate.cube"), ("broll", "smr_flash_02", 2.90, "roaster_punchy_contrast.cube"), ("devan", "07_curiosity_thinking", None, "roaster_punchy_contrast.cube")]),
    ("L14", False, [("broll", "lux_05", 3.00, "warm_cinematic_clean.cube"), ("broll", "gavel_04", 2.90, "investigative_teal_slate.cube"), ("devan", "05_frustration_facepalm", None, "roaster_punchy_contrast.cube")]),
    ("L15", False, [("devan", "04_confidence_crossed", 4.90, "roaster_punchy_contrast.cube"), ("devan", "03_confidence_pointing", None, "roaster_punchy_contrast.cube")]),
    ("L16", False, [("broll", "edit_04", 5.20, "investigative_teal_slate.cube"), ("devan", "02_neutral_serious", None, "roaster_punchy_contrast.cube")]),
    ("L17", False, [("devan", "04_confidence_crossed", 4.50, "roaster_punchy_contrast.cube"), ("devan", "09_approval_thumbsup", None, "warm_cinematic_clean.cube")]),
]


def log(msg: str) -> None:
    print(msg, flush=True)


def run_cmd(cmd: list[str]) -> None:
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, cwd=str(ROOT))
    if r.returncode != 0:
        raise RuntimeError(f"Command failed ({r.returncode}): {cmd[:4]}...\n{r.stderr[-1200:]}")


def probe_dur(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            text=True,
        ).strip()
    )


def make_halftone_dots(w: int, h: int, step: int) -> np.ndarray:
    grid = np.zeros((h, w), dtype=np.float32)
    r = max(2, int(round(step * 0.34)))
    for row, y in enumerate(range(step // 2, h, step)):
        x_off = (step // 2) if (row % 2 == 1) else 0
        for x in range(step // 2 + x_off, w, step):
            cv2.circle(grid, (x, y), r, 1.0, -1, lineType=cv2.LINE_AA)
    return grid


def render_halftone_spotlight(shot_name: str, dur: float | None, out_mp4: Path, label: str, mode: str, out_w: int, out_h: int, out_fps: int, keep_audio: bool) -> Path:
    src = SHOTS_DIR / f"{shot_name}.mp4"
    rw, rh, rfps = 1280, 720, min(30, out_fps)
    tmp_trim = out_mp4.with_name(out_mp4.stem + "_trim.mp4")
    tmp_vid = out_mp4.with_name(out_mp4.stem + "_vid.mp4")

    cmd = ["ffmpeg", "-y", "-i", str(src)]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-vf", f"fps={rfps}"]
    cmd += (["-c:a", "copy"] if keep_audio else ["-an"])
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
    scx, scy, sr, fi = 0.50, 0.42, 0.22, 0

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
            cv2.putText(canvas, label, (48, 92), cv2.FONT_HERSHEY_SIMPLEX, 0.68, (255, 224, 130), 2, cv2.LINE_AA)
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


def render_intact_devan_3d(emotion_key: str, dur: float, out_mp4: Path, out_w: int, out_h: int, out_fps: int, lut: str) -> Path:
    img = cv2.imread(str(INTACT_DIR / f"{emotion_key}.png"))
    assert img is not None, f"Missing DEVAN intact frame: {emotion_key}.png"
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
        sc = 1.02 + 0.07 * ep
        px = (-8.0 + 16.0 * ep) * (rw / 1280.0)
        ix, iy = (1.0 - 1.0 / sc) * rw * 0.5, (1.0 - 1.0 / sc) * rh * 0.44
        sh = max(-ix * 0.85, min(ix * 0.85, -px / sc))
        dst = np.float32([[ix + sh, iy], [rw - ix + sh, iy], [rw - ix + sh, rh - (1.0 - 1.0 / sc) * rh * 0.12], [ix + sh, rh - (1.0 - 1.0 / sc) * rh * 0.12]])
        M = cv2.getPerspectiveTransform(dst, src_quad)
        writer.write(np.clip(cv2.warpPerspective(layered, M, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101), 0, 255).astype(np.uint8))
    writer.release()
    lut_f = f"lut3d=file='assets/luts/{lut}'," if (LUTS_DIR / lut).exists() else ""
    run_cmd(["ffmpeg", "-y", "-i", str(tmp), "-vf", f"scale={out_w}:{out_h}:flags=lanczos,fps={out_fps},{lut_f}vignette=PI/5.2,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "0", "-an", str(out_mp4)])
    tmp.unlink(missing_ok=True)
    return out_mp4


def prep_broll_beat(shot_name: str, dur: float, out_mp4: Path, out_w: int, out_h: int, out_fps: int, lut: str, rgb_punch: bool = False) -> Path:
    src = SHOTS_DIR / f"{shot_name}.mp4"
    lut_f = f"lut3d=file='assets/luts/{lut}'," if (LUTS_DIR / lut).exists() else ""
    rgb_f = "rgbashift=rh=-5:bh=5:enable='lt(t,0.45)'," if rgb_punch else ""
    vf = f"scale={out_w}:{out_h}:force_original_aspect_ratio=increase,crop={out_w}:{out_h},fps={out_fps},{lut_f}{rgb_f}vignette=PI/5.0,format=yuv420p"
    run_cmd(["ffmpeg", "-y", "-stream_loop", "-1", "-t", f"{dur:.3f}", "-i", str(src), "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "0", "-an", str(out_mp4)])
    return out_mp4


def xfade_join(parts: list[Path], xfade_dur: float, out_mp4: Path, fps: int, preset: str = "veryfast") -> Path:
    durs = [probe_dur(p) for p in parts]
    ins = [x for p in parts for x in ("-i", str(p))]
    fc, cum, prev = [], durs[0], "[0:v]"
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


def xfade_worker(args_tuple: tuple[list[Path], float, Path, int]) -> Path:
    return xfade_join(*args_tuple)


def render_overlay_worker(args_tuple: tuple[str, str, float, int, int]) -> tuple[str, str]:
    sid, html, dur, out_w, out_h = args_tuple
    ow, oh, ofps = 1280, 720, 24
    out_mov = WORK_DIR / f"ov_{sid}.mov"
    fdir = WORK_DIR / f"_f_{sid}"
    if fdir.exists():
        shutil.rmtree(fdir)
    fdir.mkdir(parents=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": ow, "height": oh}, device_scale_factor=1)
        pg.set_content(html, wait_until="load")
        n = max(2, int(round(dur * ofps)))
        for i in range(n):
            pg.evaluate(f"window.setTime && window.setTime({i / ofps:.4f})")
            pg.screenshot(path=str(fdir / f"f_{i:05d}.png"), omit_background=True)
        br.close()
    run_cmd(["ffmpeg", "-y", "-framerate", str(ofps), "-i", str(fdir / "f_%05d.png"), "-c:v", "png", "-pix_fmt", "rgba", str(out_mov)])
    shutil.rmtree(fdir, ignore_errors=True)
    log(f"  [Overlay Done] {sid} ({n}f @ {ofps}fps)")
    return sid, str(out_mov)


def build_scene_worker(task: tuple[int, str, bool, list, float, str, int, int, int]) -> dict:
    idx, sid, is_proof, beats, tot_dur, ov_mov, out_w, out_h, out_fps = task
    sc_out = WORK_DIR / f"S{idx:02d}_{sid}.mp4"
    if is_proof:
        _k, target, _d, lbl = beats[0]
        render_halftone_spotlight(target, None, sc_out, lbl, "box", out_w, out_h, out_fps, keep_audio=True)
        log(f"  [Proof Done {idx+1}] {sid}")
        return {"idx": idx, "id": sid, "video": str(sc_out), "proof": True, "dur": probe_dur(sc_out)}

    xf = 0.14
    fixed = sum(b[2] for b in beats if b[2] is not None)
    rem = max(1.3, tot_dur - fixed + (len(beats) - 1) * xf)
    parts = []
    for bi, (kind, target, bd, opt) in enumerate(beats):
        d = rem if bd is None else float(bd)
        sp = WORK_DIR / f"_b_{sid}_{bi}.mp4"
        if kind == "broll":
            prep_broll_beat(target, d, sp, out_w, out_h, out_fps, opt, rgb_punch=False)
        elif kind == "broll_rgb":
            prep_broll_beat(target, d, sp, out_w, out_h, out_fps, opt, rgb_punch=True)
        elif kind == "hf_flash":
            render_halftone_spotlight(target, d, sp, opt, "fullscreen_spotlight", out_w, out_h, out_fps, keep_audio=False)
        elif kind == "devan":
            render_intact_devan_3d(target, d, sp, out_w, out_h, out_fps, opt)
        parts.append(sp)

    base_v = parts[0] if len(parts) == 1 else xfade_join(parts, xf, WORK_DIR / f"_base_{sid}.mp4", out_fps)
    fc = f"[0:v]scale={out_w}:{out_h},format=yuv420p[b];[1:v]scale={out_w}:{out_h}:flags=lanczos,fps={out_fps},format=rgba[o];[b][o]overlay=0:0:shortest=1,format=yuv420p[v]"
    if sid == "L17":
        ov_tmp = WORK_DIR / f"_ov_{sid}.mp4"
        run_cmd(["ffmpeg", "-y", "-i", str(base_v), "-i", ov_mov, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "0", "-an", str(ov_tmp)])
        fd = probe_dur(ov_tmp)
        run_cmd(["ffmpeg", "-y", "-i", str(ov_tmp), "-vf", f"fade=t=out:st={max(1.0, fd-2.2):.2f}:d=2.2,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "0", "-an", str(sc_out)])
        ov_tmp.unlink(missing_ok=True)
    else:
        run_cmd(["ffmpeg", "-y", "-i", str(base_v), "-i", ov_mov, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-threads", "0", "-an", str(sc_out)])

    for p in parts: p.unlink(missing_ok=True)
    if base_v != parts[0]: base_v.unlink(missing_ok=True)
    Path(ov_mov).unlink(missing_ok=True)
    log(f"  [Scene Done {idx+1}] {sid}")
    return {"idx": idx, "id": sid, "video": str(sc_out), "proof": False, "dur": probe_dur(sc_out)}


def assign_shards(durs: dict[str, float], shard_total: int) -> list[list[int]]:
    """Deterministically distribute scenes across shards weighted by duration."""
    if shard_total <= 1:
        return [list(range(len(SCENES)))]
    weights = []
    for idx, (sid, ip, beats) in enumerate(SCENES):
        w = (probe_dur(SHOTS_DIR / f"{beats[0][1]}.mp4") * 1.4) if ip else durs[sid]
        weights.append((w, idx))
    weights.sort(reverse=True)
    buckets = [[] for _ in range(shard_total)]
    loads = [0.0] * shard_total
    for w, idx in weights:
        si = min(range(shard_total), key=lambda k: (loads[k], len(buckets[k]), k))
        buckets[si].append(idx)
        loads[si] += w
    for b in buckets:
        b.sort()
    return buckets


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--width", type=int, default=2560)
    parser.add_argument("--height", type=int, default=1440)
    parser.add_argument("--fps", type=int, default=60)
    parser.add_argument("--workers", type=int, default=min(4, os.cpu_count() or 2))
    parser.add_argument("--shard-index", type=int, default=-1)
    parser.add_argument("--shard-total", type=int, default=1)
    parser.add_argument("--assemble-only", action="store_true")
    args = parser.parse_args()

    # Enforce strict zero-shot-reuse + all assets & cascades valid
    assert len(list(INTACT_DIR.glob("*.png"))) == 9, "Locked 9 DEVAN intact studio PNGs missing!"
    if not args.assemble_only:
        assert cv2 is not None and np is not None and sync_playwright is not None, "cv2/numpy/playwright required for rendering!"
        c1 = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        c2 = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")
        assert not c1.empty() and not c2.empty(), "Haar cascades missing!"

    used_shots: set[str] = set()
    durs: dict[str, float] = {}
    for sid, is_proof, beats in SCENES:
        if not is_proof:
            vo_f = VO_DIR / f"{sid}.flac"
            assert vo_f.exists(), f"Missing Charon VO FLAC: {vo_f}"
            durs[sid] = probe_dur(vo_f) + (2.4 if sid == "L17" else 0.65)
        for kind, target, _bd, _opt in beats:
            if kind in ("broll", "broll_rgb", "hf_flash", "hf_box"):
                sp = SHOTS_DIR / f"{target}.mp4"
                assert sp.exists(), f"Missing shot: {sp}"
                assert target not in used_shots, f"DUPLICATE SHOT VIOLATION: {target}"
                used_shots.add(target)
            elif kind == "devan":
                assert (INTACT_DIR / f"{target}.png").exists(), f"Missing DEVAN frame: {target}"

    ov_htmls = get_all_scene_overlays(durs, w=1280)
    if args.dry_run:
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            pg = br.new_page(viewport={"width": 1280, "height": 720})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            for sid, h_str in ov_htmls.items():
                errs.clear()
                pg.goto("about:blank")
                pg.set_content(h_str, wait_until="load")
                pg.evaluate("window.setTime && window.setTime(1.0)")
                assert not errs, f"JS error in {sid}: {errs}"
            br.close()
        total_est = sum(durs.values()) + sum(probe_dur(SHOTS_DIR / f"{b[0][1]}.mp4") for _, ip, b in SCENES if ip) - 0.22 * (len(SCENES) - 1)
        b20 = assign_shards(durs, 20)
        b7 = assign_shards(durs, 7)
        assert sorted(i for b in b20 for i in b) == list(range(len(SCENES)))
        assert sorted(i for b in b7 for i in b) == list(range(len(SCENES)))
        log(f"DRY_RUN_OK: UNIQUE_SHOTS={len(used_shots)}, DEVAN=9_INTACT, VO=23_FLAC, OVERLAYS={len(ov_htmls)}, EST_DUR={total_est:.2f}s, TARGET={args.width}x{args.height}@{args.fps}, SHARDS_20={len(b20)}, SHARDS_7={len(b7)}")
        return

    WORK_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    w, h, fps = args.width, args.height, args.fps

    if not args.assemble_only:
        buckets = assign_shards(durs, args.shard_total)
        if args.shard_index >= 0:
            assert args.shard_index < len(buckets), f"Invalid shard_index {args.shard_index}"
            my_indices = buckets[args.shard_index]
            tag = f"Shard {args.shard_index + 1}/{args.shard_total}"
        else:
            my_indices = list(range(len(SCENES)))
            tag = "All Scenes"

        if not my_indices:
            log(f"[{tag}] No scenes assigned (skipping cleanly).")
            return

        # Step 1: Parallel Animated VFX + Word-by-Word Kinetic Overlays for assigned scenes
        my_ov_tasks = [(SCENES[i][0], ov_htmls[SCENES[i][0]], durs[SCENES[i][0]], w, h) for i in my_indices if not SCENES[i][1]]
        log(f"[{tag}] Stage 1: Rendering {len(my_ov_tasks)} animated VFX overlays across {args.workers} workers...")
        ov_paths: dict[str, str] = {}
        if my_ov_tasks:
            with concurrent.futures.ProcessPoolExecutor(max_workers=min(args.workers, len(my_ov_tasks))) as ex:
                for sid, p_str in ex.map(render_overlay_worker, my_ov_tasks):
                    ov_paths[sid] = p_str

        # Step 2: Parallel Scene Builds for assigned scenes
        sc_tasks = [
            (i, SCENES[i][0], SCENES[i][1], SCENES[i][2], durs.get(SCENES[i][0], 0.0), ov_paths.get(SCENES[i][0], ""), w, h, fps)
            for i in my_indices
        ]
        log(f"[{tag}] Stage 2: Compositing {len(sc_tasks)} fast-cut scenes across {args.workers} workers...")
        timeline = [None] * len(SCENES)
        with concurrent.futures.ProcessPoolExecutor(max_workers=min(args.workers, len(sc_tasks))) as ex:
            for res in ex.map(build_scene_worker, sc_tasks):
                timeline[res["idx"]] = res
                (WORK_DIR / f"meta_{res['idx']:02d}.json").write_text(json.dumps(res), encoding="utf-8")

        if args.shard_index >= 0:
            log(f"[{tag}] SHARD_DONE ({len(my_indices)} scenes)")
            return
    else:
        timeline = []
        for idx, (sid, ip, _beats) in enumerate(SCENES):
            mp = next(WORK_DIR.rglob(f"meta_{idx:02d}.json"), WORK_DIR / f"meta_{idx:02d}.json")
            vp = next(WORK_DIR.rglob(f"S{idx:02d}_{sid}.mp4"), WORK_DIR / f"S{idx:02d}_{sid}.mp4")
            assert vp.exists(), f"Missing rendered shard video: {vp}"
            dur_val = json.loads(mp.read_text(encoding="utf-8"))["dur"] if mp.exists() else probe_dur(vp)
            timeline.append({"idx": idx, "id": sid, "video": str(vp), "proof": ip, "dur": float(dur_val)})

    # Step 3: Parallel Chunked xfade Join + Real Peak-Aligned Studio SFX + Sidechain-Ducked BGM -> -14 LUFS 2K60
    log("Stage 3/3: Assembling final 2K 60FPS master video, SFX, BGM, and OTIO...")
    xf = 0.22
    chunks = [timeline[:7], timeline[7:14], timeline[14:20], timeline[20:]]
    chunk_jobs = [([Path(x["video"]) for x in ch], xf, WORK_DIR / f"_chunk{ci}.mp4", fps) for ci, ch in enumerate(chunks)]
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(4, len(chunk_jobs))) as ex:
        c_paths = list(ex.map(xfade_worker, chunk_jobs))
    master_v = WORK_DIR / "_master_v.mp4"
    xfade_join(c_paths, xf, master_v, fps, preset="fast")
    total_dur = probe_dur(master_v)

    t_starts, cur = [], 0.0
    tl = otio.schema.Timeline(name="DEVAN_Kannada_FactCheck_2K60")
    vt = otio.schema.Track(name="V1_Master", kind=otio.schema.TrackKind.Video)
    for it in timeline:
        t_starts.append(cur)
        vt.append(otio.schema.Clip(name=it["id"], media_reference=otio.schema.ExternalReference(target_url=it["video"]), source_range=otio.opentime.TimeRange(otio.opentime.RationalTime(0, fps), otio.opentime.RationalTime(it["dur"] * fps, fps))))
        cur += it["dur"] - xf
    tl.tracks.append(vt)
    out_mp4 = OUT_DIR / f"Devan_FactCheck_Documentary_{w}x{h}_{fps}fps.mp4"
    otio.adapters.write_to_file(tl, str(out_mp4.with_suffix(".otio")))

    sfx_peaks = json.loads((SFX_DIR / "sfx_peaks.json").read_text(encoding="utf-8"))
    bgm_ogg = SFX_DIR / "bgm_bed.ogg"
    audio_inputs = ["-stream_loop", "-1", "-i", str(bgm_ogg)]
    in_idx, vo_tags, pr_tags, sfx_tags, fc = 1, [], [], [], []
    by_id = {it["id"]: (t_starts[i], it["dur"]) for i, it in enumerate(timeline)}

    for i, it in enumerate(timeline):
        st = t_starts[i]
        if not it["proof"]:
            audio_inputs += ["-i", str(VO_DIR / f"{it['id']}.flac")]
            dms = int(round((st + 0.10) * 1000))
            fc.append(f"[{in_idx}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={dms}|{dms}[vo{in_idx}]")
            vo_tags.append(f"[vo{in_idx}]")
            in_idx += 1
        else:
            audio_inputs += ["-i", it["video"]]
            dms = int(round(st * 1000))
            fc.append(f"[{in_idx}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={dms}|{dms}[pr{in_idx}]")
            pr_tags.append(f"[pr{in_idx}]")
            in_idx += 1

    # Peak-aligned Studio SFX impacts synced to scene cuts & graphic pops
    sfx_cues = [
        ("social_ping_pop", by_id["H01"][0] + 0.15, 0.25),
        ("roast_record_scratch", by_id["H02"][0] + 1.50, 0.28),
        ("whoosh_transition", by_id["H03"][0] + 0.05, 0.30),
        ("roast_stamp_slam", by_id["H04"][0] + 0.15, 0.32),
        ("gavel_court_hit", by_id["H04"][0] + 4.25, 0.34),
        ("riser_tension", max(0.0, by_id["H06_TITLE"][0] - 2.2), 0.38),
        ("impact_boom", by_id["H06_TITLE"][0] + 1.50, 0.50),
        ("roast_ui_pop", by_id["L02"][0] + 0.15, 0.24),
        ("roast_ui_pop", by_id["L04"][0] + 0.35, 0.24),
        ("roast_stamp_slam", by_id["L05"][0] + 0.20, 0.30),
        ("roast_ding_correct", by_id["L07"][0] + 4.00, 0.34),
        ("whoosh_transition", by_id["L08"][0] + 0.10, 0.28),
        ("roast_record_scratch", by_id["L10"][0] + 0.15, 0.26),
        ("gavel_court_hit", by_id["L11"][0] + 0.15, 0.40),
        ("roast_stamp_slam", by_id["L12"][0] + 0.30, 0.32),
        ("whoosh_transition", by_id["L13"][0] + 0.10, 0.26),
        ("roast_ui_pop", by_id["L14"][0] + 0.30, 0.24),
        ("roast_ding_correct", by_id["L16"][0] + 0.40, 0.30),
        ("sub_drop", by_id["L17"][0] + 0.15, 0.36),
    ]
    for sfx_stem, target_s, vol in sfx_cues:
        fp = SFX_DIR / f"{sfx_stem}.flac"
        if not fp.exists() or target_s > total_dur - 0.2:
            continue
        pk = float(sfx_peaks.get(f"{sfx_stem}.wav", {}).get("peak_s", 0.0))
        dms = max(0, int(round((target_s - pk) * 1000)))
        audio_inputs += ["-i", str(fp)]
        fc.append(f"[{in_idx}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={dms}|{dms},volume={vol:.2f}[sx{in_idx}]")
        sfx_tags.append(f"[sx{in_idx}]")
        in_idx += 1

    mute_cond = "+".join(
        f"between(t,{max(0.0, by_id[p][0]-0.08):.3f},{by_id[p][0]+by_id[p][1]+0.08:.3f})"
        for p in ("PROOF_01", "PROOF_02", "PROOF_03")
    )
    fc.append(f"{''.join(vo_tags)}amix=inputs={len(vo_tags)}:duration=longest:normalize=0[vomix]")
    fc.append(f"{''.join(pr_tags)}amix=inputs={len(pr_tags)}:duration=longest:normalize=0[prmix]")
    fc.append(f"{''.join(sfx_tags)}amix=inputs={len(sfx_tags)}:duration=longest:normalize=0[sxmix]")
    fc.append(f"[0:a]atrim=0:{total_dur:.3f},aresample=48000,aformat=channel_layouts=stereo,volume=0.14,volume=0:enable='{mute_cond}',afade=t=out:st={max(1.0, total_dur-2.5):.3f}:d=2.4[bgm]")
    fc.append("[vomix][prmix]amix=inputs=2:duration=longest:normalize=0,asplit=2[key][sp]")
    fc.append("[bgm][key]sidechaincompress=threshold=0.014:ratio=7:attack=18:release=300:level_sc=1[bgm_duck]")
    fc.append("[sp][bgm_duck][sxmix]amix=inputs=3:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000,aformat=channel_layouts=stereo[aout]")

    master_a = WORK_DIR / "_master_a.m4a"
    run_cmd(["ffmpeg", "-y", *audio_inputs, "-filter_complex", ";".join(fc), "-map", "[aout]", "-t", f"{total_dur:.3f}", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", str(master_a)])
    run_cmd(["ffmpeg", "-y", "-i", str(master_v), "-i", str(master_a), "-c:v", "copy", "-c:a", "copy", "-movflags", "+faststart", str(out_mp4)])
    log(f"RENDER_COMPLETE: {out_mp4} ({total_dur:.2f}s @ {w}x{h} {fps}fps)")


if __name__ == "__main__":
    main()
