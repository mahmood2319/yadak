"""Visible, separate filters for the three offline classic-book collections.\n# Trigger the isolated 1.0.136 device-test build from main."""
from pathlib import Path
import json
import re
import sys

BASE = Path("project/native-android/app/src/main")
HTML = BASE / "assets/index.html"
NAHJ = Path("/tmp/nahj.mARkdown")
SAHIFA = Path("/tmp/sahifa.completed")
OUT = BASE / "assets/classic-books.js"

def clean_text(raw):
    parts = []
    for line in raw.splitlines():
        line = re.sub(r"PageV\d+P\d+", " ", line)
        line = re.sub(r"\bms\d+\b", " ", line)
        line = re.sub(r"^###\s*\|\|\|\s*", "", line)
        line = re.sub(r"^(?:#|~~)\s*", "", line)
        line = line.strip()
        if line and not line.startswith("#META#"):
            parts.append(line)
    return re.sub(r"\s+", " ", " ".join(parts)).strip()

def fa_num(n):
    return str(n).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))

SAHIFA_TITLES = [
    "توحید و ستایش خداوند",
    "درود بر پیامبر و خاندان او",
    "دعا برای فرشتگان و حاملان عرش",
    "دعا برای پیروان پیامبران",
    "دعا برای خود و نزدیکان",
    "دعا برای صبح و شام",
    "دعا هنگام سختی و اندوه",
    "پناه بردن به خدا از بدی‌ها",
    "طلب آمرزش و بخشش",
    "پناه بردن به خداوند",
    "درخواست عاقبت‌به‌خیری",
    "اعتراف به گناه و درخواست توبه",
    "درخواست حاجت‌ها",
    "دعا برای دادخواهی از ستم",
    "دعا هنگام بیماری و گرفتاری",
    "درخواست عفو و بخشش",
    "پناه بردن از شر شیطان",
    "درخواست دفع بلا و عافیت",
    "درخواست باران",
    "مکارم اخلاق و کردار پسندیده",
    "هنگام هجوم اندوه و نگرانی",
    "درخواست گشایش در دشواری‌ها",
    "درخواست عافیت و شکرگزاری",
    "دعا برای پدر و مادر",
    "دعا برای فرزندان",
    "دعا برای همسایگان و دوستان",
    "دعا برای مرزداران",
    "پناه بردن به خداوند",
    "درخواست گشایش روزی",
    "درخواست ادای قرض و بدهی",
    "توبه و بازگشت به خدا",
    "پس از نماز شب",
    "درخواست خیر و راهنمایی",
    "هنگام گرفتار شدن به گناه",
    "رضایت به خواست الهی",
    "هنگام دیدن ابر و شنیدن رعد",
    "اعتراف به ناتوانی در شکرگزاری",
    "پوزش از کوتاهی در حق مردم",
    "درخواست عفو و رحمت",
    "یاد مرگ و آمادگی برای آن",
    "درخواست پرده‌پوشی و محافظت",
    "پس از ختم قرآن",
    "هنگام دیدن هلال ماه",
    "آغاز ماه رمضان",
    "وداع با ماه رمضان",
    "روز عید فطر و جمعه",
    "دعای روز عرفه",
    "روز عید قربان و جمعه",
    "دفع شر دشمنان",
    "ترس و خشیت از خداوند",
    "تضرع و زاری به درگاه خدا",
    "اصرار در درخواست از خداوند",
    "اظهار فروتنی در پیشگاه خدا",
    "درخواست رفع اندوه",
]

