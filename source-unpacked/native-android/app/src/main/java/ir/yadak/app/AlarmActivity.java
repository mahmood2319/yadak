package ir.yadak.app;

import android.app.Activity;
import android.content.Context;
import android.media.AudioManager;
import android.content.Intent;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.TextView;
import org.json.JSONObject;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

public class AlarmActivity extends Activity {
    private String id;
    private boolean adhan;

    @Override protected void onCreate(Bundle state) { super.onCreate(state); show(); }
    @Override protected void onNewIntent(Intent intent) { super.onNewIntent(intent); setIntent(intent); show(); }

    private GradientDrawable rounded(int color, int radius, int strokeColor, int strokeWidth) {
        GradientDrawable d = new GradientDrawable(); d.setColor(color); d.setCornerRadius(radius);
        if (strokeWidth > 0) d.setStroke(strokeWidth, strokeColor); return d;
    }

    private TextView text(String value, int size, int color, boolean bold) {
        TextView t = new TextView(this); t.setText(value); t.setTextSize(size); t.setTextColor(color);
        t.setGravity(Gravity.CENTER); if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD); return t;
    }

    private void show() {
        id = getIntent().getStringExtra("id");
        adhan = id != null && id.startsWith("yadak_adhan_");
        AlarmDiagnostics.record(this, (adhan ? "ADHAN" : "ALARM") + "_ACTIVITY_SHOWN id=" + id);
        if (Build.VERSION.SDK_INT >= 27) { setShowWhenLocked(true); setTurnScreenOn(true); }
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON | WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED |
                WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON | WindowManager.LayoutParams.FLAG_DISMISS_KEYGUARD);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_LAYOUT_STABLE);

        if (adhan) showAdhan(); else showWakeAlarm();
    }

    private void showAdhan() {
        String title = "اذان", subtitle = "در حال پخش اذان";
        try { JSONObject o = new JSONObject(getIntent().getStringExtra("options") == null ? "{}" : getIntent().getStringExtra("options"));
            title = o.optString("title", "یادک · اذان").replace("یادک · ", "").replace("یادک", "اذان");
            subtitle = o.optString("body", subtitle);
        } catch (Exception ignored) { }

        LinearLayout root = new LinearLayout(this); root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER); root.setPadding(28, 42, 28, 42);
        GradientDrawable bg = new GradientDrawable(GradientDrawable.Orientation.TL_BR,
                new int[]{Color.rgb(9, 35, 78), Color.rgb(18, 67, 119), Color.rgb(7, 27, 61)});
        root.setBackground(bg);

        TextView ornament = text("☾", 58, Color.rgb(245, 203, 105), true);
        root.addView(ornament, new LinearLayout.LayoutParams(-1, 0, 1));
        TextView eyebrow = text("وقت بندگی", 18, Color.rgb(245, 220, 164), false);
        root.addView(eyebrow, new LinearLayout.LayoutParams(-1, -2));
        TextView prayer = text(title, 34, Color.WHITE, true);
        prayer.setPadding(0, 18, 0, 12); root.addView(prayer, new LinearLayout.LayoutParams(-1, -2));
        TextView state = text(subtitle, 17, Color.rgb(248, 218, 151), false);
        root.addView(state, new LinearLayout.LayoutParams(-1, -2));

        TextView volumeTitle = text("تنظیم صدای اذان", 15, Color.rgb(245, 220, 164), false);
        LinearLayout.LayoutParams vp = new LinearLayout.LayoutParams(-1, -2);
        vp.setMargins(0, 18, 0, 2);
        root.addView(volumeTitle, vp);
        SeekBar volume = new SeekBar(this);
        volume.setMax(100);
        volume.setProgress(100);
        volume.setContentDescription("تنظیم بلندی صدای اذان");
        root.addView(volume, new LinearLayout.LayoutParams(-1, 52));
        volume.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(SeekBar bar, int progress, boolean fromUser) {
                if (fromUser) {
                    Intent change = new Intent(AlarmActivity.this, AlarmService.class)
                            .setAction(AlarmService.SET_VOLUME).putExtra("volume", progress / 100f);
                    startService(change);
                }
            }
            @Override public void onStartTrackingTouch(SeekBar bar) { }
            @Override public void onStopTrackingTouch(SeekBar bar) { }
        });
        TextView clock = text(new SimpleDateFormat("HH:mm", Locale.getDefault()).format(new Date()), 27, Color.WHITE, true);
        clock.setPadding(0, 24, 0, 20); root.addView(clock, new LinearLayout.LayoutParams(-1, -2));

        LinearLayout card = new LinearLayout(this); card.setOrientation(LinearLayout.VERTICAL); card.setGravity(Gravity.CENTER);
        card.setPadding(18, 20, 18, 20); card.setBackground(rounded(Color.argb(28,255,255,255), 34, Color.rgb(222,184,91), 2));
        TextView message = text("با آرامش به نوای اذان گوش بسپار", 16, Color.WHITE, false);
        card.addView(message, new LinearLayout.LayoutParams(-1, -2));
        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(-1, -2); cp.setMargins(0, 24, 0, 24); root.addView(card, cp);

        Button stop = new Button(this); stop.setText("توقف اذان"); stop.setTextSize(21); stop.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        stop.setTextColor(Color.rgb(16, 43, 77)); stop.setAllCaps(false);
        stop.setBackground(rounded(Color.rgb(245, 204, 112), 60, Color.rgb(255, 239, 190), 3));
        root.addView(stop, new LinearLayout.LayoutParams(-1, 76));
        TextView footer = text("یادک · همراه لحظه‌های خوب", 13, Color.rgb(202, 216, 235), false);
        LinearLayout.LayoutParams fp = new LinearLayout.LayoutParams(-1, 0, 1); root.addView(footer, fp);
        setContentView(root);
        stop.setOnClickListener(v -> stopCurrent());
    }

    private void showWakeAlarm() {
        LinearLayout root = new LinearLayout(this); root.setOrientation(LinearLayout.VERTICAL); root.setGravity(Gravity.CENTER);
        root.setPadding(28, 48, 28, 48); root.setBackgroundColor(Color.rgb(35, 28, 45));
        TextView title = text("یادک · زمان بیدار شدنه", 27, Color.WHITE, true);
        root.addView(title, new LinearLayout.LayoutParams(-1, 0, 1));
        Button stop = new Button(this); stop.setText("خاموش کردن"); stop.setTextSize(22);
        stop.setTextColor(Color.rgb(50, 30, 45)); stop.setBackgroundTintList(ColorStateList.valueOf(Color.rgb(255, 220, 228)));
        root.addView(stop, new LinearLayout.LayoutParams(-1, 150));
        Button snooze = new Button(this); snooze.setText("به تأخیر انداختن · ۵ دقیقه"); snooze.setTextSize(22);
        snooze.setBackgroundTintList(ColorStateList.valueOf(Color.rgb(222, 210, 248)));
        LinearLayout.LayoutParams sp = new LinearLayout.LayoutParams(-1, 150); sp.topMargin = 22; root.addView(snooze, sp);
        setContentView(root); stop.setOnClickListener(v -> stopCurrent());
        snooze.setOnClickListener(v -> snoozeWakeAlarm());
    }

    private void stopCurrent() {
        AlarmDiagnostics.record(this, (adhan ? "ADHAN" : "ALARM") + "_USER_STOP_TAPPED id=" + id);
        NativeBridge.savePendingEvent(this, id, "dismiss", 0);
        Intent s = new Intent(this, AlarmService.class).setAction(AlarmService.STOP); startService(s); finish();
    }

    private void snoozeWakeAlarm() {
        AlarmDiagnostics.record(this, "USER_SNOOZE_TAPPED id=" + id);
        long at = System.currentTimeMillis() + 300000L; NativeBridge.savePendingEvent(this, id, "snooze", at);
        try {
            JSONObject o = new JSONObject(getIntent().getStringExtra("options") == null ? "{}" : getIntent().getStringExtra("options"));
            o.put("at", at); o.put("alarm", true); o.put("wakeAlarm", true); o.put("title", o.optString("title", "یادک · بیدارباش"));
            o.put("body", o.optString("body", "وقت بیدار شدنه")); o.put("ringSeconds", 0);
            NativeBridge.schedule(this, id, o.toString(), getIntent().getStringExtra("soundPath"));
        } catch (Exception ignored) { }
        Intent s = new Intent(this, AlarmService.class).setAction(AlarmService.STOP); startService(s); finish();
    }

    @Override public void onBackPressed() { }
}
