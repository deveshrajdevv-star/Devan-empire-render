"""
Heavy Animated VFX, Word-by-Word Kinetic Kannada Subtitles & 3D Data Motion Graphics.
Every scene continuously animates particles, scanlines, camera depth, and word highlights.
"""

import json
import math
from pathlib import Path

VO_TEXTS = {
    "H01": "ಬೆಳಗ್ಗೆ ಎದ್ದು ಯೂಟ್ಯೂಬ್ ಓಪನ್ ಮಾಡಿದ್ರೆ ಸಾಕು ಇಡೀ ಕರ್ನಾಟಕದ ಫೀಡ್‌ನಲ್ಲಿ ಒಂದೇ ಸದ್ದು...",
    "H02": "ಒಬ್ಬ ಕ್ಯಾಮೆರಾ ಮುಂದೆ ಅಳ್ತಾವ್ನೆ ಇನ್ನೊಬ್ಬ ಲೈವ್‌ನಲ್ಲಿ ಬೈತಾವ್ನೆ ಮತ್ತೊಬ್ಬ ಕಾಲ್ ರೆಕಾರ್ಡ್ ಲೀಕ್ ಮಾಡ್ತಾವ್ನೆ!",
    "H03": "ಸ್ಯಾಮ್ ಸಮೀರ್ ಮಧು ಗೌಡ ನಿಖಿಲ್ ನಿಶಾ ಎಸ್.ಎಂ.ಆರ್ ದೂತ ಸಮೀರ್ ಎಂ.ಡಿ ಡಾಕ್ಟರ್ ಬ್ರೋ ಪ್ರತೀ ವಾರ ಹೊಸ ಕಾಂಟ್ರವರ್ಸಿ!",
    "H04": "ಆದ್ರೆ ಸ್ವಲ್ಪ ನಿಲ್ಲಿ ಇದೇನು ನಿಜವಾದ ಜಗಳನಾ? ಅಥವಾ ನಿಮ್ಮ ವಾಚ್-ಟೈಮ್ ಕ್ಯಾಶ್ ಮಾಡ್ಕೊಳ್ಳೋ ಅಲ್ಗಾರಿದಮ್ ನಾಟಕನಾ?",
    "H05": "ಯಾಕೆ ಗಂಭೀರ ಸುದ್ದಿಗಿಂತ ಕ್ರಿಂಜ್ ಎಕ್ಸ್‌ಪೋಸ್‌ಗೆ ಹದಿನೈದು ಪಟ್ಟು ಜಾಸ್ತಿ ವ್ಯೂಸ್? ಇದರಿಂದ ನಾರ್ಮಲ್ ಜನರ ಮೇಲೆ ಎಂತ ಕೆಟ್ಟ ಪರಿಣಾಮ?",
    "H06_TITLE": "ಕನ್ನಡ YouTube ನಲ್ಲಿ ಏನಾಗ್ತಿದೆ? ಸಂಪೂರ್ಣ ಇನ್ವೆಸ್ಟಿಗೇಷನ್ ಶುರು!",
    "L01": "ನಮಸ್ಕಾರ ಕರ್ನಾಟಕ! ಇವತ್ತು ನಾವು ಮಾತಾಡ್ತಿರೋದು ಯೂಟ್ಯೂಬ್ ಕ್ಯಾಮೆರಾ ಹಿಂದೆ ನಡೀತಿರೋ ದೊಡ್ಡ ಮಾನಸಿಕ ಆಟದ ಬಗ್ಗೆ.",
    "L02": "ಬೆಳಗ್ಗೆ ಎದ್ದು ಫೋನ್ ನೋಡಿದ್ರೆ ಸಾಕು ಒಬ್ಬ ಕ್ಯಾಮೆರಾ ಮುಂದೆ ಅಳ್ತಾವ್ನೆ ಇನ್ನೊಬ್ಬ ಲೈವ್‌ನಲ್ಲಿ ಬೈತಾವ್ನೆ ಕಾಲ್ ರೆಕಾರ್ಡ್ ಲೀಕ್ ಮಾಡ್ತಾವ್ನೆ!",
    "L03": "ಆದ್ರೆ ಒಂದ್ ನಿಮಿಷ ನಿಲ್ಲಿ ಇದೇನು ನಿಜವಾದ ಜಗಳನಾ ಅಥವಾ ನಿಮ್ಮ ವಾಚ್-ಟೈಮ್ ಕದಿಯೋ ಅಲ್ಗಾರಿದಮ್ ನಾಟಕನಾ?",
    "L04": "ಸ್ಯಾಮ್ ಸಮೀರ್ ಮಧು ಗೌಡ ನಿಖಿಲ್ ನಿಶಾ ಎಸ್.ಎಂ.ಆರ್ ದೂತ ಸಮೀರ್ ಎಂ.ಡಿ ಡಾಕ್ಟರ್ ಬ್ರೋ ಪ್ರತೀ ವಾರ ಹೊಸ ಕಾಂಟ್ರವರ್ಸಿ ಲೂಪ್!",
    "L05": "ನೋಡಿದ್ರಾ? ಎಮೋಷನಲ್ ಪ್ರ್ಯಾಂಕ್ ಮತ್ತೆ ಕಣ್ಣೀರಿನ ಟೈಟಲ್ ಹಾಕಿದ್ರೆ ಸಾಕು 2.84 ಮಿಲಿಯನ್ ವ್ಯೂಸ್ ಸುರಿಯುತ್ತೆ!",
    "L06": "ಈಗ ಅಸಲಿ ಪ್ರಶ್ನೆ ದೂತ ಸಮೀರ್ ಎಂ.ಡಿ ಯಾಕೆ ಬ್ಯಾಕ್ ಟು ಬ್ಯಾಕ್ ವ್ಲಾಗರ್ಸ್ ಮೇಲೇನೆ ವಿಡಿಯೋ ಮಾಡ್ತಿದ್ದಾರೆ?",
    "L07": "ಡೇಟಾ ನೋಡಿ! ಬಿಡದಿ ಲ್ಯಾಂಡ್ ಮಾಫಿಯಾ ವಿಡಿಯೋಗೆ 2.92 ಲಕ್ಷ ವ್ಯೂಸ್ ಆದ್ರೆ ಬೋಗಸ್ ವ್ಲಾಗರ್ಸ್ ಎಕ್ಸ್‌ಪೋಸ್‌ಗೆ 45 ಲಕ್ಷ ವ್ಯೂಸ್!",
    "L08": "ಸೀರಿಯಸ್ ಸುದ್ದಿಗಿಂತ ಕಾಂಟ್ರವರ್ಸಿಗೆ 15 ಪಟ್ಟು ಜಾಸ್ತಿ ರೀಚ್ ಸಿಕ್ಕಾಗ ಅಲ್ಗಾರಿದಮ್ ಕೋಪ ಮತ್ತೆ ಡ್ರಾಮಾವನ್ನೇ ಪುಶ್ ಮಾಡುತ್ತೆ.",
    "L09": "ಒಂದ್ ಕಡೆ ದೂತ ಎಂಡ್ ಆಫ್ ಡಿಬೇಟ್ ಅಂತ 3 ಮಿಲಿಯನ್ ಹೊಡೆದ್ರೆ ಸ್ಯಾಮ್ ಸಮೀರ್ ಎಲ್ಲಾ ವ್ಯೂವ್ಸ್ ಗೋಸ್ಕರನಾ ಅಂತ 1.95 ಮಿಲಿಯನ್ ತಗೊಂಡ್ರು!",
    "L10": "ಎಸ್.ಎಂ.ಆರ್ ಲೈವ್ ಗಲಾಟೆ ಇರಲಿ ಡಾಕ್ಟರ್ ಬ್ರೋ ವರ್ಸಸ್ ಶ್ರವಣ್ ಬ್ರೋ 4.88 ಮಿಲಿಯನ್ ವಾರ್ ಇರಲಿ ಎಲ್ಲರಿಗೂ ಕಾಂಟ್ರವರ್ಸಿಯೇ ಆಕ್ಸಿಜನ್!",
    "L11": "ಆದ್ರೆ ಇದು ಬರೀ ವ್ಯೂಸ್ ಆಟ ಅಲ್ಲ ಅರುಣ್ ಕಟಾರೆ ವಂಚನೆ FIR ಸೋನು ಶೆಟ್ಟಿ ಅರೆಸ್ಟ್ ಕಾಳಿ ಟೈಗರ್ ಕೇಸ್ ವರೆಗೆ ಪೊಲೀಸ್ ಠಾಣೆಗೆ ಹೋಗಿದೆ!",
    "L12": "Q3 2026 ವರದಿ ಪ್ರಕಾರ ಯೂಟ್ಯೂಬ್ ಭಾರತದಲ್ಲಿ ಬರೋಬ್ಬರಿ 36.8 ಲಕ್ಷ ಪಾಲಿಸಿ ಉಲ್ಲಂಘನೆ ವಿಡಿಯೋಗಳನ್ನ ಡಿಲೀಟ್ ಮಾಡಿದೆ!",
    "L13": "ಮೀಡಿಯಾ ಸೈಕಾಲಜಿ ಪ್ರಕಾರ ಸಬ್‌ಸ್ಕ್ರೈಬರ್‌ಗಳು ನಮ್ಮ ಅಣ್ಣ ಅನ್ನೋ ಪ್ಯಾರಾಸೋಶಿಯಲ್ ಬಾಂಧವ್ಯಕ್ಕೆ ಬಿದ್ದು ಟ್ರೋಲ್ ಆರ್ಮಿಯಂತೆ ವರ್ತಿಸ್ತಾರೆ.",
    "L14": "ಇದರ ನೇರ ಕೆಟ್ಟ ಪರಿಣಾಮ ನಾರ್ಮಲ್ ಜನರ ಮೇಲೆ ಫೇಕ್ ಲಕ್ಸುರಿ ನೋಡಿ ಆರ್ಥಿಕ ಒತ್ತಡ ಸ್ಕ್ಯಾಮ್ ಭಯ ಮತ್ತೆ ಕಮೆಂಟ್‌ನಲ್ಲಿ ಅಸಹನೆ!",
    "L15": "ಕರ್ನಾಟಕದ ನಿಜವಾದ ಉದ್ಯೋಗ ನೀರು ಟ್ರಾಫಿಕ್ ಸಮಸ್ಯೆಗಳನ್ನ ಮರೆತು ನಾವು ಯೂಟ್ಯೂಬರ್‌ಗಳ ಸ್ಕ್ರಿಪ್ಟೆಡ್ ಡ್ರಾಮಾ ನೋಡ್ತಾ ಟೈಮ್ ವೇಸ್ಟ್ ಮಾಡ್ತಿದ್ದೀವಾ?",
    "L16": "ಪರಿಹಾರ ಸಿಂಪಲ್ ಶೇರ್ ಮಾಡೋ ಮುನ್ನ ಯೋಚಿಸಿ ಮೂಲ ದಾಖಲೆ ಚೆಕ್ ಮಾಡಿ ರೇಜ್-ಬೇಟ್ ಬದಲು ನಿಜವಾದ ಕ್ವಾಲಿಟಿ ಕಂಟೆಂಟ್ ಬೆಂಬಲಿಸಿ.",
    "L17": "ಕ್ರಿಯೇಟರ್‌ಗಳನ್ನ ಪ್ರಶ್ನಿಸೋ ಶಕ್ತಿ ಇರೋದು ವೀಕ್ಷಕರಾದ ನಿಮ್ಮ ಕೈಯಲ್ಲಿ ಮಾತ್ರ! ವಿವೇಚನೆಯಿಂದ ನೋಡಿ. ಜೈ ಕರ್ನಾಟಕ!",
}


