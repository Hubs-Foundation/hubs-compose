"""Valida a exportação viária e a cobertura navegável dos trajetos do piloto."""
import argparse
import json
from collections import defaultdict
from pathlib import Path
from runpy import run_path

from shapely import LineString, Point, Polygon, STRtree, box, get_parts, union_all

via = run_path(str(Path(__file__).with_name('reprojetar-via-xepa.py')))
helpers = via['helpers']


def triangles(scene, node):
    for primitive in scene.primitives(node):
        vertices = [scene.world(v, node) for v in scene.attribute(primitive, 'POSITION', helpers['POSITIONS'])]
        indices = ([i for i, in scene.attribute(primitive, 'indices', helpers['INDICES'])]
                   if 'indices' in primitive else range(len(vertices)))
        for k in range(0, len(indices), 3):
            yield tuple(vertices[i] for i in indices[k:k+3])


def projected(face):
    return Polygon([(x, z) for x, _, z in face])


def vertical_hit(face, polygon, point):
    (a, b, c) = face
    wa = Polygon([point, (b[0], b[2]), (c[0], c[2])]).area / polygon.area
    wb = Polygon([point, (c[0], c[2]), (a[0], a[2])]).area / polygon.area
    return a[1] * wa + b[1] * wb + c[1] * (1 - wa - wb)


def navigation(scene):
    faces = []
    polygons = []
    for face in triangles(scene, scene.names['navMesh_V15']):
        domain = projected(face)
        if domain.area and all(-.5 < y < 2.5 for _, y, _ in face):
            faces.append(face)
            polygons.append(domain)
    components = list(range(len(faces)))
    edges = {}

    def root(i):
        while i != components[i]:
            components[i] = components[components[i]]
            i = components[i]
        return i

    for i, face in enumerate(faces):
        keys = [tuple(round(value, 4) for value in v) for v in face]
        for a, b in zip(keys, keys[1:] + keys[:1]):
            edge = tuple(sorted((a, b)))
            previous = edges.setdefault(edge, i)
            components[root(i)] = root(previous)
    return faces, polygons, STRtree(polygons), [root(i) for i in range(len(faces))]


