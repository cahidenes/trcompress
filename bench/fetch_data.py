"""Fetch evaluation corpora from public Wikimedia APIs.

Produces UTF-8 text files in data/:
  wiki_tr.txt      random Turkish Wikipedia articles (likely in model training data)
  wiki_tr_new.txt  Turkish Wikipedia articles created in the last ~30 days (post model cutoff)
  wiki_en.txt      English counterparts of the wiki_tr articles (topic-matched control)
  lit_tr.txt       public-domain Turkish literature from tr.wikisource
  talk_tr.txt      Turkish Wikipedia talk pages (informal / discussion register)

Usage: python bench/fetch_data.py [--target-kb 300]
"""

import argparse
import json
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = "trcompress-research/0.1 (academic text compression study)"
MIN_INTERVAL = 1.0  # seconds between API calls (be polite to Wikimedia)
_last = 0.0
DATA = Path(__file__).resolve().parent.parent / "data"


def api(host: str, **params) -> dict:
    params = {"format": "json", "formatversion": "2", **params}
    url = f"https://{host}/w/api.php?" + urllib.parse.urlencode(params)
    global _last
    for attempt in range(8):
        wait = _last + MIN_INTERVAL - time.time()
        if wait > 0:
            time.sleep(wait)
        _last = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if attempt == 7 or e.code not in (429, 500, 502, 503, 504):
                raise
            retry = e.headers.get("Retry-After")
            time.sleep(int(retry) if retry and retry.isdigit() else 15 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError):
            if attempt == 7:
                raise
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("unreachable")


def clean(text: str) -> str:
    text = text.replace("\r\n", "\n")
    # drop empty section headings left by explaintext (e.g. "== Kaynakça ==" with nothing after)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract(host: str, title: str) -> str:
    d = api(host, action="query", prop="extracts", explaintext=1, titles=title, redirects=1)
    pages = d["query"]["pages"]
    return clean(pages[0].get("extract", "")) if pages else ""


def wikitext(host: str, title: str) -> str:
    d = api(host, action="query", prop="revisions", rvprop="content", rvslots="main", titles=title)
    pages = d["query"]["pages"]
    try:
        return pages[0]["revisions"][0]["slots"]["main"]["content"]
    except (KeyError, IndexError):
        return ""


def strip_wikitext(s: str) -> str:
    """Very light wikitext -> plain text, good enough for talk pages / wikisource."""
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<ref[^>]*?/>|<ref.*?</ref>", "", s, flags=re.S)
    for _ in range(3):
        s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"\[https?://\S+ ([^\]]*)\]", r"\1", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"'{2,}", "", s)
    s = re.sub(r"^[:*#;]+\s*", "", s, flags=re.M)
    s = re.sub(r"^=+\s*(.*?)\s*=+\s*$", r"\1", s, flags=re.M)
    s = re.sub(r"\[\[(?:Kullanıcı|User)[^\]]*\]\]", "", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def save_meta(meta: dict) -> None:
    (DATA / "sources.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))


def collect(texts, target_bytes: int, out: Path) -> list[str]:
    buf, size, titles = [], 0, []
    for title, t in texts:
        if len(t) < 1500:
            continue
        buf.append(t)
        titles.append(title)
        size += len(t.encode()) + 2
        print(f"  {out.name}: {size // 1024} KB  ({title[:50]})", flush=True)
        if size >= target_bytes:
            break
    out.write_text("\n\n".join(buf) + "\n", encoding="utf-8")
    return titles


def random_titles(host: str, ns: int = 0):
    while True:
        d = api(host, action="query", list="random", rnnamespace=ns, rnlimit=50)
        for p in d["query"]["random"]:
            yield p["title"]


def gen_wiki_tr(rng):
    for title in random_titles("tr.wikipedia.org"):
        yield title, extract("tr.wikipedia.org", title)


def gen_wiki_tr_new():
    cont = {}
    seen = set()
    while True:
        d = api("tr.wikipedia.org", action="query", list="recentchanges", rctype="new",
                rcnamespace=0, rcshow="!redirect|!bot", rclimit=500, rcprop="title|sizes", **cont)
        for rc in sorted(d["query"]["recentchanges"], key=lambda r: -r.get("newlen", 0)):
            if rc["title"] in seen or rc.get("newlen", 0) < 4000:
                continue
            seen.add(rc["title"])
            yield rc["title"], extract("tr.wikipedia.org", rc["title"])
        if "continue" not in d:
            return
        cont = d["continue"]


def gen_lit_tr():
    # public-domain authors (died before 1956) with works on tr.wikisource
    authors = ["Ömer Seyfettin", "Hüseyin Rahmi Gürpınar", "Ahmet Mithat Efendi",
               "Namık Kemal", "Refik Halit Karay", "Mehmet Rauf", "Halit Ziya Uşaklıgil"]
    for a in authors:
        d = api("tr.wikisource.org", action="query", list="search", srsearch=a, srlimit=50, srnamespace=0)
        for hit in d["query"]["search"]:
            t = strip_wikitext(wikitext("tr.wikisource.org", hit["title"]))
            yield hit["title"], t


def gen_talk_tr():
    for title in random_titles("tr.wikipedia.org", ns=1):
        yield title, strip_wikitext(wikitext("tr.wikipedia.org", title))


def gen_wiki_en(tr_titles):
    for title in tr_titles:
        d = api("tr.wikipedia.org", action="query", prop="langlinks", lllang="en", titles=title)
        ll = d["query"]["pages"][0].get("langlinks")
        if ll:
            yield ll[0]["title"], extract("en.wikipedia.org", ll[0]["title"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target-kb", type=int, default=300)
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    DATA.mkdir(exist_ok=True)
    target = args.target_kb * 1024
    rng = random.Random(0)
    want = set(args.only or ["wiki_tr", "wiki_tr_new", "lit_tr", "talk_tr", "wiki_en"])
    meta_path = DATA / "sources.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}

    if "wiki_tr" in want:
        meta["wiki_tr"] = collect(gen_wiki_tr(rng), target, DATA / "wiki_tr.txt")
        save_meta(meta)
    if "wiki_tr_new" in want:
        meta["wiki_tr_new"] = collect(gen_wiki_tr_new(), target, DATA / "wiki_tr_new.txt")
        save_meta(meta)
    if "lit_tr" in want:
        meta["lit_tr"] = collect(gen_lit_tr(), target, DATA / "lit_tr.txt")
        save_meta(meta)
    if "talk_tr" in want:
        meta["talk_tr"] = collect(gen_talk_tr(), target // 2, DATA / "talk_tr.txt")
        save_meta(meta)
    if "wiki_en" in want:
        # many TR articles have no EN page; walk more TR titles until we have enough EN text
        meta["wiki_en"] = collect(gen_wiki_en(meta.get("wiki_tr", []) + [t for t, _ in gen_wiki_tr_titles_only()]),
                                  target, DATA / "wiki_en.txt")
    meta["fetched"] = time.strftime("%Y-%m-%d")
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1))


def gen_wiki_tr_titles_only(n=3000):
    it = random_titles("tr.wikipedia.org")
    for _ in range(n):
        yield next(it), None


if __name__ == "__main__":
    main()
