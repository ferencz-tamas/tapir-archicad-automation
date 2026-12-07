"""
notion_push.py - Notion REST helpers for the checklist's "Push to Notion" button.

Reads the Property Reference table of ONE tool and writes the Subgroup and the final GUI labels back.
Token: the NOTION_TOKEN environment variable (never stored). Nothing here is called until the button is pressed;
the GUI first shows the list of changes and only writes after you confirm.
"""

import json
import os
import time
import urllib.error
import urllib.request

import pull_notion_tables as pnt     # DATABASES: tool prefix -> Notion database id

V = "2025-09-03"
VIEW_V = "2026-03-11"
LABEL_COLUMNS = ("GUI label (EN)", "GUI label (HU)")


def call(method, path, body=None, version=V, pause=0.34):
    token = os.environ.get("NOTION_TOKEN")
    if not token:
        raise RuntimeError("NOTION_TOKEN is not set in the environment of this program.")
    url = f"https://api.notion.com/v1/{path.lstrip('/')}"
    for attempt in range(6):
        req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method,
                                     headers={"Authorization": "Bearer " + token, "Notion-Version": version,
                                              "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read())
            time.sleep(pause)
            return data
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503, 504):
                time.sleep(float(e.headers.get("Retry-After", 2 * (attempt + 1))))
                continue
            raise RuntimeError(f"Notion HTTP {e.code}: {e.read().decode()[:300]}")
    raise RuntimeError("Notion: too many retries")


def plain(prop):
    kind = prop.get("type") if prop else None
    if kind in ("title", "rich_text"):
        return "".join(x.get("plain_text", "") for x in prop[kind])
    if kind == "select":
        return (prop["select"] or {}).get("name", "")
    return ""


def rich(text):
    return [{"type": "text", "text": {"content": text[:2000]}}] if text else []


def resolve(prefix):
    """-> (database id, data source id) of the tool's Property Reference table"""
    db = pnt.DATABASES[prefix]
    return db, call("GET", f"databases/{db}")["data_sources"][0]["id"]


def read_table(ds):
    """-> (existing property names, {API Field: [row, ...]}) with row = {id, subgroup, en, hu}"""
    names = set(call("GET", f"data_sources/{ds}")["properties"])
    rows, cursor = {}, None
    while True:
        body = {"page_size": 100, **({"start_cursor": cursor} if cursor else {})}
        data = call("POST", f"data_sources/{ds}/query", body)
        for page in data["results"]:
            p = page["properties"]
            rows.setdefault(plain(p.get("API Field")), []).append(
                {"id": page["id"], "group": plain(p.get("Group")), "subgroup": plain(p.get("Subgroup")),
                 "en": plain(p.get(LABEL_COLUMNS[0])), "hu": plain(p.get(LABEL_COLUMNS[1]))})
        if not data.get("has_more"):
            return names, rows
        cursor = data["next_cursor"]


def add_label_columns(db, ds, names):
    """creates the two text columns that are missing and shows them in the table view right after Name"""
    missing = [n for n in LABEL_COLUMNS if n not in names]
    if not missing:
        return
    call("PATCH", f"data_sources/{ds}", {"properties": {n: {"rich_text": {}} for n in missing}})
    props = call("GET", f"data_sources/{ds}")["properties"]
    views = call("GET", f"views?database_id={db}", version=VIEW_V)["results"]
    for v in views:
        view = call("GET", f"views/{v['id']}", version=VIEW_V)
        if view["type"] != "table":
            continue
        cfg = view["configuration"]
        if not cfg.get("properties"):          # default view without an explicit column list: new columns appear by themselves
            return
        shown = {p["property_name"] for p in cfg["properties"]}
        out = []
        for p in cfg["properties"]:
            out.append({"property_id": p["property_id"], "visible": p["visible"], "width": p.get("width", 200)})
            if p["property_name"] == "Name":
                out += [{"property_id": props[n]["id"], "visible": True, "width": 220} for n in missing if n not in shown]
        body = {"type": "table", "properties": out}
        g = cfg.get("group_by")
        if g:
            body["group_by"] = {k: g[k] for k in ("type", "property_id", "sort", "hide_empty_groups") if k in g}
        call("PATCH", f"views/{view['id']}", {"configuration": body}, version=VIEW_V)
        return


def update_row(page_id, subgroup=None, en=None, hu=None, group=None):
    """writes only the given values; subgroup '' clears the select"""
    props = {}
    if group:                                    # a row always keeps a Group, so it is never cleared
        props["Group"] = {"select": {"name": group}}
    if subgroup is not None:
        props["Subgroup"] = {"select": {"name": subgroup} if subgroup else None}
    if en is not None:
        props[LABEL_COLUMNS[0]] = {"rich_text": rich(en)}
    if hu is not None:
        props[LABEL_COLUMNS[1]] = {"rich_text": rich(hu)}
    call("PATCH", f"pages/{page_id}", {"properties": props})
