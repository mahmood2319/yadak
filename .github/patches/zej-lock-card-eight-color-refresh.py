# Three-hour lock-card color refresh; keep the existing eight gradients and card renderer.
from pathlib import Path
import re, hashlib

base=Path("project/native-android/app/src/main")
java=base/"java/ir/yadak/app/NativeBridge.java"
gradle=Path("project/native-android/app/build.gradle")
protected=[
    base/"assets/adhan_bg.webp",
    base/"res/layout/notification_zej_prayer_compact.xml",
    base/"res/layout/notification_zej_prayer_expanded.xml",
    base/"java/ir/yadak/app/AlarmActivity.java",
    base/"java/ir/yadak/app/AlarmReceiver.java",
    base/"java/ir/yadak/app/AlarmService.java",
]
before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected if p.exists()}

src=java.read_text(encoding="utf-8")
required=[f"R.drawable.zej_lock_scene_{i:02d}" for i in range(8)]
if not all(x in src for x in required):
    raise SystemExit("Expected all eight original lock-card gradient resources")
if "int scene=(hour/3)%8;" not in src:
    raise SystemExit("Expected existing eight-color selector; refusing to alter renderer")

def method_bounds(text, signature):
    start=text.find(signature)
    if start<0: raise SystemExit("Missing method: "+signature)
    brace=text.find("{",start)
    depth=0
    for i in range(brace,len(text)):
        if text[i]=="{": depth+=1
        elif text[i]=="}":
            depth-=1
            if depth==0: return start,i+1
    raise SystemExit("Unbalanced method: "+signature)

renderer_sig="static boolean postPrayerCard(Context context,"
r0,r1=method_bounds(src,renderer_sig)
renderer_before=src[r0:r1]

sig="static void schedulePrayerCardRefresh(Context c,long at)"
a,b=method_bounds(src,sig)
old=src[a:b]
if "setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,at,pi)" not in old:
    raise SystemExit("Unexpected lock-card refresh scheduler; refusing to patch")
new='''static void schedulePrayerCardRefresh(Context c,long at){
 if(at<=System.currentTimeMillis())return;
 java.util.Calendar nextScene=java.util.Calendar.getInstance();
 nextScene.set(java.util.Calendar.MINUTE,0);
 nextScene.set(java.util.Calendar.SECOND,0);
 nextScene.set(java.util.Calendar.MILLISECOND,0);
 nextScene.set(java.util.Calendar.HOUR_OF_DAY,(nextScene.get(java.util.Calendar.HOUR_OF_DAY)/3+1)*3);
 long fireAt=Math.min(at,nextScene.getTimeInMillis());
 Intent intent=new Intent(c,PrayerCardReceiver.class);
 PendingIntent pi=PendingIntent.getBroadcast(c,39042,intent,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
 AlarmManager am=(AlarmManager)c.getSystemService(Context.ALARM_SERVICE);
 if(Build.VERSION.SDK_INT>=31&&am.canScheduleExactAlarms())am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,fireAt,pi);
 else if(Build.VERSION.SDK_INT>=23)am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,fireAt,pi);
 else am.set(AlarmManager.RTC_WAKEUP,fireAt,pi);
}'''
src=src[:a]+new+src[b:]
r0,r1=method_bounds(src,renderer_sig)
if src[r0:r1]!=renderer_before:
    raise SystemExit("Lock-card renderer changed unexpectedly")
java.write_text(src,encoding="utf-8")

g=gradle.read_text(encoding="utf-8")
if 'versionCode 132' not in g or 'versionName "1.0.132"' not in g:
    raise SystemExit("Expected 1.0.132 countdown test build before color refresh patch")
g=g.replace("versionCode 132","versionCode 133",1).replace('versionName "1.0.132"','versionName "1.0.133"',1)
gradle.write_text(g,encoding="utf-8")

after={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected if p.exists()}
if before!=after:
    raise SystemExit("Protected adhan background, lock-card layouts, or alarm files changed")
check=java.read_text(encoding="utf-8")
assert "long fireAt=Math.min(at,nextScene.getTimeInMillis());" in check
assert "setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,fireAt,pi)" in check
assert all(x in check for x in required)
assert renderer_before in check
print("ZEJ_EIGHT_LOCK_CARD_GRADIENTS_PRESERVED")
print("LOCK_CARD_COLOR_REFRESH_SCHEDULED_AT_EACH_NEXT_THREE_HOUR_BOUNDARY")
print("EARLIER_PRAYER_CARD_REFRESH_REMAINS_INTACT")
print("LOCK_CARD_RENDERER_LAYOUTS_ALARMS_AND_ADHAN_BACKGROUND_UNCHANGED")
print("ZEJ_VERSION_1_0_133_READY")

# Rebuild trigger: execute this patch from the current feature branch.
