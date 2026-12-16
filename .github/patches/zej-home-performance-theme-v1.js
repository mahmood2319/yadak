(() => {
  "use strict";
  if (window.zejHomePerfThemeV1) return;
  window.zejHomePerfThemeV1 = true;
  const $ = id => document.getElementById(id);
  const nav = view => { if (typeof window.yadakNavigate === "function") window.yadakNavigate(view); };

  const style = document.createElement("style");
  style.id = "zej-home-perf-theme-v1-style";
  style.textContent = [
    "#zejHomeQuickAccess{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:12px 0 16px}",
    "#zejHomeQuickAccess .zej-home-shortcut{min-width:0;min-height:86px;padding:12px 8px;border:1px solid var(--calendar-line);border-radius:16px;background:var(--surface);color:var(--ink);box-shadow:var(--shadow);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;font:inherit}",
    "#zejHomeQuickAccess [data-zej-view=\"notes\"]{grid-column:1/-1;min-height:132px;flex-direction:row;gap:16px;background:linear-gradient(125deg,#f7e2c9,#fff8eb 55%,#efd3b9);border:1px solid rgba(169,87,61,.28);box-shadow:0 7px 18px rgba(83,55,38,.10)}",
    "#zejHomeQuickAccess [data-zej-view=\"notes\"] span{font-size:42px}",
    "#zejHomeQuickAccess [data-zej-view=\"notes\"] b{font-size:21px}",
    "#zejHomeQuickAccess [data-zej-view=\"notes\"] small{font-size:12px}",
    "#zejHomeQuickAccess [data-zej-view=\"notebook\"],#zejHomeQuickAccess [data-zej-view=\"alarms\"]{min-height:82px}",
    "#zejHomeQuickAccess .zej-home-shortcut:active{transform:scale(.98)}",
    "#zejHomeQuickAccess .zej-home-shortcut span{font-size:25px;line-height:1.2}",
    "#zejHomeQuickAccess .zej-home-shortcut b{font-size:13px;font-weight:850}",
    "#zejHomeQuickAccess .zej-home-shortcut small{font-size:10px;color:var(--muted)}",
    "#more .zej-backup-item{border-style:dashed}",
    "body[data-theme] .panel,body[data-theme] .stat,body[data-theme] .archive-item,body[data-theme] .more-item,body[data-theme] .note,body[data-theme] .alarm-card,body[data-theme] .zikr-card,body[data-theme] .quran-panel,body[data-theme] .knowledge-article{background-color:var(--surface);color:var(--ink);border-color:var(--calendar-line)}",
    "body[data-theme] input:not([type=checkbox]):not([type=radio]),body[data-theme] textarea,body[data-theme] select,body[data-theme] .search,body[data-theme] .global-search-input{background-color:var(--surface);color:var(--ink);border-color:var(--calendar-line)}",
    "body[data-theme] .btn.primary,body[data-theme] .tab.active{background-color:var(--accent-soft);color:var(--ink);border-color:var(--accent)}",
    "@media(max-width:360px){#zejHomeQuickAccess{gap:7px}#zejHomeQuickAccess .zej-home-shortcut{min-height:78px;padding:9px 5px}}",
    "/* 1.0.100: decorative layers must never intercept taps */",
    ".zej-reminder-owl-flight{pointer-events:none!important;touch-action:auto!important;cursor:default!important}",
    ".zej-reminder-owl-flight *{pointer-events:none!important}",
    "#seasonWeather{pointer-events:none!important}",
    "/* Replace expensive glass compositing with opaque, lightweight surfaces */",
    ".panel,.stat,.desk-board,.reminder-box,.archive-item,.global-result,.global-empty,.official-events,.modal,.more-item,.dua-card,.zikr-card,.season-slide,.about-hero,.knowledge-article,.knowledge-note,.quran-panel,.welcome{backdrop-filter:none!important;-webkit-backdrop-filter:none!important}",
    ".panel,.stat,.archive-item,.global-result,.global-empty,.official-events,.modal,.more-item,.dua-card,.zikr-card,.season-slide,.about-hero,.knowledge-article,.knowledge-note,.quran-panel{background-color:#fffaf1!important}",
    ".reminder-box{background-color:#fff8eb!important}",
    ".btn,.tab,.calendar-head button,.date-picker-head button,.close,.check-add{transition-duration:.12s!important}",
    "@media(prefers-reduced-motion:reduce){.zej-reminder-owl-flight,.zej-reminder-owl-flight *{animation:none!important;transition:none!important}}"

  ].join("\n");
  document.head.appendChild(style);

  function installHomeShortcuts() {
    const home = $("home"), stats = home && home.querySelector(".stats");
    if (!home || !stats || $("zejHomeQuickAccess")) return;
    const bar = document.createElement("div");
    bar.id = "zejHomeQuickAccess";
    bar.setAttribute("aria-label", "دسترسی سریع");
    bar.innerHTML = '<button type="button" class="zej-home-shortcut" data-zej-view="notes"><span>🔔</span><b>یادآور</b><small>کارهای روزانه</small></button><button type="button" class="zej-home-shortcut" data-zej-view="notebook"><span>📒</span><b>یادداشت</b><small>دفترچه شخصی</small></button><button type="button" class="zej-home-shortcut" data-zej-view="alarms"><span>⏰</span><b>آلارم</b><small>بیدارباش</small></button>';
    stats.insertAdjacentElement("afterend", bar);
    bar.addEventListener("click", e => {
      const button = e.target.closest("[data-zej-view]");
      if (button) nav(button.dataset.zejView);
    });
  }

  function tidyMenus() {
    document.querySelectorAll('.header-actions button[onclick^="exportData("],.header-actions button[onclick^="importData("]').forEach(x => x.remove());
    document.querySelectorAll(".header-actions button").forEach(button => {
      const label = (button.innerText || button.textContent || "").replace(/\s+/g, " ").trim();
      if (/^خروج$/.test(label) || /^(↪|⎋)\s*خروج$/.test(label)) button.remove();
    });
    const grid = document.querySelector("#more .more-grid");
    if (!grid) return;
    grid.querySelectorAll('[data-open-view="notes"],[data-open-view="alarms"],#zejNotebookMenuItem').forEach(x => x.remove());
    const add = (id, icon, title, description, handler) => {
      if ($(id)) return;
      const b = document.createElement("button");
      b.type = "button"; b.id = id; b.className = "more-item zej-backup-item";
      b.innerHTML = '<span>' + icon + '</span><b>' + title + '</b><small>' + description + '</small>';
      b.addEventListener("click", handler); grid.appendChild(b);
    };
    add("zejBackupMenuItem", "⬇️", "پشتیبان‌گیری", "ذخیره اطلاعات و تنظیمات زیج", () => { if (typeof window.exportData === "function") window.exportData(); });
    add("zejRestoreMenuItem", "⬆️", "بازیابی اطلاعات", "بازگردانی از فایل پشتیبان", () => { if (typeof window.importData === "function") window.importData(); });
  }

  const themeVars = ["--bg","--ink","--muted","--accent","--accent-soft","--surface","--calendar-line","--ornament","--page-pattern"];
  function syncTheme(name) {
    const body = document.body;
    if (!body) return;
    if (name) body.dataset.theme = name;
    themeVars.forEach(v => body.style.removeProperty(v));
    const computed = getComputedStyle(body);
    const values = themeVars.map(v => [v, computed.getPropertyValue(v).trim()]);
    values.forEach(([v, value]) => { if (value) body.style.setProperty(v, value); });
    const bg = getComputedStyle(body).getPropertyValue("--bg").trim();
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta && bg) meta.setAttribute("content", bg);
  }
  ["setTheme","previewTheme"].forEach(name => {
    const original = window[name];
    if (typeof original !== "function" || original.__zejWrapped) return;
    const wrapped = function(value) {
      const result = original.apply(this, arguments);
      syncTheme(value);
      return result;
    };
    wrapped.__zejWrapped = true; window[name] = wrapped;
  });
  const originalCancel = window.cancelThemePreview;
  if (typeof originalCancel === "function" && !originalCancel.__zejWrapped) {
    const wrapped = function() {
      const result = originalCancel.apply(this, arguments);
      syncTheme(document.body.dataset.theme);
      return result;
    };
    wrapped.__zejWrapped = true; window.cancelThemePreview = wrapped;
  }

  function optimizeSeasonEffects() {
    const original = window.yadakSeasonApplyEffect;
    if (typeof original !== "function" || original.__zejWrapped) return;
    const wrapped = function() {
      const layer = $("seasonWeather");
      const wanted = typeof window.yadakSeasonResolveEffect === "function" ? window.yadakSeasonResolveEffect() : null;
      if (layer && wanted && layer.dataset.renderedEffect === wanted && layer.dataset.effect === wanted) return;
      const result = original.apply(this, arguments);
      if (layer) {
        const limit = layer.dataset.effect === "rain" ? 22 : layer.dataset.effect === "leaves" ? 12 : 0;
        Array.from(layer.children).slice(limit).forEach(node => node.remove());
        layer.dataset.renderedEffect = layer.dataset.effect || "none";
      }
      return result;
    };
    wrapped.__zejWrapped = true; window.yadakSeasonApplyEffect = wrapped;
    const layer = $("seasonWeather"); if (layer) layer.dataset.renderedEffect = "";
  }

  installHomeShortcuts(); tidyMenus(); syncTheme(document.body.dataset.theme); optimizeSeasonEffects();
  window.addEventListener("pageshow", () => { installHomeShortcuts(); tidyMenus(); syncTheme(document.body.dataset.theme); });
})();