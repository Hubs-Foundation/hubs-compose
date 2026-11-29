"""Compare the official Quaternius Walk_Loop with its transfer to Xepa v0.2."""
from pathlib import Path

import bpy
from mathutils import Vector

OUT = Path(__file__).resolve().parent
scene = bpy.context.scene
xepa = bpy.data.objects["AvatarRoot"]
body = bpy.data.objects["Xepa | Corpo"]
xepa.animation_data_clear()

bpy.ops.import_scene.gltf(filepath=str(OUT / "UAL1_Standard.glb"))
source = next(obj for obj in scene.objects if obj.type == "ARMATURE" and obj != xepa)
reference = bpy.data.objects["Mannequin"]
action = bpy.data.actions["Walk_Loop"]
source.animation_data_clear()
source.animation_data_create().action = action
source.animation_data.action_slot = action.slots[0]
scene.render.fps = 24
scene.frame_start, scene.frame_end = map(int, action.frame_range)

mapping = {"Hips": "pelvis", "Spine": "spine_03", "Neck": "neck_01", "Head": "Head"}
for side, suffix in (("Left", "_l"), ("Right", "_r")):
    for target, original in (
        ("Shoulder", "clavicle"), ("UpperArm", "upperarm"), ("ForeArm", "lowerarm"),
        ("Hand", "hand"), ("UpLeg", "thigh"), ("Leg", "calf"),
        ("Foot", "foot"), ("Toe", "ball"),
    ):
        mapping[side + target] = original + suffix

def rest(name, rig):
    return rig.data.bones[name].matrix_local.to_quaternion()

leg_names = ("LeftUpLeg", "LeftLeg")
leg_scale = sum(xepa.data.bones[name].length for name in leg_names) / sum(
    source.data.bones[mapping[name]].length for name in leg_names)
hips = xepa.pose.bones["Hips"]
source_pelvis = source.pose.bones["pelvis"]
pelvis_origin = source_pelvis.bone.head_local.copy()
floor_samples = {"Xepa": [], "Quaternius": []}
source_rest = {name: rest(name, source) for name in mapping.values()}
target_rest = {name: rest(name, xepa) for name in mapping}

for frame in range(scene.frame_start, scene.frame_end + 1):
    scene.frame_set(frame)
    rotations = {}
    for target, original in mapping.items():
        bone = xepa.pose.bones[target]
        animated = source.pose.bones[original].matrix.to_quaternion()
        absolute = animated @ source_rest[original].inverted() @ target_rest[target]
        parent_rest = target_rest[bone.parent.name] if bone.parent else None
        basis = rotations[bone.parent.name] @ parent_rest.inverted() @ target_rest[target] if bone.parent else target_rest[target]
        new_rotation = basis.inverted() @ absolute
        bone.rotation_mode = "QUATERNION"
        new_rotation.make_compatible(bone.rotation_quaternion)
        bone.rotation_quaternion = new_rotation
        bone.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=target)
        rotations[target] = absolute

    delta = source_pelvis.head - pelvis_origin
    # The clip is in place. Keep the side-to-side and vertical motion of the pelvis.
    hips.location = target_rest["Hips"].inverted() @ (delta * leg_scale)
    hips.keyframe_insert(data_path="location", frame=frame, group="Hips")
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    for name, obj in (("Xepa", body), ("Quaternius", reference)):
        evaluated = obj.evaluated_get(graph)
        matrix = evaluated.matrix_world
        floor_samples[name].append(min((matrix @ vert.co).z for vert in evaluated.data.vertices))

xepa.animation_data.action.name = "Walk_Loop | Quaternius para Xepa"
for name, samples in floor_samples.items():
    print(f"{name}: lowest vertex over loop {min(samples):.4f} to {max(samples):.4f} m")
    assert len(samples) == scene.frame_end - scene.frame_start + 1
assert max(floor_samples["Xepa"]) - min(floor_samples["Xepa"]) > .005

source.location.x = -.68
xepa.location.x = .68
floor_material = bpy.data.materials.new("Chão | referência de altura zero")
floor_material.diffuse_color = (.105, .112, .124, 1)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.003))
floor = bpy.context.object
floor.name = "Chão | z = 0"
floor.data.materials.append(floor_material)

camera = scene.camera
camera.location = (1.5, -5.0, 1.37)
camera.rotation_euler = (Vector((0, 0, .91)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.ortho_scale = 2.95
scene.render.resolution_x = 900
scene.render.resolution_y = 690
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.render.image_settings.file_format = "PNG"
scene.frame_set(6)
scene.render.filepath = str(OUT / "comparacao-caminhada.png")
bpy.ops.render.render(write_still=True)
scene.render.filepath = "//comparacao-caminhada.png"
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "comparacao-caminhada.blend"))
