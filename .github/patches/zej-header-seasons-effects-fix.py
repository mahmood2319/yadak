from pathlib import Path
import re, subprocess, tempfile

TARGET = Path("project/native-android/app/src/main/assets/index.html")
MARKER = "ZEJ_REALISTIC_SEASON_WEATHER_V1"

CSS = r"""
/* ZEJ_REALISTIC_SEASON_WEATHER_V1: effects only; preserve original four-season art */
#seasonSlider .season-weather{z-index:4!important;overflow:hidden!important;pointer-events:none!important}
#seasonSlider .season-weather:before{display:none!important;content:none!important}
#seasonSlider .season-weather canvas.zej-real-weather-canvas{position:absolute!important;inset:0!important;width:100%!important;height:100%!important;display:block!important;pointer-events:none!important}
#seasonSlider .season-caption,#seasonSlider .season-dots{z-index:6!important}
@media(prefers-reduced-motion:reduce){#seasonSlider .season-weather canvas.zej-real-weather-canvas{display:none!important}}
"""

JS = r"""
/* ZEJ_REALISTIC_SEASON_WEATHER_V1 */
(function(){
 "use strict";
 if(window.__zejRealisticSeasonWeatherV1)return;
 window.__zejRealisticSeasonWeatherV1=true;
 const originalApply=window.yadakSeasonApplyEffect;
 let frame=0,last=0,lastFlash=0,flash=0,flashPath=[],canvas=null,ctx=null,layer=null,effect="none",w=0,h=0,particles=[],gust=0;
 const reduced=()=>window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches;
 const rand=(a,b)=>a+Math.random()*(b-a);
 function size(){
  if(!canvas||!layer)return;
  const r=layer.getBoundingClientRect(),d=Math.min(window.devicePixelRatio||1,1.5);
  w=Math.max(1,r.width);h=Math.max(1,r.height);
  canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);
  ctx.setTransform(d,0,0,d,0,0);
 }
 function makeParticles(){
  particles=[];
  const count=effect==="rain"?75:effect==="storm"?105:effect==="snow"?58:effect==="leaves"?20:effect==="wind"?22:0;
  for(let i=0;i<count;i++){
   if(effect==="rain"||effect==="storm")particles.push({x:rand(-20,w+20),y:rand(-h,h),len:rand(10,25),speed:rand(390,690),drift:rand(65,145),alpha:rand(.22,.65),thick:rand(.65,1.35)});
   else if(effect==="snow")particles.push({x:rand(0,w),y:rand(0,h),r:rand(1,3.4),speed:rand(18,62),drift:rand(7,32),phase:rand(0,Math.PI*2),alpha:rand(.5,.95)});
   else if(effect==="leaves")particles.push({x:rand(-20,w+20),y:rand(-h,h),size:rand(7,15),speed:rand(24,68),drift:rand(22,90),phase:rand(0,Math.PI*2),rot:rand(0,Math.PI*2),color:["#c66b32","#e4a33e","#a94e32","#d5bd55","#8c6336"][i%5]});
   else particles.push({x:rand(-w,w),y:rand(0,h),len:rand(24,75),speed:rand(55,135),phase:rand(0,Math.PI*2),alpha:rand(.08,.25)});
  }
 }
 function bolt(){
  const x=rand(w*.18,w*.86),y=rand(0,h*.18),points=[[x,y]];
  let px=x,py=y;
  for(let i=0;i<rand(5,9);i++){px+=rand(-w*.055,w*.055);py+=h*rand(.075,.14);points.push([px,py]);}
  flashPath=points;flash=rand(.45,.9);lastFlash=performance.now();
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
  ctx.fillStyle=p.color;ctx.globalAlpha=.9;ctx.beginPath();ctx.moveTo(0,-9);ctx.bezierCurveTo(10,-7,11,4,0,10);ctx.bezierCurveTo(-10,4,-10,-7,0,-9);ctx.fill();
  ctx.strokeStyle="rgba(75,48,26,.55)";ctx.lineWidth=.8;ctx.beginPath();ctx.moveTo(0,-8);ctx.lineTo(0,9);ctx.moveTo(0,-1);ctx.lineTo(5,-4);ctx.moveTo(0,3);ctx.lineTo(-5,0);ctx.stroke();ctx.restore();
 }
 function tick(now){
  if(!ctx||!layer||!layer.isConnected||document.hidden||reduced()){frame=0;return;}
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
    if(now-lastFlash>rand(4200,8500))bolt();
    if(flash>0){ctx.fillStyle="rgba(226,240,255,"+(flash*.16)+")";ctx.fillRect(0,0,w,h);drawBolt();flash*=.82;if(flash<.04)flash=0;}
   }
  }else if(effect==="snow"){
   particles.forEach(p=>{p.phase+=dt*.9;p.x+=Math.sin(p.phase)*p.drift*dt;p.y+=p.speed*dt;if(p.y>h+6){p.y=-6;p.x=rand(0,w)}
    ctx.beginPath();ctx.fillStyle="rgba(255,255,255,"+p.alpha+")";ctx.shadowColor="#fff";ctx.shadowBlur=p.r*2.5;ctx.arc(p.x,p.y,p.r,0,Math.PI*2);ctx.fill();ctx.shadowBlur=0;
   });
  }else if(effect==="leaves"){
   particles.forEach(p=>{p.phase+=dt*1.4;p.y+=p.speed*dt;p.x+=(Math.sin(p.phase)*p.drift+gust*30)*dt;p.rot+=dt*rand(.8,1.8);if(p.y>h+24){p.y=-18;p.x=rand(0,w)}
    drawLeaf(p);
   });
  }else if(effect==="wind"){
   particles.forEach(p=>{p.x+=p.speed*dt;p.phase+=dt*1.8;if(p.x>w+100){p.x=-p.len-rand(0,100);p.y=rand(0,h)}
    ctx.strokeStyle="rgba(242,250,255,"+p.alpha+")";ctx.lineWidth=rand(.7,1.4);ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.quadraticCurveTo(p.x+p.len*.45,p.y+Math.sin(p.phase)*9,p.x+p.len,p.y+Math.sin(p.phase+1)*5);ctx.stroke();
   });
  }
  frame=requestAnimationFrame(tick);
 }
 function stop(){if(frame)cancelAnimationFrame(frame);frame=0;last=0;}
 function render(){
  const slider=document.getElementById("seasonSlider");
  layer=document.getElementById("seasonWeather");
  if(!slider||!layer)return;
  const chosen=(typeof settings!=="undefined"&&settings.seasonEffect)||"auto";
  effect=chosen==="auto"?(document.querySelector("#seasonSlider .season-slide.active")?.dataset.season==="winter"?"snow":document.querySelector("#seasonSlider .season-slide.active")?.dataset.season==="autumn"?"leaves":document.querySelector("#seasonSlider .season-slide.active")?.dataset.season==="spring"?"rain":"none"):chosen;
  layer.dataset.effect=effect;layer.classList.toggle("active",effect!=="none");
  stop();
  if(effect==="none"||reduced()){layer.replaceChildren();canvas=null;ctx=null;return;}
  if(!canvas||!canvas.isConnected){layer.replaceChildren();canvas=document.createElement("canvas");canvas.className="zej-real-weather-canvas";canvas.setAttribute("aria-hidden","true");layer.appendChild(canvas);ctx=canvas.getContext("2d",{alpha:true});}
  size();makeParticles();lastFlash=performance.now();frame=requestAnimationFrame(tick);
 }
 window.yadakSeasonApplyEffect=render;
 window.setSeasonEffect=function(value){
  if(!["auto","rain","snow","wind","leaves","storm","none"].includes(value))value="auto";
  if(window.settings){window.settings.seasonEffect=value;if(typeof window.saveData==="function")window.saveData();}
  render();
 };
 document.addEventListener("visibilitychange",()=>{if(document.hidden)stop();else if(effect!=="none")render()});
 window.addEventListener("resize",()=>{if(canvas&&canvas.isConnected){size();makeParticles()}});
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",()=>setTimeout(render,0),{once:true});else setTimeout(render,0);
})();
"""

