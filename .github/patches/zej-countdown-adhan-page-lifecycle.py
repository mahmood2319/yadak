from pathlib import Path
import hashlib
import xml.etree.ElementTree as ET

base = Path("project/native-android/app/src/main")
java = base / "java/ir/yadak/app"
receiver = java / "PrayerCountdownReceiver.java"
manifest = base / "AndroidManifest.xml"
activity = java / "PrayerCountdownActivity.java"

required = [receiver, manifest, java / "AlarmActivity.java",
            java / "AlarmReceiver.java", java / "AlarmService.java",
            base / "assets/adhan_bg.webp",
            base / "res/layout/notification_zej_prayer_compact.xml",
            base / "res/layout/notification_zej_prayer_expanded.xml"]
for path in required:
    if not path.is_file():
        raise SystemExit("Required source missing: " + str(path))

protected = required[2:]
before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
          for p in protected if p.exists()}

# Route the full-screen countdown directly to its own Activity.
s = receiver.read_text(encoding="utf-8")
foreground = "if(MainActivity.showPrayerCountdownIfForeground(prayer,at,city))return;"
if s.count(foreground) != 1:
    raise SystemExit("Expected exactly one foreground MainActivity shortcut")
s = s.replace(foreground, "", 1)
main_target = "new Intent(c,MainActivity.class)"
if s.count(main_target) != 1:
    raise SystemExit("Expected exactly one MainActivity countdown PendingIntent target")
s = s.replace(main_target, "new Intent(c,PrayerCountdownActivity.class)", 1)
if "MainActivity.class" in s or "PrayerCountdownActivity.class" not in s:
    raise SystemExit("Countdown receiver still references MainActivity")
receiver.write_text(s, encoding="utf-8")

