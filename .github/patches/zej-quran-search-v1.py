from pathlib import Path

CSS = r"""
.quran-search-box{background:#fff;border:1px solid #eadfcf;border-radius:14px;padding:12px;margin:10px 0}
.quran-search-box label{display:block;font-weight:800;color:#604b32;margin:0 0 7px}
.quran-search-box input{width:100%;min-height:46px;border:1px solid #d9c8a9;border-radius:11px;padding:10px 12px;background:#fff;font:inherit;color:#24324b;box-sizing:border-box}
.quran-search-results{display:grid;gap:7px;margin-top:8px}
.quran-search-result{display:block;width:100%;text-align:right;background:#fffaf1;border:1px solid #eadfcf;border-radius:11px;padding:10px 12px;color:#24324b;font:inherit;line-height:1.8}
.quran-search-result small{display:block;color:#86745c;font-size:11px}
.quran-search-empty{padding:10px;color:#786b58;font-size:12px;line-height:1.9}
.quran-surah-info{background:linear-gradient(145deg,#fffaf0,#f4eadb);border:1px solid #e5d3b2;border-radius:16px;padding:15px;margin:12px 0;line-height:2}
.quran-surah-info h4{margin:0 0 6px;color:#80512f;font-size:16px}
.quran-surah-info p{margin:6px 0;color:#554b3e;font-size:13px}
.quran-surah-info .quran-virtue-source{font-size:11px;color:#786b58;border-top:1px solid #e8dcc9;margin-top:9px;padding-top:8px}
.quran-ayah.quran-ayah-highlight{outline:3px solid #c99a45;background:#fff8e6;transition:background .3s}
"""
MARKUP = """
<div class="quran-search-box" id="quranSearchPanel">
 <label for="quranSurahSearch">جست‌وجوی نام سوره</label>
 <input id="quranSurahSearch" type="search" autocomplete="off" placeholder="مثلاً یس، الرحمن، بقره…">
 <div id="quranSurahSearchResults" class="quran-search-results" aria-live="polite"></div>
 <label for="quranAyahSearch" style="margin-top:12px">جست‌وجو در متن آیات و ترجمه</label>
 <input id="quranAyahSearch" type="search" autocomplete="off" placeholder="عبارت عربی یا فارسی را بنویس…">
 <button class="btn secondary" type="button" style="width:100%;margin-top:8px" onclick="yadakQuranSearchVerses()">جست‌وجو در آیات قرآن</button>
 <div id="quranAyahSearchResults" class="quran-search-results" aria-live="polite"></div>
</div>
"""
JS = r"""
const YADAK_SURAH_INFO = {
1:{intro:"سوره حمد با ستایش خداوند، بیان رحمت و مالکیت روز جزا آغاز می‌شود و بنیادهای بندگی، یاری‌خواستن و درخواست هدایت را در بر دارد.",virtue:"در صحیح بخاری، سوره حمد به‌عنوان بزرگ‌ترین سوره قرآن معرفی شده است.",source:"منبع: صحیح بخاری، کتاب التفسیر، باب ما جاء في فاتحة الكتاب؛ حدیث ابوسعید بن معلّی."},
2:{intro:"سوره بقره درباره ایمان، هدایت، جامعه مؤمنان، عبادت، خانواده، معاملات و مسئولیت‌های اخلاقی سخن می‌گوید.",virtue:"در صحیح مسلم آمده است که خواندن سوره بقره در خانه، سبب دورشدن شیطان می‌شود. همچنین دو آیه پایانی آن برای شب فضیلتی ویژه دارند.",source:"منبع: صحیح مسلم، کتاب صلاة المسافرین، باب فضل قراءة القرآن وسورة البقرة؛ صحیح بخاری و صحیح مسلم درباره دو آیه پایانی."},
3:{intro:"سوره آل‌عمران بر توحید، پایداری در ایمان، گفت‌وگو با اهل کتاب و درس‌های نبرد اُحد تأکید دارد.",virtue:"در صحیح مسلم، سوره‌های بقره و آل‌عمران به‌عنوان دو سوره نورانی یاد شده‌اند که در قیامت برای همراهان خود شفاعت می‌کنند.",source:"منبع: صحیح مسلم، کتاب صلاة المسافرین، باب فضل قراءة القرآن وسورة البقرة."},
18:{intro:"سوره کهف با چهار روایت و داستان مهم، درباره ایمان، آزمایش‌های زندگی، فروتنی در دانش و قدرت و عدالت الهی یادآوری می‌کند.",virtue:"در صحیح مسلم، حفظ ده آیه نخست سوره کهف، سبب مصونیت از فتنه دجّال دانسته شده است.",source:"منبع: صحیح مسلم، کتاب صلاة المسافرین، باب فضل سورة الكهف وآية الكرسي."},
67:{intro:"سوره ملک انسان را به اندیشه در آفرینش، آزمون زندگی، نشانه‌های قدرت خداوند و مسئولیت انسان فرامی‌خواند.",virtue:"در روایتی در سنن ترمذی، سوره‌ای سی‌آیه‌ای که درباره صاحبش شفاعت می‌کند، معرفی شده و آن سوره ملک است؛ این روایت نزد شماری از محدثان حسن ارزیابی شده است.",source:"منبع: جامع ترمذی، ابواب فضائل القرآن، روایت سوره تبارک الذي بيده الملك."},
112:{intro:"سوره اخلاص خالص‌ترین بیان توحید است: یگانگی خداوند، بی‌نیازی مطلق و نفی هرگونه همتا و همانندی.",virtue:"در صحیح بخاری و صحیح مسلم آمده است که سوره اخلاص از نظر پاداش، برابر با یک‌سوم قرآن است.",source:"منبع: صحیح بخاری، کتاب فضائل القرآن؛ صحیح مسلم، کتاب صلاة المسافرین."},
113:{intro:"سوره فلق پناه‌بردن به پروردگار سپیده‌دم از شر آفریده‌ها، تاریکی و حسادت را آموزش می‌دهد.",virtue:"سوره‌های فلق و ناس از مهم‌ترین سوره‌های پناه‌جویی‌اند و در روایات صحیح، پیامبر به خواندن آن‌ها برای حفاظت سفارش کرده است.",source:"منبع: صحیح بخاری، کتاب فضائل القرآن؛ سنن ابی‌داود و نسائی، روایات معوذتین."},
114:{intro:"سوره ناس با آموزش پناه‌بردن به پروردگار، فرمانروا و معبود مردم، از وسوسه پنهان و آشکار هشدار می‌دهد.",virtue:"همراه سوره فلق، از سوره‌های پناه‌جویی است که در روایات صحیح بر خواندن آن‌ها تأکید شده است.",source:"منبع: صحیح بخاری، کتاب فضائل القرآن؛ سنن ابی‌داود و نسائی، روایات معوذتین."}
};
function yadakQuranNormalize(s){return String(s||'').toLocaleLowerCase('fa').normalize('NFKD').replace(/[\u064B-\u065F\u0670\u0640]/g,'').replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ی').replace(/ي/g,'ی').replace(/ك/g,'ک').replace(/ۀ/g,'ه').replace(/ة/g,'ه').replace(/\s+/g,' ').trim()}
function yadakQuranSurahSearchInit(){
 const input=document.getElementById('quranSurahSearch'),out=document.getElementById('quranSurahSearchResults');if(!input||!out)return;
 input.addEventListener('input',()=>{const q=yadakQuranNormalize(input.value);if(!q){out.innerHTML='';return;}const hits=YADAK_QURAN_NAMES.map((name,i)=>({id:i+1,name})).filter(x=>yadakQuranNormalize(x.name).includes(q));out.innerHTML=hits.length?hits.slice(0,12).map(x=>'<button class="quran-search-result" type="button" onclick="yadakQuranChooseSurah('+x.id+')">'+faNum(x.id)+' · سوره '+escapeHtml(x.name)+'</button>').join(''):'<div class="quran-search-empty">سوره‌ای با این نام پیدا نشد.</div>';});
}
function yadakQuranChooseSurah(id){const sel=document.getElementById('quranSurahSelect');if(sel)sel.value=String(id);const q=document.getElementById('quranSurahSearch');if(q)q.value='';const out=document.getElementById('quranSurahSearchResults');if(out)out.innerHTML='';yadakQuranOpenSelected();}
function yadakQuranRenderSurahInfo(id){const box=document.getElementById('quranSurahInfo');if(!box)return;const x=YADAK_SURAH_INFO[id];box.innerHTML=x?'<h4>معرفی و فضیلت سوره '+escapeHtml(YADAK_QURAN_NAMES[id-1]||'')+'</h4><p>'+escapeHtml(x.intro)+'</p><p><strong>فضیلت نقل‌شده:</strong> '+escapeHtml(x.virtue)+'</p><div class="quran-virtue-source">'+escapeHtml(x.source)+'</div>':'<h4>معرفی و فضیلت سوره '+escapeHtml(YADAK_QURAN_NAMES[id-1]||'')+'</h4><p>برای این سوره هنوز روایتِ فضیلتِ اختصاصی با منبع قابل اتکا در این نسخه ثبت نشده است. این به معنای نداشتن فضیلت نیست؛ از نسبت‌دادن روایت‌های تأییدنشده خودداری می‌کنیم.</p><p>برای آشنایی با محتوای سوره، متن عربی و ترجمه آیات را مطالعه کن.</p>';}
const yadakQuranRenderOriginal=window.yadakQuranRender;
window.yadakQuranRender=function(item){yadakQuranRenderOriginal(item);yadakQuranRenderSurahInfo(item.id);};
async function yadakQuranSearchVerses(){
 const input=document.getElementById('quranAyahSearch'),out=document.getElementById('quranAyahSearchResults');if(!input||!out)return;
 const query=yadakQuranNormalize(input.value);if(query.length<2){out.innerHTML='<div class="quran-search-empty">برای جست‌وجو دست‌کم دو حرف وارد کن.</div>';return;}
 out.innerHTML='<div class="quran-search-empty">در حال جست‌وجو در سوره‌های ذخیره‌شده…</div>';
 let rows=[];try{const db=await yadakQuranDb();rows=await new Promise((resolve,reject)=>{const r=db.transaction('surahs','readonly').objectStore('surahs').getAll();r.onsuccess=()=>resolve(r.result||[]);r.onerror=()=>reject(r.error);});}catch(e){}
 const search=()=>{const found=[];for(const surah of rows){for(const v of (surah.verses||[])){if(yadakQuranNormalize(v.arabic_text).includes(query)||yadakQuranNormalize(v.translation).includes(query)){found.push({id:surah.id,aya:Number(v.aya)||0,fa:v.translation||''});if(found.length>=60)return found;}}}return found;};
 if(navigator.onLine){const missing=[];for(let id=1;id<=114;id++)if(!rows.some(x=>x.id===id&&x.verses?.length))missing.push(id);for(let i=0;i<missing.length;i+=3){out.innerHTML='<div class="quran-search-empty">در حال آماده‌سازی جست‌وجوی کامل قرآن: '+faNum(Math.min(i+3,missing.length))+' از '+faNum(missing.length)+' سوره باقی‌مانده…</div>';const batch=missing.slice(i,i+3);const loaded=await Promise.all(batch.map(async id=>{try{const r=await fetch('https://quranenc.com/api/v1/translation/sura/persian_ih/'+id);if(!r.ok)return null;const d=await r.json(),verses=Array.isArray(d)?d:(d.result||[]);if(!verses.length)return null;const item={id,verses,source:'QuranEnc.com',translation:'Persian Translation - Rowwad Translation Center',cachedAt:Date.now()};await yadakQuranCachePut(item);return item;}catch(e){return null;}}));loaded.filter(Boolean).forEach(item=>rows.push(item));}}
 const found=search();
 out.innerHTML=found.length?found.map(x=>'<button class="quran-search-result" type="button" onclick="yadakQuranOpenSearchHit('+x.id+','+x.aya+')"><strong>سوره '+escapeHtml(YADAK_QURAN_NAMES[x.id-1]||'')+' · آیه '+faNum(x.aya)+'</strong><small>'+escapeHtml(x.fa.slice(0,180))+'</small></button>').join(''):'<div class="quran-search-empty">نتیجه‌ای پیدا نشد. اگر اینترنت نداری، فقط سوره‌های ذخیره‌شده قابل جست‌وجو هستند.</div>';
}
async function yadakQuranOpenSearchHit(id,aya){const sel=document.getElementById('quranSurahSelect');if(sel)sel.value=String(id);await yadakQuranOpenSelected();const target=[...document.querySelectorAll('.quran-ayah')].find(el=>{const n=el.querySelector('.quran-ayah-no');return n&&yadakQuranNormalize(n.textContent)===yadakQuranNormalize(faNum(aya));});if(target){target.classList.add('quran-ayah-highlight');target.scrollIntoView({behavior:'smooth',block:'center'});setTimeout(()=>target.classList.remove('quran-ayah-highlight'),3500);}}
"""
for p in [Path("project/index.html"),Path("project/native-android/app/src/main/assets/index.html")]:
 if not p.exists(): continue
 h=p.read_text(encoding="utf-8")
 if 'id="quranSearchPanel"' not in h:
  anchor='<label for="quranSurahSelect">انتخاب سوره</label>'
  if h.count(anchor)!=1: raise SystemExit("Quran toolbar anchor missing: "+str(p))
  h=h.replace(anchor,MARKUP+"\n"+anchor,1)
 if 'id="quranSurahInfo"' not in h:
  anchor='<div id="quranContent" class="quran-content">'
  if h.count(anchor)!=1: raise SystemExit("Quran content anchor missing: "+str(p))
  h=h.replace(anchor,'<div id="quranSurahInfo" class="quran-surah-info" aria-live="polite"><h4>معرفی و فضیلت سوره</h4><p>پس از انتخاب سوره، اطلاعات آن نمایش داده می‌شود.</p></div>\n   '+anchor,1)
 if "ZEJ_QURAN_SEARCH_V1" not in h:
  if "</style>" not in h: raise SystemExit("Style closing tag missing: "+str(p))
  h=h.replace("</style>",CSS+"\n</style>",1)
  anchor="yadakQuranInit();"
  if h.count(anchor)!=1: raise SystemExit("Quran init call missing or ambiguous: "+str(p))
  h=h.replace(anchor,JS+"\n/* ZEJ_QURAN_SEARCH_V1 */\nyadakQuranInit();\nyadakQuranSurahSearchInit();",1)
 p.write_text(h,encoding="utf-8")
 print("ZEJ_QURAN_SEARCH_PATCH_APPLIED",p)
