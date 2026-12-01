"""Extrai a planta da Cidade X no plano horizontal X/Z do Hubs."""

import re

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union


RESERVE_NAME = re.compile(r"V4_Reserva_(R\d{2})(?:\.\d+)?$")
POSITIONS = {("VEC3", 5126): "<fff"}
INDICES = {("SCALAR", 5121): "<B", ("SCALAR", 5123): "<H", ("SCALAR", 5125): "<I"}
LAYER_NAMES = ("pista", "passeio", "terreno")


def polygons(geometry):
    if geometry.is_empty:
        return
    if geometry.geom_type == "Polygon":
        yield geometry
    elif hasattr(geometry, "geoms"):
        for part in geometry.geoms:
            yield from polygons(part)


def polygon_rings(polygon):
    return [[[x, z] for x, z in list(ring.coords)[:-1]]
            for ring in (polygon.exterior, *polygon.interiors)]


def reserve_polygon(scene, index):
    triangles = []
    for primitive in scene.primitives(index):
        if primitive.get("mode", 4) != 4:
            raise ValueError(f"Primitiva de reserva incompatível no nó {index}")
        positions = scene.attribute(primitive, "POSITION", POSITIONS)
        xz = [(x, z) for x, _, z in (scene.world(point, index) for point in positions)]
        if "indices" in primitive:
            vertices = [value for (value,) in scene.attribute(primitive, "indices", INDICES)]
        else:
            vertices = list(range(len(positions)))
        for first in range(0, len(vertices), 3):
            triangle = Polygon([xz[vertex] for vertex in vertices[first:first + 3]])
            if triangle.area:
                triangles.append(triangle)
    polygon = unary_union(triangles)
    if polygon.geom_type != "Polygon" or polygon.is_empty or not polygon.is_valid:
        raise ValueError(f"Contorno de reserva inválido no nó {index}")
    return polygon


def build_map(scene, layers, points):
    lots = {}
    for index, node in enumerate(scene.nodes):
        match = RESERVE_NAME.fullmatch(node.get("name", ""))
        if not match:
            continue
        lot_id = match[1]
        if lot_id in lots:
            raise ValueError(f"Reserva repetida: {lot_id}")
        polygon = reserve_polygon(scene, index)
        if any(polygon.intersection(other).area > 0 for other in lots.values()):
            raise ValueError(f"Reserva sobreposta: {lot_id}")
        lots[lot_id] = polygon
    if not lots:
        raise ValueError("A cena não contém as reservas V4 da Cidade X")

    serialized_layers = {}
    shapes = list(lots.values())
    for name in LAYER_NAMES:
        parts = list(polygons(layers[name]))
        if not parts or any(not part.is_valid for part in parts):
            raise ValueError(f"Camada cartográfica inválida: {name}")
        serialized_layers[name] = [polygon_rings(part) for part in parts]
        shapes.extend(parts)

    points = list(points)
    known_ids = set(lots)
    for point in points:
        if point["id"] in known_ids:
            raise ValueError(f"Identificador cartográfico repetido: {point['id']}")
        known_ids.add(point["id"])
        shapes.append(Point(point["x"], point["z"]))

    min_x = min(shape.bounds[0] for shape in shapes)
    min_z = min(shape.bounds[1] for shape in shapes)
    max_x = max(shape.bounds[2] for shape in shapes)
    max_z = max(shape.bounds[3] for shape in shapes)
    return {
        "version": 1,
        "bounds": [min_x, min_z, max_x - min_x, max_z - min_z],
        "layers": serialized_layers,
        "lots": [
            {"id": lot_id, "name": f"Reserva {lot_id}", "polygon": polygon_rings(polygon),
             "owner": None, "contents": []}
            for lot_id, polygon in sorted(lots.items())
        ],
        "points": points,
    }
