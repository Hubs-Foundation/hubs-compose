"""Restaura a escultura e reconstrói o acesso da Gallery em um GLB local."""

import argparse
import math
from copy import deepcopy
from pathlib import Path
from runpy import run_path

base = run_path(str(Path(__file__).with_name('corrigir-glitches-xepa-gallery.py')))
Scene = base['Scene']
Restore = base['helpers']['Restore']
write_glb = base['write_glb']
bounds = base['bounds']
LAYOUTS = {'POSITION': base['POSITIONS'], 'NORMAL': base['POSITIONS'],
           'TEXCOORD_0': base['UVS'], 'TEXCOORD_1': base['UVS']}
HUBS = 'MOZ_hubs_components'


def partition(polygon, axis, edge):
    low, high = [], []
    for a, b in zip(polygon, (*polygon[1:], polygon[0])):
        (low if a[axis] < edge else high).append(a)
        if (a[axis] < edge) != (b[axis] < edge):
            t = (edge - a[axis]) / (b[axis] - a[axis])
            vertex = [x + (y - x) * t for x, y in zip(a, b)]
            vertex[axis] = edge
            normal_length = math.hypot(*vertex[3:6])
            vertex[3:6] = [n / normal_length for n in vertex[3:6]]
            vertex = tuple(vertex)
            low.append(vertex)
            high.append(vertex)
    return low, high


def outside_rectangle(polygon, left, right, near, far):
    x, _, z = zip(*(point[:3] for point in polygon))
    if max(x) <= left or min(x) >= right or max(z) <= near or min(z) >= far:
        return [polygon]
    outside = []
    for axis, edge, interior in ((0, left, 1), (0, right, 0), (2, near, 1), (2, far, 0)):
        if not polygon:
            break
        halves = partition(polygon, axis, edge)
        outside.append(halves[1 - interior])
        polygon = halves[interior]
    return outside


def polygons(scene, primitive):
    keys = list(primitive['attributes'])
    if keys[:2] != ['POSITION', 'NORMAL'] or any(key not in LAYOUTS for key in keys):
        raise ValueError('Atributos de malha inesperados no acesso.')
    arrays = [scene.attribute(primitive, key, LAYOUTS[key]) for key in keys]
    points = [tuple(value for attribute in row for value in attribute) for row in zip(*arrays)]
    indices = [value for (value,) in scene.attribute(primitive, 'indices', base['INDICES'])]
    return [[points[j] for j in indices[i:i + 3]] for i in range(0, len(indices), 3)]


def encode(document, binary, primitive, patches):
    vertices, indices = {}, []
    for patch in patches:
        for i in range(1, len(patch) - 1):
            a, b, c = patch[0], patch[i], patch[i + 1]
            u = [b[j] - a[j] for j in range(3)]
            v = [c[j] - a[j] for j in range(3)]
            if math.hypot(*(u[j] * v[k] - u[k] * v[j] for j, k in ((0, 1), (1, 2), (2, 0)))) < 1e-8:
                continue
            indices.extend(vertices.setdefault(point, len(vertices)) for point in (a, b, c))
    if not indices:
        raise ValueError('O recorte deixou uma superfície vazia.')
    attributes = {}
    start = 0
    for key in primitive['attributes']:
        size = 2 if key.startswith('TEXCOORD') else 3
        values = [vertex[start:start + size] for vertex in vertices]
        start += size
        view = base['add_buffer_view'](document, binary, base['pack_f32'](values), target=34962)
        low, high = bounds(values) if key == 'POSITION' else (None, None)
        attributes[key] = base['add_accessor'](document, view, len(values), 5126, f'VEC{size}', low, high)
    view = base['add_buffer_view'](document, binary, base['pack_u16'](indices), target=34963)
    accessor = base['add_accessor'](document, view, len(indices), 5123, 'SCALAR', [0], [len(vertices) - 1])
    return {**primitive, 'attributes': attributes, 'indices': accessor}


