"""Finish the applique in Blender: reduce the full-resolution mesh from applique.py, export the STL
to print, render the previews and save out/applique.blend.

The .blend is set up in millimetres with the applique as a smooth-shaded object called
"Applique", ready to sculpt on. Export it again with File > Export > STL.

Run from the repo root after applique.py (Blender 4.2 or newer):

    "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b -P baroque-applique/finish_in_blender.py
"""

import math
from pathlib import Path

import bmesh
import bpy

OUT = Path(__file__).resolve().parent / "out"
CONFIGURATOR = False    # runs inside Blender, not in the configurator app
TARGET_TRIANGLES = 300_000   # far more detail than a 0.4 mm nozzle prints, and a 15 MB STL
SAMPLES = 64


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 0.001      # 1 Blender unit = 1 mm
    scene.unit_settings.length_unit = "MILLIMETERS"
    return scene


def material(name, color, roughness, subsurface=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    if subsurface:
        bsdf.inputs["Subsurface Weight"].default_value = subsurface
        bsdf.inputs["Subsurface Radius"].default_value = (1.0, 0.9, 0.8)
        bsdf.inputs["Subsurface Scale"].default_value = 0.6
    return mat


def wood():
    """Stained pine boards, like the photo: stretched noise for grain, darker in the grooves."""
    mat = bpy.data.materials.new("Wood")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.7
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.5, 40.0, 1.0)   # the plane is 1 x 1 before scaling
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Distortion"].default_value = 1.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.10, 0.055, 0.03, 1)
    ramp.color_ramp.elements[1].color = (0.30, 0.18, 0.10, 1)
    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def open_edges(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bad = sum(not e.is_manifold for e in bm.edges) + sum(not v.is_manifold for v in bm.verts)
    bm.free()
    return bad


def load_applique():
    """Import the full mesh, reduce it, and export the STL to print."""
    bpy.ops.wm.ply_import(filepath=str(OUT / "applique_full.ply"))
    obj = bpy.context.selected_objects[0]
    obj.name = "Applique"
    bpy.context.view_layer.objects.active = obj
    full = len(obj.data.polygons)
    dec = obj.modifiers.new("Reduce", "DECIMATE")
    dec.ratio = min(1.0, TARGET_TRIANGLES / full)
    bpy.ops.object.modifier_apply(modifier=dec.name)
    bad = open_edges(obj)
    print(f"reduced {full} triangles to {len(obj.data.polygons)}, "
          f"non-manifold edges and vertices: {bad}")
    if bad:
        raise RuntimeError("reducing the mesh opened it; raise TARGET_TRIANGLES")
    bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
    obj.location = (0, 0, obj.dimensions.z / 2)
    d = obj.dimensions
    print(f"applique {d.x:.1f} x {d.y:.1f} x {d.z:.1f} mm")
    bpy.ops.wm.stl_export(filepath=str(OUT / "applique.stl"), export_selected_objects=True)
    print("wrote", OUT / "applique.stl")
    bpy.ops.object.shade_auto_smooth(angle=math.radians(50))
    obj.data.materials.append(material("Resin", (0.92, 0.91, 0.88), 0.45, subsurface=0.15))
    return obj


def boards(size):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    board = bpy.context.object
    board.name = "Boards"
    board.scale = (size[0], size[1], 1)
    board.data.materials.append(wood())
    board.hide_select = True
    return board


def light(name, kind, location, rotation, energy, size=None):
    data = bpy.data.lights.new(name, kind)
    data.energy = energy
    if size:
        data.size = size
    obj = bpy.data.objects.new(name, data)
    obj.location = location
    obj.rotation_euler = [math.radians(a) for a in rotation]
    bpy.context.scene.collection.objects.link(obj)
    return obj


def camera(name, location, rotation, ortho_scale=None, lens=50):
    data = bpy.data.cameras.new(name)
    data.clip_start, data.clip_end = 1, 5000
    if ortho_scale:
        data.type = "ORTHO"
        data.ortho_scale = ortho_scale
    else:
        data.lens = lens
    obj = bpy.data.objects.new(name, data)
    obj.location = location
    obj.rotation_euler = [math.radians(a) for a in rotation]
    bpy.context.scene.collection.objects.link(obj)
    return obj


def render(scene, cam, path, size):
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print("rendered", path)


def main():
    scene = reset()
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.15
    scene.world = world

    obj = load_applique()
    w, h = obj.dimensions.x, obj.dimensions.y
    boards((w * 1.6, h * 2.4))
    # a soft key light low from the top left to rake across the carving, and a fill
    light("Key", "AREA", (-w * 0.6, h * 1.2, w * 0.7), (-55, -35, 0), 2.5e6, size=w * 0.5)
    light("Fill", "AREA", (w * 0.8, -h * 1.0, w * 0.9), (40, 30, 0), 6e5, size=w)

    front = camera("Front", (0, 0, w * 2), (0, 0, 0), ortho_scale=w * 1.12)
    angle = camera("Angle", (w * 0.05, -w * 0.95, w * 0.75), (52, 0, 3), lens=60)
    render(scene, front, OUT / "preview_front.png", (1600, 640))
    render(scene, angle, OUT / "preview_angle.png", (1600, 900))

    # save for sculpting: the applique selected and active, front camera
    scene.camera = front
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "applique.blend"), compress=True)
    print("saved", OUT / "applique.blend")


main()
