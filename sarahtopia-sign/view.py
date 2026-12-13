"""Open an interactive 3D window of the sign from out/sarahtopia_sign.stl, coloured by height the
way the two colour changes print it.

Drag to rotate, scroll to zoom, shift-drag to pan, and Q to close.

    .venv/Scripts/python sarahtopia-sign/view.py
"""

from pathlib import Path

import pyvista as pv

from render import colour_bands

OUT = Path(__file__).parent / "out"


def main():
    p = pv.Plotter(title="SarahTopia sign", window_size=(1400, 700))
    p.set_background("#c9c9cd")
    for mesh, color, opacity in colour_bands(pv.read(OUT / "sarahtopia_sign.stl")):
        p.add_mesh(mesh, color=color, opacity=opacity, smooth_shading=True,
                   split_sharp_edges=True, feature_angle=30)
    p.add_text("drag: rotate   scroll: zoom   Q: close", font_size=10)
    p.camera_position = [(-110, -140, 300), (0, 0, 0), (0, 1, 0)]
    p.show()


if __name__ == "__main__":
    main()
