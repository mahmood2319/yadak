package ir.yadak.app;
import android.app.*;import android.os.*;import android.content.*;import android.view.*;import android.widget.*;import android.graphics.Color;import android.graphics.Typeface;
public class AlarmActivity extends Activity {
 private String id;
 @Override protected void onCreate(Bundle b){super.onCreate(b);show();}
 private void show(){
  if(Build.VERSION.SDK_INT>=27){setShowWhenLocked(true);setTurnScreenOn(true);} getWindow().addFlags( android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON|android.view.WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED|android.view.WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON|android.view.WindowManager.LayoutParams.FLAG_DISMISS_KEYGUARD);
  id=getIntent().getStringExtra("id");
  LinearLayout root=new LinearLayout(this);root.setOrientation(1);root.setGravity(Gravity.CENTER);root.setPadding(28,48,28,48);root.setBackgroundColor(Color.rgb(35,28,45));
  TextView title=new TextView(this);title.setText("یادک · زمان بیدار شدنه");title.setTextColor(Color.WHITE);title.setTextSize(27);title.setTypeface(null,Typeface.BOLD);title.setGravity(Gravity.CENTER);root.addView(title,new LinearLayout.LayoutParams(-1,0,1));
  Button stop=new Button(this);stop.setText("خاموش کردن آلارم");stop.setTextSize(22);stop.setTextColor(Color.rgb(50,30,45));stop.setBackgroundTintList(android.content.res.ColorStateList.valueOf(Color.rgb(255,220,228)));root.addView(stop,new LinearLayout.LayoutParams(-1,150));
  Button snooze=new Button(this);snooze.setText("۵ دقیقه تأخیر");snooze.setTextSize(22);snooze.setBackgroundTintList(android.content.res.ColorStateList.valueOf(Color.rgb(222,210,248)));LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,150);p.topMargin=22;root.addView(snooze,p);
  setContentView(root);
  stop.setOnClickListener(v->{Intent s=new Intent(this,AlarmService.class).setAction(AlarmService.STOP);startService(s);finish();});
  snooze.setOnClickListener(v->{Intent s=new Intent(this,AlarmService.class).setAction(AlarmService.STOP);startService(s);Intent r=new Intent(this,AlarmReceiver.class).putExtra("id",id).putExtra("options","{\"alarm\":true,\"ringSeconds\":600,\"title\":\"یادک · بیدارباش\",\"body\":\"وقت بیدار شدنه\"}");new Handler().postDelayed(()->sendBroadcast(r),300000);finish();});
 }
 @Override public void onBackPressed(){}
}
