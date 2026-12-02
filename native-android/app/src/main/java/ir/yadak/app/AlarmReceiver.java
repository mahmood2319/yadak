package ir.yadak.app;
import android.content.*; import android.os.Build; import org.json.JSONObject;
public class AlarmReceiver extends BroadcastReceiver {
 @Override public void onReceive(Context c,Intent in){
  String id=in.getStringExtra("id"),json=in.getStringExtra("options"),path=in.getStringExtra("soundPath");
  boolean alarm=false;try{alarm=new JSONObject(json==null?"{}":json).optBoolean("alarm",false);}catch(Exception ignored){}
  Intent s=new Intent(c,AlarmService.class).setAction(AlarmService.PLAY).putExtra("id",id).putExtra("options",json).putExtra("soundPath",path);
  try{if(Build.VERSION.SDK_INT>=26)c.startForegroundService(s);else c.startService(s);}catch(Exception e){}
  if(alarm){
   Intent a=new Intent(c,AlarmActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_SINGLE_TOP).putExtra("id",id).putExtra("options",json);
   try{c.startActivity(a);}catch(Exception ignored){}
  }
 }
}
