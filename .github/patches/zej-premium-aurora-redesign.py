from pathlib import Path
import hashlib,re
base=Path("project/native-android/app/src/main")
htmls=[Path("project/index.html"),base/"assets/index.html"]
bridge=base/"java/ir/yadak/app/NativeBridge.java"
protected=[base/"java/ir/yadak/app/"+n for n in ["AlarmActivity.java","AlarmReceiver.java","AlarmService.java","BootReceiver.java","FajrReminderActivity.java","FajrReminderReceiver.java"]]+[base/"res/layout/"+n for n in ["notification_zej_prayer_compact.xml","notification_zej_prayer_expanded.xml"]]+[base/"res/drawable/"+n for n in ["zej_lock_card_bg.xml","zej_lock_owl_bg.xml"]]
before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected if p.exists()}
if len(before)!=len(protected): raise SystemExit("Protected native files missing")
opts='''<option value="aurora">🌌 شفق قطبی · شب‌های درخشان</option>
   <option value="violet">💜 یاسی · بنفش لوکس</option>
   <option value="ocean">🧊 اقیانوس · آبی یخی</option>
   <option value="espresso">☕ اسپرسو · قهوه‌ای عمیق</option>'''
themes='''const THEMES={
 aurora:{bg:"#0b1020",ink:"#f2f4ff",accent:"#a99bff",soft:"#2b2b55"},
 violet:{bg:"#f4efff",ink:"#302044",accent:"#8c55d8",soft:"#e8dafa"},
 ocean:{bg:"#edf7fc",ink:"#173b52",accent:"#167fa8",soft:"#d8edf6"},
 espresso:{bg:"#211916",ink:"#fff0df",accent:"#e1a46b",soft:"#493126"}
};'''
css=r'''<style id="zej-premium-aurora-redesign">
body[data-theme="aurora"]{color-scheme:dark;--bg:#0b1020;--ink:#f2f4ff;--muted:#a7b1cc;--accent:#a99bff;--accent-soft:#2b2b55;--surface:#151e34;--surface-2:#1d2a45;--line:#ffffff20;--field-bg:#101a2e;--nav-bg:#10182bef;--shadow:0 18px 48px #05081670;--hero-a:#25315c;--hero-b:#3a2864;--hero-c:#14535e;--cell:#1b2942;--on-accent:#17142b}
body[data-theme="violet"]{color-scheme:light;--bg:#f4efff;--ink:#302044;--muted:#827294;--accent:#8c55d8;--accent-soft:#e8dafa;--surface:#fffaff;--surface-2:#f1e9fb;--line:#76549b25;--field-bg:#fff;--nav-bg:#ffffffdc;--shadow:0 16px 42px #60427c1c;--hero-a:#e6d8ff;--hero-b:#f4d9ed;--hero-c:#d8e9ff;--cell:#fff;--on-accent:#fff}
body[data-theme="ocean"]{color-scheme:light;--bg:#edf7fc;--ink:#173b52;--muted:#6d8798;--accent:#167fa8;--accent-soft:#d8edf6;--surface:#fbfeff;--surface-2:#e5f2f8;--line:#3b789522;--field-bg:#fff;--nav-bg:#ffffffdf;--shadow:0 16px 42px #245b7620;--hero-a:#c9e9f7;--hero-b:#d7e8fb;--hero-c:#c9f0e8;--cell:#fff;--on-accent:#fff}
body[data-theme="espresso"]{color-scheme:dark;--bg:#211916;--ink:#fff0df;--muted:#c3a995;--accent:#e1a46b;--accent-soft:#493126;--surface:#30241f;--surface-2:#3a2b24;--line:#f4d7bd24;--field-bg:#281e1a;--nav-bg:#2a201cef;--shadow:0 18px 48px #100a0870;--hero-a:#513326;--hero-b:#68402e;--hero-c:#2e514c;--cell:#392a23;--on-accent:#2a1c14}
body{background:radial-gradient(ellipse at 8% 0%,color-mix(in srgb,var(--accent) 17%,transparent),transparent 34rem),radial-gradient(ellipse at 95% 18%,color-mix(in srgb,var(--hero-c) 28%,transparent),transparent 30rem),linear-gradient(145deg,var(--bg),var(--bg))!important;background-attachment:fixed!important;color:var(--ink)!important;font-family:Vazirmatn,sans-serif}
.app{max-width:1220px;padding:clamp(12px,2.4vw,28px)}
.app>header{gap:14px;margin-bottom:18px}
.header-identity{min-height:94px;padding:12px 18px;border:1px solid var(--line);border-radius:28px;background:linear-gradient(120deg,color-mix(in srgb,var(--surface) 90%,transparent),color-mix(in srgb,var(--surface-2) 78%,transparent));box-shadow:var(--shadow);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px)}
.brand h1{font-size:clamp(22px,3vw,29px);font-weight:900;color:var(--ink)}.brand small{color:var(--muted);font-size:12px}
.brand .logo{width:58px;height:58px;border-radius:20px;background:linear-gradient(145deg,var(--accent),var(--hero-c));color:#fff!important;box-shadow:0 8px 24px color-mix(in srgb,var(--accent) 34%,transparent);font-weight:900;border:1px solid #ffffff55}
.brand .owl-mascot{filter:drop-shadow(0 9px 13px #0004)}
.header-date{max-width:none;padding:8px 14px;border-radius:18px;text-align:right;background:color-mix(in srgb,var(--surface-2) 75%,transparent);border:1px solid var(--line)}
.header-date strong{font-size:16px;color:var(--ink)}.header-date span{font-size:14px;color:var(--muted)}.header-date .header-clock{font-size:clamp(23px,4vw,30px);color:var(--accent);letter-spacing:1px}
.header-actions{gap:9px}
.btn,.header-actions .btn,.theme-preview-actions .btn{border:1px solid var(--line);border-radius:15px;padding:10px 15px;background:var(--surface-2);color:var(--ink);box-shadow:0 6px 18px #00000012;font-weight:750;transition:transform .2s,box-shadow .2s,background .2s}
.btn:hover{transform:translateY(-2px);box-shadow:0 10px 24px #0002}
.btn.primary,.tab.active{color:var(--on-accent);background:linear-gradient(130deg,var(--accent),color-mix(in srgb,var(--accent) 65%,var(--hero-c)));border-color:transparent;box-shadow:0 8px 22px color-mix(in srgb,var(--accent) 28%,transparent)}
.btn.danger{background:#a53d53;color:#fff;border-color:#ffffff30}
.tabs{position:sticky;top:5px;z-index:40;display:flex;justify-content:space-around;gap:7px;padding:8px;margin:0 0 20px;border:1px solid var(--line);border-radius:23px;background:var(--nav-bg);box-shadow:var(--shadow);backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px)}
.tab{flex:1;min-width:0;padding:11px 10px;border:1px solid transparent;border-radius:16px;background:transparent;color:var(--muted);font-size:13px;font-weight:750;transition:.2s}.tab.active{color:var(--on-accent);font-weight:900}
.view.active{animation:zejPremiumEnter .32s ease both}@keyframes zejPremiumEnter{from{opacity:0;transform:translateY(7px)}to{opacity:1;transform:translateY(0)}}
.welcome{border:1px solid var(--line);border-radius:28px;padding:clamp(22px,4vw,34px);background:linear-gradient(120deg,var(--hero-a),var(--hero-b) 52%,var(--hero-c))!important;color:#fff!important;box-shadow:var(--shadow);isolation:isolate}
.welcome h2{font-size:clamp(20px,3.4vw,27px);font-weight:900;color:#fff}.welcome p{font-size:14px;color:#ffffffd9!important;line-height:2}.decoration{font-size:58px;opacity:.32;filter:drop-shadow(0 4px 12px #0003)}
.season-slider{border:1px solid var(--line);box-shadow:var(--shadow);border-radius:27px}
.panel,.stat,.alarm-item,.alarm-card,.knowledge-article,.reminder-box,.season-custom-tools,.archive-item,.modal{background:var(--surface)!important;color:var(--ink)!important;border:1px solid var(--line)!important;border-radius:22px;box-shadow:var(--shadow)}
.panel{padding:clamp(15px,2.2vw,22px)}.panel h3,.desk-title h3{color:var(--ink);font-weight:850}
.stat{padding:19px 14px}.stat strong{font-size:clamp(22px,4vw,30px);color:var(--accent);font-weight:900}.stat span,.desk-title small{color:var(--muted)}
.desk-board{background:linear-gradient(145deg,var(--surface-2),var(--surface))!important;border:1px solid var(--line)}.desk-board:before{color:var(--accent)}.desk-board:after{opacity:.18}
.note{border:1px solid #ffffff40;box-shadow:0 12px 25px #0002!important}
.field label{color:var(--ink);font-weight:800}
.field input,.field textarea,.field select,.search,input:not([type="checkbox"]):not([type="radio"]),textarea,select{background:var(--field-bg)!important;color:var(--ink)!important;border:1px solid var(--line)!important;border-radius:14px;min-height:42px}
input::placeholder,textarea::placeholder{color:var(--muted)!important;opacity:.8}
.field input:focus,.field textarea:focus,.field select:focus,.search:focus{outline:2px solid color-mix(in srgb,var(--accent) 48%,transparent);outline-offset:1px}
.calendar-head button,.date-picker-head button,.check-add,.weekday-chip{background:var(--accent-soft)!important;color:var(--ink)!important;border:1px solid var(--line);border-radius:13px}
.calendar-grid .day,.date-picker-grid .date-day{background:var(--cell)!important;color:var(--ink)!important;border:1px solid var(--line);border-radius:13px;font-weight:750}
.calendar-grid .day.selected,.date-picker-grid .date-day.selected{background:var(--accent)!important;color:var(--on-accent)!important}
.calendar-grid .weekday,.date-picker-grid .weekday{color:var(--muted)}
.overlay{background:#050816b8!important;backdrop-filter:blur(8px)}.modal{background:var(--surface)!important;color:var(--ink)!important}.close{background:var(--accent-soft)!important;color:var(--ink)!important}
hr{border-color:var(--line)!important}footer{color:var(--muted)}
#qiblaCompass{background:radial-gradient(circle,var(--surface) 0 58%,var(--surface-2) 59% 100%)!important;border-color:var(--accent-soft)!important}#qiblaCompass span{color:var(--ink)!important}
#themePreviewInfo{color:var(--muted)!important}
body[data-theme="aurora"] .note,body[data-theme="espresso"] .note{color:#30213b}
body[data-theme="violet"] .note,body[data-theme="ocean"] .note{color:#302044}
@media(max-width:620px){.app{padding:10px}.header-identity{padding:9px 11px;min-height:82px;border-radius:22px}.brand .logo{width:48px;height:48px;border-radius:16px}.brand .owl-mascot{width:50px;height:50px;flex-basis:50px}.header-date{padding:6px 9px}.header-date strong{font-size:14px}.header-date span{font-size:12px}.header-date .header-clock{font-size:21px}.tabs{top:3px;padding:6px;border-radius:18px;gap:3px}.tab{padding:10px 4px;font-size:11px;border-radius:13px}.header-actions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}.header-actions .btn{padding:9px 7px;font-size:11px}.stats{gap:8px}.stat{padding:13px 6px;border-radius:17px}.panel{border-radius:19px}}
@media(prefers-reduced-motion:reduce){.view.active{animation:none!important}.btn,.tab{transition:none!important}}
</style>'''
for p in htmls:
 h=p.read_text(encoding="utf-8")
 if 'id="zej-premium-aurora-redesign"' in h: raise SystemExit("Redesign already applied")
 h,n=re.subn(r'(<select id="themeSelect" onchange="previewTheme\(this\.value\)">).*?(</select>)',lambda m:m.group(1)+"\n   "+opts+"\n  "+m.group(2),h,count=1,flags=re.S)
 if n!=1: raise SystemExit("Theme selector not found: "+str(p))
 h,n=re.subn(r'const THEMES=\{.*?\n\};',themes,h,count=1,flags=re.S)
 if n!=1: raise SystemExit("Theme palette not found: "+str(p))
 old='if(!THEMES[name])name="classic";'
 if h.count(old)!=1: raise SystemExit("Unexpected theme fallback in "+str(p))
 h=h.replace(old,'if(!THEMES[name])name="aurora";',1)
 if "</head>" not in h: raise SystemExit("Missing head end")
 h=h.replace("</head>",css+"\n</head>",1)
 for token in ["function yadakPrayerTickCountdown","yadakAdhanSchedule","YadakNative.updatePrayerStatus","function applyThemePreview()", 'id="lockReminderSwitch"']:
  if token not in h: raise SystemExit("Missing protected feature: "+token)
 p.write_text(h,encoding="utf-8")
