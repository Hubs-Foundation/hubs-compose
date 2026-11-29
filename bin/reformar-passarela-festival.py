"""Reconstrói a passarela do Festival sobre o GLB atual da cidade."""

import argparse
from pathlib import Path
from runpy import run_path

helpers = run_path(str(Path(__file__).with_name('corrigir-glitches-xepa-gallery.py')))
Scene = helpers['Scene']
HUBS = 'MOZ_hubs_components'
RUNWAY_END_Z = -102
FESTIVAL_PANEL_APPROACH_Z = -117
from refazer_rampa_plane001_tron import make_profile_deck, pack_u32


def accessor(scene, blob, values, kind, target):
    pack = pack_u32 if kind == 'SCALAR' else helpers['pack_f32']
    view = helpers['add_buffer_view'](scene.document, blob, pack(values), target=target)
    low, high = helpers['bounds'](values) if kind == 'VEC3' and target == 34962 else (None, None)
    return helpers['add_accessor'](scene.document, view, len(values), 5125 if kind == 'SCALAR' else 5126,
                                   kind, low, high)


def append(scene, section, value):
    values = scene.document[section]
    values.append(value)
    return len(values) - 1


def texture(scene, blob, name, data, mime):
    view = helpers['add_buffer_view'](scene.document, blob, data)
    source = append(scene, 'images', {'name': name, 'bufferView': view, 'mimeType': mime})
    return append(scene, 'textures', {'source': source})


def material(scene, name, color, tex=None):
    pbr = {'baseColorFactor': color, 'metallicFactor': 0, 'roughnessFactor': 1}
    if tex is not None:
        pbr['baseColorTexture'] = {'index': tex}
    return append(scene, 'materials', {'name': name, 'pbrMetallicRoughness': pbr, 'doubleSided': True,
                                       'extensions': {'KHR_materials_unlit': {}}})


def mesh(scene, blob, name, mat, faces, components=None):
    positions, uvs, indices = [], [], []
    for coords, uv in faces:
        first = len(positions)
        positions.extend(coords)
        uvs.extend(uv)
        indices.extend(first+i for i in (0, 1, 2, 0, 2, 3))
    geometry = {
        'attributes': {
            'POSITION': accessor(scene, blob, positions, 'VEC3', 34962),
            'TEXCOORD_0': accessor(scene, blob, uvs, 'VEC2', 34962),
        },
        'indices': accessor(scene, blob, indices, 'SCALAR', 34963),
        'material': mat,
    }
    m = append(scene, 'meshes', {'name': name, 'primitives': [geometry]})
    node = {'name': name, 'mesh': m}
    if components:
        node['extensions'] = {HUBS: components}
    index = append(scene, 'nodes', node)
    scene.document['scenes'][scene.document['scene']]['nodes'].append(index)


def uv_rect(left=0, top=0, right=1, bottom=1):
    return [(left, bottom), (right, bottom), (right, top), (left, top)]


def horizontal(x0, x1, y, z0, z1, uv=None):
    return ([(x0,y,z1), (x1,y,z1), (x1,y,z0), (x0,y,z0)], uv or uv_rect())


def box(x0, x1, y0, y1, z0, z1):
    return [horizontal(x0, x1, y, z0, z1) for y in (y0, y1)] + [
        ([(x0,y0,z), (x1,y0,z), (x1,y1,z), (x0,y1,z)], uv_rect()) for z in (z0, z1)
    ] + [
        ([(x,y0,z0), (x,y0,z1), (x,y1,z1), (x,y1,z0)], uv_rect()) for x in (x0, x1)
    ]


def sprint(multiplier, ease_out, height_pad, ease_in=4):
    return {'speed-lane': {'direction': {'x': 0, 'y': 0, 'z': -1}, 'speed': 0,
                           'sprintMultiplier': multiplier, 'sprintEaseOut': ease_out,
                           'sprintEaseIn': ease_in, 'sprintBidirectional': True,
                           'heightPad': height_pad}}


