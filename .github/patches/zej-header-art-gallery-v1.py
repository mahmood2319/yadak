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
    if "</body>" not in html:
        raise SystemExit("HTML body closing tag missing")
    html=html.replace("</body>", r"""
<style id="zej-header-art-gallery-style">
#zejArtOpen{border:1px solid #ffffff66;border-radius:14px;padding:9px 13px;background:linear-gradient(135deg,#f4e5c9,#d7e5e5);color:#34414a;font:700 13px inherit;cursor:pointer;box-shadow:0 5px 18px #15202a22}
#zejArtShade{position:fixed;inset:0;z-index:99990;background:#10151dcc;backdrop-filter:blur(8px);display:none;align-items:center;justify-content:center;padding:16px}
#zejArtShade.open{display:flex}
#zejArtPanel{width:min(760px,100%);max-height:88vh;overflow:auto;background:#faf7f0;color:#292a2b;border:1px solid #d8cbb8;border-radius:24px;padding:18px;box-shadow:0 24px 80px #0006;direction:rtl;font-family:inherit}
#zejArtPanel h3{margin:0 0 5px;font-size:19px;color:#292a2b}
#zejArtPanel p{margin:0 0 14px;color:#69645d;font-size:13px;line-height:1.9}
</style>
<script id="zej-header-art-gallery-script">
/* ZEJ_HEADER_ART_GALLERY_V1 */
(function(){
"use strict";
const KEY="zej_header_art_gallery_v1";
function getHeader(){return document.querySelector(".app>header")||document.querySelector("header")}
function apply(src,position){
 const h=getHeader(); if(!h)return;
 h.style.setProperty("background-image","linear-gradient(90deg,rgba(255,255,255,.70),rgba(255,255,255,.24)),url('"+src+"')","important");
 h.style.setProperty("background-size","cover","important");h.style.setProperty("background-position","center "+(position||50)+"%","important");h.style.setProperty("background-repeat","no-repeat","important");
 h.style.borderRadius="24px";h.style.border="1px solid rgba(255,255,255,.55)";
}
function save(src,pos){try{localStorage.setItem(KEY,JSON.stringify({src:src,pos:pos||50}))}catch(e){alert("حافظهٔ برنامه برای ذخیرهٔ این تصویر کافی نیست؛ تصویر کوچک‌تری انتخاب کنید.");return}apply(src,pos)}
function findSettingsRoot(){
 const visible=e=>!!(e&&e.getClientRects().length&&getComputedStyle(e).visibility!=="hidden"&&getComputedStyle(e).display!=="none");
 const direct=["#settings","#settingsPage","#settingPage","[data-page='settings']",".settings-page",".settingsPage","#page-settings"];
 for(const sel of direct){const e=document.querySelector(sel);if(visible(e))return e}
 const candidates=[...document.querySelectorAll("main,section,article,[role='main'],.page,.tab-content,.content")].filter(visible);
 const scored=candidates.map(e=>{const t=(e.innerText||"").trim();const id=(e.id+" "+e.className).toLowerCase();let score=0;if(/setting/.test(id))score+=100;if(/تنظیمات/.test(t))score+=20;if(t.length<5000)score+=5;if(e.querySelector("input,select,button"))score+=5;return {e,score}}).filter(x=>x.score>=20).sort((a,b)=>b.score-a.score);
 return scored.length?scored[0].e:null;
}
function mountSettingsButton(){
 const root=findSettingsRoot();if(!root)return false;
 if(root.querySelector("#zejArtOpen"))return true;
 const open=document.createElement("button");open.id="zejArtOpen";open.type="button";open.textContent="🎨 تنظیم تصویر سربرگ";
 open.addEventListener("click",()=>document.getElementById("zejArtShade").classList.add("open"));
 const heading=[...root.querySelectorAll("h1,h2,h3,h4,label")].find(e=>(e.textContent||"").includes("تنظیمات"));
 if(heading&&heading.parentElement)heading.parentElement.insertAdjacentElement("afterend",open);else root.appendChild(open);
 return true;
}
function init(){
 const header=getHeader();
 let saved=null;try{saved=JSON.parse(localStorage.getItem(KEY)||"null")}catch(e){}
 if(saved&&saved.src)apply(saved.src,saved.pos);
 if(!document.getElementById("zejArtOpen"))mountSettingsButton();
 const shade=document.createElement("div");shade.id="zejArtShade";
 shade.innerHTML='<section id="zejArtPanel" role="dialog" aria-modal="true"><h3>تصویر دلخواه سربرگ</h3><p>می‌توانید یک تصویر دلخواه از گالری گوشی انتخاب کنید. تصویر انتخابی فقط برای سربرگ استفاده می‌شود و هر زمان خواستید می‌توانید آن را تغییر دهید یا به حالت پیش‌فرض برگردانید.</p><img id="zejArtPreview" alt="پیش‌نمایش تصویر انتخابی"><input id="zejArtCrop" type="range" min="0" max="100" value="50" aria-label="تنظیم جای تصویر"><div id="zejArtActions"><button type="button" class="primary" id="zejArtChoose">انتخاب تصویر از گوشی</button><button type="button" id="zejArtReset">بازگشت به سربرگ پیش‌فرض</button><button type="button" id="zejArtClose">بستن</button></div><input id="zejArtFile" type="file" accept="image/*"></section>';
 document.body.appendChild(shade);
 const file=shade.querySelector("#zejArtFile"),preview=shade.querySelector("#zejArtPreview"),crop=shade.querySelector("#zejArtCrop");
 shade.querySelector("#zejArtChoose").addEventListener("click",()=>file.click());
 file.addEventListener("change",()=>{
  const f=file.files&&file.files[0];if(!f)return;
  if(!f.type.startsWith("image/")){alert("لطفاً یک فایل تصویری انتخاب کنید.");return}
  const reader=new FileReader();reader.onload=()=>{
   const im=new Image();im.onload=()=>{
    const scale=Math.min(1,1600/Math.max(im.width,im.height));const canvas=document.createElement("canvas");
    canvas.width=Math.max(1,Math.round(im.width*scale));canvas.height=Math.max(1,Math.round(im.height*scale));
    canvas.getContext("2d").drawImage(im,0,0,canvas.width,canvas.height);
    const src=canvas.toDataURL("image/jpeg",.82);preview.src=src;preview.style.display="block";crop.style.display="block";
    crop.value="50";crop.oninput=()=>apply(src,Number(crop.value));
    save(src,50);shade.querySelector("#zejArtActions .primary").textContent="تصویر انتخاب شد ✓";
   };im.onerror=()=>alert("خواندن این تصویر ممکن نشد.");im.src=reader.result;
  };reader.readAsDataURL(f);
 });
 shade.querySelector("#zejArtReset").addEventListener("click",()=>{try{localStorage.removeItem(KEY)}catch(e){}const h=getHeader();if(h){h.style.removeProperty("background-image");h.style.removeProperty("background-size");h.style.removeProperty("background-position");h.style.removeProperty("background-repeat");h.style.removeProperty("border");h.style.removeProperty("border-radius")}preview.style.display="none";crop.style.display="none";shade.classList.remove("open")});
 shade.querySelector("#zejArtClose").addEventListener("click",()=>shade.classList.remove("open"));
 shade.addEventListener("click",e=>{if(e.target===shade)shade.classList.remove("open")});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init,{once:true});else init();
const observer=new MutationObserver(()=>{const root=findSettingsRoot();if(root&&!root.querySelector("#zejArtOpen"))mountSettingsButton()});
observer.observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:["class","style","hidden","aria-hidden"]});
})();
</script>
</body>""",1)
    scripts=re.findall(r"<script\b[^>]*>([\s\S]*?)</script>",html,re.I)
    js=scripts[-1]
    with tempfile.NamedTemporaryFile("w",suffix=".js",encoding="utf-8") as f:
        f.write(js);f.flush()
        r=subprocess.run(["node","--check",f.name],capture_output=True,text=True)
        if r.returncode: raise SystemExit(r.stderr)
    p.write_text(html,encoding="utf-8")
    print("ZEJ_HEADER_ART_GALLERY_APPLIED",p)
if not any(p.exists() for p in targets):
    raise SystemExit("No Zej HTML asset found")