old='String[] allowed={"classic","garden","lilac","sky","night","cafe","miniature","autumn","library","forest","forest-night","spring-blossom","moon-garden","lake","lake-night","autumn-gold","autumn-night"};'
new='String[] allowed={"aurora","violet","ocean","espresso","classic","garden","lilac","sky","night","cafe","miniature","autumn","library","forest","forest-night","spring-blossom","moon-garden","lake","lake-night","autumn-gold","autumn-night"};'
native=BRIDGE.read_text(encoding="utf-8")
if native.count(old)!=1: raise SystemExit("Native theme allow-list not found exactly once")
changed=native.replace(old,new,1)
if changed.replace(new,old,1)!=native: raise SystemExit("Unexpected NativeBridge change")
BRIDGE.write_text(changed,encoding="utf-8")
after={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected if p.exists()}
if before!=after: raise SystemExit("Protected adhan/countdown/lock-card native file changed")
for p in htmls:
 h=p.read_text(encoding="utf-8")
 for t in ['value="aurora"','value="violet"','value="ocean"','value="espresso"','body[data-theme="aurora"]','body[data-theme="violet"]','body[data-theme="ocean"]','body[data-theme="espresso"]']:
  if t not in h: raise SystemExit("Missing theme token "+t)
print("ZEJ_PREMIUM_AURORA_REDESIGN_PATCH_OK")
print("FOUR_GLOBAL_THEMES_READY")
print("UNCHANGED_NATIVE_ADHAN_COUNTDOWN_AND_LOCK_CARD_FILES_VERIFIED")
