"""Ability Used marker for the trading card game: a small rounded-corner plate with a raised rim
and raised "Ability Used" text, to set on a card once its ability has been used for the turn.

The rim and text stand up from a thin floor and their tops are level, so a single colour change
at the top of the floor prints them in a second colour.

All dimensions are in millimetres. Change the parameters below and re-run from the repo root:

    .venv/Scripts/python ability-marker/ability_marker.py

Outputs go to ability-marker/out:
    marker.3mf        - PrusaSlicer project with the print settings and the colour change built in
                        (see PRINTING.md); print flat, no supports
    marker.stl        - the bare shape, for other slicers
    ability_marker.step - for viewing/editing in other CAD tools

Axes: X along the marker, Y across it, Z up. The text faces +Z.
"""

import zipfile
from pathlib import Path

from build123d import (
    Axis, Pos, RectangleRounded, Text, export_step, export_stl, extrude, fillet,
)

# ---------------------------------------------------------------- plate
MARKER_W = 50.0          # length
MARKER_H = 15.0          # width
CORNER_R = 5.0           # corner radius, seen from above; up to MARKER_H / 2 for round ends
FLOOR_T = 1.0            # floor thickness
RELIEF = 2.0             # how far the rim and text stand above the floor
RIM_W = 1.6              # rim width
EDGE_R = 0.6             # rounding along the top outer edge; 0 for a square edge

# ---------------------------------------------------------------- text
TEXT = "Ability Used"
FONT = "C:/Windows/Fonts/GOTHICB.TTF"   # Century Gothic Bold
TEXT_MARGIN = 1.6        # clear floor kept between the text and the rim

# ---------------------------------------------------------------- slicer settings in marker.3mf
# PrusaSlicer per-object settings: they override whichever print profile is selected, for this
# object only. Printer and filament settings (fan, temperatures) stay with your presets.
LAYER_H = 0.2            # 1 mm floor = 5 layers, so the colour change lands right on its top
SECOND_COLOUR = "#F2EFE8"  # colour shown in PrusaSlicer's preview for the rim and text
SLICER_SETTINGS = {
    "layer_height": f"{LAYER_H:g}",
    "ironing": "1",
    "ironing_type": "topmost",        # Topmost surface only: the rim and text tops
    "ironing_flowrate": "15%",
    "ironing_spacing": "0.1",
    "ironing_speed": "15",
    "top_fill_pattern": "monotonic",
    "top_solid_infill_speed": "40",
    "top_solid_layers": "5",
}

OUT = Path(__file__).parent / "out"


def text_face():
    """TEXT centred on the plate, as large as fits inside the rim with TEXT_MARGIN all round."""
    max_w = MARKER_W - 2 * (RIM_W + TEXT_MARGIN + CORNER_R * 0.3)
    max_h = MARKER_H - 2 * (RIM_W + TEXT_MARGIN)
    trial = Text(TEXT, 10, font_path=FONT).bounding_box().size
    size = 10 * min(max_w / trial.X, max_h / trial.Y)
    sketch = Text(TEXT, size, font_path=FONT)
    c = sketch.bounding_box().center()
    return Pos(-c.X, -c.Y) * sketch


def build():
    total = FLOOR_T + RELIEF
    plate = extrude(RectangleRounded(MARKER_W, MARKER_H, CORNER_R), amount=total)
    if EDGE_R > 0:
        top_edges = plate.edges().group_by(Axis.Z)[-1]
        plate = fillet(top_edges, EDGE_R)
    inner_r = max(CORNER_R - RIM_W, 0.5)
    field = Pos(0, 0, FLOOR_T) * extrude(
        RectangleRounded(MARKER_W - 2 * RIM_W, MARKER_H - 2 * RIM_W, inner_r), amount=RELIEF + 1)
    letters = Pos(0, 0, FLOOR_T) * extrude(text_face(), amount=RELIEF)
    return plate - field + letters


