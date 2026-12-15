from pathlib import Path
import hashlib
root=Path('project/native-android/app/src/main')
java=root/'java/ir/yadak/app'
receiver=java/'AlarmReceiver.java'
manifest=root/'AndroidManifest.xml'
service=java/'ReminderRingingService.java'
activity=java/'ReminderRingingActivity.java'

svc=r'''package ir.yadak.app;
import android.app.*;
import android.content.*;
import android.media.*;
import android.net.Uri;
import android.os.Build;
import android.os.IBinder;
import org.json.JSONObject;
public class ReminderRingingService extends Service {
 public static final String ACTION_STOP="ir.yadak.app.reminder.STOP", ACTION_SNOOZE="ir.yadak.app.reminder.SNOOZE", ACTION_VOLUME="ir.yadak.app.reminder.VOLUME";
 public static final String EXTRA_ID="reminder_id", EXTRA_OPTIONS="reminder_options";
 private static final String CHANNEL="zej_reminder_ringing_v1";
 private static final int NOTIFICATION_ID=39116;
 private MediaPlayer player; private String reminderId=""; private String optionsJson="{}"; private int volume=30;
 @Override public void onCreate(){super.onCreate();volume=getSharedPreferences("yadak_native",MODE_PRIVATE).getInt("zej_reminder_volume",30);createChannel();}
 @Override public int onStartCommand(Intent intent,int flags,int startId){
  if(intent==null){stopSelf();return START_NOT_STICKY;}
  if(intent.hasExtra(EXTRA_ID))reminderId=intent.getStringExtra(EXTRA_ID);
  if(intent.hasExtra(EXTRA_OPTIONS)){String supplied=intent.getStringExtra(EXTRA_OPTIONS);if(supplied!=null)optionsJson=supplied;}
  String action=intent.getAction();
  if(ACTION_STOP.equals(action)){stopRinging();return START_NOT_STICKY;}
  if(ACTION_SNOOZE.equals(action)){scheduleSnooze();stopRinging();return START_NOT_STICKY;}
  if(ACTION_VOLUME.equals(action)){volume=Math.max(0,Math.min(100,intent.getIntExtra("volume",30)));getSharedPreferences("yadak_native",MODE_PRIVATE).edit().putInt("zej_reminder_volume",volume).apply();applyVolume();return START_NOT_STICKY;}
  startForeground(NOTIFICATION_ID,buildNotification());startRinging();return START_NOT_STICKY;
 }
 private void createChannel(){if(Build.VERSION.SDK_INT>=26){NotificationManager nm=getSystemService(NotificationManager.class);if(nm.getNotificationChannel(CHANNEL)==null){NotificationChannel ch=new NotificationChannel(CHANNEL,"زیج · زنگ یادآورها",NotificationManager.IMPORTANCE_HIGH);ch.setDescription("زنگ مستقل یادآورها با امکان خاموش کردن یا پنج دقیقه تأخیر");ch.setSound(null,null);ch.enableVibration(false);ch.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);nm.createNotificationChannel(ch);}}}
 private Notification buildNotification(){
  Intent show=new Intent(this,ReminderRingingActivity.class).putExtra(EXTRA_ID,reminderId).putExtra(EXTRA_OPTIONS,optionsJson).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP);
  PendingIntent full=PendingIntent.getActivity(this,39117,show,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
  JSONObject o;try{o=new JSONObject(optionsJson);}catch(Exception e){o=new JSONObject();}
  Notification.Builder b=Build.VERSION.SDK_INT>=26?new Notification.Builder(this,CHANNEL):new Notification.Builder(this);
  b.setSmallIcon(android.R.drawable.ic_lock_idle_alarm).setContentTitle(o.optString("title","زیج · یادآور")).setContentText(o.optString("body","وقت یادآوری رسیده است")).setCategory(Notification.CATEGORY_ALARM).setVisibility(Notification.VISIBILITY_PUBLIC).setOngoing(true).setAutoCancel(false).setContentIntent(full).setFullScreenIntent(full,true).setSound(null).setVibrate(new long[0]);return b.build();
 }
 private void startRinging(){stopPlayer();try{Uri uri=RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM);if(uri==null)uri=RingtoneManager.getDefaultUri(RingtoneManager.TYPE_NOTIFICATION);if(uri==null)throw new IllegalStateException("No default ringtone URI");player=new MediaPlayer();player.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build());player.setDataSource(this,uri);player.setLooping(true);player.setOnPreparedListener(mp->{applyVolume();try{mp.start();}catch(Exception e){android.util.Log.e("ZejReminder","Playback start failed",e);}});player.setOnErrorListener((mp,what,extra)->{android.util.Log.e("ZejReminder","MediaPlayer error "+what+"/"+extra);stopRinging();return true;});player.prepareAsync();}catch(Exception e){android.util.Log.e("ZejReminder","Could not start reminder ringtone",e);stopRinging();}}
 private void applyVolume(){if(player!=null){float v=volume/100f;try{player.setVolume(v,v);}catch(Exception ignored){}}}
 private void stopPlayer(){if(player!=null){try{if(player.isPlaying())player.stop();}catch(Exception ignored){}try{player.reset();player.release();}catch(Exception ignored){}player=null;}}
 private void scheduleSnooze(){if(reminderId==null||reminderId.isEmpty())return;try{JSONObject o=new JSONObject(optionsJson);o.put("at",System.currentTimeMillis()+5L*60L*1000L);o.put("repeat","none");o.put("alarm",false);o.put("wakeAlarm",false);o.remove("sound");NativeBridge.schedule(this,reminderId+"__snooze",o.toString(),"");}catch(Exception e){android.util.Log.e("ZejReminder","Five-minute snooze scheduling failed",e);}}
 private void stopRinging(){stopPlayer();NotificationManager nm=getSystemService(NotificationManager.class);if(nm!=null)nm.cancel(NOTIFICATION_ID);stopForeground(true);stopSelf();}
 @Override public void onDestroy(){stopPlayer();super.onDestroy();}
 @Override public IBinder onBind(Intent intent){return null;}
}
'''
act=r'''package ir.yadak.app;
import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.TextView;
import org.json.JSONObject;
public class ReminderRingingActivity extends Activity {
 private String id="",options="{}";
 private int dp(float v){return (int)(v*getResources().getDisplayMetrics().density+.5f);}
 private GradientDrawable bg(int color,int stroke){GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(dp(24));d.setStroke(dp(1),stroke);return d;}
 private TextView text(String s,int size,int color,boolean bold){TextView t=new TextView(this);t.setText(s);t.setTextSize(size);t.setTextColor(color);t.setGravity(Gravity.CENTER);t.setTextDirection(TextView.TEXT_DIRECTION_RTL);t.setTypeface(Typeface.create("sans-serif",bold?Typeface.BOLD:Typeface.NORMAL));return t;}
 @Override protected void onCreate(Bundle b){super.onCreate(b);if(Build.VERSION.SDK_INT>=27){setShowWhenLocked(true);setTurnScreenOn(true);}else getWindow().addFlags(WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED|WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON);getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON|WindowManager.LayoutParams.FLAG_DISMISS_KEYGUARD);if(getIntent()!=null){id=getIntent().getStringExtra(ReminderRingingService.EXTRA_ID);options=getIntent().getStringExtra(ReminderRingingService.EXTRA_OPTIONS);if(options==null)options="{}";}build();}
 private void command(String action){Intent i=new Intent(this,ReminderRingingService.class).setAction(action).putExtra(ReminderRingingService.EXTRA_ID,id).putExtra(ReminderRingingService.EXTRA_OPTIONS,options);startService(i);finish();}
 private void build(){
  int cream=Color.rgb(255,247,230),gold=Color.rgb(241,195,119),ink=Color.rgb(63,45,39);
  LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setGravity(Gravity.CENTER);root.setPadding(dp(24),dp(28),dp(24),dp(28));root.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,new int[]{Color.rgb(38,57,63),Color.rgb(55,72,65),Color.rgb(91,59,48)}));
  root.addView(text("زیج  ✦  یادآور شما",18,gold,true),new LinearLayout.LayoutParams(-1,dp(46)));root.addView(text("🦉",76,cream,false),new LinearLayout.LayoutParams(-1,dp(112)));
  JSONObject o;try{o=new JSONObject(options);}catch(Exception e){o=new JSONObject();}String title=o.optString("title","وقت یادآوری رسیده است"),body=o.optString("body","");
  LinearLayout card=new LinearLayout(this);card.setOrientation(LinearLayout.VERTICAL);card.setGravity(Gravity.CENTER);card.setPadding(dp(16),dp(18),dp(16),dp(18));card.setBackground(bg(Color.argb(34,255,255,255),Color.argb(170,241,195,119)));card.addView(text(title,25,cream,true),new LinearLayout.LayoutParams(-1,dp(62)));
  if(!body.isEmpty()){LinearLayout.LayoutParams bp=new LinearLayout.LayoutParams(-1,dp(68));bp.topMargin=dp(3);card.addView(text(body,17,cream,false),bp);}
  LinearLayout.LayoutParams cp=new LinearLayout.LayoutParams(-1,dp(body.isEmpty()?100:145));cp.topMargin=dp(10);cp.bottomMargin=dp(20);root.addView(card,cp);
  root.addView(text("شدت صدای زنگ",16,gold,true),new LinearLayout.LayoutParams(-1,dp(34)));SeekBar volume=new SeekBar(this);volume.setMax(100);volume.setProgress(getSharedPreferences("yadak_native",MODE_PRIVATE).getInt("zej_reminder_volume",30));root.addView(volume,new LinearLayout.LayoutParams(-1,dp(46)));TextView percent=text(volume.getProgress()+"٪",14,cream,false);root.addView(percent,new LinearLayout.LayoutParams(-1,dp(27)));
  volume.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener(){public void onProgressChanged(SeekBar s,int p,boolean user){percent.setText(p+"٪");if(user){Intent i=new Intent(ReminderRingingActivity.this,ReminderRingingService.class).setAction(ReminderRingingService.ACTION_VOLUME).putExtra("volume",p);startService(i);}}public void onStartTrackingTouch(SeekBar s){}public void onStopTrackingTouch(SeekBar s){}});
  Button stop=new Button(this);stop.setText("خاموش کردن");stop.setTextSize(19);stop.setAllCaps(false);stop.setTypeface(Typeface.DEFAULT,Typeface.BOLD);stop.setTextColor(ink);stop.setBackground(bg(Color.rgb(244,211,151),Color.rgb(255,238,199)));LinearLayout.LayoutParams sp=new LinearLayout.LayoutParams(-1,dp(64));sp.topMargin=dp(18);root.addView(stop,sp);stop.setOnClickListener(v->command(ReminderRingingService.ACTION_STOP));
  Button snooze=new Button(this);snooze.setText("۵ دقیقه تأخیر");snooze.setTextSize(17);snooze.setAllCaps(false);snooze.setTextColor(cream);snooze.setBackground(bg(Color.argb(28,255,255,255),gold));LinearLayout.LayoutParams zp=new LinearLayout.LayoutParams(-1,dp(58));zp.topMargin=dp(10);root.addView(snooze,zp);snooze.setOnClickListener(v->command(ReminderRingingService.ACTION_SNOOZE));
  root.addView(text("صدای یادآور مستقل از اذان و بیدارباش",12,Color.rgb(225,215,197),false),new LinearLayout.LayoutParams(-1,dp(38)));setContentView(root);
 }
 @Override public void onBackPressed(){command(ReminderRingingService.ACTION_STOP);}
}
'''
s=receiver.read_text(encoding='utf-8')
marker=' private void postReminder(Context c,String id,JSONObject o){'
start=s.find(marker)
if start<0: raise SystemExit('AlarmReceiver.postReminder insertion point missing')
brace=s.find('{',start);depth=0;end=None
for i in range(brace,len(s)):
 if s[i]=='{':depth+=1
 elif s[i]=='}':
  depth-=1
  if depth==0:end=i+1;break
