from pathlib import Path
import re, subprocess, tempfile

TARGET = Path("project/native-android/app/src/main/assets/index.html")
MARKER = "ZEJ_REALISTIC_SEASON_WEATHER_V1"

CSS = r"""
/* ZEJ_REALISTIC_SEASON_WEATHER_V1: effects only; preserve original four-season art */
#seasonSlider .season-weather{z-index:4!important;overflow:hidden!important;pointer-events:none!important}
#seasonSlider .season-weather:before{display:none!important;content:none!important}
#seasonSlider canvas.zej-real-weather-canvas{position:absolute!important;inset:0!important;width:100%!important;height:100%!important;display:block!important;z-index:5!important;pointer-events:none!important}
#seasonSlider .season-caption,#seasonSlider .season-dots{z-index:6!important}

"""

JS = r"""
/* ZEJ_REALISTIC_SEASON_WEATHER_V1 */
(function(){
 "use strict";
 if(window.__zejRealisticSeasonWeatherV1)return;
 window.__zejRealisticSeasonWeatherV1=true;
 const originalApply=window.yadakSeasonApplyEffect;
 let frame=0,last=0,lastFlash=0,flash=0,flashPath=[],canvas=null,ctx=null,layer=null,host=null,effect="none",w=0,h=0,particles=[],gust=0;
 
 const rand=(a,b)=>a+Math.random()*(b-a);
 function size(){
  if(!canvas||!layer)return;
  const r=host.getBoundingClientRect(),d=Math.min(window.devicePixelRatio||1,1.5);
  w=Math.max(1,r.width);h=Math.max(1,r.height);
  canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);
  ctx.setTransform(d,0,0,d,0,0);
 }
 function makeParticles(){
  particles=[];
  const count=effect==="rain"?75:effect==="storm"?105:effect==="snow"?58:effect==="leaves"?32:effect==="wind"?34:0;
  for(let i=0;i<count;i++){
   if(effect==="rain"||effect==="storm")particles.push({x:rand(-20,w+20),y:rand(-h,h),len:rand(10,25),speed:rand(390,690),drift:rand(65,145),alpha:rand(.22,.65),thick:rand(.65,1.35)});
   else if(effect==="snow")particles.push({x:rand(0,w),y:rand(0,h),r:rand(1,3.4),speed:rand(18,62),drift:rand(7,32),phase:rand(0,Math.PI*2),alpha:rand(.5,.95)});
   else if(effect==="leaves")particles.push({x:rand(-20,w+20),y:rand(-h,h),size:rand(11,20),speed:rand(38,92),drift:rand(35,120),phase:rand(0,Math.PI*2),rot:rand(0,Math.PI*2),color:["#c66b32","#e4a33e","#a94e32","#d5bd55","#8c6336"][i%5]});
   else particles.push({x:rand(-w,w),y:rand(0,h),len:rand(42,115),speed:rand(75,175),phase:rand(0,Math.PI*2),alpha:rand(.32,.62)});
  }
 }
 function bolt(){
  const x=rand(w*.18,w*.86),y=rand(0,h*.18),points=[[x,y]];
  let px=x,py=y;
  for(let i=0;i<rand(5,9);i++){px+=rand(-w*.055,w*.055);py+=h*rand(.075,.14);points.push([px,py]);}
  flashPath=points;flash=1;lastFlash=performance.now();
 }
 function drawBolt(){
  if(!flashPath.length||flash<=0)return;
  ctx.save();ctx.globalAlpha=flash;ctx.strokeStyle="#f7fbff";ctx.lineWidth=2.2;ctx.shadowColor="#dff4ff";ctx.shadowBlur=18;ctx.beginPath();
  flashPath.forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]));ctx.stroke();
  if(flashPath.length>3){const p=flashPath[2];ctx.lineWidth=1.2;ctx.beginPath();ctx.moveTo(p[0],p[1]);ctx.lineTo(p[0]+rand(14,35),p[1]+rand(18,34));ctx.lineTo(p[0]+rand(28,48),p[1]+rand(32,55));ctx.stroke();}
  ctx.restore();
 }
 function drawLeaf(p){
  ctx.save();ctx.translate(p.x,p.y);ctx.rotate(p.rot);ctx.scale(p.size/12,p.size/12);
  ctx.fillStyle=p.color;ctx.globalAlpha=.98;ctx.shadowColor="rgba(40,30,20,.65)";ctx.shadowBlur=4;ctx.beginPath();ctx.moveTo(0,-9);ctx.bezierCurveTo(10,-7,11,4,0,10);ctx.bezierCurveTo(-10,4,-10,-7,0,-9);ctx.fill();
  ctx.strokeStyle="rgba(65,42,24,.85)";ctx.lineWidth=1.1;ctx.beginPath();ctx.moveTo(0,-8);ctx.lineTo(0,9);ctx.moveTo(0,-1);ctx.lineTo(5,-4);ctx.moveTo(0,3);ctx.lineTo(-5,0);ctx.stroke();ctx.restore();
 }
 function tick(now){
  if(!ctx||!layer||!layer.isConnected||document.hidden){frame=0;return;}
  if(now-last<30){frame=requestAnimationFrame(tick);return;}
  const dt=Math.min(.05,(now-(last||now))/1000);last=now;
  ctx.clearRect(0,0,w,h);
  if(effect==="rain"||effect==="storm"){
   const gustWave=Math.sin(now/1700)*.25+.75;
   particles.forEach(p=>{p.x+=p.drift*dt*gustWave;p.y+=p.speed*dt;if(p.y>h+30||p.x>w+20){p.x=rand(-w*.15,w*.7);p.y=rand(-65,-10)}
    const g=ctx.createLinearGradient(p.x,p.y-p.len,p.x+p.drift*.035,p.y);g.addColorStop(0,"rgba(225,244,255,0)");g.addColorStop(1,"rgba(225,244,255,"+p.alpha+")");
    ctx.strokeStyle=g;ctx.lineWidth=p.thick;ctx.beginPath();ctx.moveTo(p.x,p.y-p.len);ctx.lineTo(p.x+p.drift*.035,p.y);ctx.stroke();
   });
   if(effect==="storm"){
    if(now-lastFlash>2600)bolt();
    if(flash>0){ctx.fillStyle="rgba(226,240,255,"+(flash*.24)+")";ctx.fillRect(0,0,w,h);drawBolt();flash*=.93;if(flash<.035)flash=0;}
   }
  }else if(effect==="snow"){
   particles.forEach(p=>{p.phase+=dt*.9;p.x+=Math.sin(p.phase)*p.drift*dt;p.y+=p.speed*dt;if(p.y>h+6){p.y=-6;p.x=rand(0,w)}
    ctx.beginPath();ctx.fillStyle="rgba(255,255,255,"+p.alpha+")";ctx.strokeStyle="rgba(80,115,145,.8)";ctx.lineWidth=.8;ctx.shadowColor="rgba(255,255,255,.95)";ctx.shadowBlur=p.r*2.8;ctx.arc(p.x,p.y,p.r,0,Math.PI*2);ctx.fill();ctx.stroke();ctx.shadowBlur=0;
   });
  }else if(effect==="leaves"){
   particles.forEach(p=>{p.phase+=dt*1.4;p.y+=p.speed*dt;p.x+=(Math.sin(p.phase)*p.drift+gust*30)*dt;p.rot+=dt*rand(.8,1.8);if(p.y>h+24){p.y=-18;p.x=rand(0,w)}
    drawLeaf(p);
   });
  }else if(effect==="wind"){
   particles.forEach(p=>{p.x+=p.speed*dt;p.phase+=dt*1.8;if(p.x>w+100){p.x=-p.len-rand(0,100);p.y=rand(0,h)}
    ctx.strokeStyle="rgba(225,242,255,"+p.alpha+")";ctx.lineWidth=rand(1.3,2.5);ctx.shadowColor="rgba(210,235,255,.8)";ctx.shadowBlur=5;ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.quadraticCurveTo(p.x+p.len*.45,p.y+Math.sin(p.phase)*13,p.x+p.len,p.y+Math.sin(p.phase+1)*8);ctx.stroke();ctx.shadowBlur=0;
   });
  }
  frame=requestAnimationFrame(tick);
 }
 function stop(){if(frame)cancelAnimationFrame(frame);frame=0;last=0;}
 function render(){
  const slider=document.getElementById("seasonSlider");
  layer=document.getElementById("seasonWeather");host=slider;
  if(!slider||!layer)return;
  // A manually selected effect is persistent and never follows the season or the chosen photo.
  // Keep legacy "auto" data compatible by resolving it once to a stable effect, then save it.
  let chosen=(typeof settings!=="undefined"&&settings.seasonEffect)||"rain";
  if(chosen==="auto"){chosen="rain";if(typeof settings!=="undefined"){settings.seasonEffect=chosen;if(typeof saveData==="function")saveData();}}
  if(!["rain","snow","wind","leaves","storm","none"].includes(chosen))chosen="rain";
  effect=chosen;
  layer.dataset.effect=effect;layer.classList.toggle("active",effect!=="none");
  stop();
  if(effect==="none"){if(canvas?.isConnected)canvas.remove();canvas=null;ctx=null;return;}
  if(canvas&&canvas.parentElement!==slider){canvas.remove();canvas=null;ctx=null;}
  if(!canvas||!canvas.isConnected){canvas=document.createElement("canvas");canvas.className="zej-real-weather-canvas";canvas.setAttribute("aria-hidden","true");slider.appendChild(canvas);ctx=canvas.getContext("2d",{alpha:true});}
  canvas.style.cssText="position:absolute;inset:0;width:100%;height:100%;display:block;z-index:50;pointer-events:none;";
  size();makeParticles();last=0;lastFlash=performance.now();flash=0;frame=requestAnimationFrame(tick);
 }
 window.yadakSeasonApplyEffect=render;
 window.setSeasonEffect=function(value){
  if(!["rain","snow","wind","leaves","storm","none"].includes(value))value="rain";
  // The app declares settings/saveData as top-level lexical bindings, not window properties.
  // Write through the same bindings used by the original app so the chosen effect really changes and persists.
  try{settings.seasonEffect=value;if(typeof saveData==="function")saveData();}catch(err){console.error("ZEJ effect setting could not be saved",err);}
  const selector=document.getElementById("seasonEffectSelect");if(selector)selector.value=value;
  render();
 };
 // Re-apply immediately when the selected header photo or its layout changes.
 let observedSlider=null,sliderObserver=null;
 function watchHeader(){
  const current=document.getElementById("seasonSlider");
  if(!current)return;
  if(current!==observedSlider){
   if(sliderObserver)sliderObserver.disconnect();
   observedSlider=current;
   sliderObserver=new MutationObserver(()=>{if(effect!=="none")render();});
   sliderObserver.observe(current,{attributes:true,attributeFilter:["style","class","data-season-index"]});
  }
  if(effect!=="none"&&(!canvas||!canvas.isConnected||canvas.parentElement!==current))render();
 }
 const headerWatch=new MutationObserver(watchHeader);
 headerWatch.observe(document.documentElement,{childList:true,subtree:true});
 window.addEventListener("storage",e=>{if(e.key==="zej_header_mode_v2"||e.key==="seasonImage")watchHeader();});
 window.addEventListener("resize",()=>{if(effect!=="none")render();});
 document.addEventListener("visibilitychange",()=>{if(document.hidden)stop();else if(effect!=="none")render()});
 window.addEventListener("resize",()=>{if(canvas&&canvas.isConnected){size();makeParticles()}});
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",()=>setTimeout(render,0),{once:true});else setTimeout(render,0);
})();
"""

