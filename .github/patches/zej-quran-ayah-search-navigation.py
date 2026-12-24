from pathlib import Path
import re

p = Path("project/native-android/app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

old_render = 'function yadakQuranRender(item){const rows=item.verses||[];$("quranContent").innerHTML='
if old_render not in s:
    raise SystemExit("Quran render function insertion point not found")
s = s.replace(
    'rows.map(v=>\'<article class="quran-ayah"><div class="quran-ayah-ar">\'+escapeHtml(v.arabic_text||"")',
    'rows.map(v=>\'<article class="quran-ayah" data-ayah="\'+Number(v.aya||0)+\'"><div class="quran-ayah-ar">\'+escapeHtml(v.arabic_text||"")',
    1
)

start = s.find("async function yadakQuranSearchVerses(){")
end = s.find("\n\n/* ZEJ_QURAN_SEARCH_V1 */", start)
if start < 0 or end < 0:
    raise SystemExit("Ayah search block not found")
replacement = r"""async function yadakQuranSearchVerses(){
 const input=document.getElementById('quranAyahSearch'),out=document.getElementById('quranAyahSearchResults');if(!input||!out)return;
 const query=yadakQuranNormalize(input.value);if(query.length<2){out.innerHTML='<div class="quran-search-empty">برای جست‌وجو دست‌کم دو حرف وارد کن.</div>';return;}
 out.innerHTML='<div class="quran-search-empty">در حال بررسی سوره‌های ذخیره‌شده…</div>';
 let rows=[];
 try{const db=await yadakQuranDb();rows=await new Promise((resolve,reject)=>{const r=db.transaction('surahs','readonly').objectStore('surahs').getAll();r.onsuccess=()=>resolve(r.result||[]);r.onerror=()=>reject(r.error);});}
 catch(e){out.innerHTML='<div class="quran-search-empty">خواندن اطلاعات ذخیره‌شده ممکن نشد. یک‌بار برنامه را ببند و دوباره باز کن.</div>';return;}
 let failed=0,loadedCount=0;
 if(navigator.onLine){
  const missing=[];for(let id=1;id<=114;id++)if(!rows.some(x=>Number(x.id)===id&&x.verses?.length))missing.push(id);
  for(let i=0;i<missing.length;i+=4){
   out.innerHTML='<div class="quran-search-empty">در حال تکمیل جست‌وجوی کل قرآن: '+faNum(Math.min(i+4,missing.length))+' از '+faNum(missing.length)+' سوره…</div>';
   const batch=missing.slice(i,i+4);
   const loaded=await Promise.all(batch.map(async id=>{try{const r=await fetch('https://quranenc.com/api/v1/translation/sura/persian_ih/'+id);if(!r.ok)throw new Error('HTTP '+r.status);const d=await r.json(),verses=Array.isArray(d)?d:(d.result||[]);if(!verses.length)throw new Error('empty');const item={id,verses,source:'QuranEnc.com',translation:'Persian Translation - Rowwad Translation Center',cachedAt:Date.now()};await yadakQuranCachePut(item);return item;}catch(e){failed++;return null;}}));
   loaded.filter(Boolean).forEach(item=>{rows.push(item);loadedCount++;});
  }
 }
 const found=[];for(const surah of rows){for(const v of (surah.verses||[])){if(yadakQuranNormalize(v.arabic_text).includes(query)||yadakQuranNormalize(v.translation).includes(query)){found.push({id:Number(surah.id),aya:Number(v.aya)||0,ar:v.arabic_text||'',fa:v.translation||''});if(found.length>=60)break;}}if(found.length>=60)break;}
 const results=found.map(x=>'<button class="quran-search-result" type="button" onclick="yadakQuranOpenSearchHit('+x.id+','+x.aya+')"><strong>سوره '+escapeHtml(YADAK_QURAN_NAMES[x.id-1]||'')+' · آیه '+faNum(x.aya)+'</strong><small dir="rtl">'+escapeHtml(x.ar.slice(0,130))+'</small><small>'+escapeHtml(x.fa.slice(0,180))+'</small></button>').join('');
 const warning=failed?'<div class="quran-search-empty">توجه: دریافت '+faNum(failed)+' سوره ناموفق بود؛ نتایج فعلی کامل نیستند.</div>':'';
 out.innerHTML=(found.length?results:'<div class="quran-search-empty">نتیجه‌ای در سوره‌های بررسی‌شده پیدا نشد.</div>')+warning;
}
async function yadakQuranOpenSearchHit(id,aya){
 const sel=document.getElementById('quranSurahSelect');if(sel)sel.value=String(id);
 await yadakQuranOpenSelected();
 const target=document.querySelector('.quran-ayah[data-ayah="'+Number(aya)+'"]');
 if(target){target.classList.add('quran-ayah-highlight');target.scrollIntoView({behavior:'smooth',block:'center'});setTimeout(()=>target.classList.remove('quran-ayah-highlight'),3500);}
}"""
s = s[:start] + replacement + s[end:]

assert 'data-ayah="' in s
assert 'quran-ayah[data-ayah="' in s
assert 'نتایج فعلی کامل نیستند' in s
p.write_text(s, encoding="utf-8")
print("ZEJ_QURAN_AYAH_SEARCH_AND_EXACT_NAVIGATION_READY")