def build_vfx_html(vid: str, dur: float, chapter: str, body_css: str, body_html: str, extra_js: str, sf: float = 1.0) -> str:
    """Wrap any scene overlay with animated particle field, scan telemetry bar, and word-by-word kinetic text."""
    text = VO_TEXTS.get(vid, "")
    words_json = json.dumps(text.split(), ensure_ascii=False)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0;}}
html,body{{width:1280px;height:720px;overflow:hidden;background:transparent;font-family:'Anek Kannada','Noto Sans Kannada','Inter',sans-serif;color:#f8fafc;transform:scale({sf:.6f});transform-origin:top left;}}
.mono{{font-family:'JetBrains Mono',monospace;}}
canvas#fx{{position:absolute;inset:0;width:1280px;height:720px;pointer-events:none;z-index:1;}}
.scan{{position:absolute;left:0;right:0;height:2px;background:linear-gradient(90deg,transparent,rgba(56,189,248,0.45),transparent);z-index:2;}}
.ch{{position:absolute;left:36px;top:24px;z-index:25;display:flex;align-items:center;gap:8px;padding:7px 15px;border-radius:999px;background:rgba(8,12,22,0.88);border:1px solid rgba(251,191,36,0.5);font-size:12px;letter-spacing:1.3px;color:#fde68a;box-shadow:0 8px 24px rgba(0,0,0,0.65);}}
.ch .dot{{width:8px;height:8px;border-radius:50%;background:#ef4444;}}
.ksub{{position:absolute;left:90px;right:90px;bottom:20px;z-index:30;text-align:center;background:rgba(6,10,18,0.84);border:1px solid rgba(255,255,255,0.12);border-radius:14px;padding:10px 20px;box-shadow:0 16px 38px rgba(0,0,0,0.75);line-height:1.55;font-size:22px;font-weight:800;}}
.kword{{display:inline-block;margin:0 5px;transition:none;color:rgba(226,232,240,0.52);}}
.kword.on{{color:#fbbf24;text-shadow:0 0 18px rgba(251,191,36,0.65);transform:scale(1.08);}}
.kword.done{{color:#f8fafc;}}
.layer{{position:relative;z-index:10;width:1280px;height:720px;}}
{body_css}
</style></head><body>
<canvas id="fx" width="1280" height="720"></canvas>
<div class="scan" id="sc"></div>
<div class="ch mono"><span class="dot" id="cdot"></span>{chapter}</div>
<div class="layer">{body_html}</div>
{('<div class="ksub" id="ksub"></div>' if text else '')}
<script>
(() => {{
function clamp(v,a,b){{return Math.max(a,Math.min(b,v));}}
function easeOut(x){{return 1-Math.pow(1-x,3);}}
function easeBack(x){{const c=1.7,k=c+1;return 1+k*Math.pow(x-1,3)+c*Math.pow(x-1,2);}}
const WORDS={words_json};
const DUR={dur:.3f};
const ksub=document.getElementById('ksub');
if(ksub && WORDS.length){{
  ksub.innerHTML=WORDS.map((w,i)=>`<span class="kword" id="kw_${{i}}">${{w}}</span>`).join('');
}}
const cv=document.getElementById('fx'),ctx=cv.getContext('2d');
const fxPts=Array.from({{length:32}},(_,i)=>({{x:(i*197)%1280,y:(i*313)%720,vx:0.35+(i%5)*0.18,vy:-0.25-((i%3)*0.15),r:1.2+(i%3)*0.7}}));
function drawFx(t){{
  ctx.clearRect(0,0,1280,720);
  for(const p of fxPts){{
    const x=(p.x+t*60*p.vx)%1280, y=((p.y+t*50*p.vy)%720+720)%720;
    const al=0.18+0.22*Math.sin(t*3+p.x);
    ctx.fillStyle=`rgba(251,191,36,${{al.toFixed(2)}})`;
    ctx.beginPath();ctx.arc(x,y,p.r,0,Math.PI*2);ctx.fill();
  }}
  document.getElementById('sc').style.top=`${{(t*140)%720}}px`;
  document.getElementById('cdot').style.opacity=(0.45+0.55*Math.abs(Math.sin(t*5))).toFixed(2);
  if(ksub && WORDS.length){{
    const activeIdx=Math.min(WORDS.length-1, Math.floor(clamp((t-0.10)/Math.max(0.5,DUR-0.35),0,0.999)*WORDS.length));
    for(let i=0;i<WORDS.length;i++){{
      const el=document.getElementById('kw_'+i);
      if(el) el.className='kword'+(i===activeIdx?' on':(i<activeIdx?' done':''));
    }}
  }}
}}
window.sceneUpdate = null;
(() => {{
{extra_js}
}})();
window.setTime=(t)=>{{drawFx(t);window.sceneUpdate && window.sceneUpdate(t);}};
}})();
</script></body></html>"""


def get_all_scene_overlays(durs: dict[str, float], w: int = 1280) -> dict[str, str]:
    sf = w / 1280.0
    mk = lambda vid, ch, css, html, js: build_vfx_html(vid, durs[vid], ch, css, html, js, sf)
    return {
        "H01": mk("H01", "COLD OPEN // LIVE FEED RADAR",
            ".card{position:absolute;right:40px;top:76px;width:360px;background:rgba(12,16,28,0.92);border-right:5px solid #ef4444;border-radius:14px;padding:14px 18px;}"
            ".st{position:absolute;left:40px;top:76px;background:rgba(125,18,22,0.9);border:1px solid #f87171;border-radius:10px;padding:10px 16px;opacity:0;}",
            '<div class="card" id="c"><div class="mono" style="font-size:11px;color:#fca5a5;">06:30 AM TRENDING SCAN</div><div style="font-size:21px;font-weight:900;margin-top:4px;">ಕರ್ನಾಟಕದ ಫೀಡ್‌ನಲ್ಲಿ ಒಂದೇ ಸದ್ದು!</div></div>'
            '<div class="st mono" id="s" style="font-size:12px;">● LIVE PROOF FLASH // ARCHIVE MATCHED</div>',
            "window.sceneUpdate=(t)=>{const c=document.getElementById('c');c.style.opacity=easeOut(clamp(t/0.3,0,1))*(1-clamp((t-3.5)/0.3,0,1));c.style.transform=`perspective(900px) rotateY(${-8+Math.sin(t)*2}deg)`;"
            "document.getElementById('s').style.opacity=clamp((t-1.6)/0.2,0,1)*(1-clamp((t-3.5)/0.2,0,1));};"
        ),
        "H02": mk("H02", "COLD OPEN // VIRAL CONTROVERSY LOOP",
            ".b{position:absolute;left:40px;top:78px;background:rgba(12,16,28,0.92);border-left:5px solid #fbbf24;border-radius:12px;padding:12px 18px;opacity:0;}",
            '<div class="b" id="b0"><div class="mono" style="font-size:11px;color:#fde68a;">PROOF 01 // VIRAL PRANK</div><div style="font-size:22px;font-weight:900;">ಕ್ಯಾಮೆರಾ ಮುಂದೆ ಕಣ್ಣೀರು!</div></div>'
            '<div class="b" id="b1" style="left:auto;right:40px;border-color:#ef4444;"><div class="mono" style="font-size:11px;color:#fca5a5;">PROOF 02 // LIVE 7,036 WATCHING</div><div style="font-size:22px;font-weight:900;">ಲೈವ್‌ನಲ್ಲಿ ಬೈಗುಳ</div></div>'
            '<div class="b" id="b2" style="border-color:#38bdf8;"><div class="mono" style="font-size:11px;color:#7dd3fc;">PROOF 03 // COUNTER REPLY</div><div style="font-size:22px;font-weight:900;">ಕಾಲ್ ರೆಕಾರ್ಡ್ &amp; ಆರೋಪ!</div></div>',
            "window.sceneUpdate=(t)=>{document.getElementById('b0').style.opacity=clamp(t/0.2,0,1)*(1-clamp((t-1.5)/0.2,0,1));"
            "document.getElementById('b1').style.opacity=clamp((t-1.7)/0.2,0,1)*(1-clamp((t-3.2)/0.2,0,1));"
            "document.getElementById('b2').style.opacity=clamp((t-3.4)/0.2,0,1)*(1-clamp((t-4.7)/0.2,0,1));};"
        ),
        "H03": mk("H03", "ACT 00 // CREATOR NETWORK WEB",
            ".nd{position:absolute;transform:translate(-50%,-50%);background:rgba(14,20,34,0.94);border:2px solid #f43f5e;border-radius:12px;padding:10px 16px;text-align:center;opacity:0;}",
            '<svg viewBox="0 0 1280 720" style="position:absolute;inset:0;"><g id="ls" stroke="#fbbf24" stroke-width="3" stroke-dasharray="10 6"></g></svg>'
            '<div class="nd" id="n0" style="left:640px;top:310px;border-color:#fbbf24;"><b>DHOOTHA</b><br/><span class="mono" style="font-size:11px;">4.5M HUB</span></div>'
            '<div class="nd" id="n1" style="left:260px;top:170px;"><b>SAM SAMEER</b></div>'
            '<div class="nd" id="n2" style="left:1020px;top:170px;"><b>MADHU &amp; NIKHIL</b></div>'
            '<div class="nd" id="n3" style="left:260px;top:450px;"><b>SMR GAMING</b></div>'
            '<div class="nd" id="n4" style="left:1020px;top:450px;"><b>DR. BRO</b></div>',
            "const pts=[[260,170],[1020,170],[260,450],[1020,450]];"
            "document.getElementById('ls').innerHTML=pts.map((p,i)=>`<line id='l${i}' x1='640' y1='310' x2='640' y2='310'/>`).join('');"
            "window.sceneUpdate=(t)=>{const h=clamp((t-4.7)/0.3,0,1);document.getElementById('n0').style.opacity=clamp(t/0.25,0,1)*(1-h);"
            "for(let i=0;i<4;i++){const st=0.4+i*0.65;const p=easeBack(clamp((t-st)/0.45,0,1));const el=document.getElementById('n'+(i+1));el.style.opacity=clamp((t-st)/0.2,0,1)*(1-h);el.style.transform=`translate(-50%,-50%) scale(${0.65+0.35*p})`;"
            "const ln=document.getElementById('l'+i);const lp=clamp((t-st)/0.4,0,1);ln.setAttribute('x2',640+(pts[i][0]-640)*lp);ln.setAttribute('y2',310+(pts[i][1]-310)*lp);ln.style.strokeDashoffset=-t*80;ln.style.opacity=1-h;}};"
        ),
        "H04": mk("H04", "COLD OPEN // ALGORITHM TRAP",
            ".bx{position:absolute;left:38px;top:92px;width:330px;background:rgba(12,16,28,0.94);border-left:5px solid #ef4444;border-radius:14px;padding:16px;opacity:0;}",
            '<div class="bx" id="q"><div class="mono" style="font-size:11px;color:#fca5a5;">SUSPICION</div><div style="font-size:23px;font-weight:900;">ನಿಜವಾದ ಜಗಳನಾ?</div></div>'
            '<div class="bx" id="m" style="left:auto;right:38px;border-color:#fbbf24;"><div class="mono" style="font-size:11px;color:#fde68a;">MONETIZATION TRAP</div><div style="font-size:25px;font-weight:900;color:#fbbf24;">OUTRAGE = CASH-IN</div></div>',
            "window.sceneUpdate=(t)=>{const q=document.getElementById('q'),m=document.getElementById('m');q.style.opacity=clamp((t-0.1)/0.3,0,1)*(1-clamp((t-2.4)/0.3,0,1));q.style.transform='perspective(900px) rotateY(8deg)';m.style.opacity=clamp((t-2.6)/0.3,0,1);m.style.transform='perspective(900px) rotateY(-8deg)';};"
        ),
        "H05": mk("H05", "COLD OPEN // 15.4x FACT CHECK",
            ".bx{position:absolute;left:70px;right:70px;top:90px;background:rgba(10,14,24,0.93);border:1.5px solid #f97316;border-radius:18px;padding:24px;opacity:0;}"
            ".bar{height:22px;border-radius:999px;margin-top:6px;}",
            '<div class="bx" id="b"><div class="mono" style="font-size:12px;color:#fdba74;">VIEW SURGE PREVIEW</div>'
            '<div style="display:flex;justify-content:space-between;font-size:20px;font-weight:800;margin-top:10px;"><span>Serious News</span><span>292K</span></div><div class="bar" style="width:12%;background:#38bdf8;"></div>'
            '<div style="display:flex;justify-content:space-between;font-size:20px;font-weight:800;margin-top:12px;"><span>Cringe Exposé</span><span style="color:#ff5252;">4.5M (15.4x)</span></div><div class="bar" id="bf" style="width:0%;background:linear-gradient(90deg,#ef4444,#f97316);"></div></div>',
            "window.sceneUpdate=(t)=>{const bx=document.getElementById('b');bx.style.opacity=clamp((t-0.2)/0.3,0,1)*(1-clamp((t-5.5)/0.3,0,1));document.getElementById('bf').style.width=`${easeOut(clamp((t-0.8)/2.2,0,1))*94}%`;};"
        ),
        "H06_TITLE": mk("H06_TITLE", "FEATURE // FACT-CHECK INVESTIGATION",
            ".c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;perspective:1200px;background:radial-gradient(circle,rgba(35,8,12,0.58),rgba(4,6,10,0.88));}"
            ".sw{position:absolute;width:30px;height:30px;border-radius:50%;border:3px solid #fbbf24;opacity:0;}",
            '<div class="c"><div class="sw" id="sw"></div><div class="mono" style="font-size:14px;letter-spacing:3px;color:#fca5a5;">DEVAN INVESTIGATES // FACT CHECK</div>'
            '<div id="t" style="font-size:66px;font-weight:900;text-align:center;text-shadow:0 0 38px rgba(239,68,68,0.6);">ಕನ್ನಡ <span style="color:#fbbf24;">YouTube</span> ನಲ್ಲಿ ಏನಾಗ್ತಿದೆ?</div></div>',
            "window.sceneUpdate=(t)=>{const p=easeBack(clamp((t-0.1)/0.5,0,1));document.getElementById('t').style.transform=`scale(${0.72+0.28*p}) rotateX(${(1-p)*14}deg)`;"
            "const sp=clamp(t/0.9,0,1);const sw=document.getElementById('sw');sw.style.transform=`scale(${1+sp*28})`;sw.style.opacity=(1-sp)*0.8;};"
        ),
        "L01": mk("L01", "ACT 01 // THE PSYCHOLOGICAL GAME",
            ".card{position:absolute;left:36px;top:90px;width:340px;background:rgba(10,14,24,0.93);border-left:5px solid #fbbf24;border-radius:14px;padding:16px;}",
            '<div class="card" id="c"><div class="mono" style="font-size:11px;color:#fde68a;">ANCHOR // NAME IS DEVAN</div><div style="font-size:23px;font-weight:900;margin-top:4px;">ಕ್ಯಾಮೆರಾ ಹಿಂದಿನ ಮಾನಸಿಕ ಆಟ!</div></div>',
            "window.sceneUpdate=(t)=>{const c=document.getElementById('c');c.style.opacity=easeOut(clamp((t-0.2)/0.35,0,1));c.style.transform=`perspective(900px) rotateY(${8-t*0.8}deg)`;};"
        ),
        "L02": mk("L02", "ACT 01 // MORNING CONTROVERSY FEED",
            ".al{position:absolute;right:40px;top:86px;width:360px;background:rgba(15,20,34,0.93);border-right:5px solid #ef4444;border-radius:14px;padding:16px;}",
            '<div class="al" id="a"><div class="mono" style="font-size:11px;color:#fca5a5;">DAILY FEED PATTERN</div><div style="font-size:22px;font-weight:900;margin-top:4px;">ಕಣ್ಣೀರು • ಲೈವ್ ಬೈಗುಳ • ಕಾಲ್ ಲೀಕ್</div></div>',
            "window.sceneUpdate=(t)=>{document.getElementById('a').style.transform=`translateX(${(1-easeOut(clamp(t/0.4,0,1)))*60}px)`;};"
        ),
        "L03": mk("L03", "ACT 01 // WATCH-TIME ARCHITECTURE",
            ".q{position:absolute;left:36px;top:92px;width:330px;background:rgba(12,16,28,0.94);border-left:5px solid #38bdf8;border-radius:14px;padding:16px;}",
            '<div class="q" id="q"><div class="mono" style="font-size:11px;color:#7dd3fc;">CRITICAL CHECK</div><div style="font-size:23px;font-weight:900;margin-top:4px;">ವಾಚ್-ಟೈಮ್ ಕದಿಯೋ ಅಲ್ಗಾರಿದಮ್ ನಾಟಕ?</div></div>',
            "window.sceneUpdate=(t)=>{document.getElementById('q').style.transform=`perspective(900px) rotateY(8deg) scale(${0.92+0.08*easeOut(clamp(t/0.4,0,1))})`;};"
        ),
        "L04": mk("L04", "ACT 01 // WEEKLY CREATOR MATRIX",
            ".g{position:absolute;left:64px;right:64px;top:88px;display:grid;grid-template-columns:repeat(3,1fr);gap:14px;}"
            ".c{background:rgba(12,18,32,0.92);border:1.5px solid #f43f5e;border-radius:14px;padding:14px;text-align:center;opacity:0;}",
            '<div class="g"><div class="c" id="c0"><b>Sam Sameer</b><br/><span class="mono" style="font-size:12px;color:#fda4af;">114 Cr Views</span></div>'
            '<div class="c" id="c1"><b>Madhu &amp; Nikhil</b><br/><span class="mono" style="font-size:12px;color:#fda4af;">2.84M Peak</span></div>'
            '<div class="c" id="c2"><b>SMR Gaming</b><br/><span class="mono" style="font-size:12px;color:#fda4af;">501K Live War</span></div>'
            '<div class="c" id="c3" style="border-color:#fbbf24;"><b>Dhootha Sameer MD</b><br/><span class="mono" style="font-size:12px;color:#fde68a;">4.5M Exposé</span></div>'
            '<div class="c" id="c4" style="border-color:#38bdf8;"><b>Dr. Bro</b><br/><span class="mono" style="font-size:12px;color:#7dd3fc;">3.43M Fallout</span></div>'
            '<div class="c" id="c5"><b>WEEKLY LOOP</b><br/><span class="mono" style="font-size:12px;color:#ff5252;">EVERY 7 DAYS</span></div></div>',
            "window.sceneUpdate=(t)=>{for(let i=0;i<6;i++){const p=easeBack(clamp((t-(0.3+i*0.9))/0.4,0,1));const el=document.getElementById('c'+i);el.style.opacity=clamp((t-(0.3+i*0.9))/0.25,0,1)*(1-clamp((t-6.2)/0.3,0,1));el.style.transform=`scale(${0.8+0.2*p})`;}};"
        ),
        "L05": mk("L05", "ACT 01 // CLICKBAIT SPIKE VERIFIED",
            ".bx{position:absolute;left:36px;top:92px;width:350px;background:rgba(12,16,28,0.94);border:1.5px solid #fbbf24;border-radius:16px;padding:20px;}"
            ".big{font-size:58px;font-weight:900;color:#fbbf24;line-height:1.1;}",
            '<div class="bx" id="b"><div class="mono" style="font-size:11px;color:#fde68a;">CLICKBAIT PAYOFF</div><div class="big mono" id="n">0.00M</div><div style="font-size:18px;font-weight:800;margin-top:6px;">ಕಣ್ಣೀರಿನ ಟೈಟಲ್‌ಗೆ ವ್ಯೂಸ್ ಮಳೆ!</div></div>',
            "window.sceneUpdate=(t)=>{document.getElementById('n').innerText=`${(easeOut(clamp((t-0.3)/2.0,0,1))*2.84).toFixed(2)}M`;document.getElementById('b').style.transform='perspective(900px) rotateY(8deg)';};"
        ),
        "L06": mk("L06", "ACT 01 // CASE FILE @DHOOTHA",
            ".bx{position:absolute;left:48px;top:88px;width:400px;background:rgba(12,16,28,0.93);border-left:5px solid #ef4444;border-radius:14px;padding:18px;}",
            '<div class="bx" id="b"><div class="mono" style="font-size:11px;color:#fca5a5;">CASE FILE // BACK-TO-BACK EXPOSÉS</div><div style="font-size:26px;font-weight:900;margin-top:6px;">@Dhootha ಯಾಕೆ ವ್ಲಾಗರ್ಸ್ ಮೇಲೇನೆ ಫೋಕಸ್?</div></div>',
            "window.sceneUpdate=(t)=>{document.getElementById('b').style.transform=`translateY(${Math.sin(t*2)*4}px)`;};"
        ),
        "L07": mk("L07", "ACT 01 // FORENSIC VIEW AUDIT (15.4x)",
            ".dim{position:absolute;inset:0;background:rgba(6,9,16,0.72);}"
            ".brd{position:absolute;left:56px;right:56px;top:86px;bottom:105px;display:grid;grid-template-columns:1.25fr 0.85fr;gap:22px;perspective:1100px;}"
            ".pn{background:rgba(12,17,30,0.94);border:1px solid rgba(255,255,255,0.16);border-radius:18px;padding:22px;display:flex;flex-direction:column;justify-content:center;}"
            ".tr{height:18px;background:rgba(255,255,255,0.08);border-radius:999px;overflow:hidden;margin:6px 0 14px 0;}"
            ".fc{height:100%;background:linear-gradient(90deg,#38bdf8,#6366f1);}.fh{height:100%;background:linear-gradient(90deg,#ef4444,#f97316);}",
            '<div class="dim" id="dm"></div><div class="brd" id="br"><div class="pn" style="transform:rotateY(4deg);">'
            '<div style="display:flex;justify-content:space-between;font-weight:800;"><span>ಬಿಡದಿ Land Mafia?</span><span>292K</span></div><div class="tr"><div class="fc" id="b1" style="width:0%;"></div></div>'
            '<div style="display:flex;justify-content:space-between;font-weight:800;"><span>PSI Scam / ಇತಿಹಾಸ</span><span>454K</span></div><div class="tr"><div class="fc" id="b2" style="width:0%;"></div></div>'
            '<div style="display:flex;justify-content:space-between;font-weight:800;"><span>STOP THIS NONSENSE</span><span style="color:#fbbf24;">2.8M</span></div><div class="tr"><div class="fh" id="b3" style="width:0%;"></div></div>'
            '<div style="display:flex;justify-content:space-between;font-weight:800;"><span>ಬೋಗಸ್ Vloggers Exposed</span><span style="color:#ff5252;">4.5M</span></div><div class="tr"><div class="fh" id="b4" style="width:0%;"></div></div>'
            '</div><div class="pn" style="transform:rotateY(-5deg);border-color:#f97316;text-align:center;"><div class="mono" style="font-size:12px;color:#fdba74;">SURGE RATIO</div>'
            '<div class="mono" id="mx" style="font-size:78px;font-weight:900;color:#fb923c;">0.0x</div><div style="font-size:20px;font-weight:800;">ಹೆಚ್ಚು ವೀಕ್ಷಣೆಗಳು!</div></div></div>',
            "window.sceneUpdate=(t)=>{const hd=1-clamp((t-6.8)/0.35,0,1);document.getElementById('dm').style.opacity=hd;document.getElementById('br').style.opacity=hd;"
            "document.getElementById('b1').style.width=`${easeOut(clamp((t-0.8)/0.8,0,1))*7}%`;"
            "document.getElementById('b2').style.width=`${easeOut(clamp((t-1.6)/0.8,0,1))*11}%`;"
            "document.getElementById('b3').style.width=`${easeOut(clamp((t-2.8)/0.8,0,1))*62}%`;"
            "document.getElementById('b4').style.width=`${easeOut(clamp((t-3.6)/0.8,0,1))*96}%`;"
            "document.getElementById('mx').innerText=`${(easeOut(clamp((t-4.0)/1.4,0,1))*15.4).toFixed(1)}x`;};"
        ),
        "L08": mk("L08", "ACT 02 // THE OUTRAGE ECONOMY CYCLE",
            ".g{position:absolute;left:56px;right:56px;top:120px;display:grid;grid-template-columns:repeat(4,1fr);gap:18px;}"
            ".s{background:rgba(12,18,32,0.93);border:2px solid #38bdf8;border-radius:16px;padding:20px;text-align:center;opacity:0;}",
            '<div class="g">'
            '<div class="s" id="s0" style="border-color:#fb7185;"><div class="mono" style="font-size:12px;color:#fda4af;">01 TRIGGER</div><h3 style="margin-top:8px;">Cringe / Flex</h3></div>'
            '<div class="s" id="s1" style="border-color:#f97316;"><div class="mono" style="font-size:12px;color:#fdba74;">02 COUNTER</div><h3 style="margin-top:8px;">Roast Exposé</h3></div>'
            '<div class="s" id="s2" style="border-color:#eab308;"><div class="mono" style="font-size:12px;color:#fde047;">03 FUEL</div><h3 style="margin-top:8px;">Toxic Fan War</h3></div>'
            '<div class="s" id="s3" style="border-color:#22c55e;"><div class="mono" style="font-size:12px;color:#6ee7b7;">04 REWARD</div><h3 style="margin-top:8px;">15x Push</h3></div></div>',
            "window.sceneUpdate=(t)=>{for(let i=0;i<4;i++){const st=0.3+i*1.1;const p=easeBack(clamp((t-st)/0.45,0,1));const el=document.getElementById('s'+i);el.style.opacity=clamp((t-st)/0.25,0,1)*(1-clamp((t-5.6)/0.3,0,1));el.style.transform=`translateY(${(1-p)*22}px) scale(${0.86+0.14*p})`;}};"
        ),
        "L09": mk("L09", "ACT 02 // VIEWS WAR DUEL (3.0M vs 1.95M)",
            ".l{position:absolute;left:40px;top:92px;width:360px;background:rgba(12,16,28,0.93);border-left:5px solid #ef4444;border-radius:14px;padding:18px;opacity:0;}"
            ".r{position:absolute;right:40px;top:92px;width:360px;background:rgba(12,16,28,0.93);border-right:5px solid #38bdf8;border-radius:14px;padding:18px;text-align:right;opacity:0;}",
            '<div class="l" id="l"><div class="mono" style="font-size:11px;color:#fca5a5;">DHOOTHA // END OF DEBATE</div><div class="mono" style="font-size:44px;font-weight:900;color:#ff5252;">3.0M</div></div>'
            '<div class="r" id="r"><div class="mono" style="font-size:11px;color:#7dd3fc;">SAM SAMEER // REPLY</div><div class="mono" style="font-size:44px;font-weight:900;color:#38bdf8;">1.95M</div></div>',
            "window.sceneUpdate=(t)=>{const l=document.getElementById('l'),r=document.getElementById('r');l.style.opacity=easeOut(clamp((t-0.2)/0.4,0,1));l.style.transform='perspective(900px) rotateY(8deg)';r.style.opacity=easeOut(clamp((t-2.4)/0.4,0,1));r.style.transform='perspective(900px) rotateY(-8deg)';};"
        ),
        "L10": mk("L10", "ACT 02 // CONTROVERSY IS OXYGEN",
            ".bx{position:absolute;left:70px;right:70px;top:96px;background:rgba(12,16,28,0.92);border:1.5px solid #f59e0b;border-radius:18px;padding:24px 32px;display:flex;justify-content:space-between;align-items:center;}",
            '<div class="bx" id="b"><div><div class="mono" style="font-size:12px;color:#fde68a;">FALLOUT RECEIPT</div><div style="font-size:27px;font-weight:900;margin-top:4px;">Dr. Bro (3.43M) + Shravan (1.45M) • SMR (501K)</div></div>'
            '<div class="mono" id="n" style="font-size:58px;font-weight:900;color:#fbbf24;">0.00M</div></div>',
            "window.sceneUpdate=(t)=>{document.getElementById('n').innerText=`${(easeOut(clamp((t-0.5)/2.2,0,1))*4.88).toFixed(2)}M`;document.getElementById('b').style.opacity=1-clamp((t-5.8)/0.3,0,1);};"
        ),
        "L11": mk("L11", "ACT 03 // VERIFIED POLICE FIRs",
            ".g{position:absolute;left:56px;right:56px;top:90px;display:grid;grid-template-columns:1fr 1fr;gap:16px;}"
            ".c{background:rgba(14,18,30,0.93);border-left:5px solid #ef4444;border-radius:12px;padding:16px 20px;opacity:0;}",
            '<div class="g">'
            '<div class="c" id="f0"><div class="mono" style="font-size:11px;color:#fca5a5;">YESHWANTHPUR PS FIR</div><h3>Arun Katare — ಹೂಡಿಕೆ ವಂಚನೆ</h3></div>'
            '<div class="c" id="f1"><div class="mono" style="font-size:11px;color:#fca5a5;">HAL POLICE ARREST</div><h3>Sonu Shetty — ಬ್ಯಾಂಕ್ ದಾಂಧಲೆ ಕೇಸ್</h3></div>'
            '<div class="c" id="f2"><div class="mono" style="font-size:11px;color:#fca5a5;">DHARMASTHALA / MYSURU</div><h3>Sameer MD &amp; Nikhil FIRs</h3></div>'
            '<div class="c" id="f3"><div class="mono" style="font-size:11px;color:#fca5a5;">WILDLIFE ACT FIR</div><h3>@sg_malenadu — ಕಾಳಿ ಟೈಗರ್ ರಿಸರ್ವ್</h3></div></div>',
            "window.sceneUpdate=(t)=>{for(let i=0;i<4;i++){const st=0.3+i*1.35;const p=easeOut(clamp((t-st)/0.4,0,1));const el=document.getElementById('f'+i);el.style.opacity=p*(1-clamp((t-6.2)/0.3,0,1));el.style.transform=`translateX(${(1-p)*-24}px)`;}};"
        ),
        "L12": mk("L12", "ACT 03 // YOUTUBE Q3 2026 CRACKDOWN",
            ".bx{position:absolute;left:42px;top:92px;width:410px;background:rgba(12,16,28,0.94);border:1.5px solid #ef4444;border-radius:16px;padding:22px;}",
            '<div class="bx" id="b"><div class="mono" style="font-size:12px;color:#fca5a5;">YOUTUBE INDIA REMOVAL // Q3 2026</div>'
            '<div class="mono" id="n" style="font-size:66px;font-weight:900;color:#ff4d4d;">0.00M</div>'
            '<div style="font-size:21px;font-weight:800;">ಡಿಲೀಟ್ ಆದ ವಿಡಿಯೋಗಳು — ವಿಶ್ವದಲ್ಲೇ ನಂ.1!</div></div>',
            "window.sceneUpdate=(t)=>{document.getElementById('n').innerText=`${(easeOut(clamp((t-0.4)/2.2,0,1))*3.68).toFixed(2)}M`;document.getElementById('b').style.transform='perspective(900px) rotateY(7deg)';};"
        ),
        "L13": mk("L13", "ACT 04 // THE PSYCHOLOGY MIRROR",
            ".g{position:absolute;left:56px;right:56px;top:96px;display:grid;grid-template-columns:repeat(3,1fr);gap:20px;perspective:1100px;}"
            ".c{background:rgba(12,18,32,0.94);border-top:4px solid #f43f5e;border-radius:16px;padding:22px;height:260px;opacity:0;}",
            '<div class="g">'
            '<div class="c" id="p0"><div class="mono" style="font-size:11px;color:#fda4af;">01 PARASOCIAL BOND</div><h2 style="margin-top:8px;">"ನಮ್ಮ ಅಣ್ಣ" ಭ್ರಮೆ</h2><p style="margin-top:10px;color:#cbd5e1;">ಒನ್-ಸೈಡೆಡ್ ಎಮೋಷನಲ್ ಬಾಂಧವ್ಯ</p></div>'
            '<div class="c" id="p1" style="border-color:#f59e0b;"><div class="mono" style="font-size:11px;color:#fde68a;">02 ECHO CHAMBER</div><h2 style="margin-top:8px;">ಕುರುಡು ಟ್ರೋಲ್ ಆರ್ಮಿ</h2><p style="margin-top:10px;color:#cbd5e1;">ಪ್ರಶ್ನೆ ಇಲ್ಲದೆ ದಾಳಿ ಮಾಡುವುದು</p></div>'
            '<div class="c" id="p2" style="border-color:#10b981;"><div class="mono" style="font-size:11px;color:#6ee7b7;">03 DOPAMINE TRAP</div><h2 style="margin-top:8px;">Rage-Bait ಚಟ</h2><p style="margin-top:10px;color:#cbd5e1;">ಜಗಳವೇ ಮನರಂಜನೆಯಾಗುವುದು</p></div></div>',
            "window.sceneUpdate=(t)=>{for(let i=0;i<3;i++){const p=easeOut(clamp((t-(0.3+i*1.2))/0.45,0,1));const el=document.getElementById('p'+i);el.style.opacity=p*(1-clamp((t-5.8)/0.3,0,1));el.style.transform=`rotateY(${(i-1)*-7+Math.sin(t*1.5+i)*2}deg)`;}};"
        ),
        "L14": mk("L14", "ACT 04 // REAL-WORLD HARM ON VIEWERS",
            ".st{position:absolute;right:48px;top:92px;width:480px;display:flex;flex-direction:column;gap:14px;}"
            ".c{background:rgba(12,17,30,0.93);border-left:5px solid #fbbf24;border-radius:12px;padding:16px 20px;opacity:0;}",
            '<div class="st">'
            '<div class="c" id="h0"><h3>1. Materialism &amp; ಆರ್ಥಿಕ ಒತ್ತಡ (FOMO)</h3></div>'
            '<div class="c" id="h1" style="border-color:#ef4444;"><h3>2. ಹೂಡಿಕೆ ಸ್ಕ್ಯಾಮ್ ಅಪಾಯ</h3></div>'
            '<div class="c" id="h2" style="border-color:#38bdf8;"><h3>3. ನಿತ್ಯ ಜೀವನದಲ್ಲಿ ಅಸಹನೆ</h3></div></div>',
            "window.sceneUpdate=(t)=>{for(let i=0;i<3;i++){const st=0.3+i*1.5;const p=easeOut(clamp((t-st)/0.45,0,1));const el=document.getElementById('h'+i);el.style.opacity=p*(1-clamp((t-6.2)/0.3,0,1));el.style.transform=`translateX(${(1-p)*45}px)`;}};"
        ),
        "L15": mk("L15", "ACT 04 // REALITY CHECK",
            ".bx{position:absolute;right:36px;top:92px;width:360px;background:rgba(12,16,28,0.94);border-right:6px solid #f59e0b;border-radius:16px;padding:22px;text-align:right;}",
            '<div class="bx" id="b"><div class="mono" style="font-size:11px;color:#fde68a;">CIVIC PRIORITIES</div><div style="font-size:24px;font-weight:900;margin-top:6px;">ಉದ್ಯೋಗ • ನೀರು • ಟ್ರಾಫಿಕ್ ಮರೆತು ಸ್ಕ್ರಿಪ್ಟೆಡ್ ಡ್ರಾಮಾ ನೋಡ್ತಿದ್ದೀವಾ?</div></div>',
            "window.sceneUpdate=(t)=>{document.getElementById('b').style.transform=`perspective(900px) rotateY(${-8+Math.sin(t*2)*1.5}deg)`;};"
        ),
        "L16": mk("L16", "ACT 05 // MEDIA LITERACY CURE",
            ".g{position:absolute;left:56px;right:56px;top:126px;display:grid;grid-template-columns:repeat(3,1fr);gap:20px;}"
            ".c{background:rgba(12,20,30,0.94);border-top:4px solid #10b981;border-radius:16px;padding:22px;opacity:0;}",
            '<div class="g">'
            '<div class="c" id="c0"><div class="mono" style="font-size:12px;color:#6ee7b7;">STEP 01</div><h3 style="margin-top:8px;">ಶೇರ್ ಮಾಡೋ ಮುನ್ನ ಯೋಚಿಸಿ</h3></div>'
            '<div class="c" id="c1"><div class="mono" style="font-size:12px;color:#6ee7b7;">STEP 02</div><h3 style="margin-top:8px;">ಮೂಲ ದಾಖಲೆ ಚೆಕ್ ಮಾಡಿ</h3></div>'
            '<div class="c" id="c2"><div class="mono" style="font-size:12px;color:#6ee7b7;">STEP 03</div><h3 style="margin-top:8px;">ಕ್ವಾಲಿಟಿ ಕಂಟೆಂಟ್ ಬೆಂಬಲಿಸಿ</h3></div></div>',
            "window.sceneUpdate=(t)=>{for(let i=0;i<3;i++){const st=0.3+i*1.2;const p=easeBack(clamp((t-st)/0.45,0,1));const el=document.getElementById('c'+i);el.style.opacity=clamp((t-st)/0.25,0,1)*(1-clamp((t-5.2)/0.3,0,1));el.style.transform=`scale(${0.86+0.14*p})`;}};"
        ),
        "L17": mk("L17", "OUTRO // VIEWER POWER",
            ".seal{position:absolute;left:36px;top:92px;width:340px;background:rgba(10,16,26,0.94);border-left:5px solid #10b981;border-radius:14px;padding:18px;opacity:0;}",
            '<div class="seal" id="s"><div class="mono" style="font-size:11px;color:#6ee7b7;">FINAL SIGN-OFF</div><div style="font-size:26px;font-weight:900;margin-top:4px;color:#fbbf24;">ದೇವನ್ (NAME IS DEVAN)<br/>ಜೈ ಕರ್ನಾಟಕ!</div></div>',
            "window.sceneUpdate=(t)=>{const s=document.getElementById('s');s.style.opacity=easeOut(clamp((t-0.2)/0.4,0,1))*(1-clamp((t-8.5)/1.5,0,1));s.style.transform='perspective(900px) rotateY(8deg)';};"
        ),
    }
