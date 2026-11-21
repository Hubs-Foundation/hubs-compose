"""Apply a matte foliage material to the Rainha da Paz trees in Hubs v21."""

from copy import deepcopy
from hashlib import file_digest
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets" / "integracao_omnicloud_3_2_7"
SOURCE = ASSETS / "cidade_v21_hubs_nav_saida_festival.glb"
OUTPUT = ASSETS / "cidade_v21_hubs_nav_rainha_da_paz.glb"
SOURCE_SHA256 = "62d2defd5018b7a6199d8278fd6a66a2c666623e758dae710c465f6a8aad46c4"
GLB = run_path(str(HERE / "tmp-rebuild-festival-ramp.py"))


def main():
    with SOURCE.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != SOURCE_SHA256:
            raise ValueError("A correção requer o GLB publicado junto à saída do Festival.")

    before, blob = GLB["load_glb"](SOURCE)
    doc = deepcopy(before)
    node = next(node for node in doc["nodes"] if node.get("name") == "ORIG__Plane.014")
    mesh = doc["meshes"][node["mesh"]]
    target = next(
        p for p in mesh["primitives"]
        if doc["materials"][p["material"]]["name"] == "light green .002"
    )
    old_material = target["material"]
    texture = doc["materials"][old_material]["pbrMetallicRoughness"]["baseColorTexture"]
    image = doc["textures"][texture["index"]]["source"]
    if texture.get("texCoord") != 1 or doc["images"][image]["name"] != "Trees":
        raise ValueError("O vínculo com a textura original da folhagem mudou.")

    new_material = len(doc["materials"])
    doc["materials"].append({
        "name": "Rainha da Paz - Folhagem fosca",
        "doubleSided": True,
        "extensions": {"KHR_materials_specular": {"specularFactor": 0}},
        "pbrMetallicRoughness": {
            "baseColorFactor": [0.105, 0.23, 0.037, 1],
            "metallicFactor": 0,
            "roughnessFactor": 0.9,
        },
    })
    target["material"] = new_material

    staged = OUTPUT.with_suffix(".tmp")
    try:
        GLB["save_glb"](staged, doc, blob)
        actual, actual_blob = GLB["load_glb"](staged)
        actual_target = actual["meshes"][node["mesh"]]["primitives"][
            mesh["primitives"].index(target)
        ]
        if actual_target["material"] != new_material or actual["materials"].pop() != doc["materials"][-1]:
            raise ValueError("O material corrigido não foi gravado corretamente.")
        actual_target["material"] = old_material
        if actual != before or actual_blob != blob:
            raise ValueError("A exportação alterou dados fora do material da folhagem.")
        staged.replace(OUTPUT)
    finally:
        staged.unlink(missing_ok=True)
    print(f"GLB validado: {OUTPUT}")


if __name__ == "__main__":
    main()
