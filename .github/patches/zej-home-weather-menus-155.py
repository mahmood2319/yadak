from pathlib import Path
import re, subprocess, tempfile

TARGET = Path("project/native-android/app/src/main/assets/index.html")
MARKER = "ZEJ_HOME_WEATHER_MENUS_155"
html = TARGET.read_text(encoding="utf-8")
if MARKER in html:
    raise SystemExit("Patch already applied")
for token in ['id="homeWeatherCard"', 'id="miniCalendar"', 'id="fullCalendar"', 'id="calendar"', '<nav class="tabs"', 'id="more"', 'class="more-grid"', 'class="more-item"']:
    if token not in html:
        raise SystemExit("Required anchor missing: " + token)

header = re.search(r'<header\\b[\\s\\S]*?</header>', html, re.I)
if not header:
    raise SystemExit("Header block missing")
header_before = header.group(0)

mini = re.compile(r'<div class="panel">\\s*<h3>🗓\\s*تقویم کوچک</h3>\\s*<div id="miniCalendar"></div>\\s*</div>', re.S)
html, count = mini.subn('<div id="miniCalendar" hidden aria-hidden="true"></div>', html, count=1)
if count != 1:
    raise SystemExit("Exact mini-calendar card not found")
if 'id="fullCalendar"' not in html or 'id="calendar"' not in html:
    raise SystemExit("Full calendar unexpectedly missing")