def colour_change_z():
    """Top of the first layer above the floor, where the second colour starts."""
    layers = round(FLOOR_T / LAYER_H)
    if abs(layers * LAYER_H - FLOOR_T) > 1e-6:
        raise ValueError("FLOOR_T must be a whole number of LAYER_H layers")
    return (layers + 1) * LAYER_H


def welded_mesh(shape):
    """Triangles of shape sharing their vertices.

    tessellate() gives each CAD face its own copy of the vertices along its edges. An STL doesn't
    care, but a 3MF joins triangles by vertex number, and PrusaSlicer doesn't merge duplicates:
    unwelded, the mesh is full of open seams that the slicer "repairs" into broken letters.
    """
    raw_verts, raw_tris = shape.tessellate(0.01, 0.2)
    index, verts, remap = {}, [], []
    for v in raw_verts:
        key = (round(v.X, 5), round(v.Y, 5), round(v.Z, 5))
        if key not in index:
            index[key] = len(verts)
            verts.append(key)
        remap.append(index[key])
    tris = []
    for a, b, c in raw_tris:
        t = (remap[a], remap[b], remap[c])
        if len(set(t)) == 3:            # drop triangles collapsed by the merge
            tris.append(t)
    return verts, tris


def export_3mf(marker, path, name="Ability Used marker"):
    """A PrusaSlicer 3MF: the marker centred on the MK4 bed, SLICER_SETTINGS as its object
    settings, and a colour change (M600) at colour_change_z()."""
    verts, tris = welded_mesh(marker)
    v_xml = "\n".join(f'     <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in verts)
    t_xml = "\n".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in tris)
    model = f"""<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:slic3rpe="http://schemas.slic3r.org/3mf/2017/06">
 <metadata name="slic3rpe:Version3mf">1</metadata>
 <metadata name="Title">{name}</metadata>
 <resources>
  <object id="1" type="model">
   <mesh>
    <vertices>
{v_xml}
    </vertices>
    <triangles>
{t_xml}
    </triangles>
   </mesh>
  </object>
 </resources>
 <build>
  <item objectid="1" transform="1 0 0 0 1 0 0 0 1 125 105 0" printable="1"/>
 </build>
</model>
"""
    settings = "\n".join(f'  <metadata type="object" key="{k}" value="{v}"/>'
                          for k, v in SLICER_SETTINGS.items())
    config = f"""<?xml version="1.0" encoding="UTF-8"?>
<config>
 <object id="1" instances_count="1">
  <metadata type="object" key="name" value="{name}"/>
{settings}
  <volume firstid="0" lastid="{len(tris) - 1}">
   <metadata type="volume" key="name" value="{name}"/>
   <metadata type="volume" key="volume_type" value="ModelPart"/>
   <metadata type="volume" key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>
   <mesh edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>
  </volume>
 </object>
</config>
"""
    colour = f"""<?xml version="1.0" encoding="utf-8"?>
<custom_gcodes_per_print_z>
<code print_z="{colour_change_z():g}" type="0" extruder="1" color="{SECOND_COLOUR}" extra="" gcode="M600"/>
<mode value="SingleExtruder"/>
</custom_gcodes_per_print_z>
"""
    types = """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>
"""
    rels = """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>
"""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", types)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/Slic3r_PE_model.config", config)
        z.writestr("Metadata/Prusa_Slicer_custom_gcode_per_print_z.xml", colour)


def main():
    OUT.mkdir(exist_ok=True)
    if CORNER_R > MARKER_H / 2:
        raise ValueError("CORNER_R can be at most MARKER_H / 2")
    marker = build()
    bb = marker.bounding_box().size
    tb = text_face().bounding_box().size
    print(f"marker: {bb.X:.1f} x {bb.Y:.1f} x {bb.Z:.1f} mm, corner radius {CORNER_R:g}")
    print(f"text: {tb.X:.1f} x {tb.Y:.1f} mm")
    print(f"colour change for the rim and text: before the layer at {colour_change_z():g} mm")
    export_stl(marker, OUT / "marker.stl")
    export_3mf(marker, OUT / "marker.3mf")
    export_step(marker, OUT / "ability_marker.step")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
