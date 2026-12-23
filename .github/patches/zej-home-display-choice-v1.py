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
 const effect=yadakWeatherEffect(cur.weather_code,cur.is_day===1,cur.wind_speed_10m);
 const windy=Number(cur.wind_speed_10m)>=30?"1":"0";
 const max=days?.temperature_2m_max?.[0],min=days?.temperature_2m_min?.[0];
 card.innerHTML='<div class="weather-current" data-effect="'+effect+'" data-night="'+(cur.is_day===1?"0":"1")+'" data-windy="'+windy+'"><div><div style="font-size:11px;font-weight:800;opacity:.78">هوای '+loc.name+'</div><div class="weather-temp">'+yadakWeatherNum(cur.temperature_2m)+'°</div><b>'+desc[0]+'</b><div style="font-size:11px;margin-top:5px">احساس‌شده '+yadakWeatherNum(cur.apparent_temperature)+'°</div></div><div style="font-size:55px;line-height:1">'+yadakWeatherIcon(cur.weather_code,cur.is_day===1)+'</div></div><div class="home-weather-meta"><span>بیشینه '+yadakWeatherNum(max)+'°</span><span>کمینه '+yadakWeatherNum(min)+'°</span><span>رطوبت '+yadakWeatherNum(cur.relative_humidity_2m)+'٪</span><span>باد '+yadakWeatherNum(cur.wind_speed_10m)+' km/h</span></div>';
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
  if(loc)yadakWeatherRefresh();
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

new_init = '''function yadakSeasonInit(){
 yadakHomeDisplayInit();
 const p=jParts(new Date()),m=Number(p?.m||1),seasonIndex=m<=3?0:m<=6?1:m<=9?2:3;
 yadakSeasonShow(seasonIndex);
 document.querySelectorAll("#seasonDots button").forEach(b=>b.addEventListener("click",()=>{yadakSeasonShow(Number(b.dataset.seasonIndex)||0);yadakSeasonTimerSync()}));
 yadakSeasonTimerSync();
}'''
season_init_pattern = re.compile(r"function yadakSeasonInit\(\)\s*\{.*?\n\}", re.S)
season_init_matches = list(season_init_pattern.finditer(s))
if len(season_init_matches) != 1:
    raise SystemExit(f"Expected one season init function, found {len(season_init_matches)}")
m = season_init_matches[0]
s = s[:m.start()] + new_init + s[m.end():]

nav_pattern = re.compile(r'(document\.querySelectorAll\("\.view"\)\.forEach\(x=>x\.classList\.toggle\("active",x\.id===view\)\);)')
nav_matches = list(nav_pattern.finditer(s))
if len(nav_matches) != 1:
    raise SystemExit(f"Navigation lifecycle anchor expected once, found {len(nav_matches)}")
nav_match = nav_matches[0]
s = s[:nav_match.end()] + '\n yadakSeasonTimerSync();' + s[nav_match.end():]
# Connect successful weather fetches and failures to the home card.
weather_success = '  status.textContent="پیش‌بینی به‌روز شد.";yadakWeatherHasData=true;'
if 'if(yadakHomeDisplayMode()==="weather")yadakHomeWeatherRender(loc,cur,desc,days);' not in s:
    if weather_success not in s: raise SystemExit("Weather success anchor missing")
    s = s.replace(weather_success, '  if(yadakHomeDisplayMode()==="weather")yadakHomeWeatherRender(loc,cur,desc,days);\n' + weather_success, 1)
weather_error = 'status.textContent="ارتباط با سرویس هواشناسی برقرار نشد."}'
if 'if(yadakHomeDisplayMode()==="weather")yadakHomeWeatherMessage' not in s:
    if weather_error not in s: raise SystemExit("Weather error anchor missing")
    s = s.replace(weather_error, 'if(yadakHomeDisplayMode()==="weather")yadakHomeWeatherMessage("دریافت اطلاعات این منطقه ناموفق بود. اتصال اینترنت را بررسی کن و دوباره تلاش کن.");' + weather_error, 1)