if not TARGET.exists():
    raise SystemExit("APK-extracted Zej index.html was not found")
html = TARGET.read_text(encoding="utf-8")
if MARKER in html:
    raise SystemExit("Realistic weather patch already exists; refusing to duplicate it")
if 'id="seasonSlider"' not in html or 'id="seasonWeather"' not in html:
    raise SystemExit("Original four-season slider/weather layer not found; refusing to replace seasonal art")
if 'data-season-index="3"' not in html:
    raise SystemExit("All four original season selectors are not present")
# Normalize the legacy settings-page selector fallback so it cannot blank the new manual selector.
html = html.replace('if($("seasonEffectSelect"))$("seasonEffectSelect").value=settings.seasonEffect||"auto";',
                  'if($("seasonEffectSelect"))$("seasonEffectSelect").value=["rain","snow","wind","leaves","storm","none"].includes(settings.seasonEffect)?settings.seasonEffect:"rain";')

# Add only a canvas presentation layer. Do not alter original season artwork, season order, or header layout.
html = html.replace("</head>", '<style id="zej-realistic-season-weather-v1">' + CSS + "</style></head>", 1)
# Extend the existing settings selector while preserving its original options.
needle = '<option value="leaves">🍂 برگ‌های پاییزی</option>'
if needle not in html:
    needle = '<option value="leaves">برگ‌های پاییزی</option>'
