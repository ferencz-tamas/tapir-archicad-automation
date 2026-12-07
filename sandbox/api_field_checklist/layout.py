"""
layout.py - where the files of each Archicad tool live (same structure as the Notion "2. Archicad-Tapir_Github" pages).

    api_field_checklist/
        design_tools/<tool>/      <prefix>_notion_rows.txt, <prefix>_db_coverage_AC28.csv, <prefix>_gui_labels_AC28.csv,
        document_tools/<tool>/    <prefix>_check_state.json (written by the checklist GUI)
        viewpoint_tools/<tool>/

<prefix> is the short file prefix of the tool (wall, slab, ..., object for "Object & Lamp").
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))

# (group folder, tool folder, file prefix, Notion title)
TOOLS = [
    ("design_tools", "wall", "wall", "Wall"),
    ("design_tools", "slab", "slab", "Slab"),
    ("design_tools", "column", "column", "Column"),
    ("design_tools", "beam", "beam", "Beam"),
    ("design_tools", "door", "door", "Door"),
    ("design_tools", "window", "window", "Window"),
    ("design_tools", "object_and_lamp", "object", "Object & Lamp"),
    ("design_tools", "roof", "roof", "Roof"),
    ("design_tools", "shell", "shell", "Shell"),
    ("design_tools", "stair", "stair", "Stair"),
    ("design_tools", "railing", "railing", "Railing"),
    ("design_tools", "curtain_wall", "curtainwall", "Curtain Wall"),
    ("design_tools", "skylight", "skylight", "Skylight"),
    ("design_tools", "opening", "opening", "Opening"),
    ("design_tools", "mesh", "mesh", "Mesh"),
    ("design_tools", "morph", "morph", "Morph"),
    ("design_tools", "zone", "zone", "Zone"),
    ("document_tools", "dimension", "dimension", "Dimension"),
    ("document_tools", "level_dimension", "leveldimension", "Level Dimension"),
    ("document_tools", "radial_dimension", "radialdimension", "Radial Dimension"),
    ("document_tools", "angle_dimension", "angledimension", "Angle Dimension"),
    ("document_tools", "text", "text", "Text"),
    ("document_tools", "label", "label", "Label"),
    ("document_tools", "grid", "grid", "Grid"),
    ("document_tools", "line", "line", "Line"),
    ("document_tools", "arc_circle", "arccircle", "Arc/Circle"),
    ("document_tools", "polyline", "polyline", "Polyline"),
    ("document_tools", "spline", "spline", "Spline"),
    ("document_tools", "figure_picture", "figure", "Figure (Picture)"),
    ("document_tools", "drawing", "drawing", "Drawing"),
    ("document_tools", "fill", "fill", "Fill"),
    ("document_tools", "hotspot", "hotspot", "Hotspot"),
    ("viewpoint_tools", "section", "section", "Section"),
    ("viewpoint_tools", "elevation", "elevation", "Elevation"),
    ("viewpoint_tools", "interior_elevation", "interiorelevation", "Interior Elevation"),
    ("viewpoint_tools", "detail", "detail", "Detail"),
    ("viewpoint_tools", "worksheet", "worksheet", "Worksheet"),
    ("viewpoint_tools", "camera", "camera", "Camera"),
]


def tool_dir(prefix):
    """Folder of the tool with this file prefix."""
    for group, folder, pre, _title in TOOLS:
        if pre == prefix:
            return os.path.join(HERE, group, folder)
    raise KeyError(prefix)
