"""Export the adjusted in-place walk from the comparison as a Xepa-only GLB."""
from pathlib import Path
import json
import struct

import bpy

OUT = Path(__file__).resolve().parent
scene = bpy.context.scene
rig = bpy.data.objects["AvatarRoot"]
body = bpy.data.objects["Xepa | Corpo"]
# Use the revised body with the already validated animation on its original rig.
with bpy.data.libraries.load(str(OUT.parent.parent / "xepa-avatar-v003.blend")) as (source, target):
    assert body.name in source.objects
    target.objects = [body.name]
revised_body = target.objects[0]
body_name = body.name
bpy.data.objects.remove(body, do_unlink=True)
body = revised_body
body.name = body_name
scene.collection.objects.link(body)
body.parent = rig
body.modifiers[0].object = rig
assert {group.name for group in body.vertex_groups} <= set(rig.data.bones.keys())
rig.location = (0, 0, 0)
action = rig.animation_data.action
action.name = "Xepa_Walk"
for other_action in list(bpy.data.actions):
    if other_action != action:
        bpy.data.actions.remove(other_action)
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = rig
scene.frame_set(scene.frame_start)

path = OUT / "xepa-avatar-walk.glb"
bpy.ops.export_scene.gltf(
    filepath=str(path),
    use_selection=True,
    export_animations=True,
    export_animation_mode="ACTIONS",
    export_nla_strips=False,
    export_yup=True,
    export_force_sampling=True,
)

payload = path.read_bytes()
chunk_size, kind = struct.unpack_from("<I4s", payload, 12)
assert kind == b"JSON"
asset = json.loads(payload[20:20 + chunk_size])
nodes = asset["nodes"]
assert len(asset["skins"]) == len(asset["meshes"]) == len(asset["materials"]) == 1
assert len(asset["meshes"][0]["primitives"]) == 1
assert len(asset["animations"]) == 1
clip = asset["animations"][0]
assert clip["name"] == "Xepa_Walk"
animated = {(nodes[channel["target"]["node"]]["name"], channel["target"]["path"])
            for channel in clip["channels"]}
expected = {("Hips", "translation")} | {
    (side + joint, "rotation") for side in ("Left", "Right")
    for joint in ("UpperArm", "ForeArm", "UpLeg", "Leg", "Foot")
}
assert expected <= animated
assert all(node.get("name") not in {"Armature", "Mannequin"} for node in nodes)
assert nodes[asset["scenes"][asset["scene"]]["nodes"][0]]["name"] == "AvatarRoot"
duration = max(asset["accessors"][sampler["input"]]["max"][0] for sampler in clip["samplers"])
assert abs(duration - (scene.frame_end - scene.frame_start) / scene.render.fps) < .001
print(f"Xepa_Walk: {duration:.3f}s, {len(clip['channels'])} channels, {len(payload)} bytes")


