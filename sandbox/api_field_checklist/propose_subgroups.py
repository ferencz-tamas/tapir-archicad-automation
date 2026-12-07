"""
propose_subgroups.py - proposes a Subgroup value for the rows of the Property Reference tables.

The Subgroup of a row is the GUI section it belongs to on the tool's "Floor Plan and Section" / "Model" settings page
(sample: Column > "Floor Plan and Section" > CutSurfaces). The section titles come from the tool's own string table in
Archicad (uppercase headings: STRUCTURE, CUT SURFACES, OUTLINES, COVER FILLS, FLOOR PLAN DISPLAY, ...) - a section is
only proposed if the tool really has such a heading. Which row belongs to which section is decided by keyword rules on
the row's Name (see RULES) - a heuristic, so every proposal carries its rule as the basis. Nothing is written to Notion.

Output: <tool folder>/<prefix>_subgroup_proposal.csv  (API Field, Name, Group, Proposed Subgroup, GUI heading, Basis)

Usage: python propose_subgroups.py [prefix ...]
"""

import csv
import os
import re
import sys

import layout

TOOLS = ["wall", "slab", "column", "beam", "door", "window", "object", "roof", "shell", "mesh", "morph", "curtainwall"]
GROUP_NAMES = {"geometry and positioning", "floor plan and section", "model", "identity / general"}

# (section key, regex on the row's Name, heading must contain one of these words)
RULES = [
    ("FloorPlanDisplay", r"FloorPlanDisplay|^DisplayOption|ViewDepth|ShowOnStories|Projection|AutoOnStoryVisibility", ["FLOOR PLAN DISPLAY"]),
    ("FloorPlanSymbol", r"FloorPlanSymbol|CoreSymbol|^Symbol", ["SYMBOL"]),
    ("CoverFills", r"CoverFill|FloorPlanFill|UseFillFromSurface|UseFloorPlanFill|UseVectorial3DHatch|FillFromSurface", ["COVER FILLS"]),
    ("Outlines", r"Uncut|Overhead|Hidden|Outline|^ContourPen|^ContourLine|ShowContour|ContourLine", ["OUTLINES", "SYMBOL & OUTLINE"]),
    ("CutSurfaces", r"^Core|Cut(Fill|Line)|Core\(Cut\)|Separator|^SectionContour|^SectionFill|^SectionLine|CutFillType", ["CUT SURFACES", "CUT ELEMENTS"]),
    ("Structure", r"^Structure|Composite|^Profile$|^BuildingMaterial|CrossSectionProfile", ["STRUCTURE"]),
]


GROUP_CODES = {"g": "Geometry and Positioning", "f": "Floor Plan and Section", "m": "Model", "i": "Identity / General",
               "x": "Cross-Section (segment)", "r": "Reference Line", "o": "Opening Direction", "d": "GDL Parameters",
               "rs": "Roof Shape", "ss": "Shell Shape"}
NOT_SECTION = r"^Polygon"       # names that only contain a keyword by accident (PolygonOutline is geometry, not Outlines)


def pascal(heading):
    return "".join(w.capitalize() for w in re.findall(r"[A-Za-z0-9]+", heading))


def headings(prefix):
    rows = list(csv.DictReader(open(os.path.join(layout.tool_dir(prefix), f"{prefix}_gui_labels_AC28.csv"), encoding="utf-8-sig")))
    out = []
    for r in rows:
        e = r["English"]
        if (r["Kind"] == "heading" and r["Dialog.Control"].startswith("STRS") and r["Page"] != "Common (all tools)"
                and e.lower() not in GROUP_NAMES and e == e.upper() and re.search(r"[A-Z]{3}", e) and "%" not in e):
            out.append(e)
    return out


def propose(prefix):
    heads = headings(prefix)
    rows = [l.split("|") for l in open(os.path.join(layout.tool_dir(prefix), f"{prefix}_notion_rows.txt"), encoding="utf8").read().splitlines() if l.strip()]
    result = []
    for field, name, group, tapir in rows:
        sub = head = basis = ""
        group = GROUP_CODES.get(group, group)
        for key, rx, words in RULES:
            if re.search(rx, name) and not re.search(NOT_SECTION, name):
                cands = [h for h in heads if any(w in h for w in words)]
                if cands:
                    head = cands[0]
                    sub = pascal(head) if key != "Structure" or "CORE" not in head else pascal(head)
                    basis = f"Name matches /{rx}/ -> heading '{head}'"
                    break
        result.append((field, name, group, sub, head, basis))
    out = os.path.join(layout.tool_dir(prefix), f"{prefix}_subgroup_proposal.csv")
    with open(out, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["API Field", "Name", "Group", "Proposed Subgroup", "GUI heading", "Basis"])
        w.writerows(result)
    return heads, result


if __name__ == "__main__":
    total = filled = 0
    for t in sys.argv[1:] or TOOLS:
        heads, res = propose(t)
        n = sum(1 for r in res if r[3])
        total += len(res)
        filled += n
        kinds = {}
        for r in res:
            if r[3]:
                kinds[r[3]] = kinds.get(r[3], 0) + 1
        print(f"{t:12} rows {len(res):3}  proposed {n:3}  headings {len(heads)}  {kinds}")
    print(f"\n{filled} of {total} rows got a proposed Subgroup")