# Dedicated native screen: no WebView, no MainActivity, and no changes to
# the established adhan Activity or playback service.
source = r'''package ir.yadak.app;

import android.app.Activity;
import android.app.NotificationManager;
import android.content.Context;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.util.Locale;

public class PrayerCountdownActivity extends Activity {
    private final Handler handler = new Handler(Looper.getMainLooper());
    private long targetAt;
    private String prayer = "اذان";
    private String city = "موقعیت انتخاب‌شده";
    private TextView timerView;
    private TextView prayerView;
    private TextView cityView;
    private TextView adhanTimeView;

    private final Runnable ticker = new Runnable() {
        @Override public void run() {
            long left = targetAt - System.currentTimeMillis();
            if (left <= 0) {
                finish();
                return;
            }
            if (timerView != null) {
                long seconds = (left + 999L) / 1000L;
                long hours = seconds / 3600L;
                long minutes = (seconds % 3600L) / 60L;
                long secs = seconds % 60L;
                timerView.setText(persian(String.format(Locale.US, "%02d:%02d:%02d", hours, minutes, secs)));
            }
            handler.postDelayed(this, 250L);
        }
    };

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        prepareWindow();
        readIntent(getIntent());
        if (targetAt <= 0L) { finish(); return; }
        buildScreen();
        NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
        if (nm != null) nm.cancel(PrayerCountdownReceiver.NOTIFICATION_ID);
        startTicker();
    }

    @Override protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        setIntent(intent);
        readIntent(intent);
        if (targetAt <= 0L) { finish(); return; }
        if (prayerView != null) prayerView.setText("شمارش معکوس " + prayer);
        if (cityView != null) cityView.setText(city);
        if (adhanTimeView != null) adhanTimeView.setText("زمان اذان: " + timeOf(targetAt));
        startTicker();
    }

    private void prepareWindow() {
        if (Build.VERSION.SDK_INT >= 27) {
            setShowWhenLocked(true);
            setTurnScreenOn(true);
        } else {
            getWindow().addFlags(WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED |
                    WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON);
        }
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON |
                WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN);
    }

    private void readIntent(Intent intent) {
        if (intent == null) return;
        targetAt = intent.getLongExtra("at", 0L);
        prayer = intent.getStringExtra("prayer");
        city = intent.getStringExtra("city");
        if (prayer == null || prayer.trim().isEmpty()) prayer = "اذان";
        if (city == null || city.trim().isEmpty()) city = "موقعیت انتخاب‌شده";
    }

    private int dp(float value) {
        return (int) (value * getResources().getDisplayMetrics().density + 0.5f);
    }

    private TextView label(String value, int size, int color, boolean bold) {
        TextView view = new TextView(this);
        view.setText(value);
        view.setTextSize(size);
        view.setTextColor(color);
        view.setGravity(Gravity.CENTER);
        view.setTextDirection(TextView.TEXT_DIRECTION_RTL);
        view.setTypeface(Typeface.create("sans-serif", bold ? Typeface.BOLD : Typeface.NORMAL));
        return view;
    }

    private GradientDrawable rounded(int color, int stroke) {
        GradientDrawable shape = new GradientDrawable();
        shape.setColor(color);
        shape.setCornerRadius(dp(26));
        shape.setStroke(dp(1), stroke);
        return shape;
    }

    private void buildScreen() {
        int cream = Color.rgb(255, 247, 230);
        int gold = Color.rgb(238, 199, 132);
        int ink = Color.rgb(45, 43, 38);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER);
        root.setPadding(dp(24), dp(28), dp(24), dp(28));
        root.setBackground(new GradientDrawable(GradientDrawable.Orientation.TL_BR,
                new int[]{Color.rgb(35, 65, 70), Color.rgb(30, 48, 55), Color.rgb(75, 53, 48)}));

        root.addView(label("زیج  ·  لحظه‌ای برای آرامش", 17, gold, true),
                new LinearLayout.LayoutParams(-1, dp(42)));
        root.addView(label("☾", 62, cream, false),
                new LinearLayout.LayoutParams(-1, dp(112)));

        prayerView = label("شمارش معکوس " + prayer, 27, cream, true);
        LinearLayout.LayoutParams pp = new LinearLayout.LayoutParams(-1, dp(58));
        pp.topMargin = dp(8);
        root.addView(prayerView, pp);

        cityView = label(city, 15, Color.rgb(225, 220, 207), false);
        root.addView(cityView, new LinearLayout.LayoutParams(-1, dp(36)));

        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setGravity(Gravity.CENTER);
        card.setPadding(dp(16), dp(18), dp(16), dp(18));
        card.setBackground(rounded(Color.argb(34, 255, 255, 255), Color.argb(150, 238, 199, 132)));

        card.addView(label("زمان باقی‌مانده تا اذان", 16, gold, true),
                new LinearLayout.LayoutParams(-1, dp(38)));
        timerView = label("۰۰:۰۵:۰۰", 48, cream, true);
        timerView.setTextDirection(TextView.TEXT_DIRECTION_LTR);
        card.addView(timerView, new LinearLayout.LayoutParams(-1, dp(82)));
        adhanTimeView = label("زمان اذان: " + timeOf(targetAt), 15, Color.rgb(238, 230, 214), false);
        card.addView(adhanTimeView, new LinearLayout.LayoutParams(-1, dp(38)));

        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(-1, dp(190));
        cp.topMargin = dp(20);
        cp.bottomMargin = dp(24);
        root.addView(card, cp);

        Button close = new Button(this);
        close.setText("بستن شمارش معکوس");
        close.setTextSize(17);
        close.setAllCaps(false);
        close.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        close.setTextColor(ink);
        close.setBackground(rounded(Color.rgb(244, 211, 151), Color.rgb(255, 238, 199)));
        root.addView(close, new LinearLayout.LayoutParams(-1, dp(62)));
        close.setOnClickListener(v -> finish());

        root.addView(label("با فرا رسیدن وقت اذان، این صفحه خودکار بسته می‌شود", 13,
                Color.rgb(220, 216, 204), false),
                new LinearLayout.LayoutParams(-1, dp(48)));
        setContentView(root);
    }

    private void startTicker() {
        handler.removeCallbacks(ticker);
        ticker.run();
    }

    private String timeOf(long millis) {
        return new java.text.SimpleDateFormat("HH:mm", new Locale("fa", "IR"))
                .format(new java.util.Date(millis));
    }

    private String persian(String value) {
        return value.replace('0','۰').replace('1','۱').replace('2','۲').replace('3','۳')
                .replace('4','۴').replace('5','۵').replace('6','۶').replace('7','۷')
                .replace('8','۸').replace('9','۹');
    }

    @Override protected void onDestroy() {
        handler.removeCallbacks(ticker);
        super.onDestroy();
    }
}
'''
activity.write_text(source, encoding="utf-8")

# Register only the new countdown Activity.
xml = manifest.read_text(encoding="utf-8")
tag = '<activity android:name=".PrayerCountdownActivity" android:exported="false" android:showWhenLocked="true" android:turnScreenOn="true" android:excludeFromRecents="true" android:launchMode="singleTop" android:screenOrientation="portrait"/>'
if ".PrayerCountdownActivity" not in xml:
    anchor = '<activity android:name=".AlarmActivity"'
    if xml.count(anchor) != 1:
        raise SystemExit("Manifest AlarmActivity anchor is not unique")
    xml = xml.replace(anchor, tag + "\n        " + anchor, 1)
manifest.write_text(xml, encoding="utf-8")
ET.parse(manifest)

after = {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
         for p in protected if p.exists()}
if before != after:
    raise SystemExit("Protected alarm, audio, lock-card, or adhan-background files changed")

assert "PrayerCountdownActivity.class" in receiver.read_text(encoding="utf-8")
assert "MainActivity.class" not in receiver.read_text(encoding="utf-8")
assert ".PrayerCountdownActivity" in manifest.read_text(encoding="utf-8")
print("COUNTDOWN_LAUNCHES_DEDICATED_NATIVE_ACTIVITY")
print("NO_MAINACTIVITY_LAUNCH_OR_WEBVIEW_FLASH")
print("COUNTDOWN_ACTIVITY_CLOSES_AT_ADHAN_TIME")
print("ALARM_ACTIVITY_ALARM_RECEIVER_ALARM_SERVICE_AND_AUDIO_UNCHANGED")
print("LOCK_CARD_LAYOUTS_AND_ADHAN_BACKGROUND_UNCHANGED")
