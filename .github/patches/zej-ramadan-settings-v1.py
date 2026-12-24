from pathlib import Path
import re

p=Path("project/native-android/app/src/main/assets/index.html")
h=p.read_text(encoding="utf-8")

style = r"""
<style id="zej-ramadan-settings-132">
.zej-settings-shortcuts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:12px 0 18px}
.zej-settings-shortcuts button{border:1px solid var(--calendar-line);border-radius:13px;background:var(--surface);color:var(--ink);padding:11px 8px;text-align:right;font:inherit;line-height:1.6}
.zej-settings-shortcuts button b{display:block;font-size:12px}
.zej-settings-shortcuts button small{display:block;color:var(--muted);font-size:10px}
.zej-ramadan-settings{border:1px solid var(--calendar-line);border-radius:16px;padding:13px;margin:14px 0;background:var(--surface)}
.zej-ramadan-settings h4{margin:0 0 10px;font-size:14px}
.zej-ramadan-panel{border:1px solid #d9c49d;border-radius:17px;padding:15px;margin:12px 0 16px;background:linear-gradient(145deg,#fff8e9,#f4e7cf);color:#4d3929;line-height:1.9}
.zej-ramadan-panel[hidden]{display:none!important}
.zej-ramadan-panel h4{margin:0 0 5px;color:#80502e;font-size:16px}
.zej-ramadan-panel .zej-ramadan-ar{font-family:serif;font-size:23px;line-height:2.1;text-align:center;direction:rtl;margin:10px 0}
.zej-ramadan-panel .zej-ramadan-meaning{font-size:13px;color:#554b3e}
.zej-ramadan-panel .zej-ramadan-source{font-size:10px;color:#786b58;border-top:1px solid #e4d5bb;margin-top:9px;padding-top:7px}
.zej-ramadan-panel .zej-ramadan-actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.zej-ramadan-panel .zej-ramadan-status{font-size:12px;color:#786b58}
@media(max-width:360px){.zej-settings-shortcuts{grid-template-columns:1fr}}
</style>
"""
if 'id="zej-ramadan-settings-132"' not in h:
    if h.count("</head>") != 1: raise SystemExit("Expected one </head>")
    h=h.replace("</head>",style+"\n</head>",1)

settings_nav = r"""
<div class="zej-settings-shortcuts" aria-label="دسته‌بندی تنظیمات">
 <button type="button" onclick="yadakSettingsOpen('calendar')">📅 <b>تقویم و مناسبت‌ها</b><small>تعطیلات و رویدادها</small></button>
 <button type="button" onclick="yadakSettingsOpen('prayer')">🕌 <b>اذان و نماز</b><small>اوقات شرعی و قبله</small></button>
 <button type="button" onclick="yadakSettingsOpen('ramadan')">🌙 <b>رمضان و ادعیه</b><small>دعای سحر و دعای روز</small></button>
 <button type="button" onclick="yadakSettingsOpen('quran')">📖 <b>قرآن کریم</b><small>جست‌وجو و مطالعه</small></button>
 <button type="button" onclick="yadakSettingsOpen('lock')">🔒 <b>کارت قفل</b><small>نمایش یادآورها روی قفل</small></button>
 <button type="button" onclick="yadakSettingsOpen('appearance')">🎨 <b>ظاهر برنامه</b><small>پوسته و طبیعت</small></button>
 <button type="button" onclick="yadakSettingsOpen('general')">⚙️ <b>تنظیمات عمومی</b><small>اعلان‌ها و صدا</small></button>
</div>
<div class="zej-ramadan-settings" id="zejRamadanSettings">
 <h4>🌙 تنظیمات رمضان و دعاهای روزانه</h4>
 <div class="switch-row"><span>نمایش دعای سحر در ماه رمضان</span><input type="checkbox" id="zejSaharEnabled" checked></div>
 <div class="field"><label for="zejSaharLead">چند دقیقه پیش از اذان صبح؟</label><select id="zejSaharLead"><option value="5">۵ دقیقه</option><option value="10" selected>۱۰ دقیقه</option><option value="15">۱۵ دقیقه</option></select></div>
 <div class="switch-row"><span>نمایش دعای روز در ماه رمضان</span><input type="checkbox" id="zejRamadanDailyEnabled" checked></div>
 <div class="switch-row"><span>نمایش دعای روز در روزهای غیررمضان</span><input type="checkbox" id="zejOrdinaryDailyEnabled"></div>
 <p style="font-size:11px;line-height:1.8;color:var(--muted);margin:8px 0 0">در روزهای عادی این گزینه به‌صورت پیش‌فرض خاموش است؛ شمارش معکوس اوقات شرعی بدون تغییر باقی می‌ماند. پخش صوتی تا فراهم‌شدن فایل صوتی معتبر، به اذان و زمان‌بندی آن متصل نمی‌شود.</p>
</div>
"""
if 'id="zej-settings-shortcuts-132"' not in h:
    settings_nav=settings_nav.replace('<div class="zej-settings-shortcuts"','<div id="zej-settings-shortcuts-132" class="zej-settings-shortcuts"',1)
    anchor='<h3>⚙ تنظیمات</h3>'
    if h.count(anchor)!=1: raise SystemExit("Settings heading anchor missing or ambiguous")
    h=h.replace(anchor,anchor+"\n"+settings_nav,1)

