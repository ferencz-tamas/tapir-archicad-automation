"""
field_reader.py - reads the API struct fields of the element selected in Archicad, for the checklist GUI.

Two sources, the first one the loaded Tapir add-on has wins:
  1. GetElementFields (Tapir 3.x, Archicad 29 and 30): every field of the element's API struct by its path
     (begC.x, visibility.showOnHome, u.planeRoof.angle, ...), decoded by the add-on. It leaves out the header
     (head.*) and the polygon memo, so these are added from GetDetailsOfElements under the names the
     Notion tables use (head.layer, head.floorInd, head.drwIndex, head.hotlinkGuid, elemInfoString (the element ID),
     poly.coords, poly.arcs, poly.holes).
  2. DumpRawElementFields (our developer build of Tapir 1.7.x for Archicad 28 only): the raw struct, with
     hex values and the raw.bytes/raw.layout entries for the reserved bytes.

read_selected() returns (element type, {field: value}, guid), the same shape for both sources, and raises
NoSelection when not exactly one element is selected.
"""

FIELDS = "GetElementFields"
DUMP = "DumpRawElementFields"
SOURCES = (FIELDS, DUMP)

# GetDetailsOfElements key -> field name in the Notion tables (the header and memo the field table leaves out)
DETAIL_FIELDS = {
    "layerIndex": "head.layer",
    "floorIndex": "head.floorInd",
    "drawIndex": "head.drwIndex",
    "hotlinkId": "head.hotlinkGuid",
    "id": "elemInfoString",
}
# keys inside details.details -> polygon rows (poly (+ memo), pivotPolygon, ...)
POLYGON_FIELDS = {
    "polygonCoordinates": "poly.coords",
    "polygonOutline": "poly.coords",
    "polygonArcs": "poly.arcs",
    "holes": "poly.holes",
    "pivotPolygonOutline": "pivotPolygon.coords",
    "pivotPolygonArcs": "pivotPolygon.arcs",
}


class NoSelection(Exception):
    """not exactly one element is selected in Archicad"""


class NotAvailable(Exception):
    """the loaded Tapir add-on cannot answer this source"""


def is_missing_command(message):
    """True for the errors of a command the loaded add-on does not have or cannot run in this Archicad version"""
    return any(s in message for s in ("registered Add-On command", "does not have", "not available in this Archicad version",
                                      "AC28-only", "only in Archicad 28"))


def probe(run):
    """the first source in SOURCES the add-on answers, or None; run(command, parameters) -> addOnCommandResponse"""
    try:
        run(FIELDS, {"elements": []})
        return FIELDS
    except Exception:
        pass
    try:
        run(DUMP, {})
        return DUMP
    except Exception as e:
        if not is_missing_command(str(e)):
            return DUMP          # it exists, it only wants a selected element
    return None


def selected_element_ids(run):
    return [e["elementId"] for e in run("GetSelectedElements", {}).get("elements", [])]


def flat(value):
    """an OverriddenPen / OverriddenAttribute comes as an object: keep it comparable and short"""
    if isinstance(value, dict):
        return ", ".join(f"{k}={v}" for k, v in sorted(value.items()))
    return value


def read_fields(run):
    ids = selected_element_ids(run)
    if len(ids) != 1:
        raise NoSelection(f"{len(ids)} elements are selected")
    element = [{"elementId": ids[0]}]
    item = run(FIELDS, {"elements": element})["elementFields"][0]
    if "error" in item:
        raise RuntimeError(item["error"].get("message", "GetElementFields failed"))
    fields = {path: flat(v) for path, v in item["fields"].items()}
    try:
        details = run("GetDetailsOfElements", {"elements": element})["detailsOfElements"][0]
    except Exception:
        details = {}
    if "error" not in details:
        for key, name in DETAIL_FIELDS.items():
            if key in details:
                v = details[key]
                fields[name] = v.get("guid") if isinstance(v, dict) and "guid" in v else v
        for key, name in POLYGON_FIELDS.items():
            if key in details.get("details", {}):
                fields[name] = details["details"][key]
    return item["elementType"], fields, ids[0].get("guid")


def read_dump(run):
    try:
        res = run(DUMP, {})
    except Exception as e:
        if "Pass an elementId" in str(e):
            raise NoSelection(str(e))
        raise
    fields = res["fields"]
    return res["type"], fields, fields.get("head.guid")


def read_selected(run, source):
    if source == FIELDS:
        return read_fields(run)
    if source == DUMP:
        return read_dump(run)
    raise NotAvailable("the Tapir add-on has neither GetElementFields (Archicad 29/30) nor DumpRawElementFields (our Archicad 28 build)")


def changes_between(old, new):
    """{field: (old, new)} of the fields whose value changed. A field that appears or disappears counts too
    (a union member the element now uses, e.g. after a roof's shape changed): its missing side is None."""
    return {k: (old.get(k), new.get(k)) for k in list(old) + [k for k in new if k not in old] if old.get(k) != new.get(k)}
