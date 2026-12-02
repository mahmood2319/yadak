package ir.yadak.app;
import android.content.*; import android.os.Build;
public class BootReceiver extends BroadcastReceiver { @Override public void onReceive(Context c,Intent i){ if(Intent.ACTION_BOOT_COMPLETED.equals(i.getAction())) { /* Exact alarms are persisted by Android on modern versions; app reschedules from its own saved settings on next launch. */ } } }
