"""Build the Xepa base avatar with Blender in background mode."""
from pathlib import Path
import json
import struct

import bpy
from mathutils import Vector

OUT = Path(__file__).resolve().parent
SCALE = 1.75 / (1271 - 197)

def point(x, depth, row):
    return ((x - 512) * SCALE, depth * SCALE, (1271 - row) * SCALE)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
armature = bpy.data.armatures.new("Rig Xepa")
rig = bpy.data.objects.new("AvatarRoot", armature)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")

def bone(name, start, end, parent=None, deform=True):
    joint = armature.edit_bones.new(name)
    joint.head, joint.tail = point(*start), point(*end)
    joint.use_deform = deform
    if parent:
        joint.parent = armature.edit_bones[parent]

bone("Hips", (512, 0, 760), (512, 0, 690))
bone("Spine", (512, 0, 690), (512, 0, 480), "Hips")
bone("Neck", (512, 0, 480), (512, 0, 458), "Spine")
bone("Head", (512, 0, 458), (512, 0, 240), "Neck")
for side, sign in (("Left", 1), ("Right", -1)):
    def joint(x, row, depth=0):
        return (512 + sign * x, depth, row)

    eye = joint(42, 335, -83)
    bone(side + "Eye", eye, joint(42, 335, -105), "Head", False)
    bone(side + "Shoulder", joint(25, 505), joint(100, 521), "Spine")
    bone(side + "UpperArm", joint(100, 521), joint(241, 531), side + "Shoulder")
    bone(side + "ForeArm", joint(241, 531), joint(350, 532), side + "UpperArm")
    bone(side + "Hand", joint(350, 532), joint(462, 539), side + "ForeArm")
    bone(side + "UpLeg", joint(57, 765), joint(69, 947, -9), "Hips")
    bone(side + "Leg", joint(69, 947, -9), joint(89, 1115), side + "UpLeg")
    bone(side + "Foot", joint(89, 1115), joint(99, 1240, -55), side + "Leg")
    bone(side + "Toe", joint(99, 1240, -55), joint(101, 1240, -98), side + "Foot")
bpy.ops.object.mode_set(mode="OBJECT")
rig.show_in_front = True