# Weather effect mapping follows Open-Meteo weather codes; wind is an additional overlay.
icon_helper = 'function yadakWeatherIcon(code,isDay){code=Number(code);if(code===0)return isDay?"☀️":"🌙";if(code===1)return isDay?"🌤️":"🌙";if(code===2)return isDay?"⛅":"☁️";if(code===3)return "☁️";if([45,48].includes(code))return "🌫️";if([51,53,55,56,57].includes(code))return isDay?"🌦️":"🌧️";if([61,63,65,66,67,80,81,82].includes(code))return "🌧️";if([71,73,75,77,85,86].includes(code))return "❄️";if([95,96,99].includes(code))return "⛈️";return isDay?"🌤️":"☁️🌙"}'
effect_helper = 'function yadakWeatherEffect(code,isDay,wind){if([95,96,99].includes(Number(code)))return "storm";if([71,73,75,77,85,86].includes(Number(code)))return "snow";if([51,53,55,56,57,61,63,65,66,67,80,81,82].includes(Number(code)))return "rain";if([45,48].includes(Number(code)))return "fog";if(Number(wind)>=30)return "wind";if([2,3].includes(Number(code)))return "cloud";return isDay?"sun":"night"}'
if "function yadakWeatherIcon(code,isDay)" not in s:
    at=s.find("function yadakWeatherNum(n)")
    if at<0: raise SystemExit("Weather icon helper insertion point missing")
    s=s[:at]+icon_helper+"\n"+s[at:]
if "function yadakWeatherEffect(code,isDay,wind)" not in s:
    marker = "function yadakWeatherNum(n)"
    if marker not in s: raise SystemExit("Weather effect helper insertion point missing")
    s = s.replace(marker, effect_helper + "\n" + marker, 1)
