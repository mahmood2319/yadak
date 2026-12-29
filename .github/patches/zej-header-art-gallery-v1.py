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
#zejArtGrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.zej-art-card{border:1px solid #ded4c5;background:#fffdf8;border-radius:16px;padding:7px;text-align:right;cursor:pointer;color:#38332d}
.zej-art-card img{display:block;width:100%;height:112px;object-fit:cover;border-radius:11px;background:#eee7dc}
.zej-art-card strong{display:block;padding:7px 4px 2px;font-size:13px}
#zejArtActions{display:flex;gap:8px;flex-wrap:wrap;margin-top:15px}
#zejArtActions button{border:0;border-radius:12px;padding:11px 14px;font:700 13px inherit;cursor:pointer;background:#e8dfd1;color:#3b342d}
#zejArtActions .primary{background:#536c68;color:white}
#zejArtFile{display:none}
#zejArtPreview{display:none;width:100%;height:125px;object-fit:cover;border-radius:13px;margin-top:12px;background:#e8e0d4}
#zejArtCrop{display:none;width:100%;margin-top:10px;accent-color:#647f78}
@media(max-width:480px){#zejArtGrid{grid-template-columns:1fr 1fr}#zejArtPanel{padding:13px;border-radius:19px}.zej-art-card img{height:92px}}
</style>
<script id="zej-header-art-gallery-script">
/* ZEJ_HEADER_ART_GALLERY_V1 */
(function(){
"use strict";
const KEY="zej_header_art_gallery_v1";
const drawings=[
{title:"باغ ایرانی · مینیمال",bg:"#e9eee3",svg:'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 300"><rect width="900" height="300" fill="#e9eee3"/><circle cx="720" cy="76" r="38" fill="#d9b77d" opacity=".8"/><path d="M0 230 Q180 180 330 228 T650 220 T900 225 V300 H0Z" fill="#c5d4bd"/><path d="M0 258 Q190 218 360 255 T700 250 T900 252" fill="none" stroke="#6d8977" stroke-width="3"/><g fill="none" stroke="#66816f" stroke-width="5" stroke-linecap="round"><path d="M155 260Q145 185 180 112M180 190Q115 150 90 115M177 170Q230 130 245 90M410 260Q395 190 425 130M425 185Q365 160 350 120M427 170Q485 130 505 95"/></g><g fill="#a9bd9d"><ellipse cx="93" cy="111" rx="26" ry="12" transform="rotate(28 93 111)"/><ellipse cx="245" cy="88" rx="28" ry="13" transform="rotate(-28 245 88)"/><ellipse cx="350" cy="118" rx="26" ry="12" transform="rotate(25 350 118)"/><ellipse cx="505" cy="93" rx="27" ry="12" transform="rotate(-25 505 93)"/></g><path d="M0 275H900" stroke="#9a8062" stroke-width="2"/></svg>'},
{title:"طبیعت کلاسیک · منظره",bg:"#e8edf0",svg:'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 300"><rect width="900" height="300" fill="#e8edf0"/><circle cx="720" cy="78" r="42" fill="#e4c99a"/><path d="M0 220L170 95L310 220L465 72L680 235L790 145L900 225V300H0Z" fill="#a9b9b5"/><path d="M0 240Q180 185 340 245T650 235T900 240V300H0Z" fill="#7f9b8e"/><path d="M0 265Q190 225 390 268T900 260" fill="none" stroke="#e7e2d4" stroke-width="5"/><path d="M170 95L132 130L180 120L205 136ZM465 72L423 122L474 109L505 130Z" fill="#f5f1e8"/><g fill="#647e73"><path d="M95 240l28-95 28 95zM145 240l24-78 25 78zM745 245l31-100 31 100z"/></g></svg>'},
{title:"گل‌وبوته · نقاشی لطیف",bg:"#f3e8e7",svg:'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 300"><rect width="900" height="300" fill="#f3e8e7"/><path d="M0 258Q170 238 310 258T600 252T900 260" fill="none" stroke="#c6a9a1" stroke-width="3"/><g fill="none" stroke="#748b73" stroke-width="5" stroke-linecap="round"><path d="M150 260Q160 180 210 115M210 195Q145 170 120 130M208 175Q280 155 300 105M480 260Q465 190 510 120M500 190Q435 165 420 120M510 170Q575 140 600 95M740 260Q720 190 755 135"/></g><g fill="#d69eaa"><circle cx="210" cy="105" r="17"/><circle cx="190" cy="91" r="13"/><circle cx="230" cy="91" r="13"/><circle cx="195" cy="119" r="13"/><circle cx="225" cy="119" r="13"/><circle cx="510" cy="110" r="16"/><circle cx="490" cy="96" r="12"/><circle cx="530" cy="96" r="12"/><circle cx="495" cy="124" r="12"/><circle cx="525" cy="124" r="12"/></g><g fill="#e3c17d"><circle cx="210" cy="105" r="7"/><circle cx="510" cy="110" r="7"/></g><g fill="#a9b99b"><ellipse cx="120" cy="130" rx="24" ry="10" transform="rotate(30 120 130)"/><ellipse cx="300" cy="105" rx="25" ry="10" transform="rotate(-30 300 105)"/><ellipse cx="420" cy="120" rx="24" ry="10" transform="rotate(28 420 120)"/><ellipse cx="600" cy="95" rx="25" ry="10" transform="rotate(-28 600 95)"/></g></svg>'},
{title:"معماری ایرانی · کلاسیک",bg:"#eee7d9",svg:'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 300"><rect width="900" height="300" fill="#eee7d9"/><circle cx="730" cy="65" r="31" fill="#d9b77d"/><path d="M0 270H900" stroke="#9c8263" stroke-width="3"/><path d="M250 270V155Q250 70 360 70Q470 70 470 155V270Z" fill="#c7b59a"/><path d="M285 270V160Q285 105 360 105Q435 105 435 160V270Z" fill="#eee7d9"/><path d="M515 270V185Q515 130 590 130Q665 130 665 185V270Z" fill="#b4bca9"/><path d="M545 270V190Q545 158 590 158Q635 158 635 190V270Z" fill="#eee7d9"/><path d="M210 270V210H510V270" fill="#d6c6ad"/><g fill="none" stroke="#9b8060" stroke-width="3"><path d="M260 155Q360 40 460 155M525 185Q590 105 655 185"/><path d="M360 70V105M590 130V158"/></g><g fill="#8da08d"><path d="M90 270l30-105 30 105zM135 270l24-78 25 78zM760 270l30-105 30 105z"/></g></svg>'}
];
function data(svg){return "data:image/svg+xml;charset=utf-8,"+encodeURIComponent(svg)}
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
 shade.innerHTML='<section id="zejArtPanel" role="dialog" aria-modal="true"><h3>گالری تصویرسازی سربرگ</h3><p>نقاشی‌های مینیمال و کلاسیک را انتخاب کنید یا تصویر دلخواهتان را از گوشی بیاورید. انتخاب شما ذخیره می‌شود.</p><div id="zejArtGrid"></div><img id="zejArtPreview" alt="پیش‌نمایش تصویر انتخابی"><input id="zejArtCrop" type="range" min="0" max="100" value="50" aria-label="تنظیم جای تصویر"><div id="zejArtActions"><button type="button" class="primary" id="zejArtChoose">انتخاب تصویر از گوشی</button><button type="button" id="zejArtReset">بازگشت به سربرگ پیش‌فرض</button><button type="button" id="zejArtClose">بستن</button></div><input id="zejArtFile" type="file" accept="image/*"></section>';
 document.body.appendChild(shade);
 const grid=shade.querySelector("#zejArtGrid");
 drawings.forEach((d)=>{
  const card=document.createElement("button");card.type="button";card.className="zej-art-card";
  const im=document.createElement("img");im.src=data(d.svg);im.alt=d.title;
  const label=document.createElement("strong");label.textContent=d.title;
  card.append(im,label);card.addEventListener("click",()=>{save(data(d.svg),50);shade.classList.remove("open")});grid.appendChild(card);
 });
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