if not TARGET.exists():
    raise SystemExit("APK-extracted Zej index.html was not found")
html = TARGET.read_text(encoding="utf-8")

# Move the existing four-season/photo hero into the main app header.
# Keep the real weather card below the header as a separate, always-visible section.
start = html.find('<section class="season-slider" id="seasonSlider"')
if start < 0:
    raise SystemExit("Main four-season hero not found")
end = html.find('</section>', start)
if end < 0:
    raise SystemExit("Main four-season hero closing tag not found")
hero = html[start:end + len('</section>')]
html = html[:start] + html[end + len('</section>'):]
header_end = html.find('</header>')
if header_end < 0:
    raise SystemExit("Main app header closing tag not found")
html = html[:header_end] + '\n ' + hero + '\n' + html[header_end:]
html = html.replace('id="homeWeatherCard" class="home-weather-card" style="display:none"', 'id="homeWeatherCard" class="home-weather-card" style="display:block"', 1)
# Header mode is now strictly four-season artwork or the user's own photo.
html = html.replace('<option value="seasons">🌸 چهار فصل (پیش‌فرض)</option><option value="weather">🌤 هواشناسی منطقهٔ من</option>',
                    '<option value="seasons">🌸 چهار فصل</option><option value="photo">🖼 تصویر دلخواه</option>', 1)
html = html.replace('هر زمان خواستی می‌توانی بین منظرهٔ چهار فصل و وضعیت واقعی هوای شهر انتخاب‌شده جابه‌جا شوی.',
                    'نمای سربرگ را بین چهار فصل و تصویر دلخواه عوض کن؛ هواشناسی همیشه جداگانه زیر سربرگ نمایش داده می‌شود.', 1)