sahifa_raw = SAHIFA.read_text(encoding="utf-8-sig")
sahifa_matches = list(re.finditer(r"(?m)^###\s*\|\s*\((\d+)\)\s*(.+)$", sahifa_raw))
sahifa_items = []
for i, match in enumerate(sahifa_matches):
    number = int(match.group(1))
    if number < 1 or number > 54:
        continue
    end = sahifa_matches[i + 1].start() if i + 1 < len(sahifa_matches) else len(sahifa_raw)
    arabic = clean_text(sahifa_raw[match.end():end])
    if len(arabic) < 120:
        raise SystemExit(f"Sahifa supplication {number} is unexpectedly short")
    topic = SAHIFA_TITLES[number - 1]
    title = f"صحیفه سجادیه — دعای {fa_num(number)}: {topic}"
    summary = f"موضوع دعا: {topic}. متن عربی از نسخهٔ تصحیح‌شدهٔ OpenITI؛ ترجمهٔ کامل فارسی در این نسخه درج نشده است."
    sahifa_items.append({
        "title": title,
        "group": "صحیفه سجادیه",
        "subgroup": "دعاهای صحیفه",
        "searchAliases": [f"دعای {fa_num(number)}", f"صحیفه {fa_num(number)}", topic],
        "pages": [{"ar": arabic, "meaning": summary}],
        "source": "صحیفه سجادیه کامله، نسخهٔ Shia001112-ara1 از OpenITI RELEASE؛ متن عربی؛ مجوز CC BY-NC-SA 4.0؛ https://creativecommons.org/licenses/by-nc-sa/4.0/",
        "license": "CC BY-NC-SA 4.0",
    })
if len(sahifa_items) != 54:
    raise SystemExit(f"Expected 54 canonical Sahifa supplications; found {len(sahifa_items)}")

nahj_raw = NAHJ.read_text(encoding="utf-8-sig")
nahj_lines = nahj_raw.splitlines()
category = None
category_counts = {"خطبه‌ها": 0, "نامه‌ها": 0, "حکمت‌ها": 0}
nahj_items = []
i = 0
while i < len(nahj_lines):
    line = nahj_lines[i]
    if re.match(r"^###\s*\|(?!\|)", line):
        header = line
        if "خطب" in header or "أوامره" in header:
            category = "خطبه‌ها"
        elif "كتب" in header or "رسائل" in header:
            category = "نامه‌ها"
        elif "حكم" in header or "مواعظ" in header:
            category = "حکمت‌ها"
        i += 1
        continue

    match = re.match(r"^###\s*\|\| (?!\|)(.+)$", line)
    if not match or category is None:
        i += 1
        continue

    heading = match.group(1).strip()
    body_lines = []
    i += 1
    while i < len(nahj_lines):
        candidate = nahj_lines[i]
        if re.match(r"^###\s*\|\| (?!\|)", candidate) or re.match(r"^###\s*\|(?!\|)", candidate):
            break
        body_lines.append(candidate)
        i += 1

    arabic = clean_text("\n".join(body_lines))
    if not arabic:
        continue

    category_counts[category] += 1
    number = category_counts[category]
    if category == "خطبه‌ها":
        kind = "خطبه"
    elif category == "نامه‌ها":
        kind = "نامه"
    else:
        kind = "حکمت"
    title = f"نهج البلاغه — {kind} {fa_num(number)}: {heading}"
    nahj_items.append({
        "title": title,
        "group": "نهج البلاغه",
        "subgroup": category,
        "searchAliases": [f"{kind} {fa_num(number)}", f"{kind} {number}", category],
        "pages": [{"ar": arabic, "meaning": ""}],
        "source": "نهج البلاغه، متن عربی نسخهٔ Shia20200618-ara1 از OpenITI 0425AH؛ بدون شرح؛ مجوز CC BY-NC-SA 4.0؛ https://creativecommons.org/licenses/by-nc-sa/4.0/",
        "license": "CC BY-NC-SA 4.0",
    })

if len(nahj_items) < 700:
    raise SystemExit(f"Nahj al-Balagha source parse incomplete: {len(nahj_items)} entries")
if min(category_counts.values()) < 60:
    raise SystemExit(f"Nahj section categories look incomplete: {category_counts}")

classic = sahifa_items + nahj_items
OUT.write_text(
    "window.YADAK_CLASSIC_BOOKS = " + json.dumps(classic, ensure_ascii=False, separators=(",", ":")) + ";\n",
    encoding="utf-8",
)

