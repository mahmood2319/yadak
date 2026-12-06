package ir.yadak.app;
import android.Manifest;import android.app.Activity;import android.app.AlertDialog;import android.app.AlarmManager;import android.app.NotificationManager;import android.content.Intent;import android.net.Uri;import android.os.Build;import android.os.Bundle;import android.provider.Settings;import android.webkit.WebSettings;import android.webkit.WebView;import android.webkit.WebViewClient;import android.webkit.WebChromeClient;import android.webkit.ValueCallback;import android.webkit.GeolocationPermissions;import android.content.pm.PackageManager;import android.content.SharedPreferences;
public class MainActivity extends Activity {
 private WebView web;private boolean pageReady=false;private ValueCallback<Uri[]> filePathCallback;private static final int FILE_CHOOSER_REQUEST=4207;private static final int GEOLOCATION_REQUEST=734;private GeolocationPermissions.Callback geoCallback;private String geoOrigin;
 @Override public void onCreate(Bundle b){super.onCreate(b);web=new WebView(this);web.setBackgroundColor(0xfff8f1f6);WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setDatabaseEnabled(true);s.setAllowFileAccess(true);s.setMediaPlaybackRequiresUserGesture(false);s.setGeolocationEnabled(true);web.addJavascriptInterface(new NativeBridge(this),"YadakNative");web.setWebChromeClient(new WebChromeClient(){
  @Override public void onGeolocationPermissionsShowPrompt(String origin,GeolocationPermissions.Callback callback){
   if(Build.VERSION.SDK_INT<23||(checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED||checkSelfPermission(Manifest.permission.ACCESS_COARSE_LOCATION)==PackageManager.PERMISSION_GRANTED)){callback.invoke(origin,true,true);return;}
   geoOrigin=origin;geoCallback=callback;
   requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION,Manifest.permission.ACCESS_COARSE_LOCATION},GEOLOCATION_REQUEST);
  }
  @Override public boolean onShowFileChooser(WebView view,ValueCallback<Uri[]> callback,FileChooserParams params){
   if(filePathCallback!=null){filePathCallback.onReceiveValue(null);}
   filePathCallback=callback;
   try{
    Intent chooserIntent=params.createIntent();
    chooserIntent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
    startActivityForResult(chooserIntent,FILE_CHOOSER_REQUEST);
    return true;
   }catch(Exception e){
    filePathCallback=null;
    callback.onReceiveValue(null);
    new AlertDialog.Builder(MainActivity.this).setMessage("باز کردن فایل انتخابی ممکن نشد. دوباره از فایل‌گزین گوشی امتحان کن.").setPositiveButton("باشه",null).show();
    return false;
   }
  }
 });web.setWebViewClient(new WebViewClient(){@Override public void onPageFinished(WebView v,String u){pageReady=true;String shim="(function(){if(window.YadakNative&&!window.WebToApk){var n=window.YadakNative;window.WebToApk={scheduleNotificationEx:function(id,json){return n.scheduleNotificationEx(String(id),String(json))===true},cancelNotification:function(id){n.cancelNotification(String(id))},getAlarmSupport:function(){return n.getAlarmSupport()},requestExactAlarms:function(){n.requestExactAlarms()},requestNotificationPermission:function(){n.requestNotificationPermission()},canOpenAppAtTime:function(){return n.canOpenAppAtTime()},requestOpenAppPermission:function(){n.requestOpenAppPermission()},showAlarmDiagnostics:function(){n.showAlarmDiagnostics()},stopAlarm:function(id){n.stopAlarm(String(id))},snoozeAlarm:function(id,m){n.snoozeAlarm(String(id),Number(m)||5)}};}})();";v.evaluateJavascript(shim,null);v.postDelayed(()->v.evaluateJavascript("if(typeof scheduleReminders==='function')scheduleReminders();if(typeof yadakAdhanSchedule==='function')yadakAdhanSchedule();",null),500);dispatchPendingEvent();}});setContentView(web);if(Build.VERSION.SDK_INT>=33&&checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED)requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS},31);web.loadUrl("file:///android_asset/index.html");web.postDelayed(this::askAlarmAccess,1400);}
 private void askAlarmAccess(){SharedPreferences p=getSharedPreferences("yadak_native",MODE_PRIVATE);if(Build.VERSION.SDK_INT>=31&&!((AlarmManager)getSystemService(ALARM_SERVICE)).canScheduleExactAlarms()){if(!p.getBoolean("asked_exact",false)){p.edit().putBoolean("asked_exact",true).apply();new AlertDialog.Builder(this).setTitle("اجازهٔ آلارم دقیق").setMessage("برای اینکه بیدارباش سر ساعت حتی در حالت قفل اجرا شود، اجازهٔ «هشدارها و یادآورها» را فعال کن.").setPositiveButton("رفتن به تنظیمات",(d,w)->{try{startActivity(new Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM,Uri.parse("package:"+getPackageName())));}catch(Exception ignored){}}).setNegativeButton("بعداً",null).show();}return;}if(Build.VERSION.SDK_INT>=34&&!getSystemService(NotificationManager.class).canUseFullScreenIntent()&&!p.getBoolean("asked_fullscreen",false)){p.edit().putBoolean("asked_fullscreen",true).apply();new AlertDialog.Builder(this).setTitle("نمایش خودکار صفحهٔ بیدارباش").setMessage("برای روشن‌شدن صفحه و نمایش دو دکمهٔ خاموش‌کردن و تأخیر، مجوز نمایش تمام‌صفحهٔ یادک را فعال کن.").setPositiveButton("فعال‌سازی",(d,w)->{try{startActivity(new Intent(Settings.ACTION_MANAGE_APP_USE_FULL_SCREEN_INTENT,Uri.parse("package:"+getPackageName())));}catch(Exception ignored){}}).setNegativeButton("بعداً",null).show();}}
 private void postDelayedAlarmAccess(){web.postDelayed(this::askAlarmAccess,700);}
 private void dispatchPendingEvent(){if(web==null||!pageReady)return;SharedPreferences p=getSharedPreferences("yadak_native",MODE_PRIVATE);String eventId=p.getString("event_id",null),action=p.getString("event_action",null);long until=p.getLong("event_until",0);if(eventId!=null&&action!=null){String js="window.dispatchEvent(new CustomEvent('appmint:reminder',{detail:{id:"+org.json.JSONObject.quote(eventId)+",action:"+org.json.JSONObject.quote(action)+",snoozedUntil:"+until+",ringing:false}}));if(typeof scheduleReminders==='function')scheduleReminders();";web.postDelayed(()->web.evaluateJavascript(js,null),350);p.edit().remove("event_id").remove("event_action").remove("event_until").apply();}}
 @Override protected void onResume(){super.onResume();if(web!=null){dispatchPendingEvent();web.postDelayed(()->web.evaluateJavascript("if(typeof scheduleReminders==='function')scheduleReminders();if(typeof yadakAdhanSchedule==='function')yadakAdhanSchedule();",null),500);postDelayedAlarmAccess();}}
 @Override public void onRequestPermissionsResult(int requestCode,String[] permissions,int[] grantResults){
  super.onRequestPermissionsResult(requestCode,permissions,grantResults);
  if(requestCode==GEOLOCATION_REQUEST&&geoCallback!=null){
   boolean granted=false;for(int result:grantResults){if(result==PackageManager.PERMISSION_GRANTED){granted=true;break;}}
   geoCallback.invoke(geoOrigin,granted,false);geoCallback=null;geoOrigin=null;
  }
 }
 @Override protected void onActivityResult(int requestCode,int resultCode,Intent data){
  super.onActivityResult(requestCode,resultCode,data);
  if(requestCode==FILE_CHOOSER_REQUEST){
   if(filePathCallback==null)return;
   Uri[] results=WebChromeClient.FileChooserParams.parseResult(resultCode,data);
   filePathCallback.onReceiveValue(results);
   filePathCallback=null;
  }
 }
 @Override protected void onDestroy(){
  if(filePathCallback!=null){filePathCallback.onReceiveValue(null);filePathCallback=null;}
  super.onDestroy();
 }
 private int dp(float value){return (int)(value*getResources().getDisplayMetrics().density+0.5f);}
 private android.graphics.drawable.GradientDrawable exitButtonBackground(int color){android.graphics.drawable.GradientDrawable d=new android.graphics.drawable.GradientDrawable();d.setColor(color);d.setCornerRadius(dp(14));return d;}
 private void showExitConfirmation(){
  android.widget.LinearLayout root=new android.widget.LinearLayout(this);root.setOrientation(android.widget.LinearLayout.VERTICAL);root.setPadding(dp(24),dp(22),dp(24),dp(18));root.setBackground(exitButtonBackground(0xfff8f4ee));root.setLayoutDirection(android.view.View.LAYOUT_DIRECTION_RTL);
  android.widget.TextView title=new android.widget.TextView(this);title.setText("خروج از زیج");title.setTextColor(0xff382d3d);title.setTextSize(19);title.setTypeface(null,android.graphics.Typeface.BOLD);title.setGravity(android.view.Gravity.RIGHT);root.addView(title,new android.widget.LinearLayout.LayoutParams(-1,-2));
  android.widget.TextView message=new android.widget.TextView(this);message.setText("می‌خواهی از برنامه خارج شوی؟");message.setTextColor(0xff62596a);message.setTextSize(14);message.setGravity(android.view.Gravity.RIGHT);android.widget.LinearLayout.LayoutParams mp=new android.widget.LinearLayout.LayoutParams(-1,-2);mp.topMargin=dp(12);mp.bottomMargin=dp(20);root.addView(message,mp);
  android.widget.LinearLayout actions=new android.widget.LinearLayout(this);actions.setOrientation(android.widget.LinearLayout.HORIZONTAL);actions.setLayoutDirection(android.view.View.LAYOUT_DIRECTION_RTL);
  android.widget.Button cancel=new android.widget.Button(this);cancel.setText("انصراف");cancel.setTextColor(0xffffffff);cancel.setTextSize(14);cancel.setAllCaps(false);cancel.setBackground(exitButtonBackground(0xff456b58));
  android.widget.Button exit=new android.widget.Button(this);exit.setText("خروج");exit.setTextColor(0xffffffff);exit.setTextSize(14);exit.setAllCaps(false);exit.setBackground(exitButtonBackground(0xffb84242));
  android.widget.LinearLayout.LayoutParams bp=new android.widget.LinearLayout.LayoutParams(dp(104),dp(40),0);bp.leftMargin=dp(5);bp.rightMargin=dp(5);actions.addView(cancel,bp);android.widget.LinearLayout.LayoutParams ep=new android.widget.LinearLayout.LayoutParams(0,dp(48),1);ep.leftMargin=dp(5);ep.rightMargin=dp(5);actions.addView(exit,ep);root.addView(actions);
  AlertDialog dialog=new AlertDialog.Builder(this).create();dialog.setView(root);dialog.setCancelable(true);dialog.setCanceledOnTouchOutside(true);cancel.setOnClickListener(v->dialog.dismiss());exit.setOnClickListener(v->{dialog.dismiss();finish();});dialog.show();if(dialog.getWindow()!=null)dialog.getWindow().setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(android.graphics.Color.TRANSPARENT));
 }
 @Override public void onBackPressed(){if(web!=null&&web.canGoBack())web.goBack();else showExitConfirmation();}
}
