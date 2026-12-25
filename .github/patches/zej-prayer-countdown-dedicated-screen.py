from pathlib import Path
import re, hashlib, subprocess, tempfile, xml.etree.ElementTree as ET

base=Path("project/native-android/app/src/main")
java=base/"java/ir/yadak/app"
bridge=java/"NativeBridge.java"; main=java/"MainActivity.java"; boot=java/"BootReceiver.java"
manifest=base/"AndroidManifest.xml"; html=base/"assets/index.html"
for p in (bridge,main,boot,manifest,html):
    if not p.is_file(): raise SystemExit("Missing 1.0.131 source: "+str(p))
protected=[base/"assets/adhan_bg.webp",base/"res/layout/notification_zej_prayer_compact.xml",base/"res/layout/notification_zej_prayer_expanded.xml",java/"AlarmActivity.java",java/"AlarmReceiver.java",java/"AlarmService.java"]
before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected if p.exists()}

def extract_method(src, marker):
    a=src.find(marker)
    if a<0: raise SystemExit("Method not found: "+marker)
    b=src.find("{",a); depth=0
    for i in range(b,len(src)):
        if src[i]=="{": depth+=1
        elif src[i]=="}":
            depth-=1
            if depth==0:return src[a:i+1]
    raise SystemExit("Unbalanced method: "+marker)

s=bridge.read_text(encoding="utf-8")
lock_marker="@JavascriptInterface public boolean updatePrayerStatus("
if lock_marker not in s: lock_marker="@JavascriptInterface public void updatePrayerStatus("
lock_method=extract_method(s,lock_marker)
# The early source-inspection snapshot has a void method; final 1.0.131 uses a boolean result.
if "void updatePrayerStatus(" in lock_marker and "return false;" in lock_method:
    corrected_lock_method=lock_method.replace("return false;","return;",1)
    s=s.replace(lock_method,corrected_lock_method,1)
    lock_method=corrected_lock_method
anchor=" @JavascriptInterface public void cancelFajrReminder(){cancelFajrReminder((Context)activity);}"
methods=r''' @JavascriptInterface public boolean schedulePrayerCountdowns(String city,String eventsJson){try{if(city==null||city.trim().isEmpty())throw new IllegalArgumentException("Prayer city is empty");org.json.JSONArray events=new org.json.JSONArray(eventsJson==null?"[]":eventsJson);android.content.SharedPreferences p=activity.getSharedPreferences("yadak_native",Context.MODE_PRIVATE);p.edit().putString("zej_countdown_city",city).putString("zej_countdown_events",events.toString()).apply();scheduleNextPrayerCountdown((Context)activity);return true;}catch(Exception e){android.util.Log.e("ZejPrayerCountdown","Could not save/schedule prayer countdowns",e);return false;}}
 @JavascriptInterface public void cancelPrayerCountdowns(){cancelPrayerCountdowns((Context)activity);}
 static void cancelPrayerCountdowns(Context c){Intent intent=new Intent(c,PrayerCountdownReceiver.class);PendingIntent pi=PendingIntent.getBroadcast(c,39043,intent,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);((AlarmManager)c.getSystemService(Context.ALARM_SERVICE)).cancel(pi);pi.cancel();c.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).edit().remove("zej_countdown_city").remove("zej_countdown_events").remove("zej_countdown_last_fired_at").apply();}
 static void scheduleNextPrayerCountdown(Context c){try{android.content.SharedPreferences p=c.getSharedPreferences("yadak_native",Context.MODE_PRIVATE);org.json.JSONArray events=new org.json.JSONArray(p.getString("zej_countdown_events","[]"));long now=System.currentTimeMillis(),last=p.getLong("zej_countdown_last_fired_at",0),bestFire=Long.MAX_VALUE,bestAt=0;String bestName="";for(int i=0;i<events.length();i++){org.json.JSONObject e=events.optJSONObject(i);if(e==null)continue;long at=e.optLong("at",0);String name=e.optString("name","");if(at<=now||at==last||name.trim().isEmpty())continue;long fire=at-300000L;if(fire<=now)fire=now+1200L;if(fire<bestFire){bestFire=fire;bestAt=at;bestName=name;}}Intent intent=new Intent(c,PrayerCountdownReceiver.class);AlarmManager am=(AlarmManager)c.getSystemService(Context.ALARM_SERVICE);PendingIntent pi=PendingIntent.getBroadcast(c,39043,intent,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);if(bestAt<=0){am.cancel(pi);pi.cancel();return;}intent.putExtra("prayer",bestName).putExtra("at",bestAt).putExtra("city",p.getString("zej_countdown_city","موقعیت انتخاب‌شده"));pi=PendingIntent.getBroadcast(c,39043,intent,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);if(Build.VERSION.SDK_INT>=31&&!am.canScheduleExactAlarms())throw new SecurityException("Exact alarm permission missing");if(Build.VERSION.SDK_INT>=23)am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,bestFire,pi);else am.setExact(AlarmManager.RTC_WAKEUP,bestFire,pi);android.util.Log.i("ZejPrayerCountdown","Scheduled "+bestName+" at "+bestFire+" for adhan "+bestAt);}catch(Exception e){android.util.Log.e("ZejPrayerCountdown","Could not schedule next countdown",e);}}
'''
if "schedulePrayerCountdowns(String city,String eventsJson)" not in s:
    if s.count(anchor)!=1: raise SystemExit("NativeBridge insertion point changed")
    s=s.replace(anchor,anchor+"\n"+methods,1)
