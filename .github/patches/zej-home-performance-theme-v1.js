(() => {
  "use strict";
  if (window.zejHomePerfThemeV2) return;
  window.zejHomePerfThemeV2 = true;
  const $ = id => document.getElementById(id);
  const nav = view => { if (typeof window.yadakNavigate === "function") window.yadakNavigate(view); };

  const style = document.createElement("style");
  style.id = "zej-home-perf-theme-v2-style";
  style.textContent = [
    "#zejHomeTopActions{display:flex;align-items:stretch;gap:9px;margin:12px 0 14px;width:100%}",
    "#zejHomeTopActions .global-search-btn{flex:0 0 48px;width:48px;height:48px;min-width:48px;border-radius:14px;background-color:var(--surface);border:1px solid var(--calendar-line);color:var(--ink);box-shadow:var(--shadow);touch-action:manipulation}",
    "#zejHomeTopActions .zej-new-reminder{flex:1;min-width:0;min-height:48px;border-radius:14px;font-weight:800;touch-action:manipulation}",
    "#zejHomeQuickAccess{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:10px 0 16px}",
    "#zejHomeQuickAccess .zej-home-shortcut{min-width:0;min-height:76px;padding:9px 5px;border:1px solid var(--calendar-line);border-radius:15px;background:var(--surface);color:var(--ink);box-shadow:var(--shadow);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;font:inherit;touch-action:manipulation}",
    "#zejHomeQuickAccess .zej-home-shortcut span{font-size:24px;line-height:1.2}",
    "#zejHomeQuickAccess .zej-home-shortcut b{font-size:12px;font-weight:850}",
    "#zejHomeQuickAccess .zej-home-shortcut small{font-size:9px;color:var(--muted);white-space:nowrap}",
    "#zejHomeQuickAccess .zej-home-shortcut:active{transform:scale(.98)}",
    ".header-actions:empty{display:none!important}",
    "#more .zej-backup-item{border-style:dashed}",
    "body[data-theme] .panel,body[data-theme] .stat,body[data-theme] .archive-item,body[data-theme] .more-item,body[data-theme] .note,body[data-theme] .alarm-card,body[data-theme] .zikr-card,body[data-theme] .quran-panel,body[data-theme] .knowledge-article{background-color:var(--surface);color:var(--ink);border-color:var(--calendar-line)}",
    "body[data-theme] input:not([type=checkbox]):not([type=radio]),body[data-theme] textarea,body[data-theme] select,body[data-theme] .search,body[data-theme] .global-search-input{background-color:var(--surface);color:var(--ink);border-color:var(--calendar-line)}",
    "body[data-theme] .btn:not(.danger):not(.ring-stop):not(.ring-snooze),body[data-theme] .tab:not(.active){background-color:var(--surface);color:var(--ink);border-color:var(--calendar-line)}",
    "body[data-theme] .btn.primary,body[data-theme] .tab.active{background-color:var(--accent-soft);color:var(--ink);border-color:var(--accent)}",
    "body[data-theme] .reminder-box{background-color:var(--surface);color:var(--ink);border-color:var(--calendar-line)}",
    "/* Decorative layers never capture taps; keep visual effects lightweight. */",
    ".zej-reminder-owl-flight,.zej-reminder-owl-flight *{pointer-events:none!important}",
    "#seasonWeather,#seasonWeather * ,#seasonUserImage{pointer-events:none!important}",
    "#seasonSlider{contain:layout paint}",
    ".panel,.stat,.desk-board,.reminder-box,.archive-item,.global-result,.global-empty,.official-events,.modal,.more-item,.dua-card,.zikr-card,.season-slide,.about-hero,.knowledge-article,.knowledge-note,.quran-panel,.welcome{backdrop-filter:none!important;-webkit-backdrop-filter:none!important}",
    ".btn,.tab,.calendar-head button,.date-picker-head button,.close,.check-add{transition-duration:.12s!important;touch-action:manipulation}",
    "@media(max-width:360px){#zejHomeTopActions{gap:7px}#zejHomeTopActions .global-search-btn{flex-basis:44px;width:44px;min-width:44px}#zejHomeQuickAccess{gap:6px}#zejHomeQuickAccess .zej-home-shortcut{min-height:68px;padding:7px 3px}#zejHomeQuickAccess .zej-home-shortcut b{font-size:11px}}",
    "@media(prefers-reduced-motion:reduce){.zej-reminder-owl-flight,.zej-reminder-owl-flight *{animation:none!important;transition:none!important}}"
  ].join("\n");
  document.head.appendChild(style);

  function installHomeActions() {
    const home = $("home");
    const headerActions = document.querySelector("header .header-actions");
    const greeting = $("todayGreeting");
    const stats = home && home.querySelector(".stats");
    if (!home || !headerActions || !stats) return;
    let row = $("zejHomeTopActions");
    if (!row) {
      row = document.createElement("div");
      row.id = "zejHomeTopActions";
      row.setAttribute("aria-label", "جست‌وجو و ساخت یادآور");
      if (greeting && greeting.parentNode) greeting.insertAdjacentElement("afterend", row);
      else stats.insertAdjacentElement("beforebegin", row);
    }
    const search = headerActions.querySelector(".global-search-btn");
    const createReminder = headerActions.querySelector('button[onclick^="openEditor("]');
    if (search && search.parentElement !== row) row.appendChild(search);
    if (createReminder && createReminder.parentElement !== row) {
      createReminder.classList.add("zej-new-reminder");
      createReminder.textContent = "＋ یادآور جدید";
      row.appendChild(createReminder);
    }
  }

  function installHomeShortcuts() {
    const home = $("home"), stats = home && home.querySelector(".stats");
    if (!home || !stats) return;
    let bar = $("zejHomeQuickAccess");
    if (!bar) {
      bar = document.createElement("div");
      bar.id = "zejHomeQuickAccess";
      bar.setAttribute("aria-label", "دسترسی سریع");
      bar.innerHTML =
        '<button type="button" class="zej-home-shortcut" data-zej-view="notes"><span>🔔</span><b>یادآورها</b><small>مدیریت کارها</small></button>' +
        '<button type="button" class="zej-home-shortcut" data-zej-view="notebook"><span>📒</span><b>یادداشت</b><small>دفترچه شخصی</small></button>' +
        '<button type="button" class="zej-home-shortcut" data-zej-view="alarms"><span>⏰</span><b>آلارم</b><small>بیدارباش</small></button>';
      stats.insertAdjacentElement("afterend", bar);
      bar.addEventListener("click", e => {
        const button = e.target.closest("[data-zej-view]");
        if (button) nav(button.dataset.zejView);
      });
    }
  }

  function tidyMenus() {
    document.querySelectorAll('.header-actions button[onclick^="exportData("],.header-actions button[onclick^="importData("]').forEach(x => x.remove());
    document.querySelectorAll("header .header-actions button").forEach(button => {
      const label = (button.innerText || button.textContent || "").replace(/\s+/g, " ").trim();
      if (/^خروج$/.test(label) || /^(↪|⎋|⏻)\s*خروج$/.test(label)) button.remove();
    });
    const grid = document.querySelector("#more .more-grid");
    if (!grid) return;
    grid.querySelectorAll('[data-open-view="notes"],[data-open-view="alarms"],#zejNotebookMenuItem').forEach(x => x.remove());
    const add = (id, icon, title, description, handler, extraClass = "") => {
      if ($(id)) return;
      const b = document.createElement("button");
      b.type = "button";
      b.id = id;
      b.className = ("more-item " + extraClass).trim();
      b.innerHTML = '<span>' + icon + '</span><b>' + title + '</b><small>' + description + '</small>';
      b.addEventListener("click", handler);
      grid.appendChild(b);
    };
    add("zejBackupMenuItem", "⬇️", "پشتیبان‌گیری", "ذخیره اطلاعات و تنظیمات زیج", () => {
      if (typeof window.exportData === "function") window.exportData();
    }, "zej-backup-item");
    add("zejRestoreMenuItem", "⬆️", "بازیابی اطلاعات", "بازگردانی از فایل پشتیبان", () => {
      if (typeof window.importData === "function") window.importData();
    }, "zej-backup-item");
    add("zejExitMenuItem", "⏻", "خروج", "بستن برنامه زیج", () => {
      if (typeof window.showExitDialog === "function") window.showExitDialog();
      else if (window.WebToApk && typeof window.WebToApk.exitApp === "function") window.WebToApk.exitApp();
      else if (typeof window.exitApp === "function") window.exitApp();
    });
  }

  function updateThemeMeta() {
    const bg = getComputedStyle(document.body).getPropertyValue("--bg").trim();
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta && bg) meta.setAttribute("content", bg);
  }
  ["setTheme", "previewTheme"].forEach(name => {
    const original = window[name];
    if (typeof original !== "function" || original.__zejWrappedV2) return;
    const wrapped = function() {
      const result = original.apply(this, arguments);
      updateThemeMeta();
      return result;
    };
    wrapped.__zejWrappedV2 = true;
    window[name] = wrapped;
  });
  const originalCancel = window.cancelThemePreview;
  if (typeof originalCancel === "function" && !originalCancel.__zejWrappedV2) {
    const wrapped = function() {
      const result = originalCancel.apply(this, arguments);
      updateThemeMeta();
      return result;
    };
    wrapped.__zejWrappedV2 = true;
    window.cancelThemePreview = wrapped;
  }

  function optimizeSeasonEffects() {
    const original = window.yadakSeasonApplyEffect;
    if (typeof original !== "function" || original.__zejWrappedV2) return;
    const wrapped = function() {
      const layer = $("seasonWeather");
      const wanted = typeof window.yadakSeasonResolveEffect === "function" ? window.yadakSeasonResolveEffect() : null;
      if (layer && wanted && layer.dataset.renderedEffect === wanted && layer.dataset.effect === wanted) return;
      const result = original.apply(this, arguments);
      if (layer) {
        const limit = layer.dataset.effect === "rain" ? 12 : layer.dataset.effect === "leaves" ? 8 : 0;
        Array.from(layer.children).slice(limit).forEach(node => node.remove());
        layer.dataset.renderedEffect = layer.dataset.effect || "none";
      }
      return result;
    };
    wrapped.__zejWrappedV2 = true;
    window.yadakSeasonApplyEffect = wrapped;
    const layer = $("seasonWeather");
    if (layer) layer.dataset.renderedEffect = "";
  }

  installHomeActions();
  installHomeShortcuts();
  tidyMenus();
  updateThemeMeta();
  optimizeSeasonEffects();
  window.addEventListener("pageshow", () => {
    installHomeActions();
    installHomeShortcuts();
    tidyMenus();
    updateThemeMeta();
  });
})();