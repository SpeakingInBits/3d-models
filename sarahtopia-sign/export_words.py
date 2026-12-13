"""Export TOPIA and "Sarah" as two whole, uncut words, for cutting and arranging yourself in a
slicer or CAD tool.

Uses the lettering, sizes and thicknesses from sarahtopia_sign.py. The words are plain solids,
without the outline, the pocket or the cuts. Run from the repo root:

    .venv/Scripts/python sarahtopia-sign/export_words.py

Outputs go to sarahtopia-sign/out/words:
    topia.stl, sarah.stl - each word on its own, lying flat
    sarahtopia_words.3mf - both words in their places on the sign, "Sarah" on the front of TOPIA,
                           as two objects; PrusaSlicer keeps their positions
    sarahtopia_words.step - the same, for CAD tools
"""

from pathlib import Path

from build123d import Compound, Mesher, Plane, Pos, export_step, extrude

from sarahtopia_sign import BACK_T, NAME, NAME_T, WORD, fuse, layout, save_stl

OUT = Path(__file__).parent / "out" / "words"
CONFIGURATOR = False    # a helper for the sign, not in the configurator app


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    letters, name = layout()
    word = extrude(fuse(letters), amount=BACK_T)
    word.label = WORD
    name_solid = extrude(Plane.XY.offset(BACK_T) * name, amount=NAME_T)
    name_solid.label = NAME

    save_stl(word, OUT / "topia.stl")
    save_stl(Pos(0, 0, -BACK_T) * name_solid, OUT / "sarah.stl")

    mesher = Mesher()
    mesher.add_shape(word, linear_deflection=0.05, angular_deflection=0.2, part_number=WORD)
    mesher.add_shape(name_solid, linear_deflection=0.05, angular_deflection=0.2,
                     part_number=NAME)
    mesher.write(OUT / "sarahtopia_words.3mf")
    export_step(Compound([word, name_solid]), OUT / "sarahtopia_words.step")

    for label, solid in ((WORD, word), (NAME, name_solid)):
        s = solid.bounding_box().size
        print(f"{label}: {s.X:.0f} x {s.Y:.0f} x {s.Z:.0f} mm")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
