"""Aponta o UV 0 para o UV 1 nos materiais que o Hubs não consegue amostrar."""
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "insumos" / "xepa-objectos-pista-revisada.glb"
TARGET = ROOT / "docs" / "insumos" / "xepa-objectos-pista-uv0.glb"

SLOTS = (
    ("pbrMetallicRoughness", "baseColorTexture"),
    (None, "emissiveTexture"),
    (None, "normalTexture"),
    (None, "occlusionTexture"),
    ("pbrMetallicRoughness", "metallicRoughnessTexture"),
)


def read_glb(path):
    data = path.read_bytes()
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2 or length != len(data):
        raise SystemExit(f"GLB inesperado: {path}")
    offset = 12
    document = None
    blob = None
    while offset < length:
        chunk_length, chunk_type = struct.unpack_from("<I4s", data, offset)
        chunk = data[offset + 8 : offset + 8 + chunk_length]
        if chunk_type == b"JSON":
            document = json.loads(chunk)
        elif chunk_type == b"BIN\x00":
            blob = chunk
        offset += 8 + chunk_length
    if document is None or blob is None:
        raise SystemExit(f"GLB sem JSON ou BIN: {path}")
    return document, blob


def write_glb(path, document, blob):
    payload = json.dumps(document, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    payload += b" " * ((4 - len(payload) % 4) % 4)
    blob += b"\x00" * ((4 - len(blob) % 4) % 4)
    total = 12 + 8 + len(payload) + 8 + len(blob)
    with path.open("wb") as handle:
        handle.write(struct.pack("<4sII", b"glTF", 2, total))
        handle.write(struct.pack("<I4s", len(payload), b"JSON"))
        handle.write(payload)
        handle.write(struct.pack("<I4s", len(blob), b"BIN\x00"))
        handle.write(blob)


def texture_infos(material):
    found = []
    for parent, key in SLOTS:
        node = material.get(parent, material) if parent else material
        info = node.get(key) if isinstance(node, dict) else None
        if isinstance(info, dict):
            found.append(info)
    return found


def main():
    document, blob = read_glb(SOURCE)
    materials = document["materials"]
    meshes = document["meshes"]
    accessors = document["accessors"]
    changed = []

    for index, material in enumerate(materials):
        infos = texture_infos(material)
        custom = [info for info in infos if info.get("texCoord", 0) not in (0, None)]
        if not custom:
            continue
        values = {info["texCoord"] for info in custom}
        if values - {1, -1}:
            raise SystemExit(f"texCoord não previsto em {material.get('name')}: {values}")
        if 1 in values and any(info.get("texCoord", 0) in (0, None) for info in infos):
            raise SystemExit(f"{material.get('name')} mistura UV 0 e UV 1")

        primitives = [
            (mesh.get("name") or "", primitive)
            for mesh in meshes
            for primitive in mesh.get("primitives", [])
            if primitive.get("material") == index
        ]
        if 1 in values:
            if not primitives:
                for info in custom:
                    info.pop("texCoord", None)
                changed.append((material.get("name"), "sem malha", "texCoord removido"))
                continue
            for mesh_name, primitive in primitives:
                attributes = primitive.setdefault("attributes", {})
                source = attributes.get("TEXCOORD_1")
                if source is None:
                    raise SystemExit(f"{mesh_name} não tem TEXCOORD_1")
                accessor = accessors[source]
                if accessor.get("type") != "VEC2":
                    raise SystemExit(f"{mesh_name} TEXCOORD_1 não é VEC2")
                attributes["TEXCOORD_0"] = source
            for info in custom:
                info.pop("texCoord", None)
            changed.append((material.get("name"), primitives[0][0], "UV 0 aponta para UV 1"))
        else:
            for info in custom:
                info.pop("texCoord", None)
            names = ", ".join(name for name, _ in primitives) or "sem malha"
            changed.append((material.get("name"), names, "texCoord -1 removido"))

    write_glb(TARGET, document, blob)
    check, _ = read_glb(TARGET)
    leftover = []
    for material in check["materials"]:
        for info in texture_infos(material):
            if info.get("texCoord", 0) not in (0, None):
                leftover.append((material.get("name"), info.get("texCoord")))
    if leftover:
        raise SystemExit(f"ainda há texCoord customizado: {leftover}")
    for row in changed:
        print(" | ".join(row))
    print(f"gravado {TARGET} {TARGET.stat().st_size}")


if __name__ == "__main__":
    sys.exit(main())
