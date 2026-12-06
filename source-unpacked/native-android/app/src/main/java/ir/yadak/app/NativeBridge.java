package ir.yadak.app;
import android.app.*;import android.content.*;import android.content.pm.PackageManager;import android.net.Uri;import android.os.Build;import android.os.PowerManager;import android.provider.Settings;import android.webkit.JavascriptInterface;import org.json.*;import java.io.*;import java.util.*;
public class NativeBridge {
 private final Activity activity;public NativeBridge(Activity a){activity=a;}
 @JavascriptInterface public String getBundledAdhanAudio(String id){int resource=0;if("rahim".equals(id))resource=R.raw.adhan_rahim;else if("abuzayd".equals(id))resource=R.raw.adhan_abuzayd;else if("sobhdel".equals(id))resource=R.raw.adhan_sobhdel;else if("aghati".equals(id))resource=R.raw.adhan_aghati;if(resource==0)return "";try(InputStream in=activity.getResources().openRawResource(resource);ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] buffer=new byte[8192];int count;while((count=in.read(buffer))!=-1)out.write(buffer,0,count);return android.util.Base64.encodeToString(out.toByteArray(),android.util.Base64.NO_WRAP);}catch(Exception e){android.util.Log.e("ZejAdhan","Bundled audio read failed: "+id,e);return "";}}
 @JavascriptInterface public boolean scheduleNotificationEx(String id,String json){try{JSONObject o=new JSONObject(json);long at=o.optLong("at",0);if(at<=System.currentTimeMillis())return false;String sound=o.optString("sound","");String path="";if(sound.startsWith("data:")){path=saveDataSound(id,sound);if(path.isEmpty())return false;}o.remove("sound");schedule(activity,id,o.toString(),path);return true;}catch(Exception e){android.util.Log.e("YadakNative","scheduleNotificationEx failed",e);return false;}}
 static void schedule(Context c,String id,String json,String path)throws Exception{JSONObject o=new JSONObject(json);o.remove("sound");String cleanJson=o.toString();long at=o.optLong("at",0);if(at<=System.currentTimeMillis())return;Intent i=new Intent(c,AlarmReceiver.class).putExtra("id",id).putExtra("options",cleanJson).putExtra("soundPath",path==null?"":path);PendingIntent pi=PendingIntent.getBroadcast(c,id.hashCode(),i,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);AlarmManager am=(AlarmManager)c.getSystemService(Context.ALARM_SERVICE);if(Build.VERSION.SDK_INT>=31&&!am.canScheduleExactAlarms())throw new SecurityException("Exact alarm permission missing");if(o.optBoolean("alarm",false))am.setAlarmClock(new AlarmManager.AlarmClockInfo(at,pi),pi);else if(Build.VERSION.SDK_INT>=23)am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP,at,pi);else am.setExact(AlarmManager.RTC_WAKEUP,at,pi);c.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).edit().putString("scheduled_"+id,cleanJson).putString("sound_"+id,path==null?"":path).apply();}
 private String saveDataSound(String id,String data)throws Exception{int comma=data.indexOf(',');if(comma<0)return "";byte[] raw=android.util.Base64.decode(data.substring(comma+1),android.util.Base64.DEFAULT);File f=new File(activity.getFilesDir(),"adhan_"+Math.abs(id.hashCode())+".audio");try(FileOutputStream out=new FileOutputStream(f)){out.write(raw);}return f.getAbsolutePath();}
 @JavascriptInterface public void cancelNotification(String id){Intent i=new Intent(activity,AlarmReceiver.class).putExtra("id",id);PendingIntent pi=PendingIntent.getBroadcast(activity,id.hashCode(),i,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);((AlarmManager)activity.getSystemService(Context.ALARM_SERVICE)).cancel(pi);pi.cancel();activity.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).edit().remove("scheduled_"+id).remove("sound_"+id).apply();}
 @JavascriptInterface public String getAlarmSupport(){AlarmManager am=(AlarmManager)activity.getSystemService(Context.ALARM_SERVICE);if(Build.VERSION.SDK_INT>=31&&!am.canScheduleExactAlarms())return "needs_exact_alarm";return "ready";}
 @JavascriptInterface public void requestExactAlarms(){try{if(Build.VERSION.SDK_INT>=31)activity.startActivity(new Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM,Uri.parse("package:"+activity.getPackageName())));}catch(Exception ignored){}}
 @JavascriptInterface public void requestNotificationPermission(){if(Build.VERSION.SDK_INT>=33)activity.runOnUiThread(()->activity.requestPermissions(new String[]{android.Manifest.permission.POST_NOTIFICATIONS},31));}
 @JavascriptInterface public String canOpenAppAtTime(){if(Build.VERSION.SDK_INT>=34)return activity.getSystemService(NotificationManager.class).canUseFullScreenIntent()?"granted":"denied";return "granted";}
 @JavascriptInterface public void requestOpenAppPermission(){try{if(Build.VERSION.SDK_INT>=34)activity.startActivity(new Intent(Settings.ACTION_MANAGE_APP_USE_FULL_SCREEN_INTENT,Uri.parse("package:"+activity.getPackageName())));}catch(Exception ignored){}}
 @JavascriptInterface public void stopAlarm(String id){activity.startService(new Intent(activity,AlarmService.class).setAction(AlarmService.STOP).putExtra("id",id));}
 @JavascriptInterface public void snoozeAlarm(String id,int minutes){stopAlarm(id);try{long at=System.currentTimeMillis()+minutes*60000L;String prior=activity.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).getString("scheduled_"+id,null);JSONObject o=prior==null?new JSONObject():new JSONObject(prior);o.put("at",at);o.put("alarm",true);o.put("wakeAlarm",true);o.put("title",o.optString("title","یادک · بیدارباش"));o.put("body",o.optString("body","وقت بیدار شدنه"));o.put("ringSeconds",0);String path=activity.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).getString("sound_"+id,"");schedule(activity,id,o.toString(),path);savePendingEvent(activity,id,"snooze",at);}catch(Exception ignored){}}
 @JavascriptInterface public void showAlarmDiagnostics(){activity.runOnUiThread(()->{StringBuilder b=new StringBuilder();b.append("مدل گوشی: ").append(Build.MANUFACTURER).append(" ").append(Build.MODEL).append("\nنسخه اندروید: ").append(Build.VERSION.RELEASE).append(" (API ").append(Build.VERSION.SDK_INT).append(")\n\n");AlarmManager am=(AlarmManager)activity.getSystemService(Context.ALARM_SERVICE);b.append("آلارم دقیق: ").append(Build.VERSION.SDK_INT<31?"نیاز ندارد":(am.canScheduleExactAlarms()?"مجاز":"غیرفعال")).append("\n");if(Build.VERSION.SDK_INT>=34)b.append("نمایش تمام‌صفحه: ").append(activity.getSystemService(NotificationManager.class).canUseFullScreenIntent()?"مجاز":"غیرفعال").append("\n");else b.append("نمایش تمام‌صفحه: کنترل جداگانه ندارد\n");b.append("اجازه اعلان: ").append(Build.VERSION.SDK_INT<33?"نیاز ندارد":(activity.checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS)==PackageManager.PERMISSION_GRANTED?"مجاز":"غیرفعال")).append("\n");NotificationManager nm=activity.getSystemService(NotificationManager.class);if(Build.VERSION.SDK_INT>=26){NotificationChannel wake=nm.getNotificationChannel("yadak_wake_alarm_v3");NotificationChannel adhan=nm.getNotificationChannel("yadak_adhan_native_v2");b.append("کانال بیدارباش: ").append(channelState(wake)).append("\nکانال اذان: ").append(channelState(adhan)).append("\n");}PowerManager pm=(PowerManager)activity.getSystemService(Context.POWER_SERVICE);b.append("محدودیت بهینه‌سازی باتری: ").append(pm.isIgnoringBatteryOptimizations(activity.getPackageName())?"استثنا شده":"ممکن است محدود کند").append("\n\n").append("نکته: توقف اجباری برنامه از تنظیمات اندروید می‌تواند آلارم‌ها را تا اجرای دوبارهٔ یادک متوقف کند. بستن از فهرست برنامه‌های اخیر با توقف اجباری فرق دارد.");String trace=activity.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).getString("wake_alarm_trace","");b.append("\n--- گزارش آخرین اجرای بیدارباش ---\n").append(trace.isEmpty()?"هنوز رویدادی ثبت نشده":trace);new AlertDialog.Builder(activity).setTitle("گزارش وضعیت بیدارباش یادک").setMessage(b.toString()).setPositiveButton(Build.VERSION.SDK_INT>=34?"تنظیم مجوز تمام‌صفحه":"بستن",(d,w)->{try{if(Build.VERSION.SDK_INT>=34)activity.startActivity(new Intent(Settings.ACTION_MANAGE_APP_USE_FULL_SCREEN_INTENT,Uri.parse("package:"+activity.getPackageName())));}catch(Exception ignored){}}).setNeutralButton("تنظیمات اعلان",(d,w)->{try{Intent x=new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE,activity.getPackageName());activity.startActivity(x);}catch(Exception ignored){try{activity.startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,Uri.parse("package:"+activity.getPackageName())));}catch(Exception ignoredAgain){}}}).show();});}
 private static String channelState(NotificationChannel c){return c==null?"ایجاد نشده":(c.getImportance()==NotificationManager.IMPORTANCE_NONE?"مسدود":"فعال؛ اهمیت "+c.getImportance());}
 public static void savePendingEvent(Context c,String id,String action){savePendingEvent(c,id,action,0);}
 public static void savePendingEvent(Context c,String id,String action,long until){c.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).edit().putString("event_id",id).putString("event_action",action).putLong("event_until",until).apply();}

 @JavascriptInterface public String exportNativeBackup(){
  try{
   JSONObject root=new JSONObject();root.put("format",1);
   JSONObject saved=new JSONObject();Map<String,?> all=activity.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).getAll();
   for(Map.Entry<String,?> e:all.entrySet()){Object v=e.getValue();if(v instanceof String||v instanceof Boolean||v instanceof Integer||v instanceof Long||v instanceof Float)saved.put(e.getKey(),v);}
   root.put("preferences",saved);
   JSONArray files=new JSONArray();File dir=activity.getFilesDir();File[] list=dir.listFiles();
   if(list!=null)for(File file:list){
    String name=file.getName();if(!name.startsWith("adhan_")||!name.endsWith(".audio")||!file.isFile())continue;
    if(file.length()>20L*1024*1024)throw new IOException("Native audio file too large");
    byte[] bytes=new byte[(int)file.length()];
    try(FileInputStream in=new FileInputStream(file)){int off=0,n;while(off<bytes.length&&(n=in.read(bytes,off,bytes.length-off))>0)off+=n;if(off!=bytes.length)throw new IOException("Incomplete audio file");}
    JSONObject item=new JSONObject();item.put("name",name);item.put("data",android.util.Base64.encodeToString(bytes,android.util.Base64.NO_WRAP));files.put(item);
   }
   root.put("files",files);return root.toString();
  }catch(Exception e){android.util.Log.e("ZejBackup","Native backup export failed",e);return "";}
 }
 @JavascriptInterface public boolean importNativeBackup(String json){
  try{
   JSONObject root=new JSONObject(json);if(root.optInt("format")!=1) return false;
   JSONObject saved=root.getJSONObject("preferences");JSONArray files=root.getJSONArray("files");
   Map<String,String> restored=new HashMap<>();
   for(int i=0;i<files.length();i++){
    JSONObject item=files.getJSONObject(i);String name=item.getString("name");
    if(!name.matches("adhan_[A-Za-z0-9_-]+\\.audio"))return false;
    byte[] bytes=android.util.Base64.decode(item.getString("data"),android.util.Base64.DEFAULT);
    if(bytes.length>20*1024*1024)return false;
    File target=new File(activity.getFilesDir(),name),tmp=new File(activity.getFilesDir(),name+".tmp");
    try(FileOutputStream out=new FileOutputStream(tmp)){out.write(bytes);out.getFD().sync();}
    if(target.exists()&&!target.delete())return false;
    if(!tmp.renameTo(target))return false;
    restored.put(name,target.getAbsolutePath());
   }
   SharedPreferences.Editor editor=activity.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).edit().clear();
   Iterator<String> keys=saved.keys();
   while(keys.hasNext()){
    String key=keys.next();Object value=saved.get(key);
    if(value==JSONObject.NULL)continue;
    if(key.startsWith("sound_")&&value instanceof String){
     String old=(String)value;String base=old.substring(old.lastIndexOf('/')+1);
     value=restored.containsKey(base)?restored.get(base):"";
    }
    if(value instanceof String)editor.putString(key,(String)value);
    else if(value instanceof Boolean)editor.putBoolean(key,(Boolean)value);
    else if(value instanceof Integer)editor.putInt(key,(Integer)value);
    else if(value instanceof Long)editor.putLong(key,(Long)value);
    else if(value instanceof Double)editor.putFloat(key,((Double)value).floatValue());
   }
   if(!editor.commit())return false;
   Map<String,?> restoredPrefs=activity.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).getAll();
   for(Map.Entry<String,?> entry:restoredPrefs.entrySet()){
    String key=entry.getKey();if(!key.startsWith("scheduled_")||!(entry.getValue() instanceof String))continue;
    String id=key.substring("scheduled_".length());Object sound=restoredPrefs.get("sound_"+id);
    try{schedule(activity,id,(String)entry.getValue(),sound instanceof String?(String)sound:"");}catch(Exception scheduleError){android.util.Log.e("ZejBackup","Restored alarm could not be scheduled: "+id,scheduleError);}
   }
   return true;
  }catch(Exception e){android.util.Log.e("ZejBackup","Native backup restore failed",e);return false;}
 }
}