weather_css = r'''<style id="zej-weather-motion-v2">
.weather-current{position:relative;isolation:isolate;overflow:hidden;border-radius:20px;padding:18px 14px;background:linear-gradient(135deg,#dcecf2,#f8f0df);min-height:112px}
.weather-current>*{position:relative;z-index:3}
.weather-current:before,.weather-current:after{content:"";position:absolute;inset:-8%;z-index:1;pointer-events:none;opacity:.7}
.weather-current:before{background-repeat:repeat;mix-blend-mode:screen}
.weather-current[data-night="1"]{background:linear-gradient(145deg,#071426 0%,#142b49 52%,#263d5a 100%)!important;color:#f5f2df}
.weather-current[data-night="1"][data-effect="night"]:before{background-image:radial-gradient(circle,#fff 0 1px,transparent 1.8px),radial-gradient(circle,#dceaff 0 1px,transparent 1.8px),radial-gradient(circle,#fff 0 1.3px,transparent 2px);background-size:47px 43px,71px 61px,103px 89px;background-position:5px 8px,26px 19px,44px 2px;background-repeat:repeat;opacity:.82;mix-blend-mode:screen;animation:zejNightStars 9s ease-in-out infinite alternate}
.weather-current[data-night="1"][data-effect="rain"]:before{background-image:repeating-linear-gradient(108deg,transparent 0 18px,#b9d8ee88 19px 20px,transparent 21px 37px);background-size:auto;background-repeat:repeat}
.weather-current[data-night="1"][data-effect="snow"]:before{background-image:radial-gradient(circle,#fff 0 2px,transparent 2.8px),radial-gradient(circle,#e8f7ff 0 1.4px,transparent 2px);background-size:39px 47px,57px 63px;background-repeat:repeat}
.weather-current[data-night="1"][data-effect="cloud"]{background:linear-gradient(145deg,#091321 0%,#182638 55%,#26364a 100%)!important}.weather-current[data-night="1"][data-effect="cloud"]:before{background-image:radial-gradient(ellipse at 75% 42%,#9fb0c5aa 0 34px,transparent 65px),radial-gradient(ellipse at 91% 57%,#647b95aa 0 34px,transparent 67px);background-size:auto,auto;background-repeat:no-repeat,no-repeat;opacity:.9}
.weather-current[data-night="1"][data-effect="fog"]:before{background-image:repeating-linear-gradient(0deg,transparent 0 18px,#8294a788 19px 25px,transparent 26px 43px);opacity:.35}
.weather-current[data-night="1"][data-effect="storm"]:before{background-image:radial-gradient(ellipse at 76% 32%,#8998a966 0 36px,transparent 69px),linear-gradient(110deg,transparent 30%,#c7d7e255 52%,transparent 68%)}
.weather-current[data-night="1"][data-effect="storm"]{background:linear-gradient(145deg,#050b18,#18263c 58%,#34465b)!important}
@keyframes zejNightStars{to{opacity:.68;background-position:center,14px 14px,18px 26px,51px 9px}}
.weather-current[data-effect="sun"]{background:linear-gradient(125deg,#f9d98e,#f6efcf 62%,#dcebf0)}
.weather-current[data-effect="sun"]:before{background:radial-gradient(circle at 82% 28%,#fff5b8 0 24px,#ffd36a88 25px,transparent 76px);animation:zejWeatherGlow 7s ease-in-out infinite alternate}
.weather-current[data-effect="cloud"]{background:linear-gradient(125deg,#cbdbe3,#edf0e9)}
.weather-current[data-effect="cloud"]:before{background:radial-gradient(ellipse at 78% 38%,#fff 0 35px,transparent 65px),radial-gradient(ellipse at 91% 55%,#d8e4eb 0 36px,transparent 66px),radial-gradient(ellipse at 62% 66%,#f8fbfc 0 26px,transparent 56px);animation:zejWeatherCloud 18s ease-in-out infinite alternate}
.weather-current[data-effect="rain"]{background:linear-gradient(125deg,#607f91,#b9cbd0)}
.weather-current[data-effect="rain"]:before{background:repeating-linear-gradient(108deg,transparent 0 18px,#d8f1fa99 19px 20px,transparent 21px 37px),repeating-linear-gradient(108deg,transparent 0 41px,#8ec4d566 42px 43px,transparent 44px 68px);animation:zejWeatherRain 1.65s linear infinite}
.weather-current[data-effect="snow"]{background:linear-gradient(125deg,#9bbbc9,#e7f0f0)}
.weather-current[data-effect="snow"]:before{background-image:radial-gradient(circle,#fff 0 2px,transparent 2.8px),radial-gradient(circle,#fff9 0 1.4px,transparent 2.2px),radial-gradient(circle,#e8f7ff 0 2.4px,transparent 3px);background-size:39px 47px,57px 63px,83px 91px;animation:zejWeatherSnow 10s linear infinite}
.weather-current[data-effect="storm"]{background:linear-gradient(125deg,#26394e,#586d7d 65%,#8d9da2)}
.weather-current[data-effect="storm"]:before{background:radial-gradient(ellipse at 76% 32%,#d9e3ea66 0 36px,transparent 69px),linear-gradient(110deg,transparent 30%,#c7d7e255 52%,transparent 68%);animation:zejWeatherStormCloud 8s ease-in-out infinite alternate}
.weather-current[data-effect="storm"]:after{inset:0;background:#fff;opacity:0;clip-path:polygon(71% 8%,65% 43%,73% 43%,59% 91%,63% 55%,55% 55%,66% 8%);animation:zejWeatherLightning 7.5s linear infinite}
.weather-current[data-effect="fog"]{background:linear-gradient(125deg,#9baeb3,#dce3df)}
.weather-current[data-effect="fog"]:before{background:repeating-linear-gradient(0deg,transparent 0 18px,#ffffff88 19px 25px,transparent 26px 43px);filter:blur(5px);animation:zejWeatherFog 13s ease-in-out infinite alternate}
.weather-current[data-effect="wind"]{background:linear-gradient(125deg,#c3d9d9,#eef0df)}
.weather-current[data-effect="wind"]:before{background:repeating-linear-gradient(0deg,transparent 0 17px,#fff9 18px 20px,transparent 21px 39px);animation:zejWeatherWind 5s ease-in-out infinite}
.weather-current[data-windy="1"]:after{background:repeating-linear-gradient(0deg,transparent 0 25px,#ffffff55 26px 27px,transparent 28px 54px);opacity:.55;animation:zejWeatherWind 4s ease-in-out infinite}
@keyframes zejWeatherGlow{to{opacity:.95;transform:scale(1.035)}}
@keyframes zejWeatherCloud{to{background-position:22px 4px,-18px 8px,12px -4px}}
@keyframes zejWeatherRain{to{background-position:35px 52px,-24px 70px}}
@keyframes zejWeatherSnow{to{background-position:20px 90px,-15px 105px,32px 120px}}
@keyframes zejWeatherStormCloud{to{background-position:24px 0,-12px 0}}
@keyframes zejWeatherLightning{0%,88%,90%,100%{opacity:0}88.5%,89%{opacity:.8}89.3%{opacity:.12}89.6%{opacity:.65}}
@keyframes zejWeatherFog{to{background-position:65px 0;opacity:.38}}
@keyframes zejWeatherWind{to{background-position:70px 0}}
@media(prefers-reduced-motion:reduce){.weather-current:before,.weather-current:after{animation:none!important}}
</style>'''
if 'id="zej-weather-motion-v2"' not in s:
    if "</head>" not in s: raise SystemExit("HTML head insertion point missing")
    s = s.replace("</head>", weather_css + "\n</head>", 1)
