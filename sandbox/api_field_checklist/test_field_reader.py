"""python -m unittest test_field_reader   (in sandbox/api_field_checklist; no Archicad needed)"""

import unittest

import field_reader as fr

GUID = {"guid": "11111111-2222-3333-4444-555555555555"}


def fake_tapir(selected=1, has_fields=True, has_dump=False):
    def run(command, parameters):
        if command == fr.FIELDS:
            if not has_fields:
                raise RuntimeError("Archicad does not have the registered Add-On command")
            if not parameters["elements"]:
                return {"elementFields": []}
            return {"elementFields": [{"elementType": "Wall", "structName": "API_WallType",
                                       "fields": {"height": 3.0, "begC.x": 1.0, "composite": 12,
                                                  "refMat": {"isOverridden": True, "value": 7}}}]}
        if command == fr.DUMP:
            if not has_dump:
                raise RuntimeError("Archicad does not have the registered Add-On command")
            return {"type": "Wall", "fields": {"head.guid": GUID["guid"], "height": 3.0}}
        if command == "GetSelectedElements":
            return {"elements": [{"elementId": GUID}] * selected}
        if command == "GetDetailsOfElements":
            return {"detailsOfElements": [{"type": "Wall", "id": "W-01", "floorIndex": 0, "layerIndex": 5, "drawIndex": 4,
                                           "hotlinkId": {"guid": "h"},
                                           "details": {"polygonCoordinates": [{"x": 0, "y": 0}, {"x": 1, "y": 0}]}}]}
        raise AssertionError(command)
    return run


class FieldReaderTest(unittest.TestCase):
    def test_probe_prefers_get_element_fields(self):
        self.assertEqual(fr.probe(fake_tapir(has_dump=True)), fr.FIELDS)
        self.assertEqual(fr.probe(fake_tapir(has_fields=False, has_dump=True)), fr.DUMP)
        self.assertIsNone(fr.probe(fake_tapir(has_fields=False)))

    def test_read_fields_adds_header_and_polygon(self):
        etype, fields, guid = fr.read_selected(fake_tapir(), fr.FIELDS)
        self.assertEqual((etype, guid), ("Wall", GUID["guid"]))
        self.assertEqual(fields["height"], 3.0)
        self.assertEqual(fields["refMat"], "isOverridden=True, value=7")
        self.assertEqual(fields["head.layer"], 5)
        self.assertEqual(fields["head.floorInd"], 0)
        self.assertEqual(fields["head.hotlinkGuid"], "h")
        self.assertEqual(fields["elemInfoString"], "W-01")
        self.assertEqual(len(fields["poly.coords"]), 2)

    def test_selection_must_be_one_element(self):
        for n in (0, 2):
            with self.assertRaises(fr.NoSelection):
                fr.read_selected(fake_tapir(selected=n), fr.FIELDS)

    def test_dump_source(self):
        etype, fields, guid = fr.read_selected(fake_tapir(has_dump=True), fr.DUMP)
        self.assertEqual((etype, guid, fields["height"]), ("Wall", GUID["guid"], 3.0))

    def test_no_source(self):
        with self.assertRaises(fr.NotAvailable):
            fr.read_selected(fake_tapir(), None)

    def test_changes_include_fields_that_appear_or_disappear(self):
        old = {"a": 1, "u.planeRoof.angle": 0.5}
        new = {"a": 2, "u.polyRoof.levelNum": 3}
        self.assertEqual(fr.changes_between(old, new),
                         {"a": (1, 2), "u.planeRoof.angle": (0.5, None), "u.polyRoof.levelNum": (None, 3)})
        self.assertEqual(fr.changes_between(old, dict(old)), {})


if __name__ == "__main__":
    unittest.main()