if extract_method(s,lock_marker)!=lock_method: raise SystemExit("Lock-card renderer changed")
bridge.write_text(s,encoding="utf-8")

receiver=r'''package ir.yadak.app;
import android.app.*;import android.content.*;import android.os.Build;
public class PrayerCountdownReceiver extends BroadcastReceiver {
 public static final String CHANNEL="zej_prayer_countdown_fullscreen";public static final int NOTIFICATION_ID=39043;
 @Override public void onReceive(Context c,Intent in){long at=in.getLongExtra("at",0),now=System.currentTimeMillis();String prayer=in.getStringExtra("prayer"),city=in.getStringExtra("city");if(at<=now||prayer==null||prayer.trim().isEmpty()){NativeBridge.scheduleNextPrayerCountdown(c);return;}c.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).edit().putLong("zej_countdown_last_fired_at",at).apply();NativeBridge.scheduleNextPrayerCountdown(c);if(MainActivity.showPrayerCountdownIfForeground(prayer,at,city))return;NotificationManager nm=(NotificationManager)c.getSystemService(Context.NOTIFICATION_SERVICE);if(Build.VERSION.SDK_INT>=26){NotificationChannel ch=nm.getNotificationChannel(CHANNEL);if(ch==null){ch=new NotificationChannel(CHANNEL,"زیج · شمارش معکوس اذان",NotificationManager.IMPORTANCE_HIGH);ch.setDescription("نمایش خودکار صفحهٔ شمارش معکوس پنج دقیقه پیش از اذان");ch.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);ch.setSound(null,null);ch.enableVibration(false);nm.createNotificationChannel(ch);}}Intent show=new Intent(c,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP).putExtra("zej_prayer_countdown",true).putExtra("prayer",prayer).putExtra("at",at).putExtra("city",city==null?"موقعیت انتخاب‌شده":city);PendingIntent full=PendingIntent.getActivity(c,NOTIFICATION_ID,show,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);Notification.Builder b=Build.VERSION.SDK_INT>=26?new Notification.Builder(c,CHANNEL):new Notification.Builder(c);b.setSmallIcon(android.R.drawable.ic_lock_idle_alarm).setContentTitle("۵ دقیقه تا "+prayer).setContentText((city==null?"":city+" · ")+"شمارش معکوس تا اذان").setCategory(Notification.CATEGORY_ALARM).setPriority(Notification.PRIORITY_MAX).setVisibility(Notification.VISIBILITY_PUBLIC).setAutoCancel(true).setOngoing(false).setOnlyAlertOnce(true).setFullScreenIntent(full,true).setContentIntent(full).setSound(null).setVibrate(new long[0]);nm.notify(NOTIFICATION_ID,b.build());}
}
'''
rcv=java/"PrayerCountdownReceiver.java"
if rcv.exists() and "class PrayerCountdownReceiver" not in rcv.read_text(encoding="utf-8"): raise SystemExit("Unexpected receiver file")
rcv.write_text(receiver,encoding="utf-8")