if needle not in html:
    raise SystemExit("Existing season-effect selector was not found")
html = html.replace(needle, needle + '<option value="wind">💨 باد</option><option value="storm">⛈ رعدوبرق و طوفان</option>', 1)
# Replace only the existing effect renderer and setter; retain all season selection/image code.
pattern = r'function yadakSeasonApplyEffect\(\)\s*\{[\s\S]*?\n\}\s*function setSeasonEffect\(effect\)\s*\{[^}]*\}'
match = re.search(pattern, html)
if not match:
    raise SystemExit("Existing season effect renderer was not found")
replacement = 'function yadakSeasonApplyEffect(){/* renderer upgraded by ZEJ_REALISTIC_SEASON_WEATHER_V1 */}\nfunction setSeasonEffect(effect){if(!["auto","rain","snow","wind","leaves","storm","none"].includes(effect))effect="auto";settings.seasonEffect=effect;saveData();if(window.yadakSeasonApplyEffect)window.yadakSeasonApplyEffect();}'
html = html[:match.start()] + replacement + html[match.end():]
html = html.replace("</body>", "<script>" + JS + "</script></body>", 1)

# Move the existing four-season scene into the actual main header (the logo card).
# The lower home card is reserved for live weather only.
HEADER_CSS = r"""
.app>header{position:relative!important;isolation:isolate!important;overflow:hidden!important}
.app>header #seasonSlider.zej-header-season-scene{position:absolute!important;inset:0!important;width:100%!important;height:100%!important;min-height:100%!important;margin:0!important;border:0!important;border-radius:inherit!important;box-shadow:none!important;background:transparent!important;z-index:0!important;pointer-events:none!important}
.app>header #seasonSlider.zej-header-season-scene:after{z-index:5!important}
.app>header #seasonSlider.zej-header-season-scene .season-slide{pointer-events:none!important}
.app>header #seasonSlider.zej-header-season-scene .season-weather{z-index:7!important}
.app>header #seasonSlider.zej-header-season-scene .season-caption,
.app>header #seasonSlider.zej-header-season-scene .season-dots{z-index:8!important}
.app>header .header-identity,.app>header .header-actions{position:relative!important;z-index:12!important}
.app>header[data-zej-photo="on"] #seasonSlider .season-slide,
.app>header[data-zej-photo="on"] #seasonSlider #seasonUserImage,
.app>header[data-zej-photo="on"] #seasonSlider .season-dots{display:none!important}
.app>header[data-zej-photo="off"] #seasonSlider .season-slide{display:block!important}
#homeWeatherCard{display:block!important}
#homeWeatherCard .weather-current{width:100%;box-sizing:border-box}
@media(max-width:600px){.app>header.zej-header-premium{min-height:252px!important}}
"""
html = html.replace("</head>", '<style id="zej-header-seasons-weather-layout-v1">' + HEADER_CSS + "</style></head>", 1)

