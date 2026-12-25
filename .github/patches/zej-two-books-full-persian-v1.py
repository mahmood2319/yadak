from pathlib import Path
import re

BASE = Path("project/native-android/app/src/main")
HTML = BASE / "assets/index.html"

html = HTML.read_text(encoding="utf-8")

# Keep exactly two library tabs: Mafatih and Sahifa.
filters = re.compile(r'<div class="dua-filter" id="duaFilters">.*?</div>', re.S)
new_filters = (
    '<div class="dua-filter" id="duaFilters">'
    '<button class="dua-filter-btn active" type="button" data-dua-filter="all">همه</button>'
    '<button class="dua-filter-btn" type="button" data-dua-filter="مفاتیح‌الجنان">مفاتیح‌الجنان</button>'
    '<button class="dua-filter-btn" type="button" data-dua-filter="صحیفه سجادیه">صحیفه سجادیه</button>'
    '</div>'
)
html, n = filters.subn(new_filters, html, count=1)
if n != 1:
    raise SystemExit("Could not locate the dua-library filter row")

# Replace the old 53-item seed array and unrelated sample duas with the fetched complete library.
seed = re.compile(r'const YADAK_DUAS=\[\.\.\.\(window\.YADAK_DUA_LIBRARY\|\|\[\]\),.*?\n\];', re.S)
html, n = seed.subn('const YADAK_DUAS=[...(window.YADAK_DUA_LIBRARY||[])];', html, count=1)
if n != 1:
    raise SystemExit("Could not replace the old incomplete dua seed array")

# Search Arabic and Persian text, not just titles.
anchor = 'const YADAK_DUAS=[...(window.YADAK_DUA_LIBRARY||[])];'
search_index = r'''
const YADAK_DUA_SEARCH_NORMALIZE=value=>String(value||"").toLocaleLowerCase("fa").normalize("NFKD").replace(/[\u064B-\u065F\u0670\u0640]/g,"").replace(/[أإآٱ]/g,"ا").replace(/[ىي]/g,"ی").replace(/ك/g,"ک").replace(/[\u200c\u200f\u200e]/g,"").replace(/\s+/g," ").trim();
const YADAK_DUA_SEARCH_INDEX=YADAK_DUAS.map((item,index)=>({index,group:item.group||"",text:YADAK_DUA_SEARCH_NORMALIZE([item.title,item.subgroup,item.source,...(item.searchAliases||[]),...(item.pages||[]).flatMap(p=>[p.ar,p.meaning])].join(" "))}));
'''
if "const YADAK_DUA_SEARCH_INDEX=" not in html:
    if html.count(anchor) != 1:
        raise SystemExit("Dua data array anchor is not unique")
    html = html.replace(anchor, anchor + "\n" + search_index, 1)

# A complete two-book reader with no empty or misleading translation labels.
render_start = html.find("function yadakDuaRender(filter){")
render_end = html.find("\nfunction yadakDuaOpen(index)", render_start)
if render_start < 0 or render_end < 0:
    raise SystemExit("Could not locate the dua list renderer")
new_render = r'''function yadakDuaRender(filter){
 const list=$("duaList"),reader=$("duaReader");if(!list)return;
 if(reader)reader.hidden=true;list.hidden=false;
 const q=YADAK_DUA_SEARCH_NORMALIZE($("duaSearchInput")?.value||"");
 const matched=YADAK_DUA_SEARCH_INDEX.filter(x=>(filter==="all"||x.group===filter)&&(!q||x.text.includes(q)));
 list.innerHTML=matched.length?matched.map(x=>{
  const item=YADAK_DUAS[x.index],count=(item.pages||[]).length;
  return '<article class="dua-card"><button class="dua-open-btn" style="width:100%;text-align:right;background:transparent;padding:0" type="button" onclick="yadakDuaOpen('+x.index+')"><h4>'+escapeHtml(item.title)+'</h4><div class="dua-meaning">'+escapeHtml(item.subgroup||item.group)+' · '+faNum(count)+' بخش عربی و ترجمه فارسی</div><div class="dua-source">'+escapeHtml(item.source||"")+'</div></button></article>';
 }).join(""):'<div class="dua-card">موردی پیدا نشد. نام دعا یا عبارتی از متن عربی یا ترجمه فارسی را جست‌وجو کن.</div>';
}'''
html = html[:render_start] + new_render + html[render_end:]