PALETTE = {
    "skin": (224, 149, 87), "scalp": (239, 164, 99),
    "ear": (213, 129, 63), "nose": (234, 154, 88),
    "hair": (84, 60, 44), "beard": (64, 46, 35), "mustache": (72, 48, 34),
    "brow": (51, 36, 27), "eye": (43, 29, 21), "mouth": (104, 55, 34),
    "shirt": (82, 73, 51), "belt": (112, 73, 46),
    "pants": (113, 77, 48), "pocket": (120, 82, 51),
    "flap": (143, 98, 63), "band": (62, 44, 33),
    "boot": (126, 73, 37), "cuff": (170, 97, 40),
    "toe": (192, 113, 53), "sole": (154, 86, 36),
}
SIZE, TILE = 256, 16
slots = {name: index for index, name in enumerate(PALETTE)}
pixels = [0.0] * (SIZE * SIZE * 4)
for name, rgb in PALETTE.items():
    index = slots[name]
    tile_x, tile_y = index % 16 * TILE, index // 16 * TILE
    for y in range(TILE):
        for x in range(TILE):
            noise = ((x // 2 * 13 + y // 2 * 7 + (x // 2 ^ y // 2) * 3) % 7) - 3
            offset = ((tile_y + y) * SIZE + tile_x + x) * 4
            pixels[offset:offset + 4] = [max(0, min(255, c + noise)) / 255 for c in rgb] + [1]
atlas = bpy.data.images.new("Atlas Xepa", width=SIZE, height=SIZE, alpha=True)
atlas.pixels.foreach_set(pixels)
atlas.filepath_raw = str(OUT / "atlas-256.png")
atlas.file_format = "PNG"
atlas.save()
atlas.pack()
material = bpy.data.materials.new("Xepa | Atlas")
material.use_nodes = True
nodes = material.node_tree.nodes
image = nodes.new("ShaderNodeTexImage")
image.image = atlas
image.interpolation = "Closest"
nodes.active = image
shader = nodes.get("Principled BSDF")
shader.inputs["Roughness"].default_value = 0.86
material.node_tree.links.new(image.outputs["Color"], shader.inputs["Base Color"])

vertices, faces, colors, weights = [], [], [], []
# A chamfered rectangular cross-section with broad planar faces.
PROFILE = ((-.58, -1), (.58, -1), (1, -.53), (1, .53),
           (.58, 1), (-.58, 1), (-1, .53), (-1, -.53))

def add_face(indices, color):
    faces.append(tuple(indices))
    colors.append(color)

def loft(rows, color, axis="z", outline=None, face_colors=None):
    start = len(vertices)
    simple = {"ear", "nose", "mouth", "eye", "brow", "mustache", "belt",
              "band", "pocket", "flap", "boot", "cuff"}
    profile = outline or (((-1, -1), (1, -1), (1, 1), (-1, 1)) if color in simple else PROFILE)
    for center, first, second, binding in rows:
        x, depth, row = center
        for u, v in profile:
            coordinates = (x + first * u, depth + second * v, row) if axis == "z" else (
                x, depth + second * v, row + first * u)
            vertices.append(point(*coordinates))
            weights.append({binding: 1.0} if isinstance(binding, str) else binding)
    count = len(profile)
    add_face(range(start + count - 1, start - 1, -1), color)
    for level in range(len(rows) - 1):
        base = start + level * count
        for index in range(count):
            following = (index + 1) % count
            face_color = face_colors.get((level, index), color) if face_colors else color
            add_face((base + index, base + following,
                      base + following + count, base + index + count), face_color)
    add_face(range(start + (len(rows) - 1) * count, start + len(rows) * count), color)

def vertical(x, data, color, binding, outline=None, face_colors=None):
    loft([((x, depth, row), width, thickness, binding)
          for row, width, depth, thickness in data], color, outline=outline, face_colors=face_colors)

vertical(512, [(197, 39, 1, 45), (225, 77, 0, 77), (253, 95, 0, 94),
               (312, 97, 0, 94), (369, 84, 1, 83), (420, 73, 4, 71), (459, 62, 4, 57),
               (482, 50, 4, 48)],
         "scalp", "Head", face_colors={(3, index): "hair" for index in (3, 4, 5)})
vertical(512, [(350, 82, -20, 71), (401, 79, -21, 66), (455, 55, -20, 48)],
         "skin", "Head")
vertical(512, [(379, 85, 4, 78), (424, 104, -8, 91),
               (467, 85, -7, 85), (503, 42, -4, 62)], "beard", "Head",
         outline=tuple((u, min(v, -.12)) for u, v in PROFILE if v != .53))

loft([((512, 3, 450), 57, 53, "Head"),
      ((512, 3, 477), 52, 47, {"Head": .45, "Neck": .55}),
      ((512, 3, 506), 56, 49, {"Neck": .55, "Spine": .45}),
      ((512, 3, 521), 56, 49, "Spine")], "skin")
vertical(512, [(301, 19, -86, 15), (353, 22, -91, 23),
               (381, 18, -98, 26)], "nose", "Head")
vertical(512, [(405, 12, -102, 6), (417, 29, -100, 7)], "mouth", "Head")
vertical(512, [(468, 86, 6, 61), (492, 105, 5, 64), (570, 96, 3, 57),
               (648, 89, 4, 49), (727, 96, 5, 54)], "shirt", "Spine")
vertical(512, [(705, 99, 4, 57), (748, 105, 4, 60)], "belt", "Hips")
vertical(512, [(741, 93, 13, 49), (785, 98, 13, 49), (818, 22, 11, 40)],
         "pants", "Hips")

for side, sign in (("Left", 1), ("Right", -1)):
    def x(distance):
        return 512 + sign * distance

    def arm(data, color):
        loft([((x(distance), depth, row), width, thickness, binding)
              for distance, row, width, depth, thickness, binding in data], color, "x")

    vertical(x(101), [(320, 11, 0, 24), (331, 19, 0, 29),
                       (366, 17, 0, 27), (387, 10, 0, 17)], "ear", "Head")
    arm([(20, 314, 9, -96, 5, "Head"), (66, 309, 12, -88, 8, "Head"),
         (79, 308, 9, -81, 7, "Head")], "brow")
    vertical(x(42), [(319, 11, -93, 4), (351, 10, -92, 4)], "eye", "Head")
    arm([(0, 399, 7, -103, 5, "Head"), (40, 398, 13, -99, 9, "Head"),
         (75, 414, 9, -72, 8, "Head")], "mustache")

    shoulder, upper, fore, hand = [side + name for name in
                                   ("Shoulder", "UpperArm", "ForeArm", "Hand")]
    arm([(61, 514, 37, 2, 41, "Spine"),
         (93, 521, 44, 1, 44, {shoulder: .65, upper: .35}),
         (125, 524, 45, 1, 43, {shoulder: .15, upper: .85}),
         (189, 530, 42, 1, 37, upper)], "shirt")
    arm([(187, 530, 41, 1, 36, upper),
         (220, 532, 39, 0, 35, {upper: .85, fore: .15}),
         (241, 533, 38, 0, 34, {upper: .5, fore: .5}),
         (265, 533, 36, 0, 32, {upper: .15, fore: .85}),
         (335, 532, 30, 0, 25, fore), (373, 532, 26, 0, 23, {fore: .3, hand: .7})], "skin")
    arm([(330, 532, 32, 0, 27, fore), (370, 532, 30, 0, 25, fore)], "band")
    arm([(343, 532, 25, 0, 22, {fore: .7, hand: .3}), (416, 536, 27, -2, 26, hand),
         (464, 540, 14, 0, 21, hand)], "skin")
    thigh, shin, foot = [side + name for name in ("UpLeg", "Leg", "Foot")]
    loft([((x(d), depth, row), width, thickness, binding)
          for d, depth, row, width, thickness, binding in [
              (51, 0, 737, 43, 54, "Hips"),
              (54, 1, 773, 46, 53, {"Hips": .38, thigh: .62}),
              (57, 4, 821, 52, 55, thigh),
              (65, -4, 923, 48, 47, {thigh: .86, shin: .14}),
              (70, -9, 947, 45, 45, {thigh: .5, shin: .5}),
              (76, -5, 976, 46, 44, {thigh: .12, shin: .88}),
              (85, 3, 1035, 67, 51, shin), (87, 1, 1087, 42, 41, shin)]],
         "pants")
    vertical(x(103), [(822, 30, -26, 36), (855, 32, -30, 34),
                       (934, 29, -27, 29)], "pocket", thigh)
    vertical(x(105), [(816, 23, -31, 34), (844, 36, -35, 38),
                       (869, 42, -34, 34)], "flap", thigh)
    vertical(x(89), [(1078, 58, 2, 53), (1129, 56, 1, 49)], "cuff",
             {shin: .75, foot: .25})
    vertical(x(91), [(1100, 44, 1, 42), (1178, 48, -3, 49),
                      (1224, 56, -18, 61)], "boot", foot)
    vertical(x(101), [(1185, 45, -34, 65), (1208, 60, -36, 77),
                       (1241, 62, -34, 78)], "toe", foot)
    vertical(x(101), [(1231, 67, -35, 83), (1271, 68, -36, 84)], "sole", foot)

mesh = bpy.data.meshes.new("Corpo low-poly")
mesh.from_pydata(vertices, [], faces)
mesh.update()
body = bpy.data.objects.new("Xepa | Corpo", mesh)
scene.collection.objects.link(body)
body.parent = rig
body.data.materials.append(material)
uv = mesh.uv_layers.new(name="Atlas")
for polygon, color in zip(mesh.polygons, colors, strict=True):
    tile = slots[color]
    start_x, start_y = tile % 16 * TILE, tile // 16 * TILE
    # Repeat the perimeter coordinates for caps with eight corners.
    corners = ((2, 2), (13, 2), (13, 13), (2, 13)) if polygon.loop_total == 4 else (
        (5, 2), (10, 2), (13, 5), (13, 10), (10, 13), (5, 13), (2, 10), (2, 5))
    if polygon.loop_total == 6:
        corners = ((3, 2), (12, 2), (14, 7), (12, 13), (3, 13), (1, 7))
    for loop, (u, v) in zip(polygon.loop_indices, corners, strict=True):
        uv.data[loop].uv = ((start_x + u) / SIZE, (start_y + v) / SIZE)

for joint in armature.bones:
    if joint.use_deform:
        body.vertex_groups.new(name=joint.name)
for index, binding in enumerate(weights):
    for name, weight in binding.items():
        body.vertex_groups[name].add([index], weight, "REPLACE")
modifier = body.modifiers.new("Rig Xepa", "ARMATURE")
modifier.object = rig
rig.select_set(False)
body.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.normals_make_consistent(inside=False)
bpy.ops.object.mode_set(mode="OBJECT")

reference = bpy.data.objects.new("Referência frontal", None)
reference.empty_display_type = "IMAGE"
reference.data = bpy.data.images.load(str(OUT / "referencia-frontal.png"))
reference.data.pack()
scene.collection.objects.link(reference)
reference.rotation_euler.x = 1.57079632679
reference.location = (0, .29, (1271 - 768) * SCALE)
reference.empty_display_size = 1536 * SCALE
reference.hide_set(True)
reference.hide_render = True

def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()

camera = bpy.data.objects.new("Vista frontal", bpy.data.cameras.new("Vista frontal"))
scene.collection.objects.link(camera)
camera.location = (0, -4, .875)
aim(camera, (0, 0, .875))
camera.data.type = "ORTHO"
camera.data.ortho_scale = 2.06
scene.camera = camera
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "TEXTURE"
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = "BOTH"
scene.display.shading.show_shadows = False
scene.display.shading.background_type = "WORLD"
scene.world = bpy.data.worlds.new("Fundo")
scene.world.color = (.028, .028, .035)
scene.render.resolution_x = 880
scene.render.resolution_y = 880
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = "//previa-frontal-v003.png"
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.shading.color_type = "TEXTURE"
            area.spaces.active.overlay.show_overlays = False

# Confirm that the armature moves both an arm and a leg, then save in rest pose.
for name in ("LeftForeArm", "RightLeg"):
    pose_joint = rig.pose.bones[name]
    child_name = pose_joint.children[0].name
    before = rig.pose.bones[child_name].head.copy()
    pose_joint.rotation_mode = "XYZ"
    pose_joint.rotation_euler.x = 0.65
    bpy.context.view_layer.update()
    assert (rig.pose.bones[child_name].head - before).length > 0.04, name
    pose_joint.rotation_euler.x = 0
    bpy.context.view_layer.update()

bpy.context.preferences.filepaths.save_version = 0

bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "xepa-avatar-v003.blend"))
rig.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(OUT / "xepa-avatar-v003.glb"),
                          use_selection=True, export_animations=False, export_yup=True)

