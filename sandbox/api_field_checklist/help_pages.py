"""
help_pages.py - reads Graphisoft's Archicad help pages in English (INT) and Hungarian (HUN) and pairs their labels.

The two language versions of a page have the same structure: the same paragraph classes in the same order and the same
screenshot names. A control label is a paragraph of class FM_BodyTitle, a section heading one of class FM_Heading*.
Pages are cached under help_cache/ (an HTML file per language and page).

    pages(url)   -> {"en": [items], "hu": [items]}   item = {"cls", "text", "img"}   (img = screenshot name before the label)
    pair(url)    -> [(en text, hu text, class)]      aligned by position; [] when the two versions do not line up
"""

import html
import os
import re
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "help_cache")
KEEP = re.compile(r"^FM_(BodyTitle|Heading\d?|Title\d?)$")


def fetch(url):
    """HTML of a help page, cached on disk"""
    os.makedirs(CACHE, exist_ok=True)
    name = re.sub(r"[^A-Za-z0-9]+", "_", url.split("/AC/")[-1])
    path = os.path.join(CACHE, name + ".html")
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace")
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
    return open(path, encoding="utf-8").read()


def clean(fragment):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", fragment))).replace("\xa0", " ").strip()


BOLD = r'<span\b[^>]*font-weight\s*:\s*bold[^>]*>(.*?)</span>'
TOKEN = re.compile(r'<p\b[^>]*class="([^"]+)"[^>]*>(?P<p>.*?)</p>|' + BOLD, re.S)


def parse(page_html):
    """items in document order: section headings / control titles (FM_BodyTitle, FM_Heading*) and bold inline labels
    ("Wall End Lines: ...") whose text ends with a colon"""
    items, last_img = [], ""
    for m in re.finditer(r'<p\b[^>]*class="([^"]+)"[^>]*>(.*?)</p>', page_html, re.S):
        cls, body = m.group(1), m.group(2)
        img = re.search(r'<img[^>]*alt="([^"]*)"', body)
        if img:
            last_img = img.group(1)
        if KEEP.match(cls):
            text = clean(body)
            if text:
                items.append({"cls": cls, "text": text, "img": last_img})
        else:
            for bm in re.finditer(BOLD, body, re.S):
                text = clean(bm.group(1))
                if text.endswith(":") and 1 < len(text) < 90:           # a label that is explained in the paragraph
                    items.append({"cls": "FM_InlineLabel", "text": text.rstrip(": ").strip(), "img": last_img})
    return items


def pages(url):
    en_url = url if "/INT/" in url else url.replace("/HUN/", "/INT/")
    hu_url = en_url.replace("/INT/", "/HUN/")
    return {"en": parse(fetch(en_url)), "hu": parse(fetch(hu_url))}


def pair(url):
    """aligned (en, hu, class) pairs. If the two versions differ slightly (an extra inline label, ...), headings are paired
    in order when both have the same number of them, and the inline labels of a section only when the section has the
    same number on both sides; the rest stays unpaired."""
    p = pages(url)
    en, hu = p["en"], p["hu"]
    if len(en) == len(hu) and [x["cls"] for x in en] == [x["cls"] for x in hu]:
        return [(a["text"], b["text"], a["cls"]) for a, b in zip(en, hu)]

    def sections(items):
        out, cur = [], None
        for it in items:
            if it["cls"] != "FM_InlineLabel":
                cur = {"head": it, "labels": []}
                out.append(cur)
            elif cur is not None:
                cur["labels"].append(it)
        return out

    se, sh = sections(en), sections(hu)
    if len(se) != len(sh):
        return []
    pairs = []
    for a, b in zip(se, sh):
        pairs.append((a["head"]["text"], b["head"]["text"], a["head"]["cls"]))
        if len(a["labels"]) == len(b["labels"]):
            pairs += [(x["text"], y["text"], x["cls"]) for x, y in zip(a["labels"], b["labels"])]
    return pairs


def section_images(url):
    """{normalized label text: [screenshot names]} - the screenshots that follow a heading / label up to the next one (English page)"""
    page_html = fetch(url if "/INT/" in url else url.replace("/HUN/", "/INT/"))
    out, current = {}, None
    for m in re.finditer(r'<p\b[^>]*class="([^"]+)"[^>]*>(.*?)</p>', page_html, re.S):
        cls, body = m.group(1), m.group(2)
        if KEEP.match(cls):
            current = re.sub(r"[^a-z0-9]+", "", clean(body).lower())
            out.setdefault(current, [])
        else:
            for bm in re.finditer(BOLD, body, re.S):
                text = clean(bm.group(1))
                if text.endswith(":") and 1 < len(text) < 90:
                    current = re.sub(r"[^a-z0-9]+", "", text.rstrip(": ").lower())
                    out.setdefault(current, [])
        for im in re.finditer(r'<img[^>]*src="([^"]+)"', body):
            if current is not None:
                out[current].append(im.group(1))
    return out