p.write_text(s, encoding="utf-8")
print("ZEJ_HOME_DISPLAY_CHOICE_APPLIED")
print("DEFAULT_FOUR_SEASONS_AND_USER_SELECTABLE_WEATHER")
print("HOME_WEATHER_USES_EXISTING_SELECTED_LOCATION_AND_OPEN_METEO_DATA")
print("SEASON_ROTATION_ONLY_RUNS_WHILE_HOME_SEASON_MODE_IS_VISIBLE")
print("EXISTING_ALARM_ADHAN_AND_REMINDER_CODE_NOT_TOUCHED")

# Trigger a rebuild for the isolated reminder-save correction; no weather logic changed.

# Rebuild trigger: reminder editor fix lives in the workflow and does not change weather behavior.

# Rebuild with the corrected HTML tail cleanup step.

# ZEJ data-driven weather correction: replace pre-existing helpers as well as inserted helpers.
html = p.read_text(encoding="utf-8")
icon_fn = 'function yadakWeatherIcon(code,isDay){code=Number(code);if(code===0)return isDay?"☀️":"🌙";if(code===1)return isDay?"🌤️":"☁️";if(code===2)return isDay?"⛅":"☁️";if(code===3)return "☁️";if([45,48].includes(code))return "🌫️";if([51,53,55,56,57].includes(code))return isDay?"🌦️":"🌧️";if([61,63,65,66,67,80,81,82].includes(code))return "🌧️";if([71,73,75,77,85,86].includes(code))return "❄️";if([95,96,99].includes(code))return "⛈️";return isDay?"🌤️":"☁️"}'
effect_fn = 'function yadakWeatherEffect(code,isDay,wind){code=Number(code);if([95,96,99].includes(code))return "storm";if([71,73,75,77,85,86].includes(code))return "snow";if([51,53,55,56,57,61,63,65,66,67,80,81,82].includes(code))return "rain";if([45,48].includes(code))return "fog";if(Number(wind)>=30)return "wind";if([1,2,3].includes(code))return "cloud";return isDay?"sun":"night"}'
for name, replacement in (("yadakWeatherIcon", icon_fn), ("yadakWeatherEffect", effect_fn)):
    pattern = re.compile(r"function " + name + r"\([^)]*\)\s*\{[^{}]*\}")
    html, count = pattern.subn(replacement, html, count=1)
    if count != 1:
        raise SystemExit("Could not safely replace existing weather helper: " + name)
# Add observed cloud cover to the Open-Meteo current request, if it uses an explicit current= field list.
html2, request_count = re.subn(r"(current=)([^&\"']+)", lambda m: m.group(1) + (m.group(2) if "cloud_cover" in m.group(2) else m.group(2) + ",cloud_cover"), html, count=1)
if request_count == 1:
    html = html2
# Surface cloud cover from the live response; absent values remain explicitly unknown (not fabricated).
old_attr = """data-windy="'+windy+'"><div>"""
new_attr = """data-windy="'+windy+'" data-cloud-cover="'+(Number.isFinite(Number(cur.cloud_cover))?Math.max(0,Math.min(100,Number(cur.cloud_cover))):"unknown")+'" style="--zej-star-opacity:'+(Number.isFinite(Number(cur.cloud_cover))?Math.max(0,1-Number(cur.cloud_cover)/100):0)+'"><div>"""
if old_attr not in html:
    raise SystemExit("Weather card attribute anchor missing; refusing partial cloud-cover update")