if end is None: raise SystemExit('postReminder method bounds invalid')
method=''' private void postReminder(Context c,String id,JSONObject o){
  Intent ring=new Intent(c,ReminderRingingService.class).setAction("ir.yadak.app.reminder.RING").putExtra(ReminderRingingService.EXTRA_ID,id).putExtra(ReminderRingingService.EXTRA_OPTIONS,o.toString());
  try{if(Build.VERSION.SDK_INT>=26)c.startForegroundService(ring);else c.startService(ring);}
  catch(Exception e){android.util.Log.e("ZejReminder","Could not start independent reminder ringing service",e);
   if(Build.VERSION.SDK_INT>=26){NotificationChannel ch=new NotificationChannel("zej_reminder_fallback_v1","زیج · اعلان یادآور",NotificationManager.IMPORTANCE_HIGH);ch.setSound(null,null);c.getSystemService(NotificationManager.class).createNotificationChannel(ch);}
   Notification.Builder b=Build.VERSION.SDK_INT>=26?new Notification.Builder(c,"zej_reminder_fallback_v1"):new Notification.Builder(c);
   b.setSmallIcon(android.R.drawable.ic_lock_idle_alarm).setContentTitle(o.optString("title","زیج · یادآور")).setContentText(o.optString("body","وقت یادآوری رسیده است")).setCategory(Notification.CATEGORY_REMINDER).setPriority(Notification.PRIORITY_HIGH);
   c.getSystemService(NotificationManager.class).notify(id.hashCode(),b.build());
  }
 }'''
