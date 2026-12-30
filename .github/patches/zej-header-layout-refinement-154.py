from pathlib import Path
import re, subprocess, tempfile

p = Path("project/native-android/app/src/main/assets/index.html")
h = p.read_text(encoding="utf-8")
marker = "ZEJ_HEADER_LAYOUT_REFINEMENT_154"
if marker in h:
    raise SystemExit("Header layout refinement already applied")

js = r"""
/* ZEJ_HEADER_LAYOUT_REFINEMENT_154 — presentation-only; preserve all reminder and prayer handlers. */
(function(){
"use strict";
function arrange(){
 const header=document.querySelector(".app>header");
 if(!header)return false;
 const brand=header.querySelector(".header-identity .brand");
 const actions=header.querySelector(".header-actions");
 if(!brand||!actions)return false;
 const reminder=[...actions.querySelectorAll("button")].find(b=>/یادآور\s*جدید/.test((b.innerText||b.textContent||"").trim()));
 if(!reminder)return false;
 /* Discard the earlier decorative clone and move the original SVG so its listeners and animation remain intact. */
 const prior=document.getElementById("zejReminderOwlOutside");
 const owl=header.querySelector(".brand .owl-mascot")||document.querySelector(".app>header .owl-mascot");
 if(prior&&prior!==owl)prior.remove();
 if(owl){
  let group=actions.querySelector(".zej-reminder-action");
  if(!group){group=document.createElement("div");group.className="zej-reminder-action";actions.insertBefore(group,reminder);}
  owl.id="zejReminderOwlOutside";
  owl.classList.add("zej-reminder-owl");
  owl.style.removeProperty("display");
  if(owl.parentElement!==group)group.appendChild(owl);
  if(reminder.parentElement!==group)group.appendChild(reminder);
 } else {
  reminder.classList.add("zej-reminder-button");
 }
 const dateWrap=document.querySelector(".zej-header-datetime-wrap");
 const datePanel=dateWrap&&dateWrap.querySelector(".zej-header-datetime-glass");
 if(dateWrap&&datePanel){
  dateWrap.setAttribute("aria-label","روز، تاریخ و ساعت");
  const date=datePanel.querySelector(".header-date");
  const clock=datePanel.querySelector(".header-clock,.header-time");
  if(date&&clock&&clock.parentElement!==datePanel)datePanel.appendChild(clock);
 }
 header.classList.add("zej-header-layout-154");
 return true;
}
function init(){
 arrange();
 const root=document.querySelector(".app");
 if(root){
  const observer=new MutationObserver(()=>arrange());
  observer.observe(root,{childList:true,subtree:true});
 }
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init,{once:true});else init();
})();
"""
css = r"""
/* ZEJ_HEADER_LAYOUT_REFINEMENT_154 */
.app>header.zej-header-layout-154{
 min-height:278px!important;
 padding:30px 22px 24px!important;
 box-sizing:border-box!important;
 display:flex!important;
 flex-direction:column!important;
 justify-content:space-between!important;
 gap:20px!important;
}
.app>header.zej-header-layout-154 .header-identity{
 min-height:86px!important;
 width:100%!important;
 align-items:center!important;
}
.app>header.zej-header-layout-154 .header-identity .brand{min-height:76px!important}
.app>header.zej-header-layout-154 .header-identity .brand .owl-mascot{display:none!important}
.app>header.zej-header-layout-154 .header-actions{
 display:flex!important;
 align-items:center!important;
 justify-content:flex-start!important;
 flex-wrap:wrap!important;
 gap:10px!important;
}
.app>header.zej-header-layout-154 .zej-reminder-action{
 display:flex!important;
 flex-direction:column!important;
 align-items:center!important;
 justify-content:center!important;
 gap:3px!important;
 min-width:128px!important;
 order:0!important;
}
.app>header.zej-header-layout-154 .zej-reminder-action .zej-reminder-owl{
 display:block!important;
 width:76px!important;height:76px!important;
 flex:0 0 76px!important;
 margin:0 auto -2px!important;
 object-fit:contain!important;
}
.app>header.zej-header-layout-154 .zej-reminder-action .btn.primary{
 min-width:128px!important;
 white-space:nowrap!important;
}
.zej-header-datetime-wrap{
 width:100%!important;
 margin:0 0 18px!important;
 padding:0 8px!important;
 box-sizing:border-box!important;
}
.zej-header-datetime-wrap .zej-header-datetime-glass{
 min-height:48px!important;
 padding:9px 14px!important;
 gap:clamp(8px,2.4vw,20px)!important;
 flex-wrap:wrap!important;
 justify-content:center!important;
}
.zej-header-datetime-wrap .header-date{
 display:flex!important;
 flex-direction:row!important;
 align-items:center!important;
 justify-content:center!important;
 gap:8px!important;
 white-space:nowrap!important;
}
.zej-header-datetime-wrap .header-date strong,
.zej-header-datetime-wrap .header-date span{
 font-size:clamp(13px,2.5vw,16px)!important;
 line-height:1.5!important;
 font-weight:800!important;
}
.zej-header-datetime-wrap .header-clock{
 font-size:clamp(15px,3vw,19px)!important;
 font-weight:900!important;
 white-space:nowrap!important;
}
@media(max-width:520px){
 .app>header.zej-header-layout-154{min-height:270px!important;padding:22px 14px 20px!important;gap:16px!important}
 .app>header.zej-header-layout-154 .header-identity{min-height:72px!important}
 .app>header.zej-header-layout-154 .header-actions{gap:7px!important}
 .app>header.zej-header-layout-154 .zej-reminder-action{min-width:112px!important}
 .app>header.zej-header-layout-154 .zej-reminder-action .zej-reminder-owl{width:66px!important;height:66px!important;flex-basis:66px!important}
 .app>header.zej-header-layout-154 .zej-reminder-action .btn.primary{min-width:112px!important;padding:9px 10px!important;font-size:12px!important}
 .zej-header-datetime-wrap{padding:0 2px!important;margin-bottom:14px!important}
 .zej-header-datetime-wrap .zej-header-datetime-glass{gap:7px!important;padding:8px 9px!important}
 .zej-header-datetime-wrap .header-date{gap:5px!important}
}
"""
h = h.replace("</head>", '<style id="zej-header-layout-refinement-154">' + css + "</style></head>", 1)
h = h.replace("</body>", "<script>" + js + "</script></body>", 1)

scripts = re.findall(r"<script\b[^>]*>([\s\S]*?)</script>", h, re.I)
for i, src in enumerate(scripts):
    if not src.strip():
        continue
    with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as f:
        f.write(src)
        f.flush()
        result = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
        if result.returncode:
            raise SystemExit(f"JS syntax error in script {i}: {result.stderr}")

for token in [marker, "zej-reminder-action", "zej-header-datetime-glass", "openEditor()"]:
    if token not in h:
        raise SystemExit("Missing expected header element: " + token)

p.write_text(h, encoding="utf-8")
print("ZEJ_HEADER_LAYOUT_REFINEMENT_154_APPLIED")
print("ORIGINAL_OWL_MOVED_ABOVE_REMINDER_BUTTON")
print("DAY_DATE_CLOCK_STAY_OUTSIDE_HEADER")
print("ALL_INLINE_JAVASCRIPT_SYNTAX_VALIDATED")
