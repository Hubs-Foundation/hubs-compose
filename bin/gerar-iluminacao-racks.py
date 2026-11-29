"""Gera a variante de materiais do pacote publicado dos racks."""

import hashlib
import json
from pathlib import Path
import struct
import sys


REFERENCE_SHA = "8def8c0a291989a8cdb47e0913ce24e3232888f5d9062410bda4f2f9b521a8c1"
BASE_COLORS = {
    "Grafite.001": [0.058, 0.052, 0.047, 1],
    "V3_Grafite_original": [0.058, 0.052, 0.047, 1],
    "Borracha.001": [0.015, 0.018, 0.021, 1],
    "V31_Aluminio": [0.235, 0.273, 0.283, 1],
    "V32_Aluminio": [0.235, 0.273, 0.283, 1],
    "V323_Aluminio": [0.235, 0.273, 0.283, 1],
}
EMISSIVE_COLORS = {
    "V323_Fibra_CDN": [0.13, 0.105, 0.23],
    "V31_Fibra_futura": [0.095, 0.095, 0.24],
    "V323_Tela": [0.007, 0.026, 0.035],
}


def main(reference, output):
    source = reference.read_bytes()
    if hashlib.sha256(source).hexdigest() != REFERENCE_SHA:
        raise ValueError("O GLB de entrada difere da referência publicada do piloto v4.")
    json_size = struct.unpack_from("<I", source, 12)[0]
    json_end = 20 + json_size
    model = json.loads(source[20:json_end])
    materials = {material["name"]: material for material in model["materials"]}
    for name, color in BASE_COLORS.items():
        materials[name]["pbrMetallicRoughness"]["baseColorFactor"] = color
    for name, color in EMISSIVE_COLORS.items():
        materials[name]["emissiveFactor"] = color
    encoded = json.dumps(model, separators=(",", ":"), ensure_ascii=True).encode()
    encoded += b" " * (-len(encoded) % 4)
    binary_chunk = source[json_end:]
    header = struct.pack("<4sIII4s", b"glTF", 2, 20 + len(encoded) + len(binary_chunk), len(encoded), b"JSON")
    with output.open("xb") as candidate:
        candidate.write(header + encoded + binary_chunk)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Uso: python bin/gerar-iluminacao-racks.py REFERENCIA.glb CANDIDATO.glb")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
