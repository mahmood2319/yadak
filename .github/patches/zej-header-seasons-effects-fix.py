from pathlib import Path
import re, subprocess, tempfile

TARGET = Path("project/native-android/app/src/main/assets/index.html")
MARKER = "ZEJ_HEADER_SEASONS_EFFECTS_FIX_V2"

CSS = r"""
/* ZEJ_HEADER_SEASONS_EFFECTS_FIX_V2 */
.app>header{position:relative!important;isolation:isolate!important;overflow:hidden!important}
.app>header[data-zej-header-mode="seasons"]{background-color:#b9d9df!important;background-image:none!important}
.app>header[data-zej-header-mode="photo"]{background-repeat:no-repeat!important;background-size:cover!important}
.app>header[data-zej-header-mode="seasons"]:before,.app>header[data-zej-header-mode="seasons"]:after,
.app>header[data-zej-header-mode="photo"]:before,.app>header[data-zej-header-mode="photo"]:after{display:none!important;content:none!important}
/* Distinct illustrated seasonal landscapes; independent of the existing logo/content. */
.app>header .season-landscape.spring{background:linear-gradient(180deg,#8bc9df 0%,#d8edda 58%,#78ad76 59%,#3f8157 100%)!important}
.app>header .season-landscape.summer{background:linear-gradient(180deg,#4caddc 0%,#b9e5ef 55%,#a6ce6a 56%,#477f3e 100%)!important}
.app>header .season-landscape.autumn{background:linear-gradient(180deg,#e9a36d 0%,#f4d3a0 55%,#bd7845 56%,#704638 100%)!important}
.app>header .season-landscape.winter{background:linear-gradient(180deg,#718fae 0%,#d7e8ef 57%,#e8f2f4 58%,#a8c5d0 100%)!important}
.app>header .season-landscape:before,.app>header .season-landscape:after{content:""!important;position:absolute!important;left:-8%!important;right:-8%!important;bottom:-8%!important;height:56%!important;border-radius:50% 50% 0 0!important;pointer-events:none!important}
.app>header .season-landscape:before{background:linear-gradient(145deg,rgba(255,255,255,.12),rgba(22,75,58,.34))!important;transform:translateY(-17%) rotate(-5deg)!important}
.app>header .season-landscape:after{background:linear-gradient(165deg,rgba(255,255,255,.12),rgba(17,54,47,.42))!important;transform:translateY(8%) rotate(4deg)!important}
.app>header .season-landscape.spring:before{background:linear-gradient(145deg,#b9df9d,#57996d)!important}
.app>header .season-landscape.summer:before{background:linear-gradient(145deg,#b4d77d,#43864b)!important}
.app>header .season-landscape.autumn:before{background:linear-gradient(145deg,#e9b46d,#a95c3f)!important}
.app>header .season-landscape.winter:before{background:linear-gradient(145deg,#f5fbff,#a9c8d8)!important}
.app>header .season-landscape .season-sun{position:absolute!important;display:block!important;top:15%!important;left:12%!important;border-radius:50%!important;background:radial-gradient(circle at 35% 35%,#fff8d7,#ffd36c 72%)!important;box-shadow:0 0 26px rgba(255,224,147,.55)!important;z-index:1!important}
.app>header>.zej-header-season-art{position:absolute!important;inset:0!important;z-index:0!important;overflow:hidden!important;pointer-events:none!important;border-radius:inherit!important}
.app>header>.zej-header-season-scene{position:absolute!important;inset:0!important;opacity:0!important;transition:opacity 1.35s ease!important;pointer-events:none!important}
.app>header>.zej-header-season-scene.active{opacity:1!important}
.app>header .zej-header-season-scene .season-landscape{position:absolute!important;inset:0!important;transform:scale(1.08)!important;transition:none!important}
.app>header .zej-header-season-scene .season-sun{width:clamp(34px,7vw,58px)!important;height:clamp(34px,7vw,58px)!important;top:15%!important;left:12%!important}
.app>header .zej-header-season-label{position:absolute!important;right:16px!important;bottom:12px!important;z-index:1!important;padding:5px 11px!important;border:1px solid rgba(255,255,255,.58)!important;border-radius:999px!important;background:rgba(20,38,50,.22)!important;color:#fff!important;font-size:11px!important;font-weight:800!important;text-shadow:0 1px 4px rgba(0,0,0,.35)!important;backdrop-filter:blur(8px)!important;-webkit-backdrop-filter:blur(8px)!important}
.app>header>.zej-header-weather-effects{position:absolute!important;inset:0!important;z-index:2!important;overflow:hidden!important;pointer-events:none!important;border-radius:inherit!important}
.app>header>.zej-header-weather-effects:before,.app>header>.zej-header-weather-effects:after{content:""!important;position:absolute!important;inset:-30%!important;pointer-events:none!important}
.app>header>.zej-header-weather-effects.rain:before,.app>header>.zej-header-weather-effects.storm:before{background-image:repeating-linear-gradient(108deg,transparent 0 17px,rgba(235,248,255,.62) 18px,transparent 20px 32px)!important;animation:zejHeaderRain .72s linear infinite!important;opacity:.76!important}
.app>header>.zej-header-weather-effects.snow:before{background-image:radial-gradient(circle,rgba(255,255,255,.98) 0 2px,transparent 3px),radial-gradient(circle,rgba(255,255,255,.86) 0 1.5px,transparent 2.5px)!important;background-size:43px 49px,71px 83px!important;animation:zejHeaderSnow 7s linear infinite!important;opacity:.92!important}
.app>header>.zej-header-weather-effects.cloud:before{background:radial-gradient(ellipse at 20% 30%,rgba(255,255,255,.44),transparent 32%),radial-gradient(ellipse at 75% 24%,rgba(255,255,255,.34),transparent 30%)!important;animation:zejHeaderCloud 18s ease-in-out infinite alternate!important}
.app>header>.zej-header-weather-effects.storm:after{background:linear-gradient(110deg,transparent 35%,rgba(255,255,255,.34) 48%,transparent 60%)!important;animation:zejHeaderFlash 6s ease-in-out infinite!important}
.app>header>.zej-header-weather-effects.wind:before{background:repeating-linear-gradient(0deg,transparent 0 17px,rgba(255,255,255,.52) 18px 19px,transparent 20px 34px)!important;animation:zejHeaderWind 3.8s ease-in-out infinite!important;opacity:.75!important}
.app>header>.zej-header-weather-effects.clear:after,.app>header>.zej-header-weather-effects.sun:after{background:radial-gradient(circle at 82% 24%,rgba(255,218,126,.42),transparent 30%)!important;animation:zejHeaderGlow 5s ease-in-out infinite alternate!important}
.app>header>.zej-header-weather-effects.fog:before{background:linear-gradient(110deg,rgba(255,255,255,.34),rgba(255,255,255,.06),rgba(255,255,255,.38))!important;filter:blur(12px)!important;animation:zejHeaderCloud 16s ease-in-out infinite alternate!important}
.app>header>.zej-header-weather-effects.night:before{background:radial-gradient(circle at 18% 24%,rgba(255,255,255,.9) 0 1px,transparent 2px),radial-gradient(circle at 72% 36%,rgba(255,255,255,.8) 0 1px,transparent 2px),radial-gradient(circle at 88% 70%,rgba(255,255,255,.7) 0 1px,transparent 2px)!important;background-size:83px 67px,107px 89px,131px 103px!important;animation:zejHeaderGlow 7s ease-in-out infinite alternate!important}
.app>header>.zej-header-weather-effects.leaves:before{background-image:radial-gradient(ellipse at 18% 28%,rgba(223,143,66,.8) 0 3px,transparent 4px),radial-gradient(ellipse at 65% 55%,rgba(181,93,51,.7) 0 3px,transparent 4px)!important;background-size:79px 91px,117px 131px!important;animation:zejHeaderSnow 8s linear infinite!important}
.app>header>*:not(.zej-header-season-art):not(.zej-header-weather-effects){position:relative!important;z-index:4!important}
@keyframes zejHeaderRain{from{transform:translate3d(-3%,-12%,0)}to{transform:translate3d(3%,12%,0)}}
@keyframes zejHeaderSnow{from{transform:translate3d(-3%,-18%,0)}to{transform:translate3d(3%,18%,0)}}
@keyframes zejHeaderCloud{from{transform:translateX(-4%)}to{transform:translateX(4%)}}
@keyframes zejHeaderFlash{0%,88%,100%{opacity:0}90%{opacity:.9}92%{opacity:.12}94%{opacity:.7}96%{opacity:0}}
@keyframes zejHeaderWind{from{transform:translateX(-8%)}to{transform:translateX(8%)}}
@keyframes zejHeaderGlow{from{opacity:.22;transform:scale(.96)}to{opacity:.82;transform:scale(1.05)}}
@media(prefers-reduced-motion:reduce){.app>header>.zej-header-season-scene{transition:none!important}.app>header>.zej-header-weather-effects:before,.app>header>.zej-header-weather-effects:after{animation:none!important}}
"""

