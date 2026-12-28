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
/* ZEJ_HOME_HEADER_REFRESH_V1 — isolated home header only */
.app>header.zej-home-header{position:relative;isolation:isolate;border-radius:26px;overflow:hidden;padding:18px 20px 16px;margin:0 0 18px;background:#173653;box-shadow:0 14px 34px #102b4528}
.app>header.zej-home-header:before{content:"";position:absolute;inset:0;z-index:-2;background-image:linear-gradient(90deg,rgba(13,35,55,.82),rgba(18,47,68,.38) 52%,rgba(14,37,57,.58)),url("zej-header-nature.svg");background-size:cover;background-position:center 48%;transition:filter .25s,background-image .25s}
.app>header.zej-home-header:after{content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;background:linear-gradient(135deg,rgba(241,211,153,.12),transparent 45%,rgba(9,30,48,.2));border:1px solid rgba(255,239,198,.26);border-radius:inherit}
.app>header.zej-home-header .header-identity{min-height:92px}
.app>header.zej-home-header .header-date{color:#fff8e9;max-width:52%;text-shadow:0 2px 9px #071d2c88}
.app>header.zej-home-header .header-date strong{color:#fff8e9}
.app>header.zej-home-header .header-date span{color:#f4dfbd}
.app>header.zej-home-header .header-date .header-clock{color:#ffdc9a;font-size:27px}
.app>header.zej-home-header .brand .logo{background:#fff3dc!important;color:#142e49!important;border:1px solid #e9c98c;box-shadow:0 5px 18px #081d2c66}
.app>header.zej-home-header .brand .owl-mascot{filter:drop-shadow(0 5px 7px #071b2a88)}
.app>header.zej-home-header .header-actions{position:relative;z-index:1}
.app>header.zej-home-header .header-actions .btn{border:1px solid #ffffff45;background:#fff4df;color:#18334b;box-shadow:0 4px 12px #061b2a35}
.app>header.zej-home-header .header-actions .btn.primary{background:#b9502b;color:#fff8ee;border-color:#e5a47e}
.app>header.zej-home-header[data-header-style="sky"]:before{background-image:linear-gradient(110deg,rgba(12,35,66,.78),rgba(29,75,112,.32)),radial-gradient(circle at 78% 20%,#f4d69a 0 4%,transparent 4.5%),linear-gradient(145deg,#15375e,#477f9f 60%,#d2a979)}
.app>header.zej-home-header[data-header-style="iran"]:before{background-image:radial-gradient(circle at 15px 15px,#e9cf9650 1.5px,transparent 2px),linear-gradient(135deg,#183b43,#315e59 55%,#a7794d);background-size:30px 30px,cover}
.app>header.zej-home-header[data-header-style="simple"]:before{background-image:linear-gradient(120deg,#172d49,#31516c 65%,#607d88)}
.app>header.zej-home-header[data-header-season="spring"]:before{filter:saturate(1.05) hue-rotate(4deg)}
.app>header.zej-home-header[data-header-season="summer"]:before{filter:saturate(1.18) brightness(1.08)}
.app>header.zej-home-header[data-header-season="autumn"]:before{filter:saturate(1.12) sepia(.18)}
.app>header.zej-home-header[data-header-season="winter"]:before{filter:saturate(.75) hue-rotate(8deg) brightness(1.08)}
#headerAppearanceSelect{width:100%;min-height:44px;border:1px solid var(--calendar-line);border-radius:12px;background:var(--surface);padding:8px 10px}
@media(max-width:480px){.app>header.zej-home-header{padding:13px 13px 12px;border-radius:22px}.app>header.zej-home-header .header-identity{min-height:78px}.app>header.zej-home-header .header-date .header-clock{font-size:24px}.app>header.zej-home-header .brand .owl-mascot{width:52px;height:52px;flex-basis:52px}}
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
