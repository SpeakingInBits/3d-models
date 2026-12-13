"""SarahTopia sign, printed in one piece: the word TOPIA in block letters with "Sarah" in script
stacked on the front, on a thin clear backing, in the style of initial-and-name signs.

It's one solid in three bands, printed with two colour changes:
    clear  - the backing, a rounded rectangle behind everything
    white  - TOPIA, joined to a copy of the shape of "Sarah" so the name has white behind it
             everywhere, including where it crosses the O's hole and the gaps between letters
    pink   - "Sarah" itself, on top

The whole sign fits the MK4's bed, so it's as big as the bed allows.

All dimensions are in millimetres. Change the parameters below and re-run from the repo root:

    .venv/Scripts/python sarahtopia-sign/sarahtopia_sign.py

Outputs go to sarahtopia-sign/out:
    sarahtopia_sign.3mf  - PrusaSlicer project: 0.2 mm layers and both colour changes built in
    sarahtopia_sign.stl  - the bare shape, for other slicers
    sarahtopia_sign.step - for viewing/editing in other CAD tools

Axes: X runs left to right across the sign, Y up the wall, Z out of the wall towards the room.
The sign prints lying flat, back on the bed.
"""

import zipfile
from pathlib import Path

from build123d import Plane, Pos, RectangleRounded, Sketch, Text, export_step, export_stl, extrude

# ---------------------------------------------------------------- lettering
WORD = "TOPIA"
WORD_FONT = "C:/Windows/Fonts/Montserrat-Black.ttf"
NAME = "Sarah"
NAME_FONT = "C:/Windows/Fonts/SCRIPTBL.TTF"   # Script MT Bold
NAME_WIDTH = 0.6         # width of "Sarah" as a fraction of the width of TOPIA
NAME_SHIFT = 0.0, -0.06  # move "Sarah" right and up, as fractions of TOPIA's height

# ---------------------------------------------------------------- printer (Prusa MK4)
BED_X, BED_Y = 250.0, 210.0
BED_MARGIN = 5.0         # kept clear at the edges of the bed

# ---------------------------------------------------------------- layers, bottom to top
BACKING_T = 2.0          # clear backing; thin, so clear filament stays see-through
BACK_T = 6.0             # white letters
NAME_T = 3.0             # pink "Sarah", standing on the letters
BACKING_MARGIN = 5.0     # how far the backing reaches past the lettering on every side
BACKING_CORNER_R = 4.0

# ---------------------------------------------------------------- slicing, in the 3MF
LAYER_H = 0.2            # every layer thickness above must be a whole number of these
COLOURS = ["#CFE3EE", "#F3F0EA", "#D63A7F"]   # clear, white, pink: PrusaSlicer's preview only
# STL tessellation. Much finer and the long script curves come out with cracks between
# neighbouring triangles; 0.05 mm is still far finer than a printer can show.
STL_TOLERANCE = 0.05
STL_ANGULAR_TOLERANCE = 0.3

OUT = Path(__file__).parent / "out"


# ---------------------------------------------------------------- 2D layout
def sized_text(txt, font_path, size_for):
    """Text centred on the origin, rescaled from a 100 mm trial by size_for(width, height)."""
    trial = Text(txt, 100, font_path=font_path).bounding_box().size
    return Text(txt, 100 * size_for(trial.X, trial.Y), font_path=font_path)


def fuse(faces):
    """One sketch from overlapping faces (script letters overlap where they join)."""
    sketch = Sketch() + faces[0]
    for f in faces[1:]:
        sketch += f
    return sketch


def layout():
    """The letters of WORD left to right, and the fused NAME, as 2D faces, as big as the bed
    allows with the backing round them."""
    max_w = BED_X - 2 * BED_MARGIN - 2 * BACKING_MARGIN
    max_h = BED_Y - 2 * BED_MARGIN - 2 * BACKING_MARGIN
    word = sized_text(WORD, WORD_FONT, lambda w, h: min(max_w / w, max_h / h))
    letters = sorted(word.faces(), key=lambda f: f.bounding_box().min.X)
    wb = word.bounding_box().size
    name = sized_text(NAME, NAME_FONT, lambda w, h: NAME_WIDTH * wb.X / w)
    name = Pos(NAME_SHIFT[0] * wb.Y, NAME_SHIFT[1] * wb.Y) * fuse(name.faces())
    return letters, name


