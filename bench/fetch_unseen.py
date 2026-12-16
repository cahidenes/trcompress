"""Corpora that no model in bench/registry.py can have been trained on.

Rule: a text only counts if it was first published after CUTOFF, the last time the weights of ANY
benchmarked model were uploaded to Hugging Face (Bilge-9B, 2026-12-11 07:30 UTC; the next latest are
EuroLLM1.5-9B 2026-11-15 and LFM3-1.7B 2026-10-27). Weights cannot contain text written later.

  wiki_tr_dec  Turkish Wikipedia articles created after the cutoff            CC BY-SA
  wiki_en_dec  English Wikipedia articles created after the cutoff (control)  CC BY-SA
  talk_tr_dec  comments added to tr.wikipedia discussion pages (diffs only)   CC BY-SA
  parl_tr_dec  Grand National Assembly plenary minutes (speech)               public record
  law_tr_dec   Resmi Gazete: regulations, decisions                           public record
  news_tr_dec  bianet news and columns          (c) bianet: local use only, NOT in git
  mfa_tr / mfa_en  the same Foreign Ministry press releases in both languages (parallel pair).
               Too few per week, so these use MFA_SINCE: after every upload except Bilge-9B's.

Every document's URL, publication time and character span goes to data/unseen_docs.jsonl.

Usage: python bench/fetch_unseen.py [--only wiki_tr_dec ...] [--target-kb 300]
"""

import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from difflib import SequenceMatcher
from email.utils import parsedate_to_datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bench.fetch_data as wm  # noqa: E402
from bench.fetch_data import DATA, api, extract, strip_wikitext  # noqa: E402

wm.MIN_INTERVAL = 4.0  # faster than this Wikimedia answers 429 with waits of up to a minute
TRT = timezone(timedelta(hours=3))
CUTOFF = datetime(2026, 12, 11, 7, 30, 51, tzinfo=timezone.utc)
MFA_SINCE = datetime(2026, 11, 16, tzinfo=timezone.utc)
UA = "trcompress-research/0.1 (academic text compression study)"
META = DATA / "unseen_docs.jsonl"
MONTHS = {m: i + 1 for i, m in enumerate(
    "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split())}
MONTHS |= {m: i + 1 for i, m in enumerate(
    "January February March April May June July August September October November December".split())}


def get(url: str, enc: str | None = None, pause: float = 1.5) -> str:
    for attempt in range(5):
        time.sleep(pause)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = r.read()
                break
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt == 4 or (isinstance(e, urllib.error.HTTPError) and e.code in (403, 404)):
                raise
            time.sleep(10 * (attempt + 1))
    if enc is None:
        m = re.search(rb"charset=[\"']?([\w-]+)", raw[:3000])
        enc = m.group(1).decode() if m else "utf-8"
    return raw.decode(enc, "replace")


def html_paras(h: str, tags: str = "p|h1|h2|h3|li") -> list[str]:
    """Text of block elements, one string per paragraph, whitespace normalized."""
    h = re.sub(r"(?is)<(script|style|head|figure|iframe).*?</\1>|<!--.*?-->", "", h)
    out = []
    for m in re.finditer(rf"(?is)<({tags})\b[^>]*>(.*?)</\1>", h):
        t = html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"(?i)<br\s*/?>", " ", m.group(2))))
        t = re.sub(r"[\s ​]+", " ", t).strip()
        if t:
            out.append(t)
    return out


def parse_ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


# --- sources: each yields (title, url, published, text) ------------------------------------------

def gen_wiki(lang: str):
    host, cont, seen = f"{lang}.wikipedia.org", {}, set()
    while True:
        d = api(host, action="query", list="recentchanges", rctype="new", rcnamespace=0,
                rcshow="!redirect|!bot", rclimit=500, rcprop="title|sizes|timestamp",
                rcend=CUTOFF.strftime("%Y-%m-%dT%H:%M:%SZ"), **cont)
        for rc in d["query"]["recentchanges"]:
            if rc["title"] in seen or rc["newlen"] < 4000 or parse_ts(rc["timestamp"]) <= CUTOFF:
                continue
            seen.add(rc["title"])  # a "new" log entry is the page's first revision
            yield (rc["title"], f"https://{host}/wiki/" + urllib.parse.quote(rc["title"].replace(" ", "_")),
                   rc["timestamp"], extract(host, rc["title"]))
        if "continue" not in d:
            return
        cont = d["continue"]