# Remove weather as a display-mode choice; weather remains visible independently.
html = re.sub(r'function yadakHomeDisplayMode[(][)][{][^}]*[}]', 'function yadakHomeDisplayMode(){try{return localStorage.getItem(ZEJ_HOME_DISPLAY_KEY)==="photo"?"photo":"seasons"}catch(e){return "seasons"}}', html, count=1)
              'function yadakHomeDisplayMode(){try{return localStorage.getItem(ZEJ_HOME_DISPLAY_KEY)==="photo"?"photo":"seasons"}catch(e){return "seasons"}}', html, count=1)
html = re.sub(r'function yadakHomeDisplayApply[(][)][{][^}]*[}]', 'function yadakHomeDisplayApply(){const mode=yadakHomeDisplayMode(),slider=$("seasonSlider"),select=$("homeDisplayMode");if(slider){slider.style.display="";slider.classList.toggle("header-photo-mode",mode==="photo");}if(select&&select.value!==mode)select.value=mode;yadakSeasonApplyUserImage();yadakSeasonTimerSync();}', html, count=1)
              'function yadakHomeDisplayApply(){const mode=yadakHomeDisplayMode(),slider=$("seasonSlider"),select=$("homeDisplayMode");if(slider){slider.style.display="";slider.classList.toggle("header-photo-mode",mode==="photo");}if(select&&select.value!==mode)select.value=mode;yadakSeasonApplyUserImage();yadakSeasonTimerSync();}', html, count=1)
html = re.sub(r'function yadakHomeDisplaySet[(]mode[)][{][\\s\\S]*?(?=\\nfunction yadakHomeDisplayInit)', 'function yadakHomeDisplaySet(mode){const chosen=mode==="photo"?"photo":"seasons";try{localStorage.setItem(ZEJ_HOME_DISPLAY_KEY,chosen)}catch(e){}yadakHomeDisplayApply();if(chosen==="photo"&&!settings.seasonImage)toast("ابتدا تصویر دلخواه را از تنظیمات سربرگ انتخاب کن.");}\n', html, count=1)
              'function yadakHomeDisplaySet(mode){const chosen=mode==="photo"?"photo":"seasons";try{localStorage.setItem(ZEJ_HOME_DISPLAY_KEY,chosen)}catch(e){}yadakHomeDisplayApply();if(chosen==="photo"&&!settings.seasonImage)toast("ابتدا تصویر دلخواه را از تنظیمات سربرگ انتخاب کن.");}', html, count=1)
html = re.sub(r'function yadakHomeWeatherMessage\\(message\\)\\{',
              'function yadakHomeWeatherMessage(message){', html, count=1)
html = re.sub(r'function yadakSeasonApplyUserImage[(][)][{][^}]*[}]', 'function yadakSeasonApplyUserImage(){const slider=$("seasonSlider"),layer=$("seasonUserImage");if(!slider||!layer)return;const photoMode=yadakHomeDisplayMode()==="photo",src=photoMode?(settings.seasonImage||""):"";slider.classList.toggle("has-user-image",!!src);layer.style.backgroundImage=src?\'url("\'+src+\'")\':"none";slider.classList.toggle("header-photo-mode",photoMode);if($("seasonImageInfo"))$("seasonImageInfo").textContent=src?"تصویر دلخواه سربرگ فعال است؛ افکت‌ها روی آن اجرا می‌شوند.":"برای حالت تصویر، عکس دلخواه را انتخاب کن؛ افکت‌ها روی عکس هم اجرا می‌شوند.";}', html, count=1)
              'function yadakSeasonApplyUserImage(){const slider=$("seasonSlider"),layer=$("seasonUserImage");if(!slider||!layer)return;const photoMode=yadakHomeDisplayMode()==="photo",src=photoMode?(settings.seasonImage||""):"";slider.classList.toggle("has-user-image",!!src);layer.style.backgroundImage=src?\'url("\'+src+\'")\':"none";slider.classList.toggle("header-photo-mode",photoMode);if($("seasonImageInfo"))$("seasonImageInfo").textContent=src?"تصویر دلخواه سربرگ فعال است؛ افکت‌ها روی آن اجرا می‌شوند.":"برای حالت تصویر، عکس دلخواه را انتخاب کن؛ افکت‌ها روی عکس هم اجرا می‌شوند.";}',
              html, count=1)
html = html.replace('if(slider)slider.style.display=mode==="seasons"?"":"none";\\n if(weather)weather.style.display=mode==="weather"?"":"none";', 'if(slider)slider.style.display="";\\n if(weather)weather.style.display="";', 1)
                    'if(slider)slider.style.display="";\\n if(weather)weather.style.display="";', 1)

if MARKER in html:
    raise SystemExit("Realistic weather patch already exists; refusing to duplicate it")
if 'id="seasonSlider"' not in html or 'id="seasonWeather"' not in html:
    raise SystemExit("Original four-season slider/weather layer not found; refusing to replace seasonal art")
if 'data-season-index="3"' not in html:
    raise SystemExit("All four original season selectors are not present")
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
