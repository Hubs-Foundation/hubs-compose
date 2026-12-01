"""Gera a variante de bancada da Gallery com três atlas leves embutidos."""
import argparse
from pathlib import Path
from runpy import run_path

ATLAS = {103: "V6_Atlas_BAKED.004", 104: "V6_Atlas_BAKED.006", 105: "V6_Atlas_BAKED.008"}
GLB = run_path(str(Path(__file__).with_name("corrigir-uv-pista-objectos.py")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("previews", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve() == args.source.resolve():
        parser.error("Escolha um caminho diferente para a variante.")

    document, blob = GLB["read_glb"](args.source)
    source_length = document["buffers"][0]["byteLength"]
    views = document["bufferViews"]
    replacements = {}
    for image_index, name in ATLAS.items():
        image = document["images"][image_index]
        if image.get("name") != name or image.get("mimeType") != "image/png":
            parser.error(f"Atlas inesperado na posição {image_index}.")
        preview = (args.previews / f"{image_index}-512.png").read_bytes()
        if preview[:8] != b"\x89PNG\r\n\x1a\n" or preview[16:24] != b"\x00\x00\x02\x00" * 2:
            parser.error(f"A prévia de {name} deve ser um PNG de 512 × 512.")
        replacements[image["bufferView"]] = preview

    new_blob = bytearray()
    cursor = 0
    for index, view in sorted(enumerate(views), key=lambda entry: entry[1].get("byteOffset", 0)):
        start = view.get("byteOffset", 0)
        end = start + view["byteLength"]
        if view["buffer"] != 0 or not cursor <= start < end <= source_length:
            parser.error("O GLB tem buffer views sobrepostos ou inválidos.")
        new_blob.extend(blob[cursor:start])
        new_blob.extend(bytes((start - len(new_blob)) % 4))
        view["byteOffset"] = len(new_blob)
        data = replacements[index] if index in replacements else memoryview(blob)[start:end]
        view["byteLength"] = len(data)
        new_blob.extend(data)
        cursor = end

    new_blob.extend(blob[cursor:source_length])
    document["buffers"][0]["byteLength"] = len(new_blob)
    GLB["write_glb"](args.output, document, bytes(new_blob))
    print(f"{args.source.stat().st_size} -> {args.output.stat().st_size} bytes")


if __name__ == "__main__":
    main()
