"""Build Xepa's editable animation library from the adjusted walk and Quaternius UAL."""
from math import radians, sin, pi
from pathlib import Path
import json
import struct

import bpy
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree

RESULT = Path(__file__).resolve().parent
AVATAR = RESULT.parent
RESULT.mkdir(exist_ok=True)
scene = bpy.context.scene
rig = bpy.data.objects["AvatarRoot"]

body = bpy.data.objects["Xepa | Corpo"]
with bpy.data.libraries.load(str(AVATAR / "xepa-avatar-v003.blend")) as (old, new):
    new.objects = [body.name]
body_name = body.name
bpy.data.objects.remove(body, do_unlink=True)
body = new.objects[0]
body.name = body_name
scene.collection.objects.link(body)
body.parent = rig
body.modifiers[0].object = rig
rig.location = (0, 0, 0)

mapping = {"Hips": "pelvis", "Spine": "spine_03", "Neck": "neck_01", "Head": "Head"}
for side, suffix in (("Left", "_l"), ("Right", "_r")):
    for target, original in (
        ("Shoulder", "clavicle"), ("UpperArm", "upperarm"), ("ForeArm", "lowerarm"),
        ("Hand", "hand"), ("UpLeg", "thigh"), ("Leg", "calf"), ("Foot", "foot"), ("Toe", "ball"),
    ):
        mapping[side + target] = original + suffix

rest = {name: rig.data.bones[name].matrix_local.to_quaternion() for name in mapping}
hips = rig.pose.bones["Hips"]
up = rest["Hips"].inverted() @ Vector((0, 0, 1))
walk = rig.animation_data.action
walk.name = "Xepa_Walk"
library = [walk]
for obj in list(scene.objects):
    if obj not in {rig, body}:
        bpy.data.objects.remove(obj, do_unlink=True)
for action in list(bpy.data.actions):
    if action != walk:
        bpy.data.actions.remove(action)
bpy.ops.import_scene.gltf(filepath=str(AVATAR / "testes" / "quaternius" / "UAL1_Standard.glb"))
source = next(obj for obj in scene.objects if obj.type == "ARMATURE" and obj != rig)
source_rest = {name: source.data.bones[name].matrix_local.to_quaternion() for name in mapping.values()}
leg_scale = sum(rig.data.bones[n].length for n in ("LeftUpLeg", "LeftLeg")) / sum(
    source.data.bones[n].length for n in ("thigh_l", "calf_l"))
rig.animation_data.action = None
sole = [v.index for v in body.data.vertices if v.co.z < .24]
groups = {group.index: group.name for group in body.vertex_groups}

def polygons_for(names):
    return [tuple(face.vertices) for face in body.data.polygons if any(
        groups[group.group] in names and group.weight > .5
        for index in face.vertices for group in body.data.vertices[index].groups)]

hands = {side: polygons_for({side + "Hand"}) for side in ("Left", "Right")}
pants = polygons_for({"Hips", "LeftUpLeg", "RightUpLeg", "LeftLeg", "RightLeg"})
sit_contact = sorted({index for face in pants for index in face} | set(sole))

def evaluated_vertices():
    bpy.context.view_layer.update()
    obj = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [vertex.co.copy() for vertex in obj.data.vertices]

def clear_hands():
    vertices = evaluated_vertices()
    trousers = BVHTree.FromPolygons(vertices, pants, epsilon=.004)
    for side, sign in (("Left", -1), ("Right", 1)):
        bone = rig.pose.bones[side + "UpperArm"]
        original = bone.rotation_quaternion.copy()
        axis = bone.matrix.to_quaternion().inverted() @ Vector((0, sign, 0))
        for angle in range(0, 37, 3):
            if not BVHTree.FromPolygons(vertices, hands[side], epsilon=.004).overlap(trousers):
                break
            bone.rotation_quaternion = original @ Quaternion(axis, radians(angle + 3))
            vertices = evaluated_vertices()
        assert not BVHTree.FromPolygons(vertices, hands[side], epsilon=.004).overlap(trousers), side
    return vertices

