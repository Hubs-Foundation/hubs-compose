"""Gera o candidato viário da Cidade X e embute o mapa em coordenadas do Hubs."""

import argparse
import hashlib
import json
from pathlib import Path
from runpy import run_path

from shapely import constrained_delaunay_triangles, difference, get_parts, union_all
from shapely.geometry import LineString, Polygon, box

helpers = run_path(str(Path(__file__).with_name('restaurar-xepa-gallery.py')))
export = run_path(str(Path(__file__).with_name('reformar-passarela-festival.py')))
GRID = .00001
BASE = {'pista': 'V12_pista', 'passeio': 'V12_passeio', 'terreno': 'V12_terreno'}
PASSEIO = 'V5_Passeio_cultural_principal'
OBJECTOS_FOUNDATION = 'V5_Fundacao_Objectos'
FESTIVAL_CORRIDOR = 'V5_Corredor_lateral_festival'
ACCESS = {
    'V10_Rampa_chegada_Objectos': (-112, -104, 79.6, .915),
    'V7_Rampa_central_unica': (-4, 4, 77.4, .6576),
    'V5_Chegada_FESTIVAL': (367, 375, 83, .15),
}
# The old Rainha arrival pulled the sidewalk into the lot. The node is removed and not rebuilt.
RETIRED = ('V5_Chegada_PRACA TROPICAL',)
# Legacy sidewalk south of the avenue, in front of the Rainha da Paz block.
RAINHA_FRONT = box(78, 55, 252, 94)
# The old raised arrival stays in the navmesh. Flatten it onto the straight sidewalk.
RAINHA_DOOR = (164, 172, 94, 102)
# Centered doors: Rainha court, NFTFY and OmniCloud, each meeting the public sidewalk.
BUILDING_LINKS = (
    ('Acesso Rainha', (164, 172, 70, 94)),
    ('Acesso NFTFY', (-4, 4, 110, 137)),
    ('Acesso Omni', (340, 348, 110, 127.6)),
)
CROSSINGS = [-139, -50, 68, 257, 495]
ROAD = box(-155, 98, 506, 106)
WEST_STREET = LineString([(-49.5, 104), (-40.0, 232)])
EAST_STREET = LineString([(70, 89), (63, 105), (60, 112), (60, 118)])
NEW_STREETS = (
    LineString([(-61, 102), (-61, -82)]),
    LineString([(268, 102), (268, -141)]),
    # Same 8 m axis, continuing north from the crossing to the existing street end.
    LineString([(268, 110), (268, 180)]),
)
WEST_APPROACH = Polygon([(-181, 96), (-171, 96), (-155, 98), (-154, 98),
                        (-154, 106), (-155, 106), (-171, 104), (-181, 104)])
