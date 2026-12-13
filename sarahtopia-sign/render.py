"""Render preview images of the sign from the STLs in ./out, in its three colours: a clear
backing, white letters and a pink "Sarah"."""

from pathlib import Path

import pyvista as pv

OUT = Path(__file__).parent / "out"
LETTER, NAME, CLEAR, WALL = "#f3f0ea", "#d63a7f", "#cfe3ee", "#9fa7b3"
CLEAR_OPACITY = 0.45


def load():
    """The layers in their places on the sign (the printable STLs are moved to the bed), as
    (mesh, colour, opacity). The backing is left out if the build skipped it."""
    layers = [(pv.read(OUT / "assembly_back.stl"), LETTER, 1.0),
              (pv.read(OUT / "assembly_sarah.stl"), NAME, 1.0)]
    backing = OUT / "assembly_backing.stl"
    if backing.exists():
        layers.insert(0, (pv.read(backing), CLEAR, CLEAR_OPACITY))
    return layers


def shot(meshes, path, camera, size=(1600, 600), zoom=1.0, parallel=False):
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("#c9c9cd")
    for mesh, color, opacity in meshes:
        p.add_mesh(mesh, color=color, opacity=opacity, smooth_shading=True,
                   split_sharp_edges=True, feature_angle=30, specular=0.2)
    p.remove_all_lights()
    p.add_light(pv.Light(position=(-500, 600, 900), focal_point=(0, 0, 0), intensity=0.85))
    p.add_light(pv.Light(position=(600, -200, 400), focal_point=(0, 0, 0), intensity=0.3))
    p.add_light(pv.Light(light_type="headlight", intensity=0.25 if camera[0][2] > 0 else 0.9))
    p.camera_position = camera
    if parallel:
        p.enable_parallel_projection()
    p.camera.zoom(zoom)
    p.screenshot(path)
    p.close()


def main():
    layers = load()

    c = (0, 0, 7)
    shot(layers, OUT / "preview_front.png", [(-120, -260, 1400), c, (0, 1, 0)], zoom=1.45,
         parallel=True)
    shot(layers, OUT / "preview_angle.png", [(-330, -420, 950), (0, 0, 0), (0, 1, 0)],
         size=(1600, 800), zoom=1.15)
    shot(layers, OUT / "preview_back.png", [(150, 420, -1000), c, (0, 1, 0)], size=(1600, 800),
         zoom=1.25)
    lift = {NAME: 60, CLEAR: -40}
    exploded = [(m.translate((0, 0, lift.get(col, 0)), inplace=False), col, op)
                for m, col, op in layers]
    shot(exploded, OUT / "preview_exploded.png", [(-300, -700, 500), (0, 0, 20), (0, 0, 1)],
         size=(1600, 900), zoom=1.15)

    # for scale: the 30 x 9 in space between the door trim and the ceiling
    back_z = min(m.bounds[4] for m, _, _ in layers)
    wall = pv.Box(bounds=(-560, 560, -560, 114.3, back_z - 5, back_z))
    door = pv.Box(bounds=(-406, 406, -2600, -114.3, back_z, back_z + 5))
    trim = pv.Box(bounds=(-450, 450, -130, -114.3, back_z, back_z + 19))
    scene = [(wall, WALL, 1.0), (door, "#7a5a3c", 1.0), (trim, "#ffffff", 1.0)] + layers
    shot(scene, OUT / "preview_on_wall.png", [(0, -300, 2600), (0, -250, 0), (0, 1, 0)],
         size=(1200, 1000), zoom=1.2)
    print("rendered previews to", OUT)


if __name__ == "__main__":
    main()
