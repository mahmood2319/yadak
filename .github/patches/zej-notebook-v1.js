(() => {
  "use strict";
  // Zej notebook module v1.0.97 - build retry
  if (window.zejNotebookV1) return;
  window.zejNotebookV1 = true;
  const KEY = "zej_notebook_entries_v1";
  const categories = ["شخصی","کاری","ایده‌ها","مالی","مطالعه","سایر"];
  const $ = id => document.getElementById(id);
  const esc = v => String(v == null ? "" : v).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const notify = m => typeof window.toast === "function" ? window.toast(m) : console.info(m);
  const makeId = () => "zn_" + Date.now().toString(36) + "_" + Math.random().toString(36).slice(2,8);
  let entries = [];
  let editingId = null, filter = "همه", query = "";
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) || "[]");
    if (Array.isArray(saved)) entries = saved.filter(x=>x&&typeof x==="object").map(x=>({
      id:String(x.id||makeId()), title:String(x.title||""), body:String(x.body||""),
      category:categories.includes(x.category)?x.category:"سایر", pinned:x.pinned===true,
      media:Array.isArray(x.media)?x.media:[], trashedAt:Number(x.trashedAt)||0,
      createdAt:Number(x.createdAt)||Date.now(), updatedAt:Number(x.updatedAt)||Number(x.createdAt)||Date.now()
    }));
  } catch(e) { console.warn("Zej notebook load failed",e); }
  const persist = () => {
    try { localStorage.setItem(KEY,JSON.stringify(entries)); return true; }
    catch(e) { notify("ذخیره یادداشت ممکن نشد؛ فضای ذخیره‌سازی گوشی را بررسی کن."); return false; }
  };
  const dateText = v => { try{return new Date(v).toLocaleDateString("fa-IR",{year:"numeric",month:"short",day:"numeric"});}catch(e){return "";} };

  const css = [
    "#notebook .znb-head{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}",
    "#notebook .znb-sub{margin:4px 0 14px;color:var(--muted,#88796c);font-size:12px;line-height:1.8}",
    "#notebook .znb-search,#notebook .znb-select,#notebook .znb-title,#notebook .znb-body{box-sizing:border-box;width:100%;border:1px solid #e6d9c9;border-radius:12px;background:var(--card,#fff);color:var(--ink,#493a30);font:inherit;padding:11px 12px;outline:none}",
    "#notebook .znb-toolbar{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:8px;margin:12px 0}",
    "#notebook .znb-filters{display:flex;gap:7px;flex-wrap:wrap;margin:8px 0 14px}",
    "#notebook .znb-filter{border:1px solid #e6d6c3;background:#fffaf3;color:#75583f;border-radius:20px;padding:7px 12px;font:inherit;font-size:12px;font-weight:750}",
    "#notebook .znb-filter.active{background:#875b3e;color:#fff;border-color:#875b3e}",
    "#notebook .znb-count{font-size:11px;color:var(--muted,#88796c);margin:7px 2px}",
    "#notebook .znb-list{display:grid;grid-template-columns:1fr;gap:10px}",
    "#notebook .znb-card{border:1px solid #e9ddcf;border-radius:15px;padding:13px;background:linear-gradient(145deg,#fffdf8,#f8f0e5);box-shadow:0 3px 12px #60472a0d;min-width:0}",
    "#notebook .znb-card.pinned{border-color:#d7b477;background:linear-gradient(145deg,#fff9e9,#f8edda)}",
    "#notebook .znb-top{display:flex;align-items:flex-start;justify-content:space-between;gap:9px}",
    "#notebook .znb-title-text{font-size:15px;font-weight:850;color:#49382d;line-height:1.7;overflow-wrap:anywhere}",
    "#notebook .znb-category{flex:0 0 auto;border-radius:20px;background:#eee3d5;color:#74553a;padding:3px 8px;font-size:10px;font-weight:750}",
    "#notebook .znb-preview{white-space:pre-wrap;overflow-wrap:anywhere;color:#6b5b4c;font-size:12px;line-height:1.9;margin:8px 0 10px;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}",
    "#notebook .znb-meta{font-size:10px;color:#958575;margin-bottom:9px}",
    "#notebook .znb-actions{display:flex;gap:7px;flex-wrap:wrap}",
    "#notebook .znb-actions button{border:1px solid #e1d1bf;background:#fffaf3;color:#644c38;border-radius:9px;padding:6px 10px;font:inherit;font-size:11px;font-weight:750}",
    "#notebook .znb-actions .danger{color:#a63a30;background:#fff1ee;border-color:#efcec8}",
    "#notebook .znb-editor{margin:12px 0 16px;padding:14px;border:1px solid #e2c9a9;border-radius:16px;background:linear-gradient(145deg,#fffaf0,#f6ead9)}",
    "#notebook .znb-editor[hidden]{display:none}",
    "#notebook .znb-editor label{display:block;font-size:12px;font-weight:800;color:#6a5039;margin:10px 0 6px}",
    "#notebook .znb-body{min-height:170px;resize:vertical;line-height:1.9}",
    "#notebook .znb-editor-actions{display:flex;gap:8px;margin-top:12px}",
    "#notebook .znb-editor-actions button{flex:1;min-height:42px;border:0;border-radius:11px;font:inherit;font-weight:800}",
    "#notebook .znb-save{background:#875b3e;color:#fff}#notebook .znb-cancel{background:#eee3d5;color:#644c38}",
    "#notebook .znb-empty{padding:30px 12px;text-align:center;border:1px dashed #ddcbb5;border-radius:14px;color:#8b7967;font-size:13px;line-height:2}",
    "#notebook .znb-add{border:0;border-radius:12px;background:#875b3e;color:#fff;padding:10px 15px;font:inherit;font-size:12px;font-weight:850}",
    "@media(min-width:650px){#notebook .znb-list{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:420px){#notebook .znb-toolbar{grid-template-columns:1fr}}"
  ].join("");
  const style = document.createElement("style"); style.id="zej-notebook-v1-style"; style.textContent=css; document.head.appendChild(style);

  const moreGrid = document.querySelector("#more .more-grid");
  if (moreGrid && !document.getElementById("zejNotebookMenuItem")) {
    const item=document.createElement("button"); item.type="button"; item.id="zejNotebookMenuItem"; item.className="more-item";
    item.innerHTML='<span>📒</span><b>دفترچه یادداشت</b><small>نگهداری نوشته‌ها، ایده‌ها و اطلاعات شخصی</small>';
    item.addEventListener("click",()=>window.yadakNavigate&&window.yadakNavigate("notebook"));
    moreGrid.insertBefore(item,moreGrid.firstChild);
  }
  if (!$("notebook")) {
    const section=document.createElement("section"); section.id="notebook"; section.className="view";
    section.innerHTML='<div class="panel"><div class="znb-head"><h3>📒 دفترچه یادداشت</h3><button type="button" class="znb-add" id="znbAdd">＋ یادداشت تازه</button></div><p class="znb-sub">جایی برای فکرها، اطلاعات و نوشته‌هایی که می‌خواهی نگه داری؛ بدون تاریخ سررسید و بدون زنگ یا اعلان.</p><div class="znb-toolbar"><input id="znbSearch" class="znb-search" type="search" placeholder="🔎 جست‌وجو در عنوان و متن یادداشت‌ها" autocomplete="off"><select id="znbCategoryFilter" class="znb-select" aria-label="فیلتر دسته‌بندی"><option value="همه">همه دسته‌ها</option>'+categories.map(c=>'<option value="'+esc(c)+'">'+esc(c)+'</option>').join("")+'</select></div><div class="znb-filters"><button type="button" class="znb-filter active" data-znb-filter="همه">همه</button><button type="button" class="znb-filter" data-znb-filter="سنجاق‌شده">سنجاق‌شده‌ها</button></div><div class="znb-count" id="znbCount"></div><div class="znb-editor" id="znbEditor" hidden><h4 id="znbEditorHeading">یادداشت تازه</h4><label for="znbTitle">عنوان</label><input id="znbTitle" class="znb-title" maxlength="100" placeholder="مثلاً ایده‌های تازه"><label for="znbCategory">دسته‌بندی</label><select id="znbCategory" class="znb-select">'+categories.map(c=>'<option value="'+esc(c)+'">'+esc(c)+'</option>').join("")+'</select><label for="znbBody">متن یادداشت</label><textarea id="znbBody" class="znb-body" maxlength="30000" placeholder="هر چیزی که می‌خواهی به خاطر بسپاری، اینجا بنویس…"></textarea><div class="znb-editor-actions"><button type="button" class="znb-save" id="znbSave">ذخیره یادداشت</button><button type="button" class="znb-cancel" id="znbCancel">انصراف</button></div></div><div class="znb-list" id="znbList"></div></div>';
    const more=document.getElementById("more"); (more||document.querySelector("main")||document.body).after(section);
  }
  const editor=()=>$("znbEditor");
  const openEditor=entry=>{
    editingId=entry?entry.id:null; $("znbEditorHeading").textContent=entry?"ویرایش یادداشت":"یادداشت تازه";
    $("znbTitle").value=entry?entry.title:""; $("znbCategory").value=entry?entry.category:"شخصی"; $("znbBody").value=entry?entry.body:"";
    editor().hidden=false; $("znbAdd").hidden=true; $("znbTitle").focus(); editor().scrollIntoView({behavior:"smooth",block:"start"});
  };
  const closeEditor=()=>{editor().hidden=true;$("znbAdd").hidden=false;editingId=null;};
  const visible=()=>entries.filter(e=>{
    if(e.trashedAt)return false;
    if(filter==="سنجاق‌شده"&&!e.pinned)return false;
    if($("znbCategoryFilter").value!=="همه"&&e.category!==$("znbCategoryFilter").value)return false;
    const q=query.trim().toLocaleLowerCase();return !q||(e.title+" "+e.body+" "+e.category).toLocaleLowerCase().includes(q);
  }).sort((a,b)=>Number(b.pinned)-Number(a.pinned)||b.updatedAt-a.updatedAt);
  const render=()=>{
    if(!$("znbList"))return;
    const list=visible(); $("znbCount").textContent="نمایش "+list.length.toLocaleString("fa-IR")+" یادداشت از "+entries.length.toLocaleString("fa-IR")+" یادداشت";
    $("znbList").innerHTML=list.length?list.map(e=>'<article class="znb-card'+(e.pinned?" pinned":"")+'"><div class="znb-top"><div class="znb-title-text">'+(e.pinned?"📌 ":"")+esc(e.title||"بدون عنوان")+'</div><span class="znb-category">'+esc(e.category)+'</span></div><div class="znb-preview">'+esc(e.body||"متنی ثبت نشده است.")+'</div><div class="znb-meta">آخرین ویرایش: '+esc(dateText(e.updatedAt))+'</div><div class="znb-actions"><button type="button" data-znb-action="edit" data-id="'+esc(e.id)+'">✎ ویرایش</button><button type="button" data-znb-action="pin" data-id="'+esc(e.id)+'">'+(e.pinned?"برداشتن سنجاق":"📌 سنجاق")+'</button><button type="button" class="danger" data-znb-action="delete" data-id="'+esc(e.id)+'">حذف</button></div></article>').join(""):'<div class="znb-empty">هنوز یادداشتی اینجا نیست.<br>اولین یادداشتت را ثبت کن؛ این دفترچه فقط برای نگهداری نوشته‌هاست، نه یادآوری زمان‌دار. 🌱</div>';
  };
  const save=()=>{
    const title=$("znbTitle").value.trim(), body=$("znbBody").value.trim();
    if(!title&&!body){notify("عنوان یا متن یادداشت را وارد کن.");return;}
    const now=Date.now(), old=entries.find(x=>x.id===editingId);
    const resolved=title||(body.split(/\r?\n/)[0].slice(0,60))||"یادداشت بدون عنوان";
    if(old){old.title=resolved;old.body=body;old.category=categories.includes($("znbCategory").value)?$("znbCategory").value:"سایر";old.updatedAt=now;}
    else entries.push({id:makeId(),title:resolved,body,category:$("znbCategory").value,pinned:false,createdAt:now,updatedAt:now});
    if(!persist())return;closeEditor();render();notify(old?"یادداشت ویرایش شد.":"یادداشت ذخیره شد. 🌷");
  };
  $("znbAdd").addEventListener("click",()=>openEditor(null)); $("znbSave").addEventListener("click",save); $("znbCancel").addEventListener("click",closeEditor);
  $("znbSearch").addEventListener("input",e=>{query=e.target.value||"";render();}); $("znbCategoryFilter").addEventListener("change",render);
  document.querySelectorAll("[data-znb-filter]").forEach(b=>b.addEventListener("click",()=>{filter=b.dataset.znbFilter;document.querySelectorAll("[data-znb-filter]").forEach(x=>x.classList.toggle("active",x===b));render();}));
  $("znbList").addEventListener("click",event=>{
    const b=event.target.closest("button[data-znb-action]");if(!b)return;const e=entries.find(x=>x.id===b.dataset.id);if(!e)return;
    if(b.dataset.znbAction==="edit")openEditor(e);
    else if(b.dataset.znbAction==="pin"){e.pinned=!e.pinned;e.updatedAt=Date.now();if(persist()){render();notify(e.pinned?"یادداشت سنجاق شد.":"سنجاق یادداشت برداشته شد.");}}
    else if(b.dataset.znbAction==="delete"){if(!window.confirm("این یادداشت برای همیشه حذف شود؟"))return;entries=entries.filter(x=>x.id!==e.id);if(persist()){render();notify("یادداشت حذف شد.");}}
  });
  const originalNavigate=window.yadakNavigate;
  if(typeof originalNavigate==="function")window.yadakNavigate=function(view){originalNavigate.apply(this,arguments);if(view==="notebook"){document.querySelectorAll(".tab").forEach(t=>t.classList.toggle("active",t.dataset.view==="more"));document.querySelectorAll(".view").forEach(v=>v.classList.toggle("active",v.id==="notebook"));render();}};
  const originalRenderAll=window.renderAll;
  if(typeof originalRenderAll==="function")window.renderAll=function(){originalRenderAll.apply(this,arguments);render();};
  window.zejNotebookAPI={getEntries:()=>entries,setEntries:v=>{entries=v;persist();render();},refresh:render,persist};
  render();
})();