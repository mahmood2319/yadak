from pathlib import Path
import re

p=Path("project/native-android/app/src/main/assets/index.html")
h=p.read_text(encoding="utf-8")

# Visual-only header and weather-card redesign. No weather/prayer/calendar logic is changed.
css = r"""
/* ZEJ_REFERENCE_HEADER_THEMES_V1 */
:root{--zej-gold:#e8c66d;--zej-deep:#102b43;--zej-cream:#fff3d6}
.brand{position:relative!important;isolation:isolate;overflow:hidden!important;display:flex!important;align-items:center!important;gap:14px!important;min-height:148px!important;padding:18px 18px 20px!important;border:2px solid rgba(232,198,109,.88)!important;border-radius:28px!important;background:linear-gradient(115deg,#d9efff 0%,#f5e5c6 46%,#12334c 100%)!important;box-shadow:0 12px 30px rgba(18,43,62,.22),inset 0 0 0 1px rgba(255,255,255,.65)!important;color:#10263c!important}
.brand:before{content:"";position:absolute;inset:0;z-index:-1;opacity:.58;background:radial-gradient(ellipse at 12% 92%,#fff 0 5%,transparent 36%),linear-gradient(160deg,transparent 48%,rgba(255,255,255,.5) 49%,transparent 51%),radial-gradient(ellipse at 70% 0%,rgba(255,255,255,.7),transparent 45%)}
.brand .logo{order:3!important;flex:0 0 auto!important;width:112px!important;height:112px!important;min-width:112px!important;display:grid!important;place-items:center!important;border:3px solid var(--zej-gold)!important;border-radius:26px 26px 38px 38px!important;background:radial-gradient(circle at 35% 25%,#285875,#071b31 72%)!important;color:#f5d878!important;font-size:36px!important;font-weight:900!important;text-shadow:0 2px 10px #000!important;box-shadow:0 0 0 5px rgba(8,35,56,.3),inset 0 0 18px #0008!important}
.brand .owl-mascot{display:none!important}
.brand>*{position:relative;z-index:1}
.brand .header-clock{font-size:clamp(28px,5vw,42px)!important;font-weight:900!important;letter-spacing:.02em!important;color:#5a2519!important;text-shadow:0 1px #fff8!important}
.brand,.brand *{text-shadow:0 1px 2px rgba(255,255,255,.35)}
.weather-current{position:relative!important;isolation:isolate!important;overflow:hidden!important;min-height:168px!important;padding:18px!important;border:2px solid rgba(238,208,128,.95)!important;border-radius:26px!important;box-shadow:0 10px 25px rgba(9,30,48,.2)!important;color:#fff!important;background:linear-gradient(130deg,#07518b,#0d8bc4 48%,#173d58)!important}
.weather-current:before{content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;background:radial-gradient(circle at 16% 30%,rgba(255,226,110,.95) 0 25px,rgba(255,226,110,.3) 26px,transparent 74px),linear-gradient(165deg,transparent 55%,rgba(8,45,47,.68) 56%),linear-gradient(15deg,rgba(255,255,255,.25),transparent 55%)}
.weather-current>*{position:relative;z-index:1}
.weather-current .weather-temp{font-size:clamp(32px,6vw,48px)!important;font-weight:900!important;color:#fff!important;text-shadow:0 2px 8px #001b33!important}
.weather-current [class*="weather"]{color:#fff}
body[data-theme="season-spring"] .brand{background:linear-gradient(120deg,#d8efff,#cce8d0 48%,#124c55)!important}
body[data-theme="season-autumn"] .brand{background:linear-gradient(120deg,#ffdfa4,#d98a42 48%,#49230f)!important}
body[data-theme="season-winter"] .brand{background:linear-gradient(120deg,#e8f6ff,#9fc8e5 48%,#173d66)!important}
body[data-theme="season-beach"] .brand{background:linear-gradient(120deg,#ffe7bb,#69c9d3 48%,#07516c)!important}
body[data-theme="season-night"] .brand{background:linear-gradient(120deg,#101a45,#202c68 48%,#050b24)!important;color:#fff!important}
body[data-theme="season-forest"] .brand{background:linear-gradient(120deg,#d9e8c6,#4f8a61 48%,#103b32)!important;color:#fff!important}
body[data-theme="season-spring"] .weather-current{background:linear-gradient(130deg,#287e9c,#4d9c76,#174c48)!important}
body[data-theme="season-autumn"] .weather-current{background:linear-gradient(130deg,#b85b24,#e49a45,#542a1a)!important}
body[data-theme="season-winter"] .weather-current{background:linear-gradient(130deg,#164b83,#7bb6dc,#183c65)!important}
body[data-theme="season-beach"] .weather-current{background:linear-gradient(130deg,#087d9b,#39b8c2,#07506b)!important}
body[data-theme="season-night"] .weather-current{background:linear-gradient(130deg,#08183e,#243b78,#080e2a)!important}
body[data-theme="season-forest"] .weather-current{background:linear-gradient(130deg,#164a39,#397b58,#0b3029)!important}
@media(max-width:520px){.brand{min-height:124px!important;padding:12px!important;gap:10px!important;border-radius:22px!important}.brand .logo{width:84px!important;height:84px!important;min-width:84px!important;font-size:29px!important;border-radius:22px 22px 30px 30px!important}.weather-current{min-height:150px!important;padding:14px!important}}
"""
if "ZEJ_REFERENCE_HEADER_THEMES_V1" not in h:
    if "</style>" in h: h=h.replace("</style>",css+"\n</style>",1)
    elif "</head>" in h: h=h.replace("</head>","<style>"+css+"</style>\n</head>",1)
    else: raise SystemExit("No safe stylesheet insertion point")

# Add the six reference seasonal options without replacing existing theme controls.
js = r"""
<script id="zej-reference-seasonal-options-v1">
(()=>{try{
 const select=[...document.querySelectorAll('select')].find(s=>[...s.options].some(o=>/تم|پوسته|ظاهر/.test(o.textContent)));
 if(!select)return;
 const items=[['season-spring','🌸 بهاری'],['season-autumn','🍁 پاییزی'],['season-winter','❄️ زمستانی'],['season-beach','🏖️ ساحلی'],['season-night','🌙 آسمان شب'],['season-forest','🌲 جنگلی']];
 let group=select.querySelector('optgroup[data-zej-reference-themes]');
 if(!group){group=document.createElement('optgroup');group.label='🎨 تم‌های تصویری زیج';group.dataset.zejReferenceThemes='1';select.appendChild(group);}
 for(const [value,label] of items)if(!select.querySelector('option[value="'+value+'"]')){const o=document.createElement('option');o.value=value;o.textContent=label;group.appendChild(o);}
}catch(e){console.warn('Zej theme options visual enhancement skipped',e)}})();
</script>
"""
if "zej-reference-seasonal-options-v1" not in h:
    h=h.replace("</body>",js+"\n</body>",1)
p.write_text(h,encoding="utf-8")
print("ZEJ_REFERENCE_HEADER_AND_WEATHER_VISUAL_PATCH_APPLIED")
print("WEATHER_DATA_AND_PRAYER_LOGIC_UNTOUCHED")
