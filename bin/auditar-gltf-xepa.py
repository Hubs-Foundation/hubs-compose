#!/usr/bin/env python3
"""Inspect glTF binaries for the Xepa client without rewriting them."""

import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = [
    ROOT / "services/hubs/src/assets/models",
    ROOT / "services/hubs/src/assets/xepa-skate/skate.glb",
    ROOT / "services/hubs/public/xepa-avatar-walk.glb",
    ROOT / "docs/insumos/rack-iluminacao-v1.glb",
    ROOT / "docs/insumos/xepa-gallery-restaurada.glb",
    ROOT / "docs/insumos/xepa-gallery-glitches-corrigidos.glb",
    ROOT / "docs/insumos/xepa-gallery-entrada-reconstruida.glb",
    ROOT / "docs/insumos/xepa-passarela-festival.glb",
    ROOT / "docs/insumos/xepa-passarela-festival-unificada.glb",
    ROOT / "docs/insumos/xepa-passarela-festival-unificada-nav.glb",
    ROOT / "docs/insumos/xepa-passarela-festival-painel-livre.glb",
    ROOT / "docs/insumos/xepa-objectos-pista-revisada.glb",
]


def load_glb(path):
    data = path.read_bytes()
    if len(data) < 20:
        raise ValueError("arquivo curto demais")
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF" or version != 2:
        raise ValueError(f"não é glTF 2 ({magic!r}, versão {version})")
    offset = 12
    document = None
    bin_length = 0
    while offset + 8 <= len(data):
        chunk_length, chunk_type = struct.unpack_from("<I4s", data, offset)
        offset += 8
        chunk = data[offset : offset + chunk_length]
        offset += chunk_length
        if chunk_type == b"JSON":
            document = json.loads(chunk)
        elif chunk_type == b"BIN\x00":
            bin_length = chunk_length
    if document is None:
        raise ValueError("chunk JSON ausente")
    return document, bin_length, len(data)


def accessor_count(document, index):
    return document["accessors"][index]["count"]


def summarize(path):
    document, bin_length, file_size = load_glb(path)
    triangles = 0
    primitives = 0
    skipped_modes = 0
    for mesh in document.get("meshes", []):
        for primitive in mesh.get("primitives", []):
            primitives += 1
            mode = primitive.get("mode", 4)
            if mode != 4:
                skipped_modes += 1
                continue
            if "indices" in primitive:
                triangles += accessor_count(document, primitive["indices"]) // 3
            else:
                position = primitive.get("attributes", {}).get("POSITION")
                if position is not None:
                    triangles += accessor_count(document, position) // 3
    textures = document.get("textures", [])
    used_images = {texture.get("source") for texture in textures if texture.get("source") is not None}
    images = []
    unused_images = []
    for index, image in enumerate(document.get("images", [])):
        view = image.get("bufferView")
        size = 0
        if view is not None:
            size = document["bufferViews"][view].get("byteLength", 0)
        entry = {"index": index, "name": image.get("name", ""), "mime": image.get("mimeType", ""), "bytes": size}
        images.append(entry)
        if index not in used_images:
            unused_images.append(entry)
    materials = []
    for material in document.get("materials", []):
        pbr = material.get("pbrMetallicRoughness", {})
        materials.append(
            {
                "name": material.get("name", ""),
                "unlit": "KHR_materials_unlit" in material.get("extensions", {}),
                "baseColor": "baseColorTexture" in pbr or "baseColorFactor" in pbr,
                "emissive": material.get("emissiveFactor", [0, 0, 0]),
                "alpha": material.get("alphaMode", "OPAQUE"),
            }
        )
    animations = [
        {"name": clip.get("name", ""), "samplers": len(clip.get("samplers", []))}
        for clip in document.get("animations", [])
    ]
    extensions = document.get("extensionsUsed", [])
    return {
        "path": str(path.relative_to(ROOT)).replace("\\", "/"),
        "bytes": file_size,
        "binBytes": bin_length,
        "meshes": len(document.get("meshes", [])),
        "primitives": primitives,
        "triangles": triangles,
        "skippedModes": skipped_modes,
        "materials": len(materials),
        "materialRoles": materials,
        "images": images,
        "imageBytes": sum(image["bytes"] for image in images),
        "unusedImages": unused_images,
        "animations": animations,
        "extensions": extensions,
        "skins": len(document.get("skins", [])),
    }