def rebuild_entry(restore):
    scene, document, binary = restore.city, restore.target, restore.binary
    slab = scene.names['V7_Piso_interior_continuo']
    primitive, = scene.primitives(slab)
    (left, _, _), (right, height, far) = scene.placement(slab, primitive)
    glass = scene.primitives(scene.names['ORIG__CombinedMesh.018'])
    guard, _, room_floor = glass
    near = math.ceil(scene.placement(scene.names['ORIG__CombinedMesh.018'], room_floor)[1][2] * 20) / 20
    if not 45 < near < 46 or not 54 < far < 55:
        raise ValueError('Limites inesperados para o piso da entrada.')

    concrete, new_floor = [], []
    for triangle in polygons(scene, primitive):
        if all(math.isclose(v[1], height, abs_tol=1e-6) for v in triangle):
            inner, entry = partition(triangle, 2, near)
            concrete.append(inner)
            new_floor.append(entry)
        else:
            concrete.append(triangle)

    for name, top in [('ORIG__CombinedMesh.019', 2.2553443908691406),
                      ('ORIG__CombinedMesh.025', 2.274)]:
        current, = scene.primitives(scene.names[name])
        patches = []
        for triangle in polygons(scene, current):
            if all(math.isclose(vertex[1], top, abs_tol=0.001) for vertex in triangle):
                patches.extend(outside_rectangle(triangle, left, right, near, far))
            else:
                patches.append(triangle)
        current.update(encode(document, binary, current, patches))

    mesh = document['meshes'][scene.nodes[slab]['mesh']]
    mesh['primitives'][0] = encode(document, binary, primitive, concrete)
    mesh['primitives'].append({
        **encode(document, binary, primitive, new_floor), 'material': room_floor['material'],
    })
    # O vidro azul leve das salas também substitui o painel opaco junto aos bancos.
    guard['material'] = room_floor['material']
    return near, far


def restore_sculpture(restore):
    source, city = restore.backup, restore.city
    original = source.nodes[source.names['sculpt baytola 1.2c.glb']]
    clip_index, = original['extensions'][HUBS]['loop-animation']['activeClipIndices']
    clip = deepcopy(source.document['animations'][clip_index])
    channel, = clip['channels']
    anchor = channel['target']['node']
    if channel['target']['path'] != 'rotation':
        raise ValueError('A faixa original da escultura não é de rotação.')
    pivot = source.world((0, 0, 0), anchor)
    children = [city.names['ORIG__' + source.nodes[i]['name']] for i in source.nodes[anchor]['children']]
    scene_roots = city.document['scenes'][city.document['scene']]['nodes']
    for child in children:
        node = city.nodes[child]
        if child not in scene_roots or 'matrix' in node:
            raise ValueError('A hierarquia da escultura mudou.')
        node['translation'] = [a - b for a, b in zip(node['translation'], pivot)]
    clip['name'] = 'Xepa Gallery | Escultura Baytola'
    sampler, = clip['samplers']
    for key in ('input', 'output'):
        accessor = deepcopy(source.document['accessors'][sampler[key]])
        accessor['bufferView'] = restore.copy_view(accessor['bufferView'])
        sampler[key] = restore.add('accessors', accessor)
    animation_index = restore.add('animations', clip)
    rotation_node = restore.add('nodes', {
        'name': 'Gallery | Pivô da escultura',
        'translation': list(pivot),
        'children': children,
    })
    channel['target']['node'] = rotation_node
    root = restore.add('nodes', {
        'name': 'Gallery | Escultura animada',
        'children': [rotation_node],
        'extensions': {HUBS: {'loop-animation': {'activeClipIndices': [animation_index]}}},
    })
    for child in children:
        scene_roots.remove(child)
    scene_roots.append(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if len({p.resolve() for p in (args.original, args.candidate, args.output)}) != 3:
        parser.error('Use caminhos distintos para as fontes e para a saída.')
    restore = Restore(Scene(args.original), Scene(args.candidate))
    near, far = rebuild_entry(restore)
    restore_sculpture(restore)
    restore.binary.extend(b'\0' * (-len(restore.binary) % 4))
    restore.target['buffers'][0]['byteLength'] = len(restore.binary)
    write_glb(args.output, restore.target, restore.binary)
    print(f'Piso de vidro entre z={near:.2f} e {far:.2f}. Rotação da escultura e vidro dos bancos recuperados.')


if __name__ == '__main__':
    main()