def poses(name):
    action = bpy.data.actions[name]
    source.animation_data.action = action
    source.animation_data.action_slot = action.slots[0]
    start, end = map(int, action.frame_range)
    result = []
    for frame in range(start, end + 1):
        scene.frame_set(frame)
        world_rotations = {}
        local_rotations = {}
        for target, original in mapping.items():
            world = source.pose.bones[original].matrix.to_quaternion() @ source_rest[original].inverted() @ rest[target]
            parent = rig.pose.bones[target].parent
            basis = world_rotations[parent.name] @ rest[parent.name].inverted() @ rest[target] if parent else rest[target]
            world_rotations[target] = world
            local_rotations[target] = basis.inverted() @ world
        pelvis = source.pose.bones["pelvis"]
        delta = pelvis.head - pelvis.bone.head_local
        result.append((local_rotations, rest["Hips"].inverted() @ (delta * leg_scale)))
    return result

def turn(rotations, name, axis, angle):
    rotations[name] = Quaternion(rest[name].inverted() @ Vector(axis), radians(angle)) @ rotations[name]

def blend(a, b, weight):
    return ({name: rotation.slerp(b[0][name], weight) for name, rotation in a[0].items()},
            a[1].lerp(b[1], weight))

def smoothstep(t):
    return t * t * (3 - 2 * t)

def transition(start, end, frames):
    return [blend(start, end, smoothstep(i / frames)) for i in range(frames + 1)]

def aim_bone(bone, direction):
    orientation = bone.matrix.to_quaternion()
    swing = (orientation @ Vector((0, 1, 0))).rotation_difference(direction.normalized())
    bone.rotation_quaternion @= orientation.inverted() @ swing @ orientation
    bpy.context.view_layer.update()

def reach_with_arm(side, target, bend, weight, hand_direction=None):
    upper, forearm, hand = (rig.pose.bones[side + part] for part in ("UpperArm", "ForeArm", "Hand"))
    original = [bone.rotation_quaternion.copy() for bone in (upper, forearm, hand)]
    shoulder = upper.head.copy()
    reach = target - shoulder
    axis = reach.normalized()
    distance = min(reach.length, upper.length + forearm.length - .001)
    along = (distance ** 2 + upper.length ** 2 - forearm.length ** 2) / (2 * distance)
    outward = (bend - axis * bend.dot(axis)).normalized()
    elbow = shoulder + axis * along + outward * (max(0, upper.length ** 2 - along ** 2) ** .5)
    aim_bone(upper, elbow - shoulder)
    aim_bone(forearm, shoulder + axis * distance - forearm.head)
    if hand_direction is not None:
        aim_bone(hand, hand_direction)
    for bone, rotation in zip((upper, forearm, hand), original):
        bone.rotation_quaternion = rotation.slerp(bone.rotation_quaternion, weight)
    bpy.context.view_layer.update()

