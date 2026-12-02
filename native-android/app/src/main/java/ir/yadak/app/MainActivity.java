package ir.yadak.app;

import android.Manifest;
import android.app.Activity;
import android.os.Build;
import android.os.Bundle;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebChromeClient;
import android.content.pm.PackageManager;
import android.content.SharedPreferences;

public class MainActivity extends Activity {
    private WebView web;
    @Override public void onCreate(Bundle b) {
        super.onCreate(b);
        web = new WebView(this);
        web.setBackgroundColor(0xfff8f1f6);
        WebSettings s=web.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setDatabaseEnabled(true); s.setAllowFileAccess(true); s.setMediaPlaybackRequiresUserGesture(false);
        web.addJavascriptInterface(new NativeBridge(this), "YadakNative");
        web.setWebChromeClient(new WebChromeClient());
        web.setWebViewClient(new WebViewClient(){
            @Override public void onPageFinished(WebView view,String url){
                String shim="(function(){if(window.YadakNative&&!window.WebToApk){var n=window.YadakNative;window.WebToApk={scheduleNotificationEx:function(id,json){return n.scheduleNotificationEx(String(id),String(json))===true},cancelNotification:function(id){n.cancelNotification(String(id))},getAlarmSupport:function(){return n.getAlarmSupport()},requestExactAlarms:function(){n.requestExactAlarms()},requestNotificationPermission:function(){n.requestNotificationPermission()},canOpenAppAtTime:function(){return n.canOpenAppAtTime()},requestOpenAppPermission:function(){n.requestOpenAppPermission()},stopAlarm:function(id){n.stopAlarm(String(id))},snoozeAlarm:function(id,m){n.snoozeAlarm(String(id),Number(m)||5)}};}})();";
                view.evaluateJavascript(shim,null);
                SharedPreferences p=getSharedPreferences("yadak_native",MODE_PRIVATE);
                String eventId=p.getString("event_id",null),action=p.getString("event_action",null);
                if(eventId!=null&&action!=null){
                    String js="window.dispatchEvent(new CustomEvent('appmint:reminder',{detail:{id:"+org.json.JSONObject.quote(eventId)+",action:"+org.json.JSONObject.quote(action)+",ringing:false}}));";
                    view.evaluateJavascript(js,null);p.edit().remove("event_id").remove("event_action").apply();
                }
            }
        });
        setContentView(web);
        if(Build.VERSION.SDK_INT>=33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED) requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS},31);
        web.loadUrl("file:///android_asset/index.html");
    }
    @Override protected void onResume(){super.onResume();if(web!=null)web.evaluateJavascript("if(typeof scheduleReminders==='function')scheduleReminders();",null);}
    @Override public void onBackPressed(){ if(web!=null && web.canGoBack()) web.goBack(); else super.onBackPressed(); }
}
