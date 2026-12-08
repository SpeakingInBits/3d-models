"""Render preview images of the marker from out/marker.stl, with the rim and text in a second
colour above the floor, as a colour change at the top of the floor prints it."""

from pathlib import Path

import pyvista as pv

from ability_marker import FLOOR_T

OUT = Path(__file__).parent / "out"
BASE, TOP = "#2f3a4a", "#f2efe8"


def two_colour(mesh):
    """Split the mesh at the top of the floor: below in BASE, above in TOP."""
    below = mesh.clip(normal="z", origin=(0, 0, FLOOR_T + 0.01), invert=True)
    above = mesh.clip(normal="z", origin=(0, 0, FLOOR_T + 0.01), invert=False)
    return [(below, BASE), (above, TOP)]


def shot(parts, path, camera, size=(1200, 600), zoom=1.0, parallel=False):
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background("#c9c9cd")
    for mesh, color in parts:
        p.add_mesh(mesh, color=color, smooth_shading=True, split_sharp_edges=True,
                   feature_angle=30, specular=0.2)
    p.remove_all_lights()
    p.add_light(pv.Light(position=(-60, 80, 120), focal_point=(0, 0, 0), intensity=0.85))
    p.add_light(pv.Light(position=(80, -40, 40), focal_point=(0, 0, 0), intensity=0.3))
    p.add_light(pv.Light(light_type="headlight", intensity=0.3))
    p.camera_position = camera
    if parallel:
        p.enable_parallel_projection()
    p.camera.zoom(zoom)
    p.screenshot(path)
    p.close()


def main():
    parts = two_colour(pv.read(OUT / "marker.stl"))
    shot(parts, OUT / "preview_top.png", [(0, -8, 120), (0, 0, 1.5), (0, 1, 0)], zoom=1.7,
         parallel=True)
    shot(parts, OUT / "preview_angle.png", [(-45, -65, 55), (0, 0, 1.5), (0, 0, 1)], zoom=1.3)
    print("rendered previews to", OUT)


if __name__ == "__main__":
    main()
