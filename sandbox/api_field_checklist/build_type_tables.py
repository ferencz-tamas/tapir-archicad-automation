"""
build_type_tables.py - builds <type>_gui_labels_AC28.csv and <type>_db_coverage_AC28.csv for the element types
whose Notion "Property Reference" rows were pulled into <tool folder>/<prefix>_notion_rows.txt (pull_notion_tables.py).

GUI strings (English + Hungarian) come from the tool's own string tables (STRS.<id>) and the settings dialogs
(GDLG.<id>) of Archicad.dlg.mui; they are read from the pickle written while exploring the install
(%TEMP%/all_mui.pkl). Proposals are AUTOMATIC: DB 'Name' vs. label words (Dice similarity) - confidence
"auto-med" (>= 0.8) / "auto-low" (>= 0.6). They are suggestions for the checklist tool, nothing is verified.

The wall files are hand-curated and are never touched by this script.
"""

import csv
import os
import pickle
import re
import sys

import layout

HERE = os.path.dirname(os.path.abspath(__file__))
EN, HU = pickle.load(open(os.path.join(os.environ["TEMP"], "all_mui.pkl"), "rb"))
en, hu = EN["Archicad.dlg.mui"], HU["Archicad.dlg.mui"]

# type -> (STRS ids, GDLG ids)
SOURCES = {
    "slab": ([21200, 21201], [21250, 21251, 21253]),
    "column": ([20500, 20501, 20650], [20551, 20552, 20553, 20554, 20555, 20560]),
    "beam": ([20600, 20601, 20650], [20650, 20651, 20652, 20653, 20654]),
    "window": ([20700, 20701], [20750, 20754, 20756]),
    "door": ([20800, 20700, 20701], [20750, 20754, 20756]),
    "object": ([20900, 20901, 21000, 21001], [20752, 20950, 20953]),
    "roof": ([21300, 21301, 24900], [21350, 21351, 21353, 21355]),
    "shell": ([24700, 24900], [21357, 21351, 24750, 24755]),
    "skylight": ([24800], [24850]),
    "morph": ([25200], [25250, 25251, 25252]),
    # document tools
    "dimension": ([21500, 23200, 23900], [20183, 21550, 21551, 21553, 23250, 23251, 23255]),
    "leveldimension": ([21700, 23200], [21751, 21752]),
    "radialdimension": ([21600, 23200], [21650]),
    "angledimension": ([21800, 23200], [21850]),
    "text": ([21900, 21901], [21951, 21952]),
    "label": ([22000, 22001], [22049, 22050, 22051, 22052, 22053, 22054]),
    "grid": ([], [250]),
    "line": ([22300], [22350]),
    "arccircle": ([22400], [22350]),
    "polyline": ([22500], [22350]),
    "spline": ([22600], [22350]),
    "figure": ([22700], [22750, 22751]),
    "drawing": ([23500], []),
    "fill": ([22200, 22251, 22252, 22253], [22250]),
    "hotspot": ([22800], [22850]),
    # viewpoint tools
    "section": ([22900, 22901], [22950, 22952, 22955]),
    "elevation": ([23700], [22950, 22952, 22955]),
    "interiorelevation": ([23800, 23050], [22953]),
    "detail": ([23000], []),
    "worksheet": ([23600], []),
    "camera": ([23100, 23101], [1203]),
    "mesh": ([21400, 21401], [21450, 21451, 21453]),
    "zone": ([22100], [22150, 22151, 22152, 22153, 22154]),
    "stair": ([25400, 25499, 24202], [25451, 25466, 25467, 25470]),
    "railing": ([25900, 26000], [26051, 26053]),
    "curtainwall": ([24100, 24101], [24150, 24151, 24153]),
    "opening": ([], [27360]),
}
COMMON_STRS = [20160]   # Settings Dialog Common Strings (Layer, Home Story, ...)
GROUPS = {"g": "Geometry and Positioning", "f": "Floor Plan and Section", "m": "Model", "i": "Identity / General",
          "x": "Cross-Section (segment)", "r": "Reference Line", "o": "Opening Direction", "d": "GDL Parameters",
          "rs": "Roof Shape", "ss": "Shell Shape"}
TAPIR = {"G": "Get only", "GS": "Get + Set", "N": "Not exposed"}
STOP = {"the", "of", "to", "on", "in", "and", "for", "by", "from", "with", "a", "an", "is", "are", "as", "or"}
SYN = {"above": "overhead", "below": "uncut", "ltype": "type", "linetype": "line type", "bg": "background",
       "pen": "pen", "mat": "material", "fill": "fill", "cont": "contour", "sect": "section", "lines": "line"}


def tokens(text):
    text = re.sub(r"\([^)]*\)", " ", text)                       # drop "(from home story)" style hints
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)           # camelCase
    out = set()
    for w in re.findall(r"[A-Za-z0-9]+", text.lower()):
        if w in STOP:
            continue
        w = SYN.get(w, w)
        for part in w.split():
            if len(part) > 3 and part.endswith("s"):
                part = part[:-1]
            out.add(part)
    return out


