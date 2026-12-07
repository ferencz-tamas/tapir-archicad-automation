"""
watch_raw_fields_gui.pyw - find the native API struct field behind a setting in the Archicad GUI.

Needs the developer-only Tapir command DumpRawElementFields (Developer Commands group) in the loaded
Add-On. It returns EVERY member of the selected element's raw API struct (e.g. API_WallType), also those
GetDetailsOfElements does not expose.

Workflow: select one element, change ONE setting in its settings dialog, press OK. The rows that changed
appear (API field, old, new). Type the label you changed in the GUI into "GUI label" and press Enter to
tag the selected rows. "Export CSV" saves API field + GUI label + old/new for your notes / the Notion DB.

The "GUI label" dropdown is filled from a label table (default wall_gui_labels_AC28.csv next to this
script): type to filter, pick the label you just changed, press Enter / Tag. The row then shows the field
the table PROPOSED for that label and whether it matches the field that really changed.

Usage: pythonw watch_raw_fields_gui.pyw [port] [labels.csv]      (default 19723, wall_gui_labels_AC28.csv)
"""

import csv
import json
import os
import re
import sys
import time
import tkinter as tk
import unicodedata
import urllib.request
from tkinter import filedialog, ttk

HOST = "127.0.0.1"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 19723
POLL_MS = 700
LABELS_CSV = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "wall_gui_labels_AC28.csv")


def load_labels(path):
    """label table -> list of rows. Headings and rows without an English text are skipped."""
    rows = []
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if r["Kind"] != "heading" and r["English"].strip() not in ("", "-"):
                    rows.append(r)
    except OSError:
        pass
    return rows


def fold(text):
    """lower-case and accent-insensitive, so 'szint' also finds 'színtű' and 'Falkontur' finds 'Falkontúr'."""
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))


def proposed_fields(proposal):
    return {x.strip() for x in re.split(r"\s*/\s*", proposal) if x.strip()}