ramadan_panel = r"""
<div class="zej-ramadan-panel" id="zejRamadanPanel" hidden aria-live="polite">
 <div class="zej-ramadan-status" id="zejRamadanStatus"></div>
 <h4 id="zejRamadanTitle">🌙 همراه رمضان</h4>
 <div class="zej-ramadan-ar" id="zejRamadanArabic" dir="rtl"></div>
 <div class="zej-ramadan-meaning" id="zejRamadanMeaning"></div>
 <div class="zej-ramadan-source" id="zejRamadanSource"></div>
 <div class="zej-ramadan-actions"><button class="btn primary small" type="button" id="zejRamadanOpenFull">مطالعه کامل دعا</button><button class="btn small" type="button" onclick="yadakSettingsOpen('ramadan')">تنظیم زمان نمایش</button></div>
</div>
"""
if 'id="zejRamadanPanel"' not in h:
    anchor='<p class="quran-intro">بیش از ۵۰ دعای مشهور، مناجات و زیارت با متن عربی و ترجمهٔ فارسی در خود برنامه قرار دارد و بدون اینترنت قابل مطالعه است. هر دعا به فرازهای خوانا تقسیم شده و می‌توانی صفحه‌به‌صفحه پیش بروی.</p>'
    if h.count(anchor)!=1: raise SystemExit("Dua intro anchor missing or ambiguous")
    h=h.replace(anchor,anchor+"\n"+ramadan_panel,1)