html = html.replace(old_attr, new_attr, 1)
# Override decorative sky layers: stars fade with observed cloud cover; no starfield on cloudy/rain/snow/fog/storm conditions.
serious_css = r'''<style id="zej-weather-data-driven-v1">
.weather-current[data-night="1"]{background:linear-gradient(180deg,#071321 0%,#101f32 58%,#1b2b40 100%)!important;color:#f3f5fa}
.weather-current[data-night="1"][data-effect="storm"]{background:linear-gradient(180deg,#030812 0%,#101b2c 65%,#26364a 100%)!important}
.weather-current[data-night="1"][data-effect="rain"],.weather-current[data-night="1"][data-effect="snow"]{background:linear-gradient(180deg,#081321 0%,#17283a 100%)!important}
.weather-current[data-night="1"][data-effect="cloud"]{background:linear-gradient(180deg,#111d2b 0%,#273748 100%)!important}
.weather-current[data-night="1"][data-effect="night"]:before{background-image:radial-gradient(circle,#fff 0 1px,transparent 1.8px),radial-gradient(circle,#dceaff 0 1px,transparent 1.8px);background-size:47px 43px,71px 61px;opacity:var(--zej-star-opacity,.9)!important}
.weather-current[data-night="1"][data-cloud-cover="unknown"]:before{opacity:0!important}
.weather-current[data-night="1"][data-cloud-cover="unknown"][data-effect="night"]:before{opacity:.35!important}
.weather-current[data-night="1"][data-effect="cloud"]:before{background-image:radial-gradient(ellipse at 75% 42%,#9fb0c5aa 0 34px,transparent 65px),radial-gradient(ellipse at 91% 57%,#647b95aa 0 34px,transparent 67px)!important;opacity:.85!important}
.weather-current[data-night="1"][data-effect="rain"]:before,.weather-current[data-night="1"][data-effect="snow"]:before,.weather-current[data-night="1"][data-effect="storm"]:before,.weather-current[data-night="1"][data-effect="fog"]:before{opacity:.7}
.weather-current[data-effect="storm"]:after{animation:zejWeatherLightning 7.5s linear infinite}
.weather-current[data-night="1"] .weather-temp{color:#fff}
</style>'''
if 'id="zej-weather-data-driven-v1"' not in html:
    html = html.replace("</head>", serious_css + "\n</head>", 1)
p.write_text(html, encoding="utf-8")
print("ZEJ_WEATHER_HELPERS_REPLACED_AND_DATA_DRIVEN_SKY_APPLIED")
if "function yadakWeatherIcon(code,isDay)" not in html or "data-cloud-cover" not in html or "id=\"zej-weather-data-driven-v1\"" not in html:
    raise SystemExit("Data-driven weather validation failed")

