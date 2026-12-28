from pathlib import Path
import hashlib

root=Path("project/native-android/app/src/main")
html=root/"assets/index.html"
protected=[
 root/"java/ir/yadak/app/AlarmActivity.java",
 root/"java/ir/yadak/app/AlarmReceiver.java",
 root/"java/ir/yadak/app/AlarmService.java",
 root/"assets/adhan_bg.webp",
 root/"res/layout/zej_lock_card_compact.xml",
 root/"res/layout/zej_lock_card_expanded.xml",
 root/"res/layout/notification_zej_prayer_compact.xml",
 root/"res/layout/notification_zej_prayer_expanded.xml",
]
before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected if p.exists()}
s=html.read_text(encoding="utf-8")
if "ZEJ_HOME_HEADER_REFRESH_V1" in s:
 print("HOME_HEADER_REFRESH_ALREADY_APPLIED")
 raise SystemExit(0)
anchor='</style>'
css="""
/* ZEJ_HOME_HEADER_REFRESH_V2 — illustrated nature panorama, visual-only */
.app>header.zej-home-header{
 position:relative;isolation:isolate;overflow:hidden;
 display:flex;flex-direction:column;align-items:stretch;gap:13px;
 margin:0 0 20px;padding:18px 20px 15px;border-radius:27px;
 background:#16384a;box-shadow:0 18px 42px rgba(14,39,48,.22);
 border:1px solid rgba(255,242,205,.48)
}
.app>header.zej-home-header:before{
 content:"";position:absolute;inset:0;z-index:-2;pointer-events:none;
 background-image:
  linear-gradient(90deg,rgba(9,29,42,.76) 0%,rgba(12,37,47,.30) 38%,rgba(12,35,45,.12) 55%,rgba(9,28,40,.58) 100%),
  linear-gradient(0deg,rgba(7,26,35,.58) 0%,transparent 54%,rgba(12,31,42,.08) 100%),
  url("zej-header-nature.svg");
 background-size:cover,cover,cover;background-position:center,center,center 54%;
 transform:scale(1.015)
}
.app>header.zej-home-header:after{
 content:"";position:absolute;inset:7px;z-index:-1;pointer-events:none;
 border:1px solid rgba(255,232,184,.36);border-radius:21px;
 background:linear-gradient(135deg,rgba(255,255,255,.10),transparent 32%,transparent 72%,rgba(255,228,174,.08));
 box-shadow:inset 0 0 0 1px rgba(8,35,44,.12)
}
.app>header.zej-home-header .header-identity{
 position:relative;z-index:1;display:flex;flex-direction:row;direction:rtl;
 align-items:center;justify-content:space-between;gap:14px;width:100%;min-height:96px
}
.app>header.zej-home-header .brand{display:flex;flex-direction:row;direction:rtl;align-items:center;gap:10px;flex:0 0 auto}
.app>header.zej-home-header .brand .logo{order:0}
.app>header.zej-home-header .brand .owl-mascot{order:1}
.app>header.zej-home-header .header-date{
 direction:rtl;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;
 gap:4px;max-width:52%;min-width:0;padding:5px 0;color:#fff8e9;text-align:left;
 text-shadow:0 2px 12px rgba(4,20,29,.65)
}
.app>header.zej-home-header .header-date strong{color:#fff8e9;font-size:17px;font-weight:900;line-height:1.55}
.app>header.zej-home-header .header-date span{color:#f3dfbd;font-size:14px;font-weight:750;line-height:1.55}
.app>header.zej-home-header .header-date .header-clock{
 color:#ffe0a0;font-size:27px;font-weight:950;letter-spacing:.7px;
 font-variant-numeric:tabular-nums;line-height:1.25;
 text-shadow:0 2px 14px rgba(2,18,28,.7)
}
.app>header.zej-home-header .header-actions{
 position:relative;z-index:1;display:flex;align-items:center;flex-wrap:wrap;gap:8px;
 padding-top:11px;border-top:1px solid rgba(255,239,203,.25)
}
.app>header.zej-home-header .header-actions .btn,
.app>header.zej-home-header .header-actions .global-search-btn{
 min-height:38px;border:1px solid rgba(255,246,221,.45);
 background:rgba(250,242,219,.93);color:#183a45;
 box-shadow:0 4px 13px rgba(3,22,31,.22);backdrop-filter:blur(8px)
}
.app>header.zej-home-header .header-actions .btn.primary{
 background:linear-gradient(135deg,#d66f45,#a9472d);color:#fff9ee;
 border-color:rgba(255,226,193,.62)
}
.app>header.zej-home-header .header-actions .btn.danger{
 background:rgba(74,39,37,.82);color:#fff4e9;border-color:rgba(255,226,193,.38)
}
.app>header.zej-home-header[data-header-style="sky"]:before{
 background-image:radial-gradient(circle at 52% 28%,rgba(255,228,171,.72) 0 4%,transparent 4.5%),linear-gradient(90deg,rgba(9,27,53,.72),rgba(12,39,68,.18) 55%,rgba(9,27,53,.58)),linear-gradient(145deg,#18365e,#4d87a0 58%,#d4aa79)
}
.app>header.zej-home-header[data-header-style="iran"]:before{
 background-image:radial-gradient(circle at 15px 15px,rgba(237,210,154,.25) 1.5px,transparent 2px),linear-gradient(90deg,rgba(12,38,39,.76),rgba(17,55,49,.22) 55%,rgba(12,38,39,.62)),linear-gradient(135deg,#183b43,#315e59 55%,#a7794d);background-size:30px 30px,cover,cover
}
.app>header.zej-home-header[data-header-style="simple"]:before{
 background-image:linear-gradient(120deg,#17334a,#31566a 62%,#6c8a83)
}
.app>header.zej-home-header[data-header-season="spring"]:before{filter:saturate(1.12) hue-rotate(3deg)}
.app>header.zej-home-header[data-header-season="summer"]:before{filter:saturate(1.18) brightness(1.06)}
.app>header.zej-home-header[data-header-season="autumn"]:before{filter:saturate(1.12) sepia(.15)}
.app>header.zej-home-header[data-header-season="winter"]:before{filter:saturate(.82) hue-rotate(8deg) brightness(1.08)}
#headerAppearanceSelect{width:100%;min-height:46px;border:1px solid var(--calendar-line);border-radius:13px;background:var(--surface);padding:8px 12px}
@media(max-width:520px){
 .app>header.zej-home-header{padding:14px 13px 12px;border-radius:23px;gap:10px}
 .app>header.zej-home-header:after{inset:6px;border-radius:18px}
 .app>header.zej-home-header .header-identity{min-height:80px;gap:7px}
 .app>header.zej-home-header .brand{gap:6px}
 .app>header.zej-home-header .brand .owl-mascot{width:52px;height:52px;flex-basis:52px}
 .app>header.zej-home-header .header-date{max-width:50%;gap:2px}
 .app>header.zej-home-header .header-date strong{font-size:14px}
 .app>header.zej-home-header .header-date span{font-size:12px}
 .app>header.zej-home-header .header-date .header-clock{font-size:23px}
 .app>header.zej-home-header .header-actions{gap:6px;padding-top:9px}
 .app>header.zej-home-header .header-actions .btn{min-height:35px;padding:7px 9px;font-size:11px}
}
@media(prefers-reduced-motion:reduce){.app>header.zej-home-header:before{transform:none}}
"""
if anchor not in s: raise SystemExit("stylesheet closing tag missing")
s=s.replace(anchor,css+"\n"+anchor,1)
old='<header>\n <div class="header-identity">'
new='<header class="zej-home-header" data-header-style="nature" data-header-season="winter">\n <div class="header-identity">'
if old not in s: raise SystemExit("home header markup anchor missing")
s=s.replace(old,new,1)
settings_anchor='<div class="field"><label>تم برنامه</label><select id="themeSelect"'
if settings_anchor not in s: raise SystemExit("settings theme control anchor missing")
control='''<div class="field" style="margin-top:18px"><label for="headerAppearanceSelect">🎨 ظاهر سربرگ صفحهٔ خانه</label><select id="headerAppearanceSelect" onchange="setHeaderAppearance(this.value)"><option value="nature">🌿 طبیعت و کوهستان</option><option value="sky">🌌 آسمان و افق</option><option value="iran">🟡 نقش ایرانی</option><option value="simple">🔹 ساده و مینیمال</option></select><small style="display:block;color:var(--muted);font-size:11px;line-height:1.8;margin-top:6px">این انتخاب فقط سربرگ صفحهٔ خانه را تغییر می‌دهد؛ لوگو، جغد و سایر صفحه‌ها دست‌نخورده می‌مانند.</small></div>
  '''