def main():
    files = []
    for target in TARGETS:
        if target.is_dir():
            files.extend(sorted(target.glob("*.glb")))
        elif target.is_file():
            files.append(target)
    reports = []
    errors = []
    for path in files:
        try:
            reports.append(summarize(path))
        except Exception as error:
            errors.append(f"{path}: {error}")
    reports.sort(key=lambda item: item["bytes"], reverse=True)
    out = ROOT / "docs/resultados"
    out.mkdir(parents=True, exist_ok=True)
    json_path = out / "auditoria-gltf-2026-11-29.json"
    public = []
    for report in reports:
        item = dict(report)
        item.pop("materialRoles", None)
        public.append(item)
    json_path.write_text(json.dumps({"reports": public, "errors": errors}, indent=2), encoding="utf-8")
    lines = [
        "# Auditoria glTF da Xepa",
        "",
        "Leitura dos GLBs atuais. Nenhum arquivo 3D foi reescrito.",
        "O cliente Hubs continua no fork three.js r141, com DRACO e KTX2 já ligados em `gltf-model-plus.js`.",
        "",
        "| Arquivo | MB | Triângulos | Primitivas | Imagens MB | Animações | Extensões |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for report in reports:
        lines.append(
            "| `{path}` | {mb:.2f} | {triangles:,} | {primitives} | {images:.2f} | {clips} | {extensions} |".format(
                path=report["path"],
                mb=report["bytes"] / 1048576,
                triangles=report["triangles"],
                primitives=report["primitives"],
                images=report["imageBytes"] / 1048576,
                clips=len(report["animations"]),
                extensions=", ".join(report["extensions"]) or "—",
            ).replace(",", ".")
        )
    lines.extend(["", "## O que a leitura muda", ""])
    compressed = [item["path"] for item in reports if any(name in item["extensions"] for name in (
        "KHR_draco_mesh_compression", "KHR_texture_basisu", "EXT_meshopt_compression"))]
    unused = [(item["path"], image) for item in reports for image in item["unusedImages"]]
    lines.append(
        "Nenhum GLB lido usa Draco, KTX2 ou Meshopt."
        if not compressed
        else "Compressão encontrada em: " + ", ".join(compressed) + "."
    )
    if unused:
        lines.append("Imagens sem textura apontando para elas:")
        for path, image in unused:
            lines.append(f"- `{path}` imagem {image['index']} ({image['bytes']} bytes)")
    else:
        lines.append("Não há imagem sem referência. Não foi criada uma versão nova só para apagar textura órfã.")
    heavy = max(reports, key=lambda item: item["triangles"])
    lines.append(
        f"O maior custo de geometria está em `{heavy['path']}` com {heavy['triangles']} triângulos e {heavy['bytes']} bytes."
    )
    lines.append(
        "A intervenção desta rodada não recomprime esses GLBs. O orçamento de quadro já medido na GTX 650 continua sendo o critério, e uma versão nova só entra depois de um candidato medido na mesma sala."
    )
    lines.extend(["", "## Materiais", ""])
    for report in reports:
        roles = report["materialRoles"]
        if not roles:
            continue
        emissive = [role for role in roles if any(channel > 0 for channel in role["emissive"])]
        unlit = [role for role in roles if role["unlit"]]
        if not emissive and not unlit:
            continue
        line = (
            f"- `{report['path']}`: {report['materials']} materiais, "
            f"{len(emissive)} com emissão, {len(unlit)} sem luz"
        )
        if report["bytes"] < 10 * 1048576:
            names = [role["name"] or "(sem nome)" for role in emissive[:8]]
            if names:
                line += ". Emissão: " + ", ".join(names)
        lines.append(line)
    lines.extend(
        [
            "",
            "No cliente, o renderer usa o tone mapping linear da cena. O passe ACES do `EffectComposer` só liga com o pipeline HDR, e nesse modo o renderer fica em `NoToneMapping`. As duas curvas não se acumulam.",
            "",
            "A cor de base glTF permanece sRGB por especificação. Intensidades de luz da three.js r155 não se aplicam ao fork r141.",
            "",
        ]
    )
    if errors:
        lines.extend(["## Falhas de leitura", ""] + [f"- {error}" for error in errors])
    md_path = out / "auditoria-gltf-2026-11-29.md"
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(md_path)
    if errors:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
