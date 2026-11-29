"""Marca seis árvores estáticas da Xepa Gallery em uma cópia do GLB piloto."""

import argparse
import json
import re
import shutil
import struct
from pathlib import Path


def prepare_gallery(source, destination):
    tree_mesh = re.compile(r"V5_Arvore_(?:copa|tronco)\.00[3-8]")
    with source.open("rb") as original:
        magic, version, total_bytes, json_bytes, chunk = struct.unpack("<4sIII4s", original.read(20))
        if (magic, version, chunk) != (b"glTF", 2, b"JSON") or total_bytes != source.stat().st_size:
            raise ValueError("A origem precisa ser um GLB 2.0 válido.")

        scene = json.loads(original.read(json_bytes))
        children = {child for node in scene["nodes"] for child in node.get("children", [])}
        selected = set()
        for index, node in enumerate(scene["nodes"]):
            name = node.get("name", "")
            if not tree_mesh.fullmatch(name):
                continue
            if index in children or node.get("children") or "mesh" not in node:
                raise ValueError(f"A malha decorativa mudou de estrutura: {name}")
            if len(scene["meshes"][node["mesh"]]["primitives"]) != 1:
                raise ValueError(f"A malha decorativa deve ter uma única primitiva: {name}")
            node.setdefault("extras", {})["xepaDistanceCull"] = True
            selected.add(name)

        expected = {f"V5_Arvore_{part}.{num:03d}" for part in ("copa", "tronco") for num in range(3, 9)}
        if selected != expected:
            raise ValueError(f"A origem está sem as malhas esperadas: {sorted(expected - selected)}")

        metadata = json.dumps(scene, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        metadata += b" " * (-len(metadata) % 4)
        with destination.open("xb") as output:
            output.write(struct.pack("<4sIII4s", magic, version, total_bytes - json_bytes + len(metadata), len(metadata), chunk))
            output.write(metadata)
            shutil.copyfileobj(original, output)
    return len(selected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    print(f"{prepare_gallery(args.source, args.destination)} malhas decorativas marcadas em {args.destination}")
