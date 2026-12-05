package ir.yadak.app;

import android.content.Context;
import android.util.Log;

/** Small persistent event trail for diagnosing wake-alarm delivery without changing app data. */
public final class AlarmDiagnostics {
    private static final String PREFS = "yadak_native";
    private static final String KEY = "wake_alarm_trace";
    private AlarmDiagnostics() {}

    public static synchronized void record(Context context, String message) {
        try {
            String line = (System.currentTimeMillis()) + " | " + message;
            android.content.SharedPreferences p = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
            String old = p.getString(KEY, "");
            String[] lines = old.isEmpty() ? new String[0] : old.split("\\n");
            StringBuilder next = new StringBuilder();
            int start = Math.max(0, lines.length - 23);
            for (int i = start; i < lines.length; i++) {
                if (!lines[i].isEmpty()) next.append(lines[i]).append('\n');
            }
            next.append(line);
            p.edit().putString(KEY, next.toString()).apply();
            Log.i("YadakWakeTrace", message);
        } catch (Exception e) {
            Log.e("YadakWakeTrace", "Could not save diagnostic event", e);
        }
    }
}
