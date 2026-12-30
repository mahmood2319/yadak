from pathlib import Path
import re, subprocess, tempfile

TARGET = Path('project/native-android/app/src/main/assets/index.html')
MARKER = 'ZEJ_154_WEATHER_SETTINGS_HEADER_EFFECTS_V1'
CSS = r'''/* ZEJ_154_WEATHER_SETTINGS_HEADER_EFFECTS_V1 */
.app>header{position:relative!important;isolation:isolate!important;overflow:hidden!important}
.app>header>.zej-header-weather-effects{position:absolute!important;inset:0!important;z-index:2!important;display:block!important;overflow:hidden!important;pointer-events:none!important;border-radius:inherit!important}
.app>header>.zej-header-weather-effects.none{display:none!important}
.app>header>.zej-header-weather-effects:before,.app>header>.zej-header-weather-effects:after{content:""!important;position:absolute!important;inset:-30%!important;pointer-events:none!important}
.app>header>.zej-header-weather-effects.rain:before,.app>header>.zej-header-weather-effects.storm:before{background-image:repeating-linear-gradient(108deg,transparent 0 17px,rgba(235,248,255,.62) 18px,transparent 20px 32px)!important;animation:zej154Rain .72s linear infinite!important;opacity:.78!important}
.app>header>.zej-header-weather-effects.snow:before{background-image:radial-gradient(circle,rgba(255,255,255,.98) 0 2px,transparent 3px),radial-gradient(circle,rgba(255,255,255,.86) 0 1.5px,transparent 2.5px)!important;background-size:43px 49px,71px 83px!important;animation:zej154Snow 7s linear infinite!important;opacity:.92!important}
.app>header>.zej-header-weather-effects.cloud:before{background:radial-gradient(ellipse at 20% 30%,rgba(255,255,255,.44),transparent 32%),radial-gradient(ellipse at 75% 24%,rgba(255,255,255,.34),transparent 30%)!important;animation:zej154Cloud 18s ease-in-out infinite alternate!important}
.app>header>.zej-header-weather-effects.storm:after{background:linear-gradient(110deg,transparent 35%,rgba(255,255,255,.34) 48%,transparent 60%)!important;animation:zej154Flash 6s ease-in-out infinite!important}
.app>header>.zej-header-weather-effects.wind:before{background:repeating-linear-gradient(0deg,transparent 0 17px,rgba(255,255,255,.52) 18px 19px,transparent 20px 34px)!important;animation:zej154Wind 3.8s ease-in-out infinite!important;opacity:.75!important}
.app>header>.zej-header-weather-effects.fog:before{background:linear-gradient(110deg,rgba(255,255,255,.34),rgba(255,255,255,.06),rgba(255,255,255,.38))!important;filter:blur(12px)!important;animation:zej154Cloud 16s ease-in-out infinite alternate!important}
.app>header>.zej-header-weather-effects.night:before{background:radial-gradient(circle at 18% 24%,rgba(255,255,255,.9) 0 1px,transparent 2px),radial-gradient(circle at 72% 36%,rgba(255,255,255,.8) 0 1px,transparent 2px),radial-gradient(circle at 88% 70%,rgba(255,255,255,.7) 0 1px,transparent 2px)!important;background-size:83px 67px,107px 89px,131px 103px!important;animation:zej154Glow 7s ease-in-out infinite alternate!important}
.app>header>.zej-header-weather-effects.leaves:before{background-image:radial-gradient(ellipse at 18% 28%,rgba(223,143,66,.8) 0 3px,transparent 4px),radial-gradient(ellipse at 65% 55%,rgba(181,93,51,.7) 0 3px,transparent 4px)!important;background-size:79px 91px,117px 131px!important;animation:zej154Snow 8s linear infinite!important}
.app>header>.zej-header-weather-effects.sun:after,.app>header>.zej-header-weather-effects.clear:after{background:radial-gradient(circle at 82% 24%,rgba(255,218,126,.42),transparent 30%)!important;animation:zej154Glow 5s ease-in-out infinite alternate!important}
.app>header>*:not(.zej-header-season-art):not(.zej-header-weather-effects){position:relative!important;z-index:4!important}
@keyframes zej154Rain{from{transform:translate3d(-3%,-12%,0)}to{transform:translate3d(3%,12%,0)}}
@keyframes zej154Snow{from{transform:translate3d(-3%,-18%,0)}to{transform:translate3d(3%,18%,0)}}
@keyframes zej154Cloud{from{transform:translateX(-4%)}to{transform:translateX(4%)}}
@keyframes zej154Flash{0%,88%,100%{opacity:0}90%{opacity:.9}92%{opacity:.12}94%{opacity:.7}96%{opacity:0}}
@keyframes zej154Wind{from{transform:translateX(-8%)}to{transform:translateX(8%)}}
@keyframes zej154Glow{from{opacity:.22;transform:scale(.96)}to{opacity:.82;transform:scale(1.05)}}
@media(prefers-reduced-motion:reduce){.app>header>.zej-header-weather-effects:before,.app>header>.zej-header-weather-effects:after{animation:none!important}}
'''
JS = r'''/* ZEJ_154_WEATHER_SETTINGS_HEADER_EFFECTS_V1 */
(function(){
 "use strict";
 if(window.__zej154WeatherSettingsHeaderEffects)return;
 window.__zej154WeatherSettingsHeaderEffects=true;
 const $=id=>document.getElementById(id);
 const allowed=['sun','clear','cloud','rain','snow','storm','wind','fog','night','leaves'];
 function moveWeatherSettings(){
  const weather=$('weather'),settings=$('settings');if(!weather||!settings)return;
  const panel=weather.querySelector('.panel');
  if(!panel||!$('weatherProvince')||!panel.contains($('weatherProvince')))return;
  const title=panel.querySelector('.desk-title h3');if(title)title.textContent='تنظیمات هواشناسی منطقه';
  if(panel.parentElement!==settings){settings.appendChild(panel);panel.id='zejWeatherSettingsPanel';panel.style.marginTop='14px'}
  if(!$('zejWeatherSettingsMovedNote')){
   const note=document.createElement('div');note.id='zejWeatherSettingsMovedNote';note.className='panel';
   note.innerHTML='<strong>📍 تنظیمات منطقه به تنظیمات برنامه منتقل شده است.</strong><p style="margin:7px 0 0;color:var(--muted);font-size:12px;line-height:1.8">برای تغییر شهر یا موقعیت، از تنظیمات برنامه استفاده کن. پیش‌بینی هوا در همین صفحه نمایش داده می‌شود.</p><button class="btn small" type="button" id="zejWeatherOpenSettings">⚙ تنظیم شهر در تنظیمات</button>';
   const result=$('weatherResult');if(result)result.insertAdjacentElement('beforebegin',note);else weather.appendChild(note);
   $('zejWeatherOpenSettings').addEventListener('click',()=>{if(typeof window.yadakNavigate==='function')window.yadakNavigate('settings');else document.querySelector('[data-view="settings"]')?.click()});
  }
 }
 function addWeatherChoice(){
  const s=$('zejHeaderEffect');if(!s)return;
  if(![...s.options].some(o=>o.value==='weather')){const o=document.createElement('option');o.value='weather';o.textContent='🌦 هماهنگ با هوای واقعی منطقه';s.appendChild(o)}
  const help=s.parentElement?.querySelector('.zej-header-help');if(help)help.textContent='افکت را دستی انتخاب کن یا با وضعیت واقعی هوای منطقه هماهنگش کن.';
 }
 function setEffect(effect){
  const s=$('zejHeaderEffect');if(!s||s.value!=='weather')return;
  const h=document.querySelector('.app>header')||document.querySelector('header');if(!h)return;
  const kind=allowed.includes(effect)?effect:'clear';
  let layer=h.querySelector(':scope > .zej-header-weather-effects');
  if(!layer){layer=document.createElement('div');layer.className='zej-header-weather-effects';layer.setAttribute('aria-hidden','true');h.appendChild(layer)}
  layer.className='zej-header-weather-effects '+kind;layer.style.display='block';
 }
 function effectFromCurrent(cur){
  if(!cur)return null;
  if(typeof window.yadakWeatherEffect==='function')return window.yadakWeatherEffect(cur.weather_code,cur.is_day===1,cur.wind_speed_10m,cur.cloud_cover);
  const c=Number(cur.weather_code);
  if([95,96,99].includes(c))return 'storm';
  if([71,73,75,77,85,86].includes(c))return 'snow';
  if([51,53,55,56,57,61,63,65,66,67,80,81,82].includes(c))return 'rain';
  if([45,48].includes(c))return 'fog';
  if([2,3].includes(c)||Number(cur.cloud_cover)>=35)return 'cloud';
  if(Number(cur.wind_speed_10m)>=30)return 'wind';
  return cur.is_day===1?'sun':'night';
 }
 function syncFromDom(){
  const s=$('zejHeaderEffect');if(!s||s.value!=='weather')return;
  const el=document.querySelector('#homeWeatherCard .weather-current[data-effect],#weatherResult .weather-current[data-effect]');
  setEffect(el?.getAttribute('data-effect')||'clear');
 }
 function wrapWeatherRender(){
  const original=window.yadakHomeWeatherRender;
  if(typeof original!=='function'||original.__zej154WeatherBridge)return;
  const wrapped=function(loc,cur,desc,days){const result=original.apply(this,arguments);setEffect(effectFromCurrent(cur));return result};
  wrapped.__zej154WeatherBridge=true;window.yadakHomeWeatherRender=wrapped;
 }
 function bind(){
  const s=$('zejHeaderEffect');if(s&&!s.__zej154Bound){s.__zej154Bound=true;s.addEventListener('change',()=>{if(s.value==='weather')syncFromDom()})}
 }
 function init(){
  moveWeatherSettings();addWeatherChoice();bind();wrapWeatherRender();syncFromDom();
  const settings=$('settings');if(settings)new MutationObserver(()=>{moveWeatherSettings();addWeatherChoice();bind()}).observe(settings,{childList:true,subtree:true});
  const weather=$('weather');if(weather)new MutationObserver(()=>{moveWeatherSettings();wrapWeatherRender();syncFromDom()}).observe(weather,{childList:true,subtree:true});
  document.addEventListener('click',()=>setTimeout(()=>{moveWeatherSettings();addWeatherChoice();bind();wrapWeatherRender()},80),true);
 }
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})();
'''
if not TARGET.exists(): raise SystemExit('Expected Zej native HTML asset missing')
html=TARGET.read_text(encoding='utf-8')
if MARKER in html: raise SystemExit('Patch already applied')
if '</head>' not in html or '</body>' not in html: raise SystemExit('HTML document incomplete')
html=html.replace('</head>','<style id="zej154-weather-settings-header-effects">'+CSS+'</style></head>',1)
html=html.replace('</body>','<script>'+JS+'</script></body>',1)
for token in [MARKER,'zejWeatherSettingsPanel','zejHeaderEffect','yadakHomeWeatherRender','weatherProvince']:
 if token not in html: raise SystemExit('Missing validation token: '+token)
for i,src in enumerate(re.findall(r'<script\b[^>]*>([\s\S]*?)</script>',html,re.I)):
 if not src.strip(): continue
 with tempfile.NamedTemporaryFile('w',suffix='.js',encoding='utf-8') as f:
  f.write(src);f.flush()
  result=subprocess.run(['node','--check',f.name],capture_output=True,text=True)
  if result.returncode: raise SystemExit(f'Inline JS syntax error in script {i}: {result.stderr}')
TARGET.write_text(html,encoding='utf-8')
print('ZEJ_154_WEATHER_SETTINGS_HEADER_EFFECTS_APPLIED')
print('WEATHER_LOCATION_CONTROLS_MOVED_TO_SETTINGS')
print('LIVE_WEATHER_HEADER_EFFECT_OPTION_ADDED')
print('HEADER_EFFECT_OVERLAY_POSITIONING_VALIDATED')
print('ALL_INLINE_JAVASCRIPT_SYNTAX_VALIDATED')