CSS = r"""
/* ZEJ_HOME_WEATHER_MENUS_155 — strictly scoped; no header selectors */
#home #homeWeatherCard .weather-current{
 box-sizing:border-box;min-height:142px;padding:18px 17px!important;gap:14px;
 border:1px solid rgba(120,150,175,.22);border-radius:23px!important;
 background:linear-gradient(135deg,#eaf5fb 0%,#f9f4e7 100%);
 box-shadow:0 10px 25px rgba(25,48,70,.12),inset 0 1px 0 rgba(255,255,255,.72)
}
#home #homeWeatherCard .weather-current[data-night="1"]{
 background:linear-gradient(135deg,#101b35 0%,#1b3152 58%,#263e60 100%)!important;
 border-color:rgba(151,183,222,.25)!important;color:#f2f6ff!important;
 box-shadow:0 12px 28px rgba(8,17,35,.28),inset 0 1px 0 rgba(255,255,255,.08)!important
}
#home #homeWeatherCard .weather-current[data-night="1"]>div:first-child>div:first-child,
#home #homeWeatherCard .weather-current[data-night="1"] b,
#home #homeWeatherCard .weather-current[data-night="1"]>div:first-child>div:last-child{color:#edf4ff!important;opacity:1!important}
#home #homeWeatherCard .weather-temp{font-size:clamp(42px,11vw,54px)!important;font-weight:900!important;line-height:1.2!important;color:#245f88!important}
#home #homeWeatherCard .weather-current[data-night="1"] .weather-temp{color:#f5d98f!important}
#home #homeWeatherCard .weather-current b{display:block;font-size:16px!important;font-weight:900!important;line-height:1.8}
#home #homeWeatherCard .weather-current>div:first-child>div:first-child{font-size:14px!important;font-weight:900!important}
#home #homeWeatherCard .weather-current>div:first-child>div:last-child{font-size:13px!important;line-height:1.8}
#home #homeWeatherCard .weather-current>div:last-child{font-size:clamp(54px,14vw,68px)!important;filter:drop-shadow(0 5px 8px rgba(20,50,75,.18))}
#home #homeWeatherCard .weather-current:before{opacity:.78}
#home #homeWeatherCard .weather-current[data-effect="rain"]:before{
 background:repeating-linear-gradient(108deg,transparent 0 13px,rgba(49,126,174,.52) 14px 16px,transparent 17px 29px),repeating-linear-gradient(108deg,transparent 0 26px,rgba(91,163,201,.34) 27px 28px,transparent 29px 43px)!important;
 animation:zejWeatherRain 1s linear infinite!important;opacity:.82!important
}
#home #homeWeatherCard .weather-current[data-night="1"][data-effect="rain"]:before,
#home #homeWeatherCard .weather-current[data-night="1"][data-effect="storm"]:before{
 background:repeating-linear-gradient(108deg,transparent 0 13px,rgba(171,211,244,.58) 14px 16px,transparent 17px 29px),repeating-linear-gradient(108deg,transparent 0 26px,rgba(129,181,224,.36) 27px 28px,transparent 29px 43px)!important
}
#home #homeWeatherCard .weather-current:after{content:"";position:absolute;inset:-25%;z-index:1;pointer-events:none;opacity:0}
#home #homeWeatherCard .weather-current[data-effect="rain"]:after,
#home #homeWeatherCard .weather-current[data-effect="storm"]:after{
 opacity:.62;background:repeating-linear-gradient(102deg,transparent 0 22px,rgba(65,139,187,.56) 23px 25px,transparent 26px 43px);
 animation:zejWeatherDrops 1.25s linear infinite
}
#home #homeWeatherCard .weather-current[data-night="1"][data-effect="rain"]:after,
#home #homeWeatherCard .weather-current[data-night="1"][data-effect="storm"]:after{background:repeating-linear-gradient(102deg,transparent 0 22px,rgba(190,220,248,.58) 23px 25px,transparent 26px 43px)}
#home #homeWeatherCard .weather-current[data-effect="snow"]:before{
 background-image:radial-gradient(circle,rgba(255,255,255,.98) 0 2px,transparent 3px),radial-gradient(circle,rgba(255,255,255,.82) 0 1.5px,transparent 2.5px),radial-gradient(circle,rgba(255,255,255,.7) 0 1px,transparent 2px)!important;
 background-size:37px 43px,59px 67px,83px 71px!important;opacity:.62!important;animation:zejWeatherSnow 8s linear infinite!important
}
#home #homeWeatherCard .weather-current[data-effect="fog"]:before{
 background:repeating-linear-gradient(0deg,transparent 0 13px,rgba(255,255,255,.52) 14px 23px,transparent 24px 39px)!important;
 animation:zejWeatherFog 9s ease-in-out infinite alternate!important;opacity:.65!important
}
#home #homeWeatherCard .weather-current[data-effect="storm"]:before{
 background:linear-gradient(110deg,transparent 34%,rgba(224,237,250,.65) 49%,transparent 63%)!important;
 animation:zejWeatherLightning 4.8s ease-in-out infinite!important
}
#home #homeWeatherCard .home-weather-meta{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px!important;margin-top:10px!important}
#home #homeWeatherCard .home-weather-meta span{
 display:flex;align-items:center;justify-content:center;min-height:42px;padding:8px 10px!important;
 border-radius:14px!important;background:var(--surface)!important;color:var(--ink)!important;
 border:1px solid color-mix(in srgb,var(--accent) 18%,transparent);font-size:13px!important;font-weight:850!important;line-height:1.7;text-align:center
}
#home #homeWeatherCard .weather-current[data-night="1"]+.home-weather-meta span{background:#1c2d49!important;color:#eef4ff!important;border-color:#ffffff1c}
#home #homeWeatherCard .home-weather-empty{box-sizing:border-box;min-height:122px;padding:17px!important;border-radius:21px!important;background:linear-gradient(135deg,#e8f3f6,#fbf1dc)!important;color:#243e4b!important;box-shadow:0 8px 22px rgba(30,60,80,.10)}
#home #homeWeatherCard .home-weather-empty strong{font-size:16px;font-weight:900;line-height:1.9}
#home #homeWeatherCard .home-weather-empty span{font-size:14px;line-height:2}
@keyframes zejWeatherDrops{to{transform:translate3d(-8px,38px,0)}}
@keyframes zejWeatherFog{to{background-position:0 28px;transform:translateX(9px)}}
@keyframes zejWeatherLightning{0%,84%,88%,100%{opacity:.28}85%,87%{opacity:.9}86%{opacity:.18}}

#more .more-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:11px!important;padding:4px 0 8px}
#more .more-item{
 position:relative;min-width:0;min-height:132px;box-sizing:border-box;align-items:flex-start;justify-content:center;
 padding:16px 13px!important;gap:7px!important;text-align:right;border-radius:20px!important;
 border:1px solid color-mix(in srgb,var(--accent) 20%,transparent)!important;
 background:linear-gradient(145deg,var(--surface),color-mix(in srgb,var(--accent-soft) 45%,var(--surface)))!important;
 color:var(--ink)!important;box-shadow:0 7px 20px rgba(34,43,60,.08),inset 0 1px 0 rgba(255,255,255,.7)!important;
 transition:transform .18s ease,box-shadow .18s ease,border-color .18s ease!important
}
#more .more-item>span{display:flex;align-items:center;justify-content:center;width:43px;height:43px;border-radius:14px;background:color-mix(in srgb,var(--accent-soft) 82%,white)!important;font-size:24px!important;line-height:1}
#more .more-item>b{font-size:14px!important;font-weight:900!important;line-height:1.7;color:var(--ink)!important}
#more .more-item>small{font-size:11px!important;font-weight:650;line-height:1.7;color:var(--muted)!important}
@media(hover:hover){#more .more-item:hover{transform:translateY(-2px);box-shadow:0 11px 24px rgba(34,43,60,.13)!important;border-color:var(--accent)!important}}
#more .more-item:active{transform:scale(.985)}
.tabs{padding:8px!important;gap:5px!important;border-radius:23px!important;box-shadow:0 12px 34px rgba(12,24,45,.24),inset 0 1px 0 rgba(255,255,255,.18)!important}
.tabs .tab{min-height:50px;border:1px solid transparent!important;border-radius:15px!important;font-weight:800!important;transition:background .18s ease,transform .18s ease,box-shadow .18s ease!important}
.tabs .tab span{font-size:11px!important;font-weight:850!important;line-height:1.45!important}
.tabs .tab.active{background:linear-gradient(145deg,color-mix(in srgb,var(--accent-soft) 90%,white),var(--accent))!important;color:#fff!important;border-color:color-mix(in srgb,var(--accent) 65%,white)!important;box-shadow:0 5px 15px color-mix(in srgb,var(--accent) 28%,transparent),inset 0 1px 0 rgba(255,255,255,.45)!important}
.tabs .tab:active{transform:scale(.96)}
@media(max-width:390px){#more .more-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px!important}#more .more-item{min-height:124px;padding:13px 10px!important}#more .more-item>small{font-size:10px!important}}
@media(prefers-reduced-motion:reduce){#more .more-item,.tabs .tab{transition:none!important}#home #homeWeatherCard .weather-current:before,#home #homeWeatherCard .weather-current:after{animation:none!important}}
"""
if "</head>" not in html:
    raise SystemExit("HTML head close missing")
html = html.replace("</head>", '<style id="zej-home-weather-menus-155">' + MARKER + CSS + "</style></head>", 1)

assert html.count('id="homeWeatherCard"') == 1
assert html.count('id="miniCalendar"') == 1
assert html.count('id="fullCalendar"') == 1
assert html.count('id="calendar"') == 1
header_after = re.search(r'<header\\b[\\s\\S]*?</header>', html, re.I).group(0)
assert header_before == header_after, "Header markup changed"
for i, src in enumerate(re.findall(r"<script\\b[^>]*>([\\s\\S]*?)</script>", html, re.I)):
    if not src.strip():
        continue
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as f:
        f.write(src)
        f.flush()
        result = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
        if result.returncode:
            raise SystemExit(f"Inline JavaScript syntax error in script {i}: {result.stderr}")
TARGET.write_text(html, encoding="utf-8")
print("ZEJ_HOME_WEATHER_MENUS_155_APPLIED; header markup unchanged; full calendar retained; JS syntax OK")
