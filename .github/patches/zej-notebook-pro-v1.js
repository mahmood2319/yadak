(() => {
"use strict";
if (window.zejNotebookProV1) return;
window.zejNotebookProV1 = true;
const KEY="zej_notebook_pro_settings_v1", TRASH_DAYS=30, DB="zej_notebook_media_v1";
const $=id=>document.getElementById(id);
const say=m=>typeof window.toast==="function"?window.toast(m):alert(m);
const esc=s=>String(s||"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const api=()=>window.zejNotebookAPI;
let settings={};try{settings=JSON.parse(localStorage.getItem(KEY)||"{}")||{};}catch(e){}
let unlocked=!settings.pinHash, pendingFiles=[], recorder=null, chunks=[], mediaStream=null;
const saveSettings=()=>localStorage.setItem(KEY,JSON.stringify(settings));
const dbOpen=()=>new Promise((resolve,reject)=>{const r=indexedDB.open(DB,1);r.onupgradeneeded=()=>{if(!r.result.objectStoreNames.contains("files"))r.result.createObjectStore("files",{keyPath:"id"});};r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error);});
const putMedia=async(file)=>{if(file.size>2*1024*1024)throw new Error("حجم هر فایل باید کمتر از ۲ مگابایت باشد.");const id="m_"+Date.now()+"_"+Math.random().toString(36).slice(2,7);const db=await dbOpen();await new Promise((ok,no)=>{const tx=db.transaction("files","readwrite");tx.objectStore("files").put({id,blob:file.blob||file,name:file.name||"فایل",type:file.type||"application/octet-stream",createdAt:Date.now()});tx.oncomplete=ok;tx.onerror=()=>no(tx.error);});db.close();return {id,name:file.name||"پیوست",type:file.type||"application/octet-stream",size:file.size||file.blob?.size||0};};
const getMedia=async id=>{const db=await dbOpen();const v=await new Promise((ok,no)=>{const r=db.transaction("files").objectStore("files").get(id);r.onsuccess=()=>ok(r.result);r.onerror=()=>no(r.error);});db.close();return v;};
const delMedia=async id=>{const db=await dbOpen();await new Promise(ok=>{const tx=db.transaction("files","readwrite");tx.objectStore("files").delete(id);tx.oncomplete=ok;});db.close();};
const styles=document.createElement("style");styles.id="zej-notebook-pro-style";styles.textContent=[
"#notebook .znp-tools{display:flex;flex-wrap:wrap;gap:7px;margin:9px 0 13px}",
"#notebook .znp-tools button,#notebook .znp-card-actions button{border:1px solid #dfcfbd;background:#fffaf3;color:#654b36;border-radius:10px;padding:8px 11px;font:inherit;font-size:12px;font-weight:800}",
"#notebook .znp-tools button.primary{background:#875b3e;color:white;border-color:#875b3e}",
"#notebook .znp-attachments{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}",
"#notebook .znp-attachment{font-size:11px;border-radius:8px;padding:5px 8px;background:#eee4d8;color:#654b36}",
"#notebook .znp-card-actions{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}",
"#notebook .znp-trash{border:1px solid #e8d8c8;border-radius:14px;padding:12px;margin:12px 0;background:#fff8f1}",
"#notebook .znp-lock{position:relative;z-index:4;border:1px solid #ddc7ad;border-radius:16px;background:#fff8ed;padding:18px;margin:12px 0;text-align:center}",
"#notebook .znp-lock input{width:100%;max-width:260px;padding:11px;border:1px solid #dfcfbd;border-radius:10px;font:inherit;text-align:center;margin:8px auto}",
"#notebook .znp-lock button{border:0;border-radius:10px;background:#875b3e;color:#fff;padding:9px 15px;font:inherit;font-weight:800;margin:4px}",
"#notebook .znp-muted{font-size:11px;color:#8a7867;line-height:1.8}",
"#notebook .znp-media-row{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}",
"#notebook .znp-media-row button{border:1px solid #e3d3c2;border-radius:8px;background:#fffaf3;color:#604a38;padding:5px 8px;font:inherit;font-size:11px}",
"#notebook .znb-card.znp-locked .znb-preview,#notebook .znb-card.znp-locked .znb-title-text{filter:blur(5px);user-select:none}",
"@media print{body *{visibility:hidden!important}#notebook,#notebook *{visibility:visible!important}#notebook{position:absolute;inset:0;background:white!important;color:black!important}#notebook .znp-tools,#notebook .znp-card-actions,#notebook .znb-actions,#notebook .znb-editor{display:none!important}#notebook .znb-card{break-inside:avoid;box-shadow:none!important;background:white!important}}"
].join("");document.head.appendChild(styles);
const attachControls=()=>{
 const body=$("znbBody");if(!body||$("znpEditorTools"))return;
 const box=document.createElement("div");box.id="znpEditorTools";box.className="znp-tools";
 box.innerHTML='<button type="button" data-znp-pick="image">🖼 افزودن عکس</button><button type="button" data-znp-pick="file">📎 افزودن فایل</button><button type="button" id="znpRecord">🎙 ضبط صدا</button><span class="znp-muted" id="znpRecordStatus"></span><input id="znpImageInput" type="file" accept="image/*" multiple hidden><input id="znpFileInput" type="file" multiple hidden>';
 body.insertAdjacentElement("afterend",box);
};
const attachToolbar=()=>{
 const count=$("znbCount");if(!count||$("znpMainTools"))return;
 const bar=document.createElement("div");bar.id="znpMainTools";bar.className="znp-tools";
 bar.innerHTML='<button type="button" id="znpTrash">🗑 سطل زباله</button><button type="button" id="znpShareAll">↗ اشتراک‌گذاری</button><button type="button" id="znpPdf">📄 خروجی PDF</button><button type="button" id="znpLock">🔒 قفل دفترچه</button>';
 count.insertAdjacentElement("afterend",bar);
};
const updateEntry=async()=>{
 if(!pendingFiles.length||!api())return;
 const list=api().getEntries().filter(x=>!x.trashedAt).sort((a,b)=>b.updatedAt-a.updatedAt), target=list[0];
 if(!target){say("اول یادداشت را ذخیره کن.");return;}
 target.media=Array.isArray(target.media)?target.media:[];target.media.push(...pendingFiles);target.updatedAt=Date.now();pendingFiles=[];api().setEntries(api().getEntries());say("پیوست به یادداشت اضافه شد.");
};
const pickFiles=async files=>{
 for(const f of Array.from(files||[])){try{if(f.size>2*1024*1024){say("فایل "+f.name+" بزرگ است؛ حداکثر ۲ مگابایت.");continue;}pendingFiles.push(await putMedia(f));}catch(e){say(e.message||"افزودن فایل ناموفق بود.");}}
 if(pendingFiles.length)say("پیوست آماده شد؛ حالا یادداشت را ذخیره کن.");
};
const openAttachment=async id=>{
 try{const item=await getMedia(id);if(!item){say("فایل پیوست پیدا نشد.");return;}const url=URL.createObjectURL(item.blob);const a=document.createElement("a");a.href=url;a.download=item.name||"zej-file";a.target="_blank";document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),60000);}catch(e){say("بازکردن پیوست ممکن نشد.");}
};
const digest=async pin=>{const data=new TextEncoder().encode(pin);if(window.crypto&&crypto.subtle){const h=await crypto.subtle.digest("SHA-256",data);return Array.from(new Uint8Array(h)).map(x=>x.toString(16).padStart(2,"0")).join("");}return "fallback_"+btoa(unescape(encodeURIComponent(pin)));};
const lockPanel=()=>{
 const n=$("notebook");if(!n)return;
 let p=$("znpLockPanel");if(!p){p=document.createElement("div");p.id="znpLockPanel";p.className="znp-lock";n.querySelector(".panel")?.prepend(p);}
 if(settings.pinHash&&!unlocked){
  p.innerHTML='<div style="font-size:28px">🔐</div><b>دفترچه خصوصی زیج</b><p class="znp-muted">برای مشاهده یادداشت‌ها رمز را وارد کن.</p><input id="znpPinInput" type="password" inputmode="numeric" maxlength="12" placeholder="رمز دفترچه"><button id="znpUnlock">باز کردن دفترچه</button>';
  const list=$("znbList");if(list)list.hidden=true;const ed=$("znbEditor");if(ed)ed.hidden=true;
  $("znpUnlock").onclick=async()=>{if(await digest($("znpPinInput").value)===settings.pinHash){unlocked=true;p.remove();if(list)list.hidden=false;window.renderAll?.();}else say("رمز واردشده درست نیست.");};
 }else{p.remove();if($("znbList"))$("znbList").hidden=false;}
};
const openTrash=()=>{
 const apiRef=api();if(!apiRef)return;const entries=apiRef.getEntries(), trash=entries.filter(x=>x.trashedAt);
 let box=$("znpTrashBox");if(!box){box=document.createElement("div");box.id="znpTrashBox";box.className="znp-trash";$("znbList").before(box);}
 box.innerHTML='<b>🗑 سطل زباله</b><p class="znp-muted">یادداشت‌ها تا ۳۰ روز نگهداری می‌شوند.</p>'+(trash.length?trash.map(e=>'<div style="border-top:1px solid #eadccc;padding:8px 0"><b>'+esc(e.title||"بدون عنوان")+'</b><div class="znp-card-actions"><button data-znp-restore="'+esc(e.id)+'">بازگردانی</button><button data-znp-purge="'+esc(e.id)+'">حذف دائمی</button></div></div>').join(""):'<p class="znp-muted">سطل زباله خالی است.</p>')+'<button id="znpCloseTrash">بستن</button>';
};
const shareText=e=>(e.title||"یادداشت زیج")+"\n\n"+(e.body||"");
const share=async e=>{
 const txt=shareText(e);
 if(navigator.share){try{await navigator.share({title:e.title||"یادداشت زیج",text:txt});return;}catch(err){if(err&&err.name==="AbortError")return;}}
 try{await navigator.clipboard.writeText(txt);say("متن یادداشت کپی شد؛ می‌توانی آن را ارسال کنی.");}catch(err){say("اشتراک‌گذاری در این دستگاه در دسترس نیست.");}
};
const printNotes=()=>{
 const n=$("notebook"), old=n.classList.contains("znp-printing");n.classList.add("znp-printing");
 try{window.print();}catch(e){say("چاپ یا ذخیره PDF در این دستگاه در دسترس نیست.");}
 setTimeout(()=>n.classList.remove("znp-printing"),1000);
};
const cleanupTrash=()=>{
 if(!api())return;const cutoff=Date.now()-TRASH_DAYS*86400000;let list=api().getEntries();const expired=list.filter(x=>x.trashedAt&&x.trashedAt<cutoff);list=list.filter(x=>!x.trashedAt||x.trashedAt>=cutoff);if(expired.length)api().setEntries(list);
};
const enhanceCards=()=>{
 const list=$("znbList");if(!list||!api())return;
 list.querySelectorAll(".znb-card").forEach(card=>{
  const id=card.querySelector('[data-id]')?.dataset.id,e=api().getEntries().find(x=>x.id===id);if(!e)return;
  if(e.locked)card.classList.add("znp-locked");
  if(card.querySelector(".znp-card-actions"))return;
  const actions=document.createElement("div");actions.className="znp-card-actions";
  actions.innerHTML='<button data-znp-share="'+esc(id)+'">↗ ارسال</button><button data-znp-pdf="'+esc(id)+'">📄 PDF</button><button data-znp-remind="'+esc(id)+'">⏰ تبدیل به یادآور</button><button data-znp-note-lock="'+esc(id)+'">'+(e.locked?"🔓 بازکردن":"🔒 خصوصی")+'</button>';
  card.appendChild(actions);
  if(e.media&&e.media.length){const row=document.createElement("div");row.className="znp-media-row";row.innerHTML=e.media.map(m=>'<button data-znp-media="'+esc(m.id)+'">📎 '+esc(m.name)+'</button>').join("");card.appendChild(row);}
 });
};
const originalRender=window.renderAll;
window.renderAll=function(){if(typeof originalRender==="function")originalRender.apply(this,arguments);setTimeout(()=>{attachControls();attachToolbar();enhanceCards();lockPanel();},0);};
const originalNavigate=window.yadakNavigate;
if(typeof originalNavigate==="function")window.yadakNavigate=function(v){originalNavigate.apply(this,arguments);if(v==="notebook")setTimeout(()=>{attachControls();attachToolbar();enhanceCards();lockPanel();},0);};
document.addEventListener("click",async ev=>{
 const t=ev.target.closest("button");if(!t)return;
 if(t.dataset.znpPick){$(t.dataset.znpPick==="image"?"znpImageInput":"znpFileInput").click();return;}
 if(t.id==="znpTrash"){openTrash();return;}
 if(t.id==="znpCloseTrash"){$("znpTrashBox")?.remove();return;}
 if(t.id==="znpPdf"){printNotes();return;}
 if(t.id==="znpShareAll"){const list=api()?.getEntries().filter(x=>!x.trashedAt)||[];if(list.length)share({title:"یادداشت‌های زیج",body:list.map(shareText).join("\n\n──────────\n\n")});else say("یادداشتی برای ارسال وجود ندارد.");return;}
 if(t.id==="znpLock"){
  const p=prompt(settings.pinHash?"برای تغییر رمز فعلی را وارد کن. رمز جدید را در مرحله بعد بنویس.":"یک رمز ۴ تا ۱۲ رقمی برای دفترچه تعیین کن.");if(p===null)return;
  if(settings.pinHash&&await digest(p)!==settings.pinHash){say("رمز فعلی اشتباه است.");return;}
  const next=prompt("رمز جدید ۴ تا ۱۲ رقمی را وارد کن؛ برای برداشتن قفل، خالی بگذار.");if(next===null)return;
  if(!next){delete settings.pinHash;saveSettings();unlocked=true;say("قفل دفترچه برداشته شد.");lockPanel();return;}
  if(!/^\d{4,12}$/.test(next)){say("رمز باید ۴ تا ۱۲ رقم باشد.");return;}
  settings.pinHash=await digest(next);saveSettings();unlocked=false;lockPanel();return;
 }
 if(t.dataset.znpRestore){const list=api().getEntries(),e=list.find(x=>x.id===t.dataset.znpRestore);if(e){e.trashedAt=0;api().setEntries(list);openTrash();enhanceCards();}return;}
 if(t.dataset.znpPurge){const list=api().getEntries(),e=list.find(x=>x.id===t.dataset.znpPurge);if(e){(e.media||[]).forEach(m=>delMedia(m.id));api().setEntries(list.filter(x=>x.id!==e.id));openTrash();}return;}
 if(t.dataset.znpShare){const e=api().getEntries().find(x=>x.id===t.dataset.znpShare);if(e)share(e);return;}
 if(t.dataset.znpPdf){const e=api().getEntries().find(x=>x.id===t.dataset.znpPdf);if(e){const w=window.open("","_blank");if(!w){say("پنجره چاپ مسدود شد؛ از خروجی PDF کلی دفترچه استفاده کن.");return;}w.document.write('<html lang="fa" dir="rtl"><meta charset="utf-8"><title>'+esc(e.title)+'</title><style>body{font-family:sans-serif;padding:32px;line-height:2;white-space:pre-wrap}</style><h2>'+esc(e.title)+'</h2>'+esc(e.body).replace(/\n/g,"<br>")+'</html>');w.document.close();w.focus();setTimeout(()=>w.print(),400);}return;}
 if(t.dataset.znpRemind){const e=api().getEntries().find(x=>x.id===t.dataset.znpRemind);if(!e)return;if(typeof notes==="undefined"||typeof saveData!=="function"||typeof scheduleReminders!=="function"){say("اتصال به سامانه یادآور در دسترس نیست؛ یادداشت حذف یا تغییر نکرد.");return;}const date=prompt("تاریخ یادآور را به شمسی وارد کن (مثلاً ۱۴۰۵/۰۱/۲۰).",typeof todayKey==="function"?todayKey():"");if(date===null)return;const time=prompt("ساعت یادآور را وارد کن (مثلاً ۱۸:۳۰).","09:00");if(time===null)return;const normalized=date.replace(/[۰-۹]/g,d=>"۰۱۲۳۴۵۶۷۸۹".indexOf(d)).replace(/-/g,"/");if(!/^\d{4}\/\d{2}\/\d{2}$/.test(normalized)||!/^([01]\d|2[0-3]):[0-5]\d$/.test(time.trim())){say("تاریخ یا ساعت معتبر نیست.");return;}notes.unshift({id:"zn_from_"+Date.now(),title:e.title||"یادآوری از دفترچه",text:e.body||"",date:normalized,time:time.trim(),priority:"normal",repeat:"none",done:false,alarmEnabled:true});saveData();scheduleReminders();if(typeof window.renderAll==="function")window.renderAll();say("یادداشت به یادآور زمان‌دار تبدیل شد و در فهرست یادآورها قرار گرفت.");return;}
 if(t.dataset.znpNoteLock){const list=api().getEntries(),e=list.find(x=>x.id===t.dataset.znpNoteLock);if(!e)return;if(!settings.pinHash){say("ابتدا از دکمه قفل دفترچه، رمز تعیین کن.");return;}e.locked=!e.locked;api().setEntries(list);enhanceCards();return;}
 if(t.dataset.znpMedia){openAttachment(t.dataset.znpMedia);return;}
 if(t.id==="znpRecord"){
  if(recorder&&recorder.state==="recording"){recorder.stop();return;}
  if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder){say("ضبط صدا در این نسخه از WebView پشتیبانی نمی‌شود.");return;}
  try{mediaStream=await navigator.mediaDevices.getUserMedia({audio:true});chunks=[];recorder=new MediaRecorder(mediaStream);recorder.ondataavailable=e=>{if(e.data&&e.data.size)chunks.push(e.data);};recorder.onstop=async()=>{mediaStream.getTracks().forEach(x=>x.stop());const blob=new Blob(chunks,{type:recorder.mimeType||"audio/webm"});if(blob.size>2*1024*1024){say("فایل صوتی بیش از ۲ مگابایت شد.");return;}pendingFiles.push(await putMedia({blob,name:"ضبط صوتی "+new Date().toLocaleString("fa-IR"),type:blob.type,size:blob.size}));$("znpRecordStatus").textContent="صدا آماده است؛ یادداشت را ذخیره کن.";t.textContent="🎙 ضبط صدا";};recorder.start();t.textContent="⏹ پایان ضبط";$("znpRecordStatus").textContent="در حال ضبط…";}catch(e){say("دسترسی میکروفون داده نشد یا ضبط صدا پشتیبانی نمی‌شود.");}return;
 }
},true);
document.addEventListener("click",async e=>{const edit=e.target.closest('button[data-znb-action="edit"]');if(!edit||!api())return;const item=api().getEntries().find(x=>x.id===edit.dataset.id);if(!item||!item.locked)return;e.preventDefault();e.stopImmediatePropagation();const pin=prompt("این یادداشت خصوصی است. رمز دفترچه را وارد کن.");if(pin===null)return;if(await digest(pin)!==settings.pinHash){say("رمز اشتباه است.");return;}item.locked=false;api().setEntries(api().getEntries());say("یادداشت خصوصی باز شد.");},true);\ndocument.addEventListener("change",e=>{if(e.target.id==="znpImageInput"||e.target.id==="znpFileInput"){pickFiles(e.target.files);e.target.value="";}});
document.addEventListener("click",e=>{
 const b=e.target.closest('button[data-znb-action="delete"]');if(!b||!api())return;
 e.preventDefault();e.stopImmediatePropagation();
 const list=api().getEntries(),item=list.find(x=>x.id===b.dataset.id);if(!item)return;
 if(!confirm("یادداشت به سطل زباله منتقل شود؟ تا ۳۰ روز قابل بازیابی است."))return;
 item.trashedAt=Date.now();api().setEntries(list);say("یادداشت به سطل زباله منتقل شد.");
},true);
const saveBtn=$("znbSave");if(saveBtn)saveBtn.addEventListener("click",()=>setTimeout(updateEntry,60));
if($("znbAdd"))$("znbAdd").addEventListener("click",()=>{pendingFiles=[];setTimeout(attachControls,0);});
cleanupTrash();setTimeout(()=>{attachControls();attachToolbar();enhanceCards();lockPanel();},250);
})();