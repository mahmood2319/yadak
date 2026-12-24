from pathlib import Path
import re

root=Path("project/native-android/app/src/main")
nb=root/"java/ir/yadak/app/NativeBridge.java"
s=nb.read_text(encoding="utf-8")
if "ZejPrayerCardColor" in s:
    raise SystemExit("color rotation already present")
needle='''  NotificationManager nm=(NotificationManager)activity.getSystemService(Context.NOTIFICATION_SERVICE);
  if(city==null||city.trim().isEmpty()||prayer==null||prayer.trim().isEmpty()||targetAt<=System.currentTimeMillis()){nm.cancel(39040);return false;}'''
repl='''  NotificationManager nm=(NotificationManager)activity.getSystemService(Context.NOTIFICATION_SERVICE);
  if(city==null||city.trim().isEmpty()||prayer==null||prayer.trim().isEmpty()||targetAt<=System.currentTimeMillis()){nm.cancel(39040);return;}
  activity.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).edit()
   .putString("zej_card_city",city).putString("zej_card_prayer",prayer)
   .putLong("zej_card_target",targetAt).putString("zej_card_reminders",remindersJson==null?"[]":remindersJson).apply();
  PrayerCardColorReceiver.schedule(activity);'''
if s.count(needle)!=1: raise SystemExit("NativeBridge update anchor mismatch")
s=s.replace(needle,repl,1)
needle2='''  for(android.widget.RemoteViews rv:views){
   rv.setTextViewText(R.id.zej_lock_brand,"زیج");'''
repl2='''  int cardDrawable=PrayerCardColorReceiver.drawableFor(System.currentTimeMillis());
  for(android.widget.RemoteViews rv:views){
   rv.setInt(R.id.zej_lock_root,"setBackgroundResource",cardDrawable);
   rv.setTextViewText(R.id.zej_lock_brand,"زیج");'''
if s.count(needle2)!=1: raise SystemExit("RemoteViews anchor mismatch")
s=s.replace(needle2,repl2,1)
nb.write_text(s,encoding="utf-8")

for name in ["notification_zej_prayer_compact.xml","notification_zej_prayer_expanded.xml"]:
    p=root/"res/layout"/name
    x=p.read_text(encoding="utf-8")
    x=x.replace('<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"','<LinearLayout android:id="@+id/zej_lock_root" xmlns:android="http://schemas.android.com/apk/res/android"',1)
    p.write_text(x,encoding="utf-8")

for i,color in enumerate(["#FFE6D6","#E0F0E8","#DCEBFA","#EAE1F5","#FFF0C9","#D9EEF0","#F3DFE8","#E8E8DC"]):
    drawable=root/"res/drawable"/f"zej_lock_color_{i}.xml"
    drawable.write_text("""<?xml version="1.0" encoding="utf-8"?>\n<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">\n <solid android:color="%s"/>\n <corners android:radius="22dp"/>\n <stroke android:width="1dp" android:color="#D7B48D"/>\n</shape>\n""" % color,encoding="utf-8")

