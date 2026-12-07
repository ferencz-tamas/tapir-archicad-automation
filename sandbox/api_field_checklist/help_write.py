"""
help_write.py - writes a tool's <prefix>_help_proposal.csv into the Notion table:
   GUI label (EN)_HELP, GUI label (HU)_HELP, Group_HELP, Subgroup_HELP, GUI screenshot (EN), GUI screenshot (HU)
Only these new columns are written, and only for the rows of the proposal; empty proposal cells are skipped (nothing is cleared).
The screenshot columns hold links to the images on help.graphisoft.com (nothing is copied). A backup of every written row's old
values is saved next to the tool's files (<prefix>_help_write_backup_<time>.json); --undo <file> clears what was written.

    python help_write.py wall            dry run (reads only)
    python help_write.py wall --apply
    python help_write.py --undo <backup file> --prefix wall
Needs NOTION_TOKEN.
"""

import csv
import json
import os
import re
import sys
import time

import layout
import notion_push as np
import pull_notion_tables as pnt

COLUMNS = {"Label EN (help)": ("GUI label (EN)_HELP", "text"), "Label HU (help)": ("GUI label (HU)_HELP", "text"),
           "Group (help)": ("Group_HELP", "select"), "Subgroup (help)": ("Subgroup_HELP", "select")}
SHOTS = {"Screenshot EN url": "GUI screenshot (EN)", "Screenshot HU url": "GUI screenshot (HU)"}


def value_of(prop):
    t = prop.get("type")
    if t == "files":
        return [{"name": f["name"], "url": (f.get("external") or f.get("file") or {}).get("url", "")} for f in prop["files"]]
    return np.plain(prop)


def payload(column, kind, value):
    if kind == "text":
        return {"rich_text": np.rich(value)}
    if kind == "select":
        return {"select": {"name": value} if value else None}
    if kind == "files":
        return {"files": value}


def rows_by_api_field(ds):
    out, cursor = {}, None
    while True:
        data = np.call("POST", f"data_sources/{ds}/query", {"page_size": 100, **({"start_cursor": cursor} if cursor else {})})
        for page in data["results"]:
            out.setdefault(np.plain(page["properties"].get("API Field")), []).append(page)
        if not data.get("has_more"):
            return out
        cursor = data["next_cursor"]


def main():
    args = sys.argv[1:]
    if "--undo" in args:
        path = args[args.index("--undo") + 1]
        for page_id, old in json.load(open(path, encoding="utf-8")).items():
            props = {}
            for column, val in old.items():
                kind = "files" if column in SHOTS.values() else dict((c, k) for c, k in COLUMNS.values())[column]
                props[column] = payload(column, kind, val if kind == "files" else (val or ""))
            np.call("PATCH", f"pages/{page_id}", {"properties": props})
        print("restored the old values of", path)
        return
    prefix, apply = args[0], "--apply" in args
    rows = list(csv.DictReader(open(os.path.join(layout.tool_dir(prefix), f"{prefix}_help_proposal.csv"), encoding="utf-8-sig")))
    db, ds = np.resolve(prefix)
    pages = rows_by_api_field(ds)
    plan, backup, skipped = [], {}, []
    for r in rows:
        api = r["API Field (ours)"]
        hits = pages.get(api, [])
        if len(hits) != 1:
            skipped.append(f"{api or '(no match)'}: {'not found' if not hits else 'not unique'}")
            continue
        page = hits[0]
        props = {}
        for col, (target, kind) in COLUMNS.items():
            if r[col]:
                props[target] = (kind, r[col])
        for col, target in SHOTS.items():
            if r[col]:
                props[target] = ("files", [{"name": r["Screenshot"], "type": "external", "external": {"url": r[col]}}])
        if props:
            plan.append((page["id"], api, props))
            backup[page["id"]] = {t: value_of(page["properties"].get(t, {})) for t in props}
    print(f"{prefix}: {len(plan)} rows to write, {sum(len(p) for _, _, p in plan)} values; skipped: {skipped or 'none'}")
    if not apply:
        print("(dry run - nothing written; add --apply)")
        return
    path = os.path.join(layout.tool_dir(prefix), f"{prefix}_help_write_backup_{time.strftime('%Y%m%d_%H%M%S')}.json")
    json.dump(backup, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for i, (page_id, api, props) in enumerate(plan, 1):
        np.call("PATCH", f"pages/{page_id}", {"properties": {t: payload(t, k, v) for t, (k, v) in props.items()}})
    print(f"wrote {len(plan)} rows | backup: {path}")


if __name__ == "__main__":
    main()
