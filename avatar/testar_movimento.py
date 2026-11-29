"""Render deformation checks and save a separate animated Blender test scene."""
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion, Vector

mode = sys.argv[sys.argv.index("--") + 1]
out = Path(__file__).resolve().parent / "testes"
out.mkdir(exist_ok=True)
prefix = {"baseline": "antes", "revised": "depois"}[mode]
scene = bpy.context.scene
rig = bpy.data.objects["AvatarRoot"]
camera = scene.camera

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)

def pose(frame, arm=0, knee=0, head=0, stance=0):
    for bone in rig.pose.bones:
        bone.rotation_mode = "QUATERNION"
        bone.rotation_quaternion = Quaternion()
    def turn(name, axis, angle):
        bone = rig.pose.bones[name]
        axis = bone.bone.matrix_local.to_quaternion().inverted() @ Vector(axis)
        bone.rotation_quaternion @= Quaternion(axis, radians(angle))

    for side, sign in (("Left", 1), ("Right", -1)):
        turn(side + "UpperArm", Y, sign * (65 + arm * (1 if sign == 1 else .2)))
        turn(side + "UpperArm", X, sign * stance * -.42)
        turn(side + "ForeArm", Z, -sign * (14 + arm * (2.0 if sign == 1 else .48)))
        turn(side + "UpLeg", X, sign * stance)
        turn(side + "Leg", X, -max(5, knee + sign * stance * .25))
        turn(side + "Foot", X, max(0, knee * .32 - sign * stance * .16))
    turn("Neck", Z, head * .25)
    turn("Head", Z, head * .75)
    turn("Head", Y, head * .22)
    for bone in rig.pose.bones:
        bone.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=bone.name)

scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 73
pose(1)
pose(7, knee=29, stance=31)
pose(13, knee=20)
pose(19, knee=29, stance=-31)
pose(25, knee=20)
pose(31, knee=29, stance=31)
pose(37)
pose(49, arm=38)
pose(55)
pose(67, head=48)
pose(73)

shots = [
    ("passada", 7, (3.2, -2.6, 1.1), (0, 0, .86), 1.98),
    ("cotovelo", 49, (1.8, -3.8, 1.55), (0, 0, 1.18), 1.33),
    ("cabeca", 67, (1.55, -3.9, 1.65), (0, 0, 1.46), .79),
]
scene.render.resolution_x = 520
scene.render.resolution_y = 520
for name, frame, location, target, scale in shots:
    scene.frame_set(frame)
    camera.location = location
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = scale
    scene.render.filepath = str(out / f"{prefix}-{name}.png")
    bpy.ops.render.render(write_still=True)

if mode == "revised":
    scene.frame_set(shots[0][1])
    camera.location = shots[0][2]
    camera.rotation_euler = (Vector(shots[0][3]) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = shots[0][4]
    scene.render.filepath = "//teste-movimento-"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "xepa-teste-movimento.blend"))