JUNCTION_WINDOWS = (
    box(-177, 92, -142, 112),
    box(46, 85, 83, 119),
    box(-73, 226, -30, 244),
    box(243, 90, 286, 118),
    box(480, 88, 515, 119),
)
LOCAL_LIMIT = union_all([
    box(-155, 94, 506, 110),
    box(-155, 106, -30, 124),
    box(-72, 124, -29, 228),
    box(47, 94, 81, 118),
    box(46, 86, 66, 94),
    box(-180, 93, -155, 110),
    *(axis.buffer(7, cap_style="flat") for axis in NEW_STREETS),
], grid_size=GRID)
STREET_WIDTH = 8
PLAZAS = {
    'V4_P1_Praca das Galerias': box(-43, 110, -25, 126),
    'V4_P2_Praca do Festival': box(466, 76, 479, 94),
    'V4_P3_Largo de Chegada': box(-110, 282, -89, 298),
    # Crossing square on the avenue axis (z 98–106) and the street axis (x 264–272).
    'Praça Rainha Omni': box(250, 84, 286, 120),
}
# Asphalt left beside the crossing: the Rainha frontage tongue and the flared north road.
DEAD_ROAD = union_all([
    box(78, 70, 264, 94),
    # The join fillet had covered the last metres of sidewalk west of the square.
    box(180, 94, 250, 98),
    box(230, 110, 264, 182),
    box(272, 110, 310, 182),
], grid_size=GRID)
PLAZA_PLANTS = ((254, 88), (282, 88), (254, 116), (282, 116))
# Open gutters beside the Rainha court. Each pair is the outer bank and the court bank.
NAV_STITCHES = (
    (163.2, 164.15, 164.35, 165.05, 69.5, 96.5),
    (171.15, 171.8, 172.15, 173.2, 69.5, 96.5),
)
# Match the existing branches at the strip boundary before tapering into the avenue.
BRANCHES = (
    Polygon([(492, 106), (504, 106), (504, 110), (494, 110)]),
    Polygon([(484, 94), (501, 94), (503, 98), (487, 98)]),
)
POINTS = [
    {'id': 'XY 01', 'name': 'Objectos do Olhar', 'x': -108, 'z': 94},
    {'id': 'XY 02', 'name': 'Xepa Gallery', 'x': 0, 'z': 94},
    {'id': 'XY 03', 'name': 'Praça Tropical', 'x': 168, 'z': 94},
    {'id': 'XY 04', 'name': 'Festival', 'x': 371, 'z': 94},
    {'id': 'XY 05', 'name': 'OmniCloud', 'x': 344, 'z': 134},
]
SOURCE_SHA = '206bcce99e5894020f7c554b89e67f54c6f65c7e90f2bdb991f81264c86e2ed8'


def subtract(first, second):
    return difference(first, second, grid_size=GRID)


def intersect_area(first, second):
    clipped = first.intersection(second, grid_size=GRID)
    return union_all([part for part in get_parts(clipped) if part.geom_type == 'Polygon'], grid_size=GRID)


def regularize_joins(footprint, radius):
    # Close narrow notches, trim acute spurs, then simplify at a sub-metre scale.
    return (footprint.buffer(radius).buffer(-radius)
            .buffer(-radius).buffer(radius).simplify(.10, preserve_topology=True))


def primitive(scene, name):
    node = scene.names[name]
    mesh, = scene.primitives(node)
    return node, mesh


def base_surface(scene, name):
    node, mesh = primitive(scene, name)
    vertices = [scene.world(p, node) for p in scene.attribute(mesh, 'POSITION', helpers['POSITIONS'])]
    indices = [i for i, in scene.attribute(mesh, 'indices', helpers['INDICES'])]
    faces = [Polygon([(vertices[i][0], vertices[i][2]) for i in indices[j:j+3]])
             for j in range(0, len(indices), 3)]
    return union_all([p for p in faces if p.area > 0], grid_size=GRID), vertices[0][1], mesh['material']


def surface(scene, blob, name, material, footprint, height):
    vertices, normals = [], []
    for part in get_parts(footprint):
        if part.geom_type != 'Polygon' or part.is_empty:
            continue
        for face in get_parts(constrained_delaunay_triangles(part)):
            points = list(face.exterior.coords)[:3]
            if face.exterior.is_ccw:
                points.reverse()
            a, b, c = [(x, height(z), z) for x, z in points]
            u = [b[i] - a[i] for i in range(3)]
            v = [c[i] - a[i] for i in range(3)]
            cross = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
            length = sum(i*i for i in cross) ** .5
            vertices.extend((a, b, c))
            normals.extend([tuple(i / length for i in cross)] * 3)
    if not vertices:
        raise ValueError(f'Superfície vazia: {name}')
    attrs = {key: export['accessor'](scene, blob, values, 'VEC3', 34962)
             for key, values in [('POSITION', vertices), ('NORMAL', normals)]}
    mesh = export['append'](scene, 'meshes', {'name': name, 'primitives': [{'attributes': attrs, 'material': material}]})
    return export['append'](scene, 'nodes', {'name': name, 'mesh': mesh})


def profile(z0, y0, z1, y1):
    return lambda z: y0 + (z - z0) * (y1 - y0) / (z1 - z0)