def run_tapir(command, parameters=None):
    body = {
        "command": "API.ExecuteAddOnCommand",
        "parameters": {
            "addOnCommandId": {"commandNamespace": "TapirCommand", "commandName": command},
            "addOnCommandParameters": parameters or {},
        },
    }
    req = urllib.request.Request(f"http://{HOST}:{PORT}", json.dumps(body).encode("utf8"),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
    if not data.get("succeeded"):
        raise RuntimeError(data.get("error", {}).get("message", "command failed"))
    result = data["result"]["addOnCommandResponse"]
    if "error" in result:
        raise RuntimeError(result["error"].get("message", "command failed"))
    return result


def show(value):
    """Hex blobs (structs/arrays) also get their little-endian integer reading when they are <= 8 bytes."""
    if isinstance(value, str) and value.startswith("hex:"):
        raw = bytes.fromhex(value[4:])
        if 0 < len(raw) <= 8:
            return f"{value}  (int {int.from_bytes(raw, 'little', signed=True)})"
    return value


class App:
    def __init__(self, root):
        self.root = root
        self.snap = None
        self.type = None
        root.title("Archicad: raw API field watcher")
        root.geometry("1000x560")

        self.status = tk.StringVar(value="Connecting...")
        ttk.Label(root, textvariable=self.status).pack(anchor="w", padx=8, pady=4)

        self.rows = load_labels(LABELS_CSV)
        self.labels = {}
        cols = ("field", "label", "label_hu", "proposed", "match", "old", "new", "time")
        self.tree = ttk.Treeview(root, columns=cols, show="headings", selectmode="extended")
        for c, w in zip(cols, (140, 200, 200, 140, 70, 150, 150, 60)):
            self.tree.heading(c, text={"field": "API field", "label": "GUI label (EN)", "label_hu": "GUI label (HU)", "proposed": "Proposed field", "match": "Match"}.get(c, c.capitalize()))
            self.tree.column(c, width=w)
        self.tree.pack(fill="both", expand=True, padx=8)
        ttk.Label(root, justify="left", foreground="gray", text=(
            "Match (after tagging):  ok = the field that really changed is the one the label table proposed  |  "
            "differs = a different field changed than proposed (wrong proposal, or the setting changes several fields)  |  "
            "none = the label has no proposed field (not in this struct, or no proposal yet)  |  empty = not tagged yet"),
            wraplength=960).pack(anchor="w", padx=8, pady=(2, 0))

        bar = ttk.Frame(root)
        bar.pack(fill="x", padx=8, pady=6)
        ttk.Label(bar, text="GUI label:").pack(side="left")
        self.lang_var = tk.StringVar(value="EN")
        for lang in ("EN", "HU", "EN+HU"):
            ttk.Radiobutton(bar, text=lang, value=lang, variable=self.lang_var,
                            command=self.rebuild_labels).pack(side="left")
        self.label_var = tk.StringVar()
        self.entry = ttk.Combobox(bar, textvariable=self.label_var, width=48)
        self.entry.pack(side="left", padx=6)
        self.entry.bind("<KeyRelease>", self.filter_labels)
        self.entry.bind("<Return>", lambda e: self.tag_rows())
        self.entry.bind("<<ComboboxSelected>>", lambda e: self.tag_rows())
        self.rebuild_labels()
        ttk.Button(bar, text="Tag", command=self.tag_rows).pack(side="left")
        ttk.Button(bar, text="Copy API field", command=self.copy_field).pack(side="left", padx=6)
        self.top_var = tk.BooleanVar(value=True)
        root.attributes("-topmost", True)
        ttk.Checkbutton(bar, text="Always on top", variable=self.top_var,
                        command=lambda: self.root.attributes("-topmost", self.top_var.get())).pack(side="right", padx=6)
        ttk.Button(bar, text="Export CSV", command=self.export_csv).pack(side="right")
        ttk.Button(bar, text="Clear", command=lambda: self.tree.delete(*self.tree.get_children())).pack(side="right", padx=6)
        self.poll()

    def display_text(self, row):
        lang = self.lang_var.get()
        en, hu = row["English"], row["Hungarian"] or row["English"]
        text = en if lang == "EN" else hu if lang == "HU" else (en if hu == en else f"{en}  |  {hu}")
        return text + ("  (option)" if row["Kind"] == "option" else "")

    def rebuild_labels(self):
        """Dropdown entries in the chosen language; a text shared by several controls gets the control id appended."""
        self.labels = {}
        for row in self.rows:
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

    def tag_rows(self):
        text = self.label_var.get()
        row = self.labels.get(text)
        for item in self.tree.selection():
            field = self.tree.set(item, "field")
            self.tree.set(item, "label", row["English"] if row else text)
            self.tree.set(item, "label_hu", row["Hungarian"] if row else "")
            if row:
                proposed = row["Proposed API field"]
                self.tree.set(item, "proposed", proposed)
                self.tree.set(item, "match", "ok" if field in proposed_fields(proposed) else ("differs" if proposed else "none"))

    def copy_field(self):
        sel = self.tree.selection()
        if sel:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.tree.set(sel[0], "field"))

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=f"{self.type or 'element'}_fields.csv")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["Element type", "API field", "GUI label EN", "GUI label HU", "Proposed field", "Match", "Old", "New"])
            for item in reversed(self.tree.get_children()):
                v = self.tree.item(item)["values"]
                w.writerow([self.type, *v[:7]])

    def poll(self):
        try:
            res = run_tapir("DumpRawElementFields")
            fields = res["fields"]
            if self.snap is None or res["type"] != self.type or fields.keys() != self.snap.keys():
                self.type, self.snap = res["type"], fields
            else:
                stamp = time.strftime("%H:%M:%S")
                for name, new in fields.items():
                    old = self.snap[name]
                    if old != new:
                        self.tree.insert("", 0, values=(name, "", "", "", "", show(old), show(new), stamp))
                self.snap = fields
            self.status.set(f"Watching {self.type}: {len(self.snap)} fields. Last check {time.strftime('%H:%M:%S')}")
        except Exception as e:
            self.snap = None if "Pass an elementId" in str(e) else self.snap
            if "modal dialog" in str(e):
                self.status.set("A dialog is open in Archicad - press OK there; changes appear after it closes.")
            else:
                self.status.set(f"Error: {e}")
        self.root.after(POLL_MS, self.poll)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
