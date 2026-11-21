"""Rebuild and weld the Rainha da Paz pedestrian surfaces into the published Hubs GLB."""
from collections import defaultdict, deque
from hashlib import file_digest
import json
from pathlib import Path
from runpy import run_path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[2] / ".tools"
sys.path.insert(0, str(TOOLS / "geometry"))

from shapely import Point, Polygon, STRtree, box, constrained_delaunay_triangles

ASSETS = HERE.parent / "assets" / "integracao_omnicloud_3_2_7"
SOURCE = ASSETS / "cidade_v21_hubs_nav_sem_suportes.glb"
OUTPUT = ASSETS / "cidade_v21_hubs_nav_rainha_acessos.glb"
SOURCE_SHA256 = "8d4d948a35d0d9864b0d1f3011d4209f5d015219d017a1a9b454f9f3d8ab2b37"
GLB = run_path(str(HERE / "tmp-rebuild-festival-ramp.py"))
CUT = box(78, -104, 248, 89)
COLLISION_SOURCES = {
    "ORIG__CombinedMesh.029": (0,), "ORIG__Cube": (0,), "ORIG__Cube.001": (0,),
    "ORIG__Cube.004": (0,), "ORIG__Cube.007": (0,), "ORIG__Plane": (0,),
    "ORIG__Plane.002": (0,), "ORIG__Plane.014": (0, 1), "ORIG__Rock 4": (0,),
    "ORIG__Rock 4.001": (0,), "ORIG__stone 24": (0,), "ORIG__stone 24.001": (0,),
    "V5_Acesso_Praca": (0,), "V5_Transicao_Praca": (0,), "navMesh_V15": (0,),
}
STAIR_PROFILE = ((-44.8, .560), (-46.5, 1.204), (-47.15, 1.204),
                 (-48.85, 1.843), (-52.8, 1.843))
GARDEN_PROFILE = ((48.0, 1.266), (46.55, 1.83), (45.60, 1.83), (43.0, .560))


def mesh_triangles(doc, blob, node_index, parts):
    nodes = doc["nodes"]
    matrix = GLB["world_matrix"](nodes, GLB["parent_map"](nodes), node_index)
    mesh = doc["meshes"][nodes[node_index]["mesh"]]
    for part in parts:
        primitive = mesh["primitives"][part]
        vertices = [
            tuple(sum(a * b for a, b in zip(row, (*vertex, 1))) for row in matrix[:3])
            for vertex in GLB["read_acc"](doc, blob, primitive["attributes"]["POSITION"])
        ]
        indices = GLB["read_acc"](doc, blob, primitive["indices"])
        yield part, (tuple(vertices[index] for index in triangle)
                     for triangle in zip(*[iter(indices)] * 3, strict=True))


def rebuild_local(doc, blob):
    vertices = []
    selected = {node["name"]: index for index, node in enumerate(doc["nodes"])}
    for name, parts in COLLISION_SOURCES.items():
        for part, triangles in mesh_triangles(doc, blob, selected[name], parts):
            for triangle in triangles:
                x, y, z = zip(*triangle)
                if max(x) < 71 or min(x) > 252 or max(z) < -112 or min(z) > 95 or min(y) > 4.4:
                    continue
                if name == "navMesh_V15":
                    # Use the former surface only as context around the new terrain.
                    if min(x) > 82 and max(x) < 244 and min(z) > -98 and max(z) < 79:
                        continue
                    if max(x) - min(x) > 40 or max(z) - min(z) > 40:
                        continue
                if name == "ORIG__Plane.014" and part == 1 and max(y) < 1.25:
                    continue
                vertices.extend((x, min(y, 5.5), z) for x, y, z in triangle)

    # The two visible risers are each 0.64 m high. Model a continuous
    # walking surface over them while keeping the rendered treads intact.
    # The garden access must also cross the existing curb to join the courtyard.
    for left, right, profile in ((152, 173.8, STAIR_PROFILE), (165, 171, GARDEN_PROFILE)):
        for (z0, y0), (z1, y1) in zip(profile, profile[1:]):
            a, b = (left, y0, z0), (right, y0, z0)
            c, d = (right, y1, z1), (left, y1, z1)
            vertices.extend((a, b, c, a, c, d))

    with TemporaryDirectory(prefix="rainha-nav-") as directory:
        source = Path(directory) / "input.json"
        result = Path(directory) / "output.json"
        source.write_text(json.dumps({
            "verts": [value for vertex in vertices for value in vertex],
            "faces": list(range(len(vertices))),
        }), encoding="utf8")
        subprocess.run([
            "node", str(HERE / "gerar_nav_rainha.cjs"), str(TOOLS / "recast/package/dist"),
            str(source), str(result),
        ], check=True)
        data = json.loads(result.read_text(encoding="utf8"))

    vertices = list(zip(*[iter(data["verts"])] * 3, strict=True))
    for triangle in zip(*[iter(data["indices"])] * 3, strict=True):
        surface = tuple(vertices[index] for index in triangle)
        if max(vertex[1] for vertex in surface) < 2.2:
            yield surface


