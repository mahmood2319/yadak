from pathlib import Path
import re, json

root=Path("project")
files=[root/"index.html",root/"native-android/app/src/main/assets/index.html"]
terms=[
  "localStorage","sessionStorage","theme","data-theme","themeSelect",
  "selectedTheme","applyTheme","setTheme","weather-card","weatherCard",
  "یادآور","نمایش یادآور","lock-card","lockCard"
]
for p in files:
    if not p.exists():
        print("SOURCE_MISSING",p)
        continue
    s=p.read_text(encoding="utf-8",errors="replace")
    print("\n=== FILE",p,"BYTES",len(s),"===")
    for term in terms:
        hits=[m.start() for m in re.finditer(re.escape(term),s,re.I)]
        if hits:
            print("\n--- TERM",term,"COUNT",len(hits),"---")
            for pos in hits[:4]:
                print(s[max(0,pos-500):min(len(s),pos+1100)].replace("\n"," ")[:1700])
