"""Remove the floating hexagonal stair supports from the Hubs Festival platform."""

from copy import deepcopy
from hashlib import file_digest
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets" / "integracao_omnicloud_3_2_7"
SOURCE = ASSETS / "cidade_v21_hubs_nav_rainha_da_paz.glb"
OUTPUT = ASSETS / "cidade_v21_hubs_nav_sem_suportes.glb"
SOURCE_SHA256 = "73eb23b48f7b2344eb58f5e5f6feb7e3a24cba0cd53dbbdffa31cc7975bfe689"
GLB = run_path(str(HERE / "tmp-rebuild-festival-ramp.py"))
SUPPORTS = {
    "ORIG__Circle": 144,
    "ORIG__Circle.004": 120,
    "ORIG__Circle.019": 144,
    "ORIG__Circle.020": 120,
    "ORIG__Circle.021": 96,
    "ORIG__Circle.022": 96,
    "ORIG__Circle.023": 48,
}


def main():
    with SOURCE.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != SOURCE_SHA256:
            raise ValueError("A correção requer o GLB publicado com a folhagem da Rainha da Paz.")

    before, blob = GLB["load_glb"](SOURCE)
    doc = deepcopy(before)
    roots = doc["scenes"][doc["scene"]]["nodes"]
    removed = {}
    for index in roots:
        node = doc["nodes"][index]
        name = node["name"]
        if name not in SUPPORTS:
            continue
        mesh = doc["meshes"][node["mesh"]]
        index_count = sum(doc["accessors"][p["indices"]]["count"] for p in mesh["primitives"])
        if index_count != SUPPORTS[name] * 3 or node.get("children") or node.get("extensions"):
            raise ValueError(f"Geometria ou vínculos inesperados em {name}.")
        removed[name] = index

    if removed.keys() != SUPPORTS.keys():
        raise ValueError("Nem todas as malhas dos suportes foram encontradas.")
    removed_indices = set(removed.values())
    roots[:] = [index for index in roots if index not in removed_indices]

    staged = OUTPUT.with_suffix(".tmp")
    try:
        GLB["save_glb"](staged, doc, blob)
        actual, actual_blob = GLB["load_glb"](staged)
        actual_roots = actual["scenes"][actual["scene"]]["nodes"]
        if actual_roots != roots or actual_blob != blob:
            raise ValueError("A remoção alterou o GLB fora das raízes esperadas.")
        actual_roots[:] = before["scenes"][before["scene"]]["nodes"]
        if actual != before:
            raise ValueError("A remoção alterou outros dados da cena.")
        staged.replace(OUTPUT)
    finally:
        staged.unlink(missing_ok=True)
    print(f"Sete malhas removidas da cena: {OUTPUT}")


if __name__ == "__main__":
    main()
