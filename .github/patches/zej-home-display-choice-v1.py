from pathlib import Path
import re

p = Path("project/native-android/app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")
if 'id="homeDisplayMode"' in s:
    print("HOME_DISPLAY_CHOICE_ALREADY_PRESENT")
    raise SystemExit(0)

settings_anchor = '<div class="field" style="margin-top:18px"><h3 style="font-size:15px;margin-bottom:8px">🌦 اسلایدر طبیعت متحرک</h3>'
settings_ui = '''<div class="field" style="margin-top:16px"><label for="homeDisplayMode">نمای دلخواه صفحهٔ اصلی</label><select id="homeDisplayMode" onchange="yadakHomeDisplaySet(this.value)"><option value="seasons">🌸 چهار فصل (پیش‌فرض)</option><option value="weather">🌤 هواشناسی منطقهٔ من</option></select><small style="display:block;color:var(--muted);margin-top:6px;line-height:1.8">هر زمان خواستی می‌توانی بین منظرهٔ چهار فصل و وضعیت واقعی هوای شهر انتخاب‌شده جابه‌جا شوی.</small></div>'''
if s.count(settings_anchor) != 1:
    raise SystemExit("Season settings anchor missing or ambiguous")
s = s.replace(settings_anchor, settings_ui + settings_anchor, 1)

home_anchor = '</section>\n<p id="todayGreeting" class="season-greeting">'
home_card = '''</section>
 <section id="homeWeatherCard" class="home-weather-card" style="display:none" aria-live="polite">
  <div class="home-weather-empty"><strong>🌤 هواشناسی منطقهٔ انتخاب‌شده</strong><span>برای نمایش وضعیت هوا، شهر را در بخش هواشناسی انتخاب کن.</span><button class="btn small" type="button" onclick="yadakNavigate('weather')">انتخاب شهر و مشاهدهٔ هوا</button></div>
 </section>
<p id="todayGreeting" class="season-greeting">'''
if s.count(home_anchor) != 1:
    raise SystemExit("Home slider insertion anchor missing or ambiguous")
s = s.replace(home_anchor, home_card, 1)

css = r'''<style id="zej-home-display-choice">
.home-weather-card{margin:0 0 15px;direction:rtl}
.home-weather-card .weather-current{min-height:112px;padding:15px 18px;border:1px solid rgba(255,255,255,.45);box-shadow:0 8px 24px rgba(48,65,75,.10)}
.home-weather-card .weather-temp{font-size:clamp(34px,9vw,48px);font-weight:900;line-height:1.1}
.home-weather-card .home-weather-meta{display:flex;flex-wrap:wrap;gap:8px;margin-top:9px}
.home-weather-card .home-weather-meta span{font-size:11px;padding:5px 9px;border-radius:20px;background:var(--surface);color:var(--muted)}
.home-weather-empty{display:flex;flex-direction:column;align-items:flex-start;gap:9px;padding:17px;border-radius:20px;background:linear-gradient(125deg,#e7f2f4,#f8edda);color:#43545b;box-shadow:0 7px 22px rgba(54,73,78,.09)}
.home-weather-empty span{font-size:12px;line-height:1.8}
.season-slider{border:1px solid rgba(255,255,255,.55);box-shadow:0 10px 28px rgba(66,49,35,.17);overflow:hidden}
.season-slider:after{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,rgba(18,30,35,.02) 35%,rgba(18,25,29,.48) 100%);z-index:2}
.season-caption{z-index:3!important;padding:14px 16px!important;text-shadow:0 2px 8px rgba(0,0,0,.4)}
.season-caption strong{font-size:16px;letter-spacing:-.2px}
.season-caption small{font-size:11px;opacity:.96}
.season-dots{z-index:4!important}
@media(prefers-reduced-motion:reduce){.season-slider *,.home-weather-card *{animation:none!important;transition:none!important}}
</style>'''
if '</head>' not in s:
    raise SystemExit("HTML head closing tag missing")
s = s.replace('</head>', css + '\n</head>', 1)

