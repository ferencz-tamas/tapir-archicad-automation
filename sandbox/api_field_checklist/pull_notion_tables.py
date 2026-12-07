"""
pull_notion_tables.py - reads the "<Type> Property Reference" databases from Notion through the REST API
(token from the NOTION_TOKEN environment variable, read-only) and writes <tool folder>/<prefix>_notion_rows.txt
(see layout.py) in the format  API Field|Name|Group|Tapir on Github  (group / status as short codes when known).

Usage: python pull_notion_tables.py [type ...]      (default: all types)
"""

import json
import os
import sys
import urllib.error
import urllib.request

import layout

HERE = os.path.dirname(os.path.abspath(__file__))
DATABASES = {   # database ids from the Design tools pages
    "wall": "3f8b63c43c0d83e88744010a20941b6c",
    "slab": "582b63c43c0d822c9d60816790cbe550",
    "column": "deeb63c43c0d82b6b95d01afdac2d1c9",
    "beam": "b67b63c43c0d83979b7f01acce22762b",
    "door": "962b63c43c0d83abafa9816e59235b37",
    "window": "4c6b63c43c0d82a6abd1012ccfdac879",
    "object": "9e3b63c43c0d82d1968c01e397de06ad",
    "roof": "62db63c43c0d83a6a0bc81ff2e60d206",
    "shell": "71bb63c43c0d8295af6481546fecf6d6",
    "stair": "9bab63c43c0d83a1b2988126e48e7c27",
    "railing": "d81b63c43c0d8214b67901023c9a3c0b",
    "curtainwall": "9e0b63c43c0d8393a58f01f94d412460",
    "skylight": "953b63c43c0d83ff98fc011d5d33e3dd",
    "opening": "c4eb63c43c0d8218a682011d7d91809e",
    "mesh": "65cb63c43c0d82ee9c9d01699f2c9363",
    "morph": "b0ab63c43c0d83b089dd01f85101ca50",
    "zone": "a7db63c43c0d82f5bf2481e21be688be",
    "dimension": "8afb63c43c0d83f3ae3c81ea8ead4bed",
    "leveldimension": "febb63c43c0d82f496e381ce902432d0",
    "radialdimension": "179b63c43c0d833aafcf8109940dcb33",
    "angledimension": "3a0b63c43c0d83a0b3b781b3b9e7b865",
    "text": "14ab63c43c0d8386a39301543ca7e851",
    "label": "2c3b63c43c0d82929ba881c317abb107",
    "grid": "593b63c43c0d834ca0c701ac54c74023",
    "line": "d85b63c43c0d83bb95be81a65bd4f6f5",
    "arccircle": "c93b63c43c0d8387ad7f011f293dabfb",
    "polyline": "6a7b63c43c0d826c827601ea238f5f59",
    "spline": "1dbb63c43c0d83d4bc5081f37e00e50e",
    "figure": "30cb63c43c0d82b6aa57018357e9b6d5",
    "drawing": "ee2b63c43c0d8241af0b817339cbf2ed",
    "fill": "8ccb63c43c0d83f7905e818732c09eed",
    "hotspot": "d12b63c43c0d82bfa24d01f5d10bd051",
    "section": "520b63c43c0d836ab4f8813345e1d4a5",
    "elevation": "1fbb63c43c0d83e29f028144e13267fd",
    "interiorelevation": "75bb63c43c0d8380a77701fe3affe40c",
    "detail": "d62b63c43c0d827d964d01a2c19f999b",
    "worksheet": "724b63c43c0d8222ac4701b3a6999465",
    "camera": "3c2b63c43c0d83f49b9001807362b432",
}
GROUP_CODES = {"Geometry and Positioning": "g", "Floor Plan and Section": "f", "Model": "m", "Identity / General": "i",
               "Cross-Section (segment)": "x", "Reference Line": "r", "Opening Direction": "o", "GDL Parameters": "d",
               "Roof Shape": "rs", "Shell Shape": "ss"}
TAPIR_CODES = {"Get only": "G", "Get + Set": "GS", "Not exposed": "N"}


def call(token, path, body):
    req = urllib.request.Request("https://api.notion.com/v1/" + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + token, "Notion-Version": "2022-06-28",
                                          "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read())


def text_of(prop):
    kind = prop.get("type")
    if kind in ("title", "rich_text"):
        return "".join(x.get("plain_text", "") for x in prop[kind])
    if kind == "select":
        return (prop["select"] or {}).get("name", "")
    return ""


def pull(token, type_name):
    rows, cursor = [], None
    while True:
        body = {"page_size": 100}
        if cursor:
            body["start_cursor"] = cursor
        data = call(token, f"databases/{DATABASES[type_name]}/query", body)
        for page in data["results"]:
            p = page["properties"]
            group = text_of(p.get("Group", {}))
            tapir = text_of(p.get("Tapir on Github", {}))
            rows.append("|".join([text_of(p["API Field"]), text_of(p["Name"]),
                                  GROUP_CODES.get(group, group), TAPIR_CODES.get(tapir, tapir)]))
        if not data.get("has_more"):
            return rows
        cursor = data["next_cursor"]


if __name__ == "__main__":
    token = os.environ["NOTION_TOKEN"]
    for t in sys.argv[1:] or DATABASES:
        try:
            rows = pull(token, t)
        except urllib.error.HTTPError as e:
            print(f"{t:12} HTTP {e.code}: {json.loads(e.read() or b'{}').get('message', '')[:100]}")
            continue
        with open(os.path.join(layout.tool_dir(t), f"{t}_notion_rows.txt"), "w", encoding="utf8", newline="\n") as f:
            f.write("\n".join(rows) + "\n")
        print(f"{t:12} {len(rows)} rows")