def height(triangle, x, z):
    a, b, c = triangle
    ux, uz = b[0] - a[0], b[2] - a[2]
    vx, vz = c[0] - a[0], c[2] - a[2]
    det = ux * vz - uz * vx
    if abs(det) < 1e-10:
        return a[1]
    return a[1] + (
        ((x-a[0])*vz - (z-a[2])*vx) * (b[1]-a[1])
        + (ux*(z-a[2]) - uz*(x-a[0])) * (c[1]-a[1])
    ) / det


def planar(triangle):
    return Polygon([(x, z) for x, _, z in triangle])


def seam_side(x, z):
    left, bottom, right, top = CUT.bounds
    if x in (left, right):
        yield (0, x), z
    if z in (bottom, top):
        yield (1, z), x


def weld(old, new):
    exterior = []
    patch = []
    seam = defaultdict(set)
    original_seam = []
    for local, triangles in ((False, old), (True, new)):
        for triangle in triangles:
            xs, _, zs = zip(*triangle)
            left, bottom, right, top = CUT.bounds
            outside = max(xs) < left or min(xs) > right or max(zs) < bottom or min(zs) > top
            if outside:
                if not local:
                    exterior.append(triangle)
                continue
            polygon = planar(triangle)
            if polygon.area < 1e-9:
                continue
            if local:
                clipped = polygon.intersection(CUT)
            else:
                clipped = polygon.difference(CUT)
            parts = [clipped] if clipped.geom_type == "Polygon" else getattr(clipped, "geoms", ())
            for part in parts:
                if part.geom_type != "Polygon" or part.area < 1e-9:
                    continue
                if part.equals(polygon) and not part.intersects(CUT.boundary):
                    exterior.append(triangle)
                    continue
                patch.append((local, triangle, part))
                for ring in (part.exterior, *part.interiors):
                    for x, z in ring.coords:
                        for side, along in seam_side(x, z):
                            seam[side].add(round(along, 5))
                if not local and part.intersects(CUT.boundary):
                    original_seam.append((polygon, triangle))

    seam_tree = STRtree([polygon for polygon, _ in original_seam])

    def densify(ring):
        result = []
        points = list(ring.coords)
        for a, b in zip(points, points[1:]):
            result.append(a)
            common = dict(seam_side(*a)).keys() & dict(seam_side(*b)).keys()
            for side in common:
                axis, fixed = side
                lo, hi = sorted([a[1-axis], b[1-axis]])
                along = sorted((v for v in seam[side] if lo+1e-5 < v < hi-1e-5),
                               reverse=a[1-axis] > b[1-axis])
                result.extend((fixed, v) if axis == 0 else (v, fixed) for v in along)
        return result

    for local, triangle, polygon in patch:
        dense = Polygon(densify(polygon.exterior), [densify(r) for r in polygon.interiors])
        for subtriangle in constrained_delaunay_triangles(dense).geoms:
            points = []
            for x, z in list(subtriangle.exterior.coords)[:3]:
                if tuple(seam_side(x, z)):
                    x, z = round(x, 5), round(z, 5)
                y = height(triangle, x, z)
                if local and tuple(seam_side(x, z)):
                    point = Point(x, z).buffer(.00002)
                    candidates = [height(original_seam[i][1], x, z) for i in seam_tree.query(point)
                                  if original_seam[i][0].intersects(point)]
                    if candidates:
                        closest = min(candidates, key=lambda old_y: abs(old_y - y))
                        if abs(closest - y) < .23:
                            y = closest
                points.append((x, y, z))
            if facing(points) < 0:
                points.reverse()
            exterior.append(tuple(points))
    return exterior