helpers = r'''
const ZEJ_HOME_DISPLAY_KEY="zej_home_display_mode_v1";
function yadakHomeDisplayMode(){try{return localStorage.getItem(ZEJ_HOME_DISPLAY_KEY)==="weather"?"weather":"seasons"}catch(e){return "seasons"}}
function yadakHomeWeatherMessage(message){
 const card=$("homeWeatherCard");if(!card)return;
 card.innerHTML='<div class="home-weather-empty"><strong>🌤 هواشناسی منطقهٔ انتخاب‌شده</strong><span>'+message+'</span><button class="btn small" type="button" onclick="yadakNavigate(&quot;weather&quot;)">انتخاب شهر و مشاهدهٔ هوا</button></div>';
}
function yadakHomeWeatherRender(loc,cur,desc,days){
 const card=$("homeWeatherCard");if(!card)return;
 const effect=typeof yadakWeatherEffect==="function"?yadakWeatherEffect(cur.weather_code,cur.is_day===1):"cloud";
 const max=days?.temperature_2m_max?.[0],min=days?.temperature_2m_min?.[0];
 card.innerHTML='<div class="weather-current" data-effect="'+effect+'"><div><div style="font-size:11px;font-weight:800;opacity:.78">هوای '+loc.name+'</div><div class="weather-temp">'+yadakWeatherNum(cur.temperature_2m)+'°</div><b>'+desc[0]+'</b><div style="font-size:11px;margin-top:5px">احساس‌شده '+yadakWeatherNum(cur.apparent_temperature)+'°</div></div><div style="font-size:55px;line-height:1">'+desc[1]+'</div></div><div class="home-weather-meta"><span>بیشینه '+yadakWeatherNum(max)+'°</span><span>کمینه '+yadakWeatherNum(min)+'°</span><span>رطوبت '+yadakWeatherNum(cur.relative_humidity_2m)+'٪</span><span>باد '+yadakWeatherNum(cur.wind_speed_10m)+' km/h</span></div>';
}
function yadakHomeDisplayApply(){
 const mode=yadakHomeDisplayMode(),slider=$("seasonSlider"),weather=$("homeWeatherCard"),select=$("homeDisplayMode");
 if(slider)slider.style.display=mode==="seasons"?"":"none";
 if(weather)weather.style.display=mode==="weather"?"":"none";
 if(select&&select.value!==mode)select.value=mode;
 yadakSeasonTimerSync();
}
function yadakHomeDisplaySet(mode){
 const chosen=mode==="weather"?"weather":"seasons";
 try{localStorage.setItem(ZEJ_HOME_DISPLAY_KEY,chosen)}catch(e){}
 yadakHomeDisplayApply();
 if(chosen==="weather"){
  const loc=typeof yadakWeatherReadLocation==="function"?yadakWeatherReadLocation():null;
  if(loc&&!yadakWeatherHasData)yadakWeatherRefresh();
  else if(!loc)yadakHomeWeatherMessage("هنوز شهری انتخاب نشده است. ابتدا شهر یا منطقهٔ موردنظرت را در هواشناسی انتخاب کن.");
 }
}
function yadakHomeDisplayInit(){
 const select=$("homeDisplayMode");if(select)select.value=yadakHomeDisplayMode();
 yadakHomeDisplayApply();
 if(yadakHomeDisplayMode()==="weather"){
  const loc=typeof yadakWeatherReadLocation==="function"?yadakWeatherReadLocation():null;
  if(loc&&!yadakWeatherHasData)yadakWeatherRefresh();
  else if(!loc)yadakHomeWeatherMessage("هنوز شهری انتخاب نشده است. ابتدا شهر یا منطقهٔ موردنظرت را در هواشناسی انتخاب کن.");
 }
}
function yadakSeasonTimerSync(){
 const shouldRun=$("home")?.classList.contains("active")&&yadakHomeDisplayMode()==="seasons";
 if(!shouldRun){if(yadakSeasonTimer){clearInterval(yadakSeasonTimer);yadakSeasonTimer=null;}return;}
 if(!yadakSeasonTimer)yadakSeasonTimer=setInterval(()=>yadakSeasonShow(yadakSeasonIndex+1),8000);
}
'''
anchor = 'let yadakSeasonIndex=0,yadakSeasonTimer=null;'
if s.count(anchor) != 1:
    raise SystemExit("Season timer declaration missing or ambiguous")