# Reader layout: readable Arabic, matching Persian paragraphs, RTL and preserved paragraph breaks.
html = html.replace(
    '.dua-reader-ar{font-family:serif;font-size:clamp(25px,5vw,32px);line-height:2.35;text-align:justify;color:#172b4d;padding:14px 10px;background:#f8f3e8;border-radius:14px}',
    '.dua-reader-ar{font-family:serif;font-size:clamp(25px,5vw,32px);line-height:2.25;text-align:right;direction:rtl;white-space:pre-line;color:#172b4d;padding:16px 13px;background:#f8f3e8;border-radius:14px}'
)
html = html.replace(
    '.dua-reader-fa{font-size:16px;line-height:2.25;text-align:justify;color:#40372d;padding:12px 10px}',
    '.dua-reader-fa{font-size:16px;line-height:2.15;text-align:right;direction:rtl;white-space:pre-line;color:#40372d;padding:14px 10px}'
)

# Correct the introduction and search hint; no Nahj tab or claim remains.
dua_input = html.find('<input id="duaSearchInput"')
if dua_input < 0:
    raise SystemExit("Dua search input is missing")
intro_start = html.rfind('<p class="quran-intro">', 0, dua_input)
intro_end = html.find("</p>", intro_start)
if intro_start >= 0 and intro_end >= 0:
    intro_text = "کتابخانه شامل مفاتیح‌الجنان و صحیفه سجادیه است؛ متن عربی هر بخش همراه ترجمه فارسی همان بخش، عنوان و دسته‌بندی منبع نمایش داده می‌شود."
    html = html[:intro_start] + '<p class="quran-intro">' + intro_text + "</p>" + html[intro_end + 4:]
html = html.replace(
    "مفاتیح‌الجنان شامل ۵۳ متن آفلاین با ترجمهٔ فارسی است. صحیفه سجادیه شامل ۵۴ دعا با متن عربی و معرفی فارسی، و نهج‌البلاغه شامل خطبه‌ها، نامه‌ها و حکمت‌ها با متن عربی است. می‌توانی در نام‌ها و متن عربی جست‌وجو کنی.",
    "کتابخانه شامل مفاتیح‌الجنان و صحیفه سجادیه است؛ متن عربی هر بخش همراه ترجمه فارسی همان بخش، عنوان و دسته‌بندی منبع نمایش داده می‌شود."
)
html = html.replace(
    "جست‌وجو در نام، متن عربی و معرفی فارسی دعاها و کتاب‌ها…",
    "جست‌وجو در عنوان، متن عربی و ترجمه فارسی دعاها و زیارت‌ها…"
)
html = html.replace(
    "جست‌وجو در نام دعاها و زیارت‌ها…",
    "جست‌وجو در عنوان، متن عربی و ترجمه فارسی دعاها و زیارت‌ها…"
)

# Reader always uses the actual translation field; never substitute a topic summary.
old = '$("duaReaderMeaning").textContent=page.meaning||"";'
new = '$("duaReaderMeaning").textContent=page.meaning||"ترجمهٔ این بخش در منبع دریافت نشد؛ نمایش این مدخل باید در مرحلهٔ دریافت رد شود.";'
if old in html:
    html = html.replace(old, new, 1)

HTML.write_text(html, encoding="utf-8")

# Structural checks: two tabs only, full-text index and RTL formatting.
check = HTML.read_text(encoding="utf-8")
for token in [
    'data-dua-filter="مفاتیح‌الجنان"',
    'data-dua-filter="صحیفه سجادیه"',
    'YADAK_DUA_SEARCH_INDEX',
    'item.pages||[]',
    'white-space:pre-line',
    'direction:rtl',
]:
    if token not in check:
        raise SystemExit("Missing two-book reader feature: " + token)
if 'data-dua-filter="نهج البلاغه"' in check:
    raise SystemExit("Nahj al-Balagha tab must not be present in this two-book build")
print("TWO_BOOK_TABS_READY")
print("ARABIC_AND_PERSIAN_FULL_TEXT_SEARCH_READY")
print("ALIGNED_PARAGRAPHS_AND_RTL_READER_READY")