# Remove the obsolete home-page seasons/weather mode selector and duplicate personal-image picker.
old_start = '<div class="field" style="margin-top:16px"><label for="homeDisplayMode">نمای دلخواه صفحهٔ اصلی</label>'
a = html.find(old_start)
if a < 0:
    raise SystemExit("Old home display selector not found")
b = html.find('<div class="switch-row"><span>🔔 اعلان‌ها</span>', a)
if b < 0:
    raise SystemExit("Settings boundary after home display controls not found")
replacement = '<div class="field" style="margin-top:16px"><h3 style="font-size:15px;margin-bottom:8px">🌦 افکت‌های طبیعی سربرگ</h3><div class="season-custom-tools"><div class="field"><label for="seasonEffectSelect">افکت بارش و حرکت</label><select id="seasonEffectSelect" onchange="setSeasonEffect(this.value)"><option value="rain">🌧 باران</option><option value="snow">❄ برف</option><option value="leaves">🍂 برگ‌های پاییزی</option><option value="wind">💨 باد</option><option value="storm">⛈ رعدوبرق و طوفان</option><option value="none">بدون افکت</option></select></div><p class="season-tool-note">فقط همین افکت انتخاب‌شده روی تصویر شخصی و سربرگ چهار فصل اجرا می‌شود و با عوض شدن تصویر یا فصل، خودکار تغییر نمی‌کند.</p></div></div>'
html = html[:a] + replacement + html[b:];

