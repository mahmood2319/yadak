package ir.yadak.app;
import android.app.*; import android.content.*; import android.media.*; import android.net.Uri; import android.os.*; import androidx.annotation.Nullable; import org.json.JSONObject; import java.io.File;
public class AlarmService extends Service {
 public static final String PLAY="play",STOP="stop";
 private MediaPlayer player; private PowerManager.WakeLock lock; private String currentId="";
 @Override public void onCreate(){super.onCreate(); if(Build.VERSION.SDK_INT>=26){NotificationChannel ch=new NotificationChannel("yadak_alarm_native","یادک · بیدارباش و اذان",NotificationManager.IMPORTANCE_HIGH);ch.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);ch.setBypassDnd(false);getSystemService(NotificationManager.class).createNotificationChannel(ch);} }
 @Override public int onStartCommand(Intent i,int flags,int startId){
  if(i==null)return START_NOT_STICKY;
  if(STOP.equals(i.getAction())){stopPlayback();stopForeground(true);stopSelf();return START_NOT_STICKY;}
  currentId=i.getStringExtra("id"); String json=i.getStringExtra("options"),path=i.getStringExtra("soundPath");
  JSONObject o; try{o=new JSONObject(json==null?"{}":json);}catch(Exception e){o=new JSONObject();}
  boolean alarm=o.optBoolean("alarm",false); String title=o.optString("title","یادک"); String body=o.optString("body","وقت یادآوری رسیده است");
  Intent full=new Intent(this,AlarmActivity.class).putExtra("id",currentId).putExtra("options",json).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_SINGLE_TOP);
  PendingIntent fullPi=PendingIntent.getActivity(this,Math.abs((currentId==null?0:currentId.hashCode())),full,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
  Notification n=new Notification.Builder(this,"yadak_alarm_native").setSmallIcon(android.R.drawable.ic_lock_idle_alarm).setContentTitle(title).setContentText(body).setCategory(alarm?Notification.CATEGORY_ALARM:Notification.CATEGORY_REMINDER).setPriority(Notification.PRIORITY_MAX).setVisibility(Notification.VISIBILITY_PUBLIC).setFullScreenIntent(fullPi,true).setOngoing(alarm).build();
  startForeground(701,n);
  PowerManager pm=(PowerManager)getSystemService(POWER_SERVICE);lock=pm.newWakeLock(PowerManager.PARTIAL_WAKE_LOCK,"Yadak:Audio");lock.acquire(35*60*1000L);
  play(path,alarm);
  int seconds=o.optInt("ringSeconds",alarm?600:1800); if(alarm&&seconds>0)new Handler(Looper.getMainLooper()).postDelayed(()->{stopPlayback();stopForeground(true);stopSelf();},seconds*1000L);
  return START_NOT_STICKY;
 }
 private void play(String path,boolean loop){
  stopPlayerOnly();
  try{
   player=new MediaPlayer(); player.setAudioAttributes(new AudioAttributes.Builder().setUsage(loop?AudioAttributes.USAGE_ALARM:AudioAttributes.USAGE_NOTIFICATION).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build());
   if(path!=null&&!path.isEmpty()&&new File(path).exists())player.setDataSource(path);
   else {android.media.Ringtone r=null; Uri uri=android.media.RingtoneManager.getDefaultUri(android.media.RingtoneManager.TYPE_ALARM);player.setDataSource(this,uri);}
   player.setLooping(loop);player.setOnPreparedListener(MediaPlayer::start);player.prepareAsync();
   player.setOnCompletionListener(mp->{stopPlayback();stopForeground(true);stopSelf();});
  }catch(Exception e){stopPlayback();}
 }
 private void stopPlayerOnly(){if(player!=null){try{player.stop();}catch(Exception ignored){}player.release();player=null;}}
 private void stopPlayback(){stopPlayerOnly();if(lock!=null&&lock.isHeld()){lock.release();lock=null;}}
 @Override public void onDestroy(){stopPlayback();super.onDestroy();}
 @Nullable @Override public android.os.IBinder onBind(Intent i){return null;}
}