html = HTML.read_text(encoding="utf-8")
dua_input = html.find('<input id="duaSearchInput"')
if dua_input < 0: raise SystemExit("Dua search input missing")
intro_start = html.rfind('<p class="quran-intro">', 0, dua_input)
intro_end = html.find("</p>", intro_start)
if intro_start < 0 or intro_end < 0: raise SystemExit("Dua introduction paragraph missing")
intro_text = "مفاتیح‌الجنان شامل ۵۳ متن آفلاین با ترجمهٔ فارسی است. صحیفه سجادیه شامل ۵۴ دعا با متن عربی و معرفی فارسی، و نهج‌البلاغه شامل خطبه‌ها، نامه‌ها و حکمت‌ها با متن عربی است. می‌توانی در نام‌ها و متن عربی جست‌وجو کنی."
html = html[:intro_start] + '<p class="quran-intro">' + intro_text + "</p>" + html[intro_end + 4:]
html = html.replace("<h3>🤲 دعاها و مناجات</h3>", "<h3>🤲 دعاها و متون اهل‌بیت</h3>", 1)
html = html.replace("<small>متن عربی همراه ترجمهٔ فارسی</small>", "<small>مفاتیح‌الجنان، صحیفه سجادیه و نهج‌البلاغه</small>", 1)
dua_script = '<script src="dua-library.js"></script>'
classic_script = '<script src="classic-books.js"></script>'
if classic_script not in html:
    if dua_script not in html:
        raise SystemExit("Mafatih script include missing before classic-book integration")
    html = html.replace(dua_script, dua_script + "\n" + classic_script, 1)

classic_spread = "...(window.YADAK_CLASSIC_BOOKS||[])"
dua_spread = "...(window.YADAK_DUA_LIBRARY||[])"
if classic_spread not in html:
    if html.count(dua_spread) != 1:
        raise SystemExit("Cannot find unique Mafatih array insertion point")
    html = html.replace(dua_spread, dua_spread + "," + classic_spread, 1)

filter_marker = '<button class="dua-filter-btn" type="button" data-dua-filter="مناسبتی">اعمال مناسبتی</button>'
extra_filters = (
    '<button class="dua-filter-btn" type="button" data-dua-filter="مفاتیح‌الجنان">مفاتیح‌الجنان</button>'
    '<button class="dua-filter-btn" type="button" data-dua-filter="صحیفه سجادیه">صحیفه سجادیه</button>'
    '<button class="dua-filter-btn" type="button" data-dua-filter="نهج البلاغه">نهج‌البلاغه</button>'
)
if 'data-dua-filter="صحیفه سجادیه"' not in html:
    if html.count(filter_marker) != 1:
        raise SystemExit("Cannot find dua filter row for classic-book filters")
    html = html.replace(filter_marker, filter_marker + extra_filters, 1)

html = html.replace(
    "جست‌وجو در نام دعاها و زیارت‌ها…",
    "جست‌وجو در نام، متن عربی و معرفی فارسی دعاها و کتاب‌ها…",
    1,
)
html = html.replace(
    '<div class="dua-reader-label">ترجمهٔ فارسی</div>',
    '<div class="dua-reader-label" id="duaReaderMeaningLabel">ترجمهٔ فارسی</div>',
    1,
)

index_anchor = "let yadakDuaCurrentIndex=-1,yadakDuaCurrentPage=0;"
index_code = (
    'const YADAK_DUA_SEARCH_INDEX=YADAK_DUAS.map((x,i)=>({index:i,group:x.group||"",'
    'text:yadakDuaSearchNormalize([x.title,x.source,x.subgroup,...(x.searchAliases||[]),'
    '...(x.pages||[]).flatMap(p=>[p.ar,p.meaning])].join(" "))}));\n'
)
if "const YADAK_DUA_SEARCH_INDEX=" not in html:
    if html.count(index_anchor) != 1:
        raise SystemExit("Cannot find the dua search index insertion point")
    html = html.replace(index_anchor, index_code + index_anchor, 1)

render_start = html.find("function yadakDuaRender(filter){")
render_end = html.find("\nfunction yadakDuaOpen(index)", render_start)
if render_start < 0 or render_end < 0:
    raise SystemExit("Cannot locate the complete dua renderer for safe replacement")

