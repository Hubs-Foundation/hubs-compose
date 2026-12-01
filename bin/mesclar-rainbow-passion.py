"""Consolida as primitivas de Rainbow-passion para um ensaio de draw calls."""
import argparse
from pathlib import Path
from runpy import run_path

import struct

GLB = run_path(str(Path(__file__).with_name("corrigir-uv-pista-objectos.py")))
FORMATS = {5123: "H", 5125: "I", 5126: "f"}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}


def accessor_data(document, blob, index):
    accessor = document["accessors"][index]
    view = document["bufferViews"][accessor["bufferView"]]
    if "sparse" in accessor or accessor.get("normalized") or view["buffer"] != 0:
        raise ValueError("Accessor incompatível com este ensaio.")
    layout = struct.Struct("<" + FORMATS[accessor["componentType"]] * WIDTHS[accessor["type"]])
    start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    stride = view.get("byteStride", layout.size)
    return [layout.unpack_from(blob, start + i * stride) for i in range(accessor["count"])]


def merge(document, blob):
    (node,) = [n for n in document["nodes"] if n.get("name") == "ORIG__Rainbow-passion"]
    mesh = document["meshes"][node["mesh"]]
    parts = mesh["primitives"]
    expected = {"POSITION", "NORMAL", "TEXCOORD_0"}
    material = parts[0]["material"]
    if len(parts) != 26 or sum(n.get("mesh") == node["mesh"] for n in document["nodes"]) != 1:
        raise ValueError("A malha deve ter 26 primitivas e um único nó.")
    if any(
        set(part) - {"attributes", "indices", "material", "mode"}
        or part["material"] != material or part.get("mode", 4) != 4
        or set(part["attributes"]) != expected for part in parts
    ):
        raise ValueError("As primitivas não têm o layout esperado.")

    vertices = {name: [] for name in sorted(expected)}
    indices = []
    offset = 0
    for part in parts:
        arrays = {name: accessor_data(document, blob, index) for name, index in part["attributes"].items()}
        count = len(arrays["POSITION"])
        raw_indices = [value for (value,) in accessor_data(document, blob, part["indices"])]
        if (
            any(len(array) != count for array in arrays.values())
            or any(document["accessors"][index]["componentType"] != 5126 for index in part["attributes"].values())
            or not raw_indices or len(raw_indices) % 3 or min(raw_indices) < 0 or max(raw_indices) >= count
        ):
            raise ValueError("Dados de vértice ou índices incompatíveis.")
        for name, array in arrays.items():
            vertices[name].extend(array)
        indices.extend((value + offset,) for value in raw_indices)
        offset += count

    output = bytearray(blob[:document["buffers"][0]["byteLength"]])

    def append(array, component, kind, target, bounds=False):
        output.extend(bytes(-len(output) % 4))
        start = len(output)
        layout = struct.Struct("<" + FORMATS[component] * WIDTHS[kind])
        output.extend(b"".join(layout.pack(*row) for row in array))
        views = document["bufferViews"]
        accessors = document["accessors"]
        accessor = {"bufferView": len(views), "componentType": component, "count": len(array), "type": kind}
        if bounds:
            axes = list(zip(*array))
            accessor.update(min=[min(axis) for axis in axes], max=[max(axis) for axis in axes])
        views.append({"buffer": 0, "byteOffset": start, "byteLength": layout.size * len(array), "target": target})
        accessors.append(accessor)
        return len(accessors) - 1

    attributes = {}
    for name, array in vertices.items():
        attributes[name] = append(array, 5126, f"VEC{len(array[0])}", 34962, name == "POSITION")
    # Valores máximos do tipo são reservados em índices glTF.
    component = 5123 if max(indices)[0] < 65535 else 5125
    index = append(indices, component, "SCALAR", 34963)
    mesh["primitives"] = [{"material": material, "attributes": attributes, "indices": index}]
    document["buffers"][0]["byteLength"] = len(output)
    print(f"26 para 1 primitivas, {offset} vértices, {len(indices) // 3} triângulos")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists() or args.source.resolve() == args.output.resolve():
        parser.error("Escolha um arquivo de saída novo.")
    document, blob = GLB["read_glb"](args.source)
    output = merge(document, blob)
    GLB["write_glb"](args.output, document, bytes(output))


if __name__ == "__main__":
    main()
