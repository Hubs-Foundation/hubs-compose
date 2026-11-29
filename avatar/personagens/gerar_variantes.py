"""Build the six gallery avatars from the animated Xepa Blender source."""
import json
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "avatar/personagens"
ASSETS = ROOT / "services/hubs/src/assets"
SCALE = 1.75 / 1074
SIZE, TILE = 256, 16
PINK, CYAN = "pink", "cyan"
CHARACTERS = (
    ("pulso", "Pulso"), ("faisca", "Faísca"), ("rota", "Rota"),
    ("visor", "Visor"), ("neon", "Neon"), ("nexo", "Nexo"),
)
COLORS = {
    "skin": (230, 151, 80), "scalp": (246, 179, 105),
    "ear": (219, 131, 65), "nose": (247, 166, 91),
    "hair": (37, 29, 38), "beard": (51, 36, 34),
    "mustache": (43, 30, 31), "brow": (30, 23, 29),
    "eye": (22, 19, 24), "mouth": (121, 64, 52),
    "shirt": (41, 35, 43), "belt": (62, 52, 64), "pants": (43, 36, 46),
    "pocket": (59, 51, 60), "flap": (78, 66, 76),
    "band": (39, 32, 43), "boot": (44, 37, 49), "cuff": (59, 48, 61),
    "toe": (77, 64, 79), "sole": (42, 35, 46),
    "pink": (255, 24, 196), "cyan": (27, 252, 248),
    "scarf": (61, 35, 52), "strap": (80, 60, 67),
    "steel": (80, 76, 89), "visor": (29, 28, 39),
}
BASE_TILES = list(COLORS)[:20]
DARK_SKIN = {
    "skin": (123, 72, 51), "scalp": (124, 74, 52),
    "ear": (108, 61, 43), "nose": (144, 86, 59), "mouth": (79, 42, 36),
}
# Component starts in the v003 mesh retained by the animated library.
CORE = {0: "head", 64: "face", 88: "beard", 112: "neck", 144: "nose",
        156: "mouth", 164: "torso", 204: "belt", 212: "hips"}
LIMB = {236: "ear", 252: "brow", 264: "eye", 272: "mustache", 284: "sleeve",
        316: "arm", 364: "wrist", 372: "hand", 396: "leg", 460: "pocket",
        472: "flap", 484: "cuff", 492: "boot", 504: "toe", 528: "sole"}


def component(index):
    if index < 236:
        return CORE[max(start for start in CORE if start <= index)], 0
    side = 1 if index < 544 else -1
    local = index if side == 1 else index - 308
    return LIMB[max(start for start in LIMB if start <= local)], side


def coordinates(co):
    return Vector((co.x / SCALE, co.y / SCALE, 1271 - co.z / SCALE))


def position(p):
    return (p.x * SCALE, p.y * SCALE, (1271 - p.z) * SCALE)


