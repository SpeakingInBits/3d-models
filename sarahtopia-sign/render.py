"""Render preview images of the sign from out/sarahtopia_sign.stl, coloured by height the way the
two colour changes print it: clear backing, white letters, pink "Sarah"."""

from pathlib import Path

import pyvista as pv

from sarahtopia_sign import BACK_T, BACKING_T

OUT = Path(__file__).parent / "out"
CLEAR, LETTER, NAME, WALL = "#cfe3ee", "#f3f0ea", "#d63a7f", "#9fa7b3"


def colour_bands(mesh):
    """The mesh cut at the two colour changes, as (mesh, colour, opacity)."""
    z1, z2 = BACKING_T + 0.01, BACKING_T + BACK_T + 0.01
    clear = mesh.clip(normal="z", origin=(0, 0, z1), invert=True)
    rest = mesh.clip(normal="z", origin=(0, 0, z1), invert=False)
    white = rest.clip(normal="z", origin=(0, 0, z2), invert=True)
    pink = rest.clip(normal="z", origin=(0, 0, z2), invert=False)
    return [(clear, CLEAR, 0.55), (white, LETTER, 1.0), (pink, NAME, 1.0)]


def shot(meshes, path, camera, size=(1600, 600), zoom=1.0, parallel=False):
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("#c9c9cd")
    for mesh, color, opacity in meshes:
        p.add_mesh(mesh, color=color, opacity=opacity, smooth_shading=True,
                   split_sharp_edges=True, feature_angle=30, specular=0.2)
    p.remove_all_lights()
    p.add_light(pv.Light(position=(-150, 200, 300), focal_point=(0, 0, 0), intensity=0.85))
    p.add_light(pv.Light(position=(200, -60, 120), focal_point=(0, 0, 0), intensity=0.3))
    p.add_light(pv.Light(light_type="headlight", intensity=0.25))
    p.camera_position = camera
    if parallel:
        p.enable_parallel_projection()
    p.camera.zoom(zoom)
    p.screenshot(path)
    p.close()


def main():
    layers = colour_bands(pv.read(OUT / "sarahtopia_sign.stl"))
    c = (0, 0, 5)
    shot(layers, OUT / "preview_front.png", [(-40, -80, 450), c, (0, 1, 0)], zoom=1.6,
         parallel=True)
    shot(layers, OUT / "preview_angle.png", [(-110, -140, 300), (0, 0, 0), (0, 1, 0)],
         size=(1600, 800), zoom=1.25)

    # in a 30 x 9 in space above a door, for scale
    wall = pv.Box(bounds=(-560, 560, -560, 114.3, -5, 0))
    door = pv.Box(bounds=(-406, 406, -2600, -114.3, 0, 5))
    trim = pv.Box(bounds=(-450, 450, -130, -114.3, 0, 19))
    scene = [(wall, WALL, 1.0), (door, "#7a5a3c", 1.0), (trim, "#ffffff", 1.0)] + layers
    shot(scene, OUT / "preview_on_wall.png", [(0, -300, 2600), (0, -250, 0), (0, 1, 0)],
         size=(1200, 1000), zoom=1.2)
    print("rendered previews to", OUT)


if __name__ == "__main__":
    main()