s=s.replace(settings_anchor,control+settings_anchor,1)
marker='function loadSettingsUI(){'
functions='''function setHeaderAppearance(value){
 if(!["nature","sky","iran","simple"].includes(value))value="nature";
 settings.headerAppearance=value;
 yadakApplyHeaderAppearance();
 saveData();
}
function yadakApplyHeaderAppearance(){
 const header=document.querySelector(".app>header.zej-home-header");
 if(!header)return;
 const style=settings.headerAppearance||"nature";
 header.dataset.headerStyle=style;
 const month=Number(jParts(new Date())?.m||1);
 const season=month<=3?"spring":month<=6?"summer":month<=9?"autumn":"winter";
 header.dataset.headerSeason=season;
 const select=$("headerAppearanceSelect");if(select)select.value=style;
}
'''
if marker not in s: raise SystemExit("loadSettingsUI marker missing")
s=s.replace(marker,functions+marker,1)
old='setTheme(settings.theme||"classic");\n if($("seasonEffectSelect"))'
new='setTheme(settings.theme||"classic");\n yadakApplyHeaderAppearance();\n if($("seasonEffectSelect"))'
if old not in s: raise SystemExit("settings initialization anchor missing")
s=s.replace(old,new,1)
# Reapply after navigation to settings so persisted selection is visible.
nav='''if(view==="settings"&&$("headerAppearanceSelect"))$("headerAppearanceSelect").value=settings.headerAppearance||"nature";
'''
nav_anchor=' renderAll();\n   if(view==="weather"'
if nav_anchor in s and 'if(view==="settings"&&$("headerAppearanceSelect"))' not in s:
 s=s.replace(nav_anchor,' renderAll();\n   '+nav+ 'if(view==="weather"',1)
html.write_text(s,encoding="utf-8")
after={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected if p.exists()}
if before!=after: raise SystemExit("Protected adhan/alarm/lock-card files changed")
assert "ZEJ_HOME_HEADER_REFRESH_V1" in html.read_text(encoding="utf-8")
assert 'data-header-style="nature"' in html.read_text(encoding="utf-8")
assert 'function setHeaderAppearance(value)' in html.read_text(encoding="utf-8")
print("HOME_HEADER_REFRESH_PATCH_APPLIED")
print("PROTECTED_ADHAN_ALARM_LOCK_CARD_FILES_UNCHANGED")