s = s.replace(anchor, helpers + '\n' + anchor, 1)

old_init = '''function yadakSeasonInit(){
 const p=jParts(new Date()),m=Number(p?.m||1),seasonIndex=m<=3?0:m<=6?1:m<=9?2:3;
 yadakSeasonShow(seasonIndex);
 document.querySelectorAll("#seasonDots button").forEach(b=>b.addEventListener("click",()=>{yadakSeasonShow(Number(b.dataset.seasonIndex)||0);if(yadakSeasonTimer)clearInterval(yadakSeasonTimer);yadakSeasonTimer=setInterval(()=>yadakSeasonShow(yadakSeasonIndex+1),8000)}));
 if(yadakSeasonTimer)clearInterval(yadakSeasonTimer);
 yadakSeasonTimer=setInterval(()=>yadakSeasonShow(yadakSeasonIndex+1),8000);
}'''
new_init = '''function yadakSeasonInit(){
 const p=jParts(new Date()),m=Number(p?.m||1),seasonIndex=m<=3?0:m<=6?1:m<=9?2:3;
 yadakSeasonShow(seasonIndex);
 document.querySelectorAll("#seasonDots button").forEach(b=>b.addEventListener("click",()=>{yadakSeasonShow(Number(b.dataset.seasonIndex)||0);yadakSeasonTimerSync()}));
 yadakSeasonTimerSync();
}'''
if s.count(old_init) != 1:
    raise SystemExit("Season init block changed; refusing unsafe replacement")
s = s.replace(old_init, new_init, 1)

nav_anchor = 'document.querySelectorAll(".view").forEach(x=>x.classList.toggle("active",x.id===view));\n renderAll();'
if s.count(nav_anchor) != 1:
    raise SystemExit("Navigation lifecycle anchor missing or ambiguous")
s = s.replace(nav_anchor, 'document.querySelectorAll(".view").forEach(x=>x.classList.toggle("active",x.id===view));\n yadakSeasonTimerSync();\n renderAll();', 1)

success_anchor = 'status.textContent="پیش‌بینی به‌روز شد.";yadakWeatherHasData=true;'
if s.count(success_anchor) != 1:
    raise SystemExit("Weather success anchor missing or ambiguous")
s = s.replace(success_anchor, 'yadakHomeWeatherRender(loc,cur,desc,days);'+success_anchor, 1)

error_anchor = 'status.textContent="ارتباط با سرویس هواشناسی برقرار نشد."'
if s.count(error_anchor) != 1:
    raise SystemExit("Weather error anchor missing or ambiguous")
s = s.replace(error_anchor, 'if(yadakHomeDisplayMode()==="weather")yadakHomeWeatherMessage("دریافت اطلاعات هوا ممکن نشد؛ اتصال اینترنت را بررسی کن و دوباره تلاش کن.");'+error_anchor, 1)

startup_anchor = 'yadakSeasonInit();'
if s.count(startup_anchor) != 1:
    raise SystemExit("Season startup call missing or ambiguous")
s = s.replace(startup_anchor, 'yadakSeasonInit();yadakHomeDisplayInit();', 1)

p.write_text(s, encoding="utf-8")
print("ZEJ_HOME_DISPLAY_CHOICE_APPLIED")
print("DEFAULT_FOUR_SEASONS_AND_USER_SELECTABLE_WEATHER")
print("HOME_WEATHER_USES_EXISTING_SELECTED_LOCATION_AND_OPEN_METEO_DATA")
print("SEASON_ROTATION_ONLY_RUNS_WHILE_HOME_SEASON_MODE_IS_VISIBLE")
print("EXISTING_ALARM_ADHAN_AND_REMINDER_CODE_NOT_TOUCHED")
