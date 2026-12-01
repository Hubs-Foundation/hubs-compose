"""Aplica à cidade atual os três estágios publicados do piloto OmniCloud."""
import argparse
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "assets" / "integracao_omnicloud_3_2_7"))
from exportar_piloto_porta_dc import export, read_glb, write_glb

SOURCE_HASH = "c86602f0de224102b9bf402e9b7fdb6c017056569ba25413897c20663824b5c1"

# Elementos da casca, marca, rampa, guarita externa, navegação e iluminação global.
# Sinalização e vegetação com partes externas também ficam na base.
EXTERIOR = {
    *range(849, 852), 853, *range(856, 871), 902, *range(926, 937),
    938, 939, 946, 947, 949, 1719, 1720, 1721,
}
FRONT = {831, 832, 833, 834, 835, 836, 852, 854, 871, 950, 964, 966}
RACKS = {951, 952, 953, 954, 955, 956, 957, 958, 959, 960, 961, 962, 1729}
CORE_ROOTS = {1154, 1342, 1530, 1718}
TAGS = ("xepaOmniFront", "xepaOmniSecond", "xepaOmniRacks")


def retain_dynamic_content(document):
    nodes = document["nodes"]
    root = nodes[1722]
    if root.get("name") != "XEPA_DC_HUBS_ROOT":
        raise ValueError("A estrutura da OmniCloud diverge da revisão testada.")
    zones = nodes[-1]["extras"]["xepa_zones"]["zones"]
    for zone, tag in zip(zones, TAGS, strict=True):
        zone.setdefault("residentTags", []).append(tag)
    zones[0]["loadBounds"]["min"][2] = zones[0]["unloadBounds"]["min"][2]
    zones[0]["visibleBounds"]["min"][2] = 130

    def tag_branch(index, tag):
        node = nodes[index]
        if "mesh" in node or node.get("extensions"):
            node.setdefault("extras", {})[tag] = True
        for child in node.get("children", []):
            tag_branch(child, tag)

    for index in root["children"]:
        if index in EXTERIOR:
            continue
        zone = 0 if index in FRONT else 2 if index in RACKS or index in CORE_ROOTS else 1
        tag_branch(index, TAGS[zone])
    for node in nodes:
        if node.get("name") == "Laboratorio_interativo_cabine":
            node.setdefault("extras", {})[TAGS[0]] = True


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    with args.source.open("rb") as glb:
        if hashlib.file_digest(glb, "sha256").hexdigest() != SOURCE_HASH:
            cli.error("Use a revisão 4uaXfWc da cidade; os índices dependem dela.")
    export(args.source, args.output, "https://hubs.local:4000/files/racks.glb",
           progressive=True, expanded=True, residents=True)
    base = args.output / "cidade-base.glb"
    document, binary = read_glb(base)
    retain_dynamic_content(document)
    write_glb(base, document, binary)


if __name__ == "__main__":
    main()
