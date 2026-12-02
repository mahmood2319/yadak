package ir.yadak.app;

import android.app.*;
import android.content.*;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import android.webkit.JavascriptInterface;
import org.json.*;
import java.io.*;

public class NativeBridge {
    private final Activity activity;
    public NativeBridge(Activity a){activity=a;}
    @JavascriptInterface public boolean scheduleNotificationEx(String id,String json){
        try {
            JSONObject o=new JSONObject(json); long at=o.optLong("at",0); if(at<=System.currentTimeMillis()) return false;
            String sound=o.optString("sound",""); String soundPath="";
            if(sound.startsWith("data:")) soundPath=saveDataSound(id,sound);
            Intent i=new Intent(activity,AlarmReceiver.class).putExtra("id",id).putExtra("options",json).putExtra("soundPath",soundPath);
            PendingIntent pi=PendingIntent.getBroadcast(activity,id.hashCode(),i,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
            AlarmManager am=(AlarmManager)activity.getSystemService(ALARM_SERVICE);
            if(Build.VERSION.SDK_INT>=31 && !am.canScheduleExactAlarms()) return false;
            if(o.optBoolean("alarm",false)) am.setAlarmClock(new AlarmManager.AlarmClockInfo(at,pi),pi);
            else if(Build.VERSION.SDK_INT>=23) am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,at,pi);
            else am.setExact(AlarmManager.RTC_WAKEUP,at,pi);
            return true;
        } catch(Exception e){return false;}
    }
    private String saveDataSound(String id,String data) throws Exception {
        int comma=data.indexOf(','); if(comma<0) return "";
        byte[] raw=android.util.Base64.decode(data.substring(comma+1),android.util.Base64.DEFAULT);
        File f=new File(activity.getFilesDir(),"adhan_"+Math.abs(id.hashCode())+".audio");
        try(FileOutputStream out=new FileOutputStream(f)){out.write(raw);}
        return f.getAbsolutePath();
    }
    @JavascriptInterface public void cancelNotification(String id){
        Intent i=new Intent(activity,AlarmReceiver.class).putExtra("id",id);
        PendingIntent pi=PendingIntent.getBroadcast(activity,id.hashCode(),i,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
        ((AlarmManager)activity.getSystemService(ALARM_SERVICE)).cancel(pi); pi.cancel();
    }
    @JavascriptInterface public String getAlarmSupport(){
        AlarmManager am=(AlarmManager)activity.getSystemService(ALARM_SERVICE);
        if(Build.VERSION.SDK_INT>=31 && !am.canScheduleExactAlarms()) return "needs_exact_alarm";
        return "ready";
    }
    @JavascriptInterface public void requestExactAlarms(){try{if(Build.VERSION.SDK_INT>=31)activity.startActivity(new Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM,Uri.parse("package:"+activity.getPackageName())));}catch(Exception ignored){}}
    @JavascriptInterface public void requestNotificationPermission(){if(Build.VERSION.SDK_INT>=33)activity.runOnUiThread(()->activity.requestPermissions(new String[]{android.Manifest.permission.POST_NOTIFICATIONS},31));}
    @JavascriptInterface public String canOpenAppAtTime(){if(Build.VERSION.SDK_INT>=34)return activity.getSystemService(NotificationManager.class).canUseFullScreenIntent()?"granted":"denied";return "granted";}
    @JavascriptInterface public void requestOpenAppPermission(){try{if(Build.VERSION.SDK_INT>=34)activity.startActivity(new Intent(Settings.ACTION_MANAGE_APP_USE_FULL_SCREEN_INTENT,Uri.parse("package:"+activity.getPackageName())));}catch(Exception ignored){}}
    @JavascriptInterface public void stopAlarm(String id){Intent i=new Intent(activity,AlarmService.class).setAction(AlarmService.STOP).putExtra("id",id);activity.startService(i);}
    @JavascriptInterface public void snoozeAlarm(String id,int minutes){
        stopAlarm(id);
        try {
            JSONObject o=new JSONObject();o.put("at",System.currentTimeMillis()+minutes*60000L);o.put("alarm",true);o.put("openApp",true);o.put("title","یادک · بیدارباش");o.put("body","وقت بیدار شدنه");o.put("ringSeconds",0);
            scheduleNotificationEx(id,o.toString());
        }catch(Exception ignored){}
    }
    public static void savePendingEvent(Context c,String id,String action){
        c.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).edit().putString("event_id",id).putString("event_action",action).apply();
    }
}