STAMP = re.compile(r"\d{1,2}[.:]\d{2}, \d{1,2} \w+ 20\d\d \(UTC\)")
STAMP_DATE = re.compile(r"\d{1,2}[.:]\d{2}, (\d{1,2}) (\w+) (20\d\d) \(UTC\)")
USER = re.compile(r"\[\[:?(?:Kullanıcı|User|Özel:Katkılar|Special:Contributions)", re.I)


def drop_signature(ln: str) -> str:
    """Cut "-- [[Kullanıcı:X|X]] ([[Kullanıcı mesaj:X|mesaj]]) 12.34, 5 Aralık 2026 (UTC)" off a line."""
    m = STAMP.search(ln)
    if not m:
        return ln
    start = max(0, m.start() - 400)
    u = USER.search(ln, start, m.start())
    ln = ln[: u.start() if u else m.start()]
    return re.sub(r"(?:<[^<>]*>|[\s'\u2013\u2014-])+$", "", ln)


def gen_talk():
    host, cont, pages = "tr.wikipedia.org", {}, {}
    while True:
        d = api(host, action="query", list="recentchanges", rcnamespace="1|3|4|5", rctype="new|edit",
                rcshow="!bot", rclimit=500, rcprop="title|ids|timestamp",
                rcend=CUTOFF.strftime("%Y-%m-%dT%H:%M:%SZ"), **cont)
        for rc in d["query"]["recentchanges"]:
            p = pages.setdefault(rc["title"], {"new": rc["revid"], "ts": rc["timestamp"]})
            p["old"], p["first"] = rc["old_revid"], rc["timestamp"]
        if "continue" not in d:
            break
        cont = d["continue"]
    # both revisions of every page, 50 per request; the diff is done here, not by the API
    revs = sorted({r for p in pages.values() for r in (p["old"], p["new"]) if r})
    content = {}
    for i in range(0, len(revs), 50):
        q = api(host, action="query", prop="revisions", rvprop="ids|content", rvslots="main",
                revids="|".join(map(str, revs[i:i + 50])))
        for page in q["query"].get("pages", []):
            for r in page.get("revisions", []):
                content[r["revid"]] = r["slots"]["main"].get("content", "")
    seen = set()
    for title, p in pages.items():
        if "Deneme tahtası" in title or p["new"] not in content or (p["old"] and p["old"] not in content):
            continue
        before = content.get(p["old"], "").split("\n")
        after = content[p["new"]].split("\n")
        # inserted lines only: a changed line is an edit of old text, not a new comment
        raw = [ln for op, _, _, j1, j2 in SequenceMatcher(None, before, after, autojunk=False).get_opcodes()
               if op == "insert" for ln in after[j1:j2]]
        # archiving or restoring a page inserts old comments: skip pages where any signature is old
        stamps = [m for ln in raw for m in STAMP_DATE.findall(ln)]
        if any(datetime(int(y), MONTHS.get(mo, 1), int(d), tzinfo=timezone.utc).date() < CUTOFF.date()
               for d, mo, y in stamps):
            print(f"  skipped {title}: contains older comments", flush=True)
            continue
        lines = []
        for ln in strip_wikitext("\n".join(map(drop_signature, raw))).split("\n"):
            ln = re.sub(r"\s+", " ", ln).strip()
            # boilerplate (welcome / warning templates) repeats across pages: keep the first only
            if len(ln) < 40 or ln in seen or re.search(r"[{}|]{2}|\(UTC\)", ln):
                continue
            seen.add(ln)
            lines.append(ln)
        if lines:
            yield (title, f"https://{host}/w/index.php?diff={p['new']}&oldid={p['old']}",
                   p["first"], "\n".join(lines))