def rainha_access_height(z):
    # Follows the navmesh already in front of the Rainha door, down to the sidewalk.
    anchors = ((70, 1.87), (72, 1.95), (76, 1.75), (80, 1.53), (84, 1.30), (88, 1.08), (92, 0.69), (94, .10))
    for (z0, y0), (z1, y1) in zip(anchors, anchors[1:]):
        if z <= z1:
            return y0 + (z - z0) * (y1 - y0) / (z1 - z0)
    return anchors[-1][1]


def zebra(along, across0, across1, start, step, count, thickness):
    """Stripes across a street. `along` is 'x' when the street runs east–west."""
    marks = []
    for i in range(count):
        cursor = start + i * step
        if along == 'x':
            marks.append(box(cursor, across0, cursor + thickness, across1))
        else:
            marks.append(box(across0, cursor, across1, cursor + thickness))
    return marks


def copy_node(scene, template, name, x, z):
    source = scene.nodes[scene.names[template]]
    node = {key: source[key] for key in ('mesh', 'scale', 'rotation') if key in source}
    node['name'] = name
    node['translation'] = [x, source['translation'][1], z]
    return node


def stitch_gutter(positions, boundary, outer, inner, z0, z1):
    """Bridge one open gutter with the vertices already on its two banks."""
    banks = {'outer': set(), 'inner': set()}
    for a, b in boundary:
        for index in (a, b):
            x, _, z = positions[index]
            if not z0 <= z <= z1:
                continue
            if outer[0] <= x <= outer[1]:
                banks['outer'].add(index)
            elif inner[0] <= x <= inner[1]:
                banks['inner'].add(index)
    chains = [sorted(bank, key=lambda index: (positions[index][2], positions[index][0])) for bank in banks.values()]
    if min(len(chain) for chain in chains) < 2:
        raise ValueError('A fresta da Rainha não tem as duas margens da navmesh.')
    left, right = chains
    triangles = []
    i = j = 0
    while i < len(left) - 1 or j < len(right) - 1:
        if j >= len(right) - 1 or (i < len(left) - 1 and positions[left[i + 1]][2] <= positions[right[j + 1]][2]):
            corners = (left[i], right[j], left[i + 1])
            i += 1
        else:
            corners = (left[i], right[j], right[j + 1])
            j += 1
        a, b, c = (positions[index] for index in corners)
        area = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
        if abs(area) < .02:
            continue
        triangles.append(corners if area > 0 else (corners[0], corners[2], corners[1]))
    return triangles


def align_access_navigation(scene, blob, walk_y, road_y):
    node, mesh = primitive(scene, 'navMesh_V15')
    if node in scene.parents or any(key in scene.nodes[node] for key in ('translation', 'rotation', 'scale', 'matrix')):
        raise ValueError('A navmesh deve estar em coordenadas da cena.')
    original = scene.attribute(mesh, 'POSITION', helpers['POSITIONS'])
    indices = [i for i, in scene.attribute(mesh, 'indices', helpers['INDICES'])]
    adjusted = []
    rainha_left, rainha_right, rainha_z0, rainha_z1 = BUILDING_LINKS[0][1]
    for x, y, z in original:
        for left, right, start, top in ACCESS.values():
            if not (left - .15 <= x <= right + .15 and start < z < 102 and .26 < y < top + .25):
                continue
            floor = profile(start, top, 94, walk_y)(z) if z < 94 else walk_y if z <= 98 else road_y
            target = floor + .085
            if y > target:
                y = target + (y - target) * .15
            break
        else:
            left, right, start, end = RAINHA_DOOR
            if left - .15 <= x <= right + .15 and start < z < end and y > walk_y + .2:
                floor = walk_y if z <= 98 else road_y
                target = floor + .085
                if y > target:
                    y = target + (y - target) * .15
            elif rainha_left - .15 <= x <= rainha_right + .15 and rainha_z0 < z < rainha_z1:
                floor = rainha_access_height(z) + .02
                if y > floor + .12:
                    y = floor
        adjusted.append((x, y, z))
    edges = {}
    for index in range(0, len(indices), 3):
        corners = indices[index:index + 3]
        for a, b in zip(corners, corners[1:] + corners[:1]):
            edges[tuple(sorted((a, b)))] = edges.get(tuple(sorted((a, b))), 0) + 1
    boundary = [edge for edge, count in edges.items() if count == 1]
    stitched = []
    for outer_lo, outer_hi, inner_lo, inner_hi, z0, z1 in NAV_STITCHES:
        stitched.extend(stitch_gutter(adjusted, boundary, (outer_lo, outer_hi), (inner_lo, inner_hi), z0, z1))
    if len(stitched) < 8:
        raise ValueError('A costura da navmesh não fechou as frestas da Rainha.')
    mesh['attributes']['POSITION'] = export['accessor'](scene, blob, adjusted, 'VEC3', 34962)
    mesh['indices'] = export['accessor'](scene, blob, indices + [index for face in stitched for index in face], 'SCALAR', 34963)