def dice(a, b):
    return 2 * len(a & b) / (len(a) + len(b)) if a and b else 0.0


def collect_labels(strs_ids, dlg_ids):
    rows, seen = [], set()

    def add(page, ctl, kind, key):
        e = en[key].replace("\n", " ").strip()
        if not e or e == "-" or key.endswith(".cmnt") or e in seen and kind != "option":
            return
        seen.add(e)
        rows.append({"Page": page, "Dialog.Control": ctl, "Kind": kind, "English": e,
                     "Hungarian": hu.get(key, "").replace("\n", " ").strip(),
                     "Proposed API field": "", "Confidence": "", "Basis": ""})

    for sid in strs_ids + COMMON_STRS:
        page = en.get(f"ArchicadDialog.STRS.{sid}.0", f"STRS.{sid}") if sid not in COMMON_STRS else "Common (all tools)"
        idx = sorted(int(k.rsplit(".", 1)[1]) for k in en if re.fullmatch(rf"ArchicadDialog\.STRS\.{sid}\.\d+", k))
        for i in idx[1:]:
            e = en[f"ArchicadDialog.STRS.{sid}.{i}"]
            kind = "heading" if e.isupper() and len(e) > 3 else "label"
            add(page, f"STRS.{sid}.{i}", kind, f"ArchicadDialog.STRS.{sid}.{i}")
    for did in dlg_ids:
        title = en.get(f"ArchicadDialog.GDLG.{did}.Title") or en.get(f"ArchicadDialog.GDLG.{did}.Title.TP", str(did))
        for k in sorted(en):
            m = re.fullmatch(rf"ArchicadDialog\.GDLG\.{did}\.(.+)", k)
            if not m or m.group(1) in ("Title", "Title.TP"):
                continue
            ctl = m.group(1)
            kind = "tooltip" if ctl.endswith("Tooltip") else "option" if re.search(r"\.\d+$", ctl) else "label"
            add(title, f"{did}.{ctl}", kind, k)
    return rows


def build(type_name):
    db = []
    for line in open(os.path.join(layout.tool_dir(type_name), f"{type_name}_notion_rows.txt"), encoding="utf8").read().splitlines():
        if line.strip():
            f, name, g, t = line.split("|")
            db.append({"field": f, "name": name, "group": GROUPS.get(g, g), "tapir": TAPIR.get(t, t), "tok": tokens(name)})
    labels = collect_labels(*SOURCES[type_name])
    for r in labels:
        r["tok"] = tokens(r["English"])

    # DB row -> best label ; label -> best rows
    for row in db:
        cands = [(dice(row["tok"], l["tok"]) * (0.92 if l["Kind"] == "option" else 1.0), l) for l in labels if l["Kind"] != "heading"]
        cands.sort(key=lambda x: -x[0])
        row["best"] = cands[0] if cands and cands[0][0] >= 0.6 else None
    for l in labels:
        if l["Kind"] == "heading":
            continue
        scored = sorted(((dice(r["tok"], l["tok"]), r) for r in db), key=lambda x: -x[0])
        if scored and scored[0][0] >= 0.6:
            top = [r for s, r in scored if s >= scored[0][0] - 0.01][:3]
            l["Proposed API field"] = " / ".join(r["field"] for r in top)
            l["Confidence"] = "auto-med" if scored[0][0] >= 0.8 else "auto-low"
            l["Basis"] = f"auto: words match DB name '{top[0]['name']}' ({scored[0][0]:.2f})"

    with open(os.path.join(layout.tool_dir(type_name), f"{type_name}_gui_labels_AC28.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=["Page", "Dialog.Control", "Kind", "English", "Hungarian", "Proposed API field", "Confidence", "Basis"],
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(labels)
    proposed = 0
    with open(os.path.join(layout.tool_dir(type_name), f"{type_name}_db_coverage_AC28.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["API Field", "Current Name", "Group", "Tapir on Github", "Proposed GUI label EN", "Proposed GUI label HU",
                    "Confidence", "Source controls", "Option texts EN"])
        for row in db:
            best = row["best"]
            if best:
                proposed += 1
            sc, lab = best if best else (0, None)
            w.writerow([row["field"], row["name"], row["group"], row["tapir"],
                        lab["English"] if lab else "", lab["Hungarian"] if lab else "",
                        ("auto-med" if sc >= 0.8 else "auto-low") if lab else "", lab["Dialog.Control"] if lab else "", ""])
    print(f"{type_name:9} DB rows {len(db):3}  labels {sum(1 for l in labels if l['Kind'] != 'heading'):3}  rows with a proposal {proposed:3}")


if __name__ == "__main__":
    for t in (sys.argv[1:] or SOURCES):
        build(t)

