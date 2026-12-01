"""Corrige as frestas da revisão K6FXxSu na Gallery e na calçada sul."""
import argparse
from pathlib import Path
from runpy import run_path

export = run_path(str(Path(__file__).with_name("reformar-passarela-festival.py")))
glb = run_path(str(Path(__file__).with_name("corrigir-uv-pista-objectos.py")))

# Contornos medidos da navmesh de K6FXxSu, em XZ e na ordem da borda.
PATCHES = (
    (
        ((3.486, 94.684), (4.486, 94.684), (4.486, 95.884), (4.286, 95.884),
         (4.286, 96.084), (3.686, 96.084), (3.686, 95.884), (3.486, 95.884)),
        ((0, 1, 2), (0, 2, 3), (0, 3, 6), (0, 6, 7), (3, 4, 5), (3, 5, 6)),
    ),
    (
        ((164.486, 94.084), (164.486, 98.084), (164.086, 98.284), (164.086, 98.484),
         (162.886, 98.484), (163.486, 97.484), (163.486, 96.384)),
        ((0, 1, 6), (1, 2, 6), (2, 5, 6), (2, 3, 5), (3, 4, 5)),
    ),
    (
        ((171.486, 94.684), (172.486, 94.684), (172.486, 96.550), (172.486, 97.484),
         (173.086, 98.484), (171.886, 98.484), (171.686, 98.084), (171.486, 98.084)),
        ((0, 1, 2), (0, 2, 3), (0, 3, 7), (7, 3, 6), (6, 3, 5), (5, 3, 4)),
    ),
)


def stitch_sidewalk(scene, blob):
    primitive, = scene.primitives(scene.names["navMesh_V15"])
    positions = scene.attribute(primitive, "POSITION", export["helpers"]["POSITIONS"])
    indices = [index for index, in scene.attribute(primitive, "indices", export["helpers"]["INDICES"])]
    by_position = {(round(x, 3), round(z, 3)): i for i, (x, y, z) in enumerate(positions) if -.06 <= y < .28}
    for boundary, faces in PATCHES:
        vertices = [by_position[point] for point in boundary]
        for face in faces:
            a, b, c = [vertices[i] for i in face]
            u, v, w = positions[a], positions[b], positions[c]
            normal_y = (v[2] - u[2]) * (w[0] - u[0]) - (v[0] - u[0]) * (w[2] - u[2])
            if abs(normal_y) < 1e-6:
                raise ValueError("Costura degenerada.")
            indices.extend((a, b, c) if normal_y > 0 else (a, c, b))
    primitive["indices"] = export["accessor"](scene, blob, indices, "SCALAR", 34963)


def close_gallery_base(scene, blob):
    faces = []
    for name in ("V8_Testeira_patio", "V8_Testeira_patio.001"):
        index = scene.names[name]
        primitive, = scene.primitives(index)
        (left, bottom, _), (right, _, front) = scene.placement(index, primitive)
        faces.append(([(left, -.13, front), (right, -.13, front),
                       (right, bottom + .002, front), (left, bottom + .002, front)], export["uv_rect"]()))
    material = export["material"](scene, "Gallery | Grafite da base", [.045, .05, .055, 1])
    export["mesh"](scene, blob, "Gallery | Fechamento junto ao terreno", material, faces)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("Use outro caminho para o candidato.")
    scene = export["Scene"](args.source)
    blob = bytearray(scene.binary)
    stitch_sidewalk(scene, blob)
    close_gallery_base(scene, blob)
    scene.document["buffers"][0]["byteLength"] = len(blob)
    glb["write_glb"](args.output, scene.document, bytes(blob))


if __name__ == "__main__":
    main()
