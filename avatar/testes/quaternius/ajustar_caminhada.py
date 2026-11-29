"""Adjust the transferred walk and check hand clearance and sole height."""
from math import radians
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

OUT = Path(__file__).resolve().parent
scene = bpy.context.scene
rig = bpy.data.objects["AvatarRoot"]
body = bpy.data.objects["Xepa | Corpo"]
frames = range(scene.frame_start, scene.frame_end + 1)
up = Vector((0, 0, 1))
arms = [rig.pose.bones[side + "UpperArm"] for side in ("Left", "Right")]
hips = rig.pose.bones["Hips"]
groups = {group.index: group.name for group in body.vertex_groups}

def polygons_for(names):
    return [
        tuple(face.vertices) for face in body.data.polygons
        if any(
            groups[group.group] in names and group.weight > .5
            for index in face.vertices for group in body.data.vertices[index].groups
        )
    ]

hands = polygons_for({"LeftHand", "RightHand"})
pants = polygons_for({"Hips", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg"})
assert hands and pants
assert not set(hands) & set(pants)

def positions():
    obj = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [obj.matrix_world @ vertex.co for vertex in obj.data.vertices]

def arm_rotation(bone, sign, degrees, original):
    posed = bone.matrix.to_quaternion()
    outward_axis = posed.inverted() @ Vector((0, -sign, 0))
    return original @ Quaternion(outward_axis, radians(degrees))

def intersects(vertices):
    hand_tree = BVHTree.FromPolygons(vertices, hands, epsilon=.002)
    pants_tree = BVHTree.FromPolygons(vertices, pants, epsilon=.002)
    return bool(hand_tree.overlap(pants_tree))

def crossings(degrees):
    collisions = []
    for frame in frames:
        scene.frame_set(frame)
        targets = [
            arm_rotation(bone, sign, degrees, bone.rotation_quaternion.copy())
            for bone, sign in zip(arms, (1, -1), strict=True)
        ]
        for bone, rotation in zip(arms, targets, strict=True):
            bone.rotation_quaternion = rotation
        bpy.context.view_layer.update()
        if intersects(positions()):
            collisions.append(frame)
    return collisions

baseline = crossings(0)
angle = next((angle for angle in range(1, 19) if not crossings(angle)), None) if baseline else 0
if angle is None:
    raise RuntimeError("Hand clearance needs a pose-specific correction")
print(f"Hand and pants overlap: {len(baseline)}/{len(frames)} frames before; 0 after at {angle} degrees.")
before, after = [], []
for frame in frames:
    scene.frame_set(frame)
    targets = [
        arm_rotation(bone, sign, angle, bone.rotation_quaternion.copy())
        for bone, sign in zip(arms, (1, -1), strict=True)
    ]
    for bone, rotation in zip(arms, targets, strict=True):
        bone.rotation_quaternion = rotation
        bone.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=bone.name)
    bpy.context.view_layer.update()
    lowest = min(vertex.z for vertex in positions())
    before.append(lowest)
    hips.location += hips.bone.matrix_local.to_quaternion().inverted() @ (-lowest * up)
    hips.keyframe_insert(data_path="location", frame=frame, group="Hips")
    bpy.context.view_layer.update()
    after.append(min(vertex.z for vertex in positions()))

subframe_heights = []
for frame in frames:
    for subframe in ((0, .25, .5, .75) if frame < scene.frame_end else (0,)):
        scene.frame_set(frame, subframe=subframe)
        vertices = positions()
        assert not intersects(vertices), (frame, subframe)
        subframe_heights.append(min(vertex.z for vertex in vertices))
print(f"Floor error between keys: {max(abs(z) for z in subframe_heights) * 1000:.2f} mm.")
residual = max(abs(height) for height in after)
assert residual < .0001
print(f"Sole height: {min(before):.4f} to {max(before):.4f} m; max residual {residual:.6f} m.")
rig.animation_data.action.name = "Walk_Loop | Xepa com ajuste de apoio e braços"
scene.frame_set(baseline[0] if baseline else 6)
scene.render.filepath = "//caminhada-ajustada.png"
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "caminhada-ajustada.blend"))

render = scene.render
render.image_settings.media_type = "VIDEO"
render.image_settings.file_format = "FFMPEG"
render.ffmpeg.format = "MPEG4"
render.ffmpeg.codec = "H264"
render.filepath = "//caminhada-ajustada-"
scene.frame_end -= 1
bpy.ops.render.render(animation=True)
