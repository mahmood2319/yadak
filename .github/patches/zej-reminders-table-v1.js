(() => {
  "use strict";
  if (window.zejReminderTableV1) return;
  window.zejReminderTableV1 = true;

  const style = document.createElement("style");
  style.id = "zej-reminder-table-v1";
  style.textContent = [
    ".zej-reminder-table-wrap{width:100%;overflow-x:auto;border:1px solid #eadbc7;border-radius:16px;background:#fffdf8;margin-top:12px;-webkit-overflow-scrolling:touch}",
    ".zej-reminder-table{width:100%;min-width:760px;border-collapse:separate;border-spacing:0;direction:rtl;font-family:inherit;color:var(--ink,#44372d);font-size:12px}",
    ".zej-reminder-table th{background:#f5ead9;color:#6d5038;font-weight:800;padding:11px 9px;white-space:nowrap;border-bottom:1px solid #e8d7c0;text-align:center}",
    ".zej-reminder-table td{padding:10px 8px;text-align:center;border-bottom:1px solid #f0e7da;vertical-align:middle}",
    ".zej-reminder-table tr:last-child td{border-bottom:0}",
    ".zej-reminder-table tbody tr:nth-child(even){background:#fffaf2}",
    ".zej-reminder-title{text-align:right!important;min-width:150px;font-weight:800;color:#493a2d}",
    ".zej-reminder-title small{display:block;font-weight:500;color:#887968;line-height:1.7;margin-top:3px;max-width:240px;white-space:normal}",
    ".zej-priority{display:inline-flex;align-items:center;justify-content:center;padding:4px 9px;border-radius:99px;font-weight:800;white-space:nowrap}",
    ".zej-priority.urgent{background:#fde2df;color:#b42318}.zej-priority.important{background:#ffedcf;color:#a85b10}.zej-priority.normal{background:#e3f1e5;color:#287044}.zej-priority.low{background:#ece8e1;color:#746b60}",
    ".zej-overdue{display:inline-block;color:#b42318;background:#fde9e6;border-radius:7px;padding:2px 6px;margin-top:4px;font-size:10px}",
    ".zej-table-check{width:20px;height:20px;accent-color:#648b58;cursor:pointer}",
    ".zej-table-actions{display:flex;justify-content:center;gap:5px;flex-wrap:wrap}",
    ".zej-table-actions button{border:1px solid #e8d9c6;background:#fff8ed;color:#634b36;border-radius:9px;min-width:30px;min-height:30px;padding:4px 7px;font:inherit}",
    ".zej-table-actions button.danger{color:#b42318;background:#fff0ed;border-color:#f1d1ca}",
    ".zej-table-tabs{display:flex;gap:7px;flex-wrap:wrap;margin:12px 0 4px}",
    ".zej-table-tabs button{border:1px solid #e6d5bf;background:#fffaf2;color:#765b40;border-radius:20px;padding:7px 14px;font:inherit;font-weight:700}",
    ".zej-table-tabs button.active{background:#8d5c3b;color:white;border-color:#8d5c3b;box-shadow:0 2px 7px #754a2922}",
    ".zej-table-summary{font-size:11px;color:var(--muted,#87796b);margin:8px 2px}",
    ".zej-table-empty{padding:24px 10px;text-align:center;color:#8b7b69}",
    ".zej-table-home-head{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:8px}",
    ".zej-table-home-head small{color:#887968;font-size:11px}",
    "@media(max-width:600px){.zej-reminder-table{min-width:700px}.zej-table-tabs button{padding:7px 11px}}",
    "html,body{min-height:100%!important;height:auto!important;overflow-x:hidden!important;overflow-y:auto!important}",
    "body{overscroll-behavior-y:contain;-webkit-overflow-scrolling:touch}",
    "#homeNotes{max-height:min(34vh,300px);overflow-y:auto;overflow-x:hidden;overscroll-behavior:contain;-webkit-overflow-scrolling:touch}",
    ".zej-reminder-home{max-height:290px;overflow-y:auto;overflow-x:hidden;padding-bottom:4px}",
    ".zej-reminder-table-wrap{max-height:260px;overflow:auto;overscroll-behavior:contain;scrollbar-width:thin}",
    ".zej-reminder-table th{padding:7px 6px}.zej-reminder-table td{padding:6px 5px;line-height:1.35}",
    ".zej-reminder-table-title small{line-height:1.35}",
    "#notesGrid,#archiveGrid{max-height:calc(100dvh - 190px);overflow-y:auto;overflow-x:hidden;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;padding-bottom:12px}",
    ".zej-table-tabs{position:sticky;top:0;z-index:4;background:var(--paper,#fff8ed);padding:5px 0}",
    "@media(max-width:600px){.zej-reminder-table{min-width:640px;font-size:11px}.zej-reminder-table th{padding:6px 4px}.zej-reminder-table td{padding:5px 4px}.zej-table-tabs button{padding:6px 9px;font-size:11px}#homeNotes{max-height:260px}.zej-reminder-home{max-height:250px}}"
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
  const noteRows = (list, completed) => {
    if (!list.length) return '<tr><td colspan="8"><div class="zej-table-empty">' + (completed ? "هنوز یادآور انجام‌شده‌ای ثبت نشده است 🌱" : "یادآور فعالی وجود ندارد؛ می‌توانی یک یادآور تازه بسازی 🌷") + '</div></td></tr>';
    return list.map(n => {
      const id = safe(n.id);
  
      const date = dateText(n.date);
      const status = !completed && overdue(n) ? '<div class="zej-overdue">عقب‌افتاده</div>' : "";
      const notif = n.alarmEnabled === false ? "خاموش" : "روشن";
      
      const doneAt = n.doneAt ? new Date(n.doneAt) : null;
      const doneStamp = doneAt ? (dateKey(doneAt) ? dateText(dateKey(doneAt)) : "") + " · " + timeText(String(doneAt.getHours()).padStart(2,"0")+":"+String(doneAt.getMinutes()).padStart(2,"0")) : "";
      let actions = "";
      if (completed) {
        actions = '<button type="button" title="بازگردانی" onclick="zejRestoreReminder(\'' + id + '\')">↩</button><button type="button" class="danger" title="حذف دائمی" onclick="deleteNote(\'' + id + '\')">🗑</button>';
      } else {
        actions = '<button type="button" title="ویرایش" onclick="editNote(\'' + id + '\')">✎</button><button type="button" title="۵ دقیقه بعد" onclick="snoozeNote(\'' + id + '\',5)">۵+</button><button type="button" title="روشن یا خاموش کردن اعلان" onclick="zejToggleReminderNotification(\'' + id + '\')">' + (n.alarmEnabled === false ? "🔕" : "🔔") + '</button><button type="button" class="danger" title="حذف" onclick="deleteNote(\'' + id + '\')">🗑</button>';
      }
      return '<tr>' +
        '<td>' + (completed ? "✓" : '<input class="zej-table-check" type="checkbox" aria-label="انجام شد" onchange="toggleDone(\'' + id + '\')">') + '</td>' +
        '<td class="zej-reminder-title">' + safe(n.title || "یادآور") + '</td>' +
        '<td>' + priority(n) + status + '</td>' +
        '<td>' + date + '</td><td>' + timeText(n.time) + '</td>' +
        '<td>' + safe(repeatTextFor(n)) + '</td>' +
        '<td>' + notif + '</td>' +
        '<td>' + (completed ? safe(doneStamp || "ثبت نشده") : '<div class="zej-table-actions">' + actions + '</div>') + (completed ? '<div class="zej-table-actions">' + actions + '</div>' : '') + '</td>' +
        '</tr>';
    }).join("");
  };
  const table = (list, completed) => '<div class="zej-reminder-table-wrap"><table class="zej-reminder-table"><thead><tr><th>انجام</th><th>عنوان یادآور</th><th>اهمیت</th><th>تاریخ شمسی</th><th>ساعت</th><th>تکرار</th><th>اعلان</th><th>' + (completed ? "زمان انجام / عملیات" : "عملیات") + '</th></tr></thead><tbody>' + noteRows(list, completed) + '</tbody></table></div>';

  window.zejReminderFilter = "pending";
  window.renderHome = function() {
    if (typeof oldRenderHome === "function") oldRenderHome();
    const board = document.getElementById("homeNotes");
    if (!board || typeof notes === "undefined") return;
    const active = notes.filter(n => !n.done).slice().sort((a,b) => {
      const da = a.date || "9999/99/99", db = b.date || "9999/99/99";
      return da.localeCompare(db) || String(a.time || "99:99").localeCompare(String(b.time || "99:99"));
    });
    const title = board.parentElement && board.parentElement.querySelector(".desk-title");
    if (title) title.innerHTML = '<div class="zej-table-home-head"><h3>📋 جدول یادآورهای من</h3><small>کارها را مرتب و ساده پیگیری کن</small></div>';
    board.className = "zej-reminder-home";
    board.innerHTML = active.length ? table(active.slice(0,12), false) + '<div class="zej-table-summary">نمایش ' + (typeof faNum === "function" ? faNum(Math.min(active.length,12)) : Math.min(active.length,12)) + ' مورد از ' + (typeof faNum === "function" ? faNum(active.length) : active.length) + ' یادآور فعال</div>' : '<div class="zej-table-empty">امروز یادآوری فعالی نداری 🌷</div>';
  };

  window.renderNotes = function() {
    const q = (document.getElementById("searchBox")?.value || "").trim().toLowerCase();
    const tabs = '<div class="zej-table-tabs" role="tablist" aria-label="فیلتر یادآورها">' +
      '<button type="button" data-filter="all" class="' + (window.zejReminderFilter === "all" ? "active" : "") + '">همه</button>' +
      '<button type="button" data-filter="pending" class="' + (window.zejReminderFilter === "pending" ? "active" : "") + '">انجام‌نشده</button>' +
      '<button type="button" data-filter="done" class="' + (window.zejReminderFilter === "done" ? "active" : "") + '">انجام‌شده</button></div>';
    let list = notes.filter(n => {
      if (window.zejReminderFilter === "pending" && n.done) return false;
      if (window.zejReminderFilter === "done" && !n.done) return false;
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
      (active.length ? table(active, false) : (window.zejReminderFilter === "pending" ? '<div class="zej-table-empty">یادآور انجام‌نشده‌ای وجود ندارد 🌱</div>' : "")) +
      (done.length ? '<h4 style="margin:16px 2px 8px;color:var(--ink)">انجام‌شده‌ها</h4>' + table(done, true) : (window.zejReminderFilter === "done" ? '<div class="zej-table-empty">هنوز یادآور انجام‌شده‌ای نیست 🌱</div>' : ""));
    grid.querySelectorAll("[data-filter]").forEach(button => button.addEventListener("click", () => {
      window.zejReminderFilter = button.dataset.filter;
      window.renderNotes();
    }));
  };

  window.renderArchive = function() {
    const grid = document.getElementById("archiveGrid");
    if (!grid || typeof notes === "undefined") return;
    const done = notes.filter(n => n.done).slice().sort((a,b) => Number(b.doneAt || 0) - Number(a.doneAt || 0));
    grid.className = "zej-reminder-archive";
    grid.style.display = "block";
    grid.innerHTML = done.length ? table(done, true) : '<div class="zej-table-empty">هنوز یادآور انجام‌شده‌ای نیست 🌱</div>';
  };

  window.zejToggleReminderNotification = function(id) {
    const n = notes.find(x => String(x.id) === String(id));
    if (!n) return;
    n.alarmEnabled = n.alarmEnabled === false;
    saveData(); scheduleReminders(); renderAll();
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
    saveData(); scheduleReminders(); renderAll();
    if (typeof toast === "function") toast("یادآور به فهرست فعال برگشت");
  };

  window.toggleDone = function(id) {
    const n = notes.find(x => String(x.id) === String(id));
    if (!n) return;
    if (n.done) { window.zejRestoreReminder(id); return; }
    const recurring = ["daily","weekly","monthly"].includes(n.repeat);
    if (recurring) {
      const occurrence = n.lastTriggeredAt ? new Date(n.lastTriggeredAt) : (typeof nextAlarmDateFor === "function" ? nextAlarmDateFor(n) : new Date());
      const occurrenceDate = occurrence && !isNaN(occurrence.getTime()) ? occurrence : new Date();
      const stamp = Date.now();
      const oldDate = dateKey(occurrenceDate);
      const history = Object.assign({}, n, {
        id: String(n.id) + "_done_" + stamp,
        sourceId: String(n.id),
        isOccurrenceRecord: true,
        done: true,
        doneAt: stamp,
        date: oldDate,
        repeat: "none",
        snoozeUntil: null,
        lastTriggeredAt: null
      });
      let next = new Date(occurrenceDate);
      if (n.repeat === "daily") next.setDate(next.getDate() + 1);
      else if (n.repeat === "weekly") {
        const selected = Array.isArray(n.weekdays) && n.weekdays.length ? n.weekdays : [(next.getDay()+1)%7];
        for (let i=0;i<8;i++) {
          next.setDate(next.getDate()+1);
          if (selected.includes((next.getDay()+1)%7)) break;
        }
      } else {
        const parts = keyParts(dateKey(next));
        const shifted = shiftMonth(parts.y, parts.m, 1);
        next = toDate(shifted.y, shifted.m, Math.min(parts.d, monthLength(shifted.y, shifted.m))) || next;
      }
      n.date = dateKey(next);
      n.lastTriggeredAt = null;
      n.snoozeUntil = null;
      notes.unshift(history);
      saveData(); scheduleReminders(); renderAll();
      if (typeof toast === "function") toast("این نوبت انجام شد؛ نوبت بعدی یادآور فعال ماند 🌱");
      return;
    }
    n.done = true;
    n.doneAt = Date.now();
    n.snoozeUntil = null;
    saveData(); scheduleReminders(); renderAll();
    if (typeof playSound === "function") playSound();
    if (typeof toast === "function") toast("آفرین! یادآور انجام شد 🌟");
  };

  const originalDeleteNote = window.deleteNote;
  window.deleteNote = function(id) {
    if (!confirm("این یادآور برای همیشه حذف شود؟")) return;
    notes = notes.filter(n => String(n.id) !== String(id));
    saveData(); scheduleReminders(); renderAll();
    if (typeof toast === "function") toast("یادآور حذف شد");
  };

  window.addEventListener("appmint:reminder", function(event) {
    const data = event && event.detail;
    if (!data || !data.id || data.ringing !== true) return;
    const n = notes.find(x => nativeAlarmId(x) === data.id || String(x.id) === String(data.id));
    if (n && !n.done) { n.lastTriggeredAt = Date.now(); saveData(); }
  });
  window.renderAll = function() {
    if (typeof oldRenderAll === "function") oldRenderAll();
    else { renderHome(); renderNotes(); renderArchive(); }
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", () => renderAll(), {once:true});
  else renderAll();
})();