def paint(kind, part, side, tile, p):
    x, y, row = p
    width = abs(x)
    front = y < -15
    if part == "bun":
        return (CYAN if kind == 1 else PINK) if abs(row - (209 if kind == 1 else 222)) < 7 else "hair"
    if part == "fringe":
        return PINK if row > 281 and x < -36 else "hair"
    if part == "earring":
        return PINK
    if kind == 3:
        if part == "head":
            if abs(x - (24 + max(0, 295 - row) * .43)) < 8 and row < 314:
                return PINK
            if 306 < row < 357:
                return "visor"
            return "steel" if row < 250 else "shirt"
        if part in {"brow", "eye"}:
            return CYAN if part == "brow" else "visor"
        if part == "ear":
            return PINK if 332 < row < 369 else "visor"
        if part in {"face", "beard", "nose", "mustache", "mouth"}:
            return "steel" if part in {"nose", "mustache"} else "visor"
        if part in {"arm", "hand"}:
            return "steel" if part == "arm" and width < 280 else "shirt"
    if part == "head" and kind in (1, 4, 5):
        hairline = 311 if kind in (4, 5) else 284 + max(0, -x) * .65
        return "hair" if row < hairline or (y > 16 and row < 435) else "skin"
    if part == "neck":
        collar = 489 + width * .22 if kind in (4, 5) else 489 - width * .11
        if abs(row - collar) < 5:
            return CYAN if kind in (3, 4) or (kind == 5 and x > 0) else PINK
        return "skin" if kind in (4, 5) and front and row < collar else "scarf"
    if part == "torso" and front:
        if kind == 2 and abs(x - (.62 * (row - 585))) < 12:
            return "strap"
        if kind == 2 and 544 < row < 601 and abs(x + 44) < 5:
            return PINK
        if kind == 0 and 535 < row < 543 and 23 < x < 54:
            return CYAN
        if kind == 0 and row > 589 and abs(width - 68) < 4:
            return PINK
        if kind in (1, 4, 5):
            if kind == 1 and 680 < row < 706:
                return "skin"
            seam = 34 + max(0, 569 - row) * .48
            if row < (648 if kind == 4 else 685) and abs(width - seam) < 4:
                return PINK if (kind == 4 and x < 0) else CYAN if kind != 5 else "strap"
            if kind == 5 and 630 < row < 667 and abs(width - (47 + (row - 630) * .65)) < 5:
                return CYAN
        if kind == 3:
            if 526 < row < 548 and width < 33:
                return CYAN
            if 509 < row < 638 and abs(width - (47 + max(0, 580 - row) * .35)) < 7:
                return PINK
            return "steel" if row < 575 or row > 665 else "shirt"
    if part == "sleeve":
        if kind == 3 and 134 < width < 149:
            return CYAN
        if kind in (1, 5) and (kind == 5 or side == 1) and (
            146 < width < 157 or (kind == 1 and 174 < width < 184)
        ):
            return PINK
        if kind == 2 and row < 511 and width > 112:
            return CYAN
    if part == "wrist" and abs(width - 350) < (9 if kind == 3 else 5):
        if kind != 5 and (kind != 2 or side == 1):
            return PINK if kind == 3 else CYAN
    if part == "cuff" and abs(row - (1097 + (abs(width - 89) * .20 if front else 0))) < 6:
        return CYAN if kind in (1, 4) else PINK
    if part == "belt" and kind == 0:
        if front and width < 19 and 715 < row < 739:
            return PINK if width > 14 or row < 720 or row > 734 else "visor"
        if front and 64 < width < 71:
            return CYAN
    if part == "leg":
        if kind in (4, 5) and width > (87 + max(0, row - 930) * .24):
            if 786 < row < 1065 and abs(y + 27) < 7:
                return PINK if kind == 4 else CYAN
        if kind == 3 and front and 808 < row < 909 and abs(width - 68) < 6:
            return CYAN
        if kind == 1 and side == -1 and front and (890 < row < 904 or 914 < row < 926):
            return PINK
        if kind == 2 and side == 1 and front and (
            abs(row - (890 - (width - 60) * .65)) < 5 or
            abs(row - (921 - (width - 60) * .65)) < 5
        ):
            return CYAN
    if part in {"flap", "pocket"} and front and (
        (kind == 2 and side == 1 and 736 < row < 748 and abs(x - 78) < 23)
        or (kind == 1 and side == 1 and 833 < row < 851 and 98 < x < 115)
    ):
        return PINK
    return tile


