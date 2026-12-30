from pathlib import Path
import re, subprocess, tempfile

base=Path("project/native-android/app/src/main")
targets=[Path("project/index.html"),base/"assets/index.html"]
marker="ZEJ_HEADER_SEASONS_EFFECTS_FIX_V1"
css=r"""
/* ZEJ_HEADER_SEASONS_EFFECTS_FIX_V1: always paint the seasonal header and keep effects above either background. */
.app>header{position:relative!important;isolation:isolate!important;overflow:hidden!important;}\n.app>header[data-zej-header-mode="seasons"]{
 background-color:#dcefdc!important;
 background-image:linear-gradient(125deg,#dcefdc 0%,#d9eaf4 48%,#f8e6d1 100%)!important;
 background-repeat:no-repeat!important;background-size:cover!important;
}
.app>header>.zej-header-weather-effects{
 position:absolute!important;inset:0!important;z-index:1!important;
 overflow:hidden!important;pointer-events:none!important;border-radius:inherit!important;
}
.app>header>*:not(.zej-header-weather-effects){position:relative;z-index:3!important}
.app>header>.zej-header-weather-effects:before,
.app>header>.zej-header-weather-effects:after{
 content:""!important;position:absolute!important;inset:-35%!important;pointer-events:none!important;
}
.app>header>.zej-header-weather-effects.rain:before,
.app>header>.zej-header-weather-effects.storm:before{
 background-image:repeating-linear-gradient(108deg,transparent 0 18px,rgba(235,248,255,.48) 19px,transparent 21px 34px)!important;
 animation:zejRainFall .75s linear infinite!important;opacity:.72!important;
}
.app>header>.zej-header-weather-effects.snow:before{
 background-image:radial-gradient(circle,rgba(255,255,255,.96) 0 2px,transparent 3px),radial-gradient(circle,rgba(255,255,255,.82) 0 1.5px,transparent 2.5px)!important;
 background-size:47px 53px,73px 81px!important;animation:zejSnowFall 7s linear infinite!important;opacity:.9!important;
}
.app>header>.zej-header-weather-effects.cloud:before{
 background:radial-gradient(ellipse at 20% 30%,rgba(255,255,255,.3),transparent 32%),radial-gradient(ellipse at 75% 24%,rgba(255,255,255,.24),transparent 30%)!important;
 animation:zejCloudDrift 18s ease-in-out infinite alternate!important;
}
.app>header>.zej-header-weather-effects.storm:after{
 background:linear-gradient(110deg,transparent 35%,rgba(255,255,255,.2) 48%,transparent 60%)!important;
 animation:zejStormFlash 6s ease-in-out infinite!important;
}
.app>header>.zej-header-weather-effects.wind:before{
 background:repeating-linear-gradient(0deg,transparent 0 17px,rgba(255,255,255,.5) 18px 19px,transparent 20px 34px)!important;
 animation:zejWindSweep 3.8s ease-in-out infinite!important;opacity:.75!important;
}
.app>header>.zej-header-weather-effects.clear:after{
 background:radial-gradient(circle at 82% 24%,rgba(255,218,126,.45),transparent 30%)!important;
 animation:zejSunGlow 5s ease-in-out infinite alternate!important;
}

.app>header>.zej-header-weather-effects.fog:before{background:linear-gradient(110deg,rgba(255,255,255,.26),rgba(255,255,255,.04),rgba(255,255,255,.3))!important;filter:blur(12px)!important;animation:zejCloudDrift 16s ease-in-out infinite alternate!important}
.app>header>.zej-header-weather-effects.night:before{background:radial-gradient(circle at 18% 24%,rgba(255,255,255,.8) 0 1px,transparent 2px),radial-gradient(circle at 72% 36%,rgba(255,255,255,.7) 0 1px,transparent 2px),radial-gradient(circle at 88% 70%,rgba(255,255,255,.6) 0 1px,transparent 2px)!important;background-size:83px 67px,107px 89px,131px 103px!important;animation:zejSunGlow 7s ease-in-out infinite alternate!important}
@keyframes zejRainFall{from{transform:translate3d(-3%,-12%,0)}to{transform:translate3d(3%,12%,0)}}
@keyframes zejSnowFall{from{transform:translate3d(-3%,-18%,0)}to{transform:translate3d(3%,18%,0)}}
@keyframes zejCloudDrift{from{transform:translateX(-4%)}to{transform:translateX(4%)}}
@keyframes zejStormFlash{0%,88%,100%{opacity:0}90%{opacity:.85}92%{opacity:.12}94%{opacity:.65}96%{opacity:0}}
@keyframes zejWindSweep{from{transform:translateX(-8%)}to{transform:translateX(8%)}}
@keyframes zejSunGlow{from{opacity:.25;transform:scale(.96)}to{opacity:.8;transform:scale(1.05)}}
@media(prefers-reduced-motion:reduce){
 .app>header>.zej-header-weather-effects:before,.app>header>.zej-header-weather-effects:after{animation:none!important}
}
"""
js=r"""/* ZEJ_HEADER_SEASONS_EFFECTS_FIX_V1 */
(function(){
 "use strict";
 if(window.__zejHeaderSeasonsEffectsFixV1)return;
 window.__zejHeaderSeasonsEffectsFixV1=true;
 const KEY="zej_header_weather_effect_v1";
 const read=(k,d)=>{try{const v=localStorage.getItem(k);return v===null?d:v}catch(e){return d}};
 function header(){return document.querySelector(".app>header")||document.querySelector("header")}
 function currentWeather(){
  return document.querySelector("#homeWeatherCard .weather-current")||document.querySelector(".weather-current");
 }
 function weatherKind(){
  const el=currentWeather();
  const raw=(el?.getAttribute("data-effect")||el?.getAttribute("data-condition")||"").toLowerCase();
  if(/storm|thunder|رعد|طوفان/.test(raw))return "storm";
  if(/snow|برف/.test(raw))return "snow";
  if(/rain|drizzle|shower|باران|بارش|رگبار/.test(raw))return "rain";
  if(/fog|mist|مه/.test(raw))return "fog";
  if(/cloud|overcast|ابر/.test(raw))return "cloud";
  if(/wind|باد/.test(raw))return "wind";
  if(/night|شب/.test(raw))return "night";
  if(/sun|clear|آفتابی|صاف/.test(raw))return "clear";
  const code=Number(el?.getAttribute("data-weather-code")||el?.getAttribute("data-code")||"NaN");
  if(Number.isFinite(code)){
   if([95,96,99].includes(code))return "storm";
   if([71,73,75,77,85,86].includes(code))return "snow";
   if([51,53,55,56,57,61,63,65,66,67,80,81,82].includes(code))return "rain";
   if([45,48].includes(code))return "fog";
   if([1,2,3].includes(code))return "cloud";
   if(code===0)return "clear";
  }
  const speed=Number(el?.getAttribute("data-wind-speed")||"NaN");
  if(Number.isFinite(speed)&&speed>=35)return "wind";
  const t=((el?.innerText||document.querySelector("#homeWeatherCard")?.innerText||"")+" "+(el?.getAttribute("aria-label")||"")).toLowerCase();
  if(/رعد|طوفان|thunderstorm/.test(t))return "storm";
  if(/برف|snow|blizzard/.test(t))return "snow";
  if(/باران|رگبار|بارش|rain|shower|drizzle/.test(t))return "rain";
  if(/مه|fog|mist/.test(t))return "fog";
  if(/ابری|نیمه.?ابری|cloud|overcast/.test(t))return "cloud";
  if(/باد|wind/.test(t))return "wind";
  if(/شب|night/.test(t))return "night";
  if(/آفتابی|صاف|sunny|clear/.test(t))return "clear";
  return read(KEY,"clear");
 }
 function readPhoto(){
  try{return JSON.parse(localStorage.getItem("zej_header_art_gallery_v1")||"null")}catch(e){return null}
 }
 function apply(){
  const h=header();if(!h)return;
  const mode=read("zej_header_mode_v2","seasons");
  const photo=readPhoto();
  const photoOn=mode==="photo"&&!!photo?.src;
  h.setAttribute("data-zej-header-mode",photoOn?"photo":"seasons");
  h.setAttribute("data-zej-photo",photoOn?"on":"off");
  if(photoOn){
   h.style.setProperty("background-color","transparent","important");
   h.style.setProperty("background-image","url("+JSON.stringify(photo.src)+")","important");
   h.style.setProperty("background-size","cover","important");
   h.style.setProperty("background-position","center "+(Number(photo.pos)||50)+"%","important");
   h.style.setProperty("background-repeat","no-repeat","important");
  }else{
   h.style.setProperty("background-color","#dcefdc","important");
   h.style.setProperty("background-image","linear-gradient(125deg,#dcefdc 0%,#d9eaf4 48%,#f8e6d1 100%)","important");
   h.style.setProperty("background-size","cover","important");
   h.style.setProperty("background-position","center","important");
   h.style.setProperty("background-repeat","no-repeat","important");
  }
  let fx=h.querySelector(":scope > .zej-header-weather-effects");
  if(!fx){fx=document.createElement("div");fx.className="zej-header-weather-effects";fx.setAttribute("aria-hidden","true");h.prepend(fx)}
  const kind=weatherKind();
  try{localStorage.setItem(KEY,kind)}catch(e){}
  fx.className="zej-header-weather-effects "+kind;
  h.setAttribute("data-zej-weather",kind);
 }
 function installWeatherBridge(){
  const fn=window.yadakHomeWeatherRender;
  if(typeof fn!=="function"||fn.__zejHeaderEffectsBridgeV1)return;
  const wrapped=function(){
   const result=fn.apply(this,arguments);
   setTimeout(apply,0);
   return result;
  };
  wrapped.__zejHeaderEffectsBridgeV1=true;
  window.yadakHomeWeatherRender=wrapped;
 }
 function start(){
  installWeatherBridge();apply();
  const observer=new MutationObserver(()=>{installWeatherBridge();apply()});
  observer.observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:["data-effect","data-condition","data-weather-code","data-code","data-wind-speed"]});
  setInterval(()=>{installWeatherBridge();apply()},1400);
 }
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start,{once:true});else start();
})();
"""
for p in targets:
 if not p.exists():continue
 html=p.read_text(encoding="utf-8")
 if marker in html:raise SystemExit("Header seasons/effects fix already exists")
 if "</head>" not in html or "</body>" not in html:raise SystemExit("HTML document structure missing")
 html=html.replace("</head>",'<style id="zej-header-seasons-effects-fix">'+css+'</style></head>',1)
 html=html.replace("</body>","<script>"+js+"</script></body>",1)
 scripts=re.findall(r"<script\b[^>]*>([\s\S]*?)</script>",html,re.I)
 for i,src in enumerate(scripts):
  if not src.strip():continue
  with tempfile.NamedTemporaryFile("w",suffix=".js",encoding="utf-8") as f:
   f.write(src);f.flush()
   result=subprocess.run(["node","--check",f.name],capture_output=True,text=True)
   if result.returncode:raise SystemExit(f"JS syntax failure in script {i}: {result.stderr}")
 for token in [marker,"data-zej-header-mode","zej-header-weather-effects","ZEJ_HEADER_SEASONS_EFFECTS_FIX_V1","linear-gradient(125deg"]:
  if token not in html:raise SystemExit("Missing header fix feature: "+token)
 p.write_text(html,encoding="utf-8")
 print("ZEJ_HEADER_SEASONS_AND_ALL_WEATHER_EFFECTS_FIX_APPLIED",p)
if not any(p.exists() for p in targets):raise SystemExit("No Zej HTML asset found")
