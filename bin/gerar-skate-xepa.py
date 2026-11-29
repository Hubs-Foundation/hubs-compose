"""Generate the original low-poly Xepa skateboard using Blender."""
from math import pi
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "services/hubs/src/assets/xepa-skate/skate.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, color, metallic=0, roughness=.65):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    return mat


grip = material("Lixa grafite", (.028, .033, .048), roughness=.95)
maple = material("Borda laminada", (.46, .23, .095))
pink = material("Base magenta", (.52, .022, .24))
metal = material("Aço acetinado", (.27, .31, .38), .65, .36)
cyan = material("Uretano ciano", (.03, .64, .65))
hub = material("Cubo grafite", (.07, .095, .13), .35, .45)

# Blender Y becomes glTF -Z, the forward axis in the game. Origin is at wheel contact.
rows = ((-.415, .044, .118), (-.387, .083, .109), (-.332, .101, .085),
        (-.258, .104, .064), (.248, .104, .064), (.329, .103, .085),
        (.388, .083, .113), (.42, .043, .126))
vertices = [(side * w, y, z + top) for y, w, z in rows
            for side, top in ((-1, 0), (1, 0), (1, .012), (-1, .012))]
faces = [(0, 1, 2, 3)]
for index in range(len(rows) - 1):
    for side in range(4):
        a = 4 * index + side
        b = 4 * index + (side + 1) % 4
        faces.append((b, a, a + 4, b + 4))
faces.append(tuple(reversed(range(len(vertices) - 4, len(vertices)))))
mesh = bpy.data.meshes.new("Shape chanfrado")
mesh.from_pydata(vertices, [], faces)
deck = bpy.data.objects.new("Deck", mesh)
bpy.context.collection.objects.link(deck)
for mat in (maple, grip, pink):
    mesh.materials.append(mat)
for face in mesh.polygons[1:-1]:
    face.material_index = (2, 0, 1, 0)[(face.index - 1) % 4]


def cube(name, position, dimensions, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=position)
    obj = bpy.context.object
    obj.name, obj.dimensions = name, dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)


def cylinder(name, position, radius, depth, mat, across=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius, depth=depth, location=position,
                                       rotation=(0, pi / 2 if across else 0, 0))
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


for end, y in (("Front", .256), ("Rear", -.256)):
    cube("Truck." + end, (0, y, .053), (.119, .067, .021), metal)
    cylinder("Axle." + end, (0, y, .027), .008, .216, metal)
    for side, x in (("L", -.093), ("R", .093)):
        wheel = cylinder(f"Wheel.{end}.{side}", (x, y, .027), .027, .030, cyan)
        wheel.data.materials.append(hub)
        for face in wheel.data.polygons:
            if abs(face.normal.z) > .99:
                face.material_index = 1
        for y_offset in (-.021, .021):
            cylinder("Bolt", (x * .4, y + y_offset, .078), .0035, .003, metal, across=False)

mesh.update()
bpy.ops.export_scene.gltf(filepath=str(OUTPUT), export_yup=True, export_animations=False)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "docs/insumos/xepa-skate.blend"))