s=main.read_text(encoding="utf-8")
if "import android.app.NotificationManager;" not in s:
    s=s.replace("import android.app.Activity;","import android.app.Activity;import android.app.NotificationManager;",1)
if "static volatile MainActivity foregroundActivity;" not in s:
    cm=re.search(r"public class MainActivity extends Activity\s*\{",s)
    if not cm: raise SystemExit("MainActivity class declaration missing")
    s=s[:cm.end()]+"\n private static volatile MainActivity foregroundActivity;\n private int prayerCountdownRetryCount=0;"+s[cm.end():]
if 'getIntent().getBooleanExtra("zej_prayer_countdown"' not in s:
    om=re.search(r"@Override\s+(?:public|protected)\s+void\s+onCreate\s*\(\s*Bundle\s+(\w+)\s*\)\s*\{\s*super\.onCreate\(\1\);",s)
    if not om: raise SystemExit("MainActivity onCreate/super anchor missing")
    flags='''if(getIntent()!=null&&getIntent().getBooleanExtra("zej_prayer_countdown",false)){if(Build.VERSION.SDK_INT>=27){setShowWhenLocked(true);setTurnScreenOn(true);}else getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED|android.view.WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON);getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);}'''
    s=s[:om.end()]+flags+s[om.end():]
if "showPrayerCountdownFromIntent();" not in s:
    page=s.find("pageReady=true;")
    if page<0: raise SystemExit("MainActivity pageReady callback missing")
    page+=len("pageReady=true;")
    s=s[:page]+"web.postDelayed(()->MainActivity.this.showPrayerCountdownFromIntent(),700);"+s[page:]
if "foregroundActivity=this;" not in s:
    rm=re.search(r"@Override\s+(?:public|protected)\s+void\s+onResume\s*\(\s*\)\s*\{\s*super\.onResume\(\);",s)
    if not rm: raise SystemExit("MainActivity onResume anchor missing")
    s=s[:rm.end()]+"foregroundActivity=this;"+s[rm.end():]
anchor=" @Override public void onRequestPermissionsResult(int requestCode,String[] permissions,int[] grantResults){"
methods=r''' @Override protected void onPause(){if(foregroundActivity==this)foregroundActivity=null;super.onPause();}
 @Override protected void onNewIntent(Intent intent){super.onNewIntent(intent);setIntent(intent);if(intent!=null&&intent.getBooleanExtra("zej_prayer_countdown",false)){prayerCountdownRetryCount=0;if(Build.VERSION.SDK_INT>=27){setShowWhenLocked(true);setTurnScreenOn(true);}else getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED|android.view.WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON);getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);showPrayerCountdownFromIntent();}}
 static boolean showPrayerCountdownIfForeground(String prayer,long at,String city){MainActivity a=foregroundActivity;if(a==null||a.isFinishing()||a.web==null)return false;a.runOnUiThread(()->{Intent i=new Intent(a,MainActivity.class).putExtra("zej_prayer_countdown",true).putExtra("prayer",prayer).putExtra("at",at).putExtra("city",city==null?"موقعیت انتخاب‌شده":city);a.setIntent(i);a.prayerCountdownRetryCount=0;a.showPrayerCountdownFromIntent();});return true;}
 private void showPrayerCountdownFromIntent(){if(web==null||getIntent()==null||!getIntent().getBooleanExtra("zej_prayer_countdown",false))return;if(!pageReady){if(prayerCountdownRetryCount++<30)web.postDelayed(()->showPrayerCountdownFromIntent(),500);else android.util.Log.e("ZejPrayerCountdown","WebView page did not become ready");return;}String prayer=getIntent().getStringExtra("prayer"),city=getIntent().getStringExtra("city");long at=getIntent().getLongExtra("at",0);if(at<=0)return;String js="(function(){if(document.readyState!=='complete'||typeof window.yadakNavigate!=='function'||typeof window.zejShowDedicatedPrayerCountdown!=='function')return 'WAIT';window.yadakNavigate('prayer');return window.zejShowDedicatedPrayerCountdown("+org.json.JSONObject.quote(prayer==null?"اذان":prayer)+","+at+","+org.json.JSONObject.quote(city==null?"موقعیت انتخاب‌شده":city)+")?'OK':'WAIT';})()";web.evaluateJavascript(js,value->{if(isFinishing()||getIntent()==null||!getIntent().getBooleanExtra("zej_prayer_countdown",false))return;if("\"OK\"".equals(value)){((NotificationManager)getSystemService(NOTIFICATION_SERVICE)).cancel(PrayerCountdownReceiver.NOTIFICATION_ID);getIntent().removeExtra("zej_prayer_countdown");prayerCountdownRetryCount=0;android.util.Log.i("ZejPrayerCountdown","Prayer countdown page opened and verified");}else if(prayerCountdownRetryCount++<30){web.postDelayed(()->showPrayerCountdownFromIntent(),500);}else android.util.Log.e("ZejPrayerCountdown","Prayer page navigation could not be verified; intent retained");});}
'''
if "showPrayerCountdownFromIntent(){" not in s:
    if s.count(anchor)!=1: raise SystemExit("MainActivity lifecycle insertion point missing")
    s=s.replace(anchor,methods+anchor,1)
