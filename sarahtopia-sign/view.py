"""Open an interactive 3D window of the assembled sign from the STLs in ./out.

Drag to rotate, scroll to zoom, shift-drag to pan. Press E to toggle an exploded view
("Sarah" lifted out of its pocket), and Q to close.

    .venv/Scripts/python sarahtopia-sign/view.py
"""

from pathlib import Path

import pyvista as pv

OUT = Path(__file__).parent / "out"
CONFIGURATOR = False    # an interactive viewer, not a model
LETTER, NAME = "#f3f0ea", "#d63a7f"


def main():
    back = pv.read(OUT / "assembly_back.stl")
    name = pv.read(OUT / "assembly_sarah.stl")
    p = pv.Plotter(title="SarahTopia sign", window_size=(1400, 700))
    p.set_background("#c9c9cd")
    p.add_mesh(back, color=LETTER, smooth_shading=True, split_sharp_edges=True, feature_angle=30)
    actor = p.add_mesh(name, color=NAME, smooth_shading=True, split_sharp_edges=True,
                       feature_angle=30)
    exploded = [False]

    def toggle():
        exploded[0] = not exploded[0]
        actor.position = (0, 0, 60 if exploded[0] else 0)
        p.render()

    p.add_key_event("e", toggle)
    p.add_text("drag: rotate   scroll: zoom   E: exploded view   Q: close", font_size=10)
    p.camera_position = [(-330, -420, 950), (0, 0, 0), (0, 1, 0)]
    p.show()


if __name__ == "__main__":
    main()