JS = r"""
/* ZEJ_HEADER_SEASONS_EFFECTS_FIX_V2 */
(function(){
 "use strict";
 if(window.__zejHeaderSeasonsEffectsFixV2)return;
 window.__zejHeaderSeasonsEffectsFixV2=true;
 const MODE="zej_header_mode_v2",PHOTO="zej_header_art_gallery_v1",WEATHER="zej_header_weather_effect_v2",WEATHER_SET="zej_header_weather_effects_v3",SEASON_AUTO="zej_header_season_auto_v1",SEASON_MANUAL="zej_header_season_manual_v1";
 const seasons=[["spring","بهار"],["summer","تابستان"],["autumn","پاییز"],["winter","زمستان"]];
 let seasonIndex=0;
 const read=(k,d)=>{try{const v=localStorage.getItem(k);return v===null?d:v}catch(e){return d}};
 const write=(k,v)=>{try{localStorage.setItem(k,v)}catch(e){}};
 const header=()=>document.querySelector(".app>header")||document.querySelector("header");
 const mode=()=>read(MODE,"seasons")==="photo"?"photo":"seasons";
 function photo(){try{return JSON.parse(localStorage.getItem(PHOTO)||"null")}catch(e){return null}}
 function ensureScenes(h){
  let art=h.querySelector(":scope > .zej-header-season-art");
  if(!art){art=document.createElement("div");art.className="zej-header-season-art";art.setAttribute("aria-hidden","true");h.prepend(art)}
  if(art.children.length!==4){
   art.replaceChildren();
   seasons.forEach((s,i)=>{
    const scene=document.createElement("div");scene.className="zej-header-season-scene"+(i===seasonIndex?" active":"");
    const land=document.createElement("div");land.className="season-landscape "+s[0];
    const sun=document.createElement("span");sun.className="season-sun";land.appendChild(sun);
    const label=document.createElement("span");label.className="zej-header-season-label";label.textContent=s[1];
    scene.append(land,label);art.appendChild(scene);
   });
  }
  return art;
 }
 function showSeason(){
  const h=header();if(!h||mode()!=="seasons")return;
  [...ensureScenes(h).children].forEach((e,i)=>e.classList.toggle("active",i===seasonIndex));
  const manual=document.getElementById("zejSeasonManual");if(manual&&manual.value!==String(seasonIndex))manual.value=String(seasonIndex);
  if(manual)manual.disabled=read(SEASON_AUTO,"1")==="1";
 }
 function seasonForToday(){
  try{const m=Number(new Intl.DateTimeFormat("en-u-ca-persian",{month:"numeric"}).format(new Date()));if(m>=1&&m<=12)return Math.floor((m-1)/3)}catch(e){}
  return Math.floor(new Date().getMonth()/3);
 }
 function applyMode(){
  const h=header();if(!h)return;
  const m=mode(),img=photo(),usePhoto=m==="photo"&&!!img?.src;
  h.setAttribute("data-zej-header-mode",usePhoto?"photo":"seasons");
  h.setAttribute("data-zej-photo",usePhoto?"on":"off");
  if(usePhoto){
   h.querySelector(":scope > .zej-header-season-art")?.remove();
   h.style.setProperty("background-image","url("+JSON.stringify(img.src)+")","important");
   h.style.setProperty("background-size","cover","important");
   h.style.setProperty("background-position","center "+(Number(img.pos)||50)+"%","important");
   h.style.setProperty("background-repeat","no-repeat","important");
  }else{
   h.style.setProperty("background-color","#b9d9df","important");
   h.style.setProperty("background-image","none","important");
   ensureScenes(h);seasonIndex=read(SEASON_AUTO,"1")==="1"?seasonForToday():Math.max(0,Math.min(3,Number(read(SEASON_MANUAL,"0"))||0));showSeason();
  }
  const sel=document.getElementById("zejHeaderMode");if(sel&&sel.value!==m)sel.value=m;
 }
 function weatherFrom(cur){
  if(!cur)return null;
  try{if(typeof window.yadakWeatherEffect==="function")return window.yadakWeatherEffect(cur.weather_code,cur.is_day===1,cur.wind_speed_10m,cur.cloud_cover)}catch(e){}
  const c=Number(cur.weather_code);
  if([95,96,99].includes(c))return "storm";
  if([71,73,75,77,85,86].includes(c))return "snow";
  if([51,53,55,56,57,61,63,65,66,67,80,81,82].includes(c))return "rain";
  if([45,48].includes(c))return "fog";
  if([2,3].includes(c)||Number(cur.cloud_cover)>=35)return "cloud";
  if(Number(cur.wind_speed_10m)>=30)return "wind";
  return cur.is_day===1?"sun":"night";
 }
 function weatherFromDom(){
  const el=document.querySelector("#homeWeatherCard .weather-current,.weather-current");
  return el?.getAttribute("data-effect")||read(WEATHER,"clear");
 }
 function applyWeather(effects){
  const h=header();if(!h)return;
  const allowed=["rain","snow","wind","leaves"];
  let selected=Array.isArray(effects)?effects:(read("zej_header_weather_on_v1","0")==="1"&&allowed.includes(effects)?[effects]:[]);
  selected=[...new Set(selected.filter(x=>allowed.includes(x)))];
  write(WEATHER_SET,JSON.stringify(selected));
  h.querySelectorAll(":scope > .zej-header-weather-effects").forEach(layer=>layer.remove());
  selected.forEach(kind=>{
   const layer=document.createElement("div");layer.className="zej-header-weather-effects "+kind;
   layer.setAttribute("aria-hidden","true");h.appendChild(layer);
  });
  h.setAttribute("data-zej-weather",selected.join(" ")||"off");
 }
 function bridgeWeather(){
  const original=window.yadakHomeWeatherRender;
  if(typeof original!=="function"||original.__zejHeaderWeatherBridgeV2)return;
  const wrapped=function(){return original.apply(this,arguments)};
  wrapped.__zejHeaderWeatherBridgeV2=true;window.yadakHomeWeatherRender=wrapped;
 }
 function mountControl(){
  const root=document.getElementById("settings");if(!root)return;
  root.querySelector("#zejHeaderSkinSetting")?.remove();
  let box=root.querySelector("#zejHeaderIndependentControls");
  if(!box){
   box=document.createElement("div");box.id="zejHeaderIndependentControls";box.className="field";
   box.style.cssText="margin-top:14px;padding:12px;border:1px solid var(--line,#d9dfe6);border-radius:14px;background:var(--surface,#fff)";
   const panel=root.querySelector(".panel")||root,heading=panel.querySelector("h3");
   if(heading)heading.insertAdjacentElement("afterend",box);else panel.prepend(box);
  }
  if(!box.querySelector("#zejHeaderMode")){
   box.insertAdjacentHTML("afterbegin",'<label for="zejHeaderMode" style="display:block;margin-bottom:8px;font-weight:800">پس‌زمینهٔ سربرگ</label><select id="zejHeaderMode" style="width:100%;min-height:44px;border-radius:12px;padding:9px 12px;font:inherit"><option value="seasons">🌸 منظرهٔ چهار فصل</option><option value="photo">🖼 انتخاب تصویر از گوشی</option></select>');
  }
  if(!box.querySelector("#zejHeaderEffectsControls")){
   box.insertAdjacentHTML("beforeend",'<div id="zejHeaderEffectsControls" style="margin-top:12px;padding-top:10px;border-top:1px solid var(--line,#d9dfe6)"><strong style="display:block;margin-bottom:8px">چهار فصل سربرگ</strong><label style="display:flex;gap:9px;align-items:center;margin-top:8px"><input id="zejSeasonAuto" type="checkbox"> انتخاب خودکار فصل بر اساس تاریخ شمسی</label><label for="zejSeasonManual" style="display:block;margin:10px 0 6px;font-weight:700">انتخاب دستی فصل</label><select id="zejSeasonManual" style="width:100%;min-height:42px;border-radius:12px;padding:8px;font:inherit"><option value="0">بهار</option><option value="1">تابستان</option><option value="2">پاییز</option><option value="3">زمستان</option></select><div style="margin-top:14px;padding-top:10px;border-top:1px solid var(--line,#d9dfe6)"><strong style="display:block;margin-bottom:8px">افکت‌های مستقل سربرگ</strong><label style="display:flex;gap:9px;align-items:center;margin-top:8px"><input class="zejWeatherEffectToggle" type="checkbox" value="rain"> باران</label><label style="display:flex;gap:9px;align-items:center;margin-top:8px"><input class="zejWeatherEffectToggle" type="checkbox" value="snow"> برف</label><label style="display:flex;gap:9px;align-items:center;margin-top:8px"><input class="zejWeatherEffectToggle" type="checkbox" value="wind"> باد</label><label style="display:flex;gap:9px;align-items:center;margin-top:8px"><input class="zejWeatherEffectToggle" type="checkbox" value="leaves"> برگ‌ریزان</label></div></div>');
  }
  const auto=box.querySelector("#zejSeasonAuto"),manual=box.querySelector("#zejSeasonManual");
  if(auto){auto.checked=read(SEASON_AUTO,"1")==="1";if(!auto.__zejBoundV2){auto.__zejBoundV2=true;auto.addEventListener("change",()=>{write(SEASON_AUTO,auto.checked?"1":"0");if(!auto.checked)write(SEASON_MANUAL,String(manual?.value||seasonIndex));applyMode()})}}
  if(manual){manual.value=read(SEASON_MANUAL,"0");manual.disabled=read(SEASON_AUTO,"1")==="1";if(!manual.__zejBoundV2){manual.__zejBoundV2=true;manual.addEventListener("change",()=>{write(SEASON_MANUAL,manual.value);seasonIndex=Number(manual.value)||0;showSeason()})}}
  let saved=[];try{saved=JSON.parse(read(WEATHER_SET,"[]"))}catch(e){saved=[]}
  box.querySelectorAll(".zejWeatherEffectToggle").forEach(toggle=>{toggle.checked=saved.includes(toggle.value);if(!toggle.__zejBoundV3){toggle.__zejBoundV3=true;toggle.addEventListener("change",()=>{const selected=[...box.querySelectorAll(".zejWeatherEffectToggle:checked")].map(x=>x.value);applyWeather(selected)})}})
  const sel=box.querySelector("#zejHeaderMode");
  if(sel&&!sel.__zejBoundV2){
   sel.__zejBoundV2=true;sel.addEventListener("change",()=>{
    write(MODE,sel.value);applyMode();
    if(sel.value==="photo"&&!photo()?.src)document.getElementById("zejArtShade")?.classList.add("open");
   });
  } else if(sel){write(MODE,sel.value);}
  const file=document.getElementById("zejArtFile");
  if(file&&!file.__zejBoundV2){file.__zejBoundV2=true;file.addEventListener("change",()=>setTimeout(applyMode,0))}
  const reset=document.getElementById("zejArtReset");
  if(reset&&!reset.__zejBoundV2){reset.__zejBoundV2=true;reset.addEventListener("click",()=>setTimeout(applyMode,0))}
 }
 function start(){
  const mountWhenReady=()=>{mountControl();applyMode();applyWeather((()=>{try{return JSON.parse(read(WEATHER_SET,"[]"))}catch(e){return []}})())};
  if(document.getElementById("settings"))mountWhenReady();
  else{
   const observer=new MutationObserver(()=>{
    if(document.getElementById("settings")){observer.disconnect();mountWhenReady()}
   });
   observer.observe(document.body,{childList:true,subtree:true});
  }
  /* No observers on live settings/weather subtrees: only a one-shot wait for the settings root is allowed. */
  window.addEventListener("storage",e=>{if(e.key===MODE||e.key===PHOTO)applyMode()});
 }
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start,{once:true});else start();
})();
"""

if not TARGET.exists():
    raise SystemExit("APK-extracted Zej index.html was not found")
html = TARGET.read_text(encoding="utf-8")
if MARKER in html:
    raise SystemExit("V2 patch already exists; refusing to duplicate it")
if "</head>" not in html or "</body>" not in html:
    raise SystemExit("HTML document structure is incomplete")
html = html.replace("</head>", '<style id="zej-header-seasons-effects-v2">' + CSS + "</style></head>", 1)
html = html.replace("</body>", "<script>" + JS + "</script></body>", 1)
for token in [MARKER, "zej-header-season-art", "data-zej-header-mode", "yadakHomeWeatherRender", "zej-header-weather-effects", "انتخاب خودکار فصل بر اساس تاریخ شمسی", "باران", "برگ‌ریزان"]:
    if token not in html:
        raise SystemExit("Missing required feature: " + token)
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
print("ZEJ_HEADER_SEASONS_AND_LIVE_WEATHER_EFFECTS_V2_APPLIED", TARGET)
