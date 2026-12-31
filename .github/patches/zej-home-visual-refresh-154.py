from pathlib import Path
import re, subprocess, tempfile

TARGET = Path("project/native-android/app/src/main/assets/index.html")
MARKER = "ZEJ_HOME_VISUAL_REFRESH_154"
html = TARGET.read_text(encoding="utf-8")

if MARKER in html:
    raise SystemExit("1.0.154 visual patch already applied")
for token in ['id="homeWeatherCard"', 'id="miniCalendar"', 'id="fullCalendar"', 'id="homeNotes"']:
    if token not in html:
        raise SystemExit("Required home/calendar anchor missing: " + token)

# Remove only the visible mini-calendar card. Keep its empty target so legacy
# renderAll() calls remain harmless; the full calendar page remains untouched.
mini = re.compile(
    r'<div class="panel">\s*<h3>🗓\s*تقویم کوچک</h3>\s*<div id="miniCalendar"></div>\s*</div>',
    re.S
)
html, count = mini.subn('<div id="miniCalendar" style="display:none!important" aria-hidden="true"></div>', html, count=1)
if count != 1:
    raise SystemExit("Could not safely locate the exact mini-calendar home card")
if 'id="fullCalendar"' not in html or 'id="calendar"' not in html:
    raise SystemExit("Full calendar page unexpectedly missing")

# Make weather card visible even before data arrives, with a readable empty state.
html = html.replace(
    '<section id="homeWeatherCard" class="home-weather-card" style="display:none" aria-live="polite">',
    '<section id="homeWeatherCard" class="home-weather-card" style="display:block!important" aria-live="polite">',
    1
)
CSS = r"""
/* ZEJ_HOME_VISUAL_REFRESH_154: weather visibility + clearer typography */
#home #homeWeatherCard{
 display:block!important;visibility:visible!important;opacity:1!important;
 position:relative!important;width:100%;height:auto!important;min-height:0!important;
 overflow:visible!important;clip:auto!important;content-visibility:visible!important;
 margin:0 0 20px!important;direction:rtl;isolation:isolate
}
#home #homeWeatherCard .weather-current,
#home #homeWeatherCard .home-weather-empty{
 display:flex!important;visibility:visible!important;opacity:1!important;
 box-sizing:border-box;width:100%;min-height:132px;align-items:center;
 justify-content:space-between;gap:14px;padding:19px!important;
 border-radius:23px!important;
 border:1px solid color-mix(in srgb,var(--accent) 26%,transparent)!important;
 background:linear-gradient(135deg,color-mix(in srgb,var(--surface) 82%,#9bcbd9 18%),var(--surface) 82%)!important;
 color:var(--ink)!important;
 box-shadow:0 11px 28px rgba(20,32,48,.11),inset 0 1px 0 rgba(255,255,255,.62)!important
}
#home #homeWeatherCard .weather-current>div:first-child{min-width:0;flex:1}
#home #homeWeatherCard .weather-current>div:first-child>div:first-child{
 font-size:14px!important;font-weight:900!important;opacity:1!important;color:var(--ink)!important
}
#home #homeWeatherCard .weather-temp{
 font-size:clamp(42px,11vw,54px)!important;font-weight:900!important;
 line-height:1.22!important;letter-spacing:-1px;color:var(--accent)!important
}
#home #homeWeatherCard .weather-current b{
 display:block;margin-top:3px;font-size:16px!important;font-weight:900!important;
 line-height:1.8;color:var(--ink)!important
}
#home #homeWeatherCard .weather-current>div:first-child>div:last-child{
 font-size:13px!important;font-weight:700;line-height:1.9;color:var(--muted)!important
}
#home #homeWeatherCard .weather-current>div:last-child{
 flex:0 0 auto;font-size:clamp(52px,14vw,66px)!important;line-height:1!important;
 filter:drop-shadow(0 5px 8px rgba(30,60,80,.14))
}
#home #homeWeatherCard .home-weather-meta{
 display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));
 gap:8px!important;margin-top:10px!important
}
#home #homeWeatherCard .home-weather-meta span{
 display:flex;align-items:center;justify-content:center;min-height:40px;
 box-sizing:border-box;padding:8px 10px!important;border-radius:14px!important;
 background:color-mix(in srgb,var(--surface) 84%,var(--accent) 16%)!important;
 color:var(--ink)!important;font-size:13px!important;font-weight:800!important;
 line-height:1.7;text-align:center;
 border:1px solid color-mix(in srgb,var(--accent) 17%,transparent)
}
#home #homeWeatherCard .home-weather-empty{
 align-items:flex-start;justify-content:center;gap:9px;
 background:linear-gradient(125deg,#e6f1f3,#f8f0df)!important;color:#263c46!important
}
#home #homeWeatherCard .home-weather-empty strong{font-size:16px;font-weight:900;line-height:1.9}
#home #homeWeatherCard .home-weather-empty span{font-size:14px;line-height:2;color:#354b54!important}
#home #homeWeatherCard .home-weather-empty .btn{min-height:44px;font-size:14px;font-weight:900}
#home .season-greeting{
 width:100%;max-width:none;box-sizing:border-box;justify-content:flex-start;
 padding:11px 14px;margin:5px 0 17px;border-radius:17px;
 font-size:14px!important;font-weight:800;line-height:1.9
}
#home .stat{padding:16px 9px 14px}
#home .stat strong{font-size:clamp(23px,6vw,28px);line-height:1.55}
#home .stat span{font-size:12px;line-height:1.9;font-weight:800}
#home .desk-title h3,#home .layout .panel>h3{font-size:16px;line-height:1.95}
#home .desk-title small{font-size:12px;line-height:1.9}
#home #homeNotes{font-size:14px;line-height:1.9}
#home #dailyQuote{font-size:14px;line-height:2}
@media(max-width:600px){
 #home #homeWeatherCard .weather-current,#home #homeWeatherCard .home-weather-empty{min-height:122px;padding:15px!important;gap:10px}
 #home #homeWeatherCard .weather-current b{font-size:15px!important}
 #home #homeWeatherCard .weather-current>div:last-child{font-size:52px!important}
 #home #homeWeatherCard .home-weather-meta span{font-size:12px!important;min-height:39px}
 #home .stat span{font-size:11px}
 #home .desk-title h3,#home .layout .panel>h3{font-size:15px}
}
"""
if "</head>" not in html:
    raise SystemExit("HTML head closing tag not found")
html = html.replace("</head>", '<style id="zej-home-visual-refresh-154">' + MARKER + CSS + "</style></head>", 1)

# Structural safety: preserve all application scripts and full calendar container.
assert html.count('id="homeWeatherCard"') == 1
assert html.count('id="miniCalendar"') == 1
assert html.count('id="fullCalendar"') == 1
assert html.count('id="calendar"') == 1
for i, src in enumerate(re.findall(r"<script\b[^>]*>([\s\S]*?)</script>", html, re.I)):
    if not src.strip(): continue
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as f:
        f.write(src); f.flush()
        result = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
        if result.returncode:
            raise SystemExit(f"Inline JavaScript syntax error in script {i}: {result.stderr}")
TARGET.write_text(html, encoding="utf-8")
print("ZEJ_HOME_VISUAL_REFRESH_154_APPLIED; weather visible, mini-calendar hidden on home, full calendar retained")
