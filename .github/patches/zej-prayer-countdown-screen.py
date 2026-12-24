from pathlib import Path
p=Path("project/native-android/app/src/main/assets/index.html")
s=p.read_text(encoding="utf-8")
def once(old,new,label):
 global s
 if s.count(old)!=1: raise SystemExit(f"{label}: expected one anchor, found {s.count(old)}")
 s=s.replace(old,new,1)
if "zej-prayer-countdown-screen-style" in s:
 raise SystemExit("countdown screen patch already applied")
once("</head>", """<style id="zej-prayer-countdown-screen-style">
#prayerCountdownScreen{min-height:calc(100vh - 40px);padding:clamp(14px,4vw,34px);border-radius:30px;background:radial-gradient(circle at 15% 12%,#41627b 0,transparent 28%),radial-gradient(circle at 85% 82%,#6a4b70 0,transparent 30%),linear-gradient(145deg,#10263d,#172f4a 52%,#342d4c);color:#fff;display:flex;flex-direction:column;justify-content:space-between;overflow:hidden;position:relative;box-shadow:0 18px 48px #17243b35}
#prayerCountdownScreen:before,#prayerCountdownScreen:after{content:"";position:absolute;border:1px solid #ffffff18;border-radius:50%;pointer-events:none}
#prayerCountdownScreen:before{width:280px;height:280px;top:-150px;right:-80px}
#prayerCountdownScreen:after{width:360px;height:360px;bottom:-230px;left:-100px}
.zej-cd-top,.zej-cd-main,.zej-cd-bottom{position:relative;z-index:1;text-align:center}
.zej-cd-top{display:flex;justify-content:space-between;align-items:center;gap:12px;color:#d9e7f2;font-size:13px}
.zej-cd-back{background:#ffffff18;color:#fff;border:1px solid #ffffff30;border-radius:14px;padding:9px 13px;font-weight:700}
.zej-cd-eyebrow{margin:clamp(34px,8vh,76px) 0 8px;color:#c5d8e7;font-size:14px}
#zejCountdownPrayerName{font-size:clamp(27px,7vw,42px);font-weight:900;margin:0;color:#fff}
.zej-cd-clock{direction:ltr;font-variant-numeric:tabular-nums;letter-spacing:clamp(1px,1vw,5px);font-size:clamp(48px,13vw,88px);line-height:1.35;font-weight:900;color:#ffe4a8;text-shadow:0 5px 25px #f4c77835;margin:16px 0}
.zej-cd-caption{color:#d4e0ea;font-size:14px;margin:0}
.zej-cd-meta{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin:clamp(32px,8vh,70px) auto 0;max-width:520px}
.zej-cd-meta>div{background:#ffffff12;border:1px solid #ffffff20;border-radius:18px;padding:15px 10px}
.zej-cd-meta strong{display:block;font-size:21px;color:#fff;font-weight:900}
.zej-cd-meta span{display:block;font-size:11px;color:#c8d8e5;margin-top:4px}
.zej-cd-bottom{color:#c6d6e2;font-size:12px;line-height:1.9;margin-top:28px}
@media(max-width:420px){#prayerCountdownScreen{min-height:calc(100vh - 24px);border-radius:23px}.zej-cd-meta{gap:8px}.zej-cd-meta>div{padding:12px 6px}}
</style>
</head>""","head")
once('  <div class="welcome" style="margin-bottom:14px;background:linear-gradient(125deg,#dcefe8,#dcecf9,#e6ddfa)"><h2 id="prayerNextTitle">نماز بعدی</h2><p id="prayerCountdown" style="font-size:24px;font-weight:800;direction:ltr;text-align:center">—</p><p id="prayerNextDetail" style="text-align:center;margin:0">زمان باقی‌مانده تا نماز بعدی؛ برای محاسبه موقعیت را انتخاب کن.</p></div>',"""  <div class="welcome" style="margin-bottom:14px;background:linear-gradient(125deg,#dcefe8,#dcecf9,#e6ddfa)"><h2 id="prayerNextTitle">نماز بعدی</h2><p id="prayerCountdown" style="font-size:24px;font-weight:800;direction:ltr;text-align:center">—</p><p id="prayerNextDetail" style="text-align:center;margin:0">زمان باقی‌مانده تا نماز بعدی؛ برای محاسبه موقعیت را انتخاب کن.</p></div>
  <button class="btn primary" type="button" style="width:100%;margin:-2px 0 16px;padding:14px;font-size:15px" onclick="yadakNavigate('prayerCountdownScreen')">⏳ بازکردن صفحهٔ شمارش معکوس تا اذان</button>""","entry")
once('</section>\n<section id="settings" class="view">',"""</section>
<section id="prayerCountdownScreen" class="view" aria-label="صفحه شمارش معکوس تا اذان">
 <div class="zej-cd-top"><button class="zej-cd-back" type="button" onclick="yadakNavigate('prayer')">← بازگشت به اوقات شرعی</button><span id="zejCountdownDate">—</span></div>
 <div class="zej-cd-main">
  <p class="zej-cd-eyebrow">زمان باقی‌مانده تا</p><h1 id="zejCountdownPrayerName">اذان بعدی</h1>
  <div class="zej-cd-clock" id="zejCountdownDigits">--:--:--</div><p class="zej-cd-caption">تا لحظهٔ اذان</p>
  <div class="zej-cd-meta"><div><strong id="zejCountdownPrayerTime">—</strong><span>ساعت اذان</span></div><div><strong id="zejCountdownLocation">—</strong><span>موقعیت محاسبه</span></div></div>
 </div>
 <div class="zej-cd-bottom">اوقات شرعی بر اساس روش مؤسسه ژئوفیزیک دانشگاه تهران<br>با تغییر زمان، شمارش به‌صورت خودکار به‌روز می‌شود.</div>
</section>
<section id="settings" class="view">""","view")
once('const tabView=(["notes","alarms","archive","settings","knowledge","about","quran","weather","zikr"].includes(view)?"more":view);','const tabView=(view==="prayerCountdownScreen"?"prayer":(["notes","alarms","archive","settings","knowledge","about","quran","weather","zikr"].includes(view)?"more":view));',"navigation")
once("if(detail)detail.textContent='تا '+next[0]+' باقی مانده';const nextAt=Date.UTC(base.getUTCFullYear(),base.getUTCMonth(),base.getUTCDate())+(next[1]-tz*60)*60000,cityName=loc.cityName||loc.name||'موقعیت انتخاب‌شده',","if(detail)detail.textContent='تا '+next[0]+' باقی مانده';const nextAt=Date.UTC(base.getUTCFullYear(),base.getUTCMonth(),base.getUTCDate())+(next[1]-tz*60)*60000;const bigCd=$('zejCountdownDigits'),bigName=$('zejCountdownPrayerName'),bigTime=$('zejCountdownPrayerTime'),bigLoc=$('zejCountdownLocation'),bigDate=$('zejCountdownDate');if(bigCd)bigCd.textContent=[h,m,sec].map(x=>String(x).padStart(2,'0')).join(':');if(bigName)bigName.textContent=next[0];if(bigTime)bigTime.textContent=ypToClock(next[1]);if(bigLoc)bigLoc.textContent=loc.name||'موقعیت انتخاب‌شده';if(bigDate)bigDate.textContent=base.toLocaleDateString('fa-IR',{timeZone:'UTC'});const cityName=loc.cityName||loc.name||'موقعیت انتخاب‌شده',","countdown binding")
p.write_text(s,encoding="utf-8")
print("DEDICATED_PRAYER_COUNTDOWN_SCREEN_PATCHED")
