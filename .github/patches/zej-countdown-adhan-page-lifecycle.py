from pathlib import Path
import hashlib
import re
import subprocess
import tempfile

base = Path("project/native-android/app/src/main")
java = base / "java/ir/yadak/app"
html = base / "assets/index.html"
bridge = java / "NativeBridge.java"
alarm = java / "AlarmActivity.java"
service = java / "AlarmService.java"
receiver = java / "AlarmReceiver.java"

required = [html, bridge, alarm, service, receiver]
for path in required:
    if not path.is_file():
        raise SystemExit("Required Zej source file missing: " + str(path))

protected = [
    service,
    receiver,
    base / "assets/adhan_bg.webp",
    base / "res/layout/notification_zej_prayer_compact.xml",
    base / "res/layout/notification_zej_prayer_expanded.xml",
]
before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in protected if p.exists()}

# 1) At the exact adhan time, remove the countdown overlay and finish only
#    MainActivity. Do not use finishAndRemoveTask or stop the adhan service.
h = html.read_text(encoding="utf-8")
old_tick = 'if(left<=0){root.querySelector(".zej-count-label").textContent="وقت اذان فرا رسید";root.querySelector(".zej-count-prayer").textContent="اذان "+safePrayer;clearInterval(root._zejTimer);}'
new_tick = 'if(left<=0){clearInterval(root._zejTimer);root.remove();setTimeout(function(){if(window.YadakNative&&typeof YadakNative.finishCountdownActivity==="function")YadakNative.finishCountdownActivity();},350);}'
if h.count(old_tick) != 1:
    raise SystemExit("Dedicated countdown completion block not found exactly once; refusing unsafe edit")
h = h.replace(old_tick, new_tick, 1)
if old_tick in h or new_tick not in h:
    raise SystemExit("Countdown completion replacement did not validate")
html.write_text(h, encoding="utf-8")

# 2) Add a narrow native bridge that finishes only the countdown Activity.
#    The existing exitApp()/finishAndRemoveTask() implementation is untouched.
s = bridge.read_text(encoding="utf-8")
anchor = '@JavascriptInterface public void exitApp(){activity.runOnUiThread(()->{if(Build.VERSION.SDK_INT>=21)activity.finishAndRemoveTask();else activity.finish();});}'
method = '''
 @JavascriptInterface public void finishCountdownActivity(){
  activity.runOnUiThread(()->{
   if(!activity.isFinishing()){
    AlarmDiagnostics.record(activity,"PRAYER_COUNTDOWN_SCREEN_FINISHED_AT_ADHAN");
    activity.finish();
   }
  });
 }
'''
if "finishCountdownActivity()" not in s:
    if s.count(anchor) != 1:
        raise SystemExit("NativeBridge exitApp anchor not unique; refusing bridge edit")
    s = s.replace(anchor, anchor + method, 1)
if s.count("finishCountdownActivity()") != 1 or "activity.finishAndRemoveTask()" not in s:
    raise SystemExit("Native countdown-close bridge validation failed")
bridge.write_text(s, encoding="utf-8")

# 3) Close only the adhan screen after five minutes. AlarmService is separate
#    and remains untouched, so playback continues until its normal completion
#    or the user's explicit stop action.
s = alarm.read_text(encoding="utf-8")
for imp in ["import android.os.Handler;", "import android.os.Looper;"]:
    if imp not in s:
        marker = "import android.os.Bundle;"
        if marker not in s:
            raise SystemExit("AlarmActivity import anchor missing")
        s = s.replace(marker, marker + "\n" + imp, 1)

field_anchor = "    private SeekBar adhanVolumeBar;"
field = '''
    private final Handler adhanPageHandler = new Handler(Looper.getMainLooper());
    private final Runnable closeAdhanPage = () -> {
        if (adhan && !isFinishing()) {
            AlarmDiagnostics.record(this, "ADHAN_PAGE_AUTO_CLOSED_AFTER_5_MINUTES");
            finish();
        }
    };
'''
if "closeAdhanPage" not in s:
    if s.count(field_anchor) != 1:
        raise SystemExit("AlarmActivity field insertion point not unique")
    s = s.replace(field_anchor, field_anchor + field, 1)

show_anchor = "        if (adhan) showAdhan(); else showWakeAlarm();"
show_replacement = '''        if (adhan) {
            showAdhan();
            adhanPageHandler.removeCallbacks(closeAdhanPage);
            adhanPageHandler.postDelayed(closeAdhanPage, 5L * 60L * 1000L);
        } else {
            adhanPageHandler.removeCallbacks(closeAdhanPage);
            showWakeAlarm();
        }'''
if "postDelayed(closeAdhanPage, 5L * 60L * 1000L)" not in s:
    if s.count(show_anchor) != 1:
        raise SystemExit("AlarmActivity show() branch not unique")
    s = s.replace(show_anchor, show_replacement, 1)

destroy_anchor = "    @Override public void onBackPressed() { }"
destroy_method = '''    @Override protected void onDestroy() {
        adhanPageHandler.removeCallbacks(closeAdhanPage);
        super.onDestroy();
    }

'''
if "protected void onDestroy()" not in s:
    if s.count(destroy_anchor) != 1:
        raise SystemExit("AlarmActivity lifecycle insertion point not unique")
    s = s.replace(destroy_anchor, destroy_method + destroy_anchor, 1)

if "postDelayed(closeAdhanPage, 5L * 60L * 1000L)" not in s:
    raise SystemExit("Five-minute adhan page timeout was not installed")
runnable_start = s.index("private final Runnable closeAdhanPage")
runnable_end = s.index("};", runnable_start) + 2
runnable = s[runnable_start:runnable_end]
if "finish();" not in runnable or "stopCurrent" in runnable or "AlarmService.STOP" in runnable:
    raise SystemExit("Auto-close must finish only the Activity and must not stop audio")
if s.count("private void stopCurrent()") != 1 or "AlarmService.STOP" not in s:
    raise SystemExit("Existing explicit stop button/service path unexpectedly changed")
alarm.write_text(s, encoding="utf-8")

# 4) Confirm no changes to the adhan playback engine, receiver, lock-card
#    RemoteViews, or background art.
after = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in protected if p.exists()}
if before != after:
    raise SystemExit("Protected adhan service/receiver, lock-card layouts, or background changed")

# 5) Syntax-check all inline JavaScript in the edited HTML.
scripts = re.findall(r"<script[^>]*>(.*?)</script>", html.read_text(encoding="utf-8"), re.S | re.I)
with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as f:
    f.write("\n".join(scripts))
    f.flush()
    subprocess.run(["node", "--check", f.name], check=True)

assert "root.remove();setTimeout(function(){if(window.YadakNative&&typeof YadakNative.finishCountdownActivity===\\"function\\")" in html.read_text(encoding="utf-8")
assert "PRAYER_COUNTDOWN_SCREEN_FINISHED_AT_ADHAN" in bridge.read_text(encoding="utf-8")
assert "ADHAN_PAGE_AUTO_CLOSED_AFTER_5_MINUTES" in alarm.read_text(encoding="utf-8")
assert "AlarmService.STOP" not in runnable
print("COUNTDOWN_PAGE_REMOVED_AT_ADHAN_AND_MAIN_ACTIVITY_FINISHED")
print("ADHAN_ACTIVITY_AUTO_CLOSES_AFTER_5_MINUTES")
print("ADHAN_PLAYBACK_SERVICE_AND_RECEIVER_UNCHANGED")
print("LOCK_CARD_LAYOUTS_REMINDERS_DUAS_AND_BACKGROUND_ART_UNCHANGED")