glb = (OUT / "xepa-avatar-v003.glb").read_bytes()
size, kind = struct.unpack_from("<I4s", glb, 12)
assert kind == b"JSON"
asset = json.loads(glb[20:20 + size])
primitives = asset["meshes"][0]["primitives"]
assert len(asset["meshes"]) == len(primitives) == len(asset["materials"]) == 1
assert {"JOINTS_0", "WEIGHTS_0", "TEXCOORD_0"} <= primitives[0]["attributes"].keys()
joint_names = {asset["nodes"][index]["name"] for index in asset["skins"][0]["joints"]}
assert {"Head", "Neck", "Spine", "LeftEye", "RightEye", "LeftHand", "RightHand",
        "LeftFoot", "RightFoot"} <= joint_names
assert all(abs(sum(binding.values()) - 1) < 1e-6 for binding in weights)
triangles = asset["accessors"][primitives[0]["indices"]]["count"] // 3
print(f"XEPA: {triangles} triangles, {len(joint_names)} joints, {len(glb)} bytes")

bpy.ops.render.render(write_still=True)

camera.location = (1.3, 4, 1.76)
aim(camera, (0, 0, 1.5))
camera.data.ortho_scale = .8
scene.render.filepath = "//previa-nuca-v003.png"
bpy.ops.render.render(write_still=True)