def gen_parl(per_session_kb: int = 100):
    base = "https://www.tbmm.gov.tr"
    idx = get(f"{base}/Tutanaklar/DoneminTutanakMetinleri?Donem=28&YasamaYili=5")
    text = re.sub(r"\s+", " ", html.unescape(idx))
    for m in re.finditer(r"(\d+) ?\. ?Birleşim(.*?)(?=\d+ ?\. ?Birleşim|$)", text):
        dm = re.search(r"(\d{1,2}) (\w+) (20\d\d)", re.sub(r"<[^>]+>", " ", m.group(2)))
        ids = re.findall(r"/Tutanaklar/Tutanak\?Id=([\w-]+)", m.group(2))
        if not dm or not ids:
            continue
        day = datetime(int(dm.group(3)), MONTHS[dm.group(2)], int(dm.group(1)), tzinfo=TRT)
        if day <= CUTOFF:
            return
        page = get(f"{base}/Tutanaklar/Tutanak?Id={ids[0]}")
        src = re.findall(r'https://cdn\.tbmm\.gov\.tr/[^"\']+\.html?', page)
        if not src:
            print(f"  !! session {m.group(1)}: no HTML transcript", flush=True)
            continue
        paras, size = [], 0
        for p in html_paras(get(src[0]), "p"):
            paras.append(p)
            size += len(p.encode()) + 1
            if size > per_session_kb * 1024:
                break
        yield f"TBMM 28/5 Birleşim {m.group(1)}", src[0], day.isoformat(), "\n".join(paras)


def gen_law():
    day = datetime.now(TRT).replace(hour=0, minute=0, second=0, microsecond=0)
    while day > CUTOFF:
        base = f"https://www.resmigazete.gov.tr/eskiler/{day:%Y/%m}/"
        try:
            idx = get(f"{base}{day:%Y%m%d}.htm")
        except urllib.error.HTTPError:
            idx = ""
        for f in sorted(set(re.findall(rf"{day:%Y%m%d}-\d+(?:-\d+)?\.htm", idx)),
                        key=lambda s: [int(x) for x in re.findall(r"\d+", s)]):
            try:
                t = "\n".join(html_paras(get(base + f), "p"))
            except urllib.error.HTTPError:
                continue
            yield f, base + f, day.isoformat(), t
        day -= timedelta(days=1)