def facing(triangle):
    a, b, c = triangle
    return (b[2]-a[2])*(c[0]-a[0]) - (b[0]-a[0])*(c[2]-a[2])


def verify(triangles):
    # Hubs welds equal positions before looking for pairs of shared edges.
    edges = defaultdict(list)
    sampled = {
        (168, 104): (.10, .4), (168, 80): (1.30, 1.65), (168, 64): (1.24, 1.5),
        (168, 56): (1.23, 1.48), (168, 46): (1.72, 2.02), (168, 42): (.50, .78),
        (160, -43): (.50, .78), (160, -46): (.92, 1.37), (160, -47): (1.13, 1.38),
        (160, -49): (1.70, 2.02), (160, -53): (1.78, 2.02),
        (130, -73): (1.56, 1.80), (105, -55): (1.54, 1.82),
        (205, -72): (1.55, 1.82), (206, -44): (1.78, 2.02),
        (184, -56): (1.78, 2.02),
    }
    hits = defaultdict(set)
    for i, triangle in enumerate(triangles):
        for key, (low, high) in sampled.items():
            x, z = key
            if (min(v[0] for v in triangle) <= x <= max(v[0] for v in triangle)
                and min(v[2] for v in triangle) <= z <= max(v[2] for v in triangle)
                and low <= height(triangle, x, z) <= high
                and planar(triangle).covers(Point(x, z))):
                hits[key].add(i)

        if facing(triangle) <= 0:
            continue
        keys = [tuple(round(value, 4) for value in vertex) for vertex in triangle]
        for a, b in zip(keys, keys[1:] + keys[:1]):
            edges[tuple(sorted((a, b)))].append(i)

    adj = defaultdict(list)
    for incident in edges.values():
        if len(incident) == 2:
            a, b = incident
            adj[a].append(b)
            adj[b].append(a)
    start = hits[(168, 104)]
    visited = set(start)
    queue = deque(start)
    while queue:
        for neighbor in adj[queue.popleft()]:
            if neighbor not in visited:
                queue.append(neighbor)
                visited.add(neighbor)
    missing = [point for point in sampled if not hits[point] & visited]
    if missing:
        raise ValueError(f"Faltou acesso desde a rua: {[(point, len(hits[point])) for point in missing]}")
    print(f"Rua, terreno elevado, escada e piso da galeria conectados ({len(visited)} faces).")


def main():
    with SOURCE.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != SOURCE_SHA256:
            raise ValueError("A correção requer o GLB publicado sem os suportes do Festival.")
    doc, blob = GLB["load_glb"](SOURCE)
    nav_index = next(i for i, node in enumerate(doc["nodes"]) if node["name"] == "navMesh_V15")
    nav = doc["meshes"][doc["nodes"][nav_index]["mesh"]]["primitives"][0]
    _, old = next(mesh_triangles(doc, blob, nav_index, (0,)))
    triangles = weld(old, rebuild_local(doc, blob))
    vertices, indices, by_vertex = [], [], {}
    for triangle in triangles:
        face = []
        for vertex in triangle:
            key = tuple(round(value, 5) for value in vertex)
            if key not in by_vertex:
                by_vertex[key] = len(vertices)
                vertices.append(vertex)
            face.append(by_vertex[key])
        if len(set(face)) == 3 and abs(facing([vertices[index] for index in face])) > 1e-8:
            indices.extend(face)
    verify([tuple(vertices[i] for i in face) for face in zip(*[iter(indices)] * 3, strict=True)])

    positions_view = GLB["add_view"](doc, blob, GLB["pack_f32"](vertices), 34962)
    indices_view = GLB["add_view"](doc, blob, GLB["pack_u32"](indices), 34963)
    nav["attributes"]["POSITION"] = GLB["add_acc"](
        doc, positions_view, len(vertices), 5126, "VEC3",
        [min(axis) for axis in zip(*vertices)], [max(axis) for axis in zip(*vertices)],
    )
    nav["indices"] = GLB["add_acc"](doc, indices_view, len(indices), 5125, "SCALAR")
    staged = OUTPUT.with_suffix(".tmp")
    try:
        GLB["save_glb"](staged, doc, blob)
        staged.replace(OUTPUT)
    finally:
        staged.unlink(missing_ok=True)
    print(OUTPUT)


if __name__ == "__main__":
    main()


