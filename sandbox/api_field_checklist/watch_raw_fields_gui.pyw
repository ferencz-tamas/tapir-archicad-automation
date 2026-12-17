"""
watch_raw_fields_gui.pyw - checklist for mapping Archicad GUI settings to native API fields.

Reads the selected element with Tapir's GetElementFields (Tapir 3.x, Archicad 29 and 30); in Archicad 28 it falls back
to our developer command DumpRawElementFields (see field_reader.py).

The table lists EVERY parameter of the element type (from <type>_db_coverage_AC28.csv, e.g. the Notion
"Wall Property Reference" rows) with the GUI label I proposed. Workflow:
  1. select ONE element in Archicad, change ONE setting in its dialog, press OK;
  2. the row(s) of the field(s) that really changed get SELECTED and marked "changed";
  3. confirm: [Approve proposal]  - the proposed label is right
             or pick the right label in the dropdown and press [Set label]
             ([Not in GUI] / [Unclear] for the rest).
Progress is saved automatically (<type>_check_state.json in the tool's folder); [Export CSV] writes the
whole table.  Add another element type by adding <type>_db_coverage_AC28.csv (+ <type>_gui_labels_AC28.csv)
- it then appears in the "Element type" dropdown. Without a table the element's own field list is used.

(The previous log-style version is kept as watch_raw_fields_log_gui.pyw.)

Layout: <type>_db_coverage_AC28.csv / _gui_labels_AC28.csv / _check_state.json live in design_tools/<tool>/,
document_tools/<tool>/ or viewpoint_tools/<tool>/ (see layout.py).

Usage: pythonw watch_raw_fields_gui.pyw [port]      (default 19723)
"""

import csv
import glob
import json
import os
import re
import struct
import sys
import time
import tkinter as tk
import unicodedata
import urllib.request
from tkinter import filedialog, messagebox, simpledialog, ttk

HOST = "127.0.0.1"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 19723
POLL_MS = 700
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout   # tool folders: design_tools/<tool>, document_tools/<tool>, viewpoint_tools/<tool>
import field_reader
IGNORED = {"head.modiStamp"}  # changes on every edit, says nothing about a setting
GROUPS = ["Geometry and Positioning", "Floor Plan and Section", "Model", "Identity / General", "Cross-Section (segment)",
          "Reference Line", "Opening Direction", "GDL Parameters", "Roof Shape", "Shell Shape", "Room properties / Stamp",
          "Sub-elements (out of scope)", "Internal edge references", "(not in table)"]
STATUS_CHOICES = ["(not checked)", "changed", "approved", "reassigned", "not in GUI", "unclear"]
STATUS_TAGS = {"changed": "changed", "approved": "approved", "reassigned": "reassigned",
               "not in GUI": "notgui", "unclear": "unclear"}


def raw_call(port, command, parameters=None, timeout=10):
    body = {"command": command, "parameters": parameters or {}}
    req = urllib.request.Request(f"http://{HOST}:{port}", json.dumps(body).encode("utf8"), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


def scan_instances(first=19723, last=19742):
    """Archicad instances that answer on a port: [(port, description, source)], source = the field_reader source its
    Tapir answers (GetElementFields / DumpRawElementFields) or None. Short timeouts."""
    found = []
    for port in range(first, last + 1):
        try:
            info = raw_call(port, "API.GetProductInfo", timeout=1.5)
        except Exception:
            continue
        r = info.get("result", {}) if info.get("succeeded") else {}
        desc = f"Archicad {r.get('version', '?')} {r.get('languageCode', '')}".strip()
        found.append((port, desc, field_reader.probe(lambda c, p, port=port: run_tapir(c, p, port=port, timeout=4))))
    return found


def run_tapir(command, parameters=None, port=None, timeout=10):
    body = {
        "command": "API.ExecuteAddOnCommand",
        "parameters": {
            "addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": command},
            "addOnCommandParameters": parameters or {},
        },
    }
    data = raw_call(port or PORT, body["command"], body["parameters"], timeout)
    if not data.get("succeeded"):
        raise RuntimeError(data.get("error", {}).get("message", "command failed"))
    result = data["result"]["addOnCommandResponse"]
    if "error" in result:
        raise RuntimeError(result["error"].get("message", "command failed"))
    return result


COORD_FIELDS = {"begC", "endC", "pos", "origC", "loc", "locOrigo", "refPos", "startPoint", "dirVector", "fixPoint",
                "anchorPosition", "origoPos", "origin", "xAxis", "yAxis"}
POLY_FIELDS = {"poly", "pivotPolygon", "contourPolygon", "shellShape", "shellShape1", "shellShape2", "customBasePolygon"}
ATTR_CACHE = {}      # (port, attribute type) -> {index: name}, filled lazily from Tapir's GetAttributesByType


def attribute_type_of(field):
    """Archicad attribute type behind a 4-byte API_AttributeIndex field, judged from the field name (None = unknown)"""
    f = field.split(".")[-1]
    if f == "layer":
        return "Layer"
    if f == "composite":
        return "Composite"
    if f == "buildingMaterial":
        return "BuildingMaterial"
    if f == "profileAttr":
        return "Profile"
    if f == "catInd":
        return "ZoneCategory"
    if re.search(r"(ltype|linetype)(ind)?$", f, re.I) or f in ("ltypeInd",):
        return "Line"
    if f in ("floorFillInd", "sectFill", "fillInd", "coverFillType"):
        return "Fill"
    if f in ("mat", "material", "topMat", "sideMat", "botMat", "refMat", "oppMat", "sidMat", "endsMaterial"):
        return "Surface"
    return None


def attribute_name(kind, index):
    key = (PORT, kind)
    if key not in ATTR_CACHE:
        try:
            ATTR_CACHE[key] = {a["index"]: a["name"] for a in run_tapir("GetAttributesByType", {"attributeType": kind})["attributes"]}
        except Exception:
            ATTR_CACHE[key] = {}
    return ATTR_CACHE[key].get(index)


