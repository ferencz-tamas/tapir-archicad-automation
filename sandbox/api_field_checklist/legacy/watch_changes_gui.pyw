"""
watch_changes_gui.py - Show which API field changes when you change a setting in the Archicad GUI.

Usage: select ONE element in Archicad, run this script, then change a setting in the element's
settings dialog (press OK/Apply - Archicad only commits the value then) or in the Info Box.
Every field that changed is listed with its API path, old value and new value.

It polls Tapir's GetSelectedElements + GetDetailsOfElements + GetGDLParametersOfElements, flattens
the JSON into "path -> value" pairs and diffs against the previous snapshot.
Double-click a row (or use the button) to copy the path to the clipboard.

Port: Tapir listens on 19723 (+N for further Archicad instances); change PORT or pass it as argv[1].
"""

import json
import re
import sys
import time
import tkinter as tk
import urllib.request
from tkinter import ttk

HOST = "127.0.0.1"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 19723
POLL_MS = 700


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


def flatten(value, path="", out=None):
    """JSON -> {path: leaf}. List items that have a 'name' are keyed by it (GDL parameters)."""
    if out is None:
        out = {}
    if isinstance(value, dict):
        for k, v in value.items():
            flatten(v, f"{path}.{k}" if path else k, out)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            key = v["name"] if isinstance(v, dict) and "name" in v else str(i)
            flatten(v, f"{path}[{key}]", out)
    else:
        out[path] = value
    return out


def take_snapshot():
    elements = run_tapir("GetSelectedElements")["elements"]
    if not elements:
        return None, "Select at least one element."
    snap = {}
    details = run_tapir("GetDetailsOfElements", {"elements": elements})["detailsOfElements"]
    try:
        gdl = run_tapir("GetGDLParametersOfElements", {"elements": elements})["gdlParametersOfElements"]
    except Exception:
        gdl = None  # not every element type has GDL parameters
    for i, el in enumerate(elements):
        tag = el["elementId"]["guid"][:8]
        flatten(details[i], f"{tag}.details", snap)
        if gdl:
            flatten(gdl[i], f"{tag}.gdlParameters", snap)
    return (frozenset(e["elementId"]["guid"] for e in elements), snap), None


def describe(path):
    """'609B3B86.details.details.buildingMaterialId.guid' -> (API field, Set-command path)."""
    rel = path.split(".", 1)[1] if "." in path else path
    if rel.endswith(".guid"):
        rel = rel[:-5]  # reference objects {"guid": ...}: the field is the object itself
    m = re.search(r"gdlParameters\[(.+?)\]", rel)
    if m:
        return m.group(1), f"SetGDLParametersOfElements: gdlParameters[name={m.group(1)}].value"
    if rel.startswith("details.details."):
        f = rel[len("details.details."):]
        return f.split(".")[0], f"SetDetailsOfElements: details.typeSpecificDetails.{f}"
    if rel.startswith("details."):
        f = rel[len("details."):]
        return f.split(".")[0], f"SetDetailsOfElements: details.{f}"
    return rel, rel


class App:
    def __init__(self, root):
        self.root = root
        self.guid = None
        self.snap = {}
        root.title("Archicad: what field did I change?")
        root.geometry("900x520")

        self.status = tk.StringVar(value="Connecting...")
        ttk.Label(root, textvariable=self.status).pack(anchor="w", padx=8, pady=4)

        cols = ("field", "setpath", "old", "new")
        self.tree = ttk.Treeview(root, columns=cols, show="headings")
        for c, w in zip(cols, (170, 330, 190, 190)):
            self.tree.heading(c, text={"field": "API field", "setpath": "Path for Set command"}.get(c, c.capitalize()))
            self.tree.column(c, width=w)
        self.tree.pack(fill="both", expand=True, padx=8)
        self.tree.bind("<Double-1>", lambda e: self.copy_path())

        bar = ttk.Frame(root)
        bar.pack(fill="x", padx=8, pady=6)
        ttk.Button(bar, text="Copy API field", command=self.copy_path).pack(side="left")
        ttk.Button(bar, text="Clear list", command=lambda: self.tree.delete(*self.tree.get_children())).pack(side="left", padx=6)
        self.poll()

    def copy_path(self):
        sel = self.tree.selection()
        if sel:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.tree.item(sel[0])["values"][0])

    def poll(self):
        try:
            result, msg = take_snapshot()
            if result is None:
                self.status.set(msg)
                self.guid = None
            else:
                guid, snap = result
                if guid != self.guid:
                    self.guid, self.snap = guid, snap
                    self.status.set(f"Watching {len(guid)} element(s), {len(snap)} fields - change something in Archicad.")
                else:
                    self.status.set(f"Watching {len(guid)} element(s), {len(snap)} fields. Last check: {time.strftime('%H:%M:%S')}")
                    for path in sorted(set(snap) | set(self.snap)):
                        old, new = self.snap.get(path, "<none>"), snap.get(path, "<none>")
                        if old != new:
                            self.tree.insert("", 0, values=(*describe(path), old, new))
                    self.snap = snap
        except Exception as e:
            if "modal dialog" in str(e):
                self.status.set("A dialog is open in Archicad - press OK/Apply there; changes will appear after it closes.")
            else:
                self.status.set(f"Error: {e}")
        self.root.after(POLL_MS, self.poll)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
