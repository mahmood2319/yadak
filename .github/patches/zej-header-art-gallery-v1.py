from pathlib import Path
import re, subprocess, tempfile

base=Path("project/native-android/app/src/main")
targets=[Path("project/index.html"),base/"assets/index.html"]
marker="ZEJ_HEADER_ART_GALLERY_V1"
for p in targets:
    if not p.exists():
        continue
    html=p.read_text(encoding="utf-8")
    if marker in html:
        raise SystemExit("Header art gallery already exists")
    if "</body>" not in html or "</head>" not in html:
        raise SystemExit("HTML document structure missing")
    css=r"""
/* ZEJ_HEADER_ART_GALLERY_V1 */
/* Slightly taller header for more breathing room without changing its layout. */
.app>header{
 min-height:252px!important;
 margin-top:12px!important;
 padding-top:24px!important;
 padding-bottom:24px!important;
 box-sizing:border-box!important;
}

#zejArtOpen{border:1px solid #ffffff66;border-radius:14px;padding:9px 13px;background:linear-gradient(135deg,#f4e5c9,#d7e5e5);color:#34414a;font:700 13px inherit;cursor:pointer;box-shadow:0 5px 18px #15202a22}
#zejArtShade{position:fixed;inset:0;z-index:99990;background:#10151dcc;backdrop-filter:blur(8px);display:none;align-items:center;justify-content:center;padding:16px}
#zejArtShade.open{display:flex}
#zejArtPanel{width:min(760px,100%);max-height:88vh;overflow:auto;background:#faf7f0;color:#292a2b;border:1px solid #d8cbb8;border-radius:24px;padding:18px;box-shadow:0 24px 80px #0006;direction:rtl;font-family:inherit}
#zejArtPanel h3{margin:0 0 5px;font-size:19px;color:#292a2b}
#zejArtPanel p{margin:0 0 14px;color:#69645d;font-size:13px;line-height:1.9}
#zejHeaderIndependentControls{display:grid;grid-template-columns:1fr;gap:9px;margin:12px 0;padding:13px;border:1px solid #d8dce4;border-radius:15px;background:#ffffffd9}
#zejHeaderIndependentControls label{display:flex;align-items:center;gap:10px;font-weight:750;line-height:1.8;cursor:pointer;color:#293746}
#zejHeaderIndependentControls input{width:20px;height:20px;accent-color:#477d9a}
.app>header[data-zej-photo="on"]::before,.app>header[data-zej-photo="on"]::after,
.app>header[data-zej-glass="on"]::before,.app>header[data-zej-glass="on"]::after{display:none!important;content:none!important}
.app>header[data-zej-photo="on"]{background-repeat:no-repeat!important;background-size:cover!important}
.app>header[data-zej-glass="on"][data-zej-photo="off"]{
 background:rgba(255,255,255,.48)!important;border:1px solid rgba(255,255,255,.8)!important;
 box-shadow:0 14px 36px rgba(35,55,75,.13),inset 0 1px 0 rgba(255,255,255,.9)!important;
 backdrop-filter:blur(20px) saturate(155%)!important;-webkit-backdrop-filter:blur(20px) saturate(155%)!important
}
.app>header[data-zej-glass="on"] .header-date{
 background:rgba(255,255,255,.48)!important;border:1px solid rgba(255,255,255,.78)!important;
 box-shadow:0 8px 24px rgba(35,55,75,.12),inset 0 1px 0 rgba(255,255,255,.85)!important;
 backdrop-filter:blur(18px) saturate(155%)!important;-webkit-backdrop-filter:blur(18px) saturate(155%)!important
}
.app>header[data-zej-glass="on"] .header-date strong,.app>header[data-zej-glass="on"] .header-date span,
.app>header[data-zej-glass="on"] .header-date .header-clock{color:#263b50!important}

/* Keep the chosen photo crisp; glass remains independently visible on inner header surfaces. */
.app>header[data-zej-photo="on"]{
 background-color:transparent!important;
 backdrop-filter:none!important;-webkit-backdrop-filter:none!important;
}
.app>header[data-zej-photo="on"][data-zej-glass="off"]{
 border-color:transparent!important;box-shadow:none!important;
}
.app>header[data-zej-photo="on"][data-zej-glass="on"]{
 border:1px solid rgba(255,255,255,.62)!important;
 box-shadow:0 12px 30px rgba(20,35,48,.12),inset 0 1px 0 rgba(255,255,255,.62)!important;
}
.app>header[data-zej-photo="on"][data-zej-glass="on"] .header-date{
 background:rgba(255,255,255,.58)!important;
 border:1px solid rgba(255,255,255,.78)!important;
 backdrop-filter:blur(18px) saturate(155%)!important;
 -webkit-backdrop-filter:blur(18px) saturate(155%)!important;
 box-shadow:0 8px 24px rgba(20,35,48,.15),inset 0 1px 0 rgba(255,255,255,.82)!important;
}
/* Photo mode: restrained glass on date/time and logo only; keep the photo crisp. */
.app>header[data-zej-photo="on"] .header-date,
.app>header[data-zej-photo="on"] .header-clock,
.app>header[data-zej-photo="on"] .header-time{
 background:rgba(248,252,255,.48)!important;
 border:1px solid rgba(255,255,255,.68)!important;
 border-radius:14px!important;
 backdrop-filter:blur(12px) saturate(135%)!important;
 -webkit-backdrop-filter:blur(12px) saturate(135%)!important;
 box-shadow:0 5px 16px rgba(12,28,44,.12),inset 0 1px 0 rgba(255,255,255,.72)!important;
}
.app>header[data-zej-photo="on"] .header-date *,
.app>header[data-zej-photo="on"] .header-clock,
.app>header[data-zej-photo="on"] .header-time{
 text-shadow:0 1px 3px rgba(255,255,255,.45)!important;
}
/* Let the selected artwork remain unobstructed; only a soft relief shadow on header images. */
.app>header[data-zej-photo="on"] img{
 border:0!important;border-radius:0!important;padding:0!important;
 background:transparent!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important;
 filter:drop-shadow(0 2px 2px rgba(10,18,28,.38)) drop-shadow(0 -1px 1px rgba(255,255,255,.38))!important;
 box-shadow:none!important;
}
.app>header[data-zej-photo="on"]{overflow:visible!important}

/* ZEJ_HEADER_REFINEMENT_V2 */
.app>header.zej-header-premium{min-height:252px!important;padding-top:30px!important;padding-bottom:26px!important;position:relative!important;overflow:visible!important}
/* One unified glass capsule for date, weekday and clock. */
.zej-header-datetime-wrap .zej-header-datetime-glass{
 position:relative!important;z-index:13!important;width:100%!important;max-width:none!important;
 min-height:38px!important;margin:8px 0 12px!important;padding:6px 12px!important;box-sizing:border-box!important;
 display:flex!important;flex-direction:row!important;align-items:center!important;justify-content:center!important;
 gap:12px!important;direction:rtl!important;flex-wrap:nowrap!important;
 border-radius:14px!important;background:rgba(248,252,255,.58)!important;
 border:1px solid rgba(255,255,255,.78)!important;
 box-shadow:0 6px 18px rgba(12,28,44,.12),inset 0 1px 0 rgba(255,255,255,.88)!important;
 backdrop-filter:blur(14px) saturate(145%)!important;-webkit-backdrop-filter:blur(14px) saturate(145%)!important;
 text-align:center!important;overflow:hidden!important;
}
.zej-header-datetime-wrap{width:100%!important;display:block!important;box-sizing:border-box!important;padding:0 12px!important}
.zej-header-datetime-glass .header-date{display:flex!important;flex-direction:row!important;align-items:center!important;justify-content:center!important;gap:7px!important;white-space:nowrap!important}
.zej-header-datetime-glass .header-date strong,.zej-header-datetime-glass .header-date span{font-size:13px!important;line-height:1.35!important}
.zej-header-datetime-glass .header-clock{font-size:15px!important;line-height:1.2!important;font-weight:850!important;white-space:nowrap!important;width:auto!important;max-width:none!important;margin:0!important;padding:0!important;background:transparent!important;border:0!important;box-shadow:none!important}
.zej-header-datetime-wrap .header-date{width:auto!important;max-width:none!important;margin:0!important;padding:0!important;background:transparent!important;border:0!important;box-shadow:none!important;text-align:center!important}
.zej-header-datetime-wrap .header-clock,.zej-header-datetime-wrap .header-time{width:auto!important;max-width:none!important;margin:0!important;padding:0!important;background:transparent!important;border:0!important;box-shadow:none!important;text-align:center!important}
.zej-header-datetime-wrap .zej-header-datetime-glass .header-date,
.zej-header-datetime-wrap .zej-header-datetime-glass .header-clock,
.zej-header-datetime-wrap .zej-header-datetime-glass .header-time{
 position:static!important;inset:auto!important;top:auto!important;left:auto!important;right:auto!important;
 width:100%!important;max-width:100%!important;margin:0!important;padding:0!important;
 background:transparent!important;border:0!important;border-radius:0!important;box-shadow:none!important;
 backdrop-filter:none!important;-webkit-backdrop-filter:none!important;text-align:left!important;
}
.zej-header-datetime-wrap .zej-header-datetime-glass .header-date{font-size:.78em!important;font-weight:750!important;line-height:1.12!important;white-space:nowrap!important}
.zej-header-datetime-wrap .zej-header-datetime-glass .header-clock,
.zej-header-datetime-wrap .zej-header-datetime-glass .header-time{font-size:.86em!important;font-weight:800!important;line-height:1.08!important;white-space:nowrap!important}
.zej-header-datetime-wrap .zej-header-datetime-glass,
.zej-header-datetime-wrap .zej-header-datetime-glass *{color:#263b50!important;text-shadow:0 1px 2px rgba(255,255,255,.55)!important}
.app>header.zej-header-premium .zej-header-logo{
 width:clamp(58px,14vw,78px)!important;height:clamp(58px,14vw,78px)!important;object-fit:contain!important;
 padding:9px!important;box-sizing:border-box!important;border-radius:20px!important;
 background:rgba(248,252,255,.52)!important;border:1px solid rgba(255,255,255,.82)!important;
 box-shadow:0 9px 24px rgba(12,28,44,.18),inset 0 1px 0 rgba(255,255,255,.92)!important;
 backdrop-filter:blur(16px) saturate(150%)!important;-webkit-backdrop-filter:blur(16px) saturate(150%)!important;
}
.app>header .zej-header-logo{width:clamp(54px,13vw,76px)!important;height:clamp(54px,13vw,76px)!important;object-fit:contain!important;padding:8px!important;border-radius:20px!important;background:linear-gradient(145deg,rgba(255,255,255,.72),rgba(224,239,250,.34))!important;border:1px solid rgba(255,255,255,.88)!important;box-shadow:0 8px 22px rgba(18,35,54,.22),inset 0 1px 0 rgba(255,255,255,.95),inset 0 -2px 5px rgba(73,104,132,.12)!important;backdrop-filter:blur(14px) saturate(155%)!important;-webkit-backdrop-filter:blur(14px) saturate(155%)!important;filter:drop-shadow(0 2px 2px rgba(10,18,28,.2))!important}
.zej-reminder-owl{width:35px!important;height:35px!important;max-width:35px!important;max-height:35px!important;object-fit:contain!important;vertical-align:middle!important;margin-inline-end:7px!important;display:inline-block!important;filter:drop-shadow(0 2px 2px rgba(0,0,0,.2))!important}
.zej-weather-compact{min-height:0!important;height:auto!important;padding-block:4px!important;margin-block:4px!important;line-height:1.35!important;box-sizing:border-box!important}
/* Shared weather-motion layer for photo and seasonal headers. */
.app>header{isolation:isolate!important;position:relative!important}
.app>header>.zej-header-weather-effects{position:absolute!important;inset:0!important;z-index:1!important;overflow:hidden!important;pointer-events:none!important;border-radius:inherit!important}
.app>header>*:not(.zej-header-weather-effects){position:relative;z-index:3!important}
.app>header[data-zej-header-mode="seasons"]{background:linear-gradient(125deg,#dcefdc 0%,#d9eaf4 48%,#f8e6d1 100%)!important}
#zejReminderOwlOutside{width:38px!important;height:38px!important;max-width:38px!important;max-height:38px!important;object-fit:contain!important;filter:drop-shadow(0 2px 3px rgba(0,0,0,.2))!important;}
.app>header>.zej-header-weather-effects:before,.app>header>.zej-header-weather-effects:after{content:""!important;position:absolute!important;inset:-35%!important;pointer-events:none!important}
.app>header>.zej-header-weather-effects.rain:before,.app>header>.zej-header-weather-effects.storm:before{background-image:repeating-linear-gradient(108deg,transparent 0 18px,rgba(235,248,255,.42) 19px,transparent 21px 34px)!important;animation:zejRainFall .75s linear infinite!important;opacity:.62!important}
.app>header>.zej-header-weather-effects.snow:before{background-image:radial-gradient(circle,rgba(255,255,255,.92) 0 2px,transparent 3px),radial-gradient(circle,rgba(255,255,255,.78) 0 1.5px,transparent 2.5px)!important;background-size:47px 53px,73px 81px!important;animation:zejSnowFall 7s linear infinite!important;opacity:.8!important}
.app>header>.zej-header-weather-effects.cloud:before,.app>header>.zej-header-weather-effects.clear:before{background:radial-gradient(ellipse at 20% 30%,rgba(255,255,255,.26),transparent 32%),radial-gradient(ellipse at 75% 24%,rgba(255,255,255,.2),transparent 30%)!important;animation:zejCloudDrift 18s ease-in-out infinite alternate!important}
.app>header>.zej-header-weather-effects.storm:after{background:linear-gradient(110deg,transparent 35%,rgba(255,255,255,.18) 48%,transparent 60%)!important;animation:zejStormFlash 6s ease-in-out infinite!important}
.app>header>.zej-header-weather-effects.wind:before{background:repeating-linear-gradient(0deg,transparent 0 17px,rgba(255,255,255,.48) 18px 19px,transparent 20px 34px)!important;animation:zejWindSweep 3.8s ease-in-out infinite!important;opacity:.7!important}
.app>header>.zej-header-weather-effects.leaves:before{background:radial-gradient(ellipse 5px 10px at 18% 12%,rgba(194,119,57,.8) 0 65%,transparent 70%),radial-gradient(ellipse 4px 8px at 64% 5%,rgba(211,150,68,.8) 0 65%,transparent 70%),radial-gradient(ellipse 5px 9px at 88% 20%,rgba(171,91,51,.75) 0 65%,transparent 70%)!important;animation:zejLeafDrift 5.5s ease-in-out infinite!important;opacity:.8!important}
.app>header>.zej-header-weather-effects.clear:after{background:radial-gradient(circle at 82% 24%,rgba(255,218,126,.42),transparent 30%)!important;animation:zejSunGlow 5s ease-in-out infinite alternate!important}
@keyframes zejRainFall{from{transform:translate3d(-3%,-12%,0)}to{transform:translate3d(3%,12%,0)}}
@keyframes zejSnowFall{from{transform:translate3d(-3%,-18%,0)}to{transform:translate3d(3%,18%,0)}}
@keyframes zejCloudDrift{from{transform:translateX(-4%)}to{transform:translateX(4%)}}
@keyframes zejStormFlash{0%,88%,100%{opacity:0}90%{opacity:.85}92%{opacity:.12}94%{opacity:.65}96%{opacity:0}}
@keyframes zejWindSweep{from{transform:translateX(-8%)}to{transform:translateX(8%)}}
@keyframes zejLeafDrift{0%{transform:translate3d(-4%,-5%,0) rotate(-8deg)}50%{transform:translate3d(3%,7%,0) rotate(7deg)}100%{transform:translate3d(-4%,15%,0) rotate(-8deg)}}
@keyframes zejSunGlow{from{opacity:.25;transform:scale(.96)}to{opacity:.8;transform:scale(1.05)}}
.app>header[data-zej-photo="on"]>.zej-header-weather-effects{mix-blend-mode:screen}
@media(prefers-reduced-motion:reduce){.app>header>.zej-header-weather-effects:before,.app>header>.zej-header-weather-effects:after{animation:none!important}}
.header-actions button[onclick="openEditor()"]{display:inline-flex!important;align-items:center!important;justify-content:center!important;gap:8px!important;direction:rtl!important}
.header-actions button[onclick="openEditor()"] .zej-reminder-owl{display:inline-block!important;width:30px!important;height:30px!important;flex:0 0 30px!important;vertical-align:middle!important;pointer-events:none!important;filter:drop-shadow(0 2px 3px rgba(45,35,25,.18))!important}

"""
    html=html.replace("هواشناسی منطقهٔ انتخاب‌شده","هواشناسی منطقه")
    html=html.replace("</head>",'<style id="zej-header-art-gallery-style">'+css+'</style></head>',1)
    js=r"""
/* ZEJ_HEADER_ART_GALLERY_V1 — image and glass are independent settings. */
(function(){
"use strict";
const KEY="zej_header_art_gallery_v1";
const PHOTO_ON="zej_header_photo_enabled_v1";
const GLASS_ON="zej_header_glass_enabled_v1";
function getHeader(){return document.querySelector(".app>header")||document.querySelector("header")}
function read(key,fallback){try{const v=localStorage.getItem(key);return v===null?fallback:v}catch(e){return fallback}}
function write(key,value){try{localStorage.setItem(key,value)}catch(e){}}
function readPhoto(){try{return JSON.parse(localStorage.getItem(KEY)||"null")}catch(e){return null}}
function weatherKind(){
 const current=document.querySelector("#homeWeatherCard .weather-current,.weather-current");
 const effect=current?.getAttribute("data-effect")||read("zej_header_weather_effect_v1","clear");
 const map={rain:"rain",snow:"snow",storm:"storm",cloud:"cloud",wind:"wind",leaves:"leaves",sun:"clear",clear:"clear"};
 return map[effect]||"clear";
}
function ensureHeaderEffects(h){
 let fx=h.querySelector(":scope > .zej-header-weather-effects");
 if(!fx){fx=document.createElement("div");fx.className="zej-header-weather-effects";fx.setAttribute("aria-hidden","true");h.prepend(fx);}
 const kind=weatherKind();h.setAttribute("data-zej-weather",kind);fx.className="zej-header-weather-effects "+kind;
}
function apply(){
 const h=getHeader();if(!h)return;
 const photo=readPhoto(),mode=read("zej_header_mode_v2","seasons"),photoOn=mode==="photo"&&!!(photo&&photo.src);
 h.setAttribute("data-zej-header-mode",mode==="photo"?"photo":"seasons");
 h.setAttribute("data-zej-photo",photoOn?"on":"off");h.setAttribute("data-zej-glass","off");
 if(photoOn){
  h.style.setProperty("background-image","url("+JSON.stringify(photo.src)+")","important");
  h.style.setProperty("background-size","cover","important");
  h.style.setProperty("background-position","center "+(Number(photo.pos)||50)+"%","important");
  h.style.setProperty("background-repeat","no-repeat","important");
 }else{
  ["background-image","background-size","background-position","background-repeat"].forEach(k=>h.style.removeProperty(k));
  /* Header seasons are independent from the home weather panel. Do not force the old four-season home slider. */
 }
 ensureHeaderEffects(h);
 const modeSelect=document.getElementById("zejHeaderMode");if(modeSelect)modeSelect.value=mode==="photo"?"photo":"seasons";
}
function findSettingsRoot(){
 const visible=e=>!!(e&&e.getClientRects().length&&getComputedStyle(e).visibility!=="hidden"&&getComputedStyle(e).display!=="none");
 const direct=["#settings","#settingsPage","#settingPage","[data-page='settings']",".settings-page",".settingsPage","#page-settings"];
 for(const sel of direct){const e=document.querySelector(sel);if(visible(e))return e}
 const candidates=[...document.querySelectorAll("main,section,article,[role='main'],.page,.tab-content,.content")].filter(visible);
 const scored=candidates.map(e=>{const t=(e.innerText||"").trim(),id=(e.id+" "+e.className).toLowerCase();let score=0;if(/setting/.test(id))score+=100;if(/تنظیمات/.test(t))score+=20;if(t.length<5000)score+=5;if(e.querySelector("input,select,button"))score+=5;return {e,score}}).filter(x=>x.score>=20).sort((a,b)=>b.score-a.score);
 return scored.length?scored[0].e:null;
}
function mountSettings(){
 const root=findSettingsRoot();if(!root)return false;
 /* Replace the old home-display selector with the single unified header selector. */
 const legacyHomeMode=root.querySelector("#homeDisplayMode");
 if(legacyHomeMode){
  const legacyField=legacyHomeMode.closest(".field");
  legacyHomeMode.value="seasons";
  if(legacyField)legacyField.remove();
  if(typeof window.yadakHomeDisplaySet==="function")window.yadakHomeDisplaySet("weather");
 }
 /* Photo selection belongs only to the header; remove the old four-season image picker. */
 const oldSeasonImage=root.querySelector("#seasonImageFile");
 if(oldSeasonImage){
  const label=root.querySelector('label[for="seasonImageFile"]');if(label)label.remove();
  oldSeasonImage.remove();
 }
 const oldSeasonInfo=root.querySelector("#seasonImageInfo");if(oldSeasonInfo)oldSeasonInfo.remove();
 const oldSeasonClear=[...root.querySelectorAll("button")].find(b=>(b.getAttribute("onclick")||"").includes("clearSeasonImage"));
 if(oldSeasonClear)oldSeasonClear.remove();
 const oldSkinSetting=root.querySelector("#zejHeaderSkinSetting");if(oldSkinSetting)oldSkinSetting.remove();
 let open=root.querySelector("#zejArtOpen");
 if(!open){
  open=document.createElement("button");open.id="zejArtOpen";open.type="button";open.textContent="🖼 انتخاب تصویر سربرگ";
  open.addEventListener("click",()=>document.getElementById("zejArtShade").classList.add("open"));
  const heading=[...root.querySelectorAll("h1,h2,h3,h4,label")].find(e=>(e.textContent||"").includes("تنظیمات"));
  if(heading&&heading.parentElement)heading.parentElement.insertAdjacentElement("afterend",open);else root.appendChild(open);
 }
 let controls=root.querySelector("#zejHeaderIndependentControls");
 if(!controls){
  controls=document.createElement("div");controls.id="zejHeaderIndependentControls";
  controls.innerHTML='<label for="zejHeaderMode">سربرگ</label><select id="zejHeaderMode" style="width:100%;padding:11px 12px;border:1px solid #cbd5df;border-radius:12px;background:#fff;color:#293746;font:inherit"><option value="photo">تصویر انتخابی</option><option value="seasons">چهارفصل</option></select>';
  open.insertAdjacentElement("afterend",controls);
  controls.querySelector("#zejHeaderMode").addEventListener("change",e=>{const photo=e.target.value==="photo";write("zej_header_mode_v2",photo?"photo":"seasons");write(PHOTO_ON,String(photo));write(GLASS_ON,"false");apply();if(photo&&!readPhoto())document.getElementById("zejArtShade")?.classList.add("open")});
 }
 apply();return true;
}
function polishHeader(){
 const h=getHeader();if(!h)return;
 h.classList.add("zej-header-premium");
 const logo=h.querySelector(".brand .logo")||[...h.querySelectorAll("img,svg")].find(el=>/logo|zej|yadak|نشان|لوگو/i.test((el.getAttribute("alt")||"")+" "+(el.getAttribute("title")||"")+" "+(el.getAttribute("src")||"")+" "+(el.getAttribute("class")||"")));
 if(logo){logo.classList.add("zej-header-logo");logo.style.setProperty("position","absolute","important");logo.style.setProperty("top","4px","important");logo.style.setProperty("right","12px","important");logo.style.setProperty("left","auto","important");logo.style.setProperty("z-index","14","important");}
 /* Move the existing date/day and clock nodes into one shared glass card. */
 const dateNode=h.querySelector(".header-date");
 const clockNode=h.querySelector(".header-clock,.header-time");
 if(dateNode&&clockNode){
  let wrap=document.querySelector(".zej-header-datetime-wrap");
  if(!wrap){wrap=document.createElement("div");wrap.className="zej-header-datetime-wrap";h.insertAdjacentElement("afterend",wrap);}
  let panel=wrap.querySelector(".zej-header-datetime-glass");
  if(!panel){panel=document.createElement("div");panel.className="zej-header-datetime-glass";panel.setAttribute("aria-label","تاریخ، روز و ساعت");wrap.appendChild(panel);}
  if(dateNode.parentElement!==panel)panel.appendChild(dateNode);
  if(clockNode.parentElement!==panel)panel.appendChild(clockNode);
 }
 const reminder=[...document.querySelectorAll("button,[role='button'],a")].find(el=>/یادآور\s*جدید/.test((el.innerText||el.textContent||"").trim()));
 const owl=[...document.querySelectorAll(".owl-mascot,img,svg")].find(el=>/owl|hoot|jugh|چغد|جغد/i.test((el.getAttribute("alt")||"")+" "+(el.getAttribute("title")||"")+" "+(el.getAttribute("src")||"")+" "+(el.getAttribute("class")||""))||el.classList?.contains("owl-mascot"));
 if(reminder){
  let icon=reminder.querySelector("#zejReminderOwlInside");
  if(!icon&&owl){
   icon=owl.cloneNode(true);icon.id="zejReminderOwlInside";icon.classList.add("zej-reminder-owl");icon.classList.remove("owl-mascot");
   icon.removeAttribute("tabindex");icon.removeAttribute("role");icon.setAttribute("aria-hidden","true");
   reminder.prepend(icon);
  }
  const external=document.querySelector("#zejReminderOwlOutside");if(external)external.remove();
  if(owl&&owl!==icon&&owl.closest("header"))owl.style.setProperty("display","none","important");
 }
 /* The actual home weather card is the replacement for the old seasonal carousel. */
 const weatherTitle=document.querySelector("#homeWeatherCard .home-weather-empty strong");
 if(weatherTitle)weatherTitle.textContent="🌤 هواشناسی منطقه";
 const seasonSlider=document.getElementById("seasonSlider");
 if(seasonSlider)seasonSlider.setAttribute("aria-hidden","true");
}
function init(){
 const shade=document.createElement("div");shade.id="zejArtShade";
 shade.innerHTML='<section id="zejArtPanel" role="dialog" aria-modal="true"><h3>تصویر دلخواه سربرگ</h3><p>یکی از دو حالت را انتخاب کنید: تصویر سربرگ بدون افکت شیشه‌ای، یا نمای چهارفصل.</p><img id="zejArtPreview" alt="پیش‌نمایش تصویر انتخابی"><input id="zejArtCrop" type="range" min="0" max="100" value="50" aria-label="تنظیم جای تصویر"><div id="zejArtActions"><button type="button" class="primary" id="zejArtChoose">انتخاب تصویر از گوشی</button><button type="button" id="zejArtReset">حذف تصویر انتخابی</button><button type="button" id="zejArtClose">بستن</button></div><input id="zejArtFile" type="file" accept="image/*"></section>';
 document.body.appendChild(shade);
 const file=shade.querySelector("#zejArtFile"),preview=shade.querySelector("#zejArtPreview"),crop=shade.querySelector("#zejArtCrop");
 const saved=readPhoto();if(saved&&saved.src){preview.src=saved.src;preview.style.display="block";crop.style.display="block";crop.value=Number(saved.pos)||50}
 shade.querySelector("#zejArtChoose").addEventListener("click",()=>file.click());
 file.addEventListener("change",()=>{
  const f=file.files&&file.files[0];if(!f)return;
  if(!f.type.startsWith("image/")){alert("لطفاً یک فایل تصویری انتخاب کنید.");return}
  const reader=new FileReader();reader.onload=()=>{
   const im=new Image();im.onload=()=>{
    const scale=Math.min(1,1600/Math.max(im.width,im.height)),canvas=document.createElement("canvas");
    canvas.width=Math.max(1,Math.round(im.width*scale));canvas.height=Math.max(1,Math.round(im.height*scale));
    canvas.getContext("2d").drawImage(im,0,0,canvas.width,canvas.height);
    const src=canvas.toDataURL("image/jpeg",.82);preview.src=src;preview.style.display="block";crop.style.display="block";
    crop.value="50";crop.oninput=()=>{try{localStorage.setItem(KEY,JSON.stringify({src:src,pos:Number(crop.value)}))}catch(e){};apply()};
    try{localStorage.setItem(KEY,JSON.stringify({src:src,pos:50}))}catch(e){alert("حافظهٔ برنامه برای ذخیرهٔ این تصویر کافی نیست؛ تصویر کوچک‌تری انتخاب کنید.");return}
    write(PHOTO_ON,"true");write("zej_header_mode_v2","photo");apply();const modeSelect=document.getElementById("zejHeaderMode");if(modeSelect)modeSelect.value="photo";shade.classList.remove("open");
   };im.onerror=()=>alert("خواندن این تصویر ممکن نشد.");im.src=reader.result;
  };reader.readAsDataURL(f);
 });
 shade.querySelector("#zejArtReset").addEventListener("click",()=>{
  try{localStorage.removeItem(KEY)}catch(e){}write(PHOTO_ON,"false");write("zej_header_mode_v2","seasons");const modeSelect=document.getElementById("zejHeaderMode");if(modeSelect)modeSelect.value="seasons";preview.style.display="none";crop.style.display="none";apply();shade.classList.remove("open");
 });
 shade.querySelector("#zejArtClose").addEventListener("click",()=>shade.classList.remove("open"));
 shade.addEventListener("click",e=>{if(e.target===shade)shade.classList.remove("open")});
 const originalNavigate=window.yadakNavigate;
 if(typeof originalNavigate==="function"&&!originalNavigate.__zejHeaderSettingsHook){
  const wrappedNavigate=function(view){const result=originalNavigate.apply(this,arguments);if(view==="settings")setTimeout(mountSettings,0);return result;};
  wrappedNavigate.__zejHeaderSettingsHook=true;window.yadakNavigate=wrappedNavigate;
 }
 mountSettings();apply();polishHeader();
 /* Bridge the app's real weather condition to a persistent header effect on every view. */
 if(typeof window.yadakHomeWeatherRender==="function"&&!window.yadakHomeWeatherRender.__zejHeaderBridge){
  const original=window.yadakHomeWeatherRender;
  const wrapped=function(){const result=original.apply(this,arguments);setTimeout(()=>{const k=weatherKind();write("zej_header_weather_effect_v1",k);const h=getHeader();if(h)ensureHeaderEffects(h);},0);return result;};
  wrapped.__zejHeaderBridge=true;window.yadakHomeWeatherRender=wrapped;
 }
 /* Keep the dashboard on real local weather after the bridge is installed. */
 if(typeof window.yadakHomeDisplaySet==="function"){
  try{if(localStorage.getItem("zej_home_display_mode_v1")!=="weather")window.yadakHomeDisplaySet("weather");}catch(e){window.yadakHomeDisplaySet("weather");}
 }
 const observer=new MutationObserver(()=>{mountSettings();const h=getHeader();if(h)ensureHeaderEffects(h);polishHeader()});
 observer.observe(document.documentElement,{childList:true,subtree:true});
 const headerTimer=setInterval(()=>{const h=getHeader();if(h)ensureHeaderEffects(h)},1200);
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init,{once:true});else init();
})();
"""
    html=html.replace("</body>","<script>"+js+"</script></body>",1)
    scripts=re.findall(r"<script\b[^>]*>([\s\S]*?)</script>",html,re.I)
    for i,src in enumerate(scripts):
        if not src.strip():continue
        with tempfile.NamedTemporaryFile("w",suffix=".js",encoding="utf-8") as f:
            f.write(src);f.flush()
            result=subprocess.run(["node","--check",f.name],capture_output=True,text=True)
            if result.returncode:raise SystemExit(f"JS syntax failure in script {i}: {result.stderr}")
    required=['ZEJ_HEADER_ART_GALLERY_V1','تصویر دلخواه سربرگ','type="file"','accept="image/*"','FileReader','localStorage.setItem(KEY','id="zejHeaderMode"','value="photo"','value="seasons"','ZEJ_HEADER_REFINEMENT_V2','zej-header-logo','zej-header-datetime-glass','zej-reminder-owl','min-height:252px!important']
    for token in required:
        if token not in html:raise SystemExit("Missing header feature: "+token)
    p.write_text(html,encoding="utf-8")
    print("ZEJ_HEADER_ART_GALLERY_AND_INDEPENDENT_TOGGLES_APPLIED",p)
if not any(p.exists() for p in targets):
    raise SystemExit("No Zej HTML asset found")