# 1.0.115: cloud cover is authoritative at night; remove duplicate helper declarations.
html = p.read_text(encoding="utf-8")
icon_fn = r'''function yadakMoonAppearance(lat,lon,localTime){
 const la=Number(lat),lo=Number(lon);if(!Number.isFinite(la)||!Number.isFinite(lo)||!localTime)return null;
 const d=new Date(String(localTime).replace(" ","T"));if(!Number.isFinite(d.getTime()))return null;
 const jd=d.getTime()/86400000+2440587.5,days=jd-2451543.5;
 const age=((jd-2451550.26)%29.530588853+29.530588853)%29.530588853,phase=age/29.530588853;
 const illum=(1-Math.cos(2*Math.PI*phase))/2;
 const rad=Math.PI/180,N=(125.1228-.0529538083*days)*rad,w=(318.0634+.1643573223*days)*rad,M=(115.3654+13.0649929509*days)*rad;
 const E=M+.0549*Math.sin(M)*(1+.0549*Math.cos(M)),xv=60.2666*(Math.cos(E)-.0549),yv=60.2666*Math.sqrt(1-.0549*.0549)*Math.sin(E),v=Math.atan2(yv,xv),r=Math.hypot(xv,yv),i=5.1454*rad;
 const x=r*(Math.cos(N)*Math.cos(v+w)-Math.sin(N)*Math.sin(v+w)*Math.cos(i)),y=r*(Math.sin(N)*Math.cos(v+w)+Math.cos(N)*Math.sin(v+w)*Math.cos(i)),z=r*Math.sin(v+w)*Math.sin(i);
 const lonE=Math.atan2(y,x),latE=Math.atan2(z,Math.hypot(x,y)),eps=(23.4393-3.563e-7*days)*rad;
 const ra=Math.atan2(Math.sin(lonE)*Math.cos(eps)-Math.tan(latE)*Math.sin(eps),Math.cos(lonE)),dec=Math.asin(Math.sin(latE)*Math.cos(eps)+Math.cos(latE)*Math.sin(eps)*Math.sin(lonE));
 const T=(jd-2451545)/36525,gmst=(280.46061837+360.98564736629*(jd-2451545)+.000387933*T*T-T*T*T/38710000)*rad,ha=gmst+lo*rad-ra,obs=la*rad;
 const alt=Math.asin(Math.sin(obs)*Math.sin(dec)+Math.cos(obs)*Math.cos(dec)*Math.cos(ha))/rad;
 if(alt<=4||illum<.045)return null;
 const idx=Math.floor(phase*8+.5)%8,wax=phase<.5;
 return (wax?["🌑","🌒","🌓","🌔","🌕","🌖","🌗","🌘"][idx]:["🌑","🌒","🌓","🌔","🌕","🌖","🌗","🌘"][idx]);
}
function yadakWeatherIcon(code,isDay){
 const cloudCover=arguments[2],lat=arguments[3],lon=arguments[4],localTime=arguments[5],c=Number(cloudCover),known=Number.isFinite(c);code=Number(code);
 if(!isDay&&known&&c>=30)return "☁️";
 if(code===0||code===1){if(isDay)return code===0?"☀️":"🌤️";return yadakMoonAppearance(lat,lon,localTime)||"✨";}
 if(code===2)return isDay?"⛅":"☁️";if(code===3)return "☁️";if([45,48].includes(code))return "🌫️";
 if([51,53,55,56,57].includes(code))return isDay?"🌦️":"🌧️";
 if([61,63,65,66,67,80,81,82].includes(code))return "🌧️";
 if([71,73,75,77,85,86].includes(code))return "❄️";if([95,96,99].includes(code))return "⛈️";
 return isDay?"🌤️":"☁️";
}'''
effect_fn = 'function yadakWeatherEffect(code,isDay,wind){const cloudCover=arguments[3];code=Number(code);const c=Number(cloudCover),known=Number.isFinite(c);if([95,96,99].includes(code))return "storm";if([71,73,75,77,85,86].includes(code))return "snow";if([51,53,55,56,57,61,63,65,66,67,80,81,82].includes(code))return "rain";if([45,48].includes(code))return "fog";if(known&&c>=35)return "cloud";if([2,3].includes(code))return "cloud";if(Number(wind)>=30)return "wind";return isDay?"sun":"night"}'
for name, replacement in (("yadakWeatherIcon", icon_fn), ("yadakWeatherEffect", effect_fn)):
    pattern = re.compile(r"function " + name + r"\([^)]*\)\s*\{[^{}]*\}")
    matches = list(pattern.finditer(html))
    if not matches:
        raise SystemExit("Weather helper missing during authoritative cloud-cover repair: " + name)
    pieces = []
    cursor = 0
    for i, match in enumerate(matches):
        pieces.append(html[cursor:match.start()])
        pieces.append(replacement if i == 0 else "")
        cursor = match.end()
    pieces.append(html[cursor:])
    html = "".join(pieces)

old_effect = 'const effect=yadakWeatherEffect(cur.weather_code,cur.is_day===1,cur.wind_speed_10m);'
new_effect = 'const effect=yadakWeatherEffect(cur.weather_code,cur.is_day===1,cur.wind_speed_10m,cur.cloud_cover);'
if old_effect in html:
    html = html.replace(old_effect, new_effect, 1)
old_icon = 'yadakWeatherIcon(cur.weather_code,cur.is_day===1)'
new_icon = 'yadakWeatherIcon(cur.weather_code,cur.is_day===1,cur.cloud_cover,loc.lat,loc.lon,cur.time)'
html = html.replace(old_icon, new_icon)

