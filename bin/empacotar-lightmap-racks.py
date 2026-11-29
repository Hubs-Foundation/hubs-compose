"""Aplica o bake ao GLB principal publicado no piloto, mantendo o restante da cena."""

import hashlib
import json
from pathlib import Path
import struct
import sys
import zlib

import bpy


BASE_SHA = "ee9607efc64a3eb214bca74cfdbce56acd54e861c75f488082826451c13cf500"


def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def encode_map(exr, scale):
    image = bpy.data.images.load(str(exr), check_existing=False)
    width, height = image.size
    pixels = image.pixels[:]
    scanlines = bytearray()
    for y in range(height - 1, -1, -1):
        scanlines.append(0)
        for x in range(width):
            start = (y * width + x) * 4
            scanlines.extend(round(min(1, max(0, value / scale)) * 255) for value in pixels[start:start + 3])
    png = (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + png_chunk(b"IDAT", zlib.compress(scanlines))
        + png_chunk(b"IEND", b"")
    )
    return png


def main(reference, exr, output, ao=False):
    payload = reference.read_bytes()
    if hashlib.sha256(payload).hexdigest() != BASE_SHA:
        raise ValueError("O GLB principal deve ser a referência publicada do piloto v4.")
    json_end = 20 + struct.unpack_from("<I", payload, 12)[0]
    model = json.loads(payload[20:json_end])
    binary = bytearray(payload[json_end + 8:])
    floor, = (node for node in model["nodes"] if node.get("name") == "V2_Piso_interior.001")
    primitive, = model["meshes"][floor["mesh"]]["primitives"]
    attributes = primitive["attributes"]
    position = model["accessors"][attributes["POSITION"]]
    view = model["bufferViews"][position["bufferView"]]
    if position["componentType"] != 5126 or "TEXCOORD_1" in attributes or view["buffer"] != 0:
        raise ValueError("O piso publicado requer uma revisão do mapeamento UV.")
    start = view.get("byteOffset", 0) + position.get("byteOffset", 0)
    stride = view.get("byteStride", 12)
    xmin, _, zmin = position["min"]
    xmax, _, zmax = position["max"]
    points = [vertex.co for vertex in bpy.context.scene.objects["V2_Piso_interior"].data.vertices]
    source_bounds = [min(p.x for p in points), max(p.x for p in points),
                     -max(p.y for p in points), -min(p.y for p in points)]
    if any(abs(a - b) > 0.001 for a, b in zip(source_bounds, [xmin, xmax, zmin, zmax])):
        raise ValueError("Os limites do piso Blender divergem da malha publicada.")

    uv = bytearray()
    for i in range(position["count"]):
        x, _, z = struct.unpack_from("<fff", binary, start + i * stride)
        uv.extend(struct.pack("<ff",
                              0.02 + 0.96 * (x - xmin) / (xmax - xmin),
                              0.02 + 0.96 * (z - zmin) / (zmax - zmin)))

    def append_view(data):
        index = len(model["bufferViews"])
        model["bufferViews"].append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(data)})
        binary.extend(data)
        binary.extend(b"\x00" * (-len(binary) % 4))
        return index

    attributes["TEXCOORD_1"] = len(model["accessors"])
    model["accessors"].append({
        "bufferView": append_view(uv), "componentType": 5126, "count": position["count"], "type": "VEC2"
    })
    scale = 1 if ao else 2.5
    png = encode_map(exr, scale)
    suffix = "contato dos racks" if ao else "luz dos racks"
    model["images"].append({"bufferView": append_view(png), "mimeType": "image/png", "name": suffix})
    texture_index = len(model["textures"])
    model["textures"].append({"source": len(model["images"]) - 1})
    material = model["materials"][primitive["material"]].copy()
    if ao:
        material["occlusionTexture"] = {"index": texture_index, "texCoord": 1, "strength": 0.75}
    else:
        material["extensions"] = dict(material.get("extensions", {}), MOZ_lightmap={
            "index": texture_index, "intensity": scale * 0.45
        })
        if "MOZ_lightmap" not in model["extensionsUsed"]:
            model["extensionsUsed"].append("MOZ_lightmap")
    material["name"] += " | " + suffix
    primitive["material"] = len(model["materials"])
    model["materials"].append(material)
    model["buffers"][0]["byteLength"] = len(binary)
    metadata = json.dumps(model, separators=(",", ":"), ensure_ascii=False).encode()
    metadata += b" " * (-len(metadata) % 4)
    header = struct.pack("<4sIII4s", b"glTF", 2, 28 + len(metadata) + len(binary), len(metadata), b"JSON")
    with output.open("xb") as stream:
        stream.write(header)
        stream.write(metadata)
        stream.write(struct.pack("<I4s", len(binary), b"BIN\0"))
        stream.write(binary)
    print(f"Mapa PNG: {len(png)} bytes, GLB: {output.stat().st_size} bytes")


if __name__ == "__main__":
    arguments = sys.argv[sys.argv.index("--") + 1:]
    if len(arguments) != 3 and arguments[3:] != ["--ao"]:
        sys.exit("Uso: blender ARQUIVO.blend --python empacotar-lightmap-racks.py -- BASE.glb BAKE.exr SAIDA.glb [--ao]")
    main(*(Path(argument).resolve() for argument in arguments[:3]), ao=arguments[3:] == ["--ao"])