# Place the existing seasonal scene in the main header behind the existing logo/date identity.
const_PLACEHOLDER = '/* ZEJ_HEADER_SEASON_SCENE_MOUNT_V1 */';
JS_LAYOUT = r"""
(function(){
 "use strict";
 if(window.__zejHeaderSeasonSceneV1)return;
 window.__zejHeaderSeasonSceneV1=true;
 function mount(){
  const header=document.querySelector(".app>header");
  const scene=document.getElementById("seasonSlider");
  if(!header||!scene)return false;
  if(scene.parentElement!==header){
   scene.classList.add("zej-header-season-scene");
   header.insertBefore(scene,header.firstChild);
  }
  scene.style.display="";
  const photoMode=(localStorage.getItem("zej_header_mode_v2")||"seasons")==="photo";
  header.setAttribute("data-zej-photo",photoMode?"on":"off");
  if(window.yadakSeasonApplyEffect)window.yadakSeasonApplyEffect();
  return true;
 }
 window.zejMountHeaderSeasonScene=mount;
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",mount,{once:true});else mount();
 const mo=new MutationObserver(()=>{if(!document.getElementById("seasonSlider")?.classList.contains("zej-header-season-scene"))mount()});
 mo.observe(document.documentElement,{childList:true,subtree:true});
 window.addEventListener("storage",e=>{if(e.key==="zej_header_mode_v2")mount()});
})();
"""
html = html.replace("</body>", "<script>" + JS_LAYOUT + "</script></body>", 1)

# Replace the old home display switch: the lower card is always weather; season mode belongs to the header.
def replace_function(source, name, body):
    pat = re.compile(r'function\s+' + re.escape(name) + r'\s*\([^)]*\)\s*\{')
    m = pat.search(source)
    if not m: raise SystemExit("Function not found: " + name)
    depth=1; i=m.end()
    while i<len(source) and depth:
        if source[i]=="{": depth+=1
        elif source[i]=="}": depth-=1
        i+=1
    if depth: raise SystemExit("Unbalanced function: "+name)
    return source[:m.start()] + body + source[i:]
html=replace_function(html,"yadakHomeDisplayMode",'function yadakHomeDisplayMode(){return "weather";}')
html=replace_function(html,"yadakHomeDisplayApply",'function yadakHomeDisplayApply(){const slider=$("seasonSlider"),weather=$("homeWeatherCard");if(slider)slider.style.display="";if(weather)weather.style.display="";if(window.zejMountHeaderSeasonScene)window.zejMountHeaderSeasonScene();yadakSeasonTimerSync();}')
html=replace_function(html,"yadakHomeDisplaySet",'function yadakHomeDisplaySet(){yadakHomeDisplayApply();if(typeof yadakWeatherReadLocation==="function"&&yadakWeatherReadLocation())yadakWeatherRefresh();}')
html=replace_function(html,"yadakHomeDisplayInit",'function yadakHomeDisplayInit(){yadakHomeDisplayApply();if(typeof yadakWeatherReadLocation==="function"&&yadakWeatherReadLocation()&&!yadakWeatherHasData)yadakWeatherRefresh();}')
html=replace_function(html,"yadakSeasonTimerSync",'function yadakSeasonTimerSync(){const photo=(localStorage.getItem("zej_header_mode_v2")||"seasons")==="photo";const shouldRun=$("home")?.classList.contains("active")&&!photo;if(!shouldRun){if(yadakSeasonTimer){clearInterval(yadakSeasonTimer);yadakSeasonTimer=null;}return;}if(!yadakSeasonTimer)yadakSeasonTimer=setInterval(()=>yadakSeasonShow(yadakSeasonIndex+1),8000);}')
# Always populate the lower card with current weather when data is fetched.
html=html.replace('if(yadakHomeDisplayMode()==="weather")yadakHomeWeatherRender(loc,cur,desc,days);','yadakHomeWeatherRender(loc,cur,desc,days);')
html=html.replace('if(yadakHomeDisplayMode()==="weather")yadakHomeWeatherMessage("دریافت اطلاعات این منطقه ناموفق بود. اتصال اینترنت را بررسی کن و دوباره تلاش کن.");','yadakHomeWeatherMessage("دریافت اطلاعات این منطقه ناموفق بود. اتصال اینترنت را بررسی کن و دوباره تلاش کن.");')
# Keep the weather card visible and mount scene after initialization.

for token in [MARKER, 'data-season-index="0"', 'data-season-index="1"', 'data-season-index="2"', 'data-season-index="3"', 'value="storm"', 'value="wind"', 'function yadakSeasonApplyUserImage']:
    if token not in html:
        raise SystemExit("Missing required preserved/added feature: " + token)
for i, src in enumerate(re.findall(r"<script\b[^>]*>([\s\S]*?)</script>", html, re.I)):
    if not src.strip():
        continue
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as f:
        f.write(src)
        f.flush()
        result = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
        if result.returncode:
            raise SystemExit(f"Inline JavaScript syntax error in script {i}: {result.stderr}")
TARGET.write_text(html, encoding="utf-8")
print("ZEJ_REALISTIC_SEASON_WEATHER_V1_APPLIED; ORIGINAL_FOUR_SEASONS_PRESERVED")