def reshape(kind, index, original):
    part, side = component(index)
    p = coordinates(original)
    binding = None
    if kind in (1, 4) and part == "beard":
        p = Vector(((p.x * .68) + (34 if kind == 1 else 10),
                    56 + (p.y + 50) * 1.23,
                    (p.z - 379) * .84 + (142 if kind == 1 else 129)))
        part = "bun"
    if kind in (1, 4) and part == "mustache":
        if kind == 1 and side == -1:
            p = Vector((-27 + p.x * .84, p.y - 13, 224 + (p.z - 385) + abs(p.x) * .64))
            part = "fringe"
        elif kind == 4:
            p = Vector((side * 100 + (p.x - side * 37) * .22, (p.y + 85) * .32 - 12,
                        369 + (p.z - 385) * .95))
            part = "earring"
        else:
            return None
    if kind in (1, 4) and part == "torso":
        p.x *= .88 if p.z > 565 else .96
    if part == "neck":
        p.x *= 1.26
        p.y = (p.y - 3) * 1.33 + 3
    if kind == 2 and part in {"pocket", "flap"} and side == 1:
        p.x -= 25
        p.y -= 32
        p.z -= 110
        binding = "Hips"
    if kind in (3, 4) and part in {"pocket", "flap"}:
        return None
    if kind == 3 and part == "sleeve" and abs(p.x) < 150:
        p.y *= 1.13
        p.z = 522 + (p.z - 522) * 1.16
    if kind == 3 and part == "beard":
        p.x *= .92
    if kind == 5 and part == "beard":
        p.z = 387 + (p.z - 379) * .78
        p.x *= .93
    return p, part, side, binding


