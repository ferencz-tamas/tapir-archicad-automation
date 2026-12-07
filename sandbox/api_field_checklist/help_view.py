"""
help_view.py - the "Help labels" window of the API field checklist.

Lists the labels read from Graphisoft's help pages for the open tool (<prefix>_help_proposal.csv + <prefix>_help_unmatched.csv:
panel, English label, Hungarian label, screenshots) and lets you decide which API field (= row of the Notion table) each label belongs to:
confirm the suggestion, pick another field, or skip the label. Decisions are saved in <prefix>_help_state.json (tool folder).
"Push to Notion" writes only the CONFIRMED labels into the _HELP columns of their rows (after the usual list of changes);
a backup of the old values is saved first. Name, Name checked and the original GUI label / Group / Subgroup columns are never touched.
"""

import csv
import json
import os
import re
import time
import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk

import help_write as hw
import layout
import notion_push as np

STATE_TAGS = {"confirmed": "ok", "suggested": "sug", "skipped": "skip", "unassigned": "none"}
SEP = "  —  "


class HelpWindow:
    def __init__(self, app):
        self.app = app
        self.win = tk.Toplevel(app.root)
        self.win.title("Help labels (Archicad help EN + HU)")
        self.win.geometry("1320x640+40+40")
        self.win.attributes("-topmost", True)
        self.items, self.state, self.fields = [], {}, []
        self.prefix = None
        self.build_ui()
        self.refresh()

    # ---- UI ---------------------------------------------------------------------------------------------------
    def build_ui(self):
        w = self.win
        top = ttk.Frame(w)
        top.pack(fill="x", padx=8, pady=6)
        self.title_var = tk.StringVar()
        ttk.Label(top, textvariable=self.title_var, font=("Segoe UI", 10, "bold")).pack(side="left")
        ttk.Label(top, text="   Show:").pack(side="left")
        self.filter_var = tk.StringVar(value="All")
        fl = ttk.Combobox(top, textvariable=self.filter_var, state="readonly", width=12, values=["All", "suggested", "confirmed", "skipped", "unassigned"])
        fl.pack(side="left", padx=4)
        fl.bind("<<ComboboxSelected>>", lambda e: self.fill())
        ttk.Label(top, text="Search:").pack(side="left", padx=(10, 0))
        self.search_var = tk.StringVar()
        se = ttk.Entry(top, textvariable=self.search_var, width=24)
        se.pack(side="left", padx=4)
        se.bind("<KeyRelease>", lambda e: self.fill())
        self.progress = tk.StringVar()
        ttk.Label(top, textvariable=self.progress).pack(side="right")

        cols = ("state", "group", "en", "hu", "hustatus", "sugg", "chosen", "shot")
        heads = {"state": "State", "group": "Group (help)", "en": "Label EN (help)", "hu": "Label HU (help)", "hustatus": "HU source",
                 "sugg": "Suggested field", "chosen": "Chosen field", "shot": "Screenshot"}
        frame = ttk.Frame(w)
        frame.pack(fill="both", expand=True, padx=8)
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="extended")
        for c, width in zip(cols, (90, 150, 230, 230, 110, 190, 190, 130)):
            self.tree.heading(c, text=heads[c])
            self.tree.column(c, width=width)
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self.tree.tag_configure("ok", background="#d8f0d8")
        self.tree.tag_configure("sug", background="#fff2a8")
        self.tree.tag_configure("skip", background="#e8e8e8")
        self.tree.tag_configure("none", background="#f8d8d8")
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.show_detail())

        self.detail = tk.Text(w, height=4, wrap="word", font=("Segoe UI", 9), relief="flat", bg="#fafafa")
        self.detail.pack(fill="x", padx=8, pady=4)
        ttk.Label(w, foreground="gray", justify="left", wraplength=1280, text=(
            "yellow = suggested (not decided), green = confirmed, grey = skipped, red = no field.  Confirm / Set field / Skip apply to all selected labels.  "
            "Only CONFIRMED labels are pushed. A label of the help that is not a setting of our table (values like 'Infinite', texts) should be Skipped.")).pack(anchor="w", padx=8)

        bar = ttk.Frame(w)
        bar.pack(fill="x", padx=8, pady=6)
        ttk.Button(bar, text="Confirm suggestion", command=self.confirm).pack(side="left")
        ttk.Label(bar, text="   or field:").pack(side="left")
        self.field_var = tk.StringVar()
        self.field_box = ttk.Combobox(bar, textvariable=self.field_var, width=52)
        self.field_box.pack(side="left", padx=4)
        self.field_box.bind("<KeyRelease>", self.filter_fields)
        self.field_box.bind("<Return>", lambda e: self.set_field())
        self.field_box.bind("<<ComboboxSelected>>", lambda e: self.set_field())
        ttk.Button(bar, text="Set field", command=self.set_field).pack(side="left")
        ttk.Button(bar, text="Skip", command=lambda: self.mark("skipped")).pack(side="left", padx=(10, 2))
        ttk.Button(bar, text="Reset", command=lambda: self.mark("reset")).pack(side="left")
        ttk.Button(bar, text="Open screenshot EN", command=lambda: self.open_shot("EN")).pack(side="left", padx=(14, 2))
        ttk.Button(bar, text="HU", command=lambda: self.open_shot("HU")).pack(side="left")
        ttk.Button(bar, text="Open help page", command=self.open_page).pack(side="left", padx=4)
        bar2 = ttk.Frame(w)
        bar2.pack(fill="x", padx=8, pady=(0, 8))
        ttk.Button(bar2, text="Confirm all shown suggestions", command=self.confirm_all).pack(side="left")
        ttk.Button(bar2, text="Reload", command=self.refresh).pack(side="left", padx=6)
        ttk.Button(bar2, text="Push confirmed labels to Notion", command=self.push).pack(side="right")

    # ---- data -------------------------------------------------------------------------------------------------
    def refresh(self):
        app = self.app
        self.prefix = app.types.get(app.type)
        self.items, self.state, self.fields = [], {}, []
        self.title_var.set(f"{app.type}")
        if not self.prefix:
            self.progress.set("this tool has no table")
            self.fill()
            return
        tdir = layout.tool_dir(self.prefix)
        seen = {}
        for fname in (f"{self.prefix}_help_proposal.csv", f"{self.prefix}_help_unmatched.csv"):
            path = os.path.join(tdir, fname)
            if not os.path.exists(path):
                continue
            for r in csv.DictReader(open(path, encoding="utf-8-sig")):
                if not (r.get("Label EN (help)") or r.get("Group (help)")):
                    continue
                key = f"{r.get('Label EN (help)', '')}|{r.get('Group (help)', '')}|{r.get('API Field (ours)', '')}|{r.get('Source', '')}"
                seen[key] = seen.get(key, 0) + 1
                r["id"] = key + (f"#{seen[key]}" if seen[key] > 1 else "")
                self.items.append(r)
        rows = os.path.join(tdir, f"{self.prefix}_notion_rows.txt")
        if os.path.exists(rows):
            for line in open(rows, encoding="utf8").read().splitlines():
                bits = line.split("|")
                if len(bits) >= 2 and bits[0].strip():
                    self.fields.append(f"{bits[0]}{SEP}{bits[1]}")
        self.field_box["values"] = self.fields
        try:
            self.state = json.load(open(os.path.join(tdir, f"{self.prefix}_help_state.json"), encoding="utf-8"))
        except (OSError, ValueError):
            self.state = {}
        self.fill()

    def save(self):
        if self.prefix:
            with open(os.path.join(layout.tool_dir(self.prefix), f"{self.prefix}_help_state.json"), "w", encoding="utf-8") as f:
                json.dump(self.state, f, ensure_ascii=False, indent=1)

    def eff(self, it):
        """(state, field) of an item: your decision, else the suggestion"""
        s = self.state.get(it["id"])
        if s:
            return s.get("state", ""), s.get("field", "")
        sug = it.get("API Field (ours)", "")
        return ("suggested", sug) if sug else ("unassigned", "")

    def fill(self):
        self.tree.delete(*self.tree.get_children())
        flt, text = self.filter_var.get(), self.search_var.get().lower()
        counts = {"confirmed": 0, "suggested": 0, "skipped": 0, "unassigned": 0}
        for i, it in enumerate(self.items):
            st, field = self.eff(it)
            counts[st] = counts.get(st, 0) + 1
            if flt != "All" and st != flt:
                continue
            if text and text not in (it.get("Label EN (help)", "") + it.get("Label HU (help)", "") + it.get("Group (help)", "") + field).lower():
                continue
            sug = it.get("API Field (ours)", "")
            sug_txt = (sug + (f"  ({it['Match']})" if it.get("Match") else "")) if sug else (it.get("Match", "") or "")
            self.tree.insert("", "end", iid=str(i), tags=(STATE_TAGS.get(st, "none"),),
                             values=(st, it.get("Group (help)", ""), it.get("Label EN (help)", ""), it.get("Label HU (help)", ""), it.get("HU status", ""),
                                     sug_txt, field, it.get("Screenshot", "")))
        self.progress.set(f"{len(self.items)} labels:  confirmed {counts['confirmed']}, suggested {counts['suggested']}, skipped {counts['skipped']}, no field {counts['unassigned']}")

    def selected(self):
        return [self.items[int(i)] for i in self.tree.selection()]

    def show_detail(self):
        sel = self.selected()
        self.detail.delete("1.0", "end")
        if sel:
            it = sel[0]
            self.detail.insert("end", f"{it.get('Label EN (help)', '')}  |  {it.get('Label HU (help)', '')}   [{it.get('HU status', '')}]\n"
                                      f"Group: {it.get('Group (help)', '')}" + (f"   Subgroup: {it['Subgroup (help)']}" if it.get("Subgroup (help)") else "") +
                               f"\nSource: {it.get('Source', '')}")

    def need_selection(self):
        sel = self.selected()
        if not sel:
            messagebox.showinfo("Nothing selected", "Select one or more labels first.", parent=self.win)
        return sel

    # ---- decisions --------------------------------------------------------------------------------------------
    def confirm(self):
        for it in self.need_selection():
            st, field = self.eff(it)
            if not field:
                messagebox.showinfo("No field", f"'{it.get('Label EN (help)', '')}' has no suggested field - pick one in the list, or Skip it.", parent=self.win)
                continue
            self.state[it["id"]] = {"state": "confirmed", "field": field}
        self.save()
        self.fill()

    def set_field(self):
        field = self.field_var.get().split(SEP)[0].strip()
        if field not in {f.split(SEP)[0] for f in self.fields}:
            messagebox.showinfo("Pick a field", "Choose a field from the list (type to filter).", parent=self.win)
            return
        for it in self.need_selection():
            self.state[it["id"]] = {"state": "confirmed", "field": field}
        self.save()
        self.fill()

    def mark(self, what):
        for it in self.need_selection():
            if what == "reset":
                self.state.pop(it["id"], None)
            else:
                self.state[it["id"]] = {"state": what, "field": ""}
        self.save()
        self.fill()

    def confirm_all(self):
        n = 0
        for iid in self.tree.get_children():
            it = self.items[int(iid)]
            st, field = self.eff(it)
            if st == "suggested" and field:
                self.state[it["id"]] = {"state": "confirmed", "field": field}
                n += 1
        self.save()
        self.fill()
        self.progress.set(self.progress.get() + f"   ({n} confirmed)")

    def filter_fields(self, event):
        if event.keysym in ("Return", "Up", "Down", "Escape", "Tab"):
            return
        t = self.field_var.get().lower()
        self.field_box["values"] = [f for f in self.fields if t in f.lower()] if t else self.fields

    def open_shot(self, lang):
        for it in self.selected()[:1]:
            url = it.get(f"Screenshot {lang} url", "")
            if url:
                webbrowser.open(url)
            else:
                messagebox.showinfo("No screenshot", "The help has no screenshot for this label.", parent=self.win)

    def open_page(self):
        for it in self.selected()[:1]:
            m = re.match(r"(https?://\S+?\.htm)", it.get("Source", ""))
            if m:
                webbrowser.open(m.group(1))

    # ---- push -------------------------------------------------------------------------------------------------
    @staticmethod
    def desired(it):
        """{Notion column: (kind, value, text shown in the list)} for one confirmed label"""
        out = {}
        if it.get("Label EN (help)"):
            out["GUI label (EN)_HELP"] = ("text", it["Label EN (help)"], it["Label EN (help)"])
        if it.get("Label HU (help)"):
            out["GUI label (HU)_HELP"] = ("text", it["Label HU (help)"], it["Label HU (help)"])
        if it.get("Group (help)"):
            out["Group_HELP"] = ("select", it["Group (help)"], it["Group (help)"])
        if it.get("Subgroup (help)"):
            out["Subgroup_HELP"] = ("select", it["Subgroup (help)"], it["Subgroup (help)"])
        for lang in ("EN", "HU"):
            url = it.get(f"Screenshot {lang} url", "")
            if url:
                out[f"GUI screenshot ({lang})"] = ("files", [{"name": it.get("Screenshot") or "screenshot", "type": "external", "external": {"url": url}}], url)
        return out

    def build_plan(self):
        targets = {}
        for it in self.items:
            st, field = self.eff(it)
            if st == "confirmed" and field:
                targets.setdefault(field, []).append(it)
        db, ds = np.resolve(self.prefix)
        pages = hw.rows_by_api_field(ds)
        plan = {"changes": [], "warnings": [], "missing_columns": [], "targets": len(targets)}
        for field, items in targets.items():
            hits = pages.get(field, [])
            if len(hits) != 1:
                plan["warnings"].append(f"{field}: {'not found in Notion' if not hits else 'API Field is not unique'} - skipped")
                continue
            page = hits[0]
            for n, it in enumerate(items):
                label = field if n == 0 else f"{field}  (2nd label: conflict)"
                for column, (kind, value, shown) in self.desired(it).items():
                    old = hw.value_of(page["properties"].get(column, {}))
                    old_txt = ", ".join(f["url"] for f in old) if isinstance(old, list) else old
                    if old_txt == shown:
                        continue
                    plan["changes"].append({"rid": label, "page_id": page["id"], "column": column, "old": old_txt, "new": shown,
                                            "include": n == 0, "kind": kind, "value": value, "old_raw": old})
        return plan

    def push(self):
        if not self.prefix:
            return
        self.win.config(cursor="watch")
        self.win.update()
        try:
            plan = self.build_plan()
        except Exception as e:
            self.win.config(cursor="")
            messagebox.showerror("Push to Notion", f"Could not read Notion:\n\n{e}", parent=self.win)
            return
        self.win.config(cursor="")
        if not plan["targets"]:
            messagebox.showinfo("Push to Notion", "No label is confirmed yet. Confirm labels first.", parent=self.win)
            return
        if not plan["changes"]:
            messagebox.showinfo("Push to Notion", "Notion already has all the confirmed values." + (
                "\n\n" + "\n".join(plan["warnings"][:5]) if plan["warnings"] else ""), parent=self.win)
            return
        chosen = self.app.review_push(plan)
        if not chosen:
            return
        backup = {}
        for c in chosen:
            backup.setdefault(c["page_id"], {})[c["column"]] = c["old_raw"]
        path = os.path.join(layout.tool_dir(self.prefix), f"{self.prefix}_help_write_backup_{time.strftime('%Y%m%d_%H%M%S')}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(backup, f, ensure_ascii=False, indent=1)
        by_page, errors, done = {}, [], 0
        for c in chosen:
            by_page.setdefault(c["page_id"], {})[c["column"]] = hw.payload(c["column"], c["kind"], c["value"])
        for page_id, props in by_page.items():
            try:
                np.call("PATCH", f"pages/{page_id}", {"properties": props})
                done += len(props)
            except Exception as e:
                errors.append(str(e)[:120])
        messagebox.showinfo("Push to Notion", f"Pushed {done} of {len(chosen)} values to the {self.app.type} table." +
                            (("\n\nErrors:\n" + "\n".join(errors[:4])) if errors else "") + f"\n\nBackup of the old values:\n{path}", parent=self.win)