def bake(name, samples, lift=lambda frame: 0):
    rig.animation_data.action = None
    previous = {}
    dense_samples = []
    for first, second in zip(samples, samples[1:]):
        dense_samples.extend((first, blend(first, second, .5)))
    dense_samples.append(samples[-1])
    sit_motion = name == "Xepa_SitGround"
    support_y = None
    for frame, (rotations, offset) in enumerate(dense_samples):
        scene.frame_set(frame)
        hips.location = offset
        for name_of_bone, value in rotations.items():
            bone = rig.pose.bones[name_of_bone]
            bone.rotation_mode = "QUATERNION"
            bone.rotation_quaternion = value
        vertices = clear_hands()
        if sit_motion:
            # Keep the longitudinal support under the feet through the squat.
            # Let the feet extend naturally in the final third of the descent.
            feet_y = sum(vertices[index].y for index in sole) / len(sole)
            if support_y is None:
                support_y = feet_y
            phase = frame / (len(dense_samples) - 1)
            release = smoothstep(max(0, (phase - .50) / .50))
            hips.location += rest["Hips"].inverted() @ Vector((0, (support_y - feet_y) * (1 - release), 0))
        contact = sit_contact if sit_motion else range(len(vertices)) if name == "Xepa_Jump" else sole
        lowest = min(vertices[index].z for index in contact)
        hips.location += up * (lift(frame / 2) - lowest)
        if sit_motion:
            pose_sit_arms(phase)
            # Account for the posed fingers as well as the hips and feet.
            lowest = min(vertex.z for vertex in evaluated_vertices())
            hips.location -= up * min(0, lowest)
        for name_of_bone in rotations:
            bone = rig.pose.bones[name_of_bone]
            value = bone.rotation_quaternion.copy()
            if name_of_bone in previous:
                value.make_compatible(previous[name_of_bone])
            previous[name_of_bone] = value.copy()
            bone.rotation_quaternion = value
            bone.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=name_of_bone)
        hips.keyframe_insert(data_path="location", frame=frame, group="Hips")
    action = rig.animation_data.action
    action.name = name
    action.use_fake_user = True
    bag = action.layers[0].strips[0].channelbag(action.slots[0])
    for curve in bag.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = "LINEAR"
    library.append(action)

idle = poses("Idle_Loop")
bake("Xepa_Idle", idle)
for name, source_name, clearance in (
    ("Xepa_Run", "Sprint_Loop", 8),
    ("Xepa_Crouch", "Crouch_Idle_Loop", 9),
    ("Xepa_CrouchWalk", "Crouch_Fwd_Loop", 9),
):
    samples = poses(source_name)
    for rotations, _ in samples:
        turn(rotations, "LeftUpperArm", (0, -1, 0), clearance)
        turn(rotations, "RightUpperArm", (0, 1, 0), clearance)
    bake(name, samples)

def sample_phase(name, count):
    frames = poses(name)
    return [frames[round(i * (len(frames) - 1) / (count - 1))] for i in range(count)]

start = sample_phase("Jump_Start", 7)
air = sample_phase("Jump_Loop", 10)
land = sample_phase("Jump_Land", 10)
takeoff = start[-1]
landing = land[0]
air = [blend(takeoff, air[0], (i + 1) / 4) for i in range(3)] + air
air += [blend(air[-1], landing, (i + 1) / 4) for i in range(3)]
jump = transition(idle[0], start[0], 3)[:-1] + start + air + land + transition(land[-1], idle[0], 4)[1:]
def jump_height(frame):
    phase = (frame - len(start) - 2) / (len(air) + 1)
    return .29 * sin(pi * phase) if 0 < phase < 1 else 0
bake("Xepa_Jump", jump, jump_height)

def sit_pose(left_leg, right_leg, lean, side_lean, yaw, reach, rear):
    rotations = {name: value.copy() for name, value in idle[0][0].items()}
    def set_angle(name, axis, angle):
        rotations[name] = Quaternion(rest[name].inverted() @ Vector(axis), radians(angle))
    for side, sign, (thigh, knee, ankle) in (("Left", 1, left_leg), ("Right", -1, right_leg)):
        set_angle(side + "UpLeg", (1, 0, 0), thigh)
        set_angle(side + "Leg", (1, 0, 0), knee)
        set_angle(side + "Foot", (1, 0, 0), ankle)
        set_angle(side + "Toe", (1, 0, 0), 0)
        set_angle(side + "UpperArm", (0, sign, 0), 57)
        turn(rotations, side + "UpperArm", (1, 0, 0), -reach)
        set_angle(side + "ForeArm", (0, 0, sign), -18)
    set_angle("Hips", (0, 0, 1), yaw)
    set_angle("Spine", (1, 0, 0), lean)
    turn(rotations, "Spine", (0, 1, 0), side_lean)
    set_angle("Neck", (1, 0, 0), -lean * .35)
    return rotations, rest["Hips"].inverted() @ Vector((0, rear, 0))