def make_variant(source, kind, name):
    old = source.data
    mapped = [reshape(kind, v.index, v.co) for v in old.vertices]
    vertices, remap = [], {}
    for index, result in enumerate(mapped):
        if result is not None:
            remap[index] = len(vertices)
            vertices.append(position(result[0]))
    kept = [face for face in old.polygons if all(i in remap for i in face.vertices)]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], [[remap[i] for i in face.vertices] for face in kept])
    mesh.update()
    body = source.copy()
    body.name = name
    body.data = mesh
    for group in source.vertex_groups:
        body.vertex_groups.new(name=group.name)
    bpy.context.scene.collection.objects.link(body)
    for old_index, index in remap.items():
        override = mapped[old_index][3]
        weights = old.vertices[old_index].groups
        if override:
            body.vertex_groups[override].add([index], 1, "REPLACE")
        else:
            assert abs(sum(group.weight for group in weights) - 1) < 1e-6
            for group in weights:
                body.vertex_groups[group.group].add([index], group.weight, "REPLACE")

    pixels = [0.] * (SIZE * SIZE * 4)
    slots = {}
    palette = COLORS | (DARK_SKIN if kind in (4, 5) else {})
    uv = mesh.uv_layers.new(name="Atlas")
    source_uv = old.uv_layers.active.data
    for polygon, face in zip(mesh.polygons, kept, strict=True):
        original = source_uv[face.loop_indices[0]].uv
        tile = BASE_TILES[int(original.x * 16) + 16 * int(original.y * 16)]
        points = [mapped[i][0] for i in face.vertices]
        part, side = mapped[face.vertices[0]][1:3]
        if len(points) == 4:
            a, b, c, d = points
            sample = tuple(
                paint(kind, part, side, tile,
                      a.lerp(b, min(1, max(0, (u - 2) / 11))).lerp(
                          d.lerp(c, min(1, max(0, (u - 2) / 11))),
                          min(1, max(0, (v - 2) / 11))))
                for v in range(TILE) for u in range(TILE)
            )
            corners = ((2, 2), (13, 2), (13, 13), (2, 13))
        else:
            sample = (paint(kind, part, side, tile, sum(points, Vector()) / len(points)),) * (TILE ** 2)
            corners = [tuple(round(value * SIZE) % TILE for value in source_uv[i].uv)
                       for i in face.loop_indices]
        if sample not in slots:
            slot = len(slots)
            assert slot < 256, (name, slot)
            slots[sample] = slot
            start_x, start_y = slot % 16 * TILE, slot // 16 * TILE
            for i, color in enumerate(sample):
                x, y = i % TILE, i // TILE
                offset = ((start_y + y) * SIZE + start_x + x) * 4
                noise = ((x // 2 * 13 + y // 2 * 7) % 5) - 2
                pixels[offset:offset + 4] = [min(255, max(0, n + noise)) / 255 for n in palette[color]] + [1]
        slot = slots[sample]
        for loop, (u, v) in zip(polygon.loop_indices, corners, strict=True):
            uv.data[loop].uv = ((slot % 16 * TILE + u) / SIZE, (slot // 16 * TILE + v) / SIZE)
    atlas = bpy.data.images.new(f"Atlas {name}", SIZE, SIZE, alpha=False)
    atlas.pixels.foreach_set(pixels)
    atlas.pack()
    material = old.materials[0].copy()
    material.name = f"Xepa | {name}"
    next(node for node in material.node_tree.nodes if node.type == "TEX_IMAGE").image = atlas
    mesh.materials.append(material)
    return body


def preview(scene, filepath):
    camera = bpy.data.objects.new("Preview", bpy.data.cameras.new("Preview"))
    scene.collection.objects.link(camera)
    camera.location = (2.15, -6, 2.55)
    camera.rotation_euler = (Vector((0, 0, .92)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type, camera.data.ortho_scale = "ORTHO", 2.13
    scene.camera = camera
    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.light, shading.color_type = "STUDIO", "TEXTURE"
    shading.show_cavity, shading.cavity_type = True, "BOTH"
    shading.show_shadows = False
    shading.background_type = "WORLD"
    scene.world.color = (.08, .066, .105)
    scene.render.resolution_x = scene.render.resolution_y = 880
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(filepath)
    bpy.ops.render.render(write_still=True)


def glb(path):
    payload = path.read_bytes()
    length = struct.unpack_from("<I", payload, 12)[0]
    return json.loads(payload[20:20 + length])


def main():
    library = ROOT / "avatar/animacoes/xepa-animacoes.blend"
    base = glb(ASSETS / "models/XepaAvatar.glb")
    limit = base["accessors"][base["meshes"][0]["primitives"][0]["indices"]]["count"]
    clips = {clip["name"] for clip in base["animations"]}
    for kind, (slug, name) in enumerate(CHARACTERS):
        if "--" in sys.argv and str(kind + 1) not in sys.argv[sys.argv.index("--") + 1:]:
            continue
        bpy.ops.wm.open_mainfile(filepath=str(library))
        scene = bpy.context.scene
        source = next(o for o in scene.objects if o.type == "MESH")
        rig = source.parent
        body = make_variant(source, kind, name)
        bpy.data.objects.remove(source, do_unlink=True)
        bpy.ops.object.select_all(action="DESELECT")
        rig.select_set(True)
        body.select_set(True)
        bpy.context.view_layer.objects.active = rig
        bpy.context.preferences.filepaths.save_version = 0
        rig.animation_data.action = bpy.data.actions["Xepa_Idle"]
        rig.animation_data.action_slot = rig.animation_data.action.slots[0]
        scene.frame_set(0)
        stem = f"xepa-{slug}"
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f"{stem}.blend"))
        model = ASSETS / "models" / f"{stem}.glb"
        bpy.ops.export_scene.gltf(filepath=str(model), use_selection=True, export_animations=True,
                                  export_animation_mode="ACTIONS", export_nla_strips=False, export_yup=True)
        exported = glb(model)
        primitive, = exported["meshes"][0]["primitives"]
        assert len(exported["skins"]) == len(exported["materials"]) == len(exported["images"]) == 1
        assert {clip["name"] for clip in exported["animations"]} == clips
        assert {"JOINTS_0", "WEIGHTS_0", "TEXCOORD_0"} <= primitive["attributes"].keys()
        count = exported["accessors"][primitive["indices"]]["count"]
        assert count <= limit
        print(f"{name}: {count // 3} triangles")
        preview(scene, ASSETS / "images" / f"{stem}.png")


if __name__ == "__main__":
    main()

