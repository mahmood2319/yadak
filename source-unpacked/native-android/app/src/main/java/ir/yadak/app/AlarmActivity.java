package ir.yadak.app;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.Window;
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

    private int dp(float value) { return (int)(value * getResources().getDisplayMetrics().density + 0.5f); }

    private GradientDrawable shape(int color, int radius, int stroke, int strokeWidth) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color); d.setCornerRadius(dp(radius));
        if (strokeWidth > 0) d.setStroke(dp(strokeWidth), stroke);
        return d;
    }

    private GradientDrawable gradient(int a, int b, int c) {
        return new GradientDrawable(GradientDrawable.Orientation.TL_BR, new int[]{a,b,c});
    }

    private TextView label(String value, int size, int color, boolean bold) {
        TextView t = new TextView(this); t.setText(value); t.setTextSize(size); t.setTextColor(color);
        t.setGravity(Gravity.CENTER); t.setIncludeFontPadding(true);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return t;
    }

    private LinearLayout.Layout(LinearLayout root, View view, int height) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, height < 0 ? height : dp(height));
        root.addView(view, p); return p;
    }

    private void gap(LinearLayout root, int height) {
        View v = new View(this); root.addView(v, new LinearLayout.LayoutParams(1, dp(height)));
    }

    private JSONObject options() {
        try { return new JSONObject(getIntent().getStringExtra("options") == null ? "{}" : getIntent().getStringExtra("options")); }
        catch (Exception e) { return new JSONObject(); }
    }

    private void show() {
        id = getIntent().getStringExtra("id");
        adhan = id != null && id.startsWith("yadak_adhan_");
        AlarmDiagnostics.record(this, (adhan ? "ADHAN" : "ALARM") + "_ACTIVITY_SHOWN id=" + id);
        if (Build.VERSION.SDK_INT >= 27) { setShowWhenLocked(true); setTurnScreenOn(true); }
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON |
                WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED |
                WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON |
                WindowManager.LayoutParams.FLAG_DISMISS_KEYGUARD);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN |
                View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY |
                View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
        if (Build.VERSION.SDK_INT >= 21) {
            getWindow().setStatusBarColor(Color.rgb(77, 37, 34));
            getWindow().setNavigationBarColor(Color.rgb(77, 37, 34));
        }
        if (adhan) showAdhan(); else showWakeAlarm();
    }

    private void showAdhan() {
        JSONObject o = options();
        String title = o.optString("title", "اذان").replace("یادک · ", "").replace("یادک", "اذان");
        String subtitle = o.optString("body", "در حال پخش اذان");
        int cream = Color.rgb(255, 247, 229), gold = Color.rgb(244, 202, 119);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL); root.setGravity(Gravity.CENTER);
        root.setPadding(dp(25), dp(28), dp(25), dp(26));
        root.setBackground(gradient(Color.rgb(27, 47, 72), Color.rgb(18, 34, 57), Color.rgb(8, 24, 43)));

        TextView top = label("یادک  ✦  وقت بندگی", 15, gold, true);
        LinearLayout.LayoutParams tp = new LinearLayout.LayoutParams(-1, dp(38)); root.addView(top, tp);
        TextView emblem = label("☾", 76, gold, false);
        LinearLayout.LayoutParams ep = new LinearLayout.LayoutParams(-1, dp(112)); ep.topMargin = dp(5); root.addView(emblem, ep);
        TextView eyebrow = label("آوای آرامش", 17, Color.rgb(218, 224, 229), false);
        LinearLayout.LayoutParams eb = new LinearLayout.LayoutParams(-1, dp(32)); root.addView(eyebrow, eb);
        TextView prayer = label(title, 34, cream, true);
        LinearLayout.LayoutParams pp = new LinearLayout.LayoutParams(-1, dp(62)); root.addView(prayer, pp);
        TextView state = label(subtitle, 16, Color.rgb(229, 211, 173), false);
        state.setMaxLines(2);
        LinearLayout.LayoutParams st = new LinearLayout.LayoutParams(-1, dp(54)); root.addView(state, st);

        LinearLayout info = new LinearLayout(this); info.setOrientation(LinearLayout.VERTICAL);
        info.setGravity(Gravity.CENTER); info.setPadding(dp(18), dp(15), dp(18), dp(15));
        info.setBackground(shape(Color.argb(35,255,255,255), 24, Color.argb(150, gold), 1));
        TextView time = label(new SimpleDateFormat("HH:mm", Locale.getDefault()).format(new Date()), 30, cream, true);
        info.addView(time, new LinearLayout.LayoutParams(-1, dp(48)));
        TextView listening = label("با آرامش به نوای اذان گوش بسپار", 14, Color.rgb(221, 226, 232), false);
        info.addView(listening, new LinearLayout.LayoutParams(-1, dp(32)));
        LinearLayout.LayoutParams ip = new LinearLayout.LayoutParams(-1, dp(104)); ip.topMargin = dp(8); ip.bottomMargin = dp(12); root.addView(info, ip);

        TextView volumeTitle = label("تنظیم بلندی صدای اذان", 14, gold, true);
        root.addView(volumeTitle, new LinearLayout.LayoutParams(-1, dp(28)));
        SeekBar volume = new SeekBar(this); volume.setMax(100); volume.setProgress(100);
        volume.setContentDescription("تنظیم بلندی صدای اذان");
        root.addView(volume, new LinearLayout.LayoutParams(-1, dp(48)));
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

        Button stop = new Button(this); stop.setText("توقف پخش اذان"); stop.setTextSize(19);
        stop.setTypeface(Typeface.DEFAULT, Typeface.BOLD); stop.setTextColor(Color.rgb(57, 43, 35));
        stop.setAllCaps(false); stop.setBackground(shape(gold, 30, Color.rgb(255, 235, 187), 2));
        LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(-1, dp(68)); bp.topMargin = dp(12); root.addView(stop, bp);
        TextView footer = label("یادک · همراه لحظه‌های خوب", 12, Color.rgb(181, 197, 211), false);
        LinearLayout.LayoutParams fp = new LinearLayout.LayoutParams(-1, 0, 1); root.addView(footer, fp);
        setContentView(root);
        stop.setOnClickListener(v -> stopCurrent());
    }

    private void showWakeAlarm() {
        JSONObject o = options();
        String titleText = o.optString("title", "وقت بیدار شدنه").replace("یادک · ", "").replace("یادک", "").trim();
        String messageText = o.optString("body", "روز تازه منتظر توست");
        int cream = Color.rgb(255, 247, 230), ink = Color.rgb(83, 43, 35), gold = Color.rgb(202, 137, 66);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL); root.setGravity(Gravity.CENTER);
        root.setPadding(dp(25), dp(28), dp(25), dp(28));
        root.setBackground(gradient(Color.rgb(75, 40, 38), Color.rgb(112, 57, 43), Color.rgb(47, 35, 43)));

        TextView brand = label("یادک  ✦  بیدارباش", 16, Color.rgb(249, 218, 166), true);
        root.addView(brand, new LinearLayout.LayoutParams(-1, dp(40)));
        TextView sun = label("☀", 76, Color.rgb(250, 211, 139), false);
        LinearLayout.LayoutParams sunp = new LinearLayout.LayoutParams(-1, dp(112)); sunp.topMargin = dp(8); root.addView(sun, sunp);
        TextView time = label(new SimpleDateFormat("HH:mm", Locale.getDefault()).format(new Date()), 58, cream, true);
        root.addView(time, new LinearLayout.LayoutParams(-1, dp(88)));
        TextView title = label(titleText.isEmpty() ? "وقت بیدار شدنه" : titleText, 25, cream, true);
        root.addView(title, new LinearLayout.LayoutParams(-1, dp(52)));
        TextView message = label(messageText, 15, Color.rgb(246, 222, 189), false);
        message.setMaxLines(2);
        LinearLayout.LayoutParams mp = new LinearLayout.LayoutParams(-1, dp(48)); root.addView(message, mp);

        LinearLayout card = new LinearLayout(this); card.setOrientation(LinearLayout.VERTICAL);
        card.setGravity(Gravity.CENTER); card.setPadding(dp(15), dp(14), dp(15), dp(14));
        card.setBackground(shape(Color.argb(28,255,255,255), 24, Color.argb(150, gold), 1));
        TextView hint = label("صبحی تازه، فرصتی تازه", 16, cream, true);
        card.addView(hint, new LinearLayout.LayoutParams(-1, dp(34)));
        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(-1, dp(62)); cp.topMargin = dp(10); cp.bottomMargin = dp(18); root.addView(card, cp);

        Button stop = new Button(this); stop.setText("خاموش کردن"); stop.setTextSize(21);
        stop.setTypeface(Typeface.DEFAULT, Typeface.BOLD); stop.setTextColor(ink); stop.setAllCaps(false);
        stop.setBackground(shape(Color.rgb(255, 224, 207), 28, Color.rgb(255, 244, 225), 2));
        LinearLayout.LayoutParams sp = new LinearLayout.LayoutParams(-1, dp(78)); root.addView(stop, sp);

        Button snooze = new Button(this); snooze.setText("به تأخیر انداختن  ·  ۵ دقیقه"); snooze.setTextSize(18);
        snooze.setTypeface(Typeface.DEFAULT, Typeface.BOLD); snooze.setTextColor(Color.rgb(70, 48, 54));
        snooze.setAllCaps(false); snooze.setBackground(shape(Color.rgb(244, 211, 151), 28, Color.rgb(255, 235, 191), 2));
        LinearLayout.LayoutParams zp = new LinearLayout.LayoutParams(-1, dp(78)); zp.topMargin = dp(13); root.addView(snooze, zp);
        TextView footer = label("برای خاموش‌کردن یا ۵ دقیقه چرت، دکمه را لمس کن", 12, Color.rgb(230, 206, 181), false);
        LinearLayout.LayoutParams fp = new LinearLayout.LayoutParams(-1, 0, 1); root.addView(footer, fp);

        setContentView(root);
        stop.setOnClickListener(v -> stopCurrent());
        snooze.setOnClickListener(v -> snoozeWakeAlarm());
    }

    private void stopCurrent() {
        AlarmDiagnostics.record(this, (adhan ? "ADHAN" : "ALARM") + "_USER_STOP_TAPPED id=" + id);
        NativeBridge.savePendingEvent(this, id, "dismiss", 0);
        Intent s = new Intent(this, AlarmService.class).setAction(AlarmService.STOP);
        startService(s); finish();
    }

    private void snoozeWakeAlarm() {
        AlarmDiagnostics.record(this, "USER_SNOOZE_TAPPED id=" + id);
        long at = System.currentTimeMillis() + 300000L;
        NativeBridge.savePendingEvent(this, id, "snooze", at);
        try {
            JSONObject o = options();
            o.put("at", at); o.put("alarm", true); o.put("wakeAlarm", true);
            o.put("title", o.optString("title", "یادک · بیدارباش"));
            o.put("body", o.optString("body", "وقت بیدار شدنه")); o.put("ringSeconds", 0);
            NativeBridge.schedule(this, id, o.toString(), getIntent().getStringExtra("soundPath"));
        } catch (Exception ignored) { }
        Intent s = new Intent(this, AlarmService.class).setAction(AlarmService.STOP);
        startService(s); finish();
    }

    @Override public void onBackPressed() { }
}
