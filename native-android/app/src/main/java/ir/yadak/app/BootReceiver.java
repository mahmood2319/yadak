package ir.yadak.app;
import android.content.*;import org.json.JSONObject;import java.util.Map;
public class BootReceiver extends BroadcastReceiver {
 @Override public void onReceive(Context c,Intent i){if(!Intent.ACTION_BOOT_COMPLETED.equals(i.getAction()))return;Map<String,?> all=c.getSharedPreferences("yadak_native",Context.MODE_PRIVATE).getAll();for(String key:all.keySet()){if(!key.startsWith("scheduled_"))continue;String id=key.substring("scheduled_".length()),json=String.valueOf(all.get(key));Object savedPath=all.get("sound_"+id);String path=savedPath==null?"":String.valueOf(savedPath);try{JSONObject o=new JSONObject(json);if(o.optLong("at",0)>System.currentTimeMillis())NativeBridge.schedule(c,id,json,path);}catch(Exception ignored){}}}
}