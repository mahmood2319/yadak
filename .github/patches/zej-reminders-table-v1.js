(() => {
  "use strict";
  if (window.zejReminderTableV1) return;
  window.zejReminderTableV1 = true;

  const style = document.createElement("style");
  style.id = "zej-reminder-table-v1";
  style.textContent = [
    ".zej-reminder-list{display:flex;flex-direction:column;gap:10px;width:100%;margin:10px 0 14px}",
    ".zej-reminder-card{border:1px solid transparent;border-radius:16px;padding:11px 12px;box-shadow:0 3px 12px rgba(76,54,38,.07);color:#44372d;transition:box-shadow .18s ease,transform .18s ease}",
    ".zej-reminder-card.urgent{background:linear-gradient(135deg,#fff0ed,#ffe4df);border-color:#f2c9c2}",
    ".zej-reminder-card.important{background:linear-gradient(135deg,#fff5e5,#ffebcf);border-color:#efd6ad}",
    ".zej-reminder-card.normal{background:linear-gradient(135deg,#f0f8ef,#e4f1e3);border-color:#cfe2ce}",
    ".zej-reminder-card.low{background:linear-gradient(135deg,#f3f0fa,#eae6f5);border-color:#dcd4ec}",
    ".zej-reminder-card.done{background:linear-gradient(135deg,#f5f2ec,#eee9df);border-color:#e2dacc;opacity:.92}",
    ".zej-reminder-main{display:flex;align-items:center;gap:9px;min-width:0}",
    ".zej-reminder-check{width:21px;height:21px;flex:0 0 21px;accent-color:#58845a;cursor:pointer}",
    ".zej-reminder-title{flex:1;min-width:0;text-align:right;font-size:16px;font-weight:850;line-height:1.65;color:#3f332c;overflow-wrap:anywhere}",
    ".zej-reminder-card.urgent .zej-reminder-title{color:#7d2e28}",
    ".zej-reminder-card.important .zej-reminder-title{color:#754516}",
    ".zej-reminder-card.normal .zej-reminder-title{color:#28583a}",
    ".zej-reminder-priority{flex:0 0 auto;display:inline-flex;align-items:center;padding:4px 9px;border-radius:30px;font-size:11px;font-weight:850;white-space:nowrap;background:#ffffffa8}",
    ".zej-reminder-expand{width:32px;height:32px;flex:0 0 32px;border:1px solid #ffffffb8;border-radius:11px;background:#ffffffa8;color:#5a493c;font-size:19px;font-weight:900;display:inline-flex;align-items:center;justify-content:center;cursor:pointer}",
    ".zej-reminder-expand[aria-expanded=true]{transform:rotate(180deg);background:#fff}",
    ".zej-reminder-meta{display:flex;align-items:center;flex-wrap:wrap;gap:5px 13px;margin:7px 39px 0 0;color:#65584d;font-size:12px;font-weight:650;line-height:1.7}",
    ".zej-reminder-meta span{white-space:nowrap}",
    ".zej-reminder-overdue{display:inline-block!important;color:#a9231b!important;background:#ffe0dc;border-radius:7px;padding:1px 7px;font-size:11px;font-weight:850}",
    ".zej-reminder-details{display:none;margin:10px 0 0 0;padding:10px 11px;border-top:1px solid #8b78652b;background:#ffffff80;border-radius:11px;color:#514438;font-size:13px;line-height:1.9}",
    ".zej-reminder-card.is-expanded .zej-reminder-details{display:block}",
    ".zej-reminder-description{white-space:pre-wrap;overflow-wrap:anywhere;margin-bottom:8px}",
    ".zej-reminder-detail-line{display:flex;flex-wrap:wrap;gap:6px 14px;margin:4px 0}",
    ".zej-reminder-actions{display:flex;flex-wrap:wrap;gap:7px;margin-top:9px}",
    ".zej-reminder-actions button{border:1px solid #d9c9b6;background:#fffaf2;color:#5b4939;border-radius:10px;min-height:34px;padding:5px 10px;font:inherit;font-size:12px;font-weight:750;cursor:pointer}",
    ".zej-reminder-actions button.danger{color:#a52b23;background:#fff0ed;border-color:#efc9c2}",
    ".zej-table-tabs{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0 8px}",
    ".zej-table-tabs button{border:1px solid #e6d5bf;background:#fffaf2;color:#765b40;border-radius:20px;padding:7px 14px;font:inherit;font-weight:750}",
    ".zej-table-tabs button.active{background:#8d5c3b;color:white;border-color:#8d5c3b;box-shadow:0 2px 7px #754a2922}",
    ".zej-table-summary{font-size:12px;color:var(--muted,#87796b);margin:8px 2px}",
    ".zej-table-empty{padding:24px 10px;text-align:center;color:#8b7b69}",
    ".zej-table-home-head{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:8px}",
    ".zej-table-home-head h3{font-size:16px;font-weight:850;margin:0;color:#49382e}",
    ".zej-table-home-head small{color:#887968;font-size:11px}",
    ".zej-reminder-archive h4{margin:16px 2px 8px;color:var(--ink)}",
    "@media(max-width:600px){.zej-reminder-card{padding:10px}.zej-reminder-title{font-size:15px}.zej-reminder-meta{font-size:11px;gap:4px 10px}.zej-reminder-actions button{min-height:36px;padding:6px 9px}}",
    "@media(prefers-reduced-motion:reduce){.zej-reminder-card,.zej-reminder-expand{transition:none!important}}"
  ].join("");
  document.head.appendChild(style);

  const oldRenderHome = window.renderHome;
  const oldRenderAll = window.renderAll;
  const priorityText = {urgent:"فوری",important:"مهم",normal:"عادی",low:"کم‌اهمیت"};
  const repeatText = {none:"یک‌بار",daily:"روزانه",weekly:"هفتگی",monthly:"ماهانه"};
  const safe = value => typeof escapeHtml === "function" ? escapeHtml(String(value == null ? "" : value)) : String(value == null ? "" : value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
  const priority = n => {
    const key = n.priority || "normal";
    return '<span class="zej-priority ' + (priorityText[key] ? key : "normal") + '">' + (priorityText[key] || "عادی") + '</span>';
  };
  const dateText = key => key && typeof formatDate === "function" ? formatDate(key) : "—";
  const timeText = value => value ? (typeof faNum === "function" ? faNum(value) : value) : "—";
  const repeatTextFor = n => (repeatText[n.repeat || "none"] || "یک‌بار") + (n.repeat === "weekly" && n.weekdays && n.weekdays.length ? " · " + n.weekdays.map(x => WEEK[x]).join("،") : "");
  const overdue = n => typeof isOverdue === "function" && isOverdue(n);
  const noteCards = (list, completed) => {
    if (!list.length) return '<div class="zej-table-empty">' + (completed ? "هنوز یادآور انجام‌شده‌ای ثبت نشده است 🌱" : "یادآور فعالی وجود ندارد؛ می‌توانی یک یادآور تازه بسازی 🌷") + '</div>';
    return list.map(n => {
      const id = safe(n.id);
      const key = ["urgent","important","normal","low"].includes(n.priority) ? n.priority : "normal";
      const date = dateText(n.date);
      const status = !completed && overdue(n) ? '<span class="zej-reminder-overdue">عقب‌افتاده</span>' : "";
      const doneAt = n.doneAt ? new Date(n.doneAt) : null;
      const doneStamp = doneAt ? (dateKey(doneAt) ? dateText(dateKey(doneAt)) : "") + " · " + timeText(String(doneAt.getHours()).padStart(2,"0")+":"+String(doneAt.getMinutes()).padStart(2,"0")) : "";
      const description = safe(n.text || n.description || "توضیحی ثبت نشده است.");
      const actions = completed
        ? '<button type="button" data-action="restore" data-id="' + id + '">↩ بازگردانی</button><button type="button" class="danger" data-action="delete" data-id="' + id + '">حذف دائمی</button>'
        : '<button type="button" data-action="edit" data-id="' + id + '">✎ ویرایش</button><button type="button" data-action="snooze" data-minutes="5" data-id="' + id + '">۵ دقیقه تعویق</button><button type="button" data-action="snooze" data-minutes="10" data-id="' + id + '">۱۰ دقیقه</button><button type="button" data-action="snooze" data-minutes="15" data-id="' + id + '">۱۵ دقیقه</button><button type="button" data-action="notify" data-id="' + id + '">' + (n.alarmEnabled === false ? "🔕 اعلان خاموش" : "🔔 اعلان روشن") + '</button><button type="button" class="danger" data-action="delete" data-id="' + id + '">حذف</button>';
      return '<article class="zej-reminder-card ' + key + (completed ? ' done' : '') + '" data-reminder-card data-id="' + id + '">' +
        '<div class="zej-reminder-main">' +
          (completed ? '<span aria-label="انجام شده">✓</span>' : '<input class="zej-reminder-check" type="checkbox" aria-label="انجام شد" data-action="complete" data-id="' + id + '">') +
          '<div class="zej-reminder-title">' + safe(n.title || "یادآور") + '</div>' +
          '<span class="zej-reminder-priority">' + (priorityText[key] || "عادی") + '</span>' +
          '<button type="button" class="zej-reminder-expand" data-action="expand" data-id="' + id + '" aria-expanded="false" aria-label="نمایش جزئیات">⌄</button>' +
        '</div>' +
        '<div class="zej-reminder-meta">' +
          '<span>📅 ' + date + '</span><span>🕒 ' + timeText(n.time) + '</span>' +
          '<span>🔁 ' + safe(repeatTextFor(n)) + '</span>' +
          (completed ? '<span>✓ انجام: ' + safe(doneStamp || "ثبت نشده") + '</span>' : status) +
        '</div>' +
        '<div class="zej-reminder-details">' +
          '<div class="zej-reminder-description">' + description + '</div>' +
          '<div class="zej-reminder-detail-line"><span>اهمیت: ' + (priorityText[key] || "عادی") + '</span><span>اعلان: ' + (n.alarmEnabled === false ? "خاموش" : "روشن") + '</span></div>' +
          '<div class="zej-reminder-detail-line"><span>تکرار: ' + safe(repeatTextFor(n)) + '</span><span>تاریخ: ' + date + '</span><span>ساعت: ' + timeText(n.time) + '</span></div>' +
          '<div class="zej-reminder-actions">' + actions + '</div>' +
        '</div></article>';
    }).join("");
  };
  const cardList = (list, completed) => '<div class="zej-reminder-list">' + noteCards(list, completed) + '</div>';

  window.zejReminderFilter = "pending";
  window.renderHome = function() {
    const active = notes.filter(n => !n.done).slice().sort((a,b) => {
      const da = a.date || "9999/99/99", db = b.date || "9999/99/99";
      return da.localeCompare(db) || String(a.time || "99:99").localeCompare(String(b.time || "99:99"));
    });
    const doneCount = notes.filter(n => n.done).length;
    const todayCount = active.filter(n => n.date === todayKey()).length;
    const pendingEl = document.getElementById("pendingCount");
    const doneEl = document.getElementById("doneCount");
    const todayEl = document.getElementById("todayCount");
    if (pendingEl) pendingEl.textContent = faNum(active.length);
    if (doneEl) doneEl.textContent = faNum(doneCount);
    if (todayEl) todayEl.textContent = faNum(todayCount);
    const quote = document.getElementById("dailyQuote");
    if (quote) {
      const quotes = ["قدم‌های کوچک هم تو را به جاهای قشنگ می‌رسانند 🌱","به خودت فرصت بده، تو داری خوب پیش می‌روی 💖","امروز می‌تواند یک شروع تازه باشد ✨","کمی استراحت هم بخشی از برنامه است ☕","یادت باشد به خودت هم لبخند بزنی 🌸"];
      quote.textContent = quotes[new Date().getDate() % quotes.length];
    }
    const greeting = document.getElementById("todayGreeting");
    if (greeting) { const h=new Date().getHours(); greeting.textContent=h<12?"صبح بخیر! امروز با یک شروع نرم پیش برو ☀️":h<18?"روزت قشنگ! یک نفس عمیق بکش 🌼":"شب بخیر! خستگی امروز را زمین بگذار 🌙"; }
    const board = document.getElementById("homeNotes");
    if (!board) return;
    const title = board.parentElement && board.parentElement.querySelector(".desk-title");
    if (title) title.innerHTML = '<div class="zej-table-home-head"><h3>📋 یادآورهای من</h3><small>برای دیدن جزئیات، فلش هر ردیف را بزن</small></div>';
    board.classList.add("zej-reminder-home");
    board.innerHTML = active.length ? cardList(active.slice(0,8), false) + '<div class="zej-table-summary">نمایش ' + faNum(Math.min(active.length,8)) + ' مورد از ' + faNum(active.length) + ' یادآور فعال</div>' : '<div class="zej-table-empty">امروز یادآوری فعالی نداری 🌷</div>';
    const stats = document.querySelectorAll(".stats .stat");
    stats.forEach((el, index) => {
      const labels = ["یادآورهای باقیمانده", "یادآورهای انجام‌شده", "یادآورهای امروز"];
      el.setAttribute("role","button"); el.setAttribute("tabindex","0");
      el.setAttribute("aria-label",labels[index] || "نمایش یادآورها");
      el.style.cursor = "pointer";
      const open = () => {
        window.zejReminderFilter = index === 1 ? "done" : index === 2 ? "today" : "pending";
        if (typeof yadakNavigate === "function") yadakNavigate("notes");
        else { document.querySelectorAll(".view").forEach(v => v.classList.toggle("active",v.id==="notes")); }
        window.renderNotes();
      };
      if (!el.dataset.zejStatBound) {
        el.dataset.zejStatBound = "1";
        el.addEventListener("click",open);
        el.addEventListener("keydown",e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();open();}});
      }
    });
  };

  window.renderNotes = function() {
    const q = (document.getElementById("searchBox")?.value || "").trim().toLowerCase();
    const tabs = '<div class="zej-table-tabs" role="tablist" aria-label="فیلتر یادآورها">' +
      '<button type="button" data-filter="all" class="' + (window.zejReminderFilter === "all" ? "active" : "") + '">همه</button>' +
      '<button type="button" data-filter="pending" class="' + (window.zejReminderFilter === "pending" ? "active" : "") + '">انجام‌نشده</button>' +
      '<button type="button" data-filter="done" class="' + (window.zejReminderFilter === "done" ? "active" : "") + '">انجام‌شده</button>' +
      '<button type="button" data-filter="today" class="' + (window.zejReminderFilter === "today" ? "active" : "") + '">برای امروز</button></div>';
    let list = notes.filter(n => {
      if (window.zejReminderFilter === "pending" && n.done) return false;
      if (window.zejReminderFilter === "done" && !n.done) return false;
      if (window.zejReminderFilter === "today" && (n.done || n.date !== todayKey())) return false;
      return !q || (String(n.title || "") + " " + String(n.text || "") + " " + String(n.category || "")).toLowerCase().includes(q);
    });
    list = list.slice().sort((a,b) => {
      if (!!a.done !== !!b.done) return a.done ? 1 : -1;
      return (a.date || "9999/99/99").localeCompare(b.date || "9999/99/99");
    });
    const grid = document.getElementById("notesGrid");
    if (!grid) return;
    const active = list.filter(n => !n.done);
    const done = list.filter(n => n.done);
    grid.style.display = "block";
    grid.innerHTML = tabs + '<div class="zej-table-summary">تعداد: ' + (typeof faNum === "function" ? faNum(list.length) : list.length) + '</div>' +
      (active.length ? cardList(active, false) : (window.zejReminderFilter === "pending" ? '<div class="zej-table-empty">یادآور انجام‌نشده‌ای وجود ندارد 🌱</div>' : "")) +
      (done.length ? '<h4 class="zej-reminder-archive">انجام‌شده‌ها</h4>' + cardList(done, true) : (window.zejReminderFilter === "done" ? '<div class="zej-table-empty">هنوز یادآور انجام‌شده‌ای نیست 🌱</div>' : ""));
  };

  window.renderArchive = function() {
    const grid = document.getElementById("archiveGrid");
    if (!grid || typeof notes === "undefined") return;
    const done = notes.filter(n => n.done).slice().sort((a,b) => Number(b.doneAt || 0) - Number(a.doneAt || 0));
    grid.className = "zej-reminder-archive";
    grid.style.display = "block";
    grid.innerHTML = done.length ? cardList(done, true) : '<div class="zej-table-empty">هنوز یادآور انجام‌شده‌ای نیست 🌱</div>';
  };

  window.zejToggleReminderNotification = function(id) {
    const n = notes.find(x => String(x.id) === String(id));
    if (!n) return;
    n.alarmEnabled = n.alarmEnabled === false;
    saveData(); scheduleReminders();
  };

  window.zejRestoreReminder = function(id) {
    const n = notes.find(x => String(x.id) === String(id));
    if (!n) return;
    if (n.isOccurrenceRecord) {
      const source = notes.find(x => String(x.id) === String(n.sourceId));
      if (source) {
        source.date = n.date;
        source.snoozeUntil = null;
        source.lastTriggeredAt = null;
      }
      notes = notes.filter(x => x !== n);
    } else {
      n.done = false; n.doneAt = null;
    }
    saveData(); scheduleReminders();
    if (typeof toast === "function") toast("یادآور به فهرست فعال برگشت");
  };

  window.toggleDone = function(id) {
    const n = notes.find(x => String(x.id) === String(id));
    if (!n) { console.warn("Zej reminder completion: item not found",id); return false; }
    if (n.done) { window.zejRestoreReminder(id); return true; }
    const recurring = ["daily","weekly","monthly"].includes(n.repeat);
    if (recurring) {
      const occurrence = n.lastTriggeredAt ? new Date(n.lastTriggeredAt) : (typeof nextAlarmDateFor === "function" ? nextAlarmDateFor(n) : new Date());
      const occurrenceDate = occurrence && !isNaN(occurrence.getTime()) ? occurrence : new Date();
      const stamp = Date.now(), oldDate = dateKey(occurrenceDate);
      const history = Object.assign({}, n, {id:String(n.id)+"_done_"+stamp,sourceId:String(n.id),isOccurrenceRecord:true,done:true,doneAt:stamp,date:oldDate,repeat:"none",snoozeUntil:null,lastTriggeredAt:null});
      let next = new Date(occurrenceDate);
      if (n.repeat === "daily") next.setDate(next.getDate()+1);
      else if (n.repeat === "weekly") {
        const selected = Array.isArray(n.weekdays)&&n.weekdays.length ? n.weekdays : [(next.getDay()+1)%7];
        for(let i=0;i<8;i++){next.setDate(next.getDate()+1);if(selected.includes((next.getDay()+1)%7))break;}
      } else {
        const parts=keyParts(dateKey(next)), shifted=shiftMonth(parts.y,parts.m,1);
        next=toDate(shifted.y,shifted.m,Math.min(parts.d,monthLength(shifted.y,shifted.m)))||next;
      }
      n.date=dateKey(next); n.lastTriggeredAt=null; n.snoozeUntil=null; notes.unshift(history);
    } else {
      n.done=true; n.doneAt=Date.now(); n.snoozeUntil=null;
    }
    window.zejReminderFilter = "all";
    saveData(); scheduleReminders();
    if (typeof toast === "function") toast(recurring ? "این نوبت انجام شد؛ نوبت بعدی فعال ماند 🌱" : "یادآور به انجام‌شده‌ها منتقل شد 🌟");
    return true;
  };

  const originalDeleteNote = window.deleteNote;
  window.deleteNote = function(id) {
    if (!confirm("این یادآور برای همیشه حذف شود؟")) return;
    notes = notes.filter(n => String(n.id) !== String(id));
    saveData(); scheduleReminders(); renderAll();
    if (typeof toast === "function") toast("یادآور حذف شد");
  };

  if (!window.zejReminderCardEventsBound) {
    window.zejReminderCardEventsBound = true;
    document.addEventListener("click", function(event) {
      const filterButton = event.target && event.target.closest ? event.target.closest("[data-filter]") : null;
      if (filterButton) { window.zejReminderFilter = filterButton.dataset.filter || "pending"; window.renderNotes(); return; }
      const button = event.target && event.target.closest ? event.target.closest("[data-action]") : null;
      if (!button) return;
      const action = button.dataset.action, id = button.dataset.id;
      if (!id) return;
      if (action === "filter") { window.zejReminderFilter = button.dataset.filter || "pending"; window.renderNotes(); }
      else if (action === "expand") {
        const card = button.closest("[data-reminder-card]");
        if (!card) return;
        const expanded = card.classList.toggle("is-expanded");
        button.setAttribute("aria-expanded", expanded ? "true" : "false");
      } else if (action === "edit" && typeof editNote === "function") editNote(id);
      else if (action === "snooze" && typeof snoozeNote === "function") snoozeNote(id, Number(button.dataset.minutes || 5));
      else if (action === "notify") window.zejToggleReminderNotification(id);
      else if (action === "delete") window.deleteNote(id);
      else if (action === "restore") window.zejRestoreReminder(id);
    });
    document.addEventListener("change", function(event) {
      const input = event.target;
      if (input && input.matches && input.matches('input[data-action="complete"]') && input.checked) window.toggleDone(input.dataset.id);
    });
  }

  window.addEventListener("appmint:reminder", function(event) {
    const data = event && event.detail;
    if (!data || !data.id || data.ringing !== true) return;
    const n = notes.find(x => nativeAlarmId(x) === data.id || String(x.id) === String(data.id));
    if (n && !n.done) { n.lastTriggeredAt = Date.now(); saveData(); }
  });
  window.renderAll = function() {
    window.renderHome();
    window.renderNotes();
    window.renderArchive();
    if (typeof renderMiniCalendar === "function") renderMiniCalendar();
    if (typeof renderFullCalendar === "function") renderFullCalendar();
    if (typeof renderAlarmManager === "function") renderAlarmManager();
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", () => renderAll(), {once:true});
  else renderAll();
})();