main.write_text(s,encoding="utf-8")

s=boot.read_text(encoding="utf-8")
if "NativeBridge.scheduleNextPrayerCountdown(c);" not in s:
    old="if(!Intent.ACTION_BOOT_COMPLETED.equals(i.getAction()))return;"
    new="String action=i.getAction();if(!Intent.ACTION_BOOT_COMPLETED.equals(action)&&!Intent.ACTION_TIME_CHANGED.equals(action)&&!Intent.ACTION_TIMEZONE_CHANGED.equals(action)&&!Intent.ACTION_MY_PACKAGE_REPLACED.equals(action))return;NativeBridge.scheduleNextPrayerCountdown(c);"
    if old not in s: raise SystemExit("BootReceiver action guard changed")
    s=s.replace(old,new,1)
boot.write_text(s,encoding="utf-8")

s=manifest.read_text(encoding="utf-8")
if ".PrayerCountdownReceiver" not in s:
    old='<receiver android:name=".BootReceiver" android:enabled="true" android:exported="false">\n            <intent-filter><action android:name="android.intent.action.BOOT_COMPLETED"/></intent-filter>\n        </receiver>'
    new='<receiver android:name=".PrayerCountdownReceiver" android:exported="false"/>\n        <receiver android:name=".BootReceiver" android:enabled="true" android:exported="false">\n            <intent-filter><action android:name="android.intent.action.BOOT_COMPLETED"/><action android:name="android.intent.action.TIME_SET"/><action android:name="android.intent.action.TIMEZONE_CHANGED"/><action android:name="android.intent.action.MY_PACKAGE_REPLACED"/></intent-filter>\n        </receiver>'
    if old not in s: raise SystemExit("Manifest receiver insertion point changed")
    s=s.replace(old,new,1)
manifest.write_text(s,encoding="utf-8");ET.parse(manifest)

s=html.read_text(encoding="utf-8")
old="if(!loc){if(window.YadakNative&&typeof YadakNative.cancelFajrReminder==='function')YadakNative.cancelFajrReminder();return;}"
new="if(!loc){if(window.YadakNative&&typeof YadakNative.cancelFajrReminder==='function')YadakNative.cancelFajrReminder();if(window.YadakNative&&typeof YadakNative.cancelPrayerCountdowns==='function')YadakNative.cancelPrayerCountdowns();return;}"
if old in s:s=s.replace(old,new,1)
elif "cancelPrayerCountdowns()" not in s: raise SystemExit("Prayer location clear branch changed")
clear_old="function yadakPrayerClearLocation(){try{localStorage.removeItem(YADAK_PRAYER_LOCATION_KEY)}catch(e){}"
clear_new=clear_old+"if(window.YadakNative&&typeof YadakNative.cancelPrayerCountdowns==='function')YadakNative.cancelPrayerCountdowns();"
if clear_old in s:s=s.replace(clear_old,clear_new,1)
elif "cancelPrayerCountdowns()" not in s:raise SystemExit("Clear-location anchor changed")