receiver=root/"java/ir/yadak/app/PrayerCardColorReceiver.java"
receiver.write_text(r'''package ir.yadak.app;

import android.app.*;
import android.content.*;
import android.os.Build;
import android.view.View;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;
import java.text.DateFormat;
import java.util.Date;
import java.util.Locale;

public class PrayerCardColorReceiver extends BroadcastReceiver {
  private static final int ID=39040;
  private static final String CHANNEL="zej_prayer_lock_status_v2";
  private static final long THREE_HOURS=3L*60L*60L*1000L;
  private static final int[] COLORS={0xFFFFE6D6,0xFFE0F0E8,0xFFDCEBFA,0xFFEAE1F5,0xFFFFF0C9,0xFFD9EEF0,0xFFF3DFE8,0xFFE8E8DC};

  public static int colorFor(long now){long slot=Math.floorDiv(now,THREE_HOURS);return COLORS[(int)Math.floorMod(slot,COLORS.length)];}
  public static int drawableFor(long now){long slot=Math.floorDiv(now,THREE_HOURS);int i=(int)Math.floorMod(slot,COLORS.length);switch(i){
    case 0:return R.drawable.zej_lock_color_0;case 1:return R.drawable.zej_lock_color_1;
    case 2:return R.drawable.zej_lock_color_2;case 3:return R.drawable.zej_lock_color_3;
    case 4:return R.drawable.zej_lock_color_4;case 5:return R.drawable.zej_lock_color_5;
    case 6:return R.drawable.zej_lock_color_6;default:return R.drawable.zej_lock_color_7;
  }}
  public static void schedule(Context c){
    long now=System.currentTimeMillis(),next=(Math.floorDiv(now,THREE_HOURS)+1)*THREE_HOURS;
    Intent i=new Intent(c,PrayerCardColorReceiver.class);
    PendingIntent pi=PendingIntent.getBroadcast(c,ID+1,i,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
    AlarmManager am=(AlarmManager)c.getSystemService(Context.ALARM_SERVICE);
    if(Build.VERSION.SDK_INT>=31&&!am.canScheduleExactAlarms()){
      am.set(AlarmManager.RTC_WAKEUP,next,pi);
    }else if(Build.VERSION.SDK_INT>=23){
      am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,next,pi);
    }else am.setExact(AlarmManager.RTC_WAKEUP,next,pi);
  }
  @Override public void onReceive(Context c,Intent intent){
    refresh(c);
    schedule(c);
  }
  public static void refresh(Context c){
    try{
      android.content.SharedPreferences p=c.getSharedPreferences("yadak_native",Context.MODE_PRIVATE);
      String city=p.getString("zej_card_city",""),prayer=p.getString("zej_card_prayer","");
      long target=p.getLong("zej_card_target",0);
      if(city.isEmpty()||prayer.isEmpty()||target<=System.currentTimeMillis())return;
      NotificationManager nm=(NotificationManager)c.getSystemService(Context.NOTIFICATION_SERVICE);
      if(Build.VERSION.SDK_INT>=26&&nm.getNotificationChannel(CHANNEL)==null){
        NotificationChannel ch=new NotificationChannel(CHANNEL,"زیج · صفحه قفل",NotificationManager.IMPORTANCE_DEFAULT);
        ch.setDescription("کارت زیج با ساعت، اذان بعدی و یادآورهای فعال");
        ch.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);ch.setSound(null,null);nm.createNotificationChannel(ch);
      }
      String date=DateFormat.getDateInstance(DateFormat.FULL,new Locale("fa","IR")).format(new Date());
      String time=DateFormat.getTimeInstance(DateFormat.SHORT,new Locale("fa","IR")).format(new Date());
      JSONArray reminders=new JSONArray(p.getString("zej_card_reminders","[]"));
      RemoteViews compact=new RemoteViews(c.getPackageName(),R.layout.notification_zej_prayer_compact);
      RemoteViews expanded=new RemoteViews(c.getPackageName(),R.layout.notification_zej_prayer_expanded);
      for(RemoteViews rv:new RemoteViews[]{compact,expanded}){
        rv.setInt(R.id.zej_lock_root,"setBackgroundResource",drawableFor(System.currentTimeMillis()));
        rv.setTextViewText(R.id.zej_lock_brand,"زیج");
        rv.setTextViewText(R.id.zej_lock_date,date+"  ·  "+time);
        rv.setTextViewText(R.id.zej_lock_city,city);
        rv.setTextViewText(R.id.zej_lock_prayer,"اذان بعدی: "+prayer);
        long base=android.os.SystemClock.elapsedRealtime()+Math.max(0,target-System.currentTimeMillis());
        rv.setChronometer(R.id.zej_lock_countdown,base,"%s",true);
        int[] ids={R.id.zej_lock_reminder_1,R.id.zej_lock_reminder_2,R.id.zej_lock_reminder_3};
        for(int n=0;n<3;n++){
          String line="";
          if(n<reminders.length()){
            JSONObject item=reminders.optJSONObject(n);
            if(item!=null)line=(n+1)+". "+item.optString("title","یادآور")+"  ·  "+item.optString("when","");
          }
          rv.setTextViewText(ids[n],line);rv.setViewVisibility(ids[n],line.isEmpty()?View.GONE:View.VISIBLE);
        }
      }
      Intent open=new Intent(c,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);
      PendingIntent content=PendingIntent.getActivity(c,ID,open,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
      Notification.Builder b=Build.VERSION.SDK_INT>=26?new Notification.Builder(c,CHANNEL):new Notification.Builder(c);
      b.setSmallIcon(android.R.drawable.ic_lock_idle_alarm).setContentTitle("زیج · تا "+prayer)
       .setContentText(city+"  ·  یادآورهای فعال").setContentIntent(content)
       .setCategory(Notification.CATEGORY_STATUS).setVisibility(Notification.VISIBILITY_PUBLIC)
       .setPriority(Notification.PRIORITY_DEFAULT).setOngoing(true).setAutoCancel(false)
       .setOnlyAlertOnce(true).setShowWhen(false);
      if(Build.VERSION.SDK_INT>=24)b.setCustomContentView(compact).setCustomBigContentView(expanded).setStyle(new Notification.DecoratedCustomViewStyle());
      else b.setContent(compact);
      nm.notify(ID,b.build());
    }catch(Exception e){android.util.Log.e("ZejPrayerCardColor","Card refresh failed",e);}
  }
}
''',encoding="utf-8")

manifest=root/"AndroidManifest.xml"
m=manifest.read_text(encoding="utf-8")
needle='''        <receiver android:name=".BootReceiver" android:enabled="true" android:exported="false">'''
repl='''        <receiver android:name=".PrayerCardColorReceiver" android:enabled="true" android:exported="false"/>
        <receiver android:name=".BootReceiver" android:enabled="true" android:exported="false">'''
if m.count(needle)!=1: raise SystemExit("manifest receiver anchor mismatch")
manifest.write_text(m.replace(needle,repl,1),encoding="utf-8")

boot=root/"java/ir/yadak/app/BootReceiver.java"
b=boot.read_text(encoding="utf-8")
needle='''if(!Intent.ACTION_BOOT_COMPLETED.equals(i.getAction()))return;Map<String,?> all='''
repl='''if(!Intent.ACTION_BOOT_COMPLETED.equals(i.getAction()))return;PrayerCardColorReceiver.refresh(c);PrayerCardColorReceiver.schedule(c);Map<String,?> all='''
if b.count(needle)!=1: raise SystemExit("boot receiver anchor mismatch")
boot.write_text(b.replace(needle,repl,1),encoding="utf-8")
print("PATCHED: three-hour lock-card color rotation, persisted card state, boot reschedule; adhan assets untouched")