new_render = r'''function yadakDuaRender(filter){
 const list=$("duaList"),reader=$("duaReader");if(!list)return;
 if(reader)reader.hidden=true;list.hidden=false;
 const q=yadakDuaSearchNormalize($("duaSearchInput")?.value||"");
 const matched=YADAK_DUA_SEARCH_INDEX.filter(x=>((filter==="all")||(filter==="مفاتیح‌الجنان"&&x.group!=="صحیفه سجادیه"&&x.group!=="نهج البلاغه")||x.group===filter)&&(!q||x.text.includes(q)));
 const items=matched.slice(0,q?100:60).map(x=>({item:YADAK_DUAS[x.index],index:x.index}));
 list.innerHTML=items.length?items.map(x=>{
  const label=x.item.group==="نهج البلاغه"?"متن عربی":(x.item.group==="صحیفه سجادیه"?"متن عربی و معرفی فارسی":"متن عربی و ترجمهٔ فارسی");
  return '<article class="dua-card"><button class="dua-open-btn" style="width:100%;text-align:right;background:transparent;padding:0" type="button" onclick="yadakDuaOpen('+x.index+')"><h4>'+escapeHtml(x.item.title)+'</h4><div class="dua-meaning">'+faNum((x.item.pages||[]).length)+' بخش · '+label+'</div><div class="dua-source">'+escapeHtml(x.item.source||"مفاتیح‌الجنان")+'</div></button></article>';
 }).join(""):'<div class="dua-card">موردی پیدا نشد. عبارت دیگری جست‌وجو کن.</div>';
 if(matched.length>items.length)list.insertAdjacentHTML("beforeend",'<div class="dua-card">برای دیدن همهٔ موارد، عبارت دقیق‌تری جست‌وجو کن؛ حداکثر ۱۰۰ نتیجه نمایش داده می‌شود.</div>');
}'''
html = html[:render_start] + new_render + html[render_end:]

old_meaning = '$("duaReaderMeaning").textContent=page.meaning||"";'
new_meaning = (
    '$("duaReaderMeaning").textContent=page.meaning||"ترجمهٔ فارسی این متن در این نسخه درج نشده است.";'
    'const meaningLabel=$("duaReaderMeaningLabel");'
    'if(meaningLabel)meaningLabel.textContent=page.meaning?(item.group==="صحیفه سجادیه"?"معرفی فارسی":"ترجمهٔ فارسی"):"ترجمهٔ فارسی";'
)
if old_meaning in html:
    html = html.replace(old_meaning, new_meaning, 1)
elif new_meaning not in html:
    raise SystemExit("Cannot safely update the dua reader translation label")

HTML.write_text(html, encoding="utf-8")

# Validate generated data, source attribution, script wiring, filters and full-text index.
check = HTML.read_text(encoding="utf-8")
js = OUT.read_text(encoding="utf-8")
if 'classic-books.js' not in check or classic_spread not in check:
    raise SystemExit("Classic books are not connected to the app")
for tab in ['data-dua-filter="مفاتیح‌الجنان"', 'data-dua-filter="صحیفه سجادیه"', 'data-dua-filter="نهج البلاغه"']:
    if tab not in check:
        raise SystemExit("Book-library tab missing: " + tab)
if 'filter==="مفاتیح‌الجنان"&&x.group!=="صحیفه سجادیه"&&x.group!=="نهج البلاغه"' not in check:
    raise SystemExit("Mafatih tab is not connected to its complete dua collection")
if "YADAK_DUA_SEARCH_INDEX" not in check or "searchAliases" not in js:
    raise SystemExit("Full-text search index or aliases missing")
if len(sahifa_items) != 54 or len(nahj_items) < 700:
    raise SystemExit("Classic book entry counts failed validation")
print("SAHIFA_SUPPLICATIONS", len(sahifa_items))
print("NAHJ_ENTRIES", len(nahj_items))
print("NAHJ_CATEGORIES", json.dumps(category_counts, ensure_ascii=False))
print("CLASSIC_BOOKS_TOTAL", len(classic))
print("CLASSIC_BOOKS_SEARCH_AND_FILTERS_READY")
print("OPENITI_ATTRIBUTION_AND_LICENSE_INCLUDED")
