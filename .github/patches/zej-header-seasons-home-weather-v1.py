from pathlib import Path
import re, subprocess, tempfile
p=Path('project/native-android/app/src/main/assets/index.html')
h=p.read_text(encoding='utf-8')
marker='ZEJ_HEADER_SEASONS_HOME_WEATHER_V1'
if marker in h: raise SystemExit('Patch already applied')
css=r"""
/* ZEJ_HEADER_SEASONS_HOME_WEATHER_V1 */
.app>header{position:relative!important;isolation:isolate!important;overflow:hidden!important}
.app>header>.zej-header-season-art{position:absolute!important;inset:0!important;z-index:0!important;display:block;background-size:cover!important;background-position:center!important;background-repeat:no-repeat!important;border-radius:inherit!important;pointer-events:none!important;overflow:hidden!important;transition:background-image .45s ease,filter .45s ease}
.app>header>.zej-header-season-art:after{content:"";position:absolute;inset:0;background:linear-gradient(105deg,rgba(16,32,43,.16),rgba(255,255,255,.08) 48%,rgba(16,32,43,.24))}
.app>header[data-zej-header-mode="photo"]>.zej-header-season-art{display:none!important}
.app>header>.zej-header-weather-effects{z-index:1!important}
.app>header>.zej-header-season-art~*:not(.zej-header-weather-effects){position:relative;z-index:3!important}
#zejHeaderIndependentControls .zej-header-choice{display:grid;gap:6px;margin-top:10px}
#zejHeaderIndependentControls .zej-header-choice label{display:block;font-weight:800;color:#293746}
#zejHeaderIndependentControls .zej-header-choice select{width:100%;min-height:43px;padding:9px 11px;border:1px solid #cbd5df;border-radius:12px;background:#fff;color:#293746;font:inherit}
#zejHeaderIndependentControls .zej-header-help{font-size:11px;line-height:1.8;color:#64748b;margin:3px 0 0}
.app>header>.zej-header-weather-effects.rain:before,.app>header>.zej-header-weather-effects.storm:before{background-image:repeating-linear-gradient(108deg,transparent 0 17px,rgba(238,249,255,.58) 18px,transparent 20px 32px)!important;animation:zejRainFall .72s linear infinite!important;opacity:.78!important}
.app>header>.zej-header-weather-effects.snow:before{background-image:radial-gradient(circle,rgba(255,255,255,.98) 0 2px,transparent 3px),radial-gradient(circle,rgba(255,255,255,.86) 0 1.5px,transparent 2.5px)!important;background-size:39px 43px,67px 73px!important;animation:zejSnowFall 6s linear infinite!important;opacity:.9!important}
.app>header>.zej-header-weather-effects.cloud:before{background:radial-gradient(ellipse at 20% 30%,rgba(255,255,255,.4),transparent 34%),radial-gradient(ellipse at 75% 24%,rgba(255,255,255,.34),transparent 33%)!important;animation:zejCloudDrift 15s ease-in-out infinite alternate!important}
.app>header>.zej-header-weather-effects.leaves:before{background:radial-gradient(ellipse 6px 11px at 18% 12%,rgba(194,119,57,.92) 0 65%,transparent 70%),radial-gradient(ellipse 5px 9px at 64% 5%,rgba(211,150,68,.92) 0 65%,transparent 70%),radial-gradient(ellipse 6px 10px at 88% 20%,rgba(171,91,51,.88) 0 65%,transparent 70%)!important;animation:zejLeafDrift 5.5s ease-in-out infinite!important;opacity:.9!important}
.app>header>.zej-header-weather-effects.wind:before{background:repeating-linear-gradient(0deg,transparent 0 17px,rgba(255,255,255,.6) 18px 19px,transparent 20px 34px)!important;animation:zejWindSweep 3.4s ease-in-out infinite!important;opacity:.75!important}
@media(prefers-reduced-motion:reduce){.app>header>.zej-header-weather-effects:before,.app>header>.zej-header-weather-effects:after{animation:none!important}.app>header>.zej-header-season-art{transition:none!important}}
"""
h=h.replace('</head>','<style id="zej-header-seasons-home-weather-style">'+css+'</style></head>',1)
js=r"""
/* ZEJ_HEADER_SEASONS_HOME_WEATHER_V1 */
(function(){
"use strict";
const MODE_KEY="zej_header_mode_v2",SEASON_KEY="zej_header_season_v1",EFFECT_KEY="zej_header_effect_v1";
const seasons=["spring","summer","autumn","winter"];
let timer=null,rotation=0;
function read(k,d){try{const v=localStorage.getItem(k);return v===null?d:v}catch(e){return d}}
function write(k,v){try{localStorage.setItem(k,v)}catch(e){}}
function header(){return document.querySelector(".app>header")||document.querySelector("header")}
function selectedSeason(){return read(SEASON_KEY,"auto")}
function currentSeason(){const s=selectedSeason();return s!=="auto"&&seasons.includes(s)?s:seasons[rotation%4]}
function effectForSeason(s){return s==="spring"?"rain":s==="summer"?"cloud":s==="autumn"?"leaves":"snow"}
function chosenEffect(s){const e=read(EFFECT_KEY,"auto");return e==="auto"?effectForSeason(s):e}
function ensureLayers(h){
 let art=h.querySelector(":scope > .zej-header-season-art");
 if(!art){art=document.createElement("div");art.className="zej-header-season-art";art.setAttribute("aria-hidden","true");h.insertBefore(art,h.firstChild)}
 let fx=h.querySelector(":scope > .zej-header-weather-effects");
 if(!fx){fx=document.createElement("div");fx.className="zej-header-weather-effects";fx.setAttribute("aria-hidden","true");h.insertBefore(fx,art.nextSibling)}
 return {art,fx};
}
function renderHeader(){
 const h=header();if(!h)return;
 const {art,fx}=ensureLayers(h),mode=read(MODE_KEY,"seasons"),photo=h.getAttribute("data-zej-photo")==="on";
 const photoMode=mode==="photo"&&photo;
 h.setAttribute("data-zej-header-mode",photoMode?"photo":"seasons");
 const s=currentSeason();h.setAttribute("data-zej-header-season",s);
 art.style.backgroundImage='url("illustrations/season-'+s+'.svg")';
 art.style.display=photoMode?"none":"block";
 const effect=chosenEffect(s);fx.className="zej-header-weather-effects "+(effect==="none"?"none":effect);
 fx.style.display=effect==="none"?"none":"block";
 const seasonSel=document.getElementById("zejHeaderSeason"),effectSel=document.getElementById("zejHeaderEffect");
 if(seasonSel&&seasonSel.value!==selectedSeason())seasonSel.value=selectedSeason();
 if(effectSel&&effectSel.value!==read(EFFECT_KEY,"auto"))effectSel.value=read(EFFECT_KEY,"auto");
}
function syncWeatherBelow(){
 write("zej_home_display_mode_v1","weather");
 const slider=document.getElementById("seasonSlider"),card=document.getElementById("homeWeatherCard");
 if(slider)slider.style.setProperty("display","none","important");
 if(card)card.style.setProperty("display","block","important");
 if(typeof window.yadakHomeDisplaySet==="function")window.yadakHomeDisplaySet("weather");
 const loc=typeof window.yadakWeatherReadLocation==="function"?window.yadakWeatherReadLocation():null;
 if(loc&&typeof window.yadakWeatherRefresh==="function")window.yadakWeatherRefresh();
 else if(!loc&&typeof window.yadakHomeWeatherMessage==="function")window.yadakHomeWeatherMessage("برای نمایش هوای منطقه، شهر را در بخش هواشناسی انتخاب کن.");
}
function mountControls(){
 const root=document.querySelector("#settings");if(!root)return;
 const oldMode=root.querySelector("#homeDisplayMode");if(oldMode){const f=oldMode.closest(".field");if(f)f.remove();else oldMode.remove()}
 const oldEffect=root.querySelector("#seasonEffectSelect");if(oldEffect){const f=oldEffect.closest(".field");if(f)f.remove();else oldEffect.remove()}
 const oldImage=root.querySelector("#seasonImageFile");if(oldImage){const f=oldImage.closest(".field");if(f)f.remove();else oldImage.remove()}
 const oldInfo=root.querySelector("#seasonImageInfo");if(oldInfo)oldInfo.remove();
 const oldTitle=[...root.querySelectorAll("h3")].find(x=>(x.textContent||"").includes("اسلایدر طبیعت متحرک"));if(oldTitle){const f=oldTitle.closest(".field");if(f)f.remove()}
 let controls=root.querySelector("#zejHeaderIndependentControls");
 if(!controls){
  let open=root.querySelector("#zejArtOpen");
  if(!open){open=document.createElement("button");open.id="zejArtOpen";open.type="button";open.textContent="🖼 انتخاب تصویر سربرگ";open.addEventListener("click",()=>document.getElementById("zejArtShade")?.classList.add("open"));const heading=root.querySelector("h3");if(heading)heading.insertAdjacentElement("afterend",open);else root.prepend(open)}
  controls=document.createElement("div");controls.id="zejHeaderIndependentControls";
  controls.innerHTML='<label for="zejHeaderMode">نوع سربرگ</label><select id="zejHeaderMode" style="width:100%;padding:11px 12px;border:1px solid #cbd5df;border-radius:12px;background:#fff;color:#293746;font:inherit"><option value="seasons">چهار فصل</option><option value="photo">تصویر انتخابی از گوشی</option></select>';
  open.insertAdjacentElement("afterend",controls);
  const mode=controls.querySelector("#zejHeaderMode");
  mode.value=read(MODE_KEY,"seasons");
  mode.addEventListener("change",()=>{
   write(MODE_KEY,mode.value);
   let photo=null;try{photo=JSON.parse(localStorage.getItem("zej_header_art_gallery_v1")||"null")}catch(e){}
   const h=header();
   if(mode.value==="photo"&&photo&&photo.src){h?.setAttribute("data-zej-photo","on");if(h){h.style.setProperty("background-image",'url('+JSON.stringify(photo.src)+')',"important");h.style.setProperty("background-size","cover","important");h.style.setProperty("background-position","center "+(Number(photo.pos)||50)+"%","important")}}
   else {h?.setAttribute("data-zej-photo","off");if(mode.value==="photo")document.getElementById("zejArtShade")?.classList.add("open")}
   renderHeader();
  });
 }
 function add(id,label,options,help){
  let wrap=controls.querySelector("#"+id+"Wrap");
  if(!wrap){wrap=document.createElement("div");wrap.className="zej-header-choice";wrap.id=id+"Wrap";const l=document.createElement("label");l.htmlFor=id;l.textContent=label;const sel=document.createElement("select");sel.id=id;options.forEach(([v,t])=>{const o=document.createElement("option");o.value=v;o.textContent=t;sel.appendChild(o)});wrap.append(l,sel);const p=document.createElement("p");p.className="zej-header-help";p.textContent=help;wrap.appendChild(p);controls.appendChild(wrap)}
  return wrap.querySelector("select");
 }
 const season=add("zejHeaderSeason","نمایش فصل در سربرگ",[["auto","چرخش خودکار چهار فصل"],["spring","بهار"],["summer","تابستان"],["autumn","پاییز"],["winter","زمستان"]],"در حالت خودکار، تصویر سربرگ میان چهار فصل جابه‌جا می‌شود.");
 const effect=add("zejHeaderEffect","افکت روی سربرگ",[["auto","هماهنگ با فصل"],["rain","باران"],["snow","برف"],["cloud","ابرهای متحرک"],["leaves","برگ‌های پاییزی"],["wind","وزش باد"],["storm","باران و رعدوبرق"],["none","بدون افکت"]],"افکت روی تصویر چهار فصل و تصویر انتخابی از گوشی اجرا می‌شود.");
 if(season&&!season.dataset.bound){season.dataset.bound="1";season.value=selectedSeason();season.addEventListener("change",()=>{write(SEASON_KEY,season.value);rotation=0;renderHeader()})}
 if(effect&&!effect.dataset.bound){effect.dataset.bound="1";effect.value=read(EFFECT_KEY,"auto");effect.addEventListener("change",()=>{write(EFFECT_KEY,effect.value);renderHeader()})}
 const mode=controls.querySelector("#zejHeaderMode");if(mode&&!mode.dataset.bound){mode.dataset.bound="1";mode.addEventListener("change",()=>setTimeout(renderHeader,100))}
}
function startRotation(){if(timer)clearInterval(timer);timer=setInterval(()=>{if(selectedSeason()==="auto"&&read(MODE_KEY,"seasons")!=="photo"){rotation=(rotation+1)%4;renderHeader()}},10000)}
function init(){
 syncWeatherBelow();mountControls();renderHeader();
 const h=header();if(h){const obs=new MutationObserver(()=>renderHeader());obs.observe(h,{attributes:true,attributeFilter:["data-zej-photo","style"]})}
 const settings=document.getElementById("settings");if(settings){const obs=new MutationObserver(()=>mountControls());obs.observe(settings,{childList:true,subtree:true})}
 document.addEventListener("click",e=>{if(e.target.closest("#zejArtReset"))setTimeout(renderHeader,120);if(e.target.closest("#zejArtChoose"))setTimeout(renderHeader,120)});
 startRotation();setTimeout(syncWeatherBelow,700);
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init,{once:true});else init();
})();
"""
h=h.replace('</body>','<script>'+js+'</script></body>',1)
scripts=re.findall(r'<script\b[^>]*>([\s\S]*?)</script>',h,re.I)
for i,src in enumerate(scripts):
 if not src.strip(): continue
 with tempfile.NamedTemporaryFile('w',suffix='.js',encoding='utf-8') as f:
  f.write(src);f.flush();r=subprocess.run(['node','--check',f.name],capture_output=True,text=True)
  if r.returncode: raise SystemExit(f'JS syntax error script {i}: {r.stderr}')
for token in [marker,'add("zejHeaderSeason"','add("zejHeaderEffect"','yadakHomeDisplaySet("weather")']:
 if token not in h: raise SystemExit('Missing expected token '+token)
p.write_text(h,encoding='utf-8')
print('ZEJ_HEADER_SEASONS_HOME_WEATHER_V1_APPLIED')
print('HEADER_SEASONS_AND_PHONE_IMAGE_EFFECTS_READY')
print('HOME_WEATHER_CARD_FORCED_VISIBLE')
print('INLINE_JAVASCRIPT_SYNTAX_VALIDATED')
