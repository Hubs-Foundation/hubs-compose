"""Recorta faces sobrepostas da OmniCloud e revisa superfícies da Gallery."""
import argparse
from itertools import combinations
from pathlib import Path
from runpy import run_path

entry = run_path(str(Path(__file__).with_name("reconstruir-entrada-xepa-gallery.py")))
helpers = entry["base"]["helpers"]
Scene = entry["Scene"]
DUPLICATE_POSTS = ((18, 0), (31, 17), (44, 30), (46, 43))


def triangles(scene, node, primitive):
    vertices = [
        scene.world(vertex, node)
        for vertex in scene.attribute(primitive, "POSITION", helpers["POSITIONS"])
    ]
    indices = (
        [i for i, in scene.attribute(primitive, "indices", helpers["INDICES"])]
        if "indices" in primitive else list(range(len(vertices)))
    )
    return [tuple(vertices[i] for i in indices[k:k + 3]) for k in range(0, len(indices), 3)]


def trim_omni(scene, blob):
    node = scene.names["V3_building_floor_V3_Marfim_original"]
    primitive, = scene.primitives(node)
    origin = scene.world((0, 0, 0), node)
    forward = scene.world((0, 0, 1), node)
    if forward != (origin[0], origin[1], origin[2] - 1):
        raise ValueError("A orientação da rampa da OmniCloud mudou.")
    patches = []
    trimmed = 0
    for face in entry["polygons"](scene, primitive):
        x, _, z = zip(*(scene.world(v[:3], node) for v in face))
        if max(z) > 110 and any(all(abs(v - edge) < .001 for v in x) for edge in (340, 348)):
            if max(z) > 127.001:
                raise ValueError("Limite da lateral original da OmniCloud mudou.")
            _, high = entry["partition"](face, 2, origin[2] - 110)
            patches.append(high)
            trimmed += 1
        else:
            patches.append(face)
    if trimmed != 4:
        raise ValueError(f"Esperadas quatro faces laterais, encontradas {trimmed}.")
    primitive.update(entry["encode"](scene.document, blob, primitive, patches))


def remove_duplicate_posts(scene, roots):
    def post(suffix):
        return scene.names["V8_Montante" + (f".{suffix:03}" if suffix else "")]

    def signature(node):
        primitive, = scene.primitives(node)
        faces = triangles(scene, node, primitive)
        return primitive["material"], sorted(
            tuple(sorted(tuple(round(v, 4) for v in vertex) for vertex in face)) for face in faces
        )

    for duplicate, original in DUPLICATE_POSTS:
        redundant, kept = post(duplicate), post(original)
        if roots.count(redundant) != 1 or kept not in roots or signature(redundant) != signature(kept):
            raise ValueError("Um dos montantes deixou de ser uma cópia.")
        roots.remove(redundant)


def contains(face, point):
    def cross(a, b, p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])

    signs = [cross(a, b, point) for a, b in zip(face, (*face[1:], face[0]))]
    return min(signs) >= -1e-6 or max(signs) <= 1e-6


def separate_art_from_walls(scene, roots):
    # Only inspect the original Gallery walls and single-panel artworks.
    walls = {0: [], 2: []}
    for suffix in (21, 22, 23, 24, 25):
        node = scene.names[f"ORIG__CombinedMesh.{suffix:03}"]
        for primitive in scene.primitives(node):
            for face in triangles(scene, node, primitive):
                for axis, other in ((0, 2), (2, 0)):
                    depth = [vertex[axis] for vertex in face]
                    projected = [(vertex[other], vertex[1]) for vertex in face]
                    if max(depth) - min(depth) < .0002 and all(
                        max(values) - min(values) > .001 for values in zip(*projected)
                    ):
                        walls[axis].append((sum(depth) / 3, projected))

    moved = []
    for node in roots:
        obj = scene.nodes[node]
        if not obj.get("name", "").startswith("ORIG__") or "mesh" not in obj:
            continue
        primitives = scene.primitives(node)
        if len(primitives) != 1 or obj.get("children") or "matrix" in obj:
            continue
        primitive, = primitives
        if "material" not in primitive:
            continue
        material = scene.document["materials"][primitive["material"]].get("name", "")
        if not material.startswith("V6_Art_Atlas_BAKED."):
            continue
        faces = triangles(scene, node, primitive)
        points = set(vertex for face in faces for vertex in face)
        if len(points) != 4 or len(faces) != 2:
            continue
        center = [sum(values) / len(points) for values in zip(*points)]
        a, b, c = faces[0]
        for axis, other in ((0, 2), (2, 0)):
            if any(abs(p[axis] - center[axis]) > .0002 for p in points):
                continue
            normal = (b[1] - a[1]) * (c[other] - a[other]) - (c[1] - a[1]) * (b[other] - a[other])
            facing = (1 if normal > 0 else -1) * (1 if axis == 0 else -1)
            gaps = [
                (center[axis] - depth) * facing
                for depth, face in walls[axis]
                if 0 <= (center[axis] - depth) * facing <= .025 and contains(face, (center[other], center[1]))
            ]
            if gaps:
                translation = obj.setdefault("translation", [0, 0, 0])
                translation[axis] += facing * (.04 - min(gaps))
                moved.append(obj["name"])
    return moved


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    if args.source.resolve() == args.output.resolve():
        cli.error("Use outro caminho para o candidato.")
    scene = Scene(args.source)
    blob = bytearray(scene.binary)
    doc = scene.document
    roots = doc["scenes"][doc["scene"]]["nodes"]
    trim_omni(scene, blob)
    remove_duplicate_posts(scene, roots)
    moved = separate_art_from_walls(scene, roots)
    doc["buffers"][0]["byteLength"] = len(blob)
    entry["write_glb"](args.output, doc, blob)
    print(f"{len(moved)} paineis de obras afastados das paredes; 4 montantes duplicados removidos.")


if __name__ == "__main__":
    main()
