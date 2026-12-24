from pathlib import Path
import re

p=Path("project/native-android/app/src/main/assets/index.html")
h=p.read_text(encoding="utf-8")

pattern=r"function yadakPrayerTickCountdown\(\)\{.*?\}\nsetInterval\(yadakPrayerTickCountdown,1000\);"
m=re.search(pattern,h,re.S)
if not m:
    raise SystemExit("Could not isolate existing prayer countdown function")

replacement=r'''function yadakPrayerTickCountdown(){
 const loc=yadakPrayerReadLocation();
 if(!loc){
  if(zejLastLockPrayerSignature&&window.YadakNative&&typeof YadakNative.cancelPrayerStatus==="function"){
   YadakNative.cancelPrayerStatus();zejLastLockPrayerSignature="";
  }
  return;
 }
 const tz=Number($("prayerTimezone")?.value??loc.tzOffset??(-new Date().getTimezoneOffset()/60));
 if(!Number.isFinite(tz)||tz < -12||tz > 14||!Number.isFinite(Number(loc.lat))||!Number.isFinite(Number(loc.lon)))return;
 const now=Date.now(),localNow=new Date(now+tz*3600000);
 const base=new Date(Date.UTC(localNow.getUTCFullYear(),localNow.getUTCMonth(),localNow.getUTCDate()));
 const events=[];
 for(let offset=0;offset<=1;offset++){
  const day=new Date(base.getTime()+offset*86400000);
  const times=yadakPrayerComputeForDate(loc,day,tz);
  for(const [name,mins] of [["اذان صبح",times.fajr],["اذان ظهر",times.noon],["اذان مغرب",times.maghrib]]){
   const at=Date.UTC(day.getUTCFullYear(),day.getUTCMonth(),day.getUTCDate())+(mins-tz*60)*60000;
   if(Number.isFinite(at)&&at>now)events.push({name,at});
  }
 }
 events.sort((a,b)=>a.at-b.at);
 const next=events[0];
 if(!next)return;
 // Ceiling keeps the display from reaching 00:00:00 before the actual prayer time.
 const remaining=Math.max(0,Math.ceil((next.at-now)/1000));
 const h=Math.floor(remaining/3600),m=Math.floor((remaining%3600)/60),sec=remaining%60;
 const cd=$("prayerCountdown"),title=$("prayerNextTitle"),detail=$("prayerNextDetail");
 if(cd)cd.textContent=[h,m,sec].map(x=>String(x).padStart(2,"0")).join(":");
 if(title)title.textContent="نماز بعدی · "+next.name;
 if(detail)detail.textContent="تا "+next.name+" باقی مانده";
 const cityName=loc.cityName||loc.name||"موقعیت انتخاب‌شده";
 const showReminders=settings.showRemindersOnLock!==false;
 const upcoming=showReminders?notes.filter(n=>!n.done&&n.alarmEnabled!==false&&n.date&&n.time)
  .map(n=>({n,at:nextAlarmDateFor(n)})).filter(x=>x.at&&x.at.getTime()>now)
  .sort((a,b)=>a.at-b.at).slice(0,3)
  .map(x=>({title:String(x.n.title||"یادآور").slice(0,45),when:(x.n.date?formatDate(x.n.date):"")+" · "+faNum(x.n.time)})):[];
 const signature=cityName+"|"+next.name+"|"+next.at+"|"+JSON.stringify(upcoming);
 if(signature!==zejLastLockPrayerSignature&&window.YadakNative&&typeof YadakNative.updatePrayerStatus==="function"){
  YadakNative.updatePrayerStatus(cityName,next.name,next.at,JSON.stringify(upcoming));
  zejLastLockPrayerSignature=signature;
 }
}
setInterval(yadakPrayerTickCountdown,1000);'''
h=h[:m.start()]+replacement+h[m.end():]

if "Math.ceil((next.at-now)/1000)" not in h:
    raise SystemExit("Countdown precision fix missing")
if "yadakPrayerTickCountdown,1000" not in h:
    raise SystemExit("Countdown timer loop missing")
p.write_text(h,encoding="utf-8")
print("ZEJ_PRAYER_COUNTDOWN_FIXED: THREE_ADHAN_TIMES; UTC_SAFE; SECOND_PRECISION_CEIL")
print("NATIVE_ADHAN_AND_ALARM_CODE_NOT_TOUCHED")
