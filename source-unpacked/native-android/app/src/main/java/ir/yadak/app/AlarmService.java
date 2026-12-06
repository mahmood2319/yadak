package ir.yadak.app;
import android.app.*;import android.content.*;import android.media.*;import android.os.*;import org.json.JSONObject;import java.io.File;
public class AlarmService extends Service {
 public static final String PLAY="play",STOP="stop",SET_VOLUME="set_volume"; private MediaPlayer player; private PowerManager.WakeLock lock; private AudioManager audioManager; private int previousAlarmVolume=-1; private boolean adhanVolumeChanged=false;
 private static final String WAKE_CHANNEL="yadak_wake_alarm_v3", ADHAN_CHANNEL="yadak_adhan_native_v2";
 private static final String ACTIVE_ID="active_alarm_id", ACTIVE_OPTIONS="active_alarm_options", ACTIVE_PATH="active_alarm_path";
 @Override public void onCreate(){super.onCreate();createChannel(WAKE_CHANNEL,"یادک · بیدارباش",true);createChannel(ADHAN_CHANNEL,"یادک · اذان",true);}
 private void createChannel(String id,String name,boolean publicVisibility){if(Build.VERSION.SDK_INT>=26){NotificationChannel ch=new NotificationChannel(id,name,NotificationManager.IMPORTANCE_HIGH);ch.setLockscreenVisibility(publicVisibility?Notification.VISIBILITY_PUBLIC:Notification.VISIBILITY_PRIVATE);ch.setSound(null,null);getSystemService(NotificationManager.class).createNotificationChannel(ch);}}
 @Override public int onStartCommand(Intent i,int flags,int startId){
  if(i==null){
   android.content.SharedPreferences saved=getSharedPreferences("yadak_native",MODE_PRIVATE);
   String savedId=saved.getString(ACTIVE_ID,null),savedJson=saved.getString(ACTIVE_OPTIONS,null),savedPath=saved.getString(ACTIVE_PATH,"");
   if(savedId==null||savedJson==null){AlarmDiagnostics.record(this,"SERVICE_RESTART_WITHOUT_SAVED_ALARM");return START_NOT_STICKY;}
   AlarmDiagnostics.record(this,"SERVICE_RESTART_RESTORING id="+savedId);
   i=new Intent(this,AlarmService.class).setAction(PLAY).putExtra("id",savedId).putExtra("options",savedJson).putExtra("soundPath",savedPath);
  }
  if(SET_VOLUME.equals(i.getAction())){float volume=Math.max(0f,Math.min(1f,i.getFloatExtra("volume",1f)));if(player!=null){try{player.setVolume(volume,volume);AlarmDiagnostics.record(this,"PLAYER_VOLUME_CHANGED value="+volume);}catch(Exception e){AlarmDiagnostics.record(this,"PLAYER_VOLUME_FAILED "+e.getMessage());}}return START_STICKY;}
  if(STOP.equals(i.getAction())){AlarmDiagnostics.record(this,"SERVICE_STOP_REQUEST");getSharedPreferences("yadak_native",MODE_PRIVATE).edit().remove(ACTIVE_ID).remove(ACTIVE_OPTIONS).remove(ACTIVE_PATH).apply();stopPlayback();stopForeground(true);stopSelf();return START_NOT_STICKY;}
  String id=i.getStringExtra("id"),json=i.getStringExtra("options"),path=i.getStringExtra("soundPath");JSONObject o;try{o=new JSONObject(json==null?"{}":json);}catch(Exception e){o=new JSONObject();}
  getSharedPreferences("yadak_native",MODE_PRIVATE).edit().putString(ACTIVE_ID,id).putString(ACTIVE_OPTIONS,json==null?"{}":json).putString(ACTIVE_PATH,path==null?"":path).apply();
  boolean alarm=o.optBoolean("alarm",false),wakeAlarm=o.optBoolean("wakeAlarm",false);boolean adhan=id!=null&&id.startsWith("yadak_adhan_");
  AlarmDiagnostics.record(this,"SERVICE_START id="+id+" alarm="+alarm+" wakeAlarm="+wakeAlarm+" api="+Build.VERSION.SDK_INT+" fullScreenAllowed="+(Build.VERSION.SDK_INT<34||getSystemService(NotificationManager.class).canUseFullScreenIntent()));
  String title=o.optString("title","یادک"),body=o.optString("body","وقت یادآوری رسیده است");
  Intent main=new Intent(this,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);
  PendingIntent content=PendingIntent.getActivity(this,0,main,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
  Intent full=new Intent(this,AlarmActivity.class).putExtra("id",id).putExtra("options",json).putExtra("soundPath",path).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);
  PendingIntent fullPi=PendingIntent.getActivity(this,Math.abs(id==null?0:id.hashCode()),full,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
  String channel=wakeAlarm?WAKE_CHANNEL:ADHAN_CHANNEL;
  Notification.Builder nb=Build.VERSION.SDK_INT>=26?new Notification.Builder(this,channel):new Notification.Builder(this);
  nb.setSmallIcon(android.R.drawable.ic_lock_idle_alarm).setContentTitle(title).setContentText(body).setContentIntent((wakeAlarm||adhan)?fullPi:content).setCategory((wakeAlarm||adhan||alarm)?Notification.CATEGORY_ALARM:Notification.CATEGORY_REMINDER).setPriority(Notification.PRIORITY_MAX).setVisibility((wakeAlarm||adhan)?Notification.VISIBILITY_PUBLIC:Notification.VISIBILITY_PRIVATE).setOngoing(alarm);
  if(wakeAlarm||adhan)nb.setFullScreenIntent(fullPi,true);
  try { startForeground(wakeAlarm?702:701,nb.build()); AlarmDiagnostics.record(this,"FOREGROUND_POSTED wakeAlarm="+wakeAlarm+" channel="+channel+" fullScreen="+(wakeAlarm||adhan)); } catch(Exception e) { AlarmDiagnostics.record(this,"FOREGROUND_FAILED "+e.getClass().getSimpleName()+": "+e.getMessage()); android.util.Log.e("YadakAlarm","startForeground failed",e); stopSelf(); return START_NOT_STICKY; }
  PowerManager pm=(PowerManager)getSystemService(POWER_SERVICE);lock=pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK,"Yadak:Audio");if(!lock.isHeld())lock.acquire(35*60*1000L);
  play(path,alarm && !adhan,adhan);return START_STICKY;
 }
 private void play(String path,boolean loop,boolean adhan){stopPlayerOnly();restoreAdhanVolume();try{
  if((path==null||path.isEmpty())&&!loop){stopForeground(true);stopSelf();return;}
  if(adhan){
   try{
    audioManager=(AudioManager)getSystemService(AUDIO_SERVICE);
    if(audioManager!=null){
     previousAlarmVolume=audioManager.getStreamVolume(AudioManager.STREAM_ALARM);
     int max=audioManager.getStreamMaxVolume(AudioManager.STREAM_ALARM);
     int medium=Math.max(1,Math.round(max*0.55f));
     if(previousAlarmVolume<medium){audioManager.setStreamVolume(AudioManager.STREAM_ALARM,medium,0);adhanVolumeChanged=true;AlarmDiagnostics.record(this,"ADHAN_ALARM_VOLUME_RAISED from="+previousAlarmVolume+" to="+medium);}
    }
   }catch(Exception e){AlarmDiagnostics.record(this,"ADHAN_VOLUME_SETUP_FAILED "+e.getMessage());}
  }
  player=new MediaPlayer();player.setWakeMode(this,PowerManager.PARTIAL_WAKE_LOCK);player.setAudioAttributes(new AudioAttributes.Builder().setUsage((loop||adhan)?AudioAttributes.USAGE_ALARM:AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build());
  if(path!=null&&!path.isEmpty()&&new File(path).exists())player.setDataSource(path);else player.setDataSource(this,android.media.RingtoneManager.getDefaultUri(android.media.RingtoneManager.TYPE_ALARM));
  player.setLooping(loop);AlarmDiagnostics.record(this,"PLAYER_PREPARING loop="+loop+" path="+(path==null?"default":path));player.setOnPreparedListener(mp->{try{mp.start();AlarmDiagnostics.record(this,"PLAYER_STARTED loop="+loop+" duration="+mp.getDuration());}catch(Exception e){android.util.Log.e("YadakAlarm","MediaPlayer start failed",e);}});
  player.setOnErrorListener((mp,what,extra)->{AlarmDiagnostics.record(this,"PLAYER_ERROR what="+what+" extra="+extra);android.util.Log.e("YadakAlarm","MediaPlayer error "+what+"/"+extra);stopPlayerOnly();return true;});
  player.setOnCompletionListener(mp->{AlarmDiagnostics.record(this,"PLAYER_COMPLETED loop="+loop);if(!loop){stopPlayback();stopForeground(true);stopSelf();}});player.prepareAsync();
 }catch(Exception e){AlarmDiagnostics.record(this,"PLAYER_SETUP_FAILED "+e.getClass().getSimpleName()+": "+e.getMessage());android.util.Log.e("YadakAlarm","Playback setup failed",e);stopPlayback();stopForeground(true);stopSelf();}}
 private void stopPlayerOnly(){if(player!=null){try{if(player.isPlaying())player.stop();}catch(Exception ignored){}try{player.release();}catch(Exception ignored){}player=null;}}
 private void restoreAdhanVolume(){
  if(adhanVolumeChanged&&audioManager!=null&&previousAlarmVolume>=0){
   try{audioManager.setStreamVolume(AudioManager.STREAM_ALARM,previousAlarmVolume,0);AlarmDiagnostics.record(this,"ADHAN_ALARM_VOLUME_RESTORED value="+previousAlarmVolume);}catch(Exception e){AlarmDiagnostics.record(this,"ADHAN_VOLUME_RESTORE_FAILED "+e.getMessage());}
  }
  adhanVolumeChanged=false;previousAlarmVolume=-1;audioManager=null;
 }
 private void stopPlayback(){stopPlayerOnly();restoreAdhanVolume();if(lock!=null&&lock.isHeld()){lock.release();lock=null;}}
 @Override public void onTaskRemoved(Intent rootIntent){AlarmDiagnostics.record(this,"SERVICE_TASK_REMOVED");super.onTaskRemoved(rootIntent);}
 @Override public void onDestroy(){AlarmDiagnostics.record(this,"SERVICE_DESTROYED");stopPlayback();super.onDestroy();}
 @Override public IBinder onBind(Intent i){return null;}
}