def pose_sit_arms(phase):
    bpy.context.view_layer.update()
    reach = smoothstep(min(1, max(0, (phase - .25) / .38)))
    if reach:
        # A fixed target keeps the supporting hand from following the pelvis.
        reach_with_arm("Right", Vector((-.31, .37, .184)), Vector((-.9, .7, .05)),
                       reach, Vector((-.2, -.35, -1)))
    settle = smoothstep(min(1, max(0, (phase - .57) / .40)))
    if settle:
        knee = rig.pose.bones["LeftLeg"].head
        reach_with_arm("Left", knee + Vector((.025, -.105, .045)), Vector((.65, .6, -.42)),
                       settle, Vector((-.20, -1, -.25)))

squat = sit_pose((-57, 97, -40), (-57, 97, -40), 26, 0, 0, 35, .08)
transfer = sit_pose((-93, 114, -21), (-87, 105, -18), 22, -11, 7, 25, .13)
seated = sit_pose((-125, 48, 77), (-91, 2, 19), 17, -23, 12, 18, .20)
sit = transition(idle[0], squat, 14)
sit += transition(squat, transfer, 10)[1:]
sit += transition(transfer, seated, 20)[1:]
bake("Xepa_SitGround", sit)

wave = []
for frame in range(41):
    rotations = {name: value.copy() for name, value in idle[0][0].items()}
    amount = smoothstep(min(1, frame / 8, (40 - frame) / 8))
    for name, angle in (
        ("RightUpperArm", -24),
        ("RightForeArm", 76 + 18 * sin(2 * pi * (frame - 8) / 9)),
    ):
        raised = Quaternion(rest[name].inverted() @ Vector((0, 1, 0)), radians(angle))
        rotations[name] = rotations[name].slerp(raised, amount)
    wave.append((rotations, idle[0][1]))
bake("Xepa_Wave", wave)
interact = poses("Interact")
bake("Xepa_Interact", transition(idle[0], interact[0], 3)[:-1] +
     interact + transition(interact[-1], idle[0], 4)[1:])

# Leave only Xepa's rig and mesh in the editable deliverable.
for obj in list(scene.objects):
    if obj not in {rig, body}:
        bpy.data.objects.remove(obj, do_unlink=True)
for action in list(bpy.data.actions):
    if action not in library:
        bpy.data.actions.remove(action)
for action in library:
    action.use_fake_user = True
# Preserve the approved walk's timing when switching the deliverable to 48 fps.
walk_bag = walk.layers[0].strips[0].channelbag(walk.slots[0])
for curve in walk_bag.fcurves:
    for key in curve.keyframe_points:
        key.co.x *= 2
        key.handle_left.x *= 2
        key.handle_right.x *= 2
    curve.update()
scene.render.fps = 48
rig.animation_data.action = walk
rig.animation_data.action_slot = walk.slots[0]
scene.frame_start = 0
scene.frame_end = max(int(action.frame_range[1]) for action in library)
scene.frame_set(0)
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = rig
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active.region_3d
            view.view_perspective = "ORTHO"
            view.view_location = (0, 0, .85)
            view.view_distance = 3
            view.view_rotation = Vector((1.8, -4.0, .9)).to_track_quat("Z", "Y")
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(RESULT / "xepa-animacoes.blend"))
path = RESULT / "xepa-avatar.glb"
bpy.ops.export_scene.gltf(filepath=str(path), use_selection=True, export_animations=True,
                          export_animation_mode="ACTIONS", export_nla_strips=False, export_yup=True)
payload = path.read_bytes()
size = struct.unpack_from("<I", payload, 12)[0]
data = json.loads(payload[20:20 + size])
assert {clip["name"] for clip in data["animations"]} == {action.name for action in library}
assert len(data["meshes"]) == len(data["skins"]) == len(data["materials"]) == 1
print("XEPA:", [(clip["name"], len(clip["channels"])) for clip in data["animations"]], len(payload), "bytes")
