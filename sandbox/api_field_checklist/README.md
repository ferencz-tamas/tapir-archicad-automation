# API field checklist

Maps the settings you see in the Archicad GUI to the native API struct fields (AC28), for the
Notion "Property Reference" databases (2. Archicad-Tapir_Github).

## Layout (same as the tool pages in Notion)

```
api_field_checklist/
  design_tools/<tool>/       wall, slab, column, beam, door, window, object_and_lamp, roof, shell, stair,
                             railing, curtain_wall, skylight, opening, mesh, morph, zone
  document_tools/<tool>/     dimension, level_dimension, radial_dimension, angle_dimension, text, label, grid, line,
                             arc_circle, polyline, spline, figure_picture, drawing, fill, hotspot
  viewpoint_tools/<tool>/    section, elevation, interior_elevation, detail, worksheet, camera
  legacy/                    the first, Tapir-details based watcher
```

Each tool folder holds (`<prefix>` = wall, slab, ..., object, curtainwall; see `layout.py`):

| File | What it is |
|---|---|
| `<prefix>_notion_rows.txt` | rows pulled from Notion: `API Field\|Name\|Group\|Tapir status` |
| `<prefix>_db_coverage_AC28.csv` | one row per parameter with the proposed GUI label (EN + HU) |
| `<prefix>_gui_labels_AC28.csv` | all GUI labels of the tool (EN + HU) with proposed API fields |
| `<prefix>_check_state.json` | your decisions, written by the GUI |

Wall is hand-curated; all other tables use automatic proposals (`auto-med` / `auto-low`, unverified).
`grid` is not an element (project grid settings): it has tables, but no element to read.

## Scripts

- `watch_raw_fields_gui.pyw` - the checklist GUI. It reads the selected element through `field_reader.py`: with
  Tapir 3.x in Archicad 29 or 30 by `GetElementFields` (every field of the API struct, decoded by the add-on), plus
  `GetDetailsOfElements` for what that leaves out (`head.layer`, `head.floorInd`, `head.drwIndex`, `head.hotlinkGuid`,
  `elemInfoString`, the polygon as `poly.coords` / `poly.arcs` / `poly.holes`); no own build is needed. In Archicad 28
  it falls back to our developer command `DumpRawElementFields` (an own AC28 build of Tapir 1.7.x; only that one shows
  the reserved `filler_*` bytes). The instance picker shows which one each Archicad answers.
  `python -m unittest test_field_reader` tests the reader without Archicad.
  `watch_raw_fields_log_gui.pyw` is the older log-style version (dump only).
- `notion_push.py` - Notion helpers behind the checklist's **Push to Notion** button: it compares the current tool with its
  Notion table, lists every change (Subgroup, final GUI labels EN/HU into two new text columns) for you to tick/untick, saves a
  backup of the old values next to the tool's files, and writes only after you confirm. Name / Name checked are never changed.
- `help_pages.py` / `help_import.py` / `help_scan.py` / `help_write.py` / `help_view.py` - labels from Graphisoft's Archicad help pages (EN + the paired HU page):
  `help_import.py <tool> [--branch <pr branch>]` builds `<tool>_help_proposal.csv` from the upstream ToolSettings tables, `help_scan.py [tool]` reads the
  help pages directly for tools without such a table (labels matched to our rows by a heuristic, plus `<tool>_help_unmatched.csv`), `help_write.py <tool> --apply`
  writes a proposal into the `_HELP` columns of the Notion table (backup + `--undo`). `help_view.py` is the **Help labels...** window of the checklist: confirm
  or change the API field of every help label, then push only the confirmed ones (after the list of changes).
- `pull_notion_tables.py [prefix ...]` - reads the databases through the Notion REST API (`NOTION_TOKEN`, read-only).
- `build_type_tables.py [prefix ...]` - rebuilds the two CSVs of a tool from the Notion rows + the Archicad
  resource strings (not for wall). Overwrites the CSVs.
- `make_nested_hints.py` - derives which nested structs the dump must flatten from the Notion rows
  (writes `tools/raw_dump_nested_members.json`, used by `tools/gen_raw_dump_fields.py`).
- `layout.py` - the table that maps tools to folders.