def surface(scene):
    roots = scene.document['scenes'][scene.document['scene']]['nodes']
    by_layer = defaultdict(list)
    visual_faces = []
    visual_polygons = []
    for node in roots:
        name = scene.nodes[node].get('name', '')
        if name in via['BASE'].values() or name.startswith('Via Xepa | '):
            for face in triangles(scene, node):
                polygon = projected(face)
                if polygon.area > 1e-8:
                    by_layer[name].append(polygon)
                    visual_faces.append(face)
                    visual_polygons.append(polygon)
    footprints = []
    for name, polygons in by_layer.items():
        footprint = union_all(polygons)
        assert abs(sum(p.area for p in polygons) - footprint.area) < .004, name
        assert all(footprint.buffer(-.0002).intersection(other).area < 1e-6 for other in footprints), name
        footprints.append(footprint)
    if 'Via Xepa | Pista da avenida' in by_layer:
        roots_names = {scene.nodes[i].get('name', '') for i in roots}
        assert not roots_names.intersection(via['PLAZAS']), 'Praças circulares legadas na cena'
        asphalt_only = union_all(by_layer['Via Xepa | Pista da avenida'])
        paint = union_all(by_layer['Via Xepa | Faixas de pedestres'])
        asphalt = union_all([asphalt_only, paint])
        crossing = via['PLAZAS']['Praça Rainha Omni']
        assert via['ROAD'].difference(asphalt.union(crossing)).area < .001, 'Pista interrompida'
        assert crossing.intersection(asphalt_only).area < .001, 'Praça cobre a pista'
        walk = union_all([g for name, items in by_layer.items()
                          if name.startswith(('Via Xepa | Passeios', 'Via Xepa | Rebaixo')) for g in items])
        for slab in (box(-136, 94, -70, 98), box(-136, 106, -70, 110)):
            assert slab.difference(walk).area < .001, 'Largura irregular na quadra da diagonal'
        for plaza in via['PLAZAS'].values():
            road_under = asphalt_only if plaza.equals(crossing) else asphalt
            assert plaza.intersection(road_under).area == 0, 'Praça invade a pista'
    return len(by_layer), visual_faces, visual_polygons


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('candidate', type=Path)
    args = parser.parse_args()
    source, candidate = [helpers['Scene'](path) for path in (args.source, args.candidate)]
    groups, visual_faces, visual_polygons = surface(candidate)
    visual_tree = STRtree(visual_polygons)
    print(f'{groups} grupos de tampos sem sobreposições além da tolerância de exportação (0,2 mm).')
    original_nav = list(triangles(source, source.names['navMesh_V15']))
    revised_nav = list(triangles(candidate, candidate.names['navMesh_V15']))
    assert len(revised_nav) >= len(original_nav)
    for old, new in zip(original_nav, revised_nav):
        for (x, before, z), (u, after, v) in zip(old, new):
            assert (x, z) == (u, v), 'O traçado da navmesh mudou fora da costura'
            if before != after:
                door_left, door_right, door_start, door_end = via['RAINHA_DOOR']
                rainha_left, rainha_right, rainha_z0, rainha_z1 = via['BUILDING_LINKS'][0][1]
                assert after < before and (any(left - .15 <= x <= right + .15 and start < z < 102
                                               for left, right, start, _ in via['ACCESS'].values())
                                           or door_left - .15 <= x <= door_right + .15 and door_start < z < door_end
                                           or rainha_left - .15 <= x <= rainha_right + .15 and rainha_z0 < z < rainha_z1)
    for face in revised_nav[len(original_nav):]:
        assert all(any(lo <= x <= hi and z0 <= z <= z1 for lo, _, _, hi, z0, z1 in via['NAV_STITCHES'])
                   for x, _, z in face), 'Triângulo novo fora da fresta da Rainha'
    faces, polygons, tree, components = navigation(candidate)
    downtown = Point(-108, 103)
    city_components = {components[i] for i in tree.query(downtown, predicate="covered_by")}
    roots = candidate.document["scenes"][candidate.document["scene"]]["nodes"]
    city_map, = [candidate.nodes[i]["extras"]["xepa_city_map"] for i in roots
                 if "xepa_city_map" in candidate.nodes[i].get("extras", {})]
    assert city_map == json.loads(args.candidate.with_suffix(".mapa.json").read_text(encoding="utf-8"))
    road_network = union_all([Polygon(rings[0], rings[1:]) for rings in city_map['layers']['pista']])
    sidewalk = union_all([Polygon(rings[0], rings[1:]) for rings in city_map['layers']['passeio']])
    joined = road_network.union(via['PLAZAS']['Praça Rainha Omni'])
    assert joined.geom_type == 'Polygon' and joined.is_valid, 'A rede viária contém trechos isolados'
    paved = road_network.union(sidewalk)
    for axis in (via['WEST_STREET'], via['EAST_STREET'], *via['NEW_STREETS']):
        assert paved.buffer(.001).covers(axis), axis.wkt
    front = box(100, 94, 240, 98)
    assert front.difference(sidewalk).area < .05, 'Calçada interrompida na frente da Rainha'
    yard = box(100, 70, 240, 93.5).difference(box(164, 70, 172, 94))
    assert sidewalk.intersection(yard).area < .05, 'Calçada entra no lote da Rainha'
    for door in (LineString([(168, 72), (168, 96)]), LineString([(0, 112), (0, 134)]),
                 LineString([(344, 112), (344, 127)])):
        assert sidewalk.buffer(.05).covers(door), f'Prédio sem ligação à calçada: {door.wkt}'
    street = via['EAST_STREET'].buffer(via['STREET_WIDTH'] / 2 + .05, cap_style='flat')
    band = box(46, 94, 261, 98).difference(street)
    curb = band.difference(sidewalk)
    assert curb.difference(road_network).area < .5, 'A calçada da frente não liga com as laterais'
    turn = LineString([(240, 96), (262.5, 96), (262.5, 70)])
    assert sidewalk.buffer(.05).covers(turn), 'A calçada não vira a esquina da Rainha'
    for side in (box(36, 76, 66, 98), box(72, 76, 92, 98), box(36, 106, 58, 124), box(66, 106, 92, 124)):
        parts = [part for part in get_parts(sidewalk.intersection(side))
                 if part.geom_type == 'Polygon' and part.area > 1]
        assert len(parts) == 1 and parts[0].area > 20, 'Calçada partida no entorno da esquina'
    start, end = via['WEST_STREET'].coords
    dx, dz = end[0] - start[0], end[1] - start[1]
    distance = via['WEST_STREET'].length
    widths = []
    for z in range(114, 228, 5):
        x = start[0] + dx * (z - start[1]) / dz
        offset_x, offset_z = 15 * dz / distance, -15 * dx / distance
        section = LineString([(x-offset_x, z-offset_z), (x+offset_x, z+offset_z)])
        width, = [line.length for line in get_parts(road_network.intersection(section))
                  if line.distance(Point(x, z)) < .001]
        assert abs(width - via['STREET_WIDTH']) < .02, (x, z, width)
        widths.append(width)
    north_widths = []
    for z in range(125, 176, 10):
        section = LineString([(248, z), (288, z)])
        width, = [line.length for line in get_parts(road_network.intersection(section))
                  if line.distance(Point(268, z)) < .001]
        assert abs(width - via['STREET_WIDTH']) < .05, (268, z, width)
        north_widths.append(width)
    print(f'Rede conectada. Rua NFTFY–TOP 100 com {len(widths)} seções de {min(widths):.2f}–{max(widths):.2f} m.')
    print(f'Rua norte da praça com {len(north_widths)} seções de {min(north_widths):.2f}–{max(north_widths):.2f} m.')
    for lot in city_map["lots"]:
        center = Polygon(*lot["polygon"]).centroid
        assert any(components[i] in city_components for i in tree.query(center, predicate="covered_by")), lot["id"]
    print(f"{len(city_map['lots'])} centros de terrenos no componente navegável do passeio cultural.")
    routes = [(x, 95, 109) for x in via['CROSSINGS']]
    routes += [(-108, 81, 104), (0, 79, 104), (168, 72, 104), (0, 111, 134), (344, 111, 127), (371, 84, 104)]
    failures = []
    for x, start, finish in routes:
        common = None
        for step in range(round((finish-start)*10)+1):
            z = start+step/10
            p = Point(x, z)
            visible = [vertical_hit(visual_faces[i], visual_polygons[i], p)
                       for i in visual_tree.query(p, predicate='covered_by')]
            hits = set()
            for i in tree.query(p, predicate='covered_by'):
                y = vertical_hit(faces[i], polygons[i], p)
                if -.35 <= y <= 2.2 and any(abs(y - v) <= .30 for v in visible):
                    hits.add(components[i])
            common = hits if common is None else common & hits
            if not common:
                failures.append((x, start, finish, z))
                print(f'FALHA {x}: {start}–{finish}, interrupção em z={z}')
                break
        else:
            print(f'OK {x}: {start}–{finish}, cobertura contínua no mesmo componente.')
    if failures:
        raise SystemExit(f'{len(failures)} rotas com cobertura interrompida.')


if __name__ == '__main__':
    main()
