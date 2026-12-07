"""
help_import.py - builds the *_HELP proposal of a tool: label (EN from the upstream ToolSettings table, HU from the Hungarian help page),
group and subgroup, matched to our Notion rows by API field. Nothing is written to Notion here; the result is
<tool folder>/<prefix>_help_proposal.csv for review.

    python help_import.py wall                      (upstream table from the working copy: grasshopper-plugin/.../ToolSettings/Wall.json)
    python help_import.py slab --branch claude/sleepy-faraday-sh8m49     (tables of an open PR, fetched read-only from GitHub)

Hungarian labels come from help_pages.py by position: the English label of the table is looked up among the headings and bold
labels of the cited English page, the item at the same position of the Hungarian page is the Hungarian label. A label that
appears only in a screenshot has no text to pair, so its Hungarian cell stays empty and is marked "screenshot only".
"""

import csv
import json
import os
import re
import sys
import urllib.request

import help_pages
import layout

REPO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TABLES = os.path.join(REPO, "grasshopper-plugin", "TapirGrasshopperPlugin", "ToolSettings")
RAW = "https://raw.githubusercontent.com/ENZYME-APD/tapir-archicad-automation/{branch}/grasshopper-plugin/TapirGrasshopperPlugin/ToolSettings/{tool}.json"
# prefix -> upstream table name(s)
UPSTREAM = {"wall": ["Wall"], "slab": ["Slab"], "column": ["Column"], "beam": ["Beam"], "roof": ["Roof"], "mesh": ["Mesh"], "morph": ["Morph"],
            "object": ["Object", "Lamp"], "door": ["Door"], "window": ["Window"], "curtainwall": ["CurtainWall"], "zone": ["Zone"],
            "text": ["Text"], "label": ["Label"], "polyline": ["Polyline"], "line": ["Line"], "arccircle": ["Arc", "Circle"],
            "spline": ["Spline"], "hotspot": ["Hotspot"], "fill": ["Fill"], "leveldimension": ["LevelDimension"], "drawing": ["Drawing"]}


def load_table(tool, branch=None):
    if branch:
        return json.load(urllib.request.urlopen(RAW.format(branch=branch, tool=tool), timeout=40))
    return json.load(open(os.path.join(TABLES, tool + ".json"), encoding="utf-8"))


def norm(text):
    return re.sub(r"[^a-z0-9]+", "", (text or "").lower())


def member_key(x):
    """'API_WallType::thickness' -> 'thickness';  our 'columnType.height' / 'head.floorInd' / 'poly (+ memo)' -> last token"""
    x = re.sub(r"\([^)]*\)", "", x or "").split("::")[-1].strip()
    return re.split(r"[.\s/]+", x)[-1].lower() if x else ""


def hungarian(source, label, cache):
    """(hu label, status) of an English label cited at <url> (heading ...)"""
    m = re.match(r"(https?://\S+?\.htm)", source or "")
    if not m:
        return "", "no help page"
    url = m.group(1)
    if url not in cache:
        cache[url] = help_pages.pair(url)
    pairs = cache[url]
    if not pairs:
        return "", "page versions do not line up"
    want = norm(label)
    for en, hu, _cls in pairs:
        if norm(en) == want or norm(en).startswith(want) or want.startswith(norm(en)) and len(norm(en)) > 4:
            return hu, "paired"
    return "", "screenshot only"


def screenshot(source, label, cache):
    """(name, EN url, HU url) of the help screenshot that shows a label: the one named in the source, else the first one after its heading"""
    m = re.match(r"(https?://\S+/)(\S+?\.htm)", source or "")
    if not m:
        return "", "", ""
    base, page = m.group(1), m.group(1) + m.group(2)
    name = (re.search(r"screenshot\s+([\w\-]+\.(?:png|jpg|gif))", source) or [None, ""])[1]
    if not name:
        if page not in cache.setdefault("_img", {}):
            cache["_img"][page] = help_pages.section_images(page)
        found = cache["_img"][page].get(norm(label), [])
        name = found[0] if found else ""
    if not name:
        return "", "", ""
    return name, base + name, (base + name).replace("/INT/", "/HUN/")


DIALOG_MARK = " [AC28 dialog]"


def dialog_hungarian(prefix):
    """{normalized English label: Hungarian} from the tool's Archicad 28 dialog table (<prefix>_gui_labels_AC28.csv); ambiguous English texts are dropped"""
    path = os.path.join(layout.tool_dir(prefix), f"{prefix}_gui_labels_AC28.csv")
    cands = {}
    if os.path.exists(path):
        for r in csv.DictReader(open(path, encoding="utf-8-sig")):
            en, hu = (r["English"] or "").strip().rstrip(":"), (r["Hungarian"] or "").strip().rstrip(":")
            if en and hu and r["Kind"] != "heading":
                cands.setdefault(norm(en), set()).add(hu)
    return {k: next(iter(v)) for k, v in cands.items() if len(v) == 1}


def build(prefix, branch=None):
    cache, rows = {}, []
    dialog = dialog_hungarian(prefix)
    notion = [l.split("|") for l in open(os.path.join(layout.tool_dir(prefix), f"{prefix}_notion_rows.txt"), encoding="utf8").read().splitlines() if l.strip()]
    ours = {}
    for api, name, group, tapir in notion:
        for part in re.split(r"\s*/\s*", api):
            if member_key(part):
                ours.setdefault(member_key(part), api)
    seen = set()
    for tool in UPSTREAM[prefix]:
        table = load_table(tool, branch)
        for f in table["fields"]:
            if not f.get("label") and not f.get("group"):
                continue
            key = member_key(f.get("apiMember"))
            api = ours.get(key, "")
            if not api and (f.get("label") == "Bottom Elevation" or f.get("get") in ("bottomElevation", "zCoordinate")):
                api = ours.get("bottomoffset", "")      # the dialog's Bottom Elevation is our bottomOffset (+ story level)
            if (api, tool) in seen and api:
                continue
            seen.add((api, tool))
            hu, status = hungarian(f.get("labelSource"), f["label"], cache) if f.get("label") else ("", "no label")
            if not hu and f.get("label") and norm(f["label"]) in dialog:        # no help text to pair: the same English label in the AC28 dialog
                hu, status = dialog[norm(f["label"])] + DIALOG_MARK, "from AC28 dialog"
            src = f.get("labelSource") or ""
            shot, shot_en, shot_hu = screenshot(src, f.get("label") or "", cache) if f.get("label") else ("", "", "")
            rows.append({"Tool": tool, "API Field (ours)": api, "Upstream member": f.get("apiMember") or "", "Get/Set key": f.get("get") or f.get("set") or "",
                         "Label EN (help)": f.get("label") or "", "Label HU (help)": hu, "HU status": status,
                         "Group (help)": f.get("group") or "", "Subgroup (help)": f.get("subgroup") or "", "Source": src,
                         "Screenshot": shot, "Screenshot EN url": shot_en, "Screenshot HU url": shot_hu})
    out = os.path.join(layout.tool_dir(prefix), f"{prefix}_help_proposal.csv")
    with open(out, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return rows, out


if __name__ == "__main__":
    prefix = sys.argv[1]
    branch = sys.argv[sys.argv.index("--branch") + 1] if "--branch" in sys.argv else None
    rows, out = build(prefix, branch)
    st = {}
    for r in rows:
        st[r["HU status"]] = st.get(r["HU status"], 0) + 1
    print(f"{prefix}: {len(rows)} rows, {sum(1 for r in rows if r['API Field (ours)'])} matched to our API fields, HU status {st}\n -> {out}")
