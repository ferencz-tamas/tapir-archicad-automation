"""
help_scan.py - help proposals for the tools that have no upstream ToolSettings table (Shell, Stair, Railing, Skylight, Opening,
Dimension, Radial/Angle Dimension, Grid, Figure, Section, Elevation, Interior Elevation, Detail, Worksheet, Camera).

The labels are read straight from the tool's help pages (EN + the paired HU page); the panel heading above a label is its Group.
Which of OUR rows a label belongs to is a guess (nothing in the help names an API field): a label is matched to a row when it equals
the row's Archicad-28 dialog label / name closely enough. Every proposal carries the basis and a score; unmatched labels go to a second
file. Nothing is written to Notion by this script.

    python help_scan.py shell            ->  <tool folder>/<prefix>_help_proposal.csv  +  <prefix>_help_unmatched.csv
"""

import csv
import os
import re
import sys

import help_import as hi
import help_pages
import layout

BASE = "https://help.graphisoft.com/AC/29/INT/_AC29_Help/"
UI = BASE + "150_UserInterfaceToolSettings/150_UserInterfaceToolSettings-%d.htm"
EL = BASE + "040_ElementsVB/040_ElementsVB-%d.htm"
PAGES = {
    "shell": [UI % 5], "skylight": [UI % 21], "dimension": [UI % n for n in (22, 23, 24, 25)],
    "radialdimension": [UI % n for n in (22, 23, 24, 25)], "angledimension": [UI % n for n in (22, 23, 24, 25)],
    "grid": [UI % 37], "figure": [UI % 41], "section": [UI % 33], "elevation": [UI % 33], "interiorelevation": [UI % 34],
    "detail": [UI % 35], "worksheet": [UI % 35], "camera": [UI % 42],
    "stair": [EL % n for n in (186, 187, 188, 202)], "railing": [EL % n for n in (211, 212)], "opening": [EL % n for n in (258, 260, 261)],
}
SKIP = re.compile(r"^(note|warning|tip|see also|example|steps?)$", re.I)
STOP = {"the", "of", "to", "on", "in", "and", "for", "by", "from", "with", "a", "an", "is", "are", "as", "or", "dialog", "box"}


def tokens(text):
    text = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", text or "")
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    out = set()
    for w in re.findall(r"[A-Za-z0-9]+", text.lower()):
        if w in STOP:
            continue
        out.add(w[:-1] if len(w) > 3 and w.endswith("s") else w)
    return out


def dice(a, b):
    return 2 * len(a & b) / (len(a) + len(b)) if a and b else 0.0


def our_rows(prefix):
    """[(API field, [texts that identify it])]: its Name, our proposed label and the AC28 dialog labels that point at it"""
    tdir = layout.tool_dir(prefix)
    rows = {}
    path = os.path.join(tdir, f"{prefix}_db_coverage_AC28.csv")
    if os.path.exists(path):
        for r in csv.DictReader(open(path, encoding="utf-8-sig")):
            rows[r["API Field"]] = {r["Current Name"], r["Proposed GUI label EN"]} - {""}
    lab = os.path.join(tdir, f"{prefix}_gui_labels_AC28.csv")
    if os.path.exists(lab):
        for r in csv.DictReader(open(lab, encoding="utf-8-sig")):
            if r["Proposed API field"] and r["English"]:
                for f in re.split(r"\s*/\s*", r["Proposed API field"]):
                    if f.strip() in rows:
                        rows[f.strip()].add(r["English"])
    return rows


def best_match(label, rows):
    want = tokens(label)
    scored = []
    for api, texts in rows.items():
        sc = max((dice(want, tokens(t)) for t in texts), default=0.0)
        if sc > 0:
            scored.append((sc, api))
    scored.sort(reverse=True)
    if not scored or scored[0][0] < 0.75:
        return "", 0.0, ""
    top = scored[0][0]
    ties = [a for s, a in scored if s >= top - 0.01]
    if len(ties) > 1:
        return "", top, "ambiguous: " + " / ".join(ties[:3])
    return scored[0][1], top, ""


def scan(prefix):
    rows = our_rows(prefix)
    out, unmatched, seen = [], [], set()
    for url in PAGES[prefix]:
        pairs = help_pages.pair(url)
        imgs = help_pages.section_images(url)
        status_default = "paired" if pairs else "page versions do not line up"
        items = pairs or [(i["text"], "", i["cls"]) for i in help_pages.parse(help_pages.fetch(url))]
        group = ""
        for en, hu, cls in items:
            if cls != "FM_InlineLabel" and re.search(r"\bPanel$|\bPage$|\bPanel of\b", en):
                group = re.sub(r"\s*(Panel|Page)$", "", en).strip()
                continue
            if SKIP.match(en) or len(en) > 70 or cls.startswith("FM_Heading") and "Settings" in en:
                continue
            key = (en.lower(), group)
            if key in seen:
                continue
            seen.add(key)
            api, score, note = best_match(en, rows)
            shot = (imgs.get(re.sub(r"[^a-z0-9]+", "", en.lower())) or [""])[0]
            base = url.rsplit("/", 1)[0] + "/"
            rec = {"Tool": prefix, "API Field (ours)": api, "Match": f"auto {score:.2f}" if api else note, "Label EN (help)": en, "Label HU (help)": hu,
                   "HU status": status_default if hu else ("page versions do not line up" if not pairs else "no pair"),
                   "Group (help)": group, "Subgroup (help)": "", "Source": f"{url} ({'heading' if cls != 'FM_InlineLabel' else 'text'} \"{en}\")",
                   "Screenshot": shot, "Screenshot EN url": base + shot if shot else "", "Screenshot HU url": (base + shot).replace("/INT/", "/HUN/") if shot else ""}
            (out if api else unmatched).append(rec)
    tdir = layout.tool_dir(prefix)
    for name, data in (("help_proposal", out), ("help_unmatched", unmatched)):
        with open(os.path.join(tdir, f"{prefix}_{name}.csv"), "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.DictWriter(fh, fieldnames=list((out or unmatched or [{}])[0].keys()))
            w.writeheader()
            w.writerows(data)
    return out, unmatched, len(rows)


if __name__ == "__main__":
    for prefix in sys.argv[1:] or PAGES:
        out, un, n = scan(prefix)
        print(f"{prefix:18} our rows {n:3} | help labels matched {len(out):3} | unmatched {len(un):3} | HU paired {sum(1 for r in out if r['Label HU (help)']):3}")