def rebuild(scene, blob):
    doc = scene.document
    roots = doc['scenes'][doc['scene']]['nodes']
    old = [*BASE.values(), PASSEIO, *ACCESS, *RETIRED, *(name for name in PLAZAS if name in scene.names), OBJECTOS_FOUNDATION, FESTIVAL_CORRIDOR,
           'V5_Acesso_Praca', 'V5_Chegada_XEPA GALLERY']
    old += [scene.nodes[i]['name'] for i in roots if scene.nodes[i].get('name', '').startswith(
        ('V5_Travessia_elevada', 'V5_Transicao_travessia', 'V5_Faixa_pedestre', 'V5_Guia_cultural',
         'V10_Guia_chegada', 'V7_Guia_rampa_central', 'V5_Guia_chegada.004', 'V5_Guia_chegada.005',
         'V5_Guia_chegada.006', 'V5_Guia_chegada.007', 'V5_Guia_acesso_inclinado.008',
         'V5_Guia_acesso_inclinado.009'))]
    if len(old) != len(set(old)) or any(scene.names[name] not in roots for name in old):
        raise ValueError('A composição das peças legadas mudou.')
    for name in old:
        roots.remove(scene.names[name])

    stone = primitive(scene, BASE['passeio'])[1]['material']
    asphalt = primitive(scene, BASE['pista'])[1]['material']
    paint = primitive(scene, 'V5_Faixa_pedestre')[1]['material']
    plaza_material = primitive(scene, 'V4_P1_Praca das Galerias')[1]['material']
    road_y, walk_y = .043, .10
    source_road = base_surface(scene, BASE['pista'])[0]
    source_walk = base_surface(scene, BASE['passeio'])[0]
    axes = (WEST_STREET, EAST_STREET, *NEW_STREETS)
    strips = [axis.buffer(STREET_WIDTH / 2, cap_style='flat', join_style='round') for axis in axes]
    raw_road = union_all([ROAD, WEST_APPROACH, *BRANCHES, *strips, subtract(source_road, LOCAL_LIMIT)], grid_size=GRID)
    road_network = regularize_joins(raw_road, 1.5)
    refined_joins = regularize_joins(raw_road, 2.4)
    windows = union_all(JUNCTION_WINDOWS, grid_size=GRID)
    road_network = union_all([subtract(road_network, windows), intersect_area(refined_joins, windows), ROAD],
                             grid_size=GRID)
    road_network = subtract(road_network, PLAZAS['Praça Rainha Omni'])
    road_network = subtract(road_network, DEAD_ROAD)
    # The diagonal street had spread over the Rainha sidewalk and split it from the west walk.
    east_street = EAST_STREET.buffer(STREET_WIDTH / 2, cap_style='flat', join_style='round')
    front_slot = box(46, 94, 83, 98)
    front_gap = intersect_area(subtract(front_slot, east_street), front_slot)
    road_network = subtract(road_network, front_gap)
    # Keep one sidewalk along the whole frontage and turn it onto the side street.
    front_link = union_all([
        front_gap,
        box(83, 94, 261, 98),
        box(261, 88, 264, 98),
    ], grid_size=GRID)
    front_link = front_link.buffer(3.2, join_style='round').buffer(-3.2, join_style='round')
    front_link = intersect_area(subtract(front_link, road_network), box(46, 88, 264, 98))
    # One sidewalk around the block: 8 m street, 4 m along the avenue, 3 m along the side street.
    corner_box = box(36, 74, 92, 126)
    corner_axis = LineString([(70, 74), (70, 89), (63, 105), (60, 112), (60, 126)])
    corner_street = corner_axis.buffer(STREET_WIDTH / 2, cap_style='flat', join_style='round')
    clean_road = union_all([
        box(36, 98, 92, 106),
        intersect_area(corner_street, corner_box),
    ], grid_size=GRID)
    # Quarter-circle curb returns where the side street meets the avenue.
    clean_road = clean_road.buffer(3.4, join_style='round').buffer(-3.4, join_style='round')
    clean_road = union_all([
        intersect_area(clean_road, corner_box),
        box(36, 98, 92, 106),
    ], grid_size=GRID)
    road_network = union_all([subtract(road_network, corner_box), clean_road], grid_size=GRID)
    corner_walk = union_all([
        box(36, 94, 92, 98),
        box(36, 106, 92, 110),
        intersect_area(corner_street.buffer(3, join_style='round'), corner_box),
    ], grid_size=GRID)
    corner_walk = subtract(corner_walk, road_network)
    # Round the outer corner of the sidewalk without eating the 3 m band.
    corner_lots = subtract(corner_box, union_all([road_network, corner_walk], grid_size=GRID))
    rounded_lots = corner_lots.buffer(-3.2, join_style='round').buffer(3.2, join_style='round')
    outer_curve = intersect_area(subtract(corner_lots, rounded_lots), corner_walk.buffer(4))
    corner_walk = intersect_area(subtract(union_all([corner_walk, outer_curve], grid_size=GRID), road_network), corner_box)
    avenue_road = intersect_area(road_network, LOCAL_LIMIT)
    stripes = union_all([box(x + dx - .35, 98.6, x + dx + .35, 105.4)
                         for x in CROSSINGS for dx in (-3.2, -1.6, 0, 1.6, 3.2)], grid_size=GRID)
    stripes = subtract(stripes, PLAZAS['Praça Rainha Omni'])
    crossing_marks = [
        *zebra('x', 98.7, 105.3, 250.8, 1.35, 4, .7),
        *zebra('x', 98.7, 105.3, 280.2, 1.35, 4, .7),
        *zebra('z', 264.7, 271.3, 84.8, 1.35, 4, .7),
        *zebra('z', 264.7, 271.3, 114.6, 1.35, 4, .7),
    ]
    stripes = union_all([stripes, *crossing_marks], grid_size=GRID)
    north = box(-155, 94, 506, 98)
    south = box(-155, 106, 506, 110)
    west_walk = WEST_APPROACH.buffer(3, join_style='round')
    ramps = []
    for x in CROSSINGS:
        for footprint, height in (
            (box(x-4, 96, x+4, 98), profile(96, walk_y, 98, road_y)),
            (box(x-4, 106, x+4, 108), profile(106, road_y, 108, walk_y)),
        ):
            open_area = subtract(subtract(subtract(footprint, road_network), PLAZAS['Praça Rainha Omni']), front_link)
            open_area = subtract(open_area, corner_walk)
            if not open_area.is_empty:
                ramps.append((open_area, height))
    ramp_area = union_all([g for g, _ in ramps], grid_size=GRID)
    branch_walk = [axis.buffer(STREET_WIDTH / 2 + 3, cap_style='flat') for axis in axes]
    walk_envelope = union_all([north, south, west_walk, *branch_walk], grid_size=GRID)
    walk = subtract(intersect_area(walk_envelope, LOCAL_LIMIT), road_network)
    plaza_cut = [subtract(footprint, front_link) if name == 'Praça Rainha Omni' else footprint
                 for name, footprint in PLAZAS.items()]
    walk = subtract(walk, union_all(plaza_cut, grid_size=GRID))
    walk = union_all([walk, front_link, corner_walk], grid_size=GRID)
    walk = subtract(walk, road_network)
    blocks = [
        ('Pista da avenida', subtract(avenue_road, stripes), asphalt, lambda _: road_y),
        ('Faixas de pedestres', stripes, paint, lambda _: road_y),
        ('Passeios laterais', subtract(walk, ramp_area), stone, lambda _: walk_y),
    ]
    for i, (footprint, height) in enumerate(ramps, 1):
        blocks.append((f'Rebaixo {i}', footprint, stone, height))
    for name, (left, right, z, y) in ACCESS.items():
        blocks.append((name, box(left, z, right, 94), stone, profile(z, y, 94, walk_y)))
    for name, (left, right, z0, z1) in BUILDING_LINKS:
        if name != 'Acesso Rainha':
            blocks.append((name, box(left, z0, right, z1), stone, lambda _z: walk_y))
            continue
        anchors = ((70, 1.87), (72, 1.95), (76, 1.75), (80, 1.53), (84, 1.30), (88, 1.08), (92, 0.69), (94, .10))
        for index, ((za, ya), (zb, yb)) in enumerate(zip(anchors, anchors[1:]), 1):
            blocks.append((f'{name} {index}', box(left, za, right, zb), stone, profile(za, ya, zb, yb)))
    for name, footprint in PLAZAS.items():
        if name == 'Praça Rainha Omni':
            footprint = subtract(subtract(footprint, stripes), front_link)
        blocks.append((name, footprint, plaza_material, lambda _: walk_y))

    overlay = union_all([footprint for _, footprint, _, _ in blocks], grid_size=GRID)
    overlaps = [(name, other_name, round(g.buffer(-.0002).intersection(other).area, 3))
                for i, (name, g, _, _) in enumerate(blocks)
                for other_name, other, _, _ in blocks[:i]
                if g.buffer(-.0002).intersection(other).area > GRID]
    if overlaps:
        raise ValueError(f'Peças da avenida, praças ou acessos se sobrepõem: {overlaps[:8]}')
    for name, footprint, material, height in blocks:
        roots.append(surface(scene, blob, f'Via Xepa | {name}', material, footprint, height))

    covered = overlay
    layers = {}
    for layer, node_name in BASE.items():
        footprint, height, material = base_surface(scene, node_name)
        if layer == 'pista':
            footprint = road_network
        elif layer == 'passeio':
            footprint = subtract(regularize_joins(source_walk, .70), LOCAL_LIMIT)
            footprint = subtract(footprint, RAINHA_FRONT)
            footprint = subtract(footprint, DEAD_ROAD)
            footprint = subtract(footprint, corner_box)
        footprint = subtract(footprint, covered)
        roots.append(surface(scene, blob, node_name, material, footprint, lambda _: height))
        layers[layer] = footprint
        covered = union_all([covered, footprint], grid_size=GRID)
    reclaimed = subtract(union_all([LOCAL_LIMIT, source_road, source_walk], grid_size=GRID), covered)
    if not reclaimed.is_empty:
        material = primitive(scene, BASE['terreno'])[1]['material']
        roots.append(surface(scene, blob, 'Via Xepa | Terreno recomposto', material, reclaimed, lambda _: -.13))
        layers['terreno'] = union_all([layers['terreno'], reclaimed], grid_size=GRID)
    layers['pista'] = union_all([layers['pista'], avenue_road], grid_size=GRID)
    layers['passeio'] = union_all([layers['passeio'], subtract(overlay, avenue_road)], grid_size=GRID)

    # Open the ramp slot in the former podium so its top cannot cover the entrance.
    foundation = subtract(box(-155, -54, -61, 90), box(-112, 79.6, -104, 90))
    foundation = subtract(foundation, NEW_STREETS[0].buffer(7, cap_style='flat'))
    foundation_material = primitive(scene, OBJECTOS_FOUNDATION)[1]['material']
    roots.append(surface(scene, blob, OBJECTOS_FOUNDATION, foundation_material, foundation, lambda _: .7))
    foundation_edges = [
        ([(x, .7, z), (u, .7, v), (u, -.7, v), (x, -.7, z)], export['uv_rect']())
        for (x, z), (u, v) in zip(foundation.exterior.coords, list(foundation.exterior.coords)[1:])
    ]
    export['mesh'](scene, blob, 'Objectos | Laterais da fundação', foundation_material, foundation_edges)

    # The low Festival podium is divided around the new street and both sidewalks.
    corridor, _, corridor_material = base_surface(scene, FESTIVAL_CORRIDOR)
    occupied = union_all([road_network, NEW_STREETS[1].buffer(7, cap_style='flat')], grid_size=GRID)
    corridor = subtract(corridor, occupied)
    roots.append(surface(scene, blob, FESTIVAL_CORRIDOR, corridor_material, corridor, lambda _: .12))

    # Close the curbs and exposed edges of plazas and access ramps.
    edges = []
    for name, footprint, material, height in blocks:
        if material in (asphalt, paint):
            continue
        boundaries = [(avenue_road.boundary, road_y)]
        if any(footprint.equals(plaza) for plaza in PLAZAS.values()) or footprint.bounds[1] < 94:
            boundaries.append((overlay.boundary, -.13))
        if name.startswith('Acesso'):
            for (x, z), (u, v) in zip(footprint.exterior.coords, list(footprint.exterior.coords)[1:]):
                if abs(z - v) < .01 and z not in (70, 127.6, 137):
                    continue
                edges.append(([(x, height(z), z), (u, height(v), v), (u, -.13, v), (x, -.13, z)],
                              export['uv_rect']()))
        for boundary, bottom in boundaries:
            for edge in get_parts(footprint.boundary.intersection(boundary)):
                if edge.geom_type != 'LineString':
                    continue
                for (x, z), (u, v) in zip(edge.coords, list(edge.coords)[1:]):
                    if max(height(z), height(v)) - bottom > GRID:
                        edges.append(([(x, height(z), z), (u, height(v), v), (u, bottom, v), (x, bottom, z)],
                                      export['uv_rect']()))
    export['mesh'](scene, blob, 'Via Xepa | Meios-fios', stone, edges)
    for index, (x, z) in enumerate(PLAZA_PLANTS, 1):
        for kind, template in (
            ('arvore', 'V5_Arvore_copa.002'),
            ('canteiro', 'V5_Canteiro_modular.002'),
            ('terra', 'V5_Terra_canteiro.002'),
        ):
            roots.append(export['append'](scene, 'nodes', copy_node(
                scene, template, f'V5_Praca_{kind}.{index:03d}', x, z)))
    align_access_navigation(scene, blob, walk_y, road_y)
    return layers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve() or args.output.suffix.lower() != '.glb':
        parser.error('A saída deve ser um GLB distinto da fonte.')
    with args.source.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != SOURCE_SHA:
            parser.error('A fonte deve ser a revisão MacQUPS de Objectos do Olhar.')

    scene = helpers['Scene'](args.source)
    blob = bytearray(scene.binary)
    layers = rebuild(scene, blob)
    build_map = run_path(str(Path(__file__).with_name('xepa-cartografia.py')))['build_map']
    city_map = build_map(scene, layers, POINTS)
    roots = scene.document['scenes'][scene.document['scene']]['nodes']
    roots.append(export['append'](scene, 'nodes', {'name': 'Xepa | Cadastro urbano', 'extras': {'xepa_city_map': city_map}}))
    scene.document['buffers'][0]['byteLength'] = len(blob)
    helpers['write_glb'](args.output, scene.document, blob)
    args.output.with_suffix('.mapa.json').write_text(json.dumps(city_map, ensure_ascii=False), encoding='utf-8')
    print(f'Candidato exportado com {len(city_map["lots"])} terrenos e {len(POINTS)} pontos.')


if __name__ == '__main__':
    main()