def show(value, field=""):
    """Readable form of a dump value. Numbers, text and true/false are shown as they are; a struct comes back as hex bytes
    (little endian) and is decoded here when its layout is known: attribute index -> name, coordinate -> (x, y),
    story visibility -> its switches, link to story -> offset. Unknown structs stay as hex."""
    if isinstance(value, list):                              # polygon from GetDetailsOfElements
        return f"{len(value)} {'holes' if field.endswith('holes') else 'arcs' if field.endswith('arcs') else 'points'}"
    if value is None:
        return "(none)"
    if not (isinstance(value, str) and value.startswith("hex:")):
        if isinstance(value, (int, float)) and not isinstance(value, bool) and field and float(value).is_integer():
            kind = attribute_type_of(field)                      # attribute index (composite, layer, ...) -> its name
            if kind:
                idx = int(value)
                name = attribute_name(kind, idx)
                return f"{name} (#{idx})" if name else f"#{idx} ({kind})"
        return value
    raw = bytes.fromhex(value[4:])
    f = field.split(".")[-1]
    try:
        if len(raw) == 4 and attribute_type_of(field):
            idx = int.from_bytes(raw, "little", signed=True)
            name = attribute_name(attribute_type_of(field), idx)
            return f"{name} (#{idx})" if name else f"#{idx} ({attribute_type_of(field)})"
        if len(raw) == 16 and f in COORD_FIELDS:
            x, y = struct.unpack("<dd", raw)
            return f"({x:.4f}, {y:.4f})"
        if len(raw) == 8 and f.startswith("visibility"):      # API_StoryVisibility
            home, above_all, below_all = raw[0], raw[1], raw[2]
            rel_above, rel_below = struct.unpack("<hh", raw[4:8])
            parts = [("home story" if home else "not on home story")]
            parts.append("all above" if above_all else (f"{rel_above} above" if rel_above else "none above"))
            parts.append("all below" if below_all else (f"{rel_below} below" if rel_below else "none below"))
            return ", ".join(parts)
        if len(raw) == 24 and f in POLY_FIELDS:              # API_Polygon header: three counts (+ a pointer)
            n_coords, n_subs, n_arcs = struct.unpack("<iii", raw[:12])
            return f"{n_coords} coordinates, {n_subs} polygon{'s' if n_subs != 1 else ''}, {n_arcs} arc{'s' if n_arcs != 1 else ''}"
        if len(raw) == 4 and f == "linkToSettings":          # API_LinkToSettings
            diff = struct.unpack("<h", raw[:2])[0]
            return f"story difference {diff}" + (", new creation mode" if raw[2] else "")
    except Exception:
        pass
    if 0 < len(raw) <= 8:
        return f"{value} (int {int.from_bytes(raw, 'little', signed=True)})"
    return value


def reserved_byte_changes(old_hex, new_hex, layout):
    """Changed bytes of the raw element struct that lie inside the reserved (filler_*) members, as text.
    layout = 'member:offset:size;...' from the dump; the named members are already tracked as normal rows."""
    members = []
    for part in layout.split(";"):
        bits = part.split(":")
        if len(bits) == 3 and bits[1].isdigit() and bits[2].isdigit():
            members.append((bits[0], int(bits[1]), int(bits[2])))
    old, new = bytes.fromhex(old_hex), bytes.fromhex(new_hex)
    out = []
    for i in range(min(len(old), len(new))):
        if old[i] != new[i]:
            for name, off, size in members:
                if off <= i < off + size and name.startswith("filler"):
                    out.append(f"{name}[{i - off}] (offset {i}): {old[i]:02x} -> {new[i]:02x}")
                    break
    return "; ".join(out)


def changed_members(old_hex, new_hex, layout):
    """names of the top-level members of the raw struct whose bytes changed (named and reserved ones)"""
    members = []
    for part in layout.split(";"):
        bits = part.split(":")
        if len(bits) == 3 and bits[1].isdigit() and bits[2].isdigit():
            members.append((bits[0], int(bits[1]), int(bits[2])))
    old, new = bytes.fromhex(old_hex), bytes.fromhex(new_hex)
    names = []
    for i in range(min(len(old), len(new))):
        if old[i] != new[i]:
            name = next((n for n, off, size in members if off <= i < off + size), f"offset {i}")
            if name not in names:
                names.append(name)
    return names


def fold(text):
    """lower-case and accent-insensitive, so 'also eltolas' finds 'Alsó eltolás'."""
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))


def norm(key):
    """'slabType.thickness' -> 'thickness', 'door.openingBase.width' -> 'openingBase.width', 'objectType.head.layer' -> 'head.layer'"""
    return re.sub(r"^(?:[A-Za-z]+Type\.|(?:wall|column|beam|window|door|object|lamp|slab|roof|mesh|zone|curtainWall|shell|morph"
                  r"|skylight|stair|railing|opening|hotspot)\.)", "", re.sub(r"^u\.head\.", "head.", key.strip()))


def field_keys(api_field):
    """Names under which the dump reports this row's field(s):
    'oppInd / oppEndInd' -> {oppInd, oppEndInd};  'poly (+ memo)' -> {poly};  'skylightType.openingBase.oSide / refSide'
    -> {openingBase.oSide, openingBase.refSide};  'u.polyRoof.levelData[16]' -> {u.polyRoof.levelData}"""
    s = re.sub(r"\s*\([^)]*\)", "", api_field)    # "(memo)", "(zCoordinate)", "(+ memo coords / arcs)" ...
    s = re.sub(r"\[\d*\]", "", s)
    parts = [x.strip() for x in re.split(r"\s*/\s*", s) if x.strip()]
    if not parts:
        return set()
    prefix = parts[0].rsplit(".", 1)[0] + "." if "." in parts[0] else ""
    return {norm(x if "." in x or x is parts[0] else prefix + x) for x in parts}


def lookup_rows(by_key, name):
    """Rows for a dump field name: exact, then without the union prefix (u.<member>.), then the enclosing struct."""
    if name in by_key:
        return by_key[name]
    bare = re.sub(r"^u\.\w+\.", "", name)
    if bare != name and bare in by_key:
        return by_key[bare]
    parts = name.split(".")
    while len(parts) > 1:
        parts.pop()
        if ".".join(parts) in by_key:
            return by_key[".".join(parts)]
    nested = [rid for k, ids in by_key.items() if k.startswith(name + ".") for rid in ids]   # rows nested below the changed member
    return list(dict.fromkeys(nested))


TYPE_ALIASES = {"lamp": "object", "cutplane": "section", "hatch": "fill", "picture": "figure", "arc": "arccircle", "circle": "arccircle"}   # dump type (lower case, no spaces) -> file prefix of the table


def discover_types():
    """{tool title: file prefix} of the tools that have a table in their folder, in Notion order."""
    found = {}
    for _group, _folder, prefix, title in layout.TOOLS:
        tdir = layout.tool_dir(prefix)
        if os.path.exists(os.path.join(tdir, f"{prefix}_db_coverage_AC28.csv")) or os.path.exists(os.path.join(tdir, f"{prefix}_gui_labels_AC28.csv")):
            found[title] = prefix
    return found


def title_for_dump_type(types, dump_type):
    """'CurtainWall' -> 'Curtain Wall', 'Lamp' -> 'Object & Lamp'; unknown types are returned unchanged."""
    key = dump_type.casefold().replace(" ", "")
    key = TYPE_ALIASES.get(key, key)
    for title, prefix in types.items():
        if prefix == key:
            return title
    return dump_type