# ---------------------------------------------------------------- 3D
def bands():
    """The three colour bands as solids, bottom to top: backing, letters, name."""
    letters, name = layout()
    bb = fuse(letters).bounding_box()
    rect = Pos(bb.center().X, bb.center().Y) * RectangleRounded(
        bb.size.X + 2 * BACKING_MARGIN, bb.size.Y + 2 * BACKING_MARGIN, BACKING_CORNER_R)
    backing = extrude(rect, amount=BACKING_T)
    white = extrude(Plane.XY.offset(BACKING_T) * fuse(letters + name.faces()), amount=BACK_T)
    pink = extrude(Plane.XY.offset(BACKING_T + BACK_T) * name, amount=NAME_T)
    return backing, white, pink


def colour_change_heights():
    """Top of the first layer of the white and of the pink band, where PrusaSlicer's colour
    changes go."""
    for t in (BACKING_T, BACK_T, NAME_T):
        if abs(round(t / LAYER_H) * LAYER_H - t) > 1e-6:
            raise ValueError(f"{t} mm is not a whole number of {LAYER_H} mm layers")
    return [round(BACKING_T + LAYER_H, 3), round(BACKING_T + BACK_T + LAYER_H, 3)]


def save_stl(shape, path):
    export_stl(shape, path, tolerance=STL_TOLERANCE, angular_tolerance=STL_ANGULAR_TOLERANCE)


def welded_mesh(shape):
    """Triangles of shape sharing their vertices.

    tessellate() gives each CAD face its own copy of the vertices along its edges. An STL doesn't
    care, but a 3MF joins triangles by vertex number, and PrusaSlicer doesn't merge duplicates:
    unwelded, the mesh is full of open seams that the slicer "repairs" into broken letters.
    """
    raw_verts, raw_tris = shape.tessellate(STL_TOLERANCE, STL_ANGULAR_TOLERANCE)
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


def export_3mf(sign, path, name="SarahTopia sign"):
    """A PrusaSlicer 3MF: the sign centred on the bed, LAYER_H layers as its object setting, and
    colour changes (M600) at colour_change_heights()."""
    verts, tris = welded_mesh(sign)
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
  <item objectid="1" transform="1 0 0 0 1 0 0 0 1 {BED_X / 2:g} {BED_Y / 2:g} 0" printable="1"/>
 </build>
</model>
"""
    config = f"""<?xml version="1.0" encoding="UTF-8"?>
<config>
 <object id="1" instances_count="1">
  <metadata type="object" key="name" value="{name}"/>
  <metadata type="object" key="layer_height" value="{LAYER_H:g}"/>
  <volume firstid="0" lastid="{len(tris) - 1}">
   <metadata type="volume" key="name" value="{name}"/>
   <metadata type="volume" key="volume_type" value="ModelPart"/>
   <metadata type="volume" key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>
   <mesh edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>
  </volume>
 </object>
</config>
"""
    codes = "\n".join(
        f'<code print_z="{z:g}" type="0" extruder="1" color="{c}" extra="" gcode="M600"/>'
        for z, c in zip(colour_change_heights(), COLOURS[1:]))
    colours = f"""<?xml version="1.0" encoding="utf-8"?>
<custom_gcodes_per_print_z>
{codes}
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
        z.writestr("Metadata/Prusa_Slicer_custom_gcode_per_print_z.xml", colours)


def main():
    OUT.mkdir(exist_ok=True)
    for old in list(OUT.glob("*.stl")) + list(OUT.glob("*.png")) + list(OUT.glob("*.3mf")):
        old.unlink()
    backing, white, pink = bands()
    sign = backing + white + pink
    if len(sign.solids()) != 1 or not sign.is_valid:
        raise RuntimeError("the sign didn't come out as one valid solid")
    s = sign.bounding_box().size
    print(f"sign: {s.X:.0f} x {s.Y:.0f} mm ({s.X / 25.4:.1f} x {s.Y / 25.4:.1f} in), "
          f"{s.Z:g} mm thick")
    lb = white.bounding_box().size
    print(f"letters: {lb.Y:.0f} mm tall; {NAME}: {pink.bounding_box().size.X:.0f} mm wide")
    z1, z2 = colour_change_heights()
    print(f"colour changes: before the layers at {z1:g} mm (white) and {z2:g} mm (pink)")
    print(f"solid volume {sign.volume / 1000:.0f} cm3")
    save_stl(sign, OUT / "sarahtopia_sign.stl")
    export_3mf(sign, OUT / "sarahtopia_sign.3mf")
    export_step(sign, OUT / "sarahtopia_sign.step")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
