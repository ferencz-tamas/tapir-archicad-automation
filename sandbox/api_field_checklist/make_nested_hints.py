"""
make_nested_hints.py - writes tools/raw_dump_nested_members.json for tools/gen_raw_dump_fields.py.

For the document / viewpoint tools the Notion rows name nested members with dotted paths (defNote.begC,
perspCam.persp.sunAngSets.day, segment.shLinePen, ...). This reads the rows of every tool and records, per
API_ElemTypeID, which member paths of the element struct must be flattened so the dump reports the same names.

Usage: python make_nested_hints.py
"""

import json
import os
import re

import layout

# tool prefix -> API_ElemTypeID(s) it is dumped from
TYPE_IDS = {
    "dimension": ["API_DimensionID"], "leveldimension": ["API_LevelDimensionID"],
    "radialdimension": ["API_RadialDimensionID"], "angledimension": ["API_AngleDimensionID"],
    "text": ["API_TextID"], "label": ["API_LabelID"], "line": ["API_LineID"],
    "arccircle": ["API_ArcID", "API_CircleID"], "polyline": ["API_PolyLineID"], "spline": ["API_SplineID"],
    "figure": ["API_PictureID"], "drawing": ["API_DrawingID"], "fill": ["API_HatchID"], "hotspot": ["API_HotspotID"],
    "section": ["API_CutPlaneID"], "elevation": ["API_ElevationID"], "interiorelevation": ["API_InteriorElevationID"],
    "detail": ["API_DetailID"], "worksheet": ["API_WorksheetID"], "camera": ["API_CameraID"],
}
SKIP_FIRST = {"head", "memo", "u"}   # header / memo content / union members are handled by the generator itself


def keys_of(api_field):
    s = re.sub(r"\s*\([^)]*\)", "", api_field)
    s = re.sub(r"\[\d*\]", "", s)
    parts = [x.strip() for x in re.split(r"\s*/\s*", s) if x.strip()]
    if not parts:
        return []
    prefix = parts[0].rsplit(".", 1)[0] + "." if "." in parts[0] else ""
    out = []
    for x in parts:
        k = x if "." in x or x is parts[0] else prefix + x
        out.append(re.sub(r"^[A-Za-z]+Type\.", "", k.strip()))   # 'hatchType.poly.x' -> 'poly.x'
    return out


hints = {}
for _group, _folder, prefix, _title in layout.TOOLS:
    if prefix not in TYPE_IDS:
        continue
    path = os.path.join(layout.tool_dir(prefix), f"{prefix}_notion_rows.txt")
    paths = set()
    for line in open(path, encoding="utf8").read().splitlines():
        if not line.strip():
            continue
        for key in keys_of(line.split("|")[0]):
            parts = key.split(".")
            if parts[0] in SKIP_FIRST or not re.fullmatch(r"\w+", parts[0]):
                continue
            for i in range(1, len(parts)):
                paths.add(".".join(parts[:i]))
    for type_id in TYPE_IDS[prefix]:
        hints[type_id] = sorted(paths)

dst = os.path.join(os.path.dirname(layout.HERE), "..", "tools", "raw_dump_nested_members.json")
dst = os.path.normpath(dst)
with open(dst, "w", encoding="utf8") as f:
    json.dump(hints, f, indent=1)
print(f"wrote {dst}")
for k, v in hints.items():
    print(f"  {k:26} {len(v):2} nested paths  {v[:6]}")
