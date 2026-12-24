from pathlib import Path
import re

p = Path("project/native-android/app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

arabic = [
"الفاتحة","البقرة","آل عمران","النساء","المائدة","الأنعام","الأعراف","الأنفال","التوبة","يونس","هود","يوسف","الرعد","إبراهيم","الحجر","النحل","الإسراء","الكهف","مريم","طه","الأنبياء","الحج","المؤمنون","النور","الفرقان","الشعراء","النمل","القصص","العنكبوت","الروم","لقمان","السجدة","الأحزاب","سبأ","فاطر","يس","الصافات","ص","الزمر","غافر","فصلت","الشورى","الزخرف","الدخان","الجاثية","الأحقاف","محمد","الفتح","الحجرات","ق","الذاريات","الطور","النجم","القمر","الرحمن","الواقعة","الحديد","المجادلة","الحشر","الممتحنة","الصف","الجمعة","المنافقون","التغابن","الطلاق","التحريم","الملك","القلم","الحاقة","المعارج","نوح","الجن","المزمل","المدثر","القيامة","الإنسان","المرسلات","النبأ","النازعات","عبس","التكوير","الانفطار","المطففين","الانشقاق","البروج","الطارق","الأعلى","الغاشية","الفجر","البلد","الشمس","الليل","الضحى","الشرح","التين","العلق","القدر","البينة","الزلزلة","العاديات","القارعة","التكاثر","العصر","الهمزة","الفيل","قريش","الماعون","الكوثر","الكافرون","النصر","المسد","الإخلاص","الفلق","الناس"
]
assert len(arabic) == 114

marker = "const YADAK_QURAN_DB="
if "const YADAK_QURAN_ARABIC_NAMES" not in s:
    at = s.find(marker)
    if at < 0:
        raise SystemExit("Quran database insertion point not found")
    declaration = "const YADAK_QURAN_ARABIC_NAMES=" + repr(arabic).replace("'", '"') + ";\\n"
    s = s[:at] + declaration + s[at:]

pattern = r"function yadakQuranSurahSearchInit\\(\\)\\{[\\s\\S]*?\\n\\}"
replacement = """function yadakQuranSurahSearchInit(){
 const input=document.getElementById('quranSurahSearch'),out=document.getElementById('quranSurahSearchResults');if(!input||!out)return;
 const entries=YADAK_QURAN_NAMES.map((name,i)=>({id:i+1,name,arabic:YADAK_QURAN_ARABIC_NAMES[i]||name}));
 input.addEventListener('input',()=>{
  const q=yadakQuranNormalize(input.value);
  if(!q){out.innerHTML='';return;}
  const hits=entries.filter(x=>yadakQuranNormalize(x.name).includes(q)||yadakQuranNormalize(x.arabic).includes(q));
  out.innerHTML=hits.length?hits.slice(0,12).map(x=>'<button class="quran-search-result" type="button" onclick="yadakQuranChooseSurah('+x.id+')">'+faNum(x.id)+' · سوره '+escapeHtml(x.name)+(x.arabic!==x.name?' <span dir="rtl">('+escapeHtml(x.arabic)+')</span>':'')+'</button>').join(''):'<div class="quran-search-empty">سوره‌ای با این نام پیدا نشد.</div>';
 });
}"""
s2, n = re.subn(pattern, replacement, s, count=1)
if n != 1:
    raise SystemExit("Could not locate the existing surah search function exactly once")
s = s2
assert "YADAK_QURAN_ARABIC_NAMES" in s
assert "yadakQuranNormalize(x.arabic).includes(q)" in s
p.write_text(s, encoding="utf-8")
print("ZEJ_QURAN_PERSIAN_AND_ARABIC_SURAH_SEARCH_READY")