def gen_news():
    urls = {}
    for s in ("haberler", "yazilar"):
        x = get(f"https://bianet.org/sitemap/{s}")
        for u in re.findall(r"(?s)<url>(.*?)</url>", x):
            loc = re.search(r"<loc>(.*?)</loc>", u).group(1)
            lang = re.search(r"<news:language>(.*?)<", u)
            ts = re.search(r"<news:publication_date>(.*?)<", u)
            if lang and lang.group(1) == "tr" and ts and parse_ts(ts.group(1)) > CUTOFF:
                urls[html.unescape(loc)] = ts.group(1)
    for u, ts in urls.items():
        h = get(u)
        title = re.search(r"(?is)<h1 class=.?headline.*?>(.*?)</h1>", h)
        body = re.search(r"(?is)<div class=content id.*?>(.*?)<div class=(?:tags-wrapper|extra-part)", h)
        if not title or not body:
            continue
        # minified HTML without </p>: split on block tags
        b = re.sub(r"(?is)<(script|style|figure|iframe|blockquote)\b.*?</\1>", "", body.group(1))
        ps = [title.group(1)] + re.split(r"(?i)</?(?:p|div|h[1-6]|li|ul|ol|br)\b[^>]*>", b)
        ps = [re.sub(r"[\s\u00a0\u200b]+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip() for x in ps]
        yield u.rsplit("/", 1)[1], u, ts, "\n".join(dict.fromkeys(x for x in ps if x and not re.match(r"(\[\d+\]\s*)?https?://\S+$", x)))


MFA_FEEDS = {"tr": ("3fc6582e-a37b-40d1-847a-6914dc12fb60", "978045a8-225a-487d-8fd8-8d371874e8ec"),
             "en": ("ad9093da-8e71-4678-a1b6-05f297baadc4", "7342a8d1-3117-42aa-8ddd-01adb5653889")}
_mfa: list[dict] = []


def mfa_pairs() -> list[dict]:
    """Press releases published in both languages (same URL slug), newest first."""
    if _mfa:
        return _mfa
    dates: dict[str, dict[str, datetime]] = {}
    for lang, feeds in MFA_FEEDS.items():
        for f in feeds:
            for it in re.findall(r"(?s)<item>(.*?)</item>", get(f"https://www.mfa.gov.tr/{lang}.rss.mfa?{f}")):
                link = html.unescape(re.search(r"<link>(.*?)</link>", it).group(1))
                ts = parsedate_to_datetime(re.search(r"<pubDate>(.*?)<", it).group(1))
                slug = re.sub(r"\.(tr|en)\.mfa$", "", link.rsplit("/", 1)[1])
                dates.setdefault(slug, {})[lang] = ts
    for slug, d in dates.items():
        if len(d) < 2 or min(d.values()) <= MFA_SINCE:
            continue
        doc = {"slug": slug, "published": max(d.values()).isoformat()}
        for lang in ("tr", "en"):
            h = get(f"https://www.mfa.gov.tr/{slug}.{lang}.mfa")
            t = re.search(r'(?s)<span class="lead">(.*?)</span>', h)
            b = re.search(r'(?s)<span class="mfa-content-text">(.*?)</span>\s*</div>', h)
            if not t or not b:
                break
            # paragraphs are often unclosed <p>, so split on the tags instead of matching them
            parts = [t.group(1)] + re.split(r"(?i)</?p\b[^>]*>|<br\s*/?>|</?div[^>]*>", b.group(1))
            parts = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"##.*?##", "", x)))).strip()
                     for x in parts]
            doc[lang] = "\n".join(x for x in parts if x)
        if "tr" in doc and "en" in doc and 0.5 < len(doc["tr"]) / max(len(doc["en"]), 1) < 2:
            _mfa.append(doc)
    return _mfa


def gen_mfa(lang: str):
    for d in mfa_pairs():
        yield d["slug"], f"https://www.mfa.gov.tr/{d['slug']}.{lang}.mfa", d["published"], d[lang]


SOURCES = {"wiki_tr_dec": lambda: gen_wiki("tr"), "wiki_en_dec": lambda: gen_wiki("en"),
           "talk_tr_dec": gen_talk, "parl_tr_dec": gen_parl, "law_tr_dec": gen_law, "news_tr_dec": gen_news,
           "mfa_tr": lambda: gen_mfa("tr"), "mfa_en": lambda: gen_mfa("en")}
MIN_CHARS = {"talk_tr_dec": 80, "news_tr_dec": 600, "law_tr_dec": 600, "mfa_tr": 0, "mfa_en": 0}


def collect(name: str, target: int) -> None:
    docs, buf, pos, size = [], [], 0, 0
    for title, url, ts, text in SOURCES[name]():
        text = text.strip()
        if len(text) < MIN_CHARS.get(name, 1500) or "�" in text:
            continue
        docs.append({"dataset": name, "title": title, "url": url, "published": ts,
                     "start": pos, "end": pos + len(text)})
        buf.append(text)
        pos += len(text) + 2
        size += len(text.encode()) + 2
        if size >= target:
            break
    (DATA / f"{name}.txt").write_text("\n\n".join(buf) + "\n", encoding="utf-8")
    old = [json.loads(x) for x in META.read_text().splitlines()] if META.exists() else []
    META.write_text("".join(json.dumps(d, ensure_ascii=False) + "\n"
                            for d in [o for o in old if o["dataset"] != name] + docs))
    span = f"{min(d['published'] for d in docs)} .. {max(d['published'] for d in docs)}" if docs else "-"
    print(f"{name}: {size / 1024:.0f} KB, {len(docs)} documents, {span}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=list(SOURCES))
    ap.add_argument("--target-kb", type=int, default=300)
    a = ap.parse_args()
    for name in a.only:
        collect(name, a.target_kb * 1024)


if __name__ == "__main__":
    main()
