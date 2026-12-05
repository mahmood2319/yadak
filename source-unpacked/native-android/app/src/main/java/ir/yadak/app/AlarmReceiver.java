package ir.yadak.app;
import android.app.*;import android.content.*;import android.os.Build;import java.util.Calendar;import org.json.JSONObject;import org.json.JSONArray;
public class AlarmReceiver extends BroadcastReceiver {
 @Override public void onReceive(Context c,Intent in){
  String id=in.getStringExtra("id"),json=in.getStringExtra("options"),path=in.getStringExtra("soundPath");JSONObject o;try{o=new JSONObject(json==null?"{}":json);}catch(Exception e){o=new JSONObject();}
  boolean alarm=o.optBoolean("alarm",false),wakeAlarm=o.optBoolean("wakeAlarm",false);boolean hasAudio=path!=null&&!path.isEmpty();
  AlarmDiagnostics.record(c,"RECEIVER id="+id+" alarm="+alarm+" wakeAlarm="+wakeAlarm+" hasAudio="+hasAudio);
  if(alarm||hasAudio){Intent s=new Intent(c,AlarmService.class).setAction(AlarmService.PLAY).putExtra("id",id).putExtra("options",json).putExtra("soundPath",path);try{if(Build.VERSION.SDK_INT>=26)c.startForegroundService(s);else c.startService(s);AlarmDiagnostics.record(c,"SERVICE_START_REQUESTED id="+id);}catch(Exception e){AlarmDiagnostics.record(c,"SERVICE_START_FAILED "+e.getClass().getSimpleName()+": "+e.getMessage());android.util.Log.e("YadakAlarm","Could not start alarm service",e);}}
  else {AlarmDiagnostics.record(c,"REMINDER_BRANCH id="+id);postReminder(c,id,o);}
  scheduleNextRepeat(c,id,o,path);
  // Do not launch an Activity directly from this background receiver.
  // AlarmService posts a HIGH-importance full-screen alarm notification;
  // Android launches AlarmActivity from its fullScreenIntent when allowed.
 }
 private void postReminder(Context c,String id,JSONObject o){
  if(Build.VERSION.SDK_INT>=26){NotificationChannel ch=new NotificationChannel("yadak_reminder_native","یادک · یادآورها",NotificationManager.IMPORTANCE_HIGH);ch.setLockscreenVisibility(Notification.VISIBILITY_PRIVATE);c.getSystemService(NotificationManager.class).createNotificationChannel(ch);}
  Intent open=new Intent(c,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);PendingIntent pi=PendingIntent.getActivity(c,Math.abs(id.hashCode()),open,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
  Notification.Builder b=Build.VERSION.SDK_INT>=26?new Notification.Builder(c,"yadak_reminder_native"):new Notification.Builder(c);
  b.setSmallIcon(android.R.drawable.ic_lock_idle_alarm).setContentTitle(o.optString("title","یادک 🌷")).setContentText(o.optString("body","وقت یادآوری رسیده است")).setContentIntent(pi).setAutoCancel(true).setCategory(Notification.CATEGORY_REMINDER).setPriority(Notification.PRIORITY_HIGH);
  c.getSystemService(NotificationManager.class).notify(id.hashCode(),b.build());
 }
 private void scheduleNextRepeat(Context c,String id,JSONObject o,String path){
  String repeat=o.optString("repeat","none");if("none".equals(repeat)||repeat.isEmpty()){c.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).edit().remove("scheduled_"+id).remove("sound_"+id).apply();return;}
  long now=System.currentTimeMillis(),baseAt=o.optLong("at",now);Calendar base=Calendar.getInstance();base.setTimeInMillis(baseAt);Calendar next=(Calendar)base.clone();
  if("daily".equals(repeat)){do{next.add(Calendar.DAY_OF_YEAR,1);}while(next.getTimeInMillis()<=now);}
  else if("monthly".equals(repeat)){do{next.add(Calendar.MONTH,1);}while(next.getTimeInMillis()<=now);}
  else if("weekly".equals(repeat)){JSONArray days=o.optJSONArray("days");boolean found=false;for(int step=1;step<=8;step++){Calendar candidate=(Calendar)base.clone();candidate.add(Calendar.DAY_OF_YEAR,step);if(candidate.getTimeInMillis()<=now)continue;int dow=candidate.get(Calendar.DAY_OF_WEEK);if(days==null){found=true;next=candidate;break;}for(int j=0;j<days.length();j++)if((days.optInt(j,-1)+1)%7==dow%7){found=true;next=candidate;break;}if(found)break;}if(!found){next=(Calendar)base.clone();next.add(Calendar.DAY_OF_YEAR,7);while(next.getTimeInMillis()<=now)next.add(Calendar.DAY_OF_YEAR,7);}}
  else return;
  try{o.put("at",next.getTimeInMillis());NativeBridge.schedule(c,id,o.toString(),path);}catch(Exception ignored){}
 }
}
