from pathlib import Path
import re, subprocess, tempfile

TARGET = Path("project/native-android/app/src/main/assets/index.html")
MARKER = "ZEJ_156_STATIC_WEATHER_SETTINGS_V1"

CSS = r"""
/* ZEJ_156_STATIC_WEATHER_SETTINGS_V1 */
#seasonSlider{display:none!important;visibility:hidden!important;height:0!important;min-height:0!important;margin:0!important;padding:0!important;overflow:hidden!important}
#homeWeatherCard{display:block!important;width:100%!important;max-width:100%!important;box-sizing:border-box!important}
.zej-header-datetime-wrap{width:100%!important;display:block!important;box-sizing:border-box!important;padding:0 12px!important;margin-top:7px!important}
.zej-header-datetime-wrap .zej-header-datetime-glass{display:flex!important;flex-direction:row!important;align-items:center!important;justify-content:center!important;flex-wrap:nowrap!important;gap:10px!important;white-space:nowrap!important;max-width:100%!important;overflow:hidden!important}
.zej-header-datetime-wrap .header-date{display:flex!important;flex-direction:row!important;align-items:center!important;justify-content:center!important;gap:7px!important;white-space:nowrap!important;min-width:0!important}
#zejWeatherSettingsPanel{margin-top:14px!important}
#zejWeatherSettingsHint{margin:12px 0!important}
#zejWeatherSettingsHint p{margin:7px 0 0!important;line-height:1.9!important}
@media(max-width:480px){
 .zej-header-datetime-wrap{padding:0 5px!important}
 .zej-header-datetime-wrap .zej-header-datetime-glass{gap:6px!important}
 .zej-header-datetime-wrap .header-date{gap:4px!important}
}
"""

JS = r"""
/* ZEJ_156_STATIC_WEATHER_SETTINGS_V1 */
(function(){
 "use strict";
 if(window.__zej156StaticWeatherSettings)return;
 window.__zej156StaticWeatherSettings=true;

 function init(){
  const settings=document.getElementById("settings");
  const weather=document.getElementById("weather");
  const province=document.getElementById("weatherProvince");

  /* Move the existing location/settings panel once; leave forecasts in the weather view. */
  if(settings&&weather&&province){
   const panel=province.closest(".panel");
   if(panel&&!document.getElementById("zejWeatherSettingsPanel")){
    panel.id="zejWeatherSettingsPanel";
    const heading=panel.querySelector(".desk-title h3");
    if(heading)heading.textContent="📍 تنظیمات هواشناسی منطقه";
    settings.appendChild(panel);
   }
   if(!document.getElementById("zejWeatherSettingsHint")){
    const note=document.createElement("div");
    note.id="zejWeatherSettingsHint";
    note.className="panel";
    const title=document.createElement("strong");
    title.textContent="📍 انتخاب شهر و تنظیم موقعیت به بخش تنظیمات برنامه منتقل شده است.";
    const detail=document.createElement("p");
    detail.textContent="برای تغییر استان، شهر یا موقعیت گوشی، وارد تنظیمات برنامه شو. وضعیت فعلی و پیش‌بینی هوا در همین صفحه باقی می‌ماند.";
    const button=document.createElement("button");
    button.type="button";
    button.className="btn small";
    button.textContent="⚙ رفتن به تنظیمات هواشناسی";
    button.addEventListener("click",function(){
     if(typeof window.yadakNavigate==="function")window.yadakNavigate("settings");
    });
    note.append(title,detail,button);
    const result=document.getElementById("weatherResult");
    if(result&&result.parentElement===weather)weather.insertBefore(note,result);
    else weather.appendChild(note);
   }
  }

  /* The home view is a single weather card, never the old four-season carousel. */
  const slider=document.getElementById("seasonSlider");
  const card=document.getElementById("homeWeatherCard");
  if(slider){
   slider.style.setProperty("display","none","important");
   slider.setAttribute("aria-hidden","true");
  }
  if(card)card.style.setProperty("display","block","important");

  /* Keep the day, date and device clock together on one line below the header. */
  const header=document.querySelector(".app>header")||document.querySelector("header");
  if(header){
   const dateNode=header.querySelector(".header-date");
   const clockNode=header.querySelector(".header-clock,.header-time");
   if(dateNode&&clockNode){
    let wrap=document.querySelector(".zej-header-datetime-wrap");
    if(!wrap){
     wrap=document.createElement("div");
     wrap.className="zej-header-datetime-wrap";
     header.insertAdjacentElement("afterend",wrap);
    }
    let panel=wrap.querySelector(".zej-header-datetime-glass");
    if(!panel){
     panel=document.createElement("div");
     panel.className="zej-header-datetime-glass";
     panel.setAttribute("aria-label","روز، تاریخ و ساعت");
     wrap.appendChild(panel);
    }
    if(dateNode.parentElement!==panel)panel.appendChild(dateNode);
    if(clockNode.parentElement!==panel)panel.appendChild(clockNode);
   }
  }
 }

 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init,{once:true});
 else init();
})();
"""

if not TARGET.exists():
    raise SystemExit("Expected Zej native HTML asset missing")
html=TARGET.read_text(encoding="utf-8")
if MARKER in html:
    raise SystemExit("Patch already applied; refusing to duplicate it")
if "</head>" not in html or "</body>" not in html:
    raise SystemExit("HTML document structure is incomplete")

html=html.replace("</head>",'<style id="zej-156-static-weather-settings-style">'+CSS+"</style></head>",1)
html=html.replace("</body>","<script>"+JS+"</script></body>",1)

for token in [MARKER,"zejWeatherSettingsPanel","zejWeatherSettingsHint","seasonSlider","homeWeatherCard","header-datetime-glass"]:
    if token not in html:
        raise SystemExit("Missing required validation token: "+token)

for i,src in enumerate(re.findall(r"<script\b[^>]*>([\s\S]*?)</script>",html,re.I)):
    if not src.strip():
        continue
    with tempfile.NamedTemporaryFile("w",suffix=".js",encoding="utf-8") as f:
        f.write(src)
        f.flush()
        result=subprocess.run(["node","--check",f.name],capture_output=True,text=True)
        if result.returncode:
            raise SystemExit(f"Inline JavaScript syntax error in script {i}: {result.stderr}")

TARGET.write_text(html,encoding="utf-8")
print("ZEJ_156_STATIC_WEATHER_SETTINGS_APPLIED")
print("WEATHER_LOCATION_PANEL_MOVED_ONCE_TO_SETTINGS")
print("HOME_WEATHER_CARD_STATIC_AND_SLIDER_HIDDEN")
print("HEADER_DATE_TIME_ONE_LINE_VALIDATED")
print("ALL_INLINE_JAVASCRIPT_SYNTAX_VALIDATED")