old_main = ''''<div class="weather-current" data-effect="'+yadakWeatherEffect(cur.weather_code,cur.is_day===1)+'"><div>'''
new_main = ''''<div class="weather-current" data-effect="'+yadakWeatherEffect(cur.weather_code,cur.is_day===1,cur.wind_speed_10m,cur.cloud_cover)+'" data-night="'+(cur.is_day===1?"0":"1")+'" data-cloud-cover="'+(Number.isFinite(Number(cur.cloud_cover))?Math.max(0,Math.min(100,Number(cur.cloud_cover))):"unknown")+'" style="--zej-star-opacity:'+(Number.isFinite(Number(cur.cloud_cover))?Math.max(0,1-Number(cur.cloud_cover)/100):0)+'"><div>'''
if old_main in html:
    html = html.replace(old_main, new_main, 1)
old_main_icon = ''''<div style="font-size:62px">'+desc[1]+'</div></div><div class="stats">'''
new_main_icon = ''''<div style="font-size:62px">'+yadakWeatherIcon(cur.weather_code,cur.is_day===1,cur.cloud_cover,loc.lat,loc.lon,cur.time)+'</div></div><div class="stats">'''
if old_main_icon in html:
    html = html.replace(old_main_icon, new_main_icon, 1)

satellite_helpers = r"""
function yadakSatelliteImageUrl(loc){
 const lat=Number(loc.lat),lon=Number(loc.lon);
 if(!Number.isFinite(lat)||!Number.isFinite(lon)||lat < -77||lat > 77||lon < -77||lon > 77)return "";
 const p=new URLSearchParams({SERVICE:"WMS",VERSION:"1.1.1",REQUEST:"GetMap",LAYERS:"mtg_fd:rgb_geocolour",STYLES:"",SRS:"EPSG:4326",BBOX:(lon-2.0)+","+(lat-1.4)+","+(lon+2.0)+","+(lat+1.4),WIDTH:"640",HEIGHT:"420",FORMAT:"image/png"});
 return "https://view.eumetsat.int/geoserver/wms?"+p.toString();
}
function yadakSatelliteCard(loc){
 const url=yadakSatelliteImageUrl(loc);
 if(!url)return '<div class="zej-satellite-note">تصویر ماهواره‌ای برای این محدوده در سرویس انتخاب‌شده پوشش ندارد.</div>';
 return '<section class="zej-satellite-card"><div class="zej-satellite-head"><strong>تصویر ماهواره‌ای منطقه</strong><span>EUMETSAT · Meteosat</span></div><a href="https://view.eumetsat.int/productviewer/productDetails/mtg_fd:rgb_geocolour?v=default" target="_blank" rel="noopener"><img src="'+url+'" loading="lazy" alt="آخرین تصویر ماهواره‌ای در دسترس از منطقهٔ انتخاب‌شده" onerror="this.parentNode.parentNode.innerHTML=\'<div class=&quot;zej-satellite-note&quot;>تصویر ماهواره‌ای در حال حاضر در دسترس نیست؛ دوباره کمی بعد تلاش کن.</div>\'"></a><div class="zej-satellite-foot">آخرین تصویر قابل ارائه از ماهوارهٔ Meteosat · با تأخیر پردازش ماهواره</div></section>';
}
"""
if "function yadakSatelliteImageUrl(loc)" not in html:
    marker = "async function yadakWeatherRefresh(){"
    if marker not in html:
        raise SystemExit("Weather refresh insertion point missing for satellite layer")
    html = html.replace(marker, satellite_helpers + "\n" + marker, 1)

