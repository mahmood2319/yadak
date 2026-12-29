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
 min-height:230px!important;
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
#zejHeaderArrange{position:absolute;z-index:8;left:10px;bottom:8px;border:1px solid #ffffff80;border-radius:12px;padding:7px 10px;background:rgba(15,27,40,.34);color:#fff;font:700 12px inherit;backdrop-filter:blur(5px);-webkit-backdrop-filter:blur(5px)}
.app>header.zej-arrange-mode [data-zej-draggable="1"]{outline:1px dashed rgba(255,255,255,.9)!important;outline-offset:3px!important;cursor:grab!important;touch-action:none!important}
.app>header.zej-arrange-mode [data-zej-draggable="1"]:active{cursor:grabbing!important}
#zejHeaderArrangePanel{position:absolute;z-index:9;left:10px;bottom:48px;display:none;gap:6px}
.app>header.zej-arrange-mode #zejHeaderArrangePanel{display:flex}
#zejHeaderArrangePanel button{border:1px solid #ffffff80;border-radius:10px;padding:7px 9px;background:rgba(15,27,40,.58);color:#fff;font:700 11px inherit}
"""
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
function apply(){
 const h=getHeader();if(!h)return;
 const photo=readPhoto(),photoOn=read(PHOTO_ON,"true")==="true"&&!!(photo&&photo.src);
 const glassOn=read(GLASS_ON,"false")==="true";
 h.setAttribute("data-zej-photo",photoOn?"on":"off");
 h.setAttribute("data-zej-glass",glassOn?"on":"off");
 if(photoOn){
  h.style.setProperty("background-image","url("+JSON.stringify(photo.src)+")","important");
  h.style.setProperty("background-size","cover","important");
  h.style.setProperty("background-position","center "+(Number(photo.pos)||50)+"%","important");
  h.style.setProperty("background-repeat","no-repeat","important");
 }else{
  ["background-image","background-size","background-position","background-repeat"].forEach(k=>h.style.removeProperty(k));
 }
 const mode=document.getElementById("zejHeaderMode");
 if(mode)mode.value=photoOn?"photo":"glass";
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
 let open=root.querySelector("#zejArtOpen");
 if(!open){
  open=document.createElement("button");open.id="zejArtOpen";open.type="button";open.textContent="🎨 تنظیم تصویر سربرگ";
  open.addEventListener("click",()=>document.getElementById("zejArtShade").classList.add("open"));
  const heading=[...root.querySelectorAll("h1,h2,h3,h4,label")].find(e=>(e.textContent||"").includes("تنظیمات"));
  if(heading&&heading.parentElement)heading.parentElement.insertAdjacentElement("afterend",open);else root.appendChild(open);
 }
 let controls=root.querySelector("#zejHeaderIndependentControls");
 if(!controls){
  controls=document.createElement("div");controls.id="zejHeaderIndependentControls";
  controls.innerHTML='<label for="zejHeaderMode">حالت سربرگ</label><select id="zejHeaderMode" style="width:100%;padding:11px 12px;border:1px solid #cbd5df;border-radius:12px;background:#fff;color:#293746;font:inherit"><option value="photo">تصویر انتخابی (بدون افکت شیشه‌ای)</option><option value="glass">ظاهر شیشه‌ای (بدون تصویر)</option></select>';
  open.insertAdjacentElement("afterend",controls);
  controls.querySelector("#zejHeaderMode").addEventListener("change",e=>{const photo=e.target.value==="photo";write(PHOTO_ON,String(photo));write(GLASS_ON,String(!photo));apply()});
 }
 apply();return true;
}
function setupHeaderArrangement(){
 const h=getHeader();if(!h||h.dataset.zejArrangeReady==="1")return;
 h.dataset.zejArrangeReady="1";h.style.position="relative";
 const edit=document.createElement("button");edit.type="button";edit.id="zejHeaderArrange";edit.textContent="جابجایی اجزا";
 const panel=document.createElement("div");panel.id="zejHeaderArrangePanel";
 panel.innerHTML='<button type="button" id="zejHeaderArrangeDone">پایان</button><button type="button" id="zejHeaderArrangeReset">بازنشانی</button>';
 h.append(edit,panel);
 let active=false;
 const selectors=[".header-date",".header-clock",".header-time","img"];
 function targets(){
  const all=[...h.querySelectorAll(selectors.join(","))];
  return all.filter(el=>!all.some(other=>other!==el&&other.contains(el)));
 }
 function key(el,i){return el.matches("img")?"img:"+((el.getAttribute("alt")||el.getAttribute("src")||"image").split("/").pop())+":"+i:"node:"+[...el.classList].sort().join(".")+":"+i}
 function load(){
  let saved={};try{saved=JSON.parse(localStorage.getItem("zej_header_layout_v1")||"{}")||{}}catch(e){}
  targets().forEach((el,i)=>{const k=key(el,i),v=saved[k]||{x:0,y:0};el.dataset.zejDragKey=k;el.dataset.zejDraggable="1";el.style.setProperty("--zej-drag-x",v.x+"px");el.style.setProperty("--zej-drag-y",v.y+"px");el.style.transform="translate3d(var(--zej-drag-x),var(--zej-drag-y),0)";el.draggable=false});
 }
 function persist(el,x,y){let saved={};try{saved=JSON.parse(localStorage.getItem("zej_header_layout_v1")||"{}")||{}}catch(e){}saved[el.dataset.zejDragKey]={x,y};try{localStorage.setItem("zej_header_layout_v1",JSON.stringify(saved))}catch(e){}}
 function setMode(v){active=v;h.classList.toggle("zej-arrange-mode",v);edit.textContent=v?"چیدمان فعال است":"جابجایی اجزا"}
 edit.addEventListener("click",()=>setMode(!active));
 panel.querySelector("#zejHeaderArrangeDone").addEventListener("click",()=>setMode(false));
 panel.querySelector("#zejHeaderArrangeReset").addEventListener("click",()=>{try{localStorage.removeItem("zej_header_layout_v1")}catch(e){}targets().forEach(el=>{el.style.removeProperty("transform");el.style.removeProperty("--zej-drag-x");el.style.removeProperty("--zej-drag-y")});load()});
 load();
 h.addEventListener("pointerdown",e=>{
  if(!active||!e.target.closest("[data-zej-draggable='1']"))return;
  const el=e.target.closest("[data-zej-draggable='1']");if(!el||e.target.closest("button"))return;
  e.preventDefault();const startX=e.clientX,startY=e.clientY;
  const x=parseFloat(el.style.getPropertyValue("--zej-drag-x"))||0,y=parseFloat(el.style.getPropertyValue("--zej-drag-y"))||0;
  try{el.setPointerCapture(e.pointerId)}catch(_){}
  const move=ev=>{const nx=x+ev.clientX-startX,ny=y+ev.clientY-startY;el.style.setProperty("--zej-drag-x",nx+"px");el.style.setProperty("--zej-drag-y",ny+"px");el.style.transform="translate3d("+nx+"px,"+ny+"px,0)";el.dataset.zejNewX=nx;el.dataset.zejNewY=ny};
  const end=()=>{el.removeEventListener("pointermove",move);el.removeEventListener("pointerup",end);el.removeEventListener("pointercancel",end);persist(el,parseFloat(el.dataset.zejNewX)||x,parseFloat(el.dataset.zejNewY)||y)};
  el.addEventListener("pointermove",move);el.addEventListener("pointerup",end);el.addEventListener("pointercancel",end);
 },{passive:false});
}
function init(){
 const shade=document.createElement("div");shade.id="zejArtShade";
 shade.innerHTML='<section id="zejArtPanel" role="dialog" aria-modal="true"><h3>تصویر دلخواه سربرگ</h3><p>یکی از دو حالت را انتخاب کنید: تصویر سربرگ بدون افکت شیشه‌ای، یا ظاهر شیشه‌ای ساده بدون تصویر.</p><img id="zejArtPreview" alt="پیش‌نمایش تصویر انتخابی"><input id="zejArtCrop" type="range" min="0" max="100" value="50" aria-label="تنظیم جای تصویر"><div id="zejArtActions"><button type="button" class="primary" id="zejArtChoose">انتخاب تصویر از گوشی</button><button type="button" id="zejArtReset">حذف تصویر انتخابی</button><button type="button" id="zejArtClose">بستن</button></div><input id="zejArtFile" type="file" accept="image/*"></section>';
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
    write(PHOTO_ON,"true");apply();shade.classList.remove("open");
   };im.onerror=()=>alert("خواندن این تصویر ممکن نشد.");im.src=reader.result;
  };reader.readAsDataURL(f);
 });
 shade.querySelector("#zejArtReset").addEventListener("click",()=>{
  try{localStorage.removeItem(KEY)}catch(e){}write(PHOTO_ON,"false");preview.style.display="none";crop.style.display="none";apply();shade.classList.remove("open");
 });
 shade.querySelector("#zejArtClose").addEventListener("click",()=>shade.classList.remove("open"));
 shade.addEventListener("click",e=>{if(e.target===shade)shade.classList.remove("open")});
 mountSettings();apply();setupHeaderArrangement();
 const observer=new MutationObserver(()=>{mountSettings();apply();setupHeaderArrangement()});
 observer.observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:["class","hidden","aria-hidden"]});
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
    required=['ZEJ_HEADER_ART_GALLERY_V1','تصویر دلخواه سربرگ','type="file"','accept="image/*"','FileReader','localStorage.setItem(KEY','id="zejHeaderMode"','value="photo"','value="glass"','id="zejHeaderArrange"','zej_header_layout_v1','min-height:230px!important']
    for token in required:
        if token not in html:raise SystemExit("Missing header feature: "+token)
    p.write_text(html,encoding="utf-8")
    print("ZEJ_HEADER_ART_GALLERY_AND_INDEPENDENT_TOGGLES_APPLIED",p)
if not any(p.exists() for p in targets):
    raise SystemExit("No Zej HTML asset found")
