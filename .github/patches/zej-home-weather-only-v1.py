from pathlib import Path
import re, subprocess, tempfile

p=Path('project/native-android/app/src/main/assets/index.html')
h=p.read_text(encoding='utf-8')
marker='ZEJ_HOME_WEATHER_ONLY_V1'
if '<style id="zej-home-weather-only">' in h:
    raise SystemExit('Weather-only patch already applied')

css=r"""
/* ZEJ_HOME_WEATHER_ONLY_V1 — scoped strictly to the home weather card. */
#homeWeatherCard .weather-current{
  position:relative!important;isolation:isolate!important;overflow:hidden!important;
  border-radius:20px!important;min-height:118px!important;
  color:#243746!important;
  background:linear-gradient(135deg,#dcecf2 0%,#f8f0df 58%,#e4edf0 100%)!important;
}
#homeWeatherCard .weather-current>*{position:relative!important;z-index:3!important}
#homeWeatherCard .weather-current:before,
#homeWeatherCard .weather-current:after{
  content:""!important;position:absolute!important;inset:-8%!important;
  pointer-events:none!important;z-index:2!important;
}
#homeWeatherCard .weather-current:before{opacity:.94!important;mix-blend-mode:screen!important;background-repeat:repeat!important}
#homeWeatherCard .weather-current:after{z-index:1!important;opacity:.45!important}
#homeWeatherCard .weather-current[data-night="1"]{
  background:linear-gradient(145deg,#061321 0%,#10243c 54%,#1c3550 100%)!important;
  color:#f3f6fb!important;border-color:#49617a!important;
}
#homeWeatherCard .weather-current[data-night="1"] .weather-temp,
#homeWeatherCard .weather-current[data-night="1"] b,
#homeWeatherCard .weather-current[data-night="1"] div{color:#f3f6fb!important}
#homeWeatherCard .weather-current[data-night="1"][data-effect="night"]:before{
  background-image:radial-gradient(circle,#fff 0 1px,transparent 1.8px),
    radial-gradient(circle,#dceaff 0 1px,transparent 1.8px),
    radial-gradient(circle,#fff 0 1.3px,transparent 2px)!important;
  background-size:43px 41px,67px 59px,101px 83px!important;
  background-position:5px 8px,26px 19px,44px 2px!important;
  opacity:var(--zej-star-opacity,.78)!important;
  animation:zejHomeWeatherStars 10s ease-in-out infinite alternate!important;
}
#homeWeatherCard .weather-current[data-effect="sun"]:before{
  background-image:radial-gradient(circle at 82% 27%,#ffd36a 0 23px,#ffd36a66 24px,transparent 72px)!important;
  animation:zejHomeWeatherGlow 5s ease-in-out infinite alternate!important;
}
#homeWeatherCard .weather-current[data-effect="cloud"]:before{
  background-image:radial-gradient(ellipse at 76% 37%,#fff 0 31px,transparent 63px),
    radial-gradient(ellipse at 91% 56%,#d8e4eb 0 34px,transparent 62px)!important;
  animation:zejHomeWeatherCloud 15s ease-in-out infinite alternate!important;
}
#homeWeatherCard .weather-current[data-night="1"][data-effect="cloud"]{
  background:linear-gradient(145deg,#0a1727 0%,#1b2c40 58%,#293b50 100%)!important;
}
#homeWeatherCard .weather-current[data-night="1"][data-effect="cloud"]:before{
  background-image:radial-gradient(ellipse at 75% 42%,#aebed0bb 0 32px,transparent 66px),
    radial-gradient(ellipse at 91% 57%,#70869fbb 0 35px,transparent 68px)!important;
  opacity:.88!important;
}
#homeWeatherCard .weather-current[data-effect="rain"]:before,
#homeWeatherCard .weather-current[data-night="1"][data-effect="rain"]:before{
  background-image:repeating-linear-gradient(108deg,transparent 0 13px,#d9f3ffdd 14px 15px,transparent 16px 27px),
    repeating-linear-gradient(108deg,transparent 0 37px,#8fc6e8aa 38px 39px,transparent 40px 59px)!important;
  background-size:100% 100%,100% 100%!important;
  opacity:.96!important;mix-blend-mode:screen!important;
  animation:zejHomeWeatherRain .78s linear infinite!important;
}
#homeWeatherCard .weather-current[data-night="1"][data-effect="rain"]{
  background:linear-gradient(160deg,#061321 0%,#10263c 58%,#1a344b 100%)!important;
}
#homeWeatherCard .weather-current[data-effect="snow"]:before{
  background-image:radial-gradient(circle,#fff 0 2px,transparent 3px),
    radial-gradient(circle,#fff 0 1.4px,transparent 2.5px),
    radial-gradient(circle,#e8f7ff 0 1px,transparent 2px)!important;
  background-size:37px 43px,59px 67px,83px 91px!important;
  opacity:.92!important;animation:zejHomeWeatherSnow 7s linear infinite!important;
}
#homeWeatherCard .weather-current[data-effect="storm"]{
  background:linear-gradient(145deg,#172333 0%,#26384c 60%,#3c4c5d 100%)!important;color:#fff!important;
}
#homeWeatherCard .weather-current[data-effect="storm"]:before{
  background-image:radial-gradient(ellipse at 76% 32%,#aab8c888 0 34px,transparent 70px),
    repeating-linear-gradient(108deg,transparent 0 14px,#e4f4ffb8 15px 16px,transparent 17px 29px)!important;
  opacity:.88!important;animation:zejHomeWeatherRain .82s linear infinite!important;
}
#homeWeatherCard .weather-current[data-effect="storm"]:after{
  background:linear-gradient(110deg,transparent 34%,#fff8 49%,transparent 62%)!important;
  animation:zejHomeWeatherLightning 7s linear infinite!important;
}
#homeWeatherCard .weather-current[data-effect="fog"]:before,
#homeWeatherCard .weather-current[data-night="1"][data-effect="fog"]:before{
  background-image:repeating-linear-gradient(0deg,transparent 0 13px,#fff8 14px 20px,transparent 21px 34px)!important;
  opacity:.72!important;animation:zejHomeWeatherFog 9s linear infinite alternate!important;
}
#homeWeatherCard .weather-current[data-effect="wind"]:before{
  background-image:repeating-linear-gradient(0deg,transparent 0 15px,#fff9 16px 17px,transparent 18px 33px)!important;
  opacity:.75!important;animation:zejHomeWeatherWind 3.8s ease-in-out infinite alternate!important;
}
#homeWeatherCard .weather-current[data-night="1"]+ .home-weather-meta span{
  background:#182b40!important;color:#eaf1f8!important;border:1px solid #344b63!important;
}
@keyframes zejHomeWeatherRain{to{background-position:34px 68px,-25px 81px}}
@keyframes zejHomeWeatherSnow{to{background-position:19px 88px,-14px 104px,28px 119px}}
@keyframes zejHomeWeatherCloud{to{background-position:24px 3px,-17px 9px}}
@keyframes zejHomeWeatherGlow{to{filter:brightness(1.15);opacity:1}}
@keyframes zejHomeWeatherStars{to{opacity:.62;background-position:12px 16px,17px 25px,52px 12px}}
@keyframes zejHomeWeatherFog{to{background-position:70px 0;opacity:.42}}
@keyframes zejHomeWeatherWind{to{background-position:75px 0}}
@keyframes zejHomeWeatherLightning{0%,87%,89%,100%{opacity:0}87.5%,88%{opacity:.72}88.3%,88.6%{opacity:.08}88.9%{opacity:.55}}
@media(prefers-reduced-motion:reduce){
 #homeWeatherCard .weather-current:before,#homeWeatherCard .weather-current:after{animation:none!important}
}
"""
h=h.replace('</head>','<style id="zej-home-weather-only">'+css+'</style></head>',1)
if '<style id="zej-home-weather-only">' in h: raise SystemExit('Weather-only style already exists')
if 'id="homeWeatherCard"' not in h: raise SystemExit('Home weather card not found')
scripts=re.findall(r'<script\b[^>]*>([\s\S]*?)</script>',h,re.I)
for i,src in enumerate(scripts):
    if not src.strip(): continue
    with tempfile.NamedTemporaryFile('w',suffix='.js',encoding='utf-8') as f:
        f.write(src);f.flush()
        r=subprocess.run(['node','--check',f.name],capture_output=True,text=True)
        if r.returncode: raise SystemExit(f'Existing JS syntax error in script {i}: {r.stderr}')
p.write_text(h,encoding='utf-8')
print('ZEJ_HOME_WEATHER_ONLY_V1_APPLIED')
print('ONLY #homeWeatherCard CSS SELECTORS ADDED')
print('EXISTING_INLINE_JAVASCRIPT_SYNTAX_VALIDATED')