sat_marker = '''<div class="stats"><div class="stat"><strong>'+yadakWeatherNum(cur.relative_humidity_2m)+'٪</strong><span>رطوبت</span></div><div class="stat"><strong>'+yadakWeatherNum(cur.wind_speed_10m)+'</strong><span>سرعت باد (km/h)</span></div><div class="stat"><strong>'+yadakWeatherNum(cur.precipitation)+'</strong><span>بارش (mm)</span></div></div><h3>پیش‌بینی هفت روز آینده</h3>'''
sat_replacement = '''<div class="stats"><div class="stat"><strong>'+yadakWeatherNum(cur.relative_humidity_2m)+'٪</strong><span>رطوبت</span></div><div class="stat"><strong>'+yadakWeatherNum(cur.wind_speed_10m)+'</strong><span>سرعت باد (km/h)</span></div><div class="stat"><strong>'+yadakWeatherNum(cur.precipitation)+'</strong><span>بارش (mm)</span></div></div>'+yadakSatelliteCard(loc)+'<h3>پیش‌بینی هفت روز آینده</h3>'''
if sat_marker not in html:
    raise SystemExit("Could not locate weather detail summary to attach satellite image")
html = html.replace(sat_marker, sat_replacement, 1)

satellite_css = r'''<style id="zej-eumetsat-satellite-v1">
.zej-satellite-card{margin:18px 0;padding:12px;border-radius:18px;background:var(--surface);border:1px solid var(--border);overflow:hidden}
.zej-satellite-head{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:9px}
.zej-satellite-head strong{font-size:13px}.zej-satellite-head span,.zej-satellite-foot{font-size:10px;color:var(--muted)}
.zej-satellite-card img{display:block;width:100%;height:auto;min-height:145px;max-height:230px;object-fit:cover;border-radius:12px;background:#172536}
.zej-satellite-foot{margin-top:8px;line-height:1.7}.zej-satellite-note{margin:14px 0;padding:13px;border-radius:14px;background:var(--surface);font-size:11px;color:var(--muted);line-height:1.8}
</style>'''
if 'id="zej-eumetsat-satellite-v1"' not in html:
    html = html.replace("</head>", satellite_css + "\n</head>", 1)

# The detailed weather page has its own hero panel; bind it to the same live sky and lunar visibility logic.
detail_old = '''<div class="weather-current" data-effect="'+yadakWeatherEffect(cur.weather_code,cur.is_day===1)+'"><div><div class="weather-temp">'''
detail_new = '''<div class="weather-current" data-effect="'+yadakWeatherEffect(cur.weather_code,cur.is_day===1,cur.wind_speed_10m,cur.cloud_cover)+'" data-night="'+(cur.is_day===1?"0":"1")+'" data-cloud-cover="'+(Number.isFinite(Number(cur.cloud_cover))?Math.max(0,Math.min(100,Number(cur.cloud_cover))):"unknown")+'" style="--zej-star-opacity:'+(Number.isFinite(Number(cur.cloud_cover))?Math.max(0,1-Number(cur.cloud_cover)/100):0)+'"><div><div class="weather-temp">'''
if detail_old not in html:
    raise SystemExit("Detailed weather hero panel anchor missing")
html = html.replace(detail_old, detail_new, 1)
detail_icon_old = '''<div style="font-size:62px">'+desc[1]+'</div></div><div class="stats">'''
detail_icon_new = '''<div style="font-size:62px">'+yadakWeatherIcon(cur.weather_code,cur.is_day===1,cur.cloud_cover,loc.lat,loc.lon,cur.time)+'</div></div><div class="stats">'''
if detail_icon_old not in html:
    raise SystemExit("Detailed weather hero icon anchor missing")
html = html.replace(detail_icon_old, detail_icon_new, 1)
p.write_text(html, encoding="utf-8")
print("ZEJ_CLOUD_COVER_NOW_OVERRIDES_CLEAR_SKY_AND_DUPLICATE_HELPERS_REMOVED")
print("ZEJ_WEATHER_DETAIL_AND_HOME_SHARE_CLOUD_AWARE_ICON_AND_SKY")
print("ZEJ_EUMETSAT_METEOSAT_GEOCOLOR_SATELLITE_PREVIEW_ADDED")
if html.count("function yadakWeatherEffect(") != 1 or html.count("function yadakWeatherIcon(") != 1:
    raise SystemExit("Duplicate weather helpers remain after repair")
if "yadakSatelliteImageUrl(loc)" not in html or "mtg_fd:rgb_geocolour" not in html:
    raise SystemExit("EUMETSAT satellite preview validation failed")
if 'data-cloud-cover=' not in html:
    raise SystemExit("Cloud cover is not bound to weather card")

# Trigger isolated Zej 1.0.128 owl-eye animation build; no functional change.