js = r"""
// Zej Ramadan layer: reads prayer times only; it never schedules, stops, or modifies adhan playback.
const ZEJ_RAMADAN_PREFS_KEY="zej_ramadan_preferences_v1";
function yadakRamadanPrefs(){
 let p={saharEnabled:true,saharLead:10,ramadanDailyEnabled:true,ordinaryDailyEnabled:false};
 try{p={...p,...(JSON.parse(localStorage.getItem(ZEJ_RAMADAN_PREFS_KEY)||"{}")||{})}}catch(e){}
 p.saharLead=[5,10,15].includes(Number(p.saharLead))?Number(p.saharLead):10;
 return p;
}
function yadakRamadanSavePrefs(){
 const p={saharEnabled:!!$("zejSaharEnabled")?.checked,saharLead:Number($("zejSaharLead")?.value||10),ramadanDailyEnabled:!!$("zejRamadanDailyEnabled")?.checked,ordinaryDailyEnabled:!!$("zejOrdinaryDailyEnabled")?.checked};
 try{localStorage.setItem(ZEJ_RAMADAN_PREFS_KEY,JSON.stringify(p))}catch(e){}
 yadakRamadanTick();
}
function yadakRamadanBindSettings(){
 const p=yadakRamadanPrefs();
 if($("zejSaharEnabled"))$("zejSaharEnabled").checked=p.saharEnabled;
 if($("zejSaharLead"))$("zejSaharLead").value=String(p.saharLead);
 if($("zejRamadanDailyEnabled"))$("zejRamadanDailyEnabled").checked=p.ramadanDailyEnabled;
 if($("zejOrdinaryDailyEnabled"))$("zejOrdinaryDailyEnabled").checked=p.ordinaryDailyEnabled;
 ["zejSaharEnabled","zejSaharLead","zejRamadanDailyEnabled","zejOrdinaryDailyEnabled"].forEach(id=>$(id)?.addEventListener("change",yadakRamadanSavePrefs));
}
function yadakSettingsOpen(which){
 const map={calendar:"calendar",prayer:"prayer",ramadan:"settings",quran:"quran",lock:"settings",appearance:"settings",general:"settings"};
 yadakNavigate(map[which]||"settings");
 let target=null;
 if(which==="lock")target=$("lockReminderSwitch");
 if(which==="appearance")target=$("themeSelect");
 if(which==="general")target=$("notifSwitch");
 if(which==="ramadan")target=$("zejRamadanPanel");
 if(which==="ramadan"&&$("zejRamadanSettings"))$("zejRamadanSettings").scrollIntoView({behavior:"smooth",block:"start"});
 else if(target)target.scrollIntoView({behavior:"smooth",block:"center"});
}
function yadakRamadanEnsureDuaLibrary(){
 if(window.YADAK_DUA_LIBRARY_READY&&Array.isArray(window.YADAK_DUA_LIBRARY))return Promise.resolve(true);
 if(window.zejRamadanDuaLoadPromise)return window.zejRamadanDuaLoadPromise;
 if(Array.isArray(window.YADAK_DUA_LIBRARY)){
  const seen=new Set(YADAK_DUAS.map(x=>x.title));YADAK_DUAS.unshift(...window.YADAK_DUA_LIBRARY.filter(x=>!seen.has(x.title)));
  window.YADAK_DUA_LIBRARY_READY=true;return Promise.resolve(true);
 }
 window.zejRamadanDuaLoadPromise=new Promise(resolve=>{
  const script=document.createElement("script");script.src="dua-library.js";script.async=true;
  script.onload=()=>{try{const lib=window.YADAK_DUA_LIBRARY||[],seen=new Set(YADAK_DUAS.map(x=>x.title));YADAK_DUAS.unshift(...lib.filter(x=>!seen.has(x.title)));window.YADAK_DUA_LIBRARY_READY=true;resolve(true);yadakDuaRender("all");yadakRamadanTick()}catch(e){resolve(false)}};
  script.onerror=()=>resolve(false);document.head.appendChild(script);
 });
 return window.zejRamadanDuaLoadPromise;
}
function yadakRamadanDuaByTitle(title){return Array.isArray(YADAK_DUAS)?YADAK_DUAS.findIndex(x=>x&&x.title===title):-1}
function yadakRamadanShowDua(index,status,label){
 const panel=$("zejRamadanPanel"),title=$("zejRamadanTitle"),ar=$("zejRamadanArabic"),meaning=$("zejRamadanMeaning"),source=$("zejRamadanSource"),st=$("zejRamadanStatus"),open=$("zejRamadanOpenFull");
 if(!panel||!Array.isArray(YADAK_DUAS)||index<0||!YADAK_DUAS[index])return false;
 const item=YADAK_DUAS[index],page=(item.pages&&item.pages[0])||item;
 panel.hidden=false;title.textContent=label||item.title;ar.textContent=page.ar||"";meaning.textContent=page.meaning||"";source.textContent=item.source||"مفاتیح‌الجنان";st.textContent=status||"";
 open.onclick=()=>yadakDuaOpen(index);
 return true;
}
function yadakRamadanTick(){
 const panel=$("zejRamadanPanel");if(!panel)return;
 const prefs=yadakRamadanPrefs(),loc=typeof yadakPrayerReadLocation==="function"?yadakPrayerReadLocation():null;
 if(!loc||typeof yadakPrayerComputeForDate!=="function"){
  panel.hidden=true;return;
 }
 const tz=Number($("prayerTimezone")?.value??loc.tzOffset??(-new Date().getTimezoneOffset()/60));
 if(!Number.isFinite(tz)||tz < -12||tz > 14){panel.hidden=true;return}
 const now=Date.now(),localDate=new Date(now+tz*3600000),day=new Date(Date.UTC(localDate.getUTCFullYear(),localDate.getUTCMonth(),localDate.getUTCDate()));
 let hijri;try{hijri=calendarParts(localDate,"hijri")}catch(e){hijri=null}
 const inRamadan=Number(hijri?.m)===9;
 if((inRamadan&&(prefs.saharEnabled||prefs.ramadanDailyEnabled))||(!inRamadan&&prefs.ordinaryDailyEnabled)){
  if(!window.YADAK_DUA_LIBRARY_READY){yadakRamadanEnsureDuaLibrary();panel.hidden=false;$("zejRamadanStatus").textContent="در حال آماده‌سازی متن دعاهای آفلاین…";$("zejRamadanTitle").textContent="🌙 همراه رمضان";return;}
 }
 const today=yadakPrayerComputeForDate(loc,day,tz),fajrAt=Date.UTC(day.getUTCFullYear(),day.getUTCMonth(),day.getUTCDate())+(today.fajr-tz*60)*60000;
 const lead=prefs.saharLead*60000,saharIndex=yadakRamadanDuaByTitle("دعای سحر");
 if(inRamadan){
  if(prefs.saharEnabled&&saharIndex>=0&&now>=fajrAt-lead&&now<fajrAt){
   yadakRamadanShowDua(saharIndex,"دعای سحر · "+faNum(prefs.saharLead)+" دقیقه تا اذان صبح","🌙 دعای سحر");return;
  }
  if(now>=fajrAt&&now<fajrAt+8*60000){
   panel.hidden=false;$("zejRamadanStatus").textContent="اذان صبح در حال پخش است؛ دعای روز پس از پایان زمان اذان نمایش داده می‌شود.";
   $("zejRamadanTitle").textContent="🌙 رمضان";$("zejRamadanArabic").textContent="";$("zejRamadanMeaning").textContent="";$("zejRamadanSource").textContent="";$("zejRamadanOpenFull").onclick=()=>yadakNavigate("duas");return;
  }
  if(now>=fajrAt+8*60000&&prefs.ramadanDailyEnabled){
   const weekday=localDate.getUTCDay(),titles={6:"دعای روز شنبه",0:"دعای روز یکشنبه",1:"دعای روز دوشنبه",2:"دعای روز سه‌شنبه",3:"دعای روز چهارشنبه",4:"دعای روز پنجشنبه",5:"دعای روز جمعه"};
   const index=yadakRamadanDuaByTitle(titles[weekday]);
   if(yadakRamadanShowDua(index,"دعای روز · پس از اذان صبح","🤲 "+titles[weekday]))return;
  }
  panel.hidden=false;$("zejRamadanStatus").textContent=prefs.saharEnabled?"دعای سحر در "+faNum(prefs.saharLead)+" دقیقه پایانی پیش از اذان صبح نمایش داده می‌شود.":"نمایش دعای سحر خاموش است.";
  $("zejRamadanTitle").textContent="🌙 همراه رمضان";$("zejRamadanArabic").textContent="";$("zejRamadanMeaning").textContent="";$("zejRamadanSource").textContent="";$("zejRamadanOpenFull").onclick=()=>yadakNavigate("duas");return;
 }
 if(prefs.ordinaryDailyEnabled){
  const weekday=localDate.getUTCDay(),titles={6:"دعای روز شنبه",0:"دعای روز یکشنبه",1:"دعای روز دوشنبه",2:"دعای روز سه‌شنبه",3:"دعای روز چهارشنبه",4:"دعای روز پنجشنبه",5:"دعای روز جمعه"};
  const index=yadakRamadanDuaByTitle(titles[weekday]);
  if(yadakRamadanShowDua(index,"دعای روزانه · خارج از ماه رمضان","🤲 "+titles[weekday]))return;
 }
 panel.hidden=true;
}
yadakRamadanBindSettings();
const zejOriginalNavigate=window.yadakNavigate;
if(typeof zejOriginalNavigate==="function"&&!zejOriginalNavigate.__zejRamadanDuaLoad){
 const zejNavigateWithDuaLoad=function(view){const result=zejOriginalNavigate.apply(this,arguments);if(view==="duas"||view==="quran")yadakRamadanEnsureDuaLibrary();return result;};
 zejNavigateWithDuaLoad.__zejRamadanDuaLoad=true;window.yadakNavigate=zejNavigateWithDuaLoad;
}
yadakRamadanTick();
setInterval(yadakRamadanTick,30000);
"""
if 'ZEJ_RAMADAN_LAYER_132' not in h:
    anchor='function zejInitHeader(){'
    if h.count(anchor)!=1: raise SystemExit("JS insertion anchor missing or ambiguous")
    h=h.replace(anchor,js+"\n/* ZEJ_RAMADAN_LAYER_132 */\n"+anchor,1)

p.write_text(h,encoding="utf-8")

# Static checks: expected UI, settings, and safe separation from native adhan services.
for token in ['id="zejRamadanPanel"','id="zejSaharEnabled"','id="zejSaharLead"','id="zejRamadanDailyEnabled"','id="zejOrdinaryDailyEnabled"','ZEJ_RAMADAN_LAYER_132','yadakRamadanTick','yadakPrayerComputeForDate']:
    if token not in h: raise SystemExit("Missing Ramadan feature token: "+token)
if 'scheduleFajrReminder(' in js or 'cancelFajrReminder(' in js or 'YadakNative' in js:
    raise SystemExit("Ramadan layer must not alter native adhan/alarm scheduling")
print("ZEJ_RAMADAN_DUA_DISPLAY_AND_SETTINGS_CATEGORIES_READY")
print("RAMADAN_SAHAR_5_10_15_MINUTES; DEFAULT_10")
print("ORDINARY_DAILY_DUA_DEFAULT_OFF; PRAYER_COUNTDOWN_UNCHANGED")
print("NATIVE_ADHAN_AND_ALARM_FILES_NOT_TOUCHED")