def read_csv(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    except OSError:
        return []


class App:
    def __init__(self, root):
        self.root = root
        self.types = discover_types()
        self.type = None          # element type of the loaded table
        self.rows = {}            # row id -> dict
        self.order = []           # row ids in display order
        self.by_key = {}          # API field name -> row id
        self.state = {}           # row id -> {status, final_en, final_hu, last}
        self.state_path = os.path.join(HERE, "check_state.json")
        self.label_rows = []
        self.labels = {}
        self.snap = None
        self.snap_guid = None
        root.title("Archicad: API field checklist")
        root.geometry("1300x680")
        root.attributes("-topmost", True)

        top = ttk.Frame(root)
        top.pack(fill="x", padx=8, pady=4)
        ttk.Label(top, text="Element type:").pack(side="left")
        self.type_var = tk.StringVar()
        self.type_box = ttk.Combobox(top, textvariable=self.type_var, values=list(self.types), width=14, state="readonly")
        self.type_box.pack(side="left", padx=4)
        self.type_box.bind("<<ComboboxSelected>>", lambda e: self.load_type(self.type_var.get()))
        ttk.Label(top, text="Show:").pack(side="left", padx=(12, 0))
        self.filter_var = tk.StringVar(value="All")
        flt = ttk.Combobox(top, textvariable=self.filter_var, state="readonly", width=16,
                           values=["All", "Unchecked", "Needs decision", "Done"])
        flt.pack(side="left", padx=4)
        flt.bind("<<ComboboxSelected>>", lambda e: self.refresh_tree())
        ttk.Label(top, text="Status:").pack(side="left", padx=(12, 0))
        self.sf_vars = {n: tk.BooleanVar(value=False) for n in STATUS_CHOICES}
        self.sf_not = tk.BooleanVar(value=False)
        self.sf_button = ttk.Button(top, text="all", width=26, command=self.toggle_status_window)
        self.sf_button.pack(side="left", padx=4)
        ttk.Label(top, text="Archicad:").pack(side="left", padx=(12, 0))
        self.inst_var = tk.StringVar(value=f"port {PORT}")
        self.inst_box = ttk.Combobox(top, textvariable=self.inst_var, state="readonly", width=34, values=[f"port {PORT}"])
        self.inst_box.pack(side="left", padx=4)
        self.inst_box.bind("<<ComboboxSelected>>", self.pick_instance)
        ttk.Button(top, text="Scan", command=self.scan).pack(side="left")
        ttk.Button(top, text="Expand all", command=lambda: self.set_all_open(True)).pack(side="left", padx=(16, 2))
        ttk.Button(top, text="Collapse all", command=lambda: self.set_all_open(False)).pack(side="left")
        self.instances = {}
        self.progress = tk.StringVar()
        ttk.Label(top, textvariable=self.progress).pack(side="right")

        self.status = tk.StringVar(value="Connecting...")
        ttk.Label(root, textvariable=self.status, foreground="#0050a0").pack(anchor="w", padx=8)

        cols = ("group", "subgroup", "field", "prop_en", "prop_hu", "conf", "status", "final_en", "final_hu", "last")
        heads = {"group": "Group", "subgroup": "Subgroup", "field": "API field", "prop_en": "Proposed label (EN)", "prop_hu": "Proposed label (HU)",
                 "conf": "Conf.", "status": "Status", "final_en": "Final label (EN)", "final_hu": "Final label (HU)",
                 "last": "Last change"}
        widths = (130, 110, 170, 190, 190, 55, 85, 190, 190, 170)
        frame = ttk.Frame(root)
        frame.pack(fill="both", expand=True, padx=8, pady=4)
        self.tree = ttk.Treeview(frame, columns=cols, show="tree headings", selectmode="extended")
        self.tree.heading("#0", text="Group / Subgroup")
        self.tree.column("#0", width=250, stretch=False)
        self.closed = set()          # node ids (groups / subgroups) the user collapsed
        self.tree.bind("<<TreeviewOpen>>", lambda e: self.node_toggled(True))
        self.tree.bind("<<TreeviewClose>>", lambda e: self.node_toggled(False))
        for c, w in zip(cols, widths):
            self.tree.heading(c, text=heads[c])
            self.tree.column(c, width=w)
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.tag_configure("grpnode", background="#dfe6ee", font=("Segoe UI", 9, "bold"))
        self.tree.tag_configure("subnode", background="#eef2f6", font=("Segoe UI", 9, "bold"))
        self.tree.tag_configure("changed", background="#fff2a8")
        self.tree.tag_configure("approved", background="#d8f0d8")
        self.tree.tag_configure("reassigned", background="#d6e6fa")
        self.tree.tag_configure("notgui", background="#e8e8e8")
        self.tree.tag_configure("unclear", background="#f8d8d8")

        ttk.Label(root, justify="left", foreground="gray", wraplength=1260, text=(
            "Change one setting in Archicad and press OK: the row(s) of the field(s) that really changed are selected "
            "(yellow = changed, needs your decision).  Approve proposal = the proposed label is right.  "
            "Set label = you picked another label from the dropdown, or typed your own (asks for the Hungarian text) - applies to all selected rows.  "
            "Not in GUI = the field has no GUI control.  Unclear = come back later.  "
            "The Subgroup column is the GUI section of the row (pre-filled from the proposals); change it with the controls below.")).pack(anchor="w", padx=8)

        bar_u = ttk.Frame(root)
        bar_u.pack(fill="x", padx=8, pady=(4, 0))
        ttk.Label(bar_u, text="Legend:").pack(side="left")
        for color, text in (("#dfe6ee", "group"), ("#eef2f6", "subgroup"), ("#fff2a8", "changed (needs your decision)"),
                            ("#d8f0d8", "approved"), ("#d6e6fa", "reassigned"), ("#e8e8e8", "not in GUI"), ("#f8d8d8", "unclear")):
            sq = tk.Canvas(bar_u, width=14, height=14, highlightthickness=0)
            sq.create_rectangle(0, 0, 13, 13, fill=color, outline="#777")
            sq.pack(side="left", padx=(10, 3))
            ttk.Label(bar_u, text=text).pack(side="left")
        self.top_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(bar_u, text="Always on top", variable=self.top_var,
                        command=lambda: self.root.attributes("-topmost", self.top_var.get())).pack(side="right", padx=6)
        ttk.Button(bar_u, text="Help labels...", command=self.open_help_window).pack(side="right", padx=(0, 6))
        ttk.Button(bar_u, text="Export CSV", command=self.export_csv).pack(side="right")
        ttk.Button(bar_u, text="Copy API field", command=self.copy_field).pack(side="right", padx=6)

        bar = ttk.Frame(root)
        bar.pack(fill="x", padx=8, pady=6)
        ttk.Button(bar, text="Approve proposal", command=self.approve).pack(side="left")
        ttk.Label(bar, text="  or label:").pack(side="left")
        self.lang_var = tk.StringVar(value="EN")
        for lang in ("EN", "HU", "EN+HU"):
            ttk.Radiobutton(bar, text=lang, value=lang, variable=self.lang_var, command=self.rebuild_labels).pack(side="left")
        self.label_var = tk.StringVar()
        self.entry = ttk.Combobox(bar, textvariable=self.label_var, width=44)
        self.entry.pack(side="left", padx=4)
        self.entry.bind("<KeyRelease>", self.filter_labels)
        self.entry.bind("<Return>", lambda e: self.set_label())
        self.entry.bind("<<ComboboxSelected>>", lambda e: self.set_label())
        ttk.Button(bar, text="Set label", command=self.set_label).pack(side="left")
        ttk.Button(bar, text="Not in GUI", command=lambda: self.mark("not in GUI")).pack(side="left", padx=(12, 0))
        ttk.Button(bar, text="Unclear", command=lambda: self.mark("unclear")).pack(side="left", padx=4)
        ttk.Button(bar, text="Reset", command=lambda: self.mark("")).pack(side="left")

        bar_g = ttk.Frame(root)
        bar_g.pack(fill="x", padx=8, pady=(0, 2))
        ttk.Label(bar_g, text="Group of the selected rows:").pack(side="left")
        self.group_var = tk.StringVar()
        self.group_box = ttk.Combobox(bar_g, textvariable=self.group_var, width=30)
        self.group_box.pack(side="left", padx=4)
        self.group_box.bind("<Return>", lambda e: self.set_group())
        self.group_box.bind("<<ComboboxSelected>>", lambda e: self.set_group())
        ttk.Button(bar_g, text="Set group", command=self.set_group).pack(side="left")
        ttk.Button(bar_g, text="Use original", command=self.use_original_group).pack(side="left", padx=4)
        ttk.Label(bar_g, foreground="gray", text="  Pick a group or type a new one; a * after the group = changed by you.").pack(side="left")

        bar2 = ttk.Frame(root)
        bar2.pack(fill="x", padx=8, pady=(0, 6))
        ttk.Label(bar2, text="Subgroup of the selected rows:").pack(side="left")
        self.sub_var = tk.StringVar()
        self.sub_box = ttk.Combobox(bar2, textvariable=self.sub_var, width=26)
        self.sub_box.pack(side="left", padx=4)
        self.sub_box.bind("<Return>", lambda e: self.set_subgroup())
        self.sub_box.bind("<<ComboboxSelected>>", lambda e: self.set_subgroup())
        ttk.Button(bar2, text="Set subgroup", command=self.set_subgroup).pack(side="left")
        ttk.Button(bar2, text="Use proposal", command=self.use_proposed_subgroup).pack(side="left", padx=4)
        ttk.Button(bar2, text="Push to Notion", command=self.push_to_notion).pack(side="right")
        ttk.Label(bar2, foreground="gray", text="  Pick or type a name (CutSurfaces, Outlines, ...); an empty box clears it. "
                                                "* = changed by you. Rows are ordered by Group, then Subgroup.").pack(side="left")

        if self.types:
            first = "Wall" if "Wall" in self.types else next(iter(self.types))
            self.type_var.set(first)
            self.load_type(first)
        self.root.after(300, self.scan)
        self.poll()

    # ---- tables ------------------------------------------------------------------------------------------
    def load_type(self, type_name, fallback_fields=None):
        self.type = type_name
        self.type_var.set(type_name)
        prefix = self.types.get(type_name)
        tdir = layout.tool_dir(prefix) if prefix else HERE
        self.rows, self.by_key = {}, {}
        for r in read_csv(os.path.join(tdir, f"{prefix}_db_coverage_AC28.csv")) if prefix else []:
            self.add_row(r["API Field"], r["Group"], r["Proposed GUI label EN"], r["Proposed GUI label HU"], r["Confidence"])
        for r in read_csv(os.path.join(tdir, f"{prefix}_subgroup_proposal.csv")) if prefix else []:   # proposed Subgroup per row
            if r["API Field"] in self.rows:
                self.rows[r["API Field"]]["sub_prop"] = r["Proposed Subgroup"]
        if not self.rows and fallback_fields:
            for f in fallback_fields:
                self.add_row(f, "(not in table)", "", "", "")
        self.label_rows = [r for r in read_csv(os.path.join(tdir, f"{prefix}_gui_labels_AC28.csv"))
                           if r["Kind"] != "heading" and r["English"].strip() not in ("", "-")] if prefix else []
        self.state = {}
        state_name = prefix or re.sub(r"[^a-z0-9]+", "", type_name.lower())
        self.state_path = os.path.join(tdir, f"{state_name}_check_state.json")
        try:
            with open(self.state_path, encoding="utf-8") as f:
                self.state = json.load(f)
        except (OSError, ValueError):
            pass
        self.resort()
        hw = getattr(self, "help_win", None)
        if hw is not None and hw.win.winfo_exists():
            hw.refresh()
        self.rebuild_labels()
        self.refresh_subgroup_choices()
        self.refresh_group_choices()
        self.refresh_tree()

    def add_row(self, field, group, prop_en, prop_hu, conf):
        self.rows[field] = {"group": group, "prop_en": prop_en, "prop_hu": prop_hu, "conf": conf}
        for k in field_keys(field):
            self.by_key.setdefault(k, []).append(field)

    def st(self, row_id):
        return self.state.setdefault(row_id, {"status": "", "final_en": "", "final_hu": "", "last": "", "custom": False})

    # ---- subgroups ---------------------------------------------------------------------------------------
    def eff_subgroup(self, rid):
        """the Subgroup shown for a row: what you set (even an empty value), otherwise the proposal"""
        s = self.state.get(rid)
        if s is not None and "subgroup" in s:
            return s["subgroup"]
        return self.rows[rid].get("sub_prop", "")

    def resort(self):
        gi = {g: i for i, g in enumerate(GROUPS)}
        self.order = sorted(self.rows, key=lambda i: (gi.get(self.eff_group(i), 99), not self.eff_subgroup(i),
                                                      self.eff_subgroup(i).lower(), not self.rows[i]["prop_en"], i.lower()))

    def known_subgroups(self):
        names = {r.get("sub_prop", "") for r in self.rows.values()} | {s.get("subgroup", "") for s in self.state.values()}
        return sorted(n for n in names if n)

    def refresh_subgroup_choices(self):
        self.sub_box["values"] = self.known_subgroups()

    def set_subgroup(self):
        """Subgroup of the selected rows := the text in the box (an empty box clears it)"""
        ids = self.selected_ids()
        if not ids:
            return
        text = re.sub(r"\s+", "", self.sub_var.get())      # PascalCase like CutSurfaces: no spaces
        for rid in ids:
            s = self.st(rid)
            if text == self.rows[rid].get("sub_prop", ""):
                s.pop("subgroup", None)                      # same as the proposal: nothing to remember
            else:
                s["subgroup"] = text
        self.save_state(); self.resort(); self.refresh_subgroup_choices(); self.refresh_tree()

    def use_proposed_subgroup(self):
        for rid in self.selected_ids():
            self.st(rid).pop("subgroup", None)
        self.save_state(); self.resort(); self.refresh_tree()

    # ---- groups ------------------------------------------------------------------------------------------
    def eff_group(self, rid):
        """the Group shown for a row: what you set, otherwise the original one"""
        s = self.state.get(rid)
        if s is not None and "group" in s:
            return s["group"]
        return self.rows[rid]["group"]

    def known_groups(self):
        names = {"Geometry and Positioning", "Floor Plan and Section", "Model", "Identity / General"}
        names |= {r["group"] for r in self.rows.values()} | {s.get("group", "") for s in self.state.values()}
        names -= {"", "(not in table)"}
        order = {g: i for i, g in enumerate(GROUPS)}
        return sorted(names, key=lambda n: (order.get(n, 99), n.lower()))

    def refresh_group_choices(self):
        self.group_box["values"] = self.known_groups()

    def set_group(self):
        """Group of the selected rows := the text in the box (a row always needs a Group)"""
        text = self.group_var.get().strip()
        if not text:
            messagebox.showinfo("No group", "Pick a group from the list, or type a new one.")
            return
        ids = self.selected_ids()
        if not ids:
            return
        for rid in ids:
            s = self.st(rid)
            if text == self.rows[rid]["group"]:
                s.pop("group", None)                         # same as the original: nothing to remember
            else:
                s["group"] = text
        self.save_state(); self.resort(); self.refresh_group_choices(); self.refresh_tree()

    def use_original_group(self):
        for rid in self.selected_ids():
            self.st(rid).pop("group", None)
        self.save_state(); self.resort(); self.refresh_tree()

    # ---- collapsible groups / subgroups ------------------------------------------------------------------
    def node_ids(self, rid):
        """(group node id, subgroup node id or '') of a row; ids can not clash with API field names"""
        g, sg = self.eff_group(rid), self.eff_subgroup(rid)
        return f"G::{g}", (f"S::{g}::{sg}" if sg else "")

    def label_node(self, node):
        kids = self.tree.get_children(node)
        for k in kids:
            if k.startswith(("G::", "S::")):
                self.label_node(k)
        rows = len(self.leaf_rows(node))
        base = node.split("::")[-1]
        self.tree.item(node, text=f"{base}  ({rows})")

    def leaf_rows(self, node):
        if not node.startswith(("G::", "S::")):
            return [node]
        out = []
        for k in self.tree.get_children(node):
            out += self.leaf_rows(k)
        return out

    def node_toggled(self, opened):
        item = self.tree.focus()
        if item.startswith(("G::", "S::")):
            (self.closed.discard if opened else self.closed.add)(item)

    def set_all_open(self, opened):
        def walk(node):
            if node.startswith(("G::", "S::")):
                self.tree.item(node, open=opened)
                (self.closed.discard if opened else self.closed.add)(node)
                for k in self.tree.get_children(node):
                    walk(k)
        for n in self.tree.get_children():
            walk(n)
        if opened:
            self.closed.clear()          # also forgets collapsed nodes that no longer exist

    # ---- status filter (checklist, optional NOT) ----------------------------------------------------------
    def status_ok(self, status):
        """True when a row with this status passes the status filter (nothing ticked = everything passes)"""
        ticked = {n for n, v in self.sf_vars.items() if v.get()}
        if not ticked:
            return True
        hit = ("(not checked)" if not status else status) in ticked
        return not hit if self.sf_not.get() else hit

    def update_status_button(self):
        ticked = [n for n in STATUS_CHOICES if self.sf_vars[n].get()]
        self.sf_button.config(text=("all" if not ticked else ("NOT " if self.sf_not.get() else "") + ", ".join(ticked)))

    def status_changed(self):
        self.update_status_button()
        self.refresh_tree()

    def clear_status_filter(self):
        for v in self.sf_vars.values():
            v.set(False)
        self.sf_not.set(False)
        self.update_status_button()

    def toggle_status_window(self):
        win = getattr(self, "sf_win", None)
        if win is not None and win.winfo_exists():
            win.destroy()
            return
        self.sf_win = win = tk.Toplevel(self.root)
        win.title("Status filter")
        win.transient(self.root)
        win.attributes("-topmost", True)
        win.resizable(False, False)
        x = self.sf_button.winfo_rootx()
        y = self.sf_button.winfo_rooty() + self.sf_button.winfo_height() + 4
        win.geometry(f"+{x}+{y}")
        ttk.Label(win, text="Show rows with these statuses:").pack(anchor="w", padx=10, pady=(8, 2))
        for n in STATUS_CHOICES:
            ttk.Checkbutton(win, text=n, variable=self.sf_vars[n], command=self.status_changed).pack(anchor="w", padx=18)
        ttk.Separator(win).pack(fill="x", padx=8, pady=6)
        ttk.Checkbutton(win, text="NOT  (hide the ticked statuses instead)", variable=self.sf_not,
                        command=self.status_changed).pack(anchor="w", padx=10)
        row = ttk.Frame(win)
        row.pack(fill="x", padx=10, pady=8)
        ttk.Button(row, text="Clear", command=lambda: (self.clear_status_filter(), self.refresh_tree())).pack(side="left")
        ttk.Button(row, text="Close", command=win.destroy).pack(side="right")

    def refresh_tree(self):
        selected = set(self.tree.selection())
        self.tree.delete(*self.tree.get_children())
        mode = self.filter_var.get()
        for rid in self.order:
            s = self.st(rid)
            status = s["status"]
            if not self.status_ok(status):
                continue
            if mode == "Unchecked" and status:
                continue
            if mode == "Needs decision" and status != "changed":
                continue
            if mode == "Done" and status not in ("approved", "reassigned", "not in GUI"):
                continue
            r = self.rows[rid]
            gnode, snode = self.node_ids(rid)
            if not self.tree.exists(gnode):
                self.tree.insert("", "end", iid=gnode, text=self.eff_group(rid), open=gnode not in self.closed, tags=("grpnode",))
            parent = gnode
            if snode:
                if not self.tree.exists(snode):
                    self.tree.insert(gnode, "end", iid=snode, text=self.eff_subgroup(rid), open=snode not in self.closed, tags=("subnode",))
                parent = snode
            self.tree.insert(parent, "end", iid=rid, tags=(STATUS_TAGS.get(status, ""),),
                             values=(self.eff_group(rid) + ("*" if s.get("group") is not None else ""), self.eff_subgroup(rid) + ("*" if s.get("subgroup") is not None else ""), rid, r["prop_en"], r["prop_hu"], r["conf"], status + (" (custom)" if s.get("custom") else ""),
                                     s["final_en"], s["final_hu"], s["last"]))
        for node in self.tree.get_children():            # show the number of rows next to every group / subgroup
            self.label_node(node)
        keep = [i for i in selected if self.tree.exists(i)]
        if keep:
            self.tree.selection_set(keep)
        done = [s for s in self.state.values() if s["status"] in ("approved", "reassigned", "not in GUI")]
        self.progress.set(f"Checked {len(done)} / {len(self.rows)}   "
                          f"(approved {sum(s['status'] == 'approved' for s in done)}, "
                          f"reassigned {sum(s['status'] == 'reassigned' for s in done)}, "
                          f"not in GUI {sum(s['status'] == 'not in GUI' for s in done)}, "
                          f"unclear {sum(s['status'] == 'unclear' for s in self.state.values())})")

    def save_state(self):
        try:
            with open(self.state_path, "w", encoding="utf-8") as f:
                json.dump(self.state, f, ensure_ascii=False, indent=1)
        except OSError:
            pass

    # ---- label dropdown ----------------------------------------------------------------------------------
    def display_text(self, row):
        lang = self.lang_var.get()
        en, hu = row["English"], row["Hungarian"] or row["English"]
        text = en if lang == "EN" else hu if lang == "HU" else (en if hu == en else f"{en}  |  {hu}")
        return text + ("  (option)" if row["Kind"] == "option" else "")

    def rebuild_labels(self):
        """Dropdown entries in the chosen language; a text shared by several controls gets the control id appended."""
        self.labels = {}
        for row in self.label_rows:
            text = self.display_text(row)
            if text in self.labels:
                text += f'  [{row["Dialog.Control"]}]'
            self.labels.setdefault(text, row)
        self.all_labels = sorted(self.labels, key=fold)
        self.entry["values"] = self.all_labels
        self.label_var.set("")

    def filter_labels(self, event):
        if event.keysym in ("Return", "Up", "Down", "Escape", "Tab"):
            return
        text = fold(self.label_var.get())
        self.entry["values"] = [l for l in self.all_labels if text in fold(l)] if text else self.all_labels

    # ---- actions on the selected rows ---------------------------------------------------------------------
    def selected_ids(self):
        ids = self.selected_rows()
        if not ids:
            messagebox.showinfo("Nothing selected", "Select one or more rows (or a whole group / subgroup) first; a changed field selects its row automatically.")
        return ids

    def selected_rows(self):
        """selected rows; a selected group / subgroup stands for all the rows inside it"""
        ids = []
        for item in self.tree.selection():
            for rid in self.leaf_rows(item):
                if rid not in ids:
                    ids.append(rid)
        return ids

    def approve(self):
        for rid in self.selected_ids():
            r, s = self.rows[rid], self.st(rid)
            if not r["prop_en"]:
                messagebox.showinfo("No proposal", f"'{rid}' has no proposed label - pick one from the dropdown, or use Not in GUI.")
                continue
            s.update(status="approved", final_en=r["prop_en"], final_hu=r["prop_hu"], custom=False)
        self.save_state(); self.refresh_tree()

    def set_label(self):
        """Dropdown entry -> that label; any other typed text -> a custom label (the Hungarian text is asked for)."""
        text = self.label_var.get().strip()
        if not text:
            messagebox.showinfo("No label", "Pick a label from the dropdown, or type your own label first.")
            return
        label = self.labels.get(self.label_var.get())
        ids = self.selected_ids()
        if not ids:
            return
        if label is None:   # custom label typed by hand
            prompt = "Hungarian label for:" + chr(10) * 2 + text + chr(10) * 2 + "(leave empty for none; Cancel = do not set)"
            hu = simpledialog.askstring("Custom label", prompt, parent=self.root)
            if hu is None:
                return
            en, hu, custom = text, hu.strip(), True
        else:
            en, hu, custom = label["English"], label["Hungarian"], False
        for rid in ids:
            r, s = self.rows[rid], self.st(rid)
            same = en == r["prop_en"]
            s.update(status="approved" if same else "reassigned", final_en=en, final_hu=hu, custom=custom and not same)
        self.save_state(); self.refresh_tree()

    def mark(self, status):
        for rid in self.selected_ids():
            s = self.st(rid)
            s.update(status=status, final_en="", final_hu="", custom=False)
        self.save_state(); self.refresh_tree()

    def copy_field(self):
        sel = self.selected_rows()
        if sel:
            self.root.clipboard_clear()
            self.root.clipboard_append(sel[0])

    # ---- push to Notion ------------------------------------------------------------------------------------
    def build_push_plan(self):
        """Compares this tool's checklist with the Notion table (read-only) -> everything a push would change."""
        import notion_push
        prefix = self.types.get(self.type)
        if not prefix or prefix not in notion_push.pnt.DATABASES:
            raise RuntimeError(f"'{self.type}' has no Notion table to push to.")
        db, ds = notion_push.resolve(prefix)
        names, table = notion_push.read_table(ds)
        plan = {"prefix": prefix, "db": db, "ds": ds, "names": names, "changes": [], "warnings": [],
                "missing_columns": [n for n in notion_push.LABEL_COLUMNS if n not in names]}
        for rid in self.order:
            if self.rows[rid]["group"] == "(not in table)":
                continue
            hits = table.get(rid, [])
            if len(hits) != 1:
                plan["warnings"].append(f"{rid}: {'not found in Notion' if not hits else 'API Field is not unique in Notion'} - skipped")
                continue
            row, s = hits[0], self.state.get(rid, {})
            changes = []
            new_sub = self.eff_subgroup(rid)
            if "subgroup" in s:                          # set or cleared by you: replaces the Notion value
                if new_sub != row["subgroup"]:
                    changes.append(("Subgroup", row["subgroup"], new_sub))
            elif new_sub and not row["subgroup"]:        # a proposal only fills an empty Notion cell
                changes.append(("Subgroup", "", new_sub))
            if "group" in s and s["group"] != row["group"]:       # set by you: replaces the Notion value
                changes.append(("Group", row["group"], s["group"]))
            if s.get("status") in ("approved", "reassigned") and (s.get("final_en") or s.get("final_hu")):
                if s["final_en"] != row["en"]:
                    changes.append((notion_push.LABEL_COLUMNS[0], row["en"], s["final_en"]))
                if s["final_hu"] != row["hu"]:
                    changes.append((notion_push.LABEL_COLUMNS[1], row["hu"], s["final_hu"]))
            for column, old, new in changes:
                plan["changes"].append({"rid": rid, "page_id": row["id"], "column": column, "old": old, "new": new, "include": True})
        return plan

    def review_push(self, plan):
        """Modal list of the changes; returns the ones you left ticked, or None on Cancel."""
        dlg = tk.Toplevel(self.root)
        dlg.title(f"Push to Notion - {self.type} Property Reference")
        dlg.geometry("1000x560")
        dlg.transient(self.root)
        dlg.grab_set()
        changes = plan["changes"]
        rows_n = len({c["rid"] for c in changes})
        top = f"{len(changes)} changes in {rows_n} rows of the {self.type} Property Reference table."
        if plan["missing_columns"] and any(c["column"] in plan["missing_columns"] for c in changes):
            top += ("\nFirst the text columns " + " and ".join(f"'{n}'" for n in plan["missing_columns"]) +
                    " will be added to the table (shown after Name).")
        ttk.Label(dlg, text=top, justify="left").pack(anchor="w", padx=10, pady=(10, 4))
        frame = ttk.Frame(dlg)
        frame.pack(fill="both", expand=True, padx=10)
        tree = ttk.Treeview(frame, columns=("push", "field", "column", "old", "new"), show="headings", selectmode="browse")
        for c, h, w in (("push", "Push", 50), ("field", "API field", 260), ("column", "Column", 120),
                        ("old", "Now in Notion", 270), ("new", "Will become", 270)):
            tree.heading(c, text=h)
            tree.column(c, width=w, anchor="center" if c == "push" else "w")
        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        for i, c in enumerate(changes):
            tree.insert("", "end", iid=str(i), values=("[x]", c["rid"], c["column"], c["old"] or "(empty)", c["new"] or "(cleared)"))
        result = {"value": None}
        count = tk.StringVar()

        def refresh_count():
            count.set(f"Push {sum(c['include'] for c in changes)} of {len(changes)} changes")

        def toggle(event=None, item=None):
            item = item or (tree.identify_row(event.y) if event else (tree.selection() or [None])[0])
            if item is None or item == "":
                return
            changes[int(item)]["include"] = not changes[int(item)]["include"]
            tree.set(item, "push", "[x]" if changes[int(item)]["include"] else "[ ]")
            refresh_count()

        def select_all(flag):
            for i, c in enumerate(changes):
                c["include"] = flag
                tree.set(str(i), "push", "[x]" if flag else "[ ]")
            refresh_count()

        tree.bind("<Double-1>", toggle)
        tree.bind("<space>", lambda e: toggle(item=(tree.selection() or [None])[0]))
        notes = ["Name and Name checked are never changed. Group and Subgroup in Notion are only replaced when you set them yourself here (a Subgroup proposal only fills an empty cell).",
                 "Double-click a row (or press Space) to include / exclude it.  A backup of the old values is saved before writing."]
        if plan["warnings"]:
            notes.append(f"{len(plan['warnings'])} row(s) skipped: " + "; ".join(plan["warnings"][:3]) + (" ..." if len(plan["warnings"]) > 3 else ""))
        ttk.Label(dlg, text="\n".join(notes), foreground="gray", justify="left", wraplength=960).pack(anchor="w", padx=10, pady=4)
        btns = ttk.Frame(dlg)
        btns.pack(fill="x", padx=10, pady=(0, 10))
        ttk.Button(btns, text="Select all", command=lambda: select_all(True)).pack(side="left")
        ttk.Button(btns, text="Select none", command=lambda: select_all(False)).pack(side="left", padx=4)
        ttk.Label(btns, textvariable=count).pack(side="left", padx=16)
        ttk.Button(btns, text="Cancel", command=dlg.destroy).pack(side="right")

        def go():
            result["value"] = [c for c in changes if c["include"]]
            dlg.destroy()

        ttk.Button(btns, text="Push to Notion", command=go).pack(side="right", padx=6)
        refresh_count()
        self.root.wait_window(dlg)
        return result["value"]

    def push_to_notion(self):
        """Button: compare with Notion, show the list of changes, write only after you confirm."""
        import notion_push
        self.root.config(cursor="watch")
        self.status.set("Reading the Notion table...")
        self.root.update()
        try:
            plan = self.build_push_plan()
        except Exception as e:
            self.root.config(cursor="")
            messagebox.showerror("Push to Notion", f"Could not read Notion:\n\n{e}")
            return
        self.root.config(cursor="")
        if not plan["changes"]:
            note = ""
            if plan["warnings"]:
                note = f"\n\n{len(plan['warnings'])} row(s) were skipped:\n" + "\n".join(plan["warnings"][:5])
            messagebox.showinfo("Push to Notion", f"Notion is already up to date for {self.type}: nothing to push.{note}")
            self.status.set(f"Notion is up to date for {self.type}.")
            return
        chosen = self.review_push(plan)
        if not chosen:
            self.status.set("Push cancelled - nothing was written.")
            return
        # backup of the old values first, then write
        stamp = time.strftime("%Y%m%d_%H%M%S")
        backup = os.path.join(layout.tool_dir(plan["prefix"]), f"{plan['prefix']}_notion_push_backup_{stamp}.json")
        with open(backup, "w", encoding="utf-8") as f:
            json.dump([{k: c[k] for k in ("page_id", "rid", "column", "old", "new")} for c in chosen], f, ensure_ascii=False, indent=1)
        self.root.config(cursor="watch")
        done, errors = 0, []
        try:
            if any(c["column"] in plan["missing_columns"] for c in chosen):
                self.status.set("Adding the label columns to the Notion table...")
                self.root.update()
                notion_push.add_label_columns(plan["db"], plan["ds"], plan["names"])
            by_page = {}
            for c in chosen:
                by_page.setdefault(c["page_id"], []).append(c)
            for n, (page_id, items) in enumerate(by_page.items(), 1):
                kw = {}
                for c in items:
                    if c["column"] == "Group":
                        kw["group"] = c["new"]
                    elif c["column"] == "Subgroup":
                        kw["subgroup"] = c["new"]
                    elif c["column"] == notion_push.LABEL_COLUMNS[0]:
                        kw["en"] = c["new"]
                    else:
                        kw["hu"] = c["new"]
                try:
                    notion_push.update_row(page_id, **kw)
                    done += len(items)
                except Exception as e:
                    errors.append(f"{items[0]['rid']}: {e}")
                self.status.set(f"Pushing to Notion... {n} / {len(by_page)} rows")
                self.root.update()
        except Exception as e:
            errors.append(str(e))
        self.root.config(cursor="")
        self.status.set(f"Pushed {done} of {len(chosen)} changes to Notion" + (f" ({len(errors)} errors)" if errors else "") + ".")
        report = f"Pushed {done} of {len(chosen)} changes to the {self.type} Property Reference table."
        if errors:
            report += "\n\nErrors:\n" + "\n".join(errors[:5])
        messagebox.showinfo("Push to Notion", report + f"\n\nBackup of the old values:\n{backup}")

    def open_help_window(self):
        """the window with the labels of Graphisoft's help pages (EN + HU) to assign to API fields"""
        import help_view
        win = getattr(self, "help_win", None)
        if win is not None and win.win.winfo_exists():
            win.refresh()
            win.win.lift()
        else:
            self.help_win = help_view.HelpWindow(self)

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=f"{self.type}_field_check.csv")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["Element type", "Group", "Original Group", "Proposed Subgroup", "Subgroup", "API field", "Proposed EN", "Proposed HU", "Confidence", "Status",
                        "Final label EN", "Final label HU", "Custom label", "Last change"])
            for rid in self.order:
                r, s = self.rows[rid], self.st(rid)
                w.writerow([self.type, self.eff_group(rid), r["group"], r.get("sub_prop", ""), self.eff_subgroup(rid), rid, r["prop_en"], r["prop_hu"], r["conf"], s["status"],
                            s["final_en"], s["final_hu"], "yes" if s.get("custom") else "", s["last"]])

    # ---- watching Archicad ---------------------------------------------------------------------------------
    def on_changes(self, changes):
        stamp = time.strftime("%H:%M:%S")
        touched = []
        changes = dict(changes)
        raw = changes.pop("raw.bytes", None)               # whole struct: only the reserved (filler) bytes are interesting
        changes.pop("raw.layout", None)
        if raw is not None:
            try:
                text = reserved_byte_changes(raw[0], raw[1], getattr(self, "raw_layout", ""))
                members = changed_members(raw[0], raw[1], getattr(self, "raw_layout", ""))
                self.raw_note = ("Struct bytes changed in: " + ", ".join(members)) if members else "Struct bytes: no change"
                if members == ["head"]:
                    self.raw_note += "  (only the header, i.e. the modification stamp - nothing in the wall settings changed)"
                if text:
                    self.raw_note += "  -> RESERVED bytes changed, see the 'reserved bytes' row"
            except Exception:
                text = ""
            if text:
                rid = "reserved bytes"
                if rid not in self.rows:
                    self.add_row(rid, "(not in table)", "", "", "")
                    self.order.append(rid)
                s = self.st(rid)
                s["last"] = f"{stamp}  {text}"
                s["status"] = "changed" if s["status"] in ("", "unclear", "changed") else s["status"]
                touched.append(rid)
        for name, (old, new) in changes.items():
            if name in IGNORED:
                continue
            rids = lookup_rows(self.by_key, name)
            if not rids:
                self.add_row(name, "(not in table)", "", "", "")
                self.order.append(name)
                rids = [name]
            for rid in rids:
                s = self.st(rid)
                keys = field_keys(rid)
                label = ""
                if name not in keys:                       # a member of a struct row, e.g. begC.x -> "x"
                    label = next((name[len(k) + 1:] for k in keys if name.startswith(k + ".")), name.split(".")[-1])
                text = (f"{label}: " if label else "") + f"{show(old, name)} -> {show(new, name)}"
                if rid in touched:                         # several members of one row changed together
                    s["last"] = s["last"] + "   |   " + text
                else:
                    s["last"] = f"{stamp}  {text}"
                if s["status"] in ("", "unclear", "changed"):
                    s["status"] = "changed"
                if rid not in touched:
                    touched.append(rid)
        if not touched:
            if raw is not None and getattr(self, "raw_note", ""):
                self.status.set("Changed: " + self.raw_note)
            return
        self.save_state()
        self.filter_var.set("All")
        self.clear_status_filter()
        for rid in touched:
            self.closed.difference_update(n for n in self.node_ids(rid) if n)
        self.refresh_tree()
        self.tree.selection_set(touched)
        self.tree.see(touched[0])
        self.status.set(f"Changed: {', '.join(touched[:6])}{' ...' if len(touched) > 6 else ''}  -> approve the proposal or pick the right label.")

    def scan(self):
        """finds the running Archicad instances (ports 19723-19742) and lists them; picks one that can read the fields"""
        self.status.set("Scanning for Archicad instances...")
        self.root.update()
        found = scan_instances()
        self.instances = {}
        self.sources = {}
        for port, desc, source in found:
            key = f"{port} - {desc}" + (f"  ({source})" if source else "  (cannot read fields!)")
            self.instances[key] = port
            self.sources[port] = source
        self.inst_box["values"] = list(self.instances)
        if not found:
            self.status.set("No Archicad answered on ports 19723-19742 (is it running with the Tapir add-on?).")
            return
        good = [k for k, p in self.instances.items() if self.sources.get(p)]
        current = [k for k, p in self.instances.items() if p == PORT]
        choice = (current if current and current[0] in good else good or current or list(self.instances))[0]
        self.inst_var.set(choice)
        self.pick_instance()

    def pick_instance(self, event=None):
        global PORT
        PORT = self.instances.get(self.inst_var.get(), PORT)
        self.snap = None
        self.source = getattr(self, "sources", {}).get(PORT)
        self.status.set(f"Using the Archicad on port {PORT}" + (f", reading with {self.source}." if self.source else
                        ".  WARNING: its Tapir has neither GetElementFields (Archicad 29/30, Tapir 3.x) nor DumpRawElementFields (our AC28 build)."))

    def poll(self):
        try:
            if getattr(self, "source", None) is None:            # no instance picked yet, or it answered nothing at the scan
                self.source = field_reader.probe(run_tapir)
            etype, fields, guid = field_reader.read_selected(run_tapir, self.source)
            self.raw_layout = fields.get("raw.layout", "")
            table_type = title_for_dump_type(self.types, etype)
            if table_type != self.type and etype != self.type:
                known = table_type in self.types
                self.load_type(table_type if known else etype, list(fields))
            if self.snap is None or guid != self.snap_guid:
                self.snap, self.snap_guid = fields, guid  # another element selected: new baseline, no changes
            else:
                changes = field_reader.changes_between(self.snap, fields)
                self.snap = fields
                if changes:
                    self.on_changes(changes)
            if not self.status.get().startswith("Changed"):
                self.status.set(f"Watching {etype}: {len(fields)} fields ({self.source}). Last check {time.strftime('%H:%M:%S')}")
        except field_reader.NoSelection:
            self.snap = None
            self.status.set("Select one element in Archicad.")
        except Exception as e:
            if "modal dialog" in str(e):
                self.status.set("A dialog is open in Archicad - press OK there; changes appear after it closes.")
            else:
                self.status.set(f"Error: {e}")
        self.root.after(POLL_MS, self.poll)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
