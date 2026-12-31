from pathlib import Path
import re, subprocess, tempfile

TARGET = Path("project/native-android/app/src/main/assets/index.html")
MARKER = "ZEJ_HOME_VISUAL_REFRESH_153"

CSS = r"""
/* ZEJ_HOME_VISUAL_REFRESH_153: presentation-only home screen refinement */
#home{direction:rtl}
#home .season-greeting{
  display:flex;align-items:center;gap:8px;width:fit-content;max-width:100%;box-sizing:border-box;
  margin:4px 2px 15px;padding:8px 13px;border:1px solid color-mix(in srgb,var(--accent) 20%,transparent);
  border-radius:999px;background:color-mix(in srgb,var(--surface) 88%,var(--accent) 12%);
  color:var(--ink);font-size:12px;font-weight:700;line-height:1.7
}
#home .season-greeting:before{content:"✦";color:var(--accent);font-size:14px}
#home .season-slider{
  height:clamp(190px,43vw,270px);margin-bottom:13px;border-radius:25px;
  border:1px solid color-mix(in srgb,var(--accent) 22%,transparent);
  box-shadow:0 14px 34px rgba(20,32,48,.14),inset 0 1px 0 rgba(255,255,255,.35)
}
#home .season-slider:after{background:linear-gradient(180deg,rgba(9,18,29,.02) 20%,rgba(9,18,29,.10) 48%,rgba(9,18,29,.68) 100%)}
#home .season-caption{right:18px;left:18px;bottom:17px;z-index:8;text-align:right}
#home .season-caption strong{font-size:16px;font-weight:900;text-shadow:0 2px 12px rgba(0,0,0,.45)}
#home .season-caption small{font-size:12px;line-height:1.8;text-shadow:0 1px 8px rgba(0,0,0,.45)}
#home .season-dots{bottom:12px;left:14px;right:auto;z-index:9}
#home .home-weather-card{margin:0 0 17px}
#home .home-weather-card .weather-current,#home .home-weather-card .home-weather-empty{
  border-radius:22px!important;border:1px solid color-mix(in srgb,var(--accent) 22%,transparent)!important;
  background:linear-gradient(135deg,color-mix(in srgb,var(--surface) 95%,var(--accent) 5%),var(--surface))!important;
  box-shadow:0 10px 26px rgba(20,32,48,.08),inset 0 1px 0 rgba(255,255,255,.38)!important
}
#home .stats{gap:10px;margin:0 0 18px}
#home .stat{
  position:relative;overflow:hidden;min-width:0;padding:15px 8px 13px;
  border:1px solid color-mix(in srgb,var(--accent) 18%,transparent)!important;border-radius:20px!important;
  background:linear-gradient(155deg,var(--surface),color-mix(in srgb,var(--surface) 90%,var(--accent) 10%))!important;
  box-shadow:0 9px 23px rgba(20,32,48,.075),inset 0 1px 0 rgba(255,255,255,.45)!important;text-align:center
}
#home .stat:before{content:"";position:absolute;inset:0 0 auto;height:3px;background:linear-gradient(90deg,transparent,var(--accent),transparent);opacity:.7}
#home .stat strong{font-size:clamp(20px,5.6vw,25px);font-weight:900;line-height:1.5;color:var(--accent)}
#home .stat span{display:block;font-size:11px;font-weight:700;line-height:1.7;color:var(--muted)}
#home .layout{gap:14px;align-items:start}
#home .layout>.panel,#home .layout>div>.panel{
  padding:17px;border:1px solid color-mix(in srgb,var(--accent) 17%,transparent)!important;border-radius:23px!important;
  background:linear-gradient(145deg,var(--surface),color-mix(in srgb,var(--surface) 96%,var(--accent) 4%))!important;
  box-shadow:0 11px 28px rgba(20,32,48,.07),inset 0 1px 0 rgba(255,255,255,.4)!important
}
#home .desk-title{align-items:flex-start;margin-bottom:15px}
#home .desk-title h3,#home .layout .panel>h3{font-size:15px;font-weight:900;line-height:1.8;color:var(--ink)}
#home .desk-title small{max-width:130px;font-size:10px;line-height:1.7}
#home #homeNotes,#home #miniCalendar,#home #dailyQuote{border-radius:16px}
#home .layout .panel h3{margin-bottom:12px}
@media(max-width:600px){
  #home .season-slider{height:205px;border-radius:22px}
  #home .season-caption{right:14px;bottom:15px}
  #home .season-caption strong{font-size:14px}
  #home .season-caption small{font-size:11px}
  #home .stats{gap:7px}
  #home .stat{padding:13px 5px 11px;border-radius:17px!important}
  #home .stat span{font-size:10px}
  #home .layout{gap:10px}
  #home .layout>.panel,#home .layout>div>.panel{padding:14px;border-radius:20px!important}
}
@media(prefers-reduced-motion:reduce){#home .season-slider,#home .stat,#home .layout .panel{transition:none!important}}
"""

if not TARGET.exists():
    raise SystemExit("APK-extracted Zej index.html was not found")
html = TARGET.read_text(encoding="utf-8")
if MARKER in html:
    raise SystemExit("Home visual refresh already exists; refusing duplicate injection")
required = ['id="home"', 'id="seasonSlider"', 'class="stats"', 'class="layout"', 'id="homeNotes"']
missing = [token for token in required if token not in html]
if missing:
    raise SystemExit("Unexpected home layout; missing required anchors: " + ", ".join(missing))
if "</head>" not in html:
    raise SystemExit("HTML head closing tag not found")
html = html.replace("</head>", '<style id="zej-home-visual-refresh-153">' + MARKER + CSS + "</style></head>", 1)
if html.count('id="home"') != 1 or html.count('id="seasonSlider"') != 1:
    raise SystemExit("Home structure changed unexpectedly")
for i, src in enumerate(re.findall(r"<script\b[^>]*>([\s\S]*?)</script>", html, re.I)):
    if not src.strip():
        continue
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as f:
        f.write(src)
        f.flush()
        result = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
        if result.returncode:
            raise SystemExit(f"Inline JavaScript syntax error in script {i}: {result.stderr}")
TARGET.write_text(html, encoding="utf-8")
print("ZEJ_HOME_VISUAL_REFRESH_153_APPLIED; HTML CONTENT AND ALL APP BEHAVIOR PRESERVED")
