package ir.yadak.app;
import android.content.*;import android.os.Build;import java.util.Calendar;import org.json.JSONObject;import org.json.JSONArray;
public class AlarmReceiver extends BroadcastReceiver {
 @Override public void onReceive(Context c,Intent in){
  String id=in.getStringExtra("id"),json=in.getStringExtra("options"),path=in.getStringExtra("soundPath");JSONObject o;try{o=new JSONObject(json==null?"{}":json);}catch(Exception e){o=new JSONObject();}
  boolean alarm=o.optBoolean("alarm",false);
  Intent s=new Intent(c,AlarmService.class).setAction(AlarmService.PLAY).putExtra("id",id).putExtra("options",json).putExtra("soundPath",path);
  try{if(Build.VERSION.SDK_INT>=26)c.startForegroundService(s);else c.startService(s);}catch(Exception ignored){}
  scheduleNextRepeat(c,id,o,path);
  if(alarm){Intent a=new Intent(c,AlarmActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_SINGLE_TOP).putExtra("id",id).putExtra("options",json).putExtra("soundPath",path);try{c.startActivity(a);}catch(Exception ignored){}}
 }
 private void scheduleNextRepeat(Context c,String id,JSONObject o,String path){
  String repeat=o.optString("repeat","none");if("none".equals(repeat)||repeat.isEmpty()){c.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).edit().remove("scheduled_"+id).remove("sound_"+id).apply();return;}
  long now=System.currentTimeMillis();Calendar next=Calendar.getInstance();next.setTimeInMillis(Math.max(now+60000L,o.optLong("at",now)+60000L));
  if("daily".equals(repeat))next.add(Calendar.DAY_OF_YEAR,1);
  else if("monthly".equals(repeat))next.add(Calendar.MONTH,1);
  else if("weekly".equals(repeat)){
   JSONArray days=o.optJSONArray("days");boolean found=false;
   for(int step=0;step<8;step++){Calendar candidate=(Calendar)next.clone();candidate.add(Calendar.DAY_OF_YEAR,step);int dow=candidate.get(Calendar.DAY_OF_WEEK);if(days==null){found=true;next=candidate;break;}for(int j=0;j<days.length();j++)if(days.optInt(j,-1)==dow){found=true;next=candidate;break;}if(found)break;}
   if(!found)next.add(Calendar.DAY_OF_YEAR,7);
  }else return;
  try{o.put("at",next.getTimeInMillis());NativeBridge.schedule(c,id,o.toString(),path);}catch(Exception ignored){}
 }
}
