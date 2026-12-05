"""Export preview meshes with FreeCAD Python; render with background Blender."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "v23"


def export_meshes(path):
    import FreeCAD as App

    doc = App.openDocument(str(OUTPUT / "acer-homelab.FCStd"))
    objects = list(doc.PrintedParts.Group)
    objects += [doc.Body, doc.Body001]
    objects += [o for o in doc.Hardware.Group if "Shape" in o.PropertiesList]
    objects += list(doc.MetalInserts.Group)
    objects.append(doc.AlignmentSkeleton)
    records = []
    for obj in objects:
        shape = obj.Shape.copy()
        shape.Placement = obj.getGlobalPlacement()
        palette = [list(obj.PreviewColor[:3])]
        triangle_materials = []
        if "NativeAppearance" in obj.PropertiesList and len(obj.NativeAppearance) > 1:
            if len(obj.NativeAppearance) != len(shape.Faces):
                raise ValueError(f"Native face/material count mismatch: {obj.Name}")
            vertices, triangles = [], []
            palette = []
            for face, appearance in zip(shape.Faces, obj.NativeAppearance):
                color = list(appearance.DiffuseColor[:3])
                if color not in palette:
                    palette.append(color)
                points, facets = face.tessellate(0.12)
                offset = len(vertices)
                vertices.extend(points)
                triangles.extend(tuple(i + offset for i in facet) for facet in facets)
                triangle_materials.extend([palette.index(color)] * len(facets))
        else:
            vertices, triangles = shape.tessellate(0.12)
        records.append({
            "id": obj.Name,
            "name": obj.Label,
            "color": list(obj.PreviewColor),
            "palette": palette,
            "triangle_materials": triangle_materials,
            "lid": bool(obj.LidComponent) if "LidComponent" in obj.PropertiesList else False,
            "fixture": obj.Name == "AlignmentSkeleton",
            "metal": (obj in doc.MetalInserts.Group or obj.Name in ("Body001", "Radiator", "DaughterUsbSocket", "FanCover")
                      or obj.Name.startswith("MainPort")),
            "vertices": [[round(v.x * 0.001, 7), round(v.y * 0.001, 7), round(v.z * 0.001, 7)]
                         for v in vertices],
            "triangles": triangles,
        })
    path.write_text(json.dumps(records))
    App.closeDocument(doc.Name)
    print(f"Exported {len(records)} preview meshes to {path}")


def render_meshes(path):
    import bpy
    from mathutils import Vector

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 2
    scene.render.resolution_x = 1400
    scene.render.resolution_y = 1050
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.world.color = (0.2, 0.2, 0.2)
    bpy.context.preferences.filepaths.save_version = 0
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "MILLIMETERS"
    lids = []
    fixtures = []
    hardware_objects = []
    fan_objects = []
    for record in json.loads(path.read_text()):
        mesh = bpy.data.meshes.new(record["name"])
        mesh.from_pydata(record["vertices"], [], record["triangles"])
        mesh.update()
        obj = bpy.data.objects.new(record["name"], mesh)
        scene.collection.objects.link(obj)
        metal = record.get("metal", False)
        for i, color in enumerate(record.get("palette", [record["color"][:3]])):
            material = bpy.data.materials.new(f"{record['name']} {i}")
            material.diffuse_color = (*color, 1)
            material.use_nodes = True
            shader = material.node_tree.nodes.get("Principled BSDF")
            shader.inputs["Base Color"].default_value = (*color, 1)
            shader.inputs["Roughness"].default_value = 0.55
            shader.inputs["Metallic"].default_value = 0.55 if metal else 0
            obj.data.materials.append(material)
        for polygon, index in zip(mesh.polygons, record.get("triangle_materials", [])):
            polygon.material_index = index
        obj.color = obj.data.materials[0].diffuse_color
        if record.get("id") in ("BlowerFan", "FanCover", "FanImpeller", "FanHub",
                                "FanCable", "FanCablePlug", "FanBoardHeader"):
            fan_objects.append(obj)
        if record.get("fixture"):
            fixtures.append(obj)
            obj.hide_render = True
            obj.hide_set(True)
        else:
            hardware_objects.append(obj)
        if record["lid"]:
            lids.append(obj)

    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.0172))
    ground = bpy.context.object
    ground.name = "Preview ground (not hardware)"
    ground_material = bpy.data.materials.new("Ground")
    ground_material.diffuse_color = (0.8, 0.82, 0.85, 1)
    ground.data.materials.append(ground_material)
    ground.hide_set(True)
    centre = Vector((0.142, 0.109, 0))
    bpy.ops.object.camera_add(location=(-0.40, -0.44, 0.60))
    camera = bpy.context.object
    camera.rotation_euler = (centre - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 0.45
    camera.data.clip_start = 0.001
    scene.camera = camera
    for name, location, energy, size in (
        ("Key", (-0.2, -0.2, 0.6), 0.6, 0.5),
        ("Fill", (0.5, 0.1, 0.45), 0.3, 0.4),
        ("Rim", (0.1, 0.5, 0.5), 0.4, 0.35),
    ):
        light = bpy.data.lights.new(name, "AREA")
        light.energy = energy
        light.shape = "DISK"
        light.size = size
        obj = bpy.data.objects.new(name, light)
        scene.collection.objects.link(obj)
        obj.location = location
        obj.rotation_euler = (centre - obj.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(OUTPUT / "closed-case.png")
    bpy.ops.render.render(write_still=True)
    for obj in lids:
        obj.hide_render = True
        obj.hide_set(True)
    scene.render.filepath = str(OUTPUT / "open-case.png")
    bpy.ops.render.render(write_still=True)
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.shading.color_type = "MATERIAL"
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT / "acer-homelab.blend"))
    for obj in hardware_objects:
        obj.hide_render = obj not in fan_objects
    centre = Vector((0.221, 0.059, 0.006))
    camera.location = (0.30, 0.16, 0.20)
    camera.rotation_euler = (centre - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = 0.11
    scene.render.filepath = str(OUTPUT / "fan-detail.png")
    bpy.ops.render.render(write_still=True)
    for obj in hardware_objects:
        obj.hide_render = True
    for obj in fixtures:
        obj.hide_render = False
        obj.hide_set(False)
    centre = Vector((0.105, 0.067, 0.004))
    camera.location = (-0.40, -0.44, 0.60)
    camera.rotation_euler = (centre - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = 0.28
    ground.location.z = -0.0002
    scene.render.filepath = str(OUTPUT / "alignment-skeleton.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--export-meshes", type=Path)
    mode.add_argument("--render-meshes", type=Path)
    options = parser.parse_args(args)
    if options.export_meshes:
        export_meshes(options.export_meshes)
    else:
        render_meshes(options.render_meshes)
