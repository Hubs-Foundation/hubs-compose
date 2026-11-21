"""Repair the Festival exit in the exported v21 Hubs scene."""

from collections import defaultdict, deque
from hashlib import file_digest
from pathlib import Path
from runpy import run_path


HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets" / "integracao_omnicloud_3_2_7"
SOURCE = ASSETS / "cidade_v21_hubs_nav.glb"
OUTPUT = ASSETS / "cidade_v21_hubs_nav_saida_festival.glb"
SOURCE_SHA256 = "6fa45adb8c797ff1302fc0be1e86e8e56ec0e5bf923e5c76c4a568468b8afca6"
GLB = run_path(str(HERE / "tmp-rebuild-festival-ramp.py"))


def normal_y(vertices, triangle):
    a, b, c = (vertices[index] for index in triangle)
    return (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])


def verify(vertices, triangles, connector, ramp_edge, sidewalk_edge):
    # Hubs builds adjacency after merging coincident positions.
    edges = defaultdict(list)
    for index, (a, b, c) in enumerate(triangles):
        for start, end in ((a, b), (b, c), (c, a)):
            edge = tuple(sorted((vertices[start], vertices[end])))
            edges[edge].append(index)

    for a, b in [sidewalk_edge, *zip(ramp_edge, ramp_edge[1:])]:
        neighbors = edges[tuple(sorted((vertices[a], vertices[b])))]
        if len(neighbors) != 2 or sum(index in connector for index in neighbors) != 1:
            raise ValueError(f"Invalid join at edge {(a, b)}")
        if any(normal_y(vertices, triangles[index]) <= 0 for index in neighbors):
            raise ValueError(f"Unwalkable face at edge {(a, b)}")

    queue = deque(connector)
    visited = set(connector)
    reached_ramp = reached_sidewalk = False
    while queue and not (reached_ramp and reached_sidewalk):
        index = queue.popleft()
        a, b, c = triangles[index]
        x, y, z = (sum(coords) / 3 for coords in zip(vertices[a], vertices[b], vertices[c]))
        reached_ramp |= 367 < x < 375 and y > 2 and 72 < z < 82
        reached_sidewalk |= 367 < x < 375 and 0.2 < y < 0.3 and 97 < z < 106
        for start, end in ((a, b), (b, c), (c, a)):
            edge = tuple(sorted((vertices[start], vertices[end])))
            if len(edges[edge]) != 2:
                continue
            for other in edges[edge]:
                if other not in visited and normal_y(vertices, triangles[other]) > 0:
                    visited.add(other)
                    queue.append(other)
    if not (reached_ramp and reached_sidewalk):
        raise ValueError(f"Festival route incomplete: ramp={reached_ramp}, sidewalk={reached_sidewalk}")


def main():
    with SOURCE.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != SOURCE_SHA256:
            raise ValueError("This repair requires the published Festival v21 export.")

    doc, blob = GLB["load_glb"](SOURCE)
    node = next(node for node in doc["nodes"] if node.get("name") == "navMesh_V15")
    primitive = doc["meshes"][node["mesh"]]["primitives"][0]
    positions = primitive["attributes"]["POSITION"]
    indices = primitive["indices"]
    # This export stores navmesh positions in world coordinates.
    vertices = GLB["read_acc"](doc, blob, positions)
    triangles = list(zip(*[iter(GLB["read_acc"](doc, blob, indices))] * 3, strict=True))

    old_ramp_overlap = 22154
    ramp_start = 69775
    street_weld_start = 71205
    upper_weld_start = 71231
    row_faces = 26
    ramp_edge = (115981, 115982, 115983, 115984)
    sidewalk_edge = (76234, 76226)

    # Trim the ramp's overshoot at the street and give the connector room to
    # slope down to the sidewalk. Retire the old face overlapping that edge.
    for index in range(115976, 115990):
        x, y, _ = vertices[index]
        vertices[index] = (x, y, 89.2)
    del triangles[street_weld_start:upper_weld_start]
    del triangles[ramp_start:ramp_start + row_faces]
    del triangles[old_ramp_overlap]

    left, right = sidewalk_edge
    a, b, c, d = ramp_edge
    connector = range(len(triangles), len(triangles) + 4)
    triangles.extend(((left, b, a), (left, right, b), (right, c, b), (right, d, c)))

    for index in range(ramp_start - 1, len(triangles)):
        triangle = triangles[index]
        facing = normal_y(vertices, triangle)
        if abs(facing) < 1e-6:
            raise ValueError(f"Degenerate Festival face {index}")
        if facing < 0:
            a, b, c = triangle
            triangles[index] = (a, c, b)

    verify(vertices, triangles, connector, ramp_edge, sidewalk_edge)
    position_view = doc["bufferViews"][doc["accessors"][positions]["bufferView"]]
    index_accessor = doc["accessors"][indices]
    index_view = doc["bufferViews"][index_accessor["bufferView"]]
    position_data = GLB["pack_f32"](vertices)
    index_data = GLB["pack_u32"]([vertex for triangle in triangles for vertex in triangle])
    for view, data in ((position_view, position_data), (index_view, index_data)):
        offset = view["byteOffset"]
        blob[offset:offset + len(data)] = data
        view["byteLength"] = len(data)
    index_accessor["count"] = len(triangles) * 3

    staged = OUTPUT.with_suffix(".tmp")
    try:
        GLB["save_glb"](staged, doc, blob)
        staged.replace(OUTPUT)
    finally:
        staged.unlink(missing_ok=True)
    print(f"Verified ramp-to-sidewalk connectivity: {OUTPUT}")


if __name__ == "__main__":
    main()