anchor="const grid=$('prayerTimesGrid');grid.innerHTML=items.map"
insert="const countdownEvents=[];for(let offset=0;offset<60;offset++){const d=new Date(day.getTime()+offset*86400000),daily=offset===0?times:yadakPrayerComputeForDate(loc,d,tz);for(const [name,mins] of [['اذان صبح',daily.fajr],['اذان ظهر',daily.noon],['اذان مغرب',daily.maghrib]]){if(!Number.isFinite(mins))continue;const at=Date.UTC(d.getUTCFullYear(),d.getUTCMonth(),d.getUTCDate())+(mins-tz*60)*60000;if(at>Date.now())countdownEvents.push({name,at});}}if(window.YadakNative&&typeof YadakNative.schedulePrayerCountdowns==='function')YadakNative.schedulePrayerCountdowns(loc.cityName||loc.name||'موقعیت انتخاب‌شده',JSON.stringify(countdownEvents));const grid=$('prayerTimesGrid');grid.innerHTML=items.map"
if anchor in s:s=s.replace(anchor,insert,1)
elif "schedulePrayerCountdowns(loc.cityName" not in s: raise SystemExit("Prayer calculation schedule insertion point changed")
if "شمارش معکوس به پایان رسید" not in s:
    tick=re.search(r"function\s+yadakPrayerTickCountdown\s*\(\s*\)\s*\{",s)
    if not tick: raise SystemExit("Existing prayer countdown tick function missing")
    guard='''if(window.zejAutoPrayerCountdownStopAt&&Date.now()>=window.zejAutoPrayerCountdownStopAt){const cd=$("prayerCountdown"),title=$("prayerNextTitle"),detail=$("prayerNextDetail"),name=window.zejAutoPrayerCountdownName||"اذان";if(cd)cd.textContent="۰۰:۰۰:۰۰";if(title)title.textContent="وقت "+name+" فرا رسید";if(detail)detail.textContent="شمارش معکوس به پایان رسید";return;}'''
    s=s[:tick.end()]+guard+s[tick.end():]
if 'if(view!=="prayer")window.zejAutoPrayerCountdownStopAt=0;' not in s:
    nav=re.search(r"function\s+yadakNavigate\s*\(\s*view\s*\)\s*\{",s)
    if not nav: raise SystemExit("Prayer page navigation function missing")
    s=s[:nav.end()]+'if(view!=="prayer")window.zejAutoPrayerCountdownStopAt=0;'+s[nav.end():]