def rebuild_platform(scene, blob, atlas):
    doc = scene.document
    roots = doc['scenes'][doc['scene']]['nodes']
    obsolete = {'ORIG__Plane.001', 'ORIG__Plane.004', 'ORIG__Plane.007', 'ORIG__Plane.009',
                'ORIG__Plane.013', 'ORIG__Plane.016', 'V5_FestPlat_deck', 'V5_FestPlat_bridge',
                'V5_FestMain_lane_up', 'V5_FestMain_lane_down', 'V5_FestJoin_apron',
                'ORIG__Plane.019', 'ORIG__Plane.020', 'ORIG__Plane.023', 'ORIG__Plane.024',
                'ORIG__Circle', 'ORIG__Circle.004', *(f'ORIG__Circle.{n:03d}' for n in range(19, 24))}
    removed = []
    for index in roots[:]:
        node = scene.nodes[index]
        name = node['name']
        if name in obsolete or name.startswith(('V5_FestJoin_lane_', 'V5_FestC_', 'V5_FestCircuit_')):
            roots.remove(index)
            removed.append(name)

    join_z, deck_height = 20.8, 25.10
    ramp_index = scene.names['V5_FestMain_Tron_deck']
    deck = scene.nodes[ramp_index]
    ramp, = scene.primitives(ramp_index)
    left, right = (bound[0] for bound in scene.placement(ramp_index, ramp))
    tops = {}
    for _, y, z in scene.attribute(ramp, 'POSITION', helpers['POSITIONS']):
        tops[z] = max(y, tops.get(z, y))
    profile = [(z, tops[z]) for z in sorted(tops, reverse=True) if z > join_z]
    profile.append((join_z, deck_height))
    deck['mesh'] = make_profile_deck(doc, blob, deck['name'], left, right, profile, .14,
                                     ramp['material'], 5, 11)
    deck['extensions'][HUBS].update(sprint(3.3, 14, 4.2, ease_in=10))
    graphite = material(scene, 'Grafite da passarela', [.045, .055, .075, 1])
    mesh(scene, blob, 'Festival | Plataforma da passarela', graphite,
         box(291.6, 450, 24.37, deck_height, -126.5, join_z))
    hex_image, = [i for i, item in enumerate(doc['images']) if item.get('name') == 'Floor_neon_1']
    hex_texture = append(scene, 'textures', {'source': hex_image})
    hexes = material(scene, 'Hexágonos magenta originais', [1, .22, .72, 1], hex_texture)
    ribbon = [(365, 376.6, y + .035, z) for z, y in profile]

    def uv_z(z):
        return (z - RUNWAY_END_Z) * .0246

    ramp_hexes = [
        ([(left, y, z), (right, y, z), (next_right, next_y, next_z), (next_left, next_y, next_z)],
         uv_rect(0, uv_z(next_z), .29, uv_z(z)))
        for (left, right, y, z), (next_left, next_right, next_y, next_z)
        in zip(ribbon, ribbon[1:])
    ]
    mesh(scene, blob, 'Festival | Hexágonos da rampa', hexes, ramp_hexes)
    mesh(scene, blob, 'Festival | Pista de hexágonos', hexes,
         [horizontal(365, 376.6, deck_height + .035, RUNWAY_END_Z, join_z, uv_rect(0, 0, .29, uv_z(join_z)))],
         {**sprint(1.25, 8, .9), 'uv-scroll': {'speed': {'x': 0, 'y': .09}, 'increment': {'x': 0, 'y': 0}}})

    cyan = material(scene, 'Ciano da passarela', [.018, .83, .88, 1])
    pink = material(scene, 'Magenta da passarela', [.94, .025, .48, 1])
    for x, mat in [(364.65, cyan), (376.95, pink)]:
        guides = [horizontal(x-.045, x+.045, 25.15, RUNWAY_END_Z, 11)]
        for z in (4, -14, -32, -50):
            guides.extend(box(x-.06, x+.06, 25.1, 29.7, z-.11, z+.11))
        mesh(scene, blob, f'Festival | Adornos {doc["materials"][mat]["name"]}', mat, guides)

    atlas_texture = texture(scene, blob, 'Croquis 01–13 de Cianorte', atlas.read_bytes(), 'image/jpeg')
    croquis = material(scene, 'Croquis de Cianorte', [1, 1, 1, 1], atlas_texture)
    panels = []
    borders = []
    for i in range(13):
        side = i % 2
        x = 358.5 if side == 0 else 383
        z = 6 - (i // 2) * 9.5 - side * 2.4
        direction = -1 if side == 0 else 1
        xpx, ypx = (i % 4)*512+88, (i//4)*512+16
        uv = uv_rect(xpx/2048, ypx/2048, (xpx+336)/2048, (ypx+480)/2048)
        panels.append(([(x,25.75,z-1.65*direction), (x,25.75,z+1.65*direction),
                        (x,30.45,z+1.65*direction), (x,30.45,z-1.65*direction)], uv))
        borders.extend(box(x-.12, x+.12, 25.1, 25.68, z-1.74, z+1.74))
        for dz in (-1.45, 1.45):
            borders.extend(box(x-.07, x+.07, 25.68, 25.82, z+dz-.045, z+dz+.045))
    sign = ([(383, .65, 88.8), (389.2, .65, 88.8), (389.2, 4.1, 88.8), (383, 4.1, 88.8)],
            uv_rect(512/2048, 1550/2048, 1018/2048, 1910/2048))
    mesh(scene, blob, 'Festival | Croquis e sinalização Shift', croquis, [*panels, sign])
    mesh(scene, blob, 'Festival | Bases dos painéis', graphite, borders)
    return removed


def connect_navigation(scene, blob):
    node = scene.names['navMesh_V15']
    primitive, = scene.primitives(node)
    positions = scene.attribute(primitive, 'POSITION', helpers['POSITIONS'])
    indices = [value for (value,) in scene.attribute(primitive, 'indices', helpers['INDICES'])]
    edge = {}
    kept = []
    removed_caps = 0
    for offset in range(0, len(indices), 3):
        triangle = indices[offset:offset+3]
        points = [positions[index] for index in triangle]
        # A cobertura antiga do patamar termina em uma borda morta sobre a rampa.
        # A faixa central usa a malha contínua da rampa, com as ligações laterais preservadas.
        if (
            all(358 < x < 384 and 25.06 < y < 25.12 and 7.27 < z < 21.50 for x,y,z in points)
            and any(abs(y-25.10) < .001 and abs(z-21.484) < .002 for _,y,z in points)
        ):
            removed_caps += 1
            continue
        kept.extend(triangle)
        for a, b, c in (triangle, triangle[1:]+triangle[:1], triangle[2:]+triangle[:2]):
            p, q, other = positions[a], positions[b], positions[c]
            if not all(353 < x < 389 and abs(y-25.07) < .001 and abs(z-11) < .001 for x,y,z in (p,q)):
                continue
            if abs(other[1]-25.07) < .001 and 12 < other[2] < 13:
                edge[tuple(sorted((p[0], q[0])))] = (a,b) if p[0] < q[0] else (b,a)
    links = [edge[x] for x in sorted(edge)]
    if not removed_caps or len(links) != 13 or any(positions[a[1]] != positions[b[0]] for a,b in zip(links,links[1:])):
        raise ValueError('A borda navegável do patamar diverge da cena de origem.')
    ends = {}
    for a,b in links:
        for existing in (a,b):
            p = positions[existing]
            if p not in ends:
                ends[p] = len(positions)
                positions.append((p[0], 25.10, FESTIVAL_PANEL_APPROACH_Z))
        c,d = ends[positions[a]], ends[positions[b]]
        kept.extend([a,b,d,a,d,c])
    primitive['attributes']['POSITION'] = accessor(scene, blob, positions, 'VEC3', 34962)
    primitive['indices'] = accessor(scene, blob, kept, 'SCALAR', 34963)
    return len(links)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('source', 'atlas', 'output'):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if len({p.resolve() for p in (args.source,args.atlas,args.output)}) != 3:
        parser.error('Use caminhos distintos.')
    scene = Scene(args.source)
    blob = bytearray(scene.binary)
    removed = rebuild_platform(scene, blob, args.atlas)
    welded = connect_navigation(scene, blob)
    blob.extend(b'\0' * (-len(blob) % 4))
    scene.document['buffers'][0]['byteLength'] = len(blob)
    helpers['write_glb'](args.output, scene.document, blob)
    print(f'{len(removed)} elementos substituídos. Navegação ligada em {welded} arestas. 13 croquis no atlas.')


if __name__ == '__main__':
    main()

