#!/usr/bin/env python3
"""Fetch the complete Persian-Arabic Mafatih and Sahifa collections with source attribution."""
from __future__ import annotations
import concurrent.futures
import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://persianquran.com"
INDEXES = [
    ("/dua/mafatih/", "مفاتیح‌الجنان", "ترجمه استاد حسین انصاریان"),
    ("/dua/sahifa/", "صحیفه سجادیه", "ترجمه استاد حسین انصاریان"),
]
OUT = Path("project/native-android/app/src/main/assets/dua-library.js")
ARABIC = re.compile(r"[\u0600-\u06ff]")
PERSIAN = re.compile(r"[\u067e\u0686\u0698\u06af\u06a9\u06cc]")
HEADERS = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"}

def fetch(url: str) -> str:
    last = None
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=8) as response:
                return response.read().decode("utf-8", "replace")
        except Exception as exc:
            last = exc
            time.sleep(0.5 + attempt)
    raise RuntimeError(f"Could not fetch {url}: {last}")

def clean(value: str) -> str:
    value = unicodedata.normalize("NFC", value or "")
    value = re.sub(r"[\u200b\u200c\u200d\u200e\u200f\u202a-\u202e\ufeff]", "", value)
    value = value.replace("\xa0", " ")
    value = re.sub(r"[ \t\r\f\v]+", " ", value)
    value = re.sub(r"\s*\n\s*", " ", value)
    return value.strip()

def parse_index(path: str):
    from bs4 import BeautifulSoup
    url = urllib.parse.urljoin(BASE, path)
    soup = BeautifulSoup(fetch(url), "html.parser")
    pattern = re.compile(re.escape(path.rstrip("/")) + r"/\d+/?$")
    found = {}
    for a in soup.select("a[href]"):
        href = urllib.parse.urlparse(urllib.parse.urljoin(BASE, a.get("href", ""))).path
        if pattern.fullmatch(href):
            title = clean(a.get_text(" ", strip=True))
            heading = a.find_previous(["h2", "h3", "h4"])
            section = clean(heading.get_text(" ", strip=True)) if heading else ""
            if title:
                found[href.rstrip("/") + "/"] = (title, section)
    return [(u, title, section) for u, (title, section) in found.items()]

def parse_detail(url: str, title_hint: str, subgroup_hint: str, group: str, translator: str):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(fetch(url), "html.parser")
    h1 = soup.find("h1")
    title = clean(h1.get_text(" ", strip=True)) if h1 else title_hint
    if not title or title in {"مفاتیح الجنان", "صحیفه سجادیه"}:
        title = title_hint or title

    pairs = []
    for table in soup.find_all("table"):
        for tr in table.find_all("tr"):
            cells = tr.find_all(["td", "th"], recursive=False)
            if len(cells) < 2:
                continue
            texts = [clean(c.get_text(" ", strip=True)) for c in cells]
            # The source table is explicitly ordered Arabic | Persian translation.
            for j in range(len(texts) - 1):
                ar, fa = texts[j], texts[j + 1]
                if ARABIC.search(ar) and ARABIC.search(fa) and len(ar) > 2 and len(fa) > 2 and ar != fa and ar != "متن عربی" and not fa.startswith("ترجمه استاد"):
                    if not pairs or pairs[-1] != (ar, fa):
                        pairs.append((ar, fa))
                    break

    if not pairs:
        # Some catalog entries are only introductions or section headings, not prayers.
        return None

    # Keep the source's Arabic/Persian paragraph pairing intact. Each reader page
    # contains at most six aligned paragraphs so the text remains comfortable to read.
    pages = []
    for start in range(0, len(pairs), 6):
        chunk = pairs[start:start + 6]
        pages.append({
            "ar": "\n\n".join(x[0] for x in chunk),
            "meaning": "\n\n".join(x[1] for x in chunk),
        })

    canonical = urllib.parse.urljoin(BASE, url)
    return {
        "title": title,
        "group": group,
        "subgroup": (subgroup_hint or "دعاها، زیارت‌ها و اعمال") if group == "مفاتیح‌الجنان" else "دعاهای صحیفه",
        "searchAliases": [title_hint, title.replace("—", " "), group],
        "pages": pages,
        "source": f"{group}؛ متن عربی و ترجمه فارسی {translator}؛ منبع: {canonical} (بازنشر با ذکر منبع طبق اعلام وب‌سایت persianquran.com).",
        "sourceUrl": canonical,
        "translator": translator,
    }

def main():
    all_jobs = []
    counts = {}
    for path, group, translator in INDEXES:
        links = parse_index(path)
        counts[group] = len(links)
        minimum = 500 if group == "مفاتیح‌الجنان" else 54
        if len(links) < minimum:
            raise SystemExit(f"Source index unexpectedly incomplete for {group}: {len(links)} links; expected at least {minimum}")
        all_jobs.extend((url, title, section, group, translator) for url, title, section in links)

    results = []
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        future_map = {
            pool.submit(parse_detail, url, title, section, group, translator): (url, group, title)
            for url, title, section, group, translator in all_jobs
        }
        for future in concurrent.futures.as_completed(future_map):
            url, group, title = future_map[future]
            try:
                parsed = future.result()
                if parsed is not None:
                    results.append(parsed)
            except Exception as exc:
                failures.append((url, group, str(exc)))

    # The source index is ordered by the book. Restore that exact order after parallel fetch.
    order = {url: i for i, (url, *_rest) in enumerate(all_jobs)}
    results.sort(key=lambda item: order.get(item["sourceUrl"].replace(BASE, ""), 10**9))

    by_group = {}
    for item in results:
        by_group[item["group"]] = by_group.get(item["group"], 0) + 1
        if not item["pages"] or any(not p["ar"].strip() or not p["meaning"].strip() for p in item["pages"]):
            failures.append((item["sourceUrl"], item["group"], "empty Arabic or Persian translation"))

    if failures:
        sample = "\\n".join(f"{u} [{g}]: {e}" for u, g, e in failures[:20])
        raise SystemExit(f"{len(failures)} source pages failed parsing; parsed={by_group}; index_links={counts}; refusing a partial book:\\n{sample}")
    if by_group.get("مفاتیح‌الجنان", 0) < 500 or by_group.get("صحیفه سجادیه", 0) != 54:
        raise SystemExit(f"Incomplete parsed library: {by_group}; index links={counts}; failures={len(failures)}")

    # Group ordering: Mafatih first, followed by Sahifa, matching the requested two-tab library.
    results.sort(key=lambda x: (0 if x["group"] == "مفاتیح‌الجنان" else 1,
                                order.get(x["sourceUrl"].replace(BASE, ""), 10**9)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("window.YADAK_DUA_LIBRARY = " + json.dumps(results, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    skipped = {g: counts.get(g, 0) - by_group.get(g, 0) for g in counts}
    print("SOURCE_INDEX_LINKS", json.dumps(counts, ensure_ascii=False))
    print("PARSED_BOOK_COUNTS", json.dumps(by_group, ensure_ascii=False))
    print("NON_PRAYER_OR_NO_ALIGNED_TEXT_PAGES_SKIPPED", json.dumps(skipped, ensure_ascii=False))
    print("TOTAL_ENTRIES", len(results))
    print("ALL_ENTRIES_HAVE_ALIGNED_ARABIC_AND_PERSIAN", True)
    print("SOURCE_ATTRIBUTION_INCLUDED", True)

if __name__ == "__main__":
    main()