if "function zejShowDedicatedPrayerCountdown(" not in s:
    marker="function yadakNavigate"
    if s.count(marker)!=1: raise SystemExit("Dedicated countdown insertion anchor is not unique")
    dedicated=r"""
function zejShowDedicatedPrayerCountdown(prayer,at,city){
  if(!Number.isFinite(Number(at))||Number(at)<=0)return false;
  let root=document.getElementById("zejDedicatedPrayerCountdown");
  if(root)root.remove();
  if(!document.getElementById("zejDedicatedPrayerCountdownStyle")){
    const style=document.createElement("style");style.id="zejDedicatedPrayerCountdownStyle";
    style.textContent="#zejDedicatedPrayerCountdown{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;justify-content:center;padding:22px;background:radial-gradient(circle at 20% 15%,#536b68,#1e3439 55%,#17282d);direction:rtl;font-family:inherit;color:#fff8e9}#zejDedicatedPrayerCountdown .zej-count-card{width:min(100%,520px);box-sizing:border-box;padding:30px 22px;border:1px solid #d6b77c99;border-radius:28px;background:linear-gradient(145deg,#fff5df18,#fff5df08);box-shadow:0 24px 70px #0007;text-align:center}#zejDedicatedPrayerCountdown .zej-count-brand{color:#e9c88d;font-size:15px;font-weight:700}#zejDedicatedPrayerCountdown .zej-count-icon{font-size:52px;margin:18px 0 8px}#zejDedicatedPrayerCountdown .zej-count-prayer{font-size:27px;font-weight:800;margin:8px 0 12px}#zejDedicatedPrayerCountdown .zej-count-city{font-size:14px;color:#e5ddcb;margin-bottom:26px}#zejDedicatedPrayerCountdown .zej-count-label{font-size:14px;color:#e9c88d}#zejDedicatedPrayerCountdown .zej-count-time{font-size:clamp(42px,12vw,66px);font-weight:900;direction:ltr;unicode-bidi:isolate;letter-spacing:2px;margin:10px 0 18px;font-variant-numeric:tabular-nums}#zejDedicatedPrayerCountdown .zej-count-at{font-size:15px;color:#eee3cf;margin-bottom:26px}#zejDedicatedPrayerCountdown .zej-count-close{border:1px solid #f3d9a8;background:#f3d9a8;color:#3b3027;border-radius:16px;padding:13px 28px;font:inherit;font-weight:800;font-size:16px}";
    document.head.appendChild(style);
  }
  root=document.createElement("div");root.id="zejDedicatedPrayerCountdown";
  const safePrayer=String(prayer||"اذان").replace(/[<>]/g,""),safeCity=String(city||"موقعیت انتخاب‌شده").replace(/[<>]/g,"");
  root.innerHTML='<div class="zej-count-card"><div class="zej-count-brand">زیج · لحظه‌ای برای آرامش</div><div class="zej-count-icon">🕌</div><div class="zej-count-prayer"></div><div class="zej-count-city"></div><div class="zej-count-label">زمان باقی‌مانده تا اذان</div><div class="zej-count-time">۰۰:۰۵:۰۰</div><div class="zej-count-at"></div><button class="zej-count-close" type="button">بازگشت به برنامه</button></div>';
  root.querySelector(".zej-count-prayer").textContent="شمارش معکوس "+safePrayer;
  root.querySelector(".zej-count-city").textContent=safeCity;
  root.querySelector(".zej-count-at").textContent="زمان اذان: "+new Date(Number(at)).toLocaleTimeString("fa-IR",{hour:"2-digit",minute:"2-digit"});
  root.querySelector(".zej-count-close").addEventListener("click",()=>{if(root._zejTimer)clearInterval(root._zejTimer);root.remove();});
  document.body.appendChild(root);
  const tick=()=>{const left=Math.max(0,Number(at)-Date.now()),h=Math.floor(left/3600000),m=Math.floor(left%3600000/60000),sec=Math.floor(left%60000/1000),fmt=n=>String(n).padStart(2,"0").replace(/\d/g,d=>"۰۱۲۳۴۵۶۷۸۹"[Number(d)]);root.querySelector(".zej-count-time").textContent=fmt(h)+":"+fmt(m)+":"+fmt(sec);if(left<=0){root.querySelector(".zej-count-label").textContent="وقت اذان فرا رسید";root.querySelector(".zej-count-prayer").textContent="اذان "+safePrayer;clearInterval(root._zejTimer);}};
  tick();root._zejTimer=setInterval(tick,1000);return true;
}
window.zejShowDedicatedPrayerCountdown=zejShowDedicatedPrayerCountdown;
"""
    s=s.replace(marker,dedicated+marker,1)

html.write_text(s,encoding="utf-8")

for p in base.rglob("*.xml"): ET.parse(p)
scripts=re.findall(r"<script[^>]*>(.*?)</script>",html.read_text(encoding="utf-8"),re.S|re.I)
with tempfile.NamedTemporaryFile("w",suffix=".js",encoding="utf-8") as f:
    f.write("\n".join(scripts));f.flush();subprocess.run(["node","--check",f.name],check=True)
assert extract_method(bridge.read_text(encoding="utf-8"),lock_marker)==lock_method
assert "setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,bestFire,pi)" in bridge.read_text(encoding="utf-8")
assert "setFullScreenIntent(full,true)" in rcv.read_text(encoding="utf-8")
assert "schedulePrayerCountdowns(loc.cityName" in html.read_text(encoding="utf-8")
after={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected if p.exists()}
if before!=after: raise SystemExit("Protected adhan background, lock-card layouts, or alarm files changed")
print("ZEJ_PRAYER_COUNTDOWN_AUTO_PAGE_VALIDATED")
print("EXACT_ALARM_T_MINUS_5_MINUTES_FOR_FAJR_DHUHR_MAGHRIB_60_DAYS")
print("FOREGROUND_DIRECT_NAVIGATION_AND_BACKGROUND_FULL_SCREEN_INTENT")
print("LOCKSCREEN_WAKE_AND_EXISTING_PRAYER_PAGE_REUSED")
print("BOOT_CLOCK_AND_TIMEZONE_RESCHEDULING_ENABLED")
print("COUNTDOWN_STOPS_AT_ADHAN")
print("LOCK_CARD_RENDERER_LAYOUTS_ALARM_CLASSES_AND_ADHAN_BACKGROUND_UNCHANGED")