receiver.write_text(s[:start]+method+s[end:],encoding='utf-8')
service.write_text(svc,encoding='utf-8');activity.write_text(act,encoding='utf-8')
m=manifest.read_text(encoding='utf-8')
if '.ReminderRingingActivity' not in m:
 anchor='        <activity android:name=".AlarmActivity"'
 if anchor not in m: raise SystemExit('Manifest AlarmActivity insertion point missing')
 m=m.replace(anchor,'        <activity android:name=".ReminderRingingActivity" android:exported="false" android:showWhenLocked="true" android:turnScreenOn="true" android:excludeFromRecents="true" android:launchMode="singleTop" android:screenOrientation="portrait"/>\\n'+anchor,1)
if '.ReminderRingingService' not in m:
 anchor='        <service android:name=".AlarmService"'
 if anchor not in m: raise SystemExit('Manifest AlarmService insertion point missing')
 m=m.replace(anchor,'        <service android:name=".ReminderRingingService" android:exported="false" android:foregroundServiceType="mediaPlayback"/>\\n'+anchor,1)
manifest.write_text(m,encoding='utf-8')
alarm=java/'AlarmService.java'
expected='7ecec2c5d268b74e9df53c900324eae6140a4678cf739fa682f6438abc2cd066'
actual=hashlib.sha256(alarm.read_bytes()).hexdigest()
if actual!=expected: raise SystemExit('AlarmService changed unexpectedly: '+actual)
print('REMINDER_RINGING_PATCH_APPLIED')
print('ALARM_SERVICE_SHA256_UNCHANGED',actual)
for p in [receiver,service,activity,manifest]: print('PATCHED',p)
