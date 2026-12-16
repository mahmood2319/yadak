(() => {
  "use strict";
  if (window.zejHomePerfThemeV3) return;
  window.zejHomePerfThemeV3 = true;
  const $ = id => document.getElementById(id);
  const nav = view => { if (typeof window.yadakNavigate === "function") window.yadakNavigate(view); };

  const style = document.createElement("style");
  style.id = "zej-home-perf-theme-v3-style";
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
    "#editorOverlay{align-items:flex-end;padding:6px;}",
    "#editorOverlay .modal{width:min(540px,100%);max-height:min(94dvh,900px);max-height:min(94vh,900px);overflow-y:auto;overscroll-behavior:contain;display:flex;flex-direction:column;padding:16px 16px calc(10px + env(safe-area-inset-bottom));border-radius:24px 24px 18px 18px;background:var(--surface);color:var(--ink);}",
    "#editorOverlay .modal-top{position:sticky;top:-16px;z-index:12;flex:0 0 auto;margin:-16px -16px 12px;padding:12px 16px 10px;background:var(--surface);border-bottom:1px solid var(--calendar-line);}",
    "#editorOverlay .modal-top h3{color:var(--ink);font-size:17px;margin:0;}",
    "#editorOverlay .field{margin-bottom:10px;}",
    "#editorOverlay .field>label{display:block;margin-bottom:5px;font-size:12px;font-weight:800;color:var(--ink);}",
    "#editorOverlay input:not([type=checkbox]),#editorOverlay textarea,#editorOverlay select{min-height:42px;border-radius:12px;background:var(--surface);color:var(--ink);border:1px solid var(--calendar-line);}",
    "#editorOverlay textarea{min-height:72px;resize:vertical;}",
    "#editorOverlay .two{gap:9px;}",
    "#editorOverlay .actions{position:sticky;bottom:calc(-10px - env(safe-area-inset-bottom));z-index:14;flex:0 0 auto;display:flex;flex-wrap:nowrap;gap:9px;margin:12px -16px calc(-10px - env(safe-area-inset-bottom));padding:11px 16px calc(10px + env(safe-area-inset-bottom));background:var(--surface);border-top:1px solid var(--calendar-line);box-shadow:0 -5px 16px #30201812;}",
    "#editorOverlay .actions .btn{min-height:48px;border-radius:13px;}",
    "#editorOverlay .actions .btn.primary{flex:2.2;background:var(--accent);color:#fff;border-color:var(--accent);}",
    "#editorOverlay .actions .btn:not(.primary){flex:1;background:var(--accent-soft);color:var(--ink);}",
    "#editorOverlay .sticker-picker{gap:6px;}",
    "#editorOverlay .sticker-picker button{min-width:36px;min-height:36px;}",
    ".zej-reminder-owl-flight{display:none!important;visibility:hidden!important;pointer-events:none!important;}",
    ".zej-reminder-owl-flight-script-disabled{display:none!important;}",
    "@media(max-width:520px){#editorOverlay{padding:0;align-items:flex-end}#editorOverlay .modal{width:100%;max-height:94dvh;max-height:94vh;border-radius:22px 22px 0 0;padding-left:14px;padding-right:14px}#editorOverlay .modal-top{margin-left:-14px;margin-right:-14px;padding-left:14px;padding-right:14px}#editorOverlay .actions{margin-left:-14px;margin-right:-14px;padding-left:14px;padding-right:14px}#editorOverlay .two{gap:7px}#editorOverlay .field{margin-bottom:8px}}",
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

  const PALETTES = {
    classic:{bg:"#fff1df",ink:"#65321f",muted:"#98705e",accent:"#b94722",soft:"#f7d8b8",surface:"#fffaf1",line:"#efd7bd",ornament:"#d18b50",pattern:"radial-gradient(#d9a77b30 1px,transparent 1px)"},
    garden:{bg:"#edf3e7",ink:"#234d40",muted:"#718879",accent:"#187c68",soft:"#d8e9dc",surface:"#fbfcf5",line:"#d8e4d4",ornament:"#b28b42",pattern:"radial-gradient(#6c9b7b25 1px,transparent 1px)"},
    lilac:{bg:"#f4eafa",ink:"#50345f",muted:"#927c9c",accent:"#793c91",soft:"#ead8f1",surface:"#fffaff",line:"#e8d9ed",ornament:"#b17bc2",pattern:"radial-gradient(#a87cb525 1px,transparent 1px)"},
    sky:{bg:"#eaf5fc",ink:"#234b70",muted:"#718ba1",accent:"#176bb5",soft:"#d7eafa",surface:"#fbfdff",line:"#d5e5f2",ornament:"#78acd2",pattern:"radial-gradient(#70a9d225 1px,transparent 1px)"},
    night:{bg:"#101d35",ink:"#f3e5bc",muted:"#b6b0a0",accent:"#e2a92f",soft:"#263a59",surface:"#1b2b47",line:"#354765",ornament:"#d6a84d",pattern:"radial-gradient(#d5b45a20 1px,transparent 1px)"},
    cafe:{bg:"#f3e6d5",ink:"#563522",muted:"#927760",accent:"#89502e",soft:"#ead3b8",surface:"#fff9ef",line:"#e6d1b8",ornament:"#bd8955",pattern:"radial-gradient(#a7794a24 1px,transparent 1px)"},
    miniature:{bg:"#f5e8cf",ink:"#315b50",muted:"#7c7661",accent:"#a95d3b",soft:"#e8d2a6",surface:"#fffaf0",line:"#e6d4b4",ornament:"#bd8b45",pattern:"radial-gradient(#b98b4b24 1px,transparent 1px)"},
    autumn:{bg:"#f6e6d1",ink:"#673e2c",muted:"#98765f",accent:"#a94f31",soft:"#f0d0ad",surface:"#fff9ef",line:"#e8cdb0",ornament:"#c27a3e",pattern:"radial-gradient(#bd754222 1px,transparent 1px)"},
    library:{bg:"#eee3d5",ink:"#594333",muted:"#8d7864",accent:"#8c583b",soft:"#e6d0b8",surface:"#fffaf2",line:"#e3d2bf",ornament:"#a77a50",pattern:"radial-gradient(#8c684022 1px,transparent 1px)"},
    forest:{bg:"#e8efe2",ink:"#284536",muted:"#718575",accent:"#36734f",soft:"#d5e5d5",surface:"#f9fbf5",line:"#d2dfd0",ornament:"#9aaf79",pattern:"radial-gradient(#6c9b7b25 1px,transparent 1px)"},
    "spring-blossom":{bg:"#f5eee8",ink:"#4b5140",muted:"#8b897b",accent:"#b56d79",soft:"#f0dce0",surface:"#fffaf5",line:"#ead8d3",ornament:"#c59b78",pattern:"radial-gradient(#a87cb525 1px,transparent 1px)"},
    lake:{bg:"#e8f2f1",ink:"#244b50",muted:"#708e91",accent:"#287f88",soft:"#d4e9e8",surface:"#f8fcfa",line:"#d1e4e2",ornament:"#82b9b4",pattern:"radial-gradient(#70a9d225 1px,transparent 1px)"},
    "autumn-gold":{bg:"#f4e7d3",ink:"#62432d",muted:"#98785e",accent:"#ad6234",soft:"#f0d5b2",surface:"#fff9ef",line:"#e8d0b0",ornament:"#c28a45",pattern:"radial-gradient(#bd754222 1px,transparent 1px)"}
  };
  function applyThemePalette(name) {
    const key = Object.prototype.hasOwnProperty.call(PALETTES,name) ? name : "classic";
    const p = PALETTES[key], body = document.body, root = document.documentElement;
    body.dataset.theme = key;
    const vars = {"--bg":p.bg,"--ink":p.ink,"--muted":p.muted,"--accent":p.accent,"--accent-soft":p.soft,"--surface":p.surface,"--calendar-line":p.line,"--ornament":p.ornament,"--page-pattern":p.pattern};
    Object.keys(vars).forEach(k => { body.style.setProperty(k,vars[k]); root.style.setProperty(k,vars[k]); });
    body.style.backgroundColor = p.bg;
    body.style.backgroundImage = p.pattern;
    body.style.color = p.ink;
    const select = $("themeSelect");
    if (select && select.value !== key) select.value = key;
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content",p.bg);
    return key;
  }
  ["setTheme","previewTheme"].forEach(name => {
    const original = window[name];
    if (typeof original !== "function" || original.__zejThemeV3) return;
    const wrapped = function(nameValue) {
      const result = original.apply(this,arguments);
      applyThemePalette(nameValue || $("themeSelect")?.value || "classic");
      return result;
    };
    wrapped.__zejThemeV3 = true;
    window[name] = wrapped;
  });
  ["applyThemePreview","cancelThemePreview"].forEach(name => {
    const original = window[name];
    if (typeof original !== "function" || original.__zejThemeV3) return;
    const wrapped = function() {
      const result = original.apply(this,arguments);
      applyThemePalette($("themeSelect")?.value || document.body.dataset.theme || "classic");
      return result;
    };
    wrapped.__zejThemeV3 = true;
    window[name] = wrapped;
  });
  const themeSelect = $("themeSelect");
  if (themeSelect && !themeSelect.dataset.zejThemeV3) {
    themeSelect.dataset.zejThemeV3 = "1";
    themeSelect.addEventListener("change",() => applyThemePalette(themeSelect.value));
  }
  applyThemePalette(document.body.dataset.theme || themeSelect?.value || "classic");
  function updateThemeMeta() {
    const bg = getComputedStyle(document.body).getPropertyValue("--bg").trim();
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta && bg) meta.setAttribute("content",bg);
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

  let duaLibraryLoading = null;
  function loadDuaLibraryOnDemand() {
    if (window.YADAK_DUA_LIBRARY_READY) return Promise.resolve(true);
    if (duaLibraryLoading) return duaLibraryLoading;
    duaLibraryLoading = new Promise((resolve) => {
      const script = document.createElement("script");
      script.src = "dua-library.js";
      script.async = true;
      script.onload = () => {
        try {
          const library = window.YADAK_DUA_LIBRARY;
          if (Array.isArray(library) && typeof YADAK_DUAS !== "undefined") {
            const seen = new Set(YADAK_DUAS.map(item => item.title));
            const additions = library.filter(item => !seen.has(item.title));
            YADAK_DUAS.unshift(...additions);
            if (typeof window.yadakDuaRender === "function") window.yadakDuaRender("all");
          }
          window.YADAK_DUA_LIBRARY_READY = true;
          resolve(true);
        } catch (error) {
          duaLibraryLoading = null;
          resolve(false);
        }
      };
      script.onerror = () => { duaLibraryLoading = null; resolve(false); };
      document.head.appendChild(script);
    });
    return duaLibraryLoading;
  }
  const originalNavigateForDua = window.yadakNavigate;
  if (typeof originalNavigateForDua === "function" && !originalNavigateForDua.__zejLazyDua) {
    const wrappedNavigate = function(view) {
      const result = originalNavigateForDua.apply(this,arguments);
      if (view === "quran") loadDuaLibraryOnDemand();
      return result;
    };
    wrappedNavigate.__zejLazyDua = true;
    window.yadakNavigate = wrappedNavigate;
  }


  // Compact reminder editor: preserve a clear strip of the app header and keep save visible.
  const reminderPolishStyle = document.createElement("style");
  reminderPolishStyle.id = "zej-reminder-form-compact-v2";
  reminderPolishStyle.textContent = [
    "#editorOverlay{align-items:flex-end!important;padding:0 6px 0!important;background:linear-gradient(to bottom,transparent 0,transparent 22%,rgba(42,31,27,.34) 22%,rgba(42,31,27,.34) 100%)!important}",
    "#editorOverlay .modal{width:min(540px,100%)!important;max-height:78vh!important;max-height:78dvh!important;overflow-y:auto!important;overscroll-behavior:contain;display:flex;flex-direction:column;padding:12px 14px calc(8px + env(safe-area-inset-bottom))!important;border-radius:22px 22px 0 0!important;background:var(--surface)!important;color:var(--ink)!important}",
    "#editorOverlay .modal-top{position:sticky;top:-12px;z-index:12;flex:0 0 auto;margin:-12px -14px 8px!important;padding:10px 14px 8px!important;background:var(--surface)!important;border-bottom:1px solid var(--calendar-line)}",
    "#editorOverlay .field{margin:0 0 7px!important;min-width:0}",
    "#editorOverlay .field>label{display:block;margin:0 0 4px!important;font-size:11px!important;font-weight:800;color:var(--ink)}",
    "#editorOverlay input:not([type=checkbox]),#editorOverlay textarea,#editorOverlay select{min-height:38px!important;padding:7px 10px!important;border-radius:10px!important;background:var(--surface)!important;color:var(--ink)!important;border:1px solid var(--calendar-line)!important}",
    "#editorOverlay textarea{min-height:54px!important;max-height:78px;resize:vertical}",
    "#editorOverlay .two{display:grid!important;grid-template-columns:minmax(0,1fr) minmax(0,1fr)!important;gap:8px!important;align-items:start}",
    "#editorOverlay .date-field{display:flex;gap:5px;min-width:0}",
    "#editorOverlay .date-field input{min-width:0;flex:1}",
    "#editorOverlay .date-field button{min-width:38px;min-height:38px}",
    "#editorOverlay .zej-priority-check-row{display:grid;grid-template-columns:minmax(0,.82fr) minmax(0,1.18fr);gap:8px;align-items:start}",
    "#editorOverlay .zej-priority-check-row .field{min-width:0}",
    "#editorOverlay .zej-priority-check-row #checklistRows{max-height:88px;overflow:auto}",
    "#editorOverlay .zej-priority-check-row .check-add{display:block;width:100%;min-height:36px;margin-top:4px;padding:6px 8px;border-radius:10px}",
    "#editorOverlay .zej-appearance-row{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:8px;align-items:start}",
    "#editorOverlay .color-picker,#editorOverlay .sticker-picker{min-height:36px;display:flex;align-items:center;flex-wrap:wrap;gap:5px}",
    "#editorOverlay .actions{position:sticky!important;bottom:0!important;z-index:20;flex:0 0 auto;display:flex!important;flex-wrap:nowrap;gap:8px;margin:8px -14px -8px!important;padding:9px 14px calc(8px + env(safe-area-inset-bottom))!important;background:var(--surface)!important;border-top:1px solid var(--calendar-line);box-shadow:0 -5px 16px #30201812}",
    "#editorOverlay .actions .btn{min-height:44px!important;border-radius:12px!important}",
    "#editorOverlay .actions .btn.primary{flex:2.2;background:var(--accent)!important;color:#fff!important;border-color:var(--accent)!important;font-weight:900}",
    "#editorOverlay .actions .btn:not(.primary){flex:1;background:var(--accent-soft)!important;color:var(--ink)!important}",
    "body[data-theme]{background-color:var(--bg)!important;color:var(--ink)!important}",
    "body[data-theme] .panel,body[data-theme] .stat,body[data-theme] .archive-item,body[data-theme] .more-item,body[data-theme] .note,body[data-theme] .alarm-card,body[data-theme] .zikr-card,body[data-theme] .quran-panel,body[data-theme] .knowledge-article,body[data-theme] .reminder-box{background-color:var(--surface)!important;color:var(--ink)!important;border-color:var(--calendar-line)!important}",
    "#seasonSlider{position:relative;isolation:isolate}",
    "#seasonUserImage,#seasonWeather,#seasonWeather *,.season-slider:before,.season-slider:after,.season-slide:before,.season-slide:after{pointer-events:none!important}",
    "#seasonSlider .season-dots{position:relative;z-index:3}",
    "@media(max-width:520px){#editorOverlay{padding:0!important}#editorOverlay .modal{width:100%!important;max-height:78vh!important;max-height:78dvh!important;border-radius:22px 22px 0 0!important;padding-left:12px!important;padding-right:12px!important}#editorOverlay .modal-top{margin-left:-12px!important;margin-right:-12px!important;padding-left:12px!important;padding-right:12px!important}#editorOverlay .actions{margin-left:-12px!important;margin-right:-12px!important;padding-left:12px!important;padding-right:12px!important}}",
    "@media(max-width:350px){#editorOverlay .zej-priority-check-row{grid-template-columns:minmax(0,.76fr) minmax(0,1.24fr);gap:6px}#editorOverlay .field>label{font-size:10px!important}}"
  ].join("\n");
  document.head.appendChild(reminderPolishStyle);

  function installReminderEditorPolish() {
    const overlay = $("editorOverlay");
    const modal = overlay && overlay.querySelector(".modal");
    if (!modal) return;
    const directFields = Array.from(modal.children).filter(node => node.classList && node.classList.contains("field"));
    const fieldByLabel = text => directFields.find(field => (field.querySelector("label")?.textContent || "").trim().startsWith(text));
    const priority = fieldByLabel("اهمیت");
    const checklist = fieldByLabel("چک‌لیست");
    if (priority && checklist && !modal.querySelector(".zej-priority-check-row")) {
      const row = document.createElement("div");
      row.className = "zej-priority-check-row";
      priority.parentNode.insertBefore(row, priority);
      row.append(priority, checklist);
    }
    const color = fieldByLabel("رنگ یادآور");
    const sticker = fieldByLabel("استیکر");
    if (color && sticker && !modal.querySelector(".zej-appearance-row")) {
      const row = document.createElement("div");
      row.className = "zej-appearance-row";
      color.parentNode.insertBefore(row, color);
      row.append(color, sticker);
    }
    let actions = modal.querySelector(":scope > .actions");
    if (!actions) {
      actions = document.createElement("div");
      actions.className = "actions";
      modal.appendChild(actions);
    }
    let save = actions.querySelector('button[onclick*="saveNote"]') || actions.querySelector(".btn.primary");
    if (!save) {
      save = document.createElement("button");
      save.type = "button";
      save.className = "btn primary";
      save.setAttribute("onclick", "saveNote()");
      actions.prepend(save);
    }
    save.type = "button";
    save.textContent = "ثبت یادآور";
    save.setAttribute("aria-label", "ثبت یادآور");
    save.style.display = "inline-flex";
    save.style.visibility = "visible";
    save.style.opacity = "1";
  }
  installReminderEditorPolish();
  const editorObserver = new MutationObserver(() => installReminderEditorPolish());
  const editorOverlay = $("editorOverlay");
  if (editorOverlay) editorObserver.observe(editorOverlay, {childList:true,subtree:true,attributes:true,attributeFilter:["class"]});

  // Remove only standalone visible literal backslash-n tokens; do not touch user text or code.
  function removeStrayNewlineTokens() {
    const body = document.body;
    if (!body) return;
    const walker = document.createTreeWalker(body, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(node => {
      const parent = node.parentElement;
      if (!parent || parent.closest("script,style,textarea,input,code,pre")) return;
      const value = String(node.nodeValue || "").replace(/\u200b/g, "").trim();
      if (/^(?:\\n)+$/.test(value)) node.remove();
    });
  }
  removeStrayNewlineTokens();
  const strayTextObserver = new MutationObserver(() => removeStrayNewlineTokens());
  if (document.body) strayTextObserver.observe(document.body, {childList:true,subtree:true});

  installHomeActions();
  installHomeShortcuts();
  tidyMenus();
  updateThemeMeta();
  optimizeSeasonEffects();
  window.addEventListener("pageshow", () => {
    installHomeActions();
    installHomeShortcuts();
    tidyMenus();
    applyThemePalette(document.body.dataset.theme || $("themeSelect")?.value || "classic");
    updateThemeMeta();
  });
})();