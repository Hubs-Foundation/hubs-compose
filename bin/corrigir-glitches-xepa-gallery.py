"""Corrige o patamar sobreposto e a rocha verde da Xepa Gallery em um GLB local."""

import argparse
import math
from pathlib import Path
from runpy import run_path

helpers = run_path(str(Path(__file__).with_name('restaurar-xepa-gallery.py')))
Scene = helpers['Scene']
write_glb = helpers['write_glb']
bounds = helpers['bounds']
INDICES = helpers['INDICES']
POSITIONS = helpers['POSITIONS']
UVS = helpers['UVS']

from revisar_plataforma_festival import add_accessor, add_buffer_view, pack_f32, pack_u16


def clip_to_stairs(triangle, seam):
    polygon = []
    for first, second in zip(triangle, (*triangle[1:], triangle[0])):
        first_inside = first[2] >= seam
        second_inside = second[2] >= seam
        if first_inside:
            polygon.append(first)
        if first_inside != second_inside:
            t = (seam - first[2]) / (second[2] - first[2])
            interpolated = [a + (b - a) * t for a, b in zip(first, second)]
            interpolated[2] = seam
            polygon.append(tuple(interpolated))
    return polygon


def trim_landing(scene, binary):
    landing = scene.names['V9_Patamar_superior']
    passage = scene.names['V7_Piso_interior_continuo']
    for index in (landing, passage):
        if index in scene.parents or any(key in scene.nodes[index] for key in ('matrix', 'translation', 'rotation', 'scale')):
            raise ValueError('O patamar e a passagem devem usar coordenadas da cena.')

    floor, = scene.primitives(passage)
    stone, = [
        primitive for primitive in scene.primitives(landing)
        if scene.document['materials'][primitive['material']]['name'] == 'V9_Pedra_degraus'
    ]
    floor_min, floor_max = scene.placement(passage, floor)
    stone_min, stone_max = scene.placement(landing, stone)
    seam = floor_max[2]
    if not (
        floor_min[0] < stone_min[0] < stone_max[0] < floor_max[0]
        and floor_min[2] < stone_min[2] < seam < stone_max[2]
        and math.isclose(floor_max[1], stone_max[1], abs_tol=1e-5)
    ):
        raise ValueError('A região de sobreposição do patamar mudou.')

    layouts = {'POSITION': POSITIONS, 'NORMAL': POSITIONS, 'TEXCOORD_0': UVS}
    if set(stone['attributes']) != set(layouts):
        raise ValueError('Os atributos do patamar mudaram.')
    vertices = [
        (*position, *normal, *uv)
        for position, normal, uv in zip(*(scene.attribute(stone, name, layout) for name, layout in layouts.items()))
    ]
    indices = [i for (i,) in scene.attribute(stone, 'indices', INDICES)]
    clipped_vertices = {}
    clipped_indices = []
    for offset in range(0, len(indices), 3):
        triangle = [vertices[i] for i in indices[offset:offset + 3]]
        polygon = clip_to_stairs(triangle, seam)
        for i in range(1, len(polygon) - 1):
            for vertex in (polygon[0], polygon[i], polygon[i + 1]):
                clipped_indices.append(clipped_vertices.setdefault(vertex, len(clipped_vertices)))

    if not clipped_indices or len(clipped_indices) > len(indices):
        raise ValueError('O recorte do patamar resultou em uma topologia inesperada.')
    document = scene.document
    for name, start, end, kind in [
        ('POSITION', 0, 3, 'VEC3'), ('NORMAL', 3, 6, 'VEC3'), ('TEXCOORD_0', 6, 8, 'VEC2')
    ]:
        values = [vertex[start:end] for vertex in clipped_vertices]
        view = add_buffer_view(document, binary, pack_f32(values), target=34962)
        low, high = bounds(values) if name == 'POSITION' else (None, None)
        stone['attributes'][name] = add_accessor(document, view, len(values), 5126, kind, low, high)
    view = add_buffer_view(document, binary, pack_u16(clipped_indices), target=34963)
    stone['indices'] = add_accessor(
        document, view, len(clipped_indices), 5123, 'SCALAR', [0], [len(clipped_vertices) - 1]
    )
    return len(indices) // 3, len(clipped_indices) // 3


def remove_stray_rock(scene):
    index = scene.names['ORIG__Rock 4']
    node = scene.nodes[index]
    primitive, = scene.primitives(index)
    material = scene.document['materials'][primitive['material']]
    texture = material['pbrMetallicRoughness']['baseColorTexture']['index']
    image = scene.document['images'][scene.document['textures'][texture]['source']]
    scene_roots = scene.document['scenes'][scene.document['scene']]['nodes']
    if (
        index not in scene_roots
        or index in scene.parents
        or node.get('children')
        or node.get('extensions')
        or image.get('name') != '9dbd46abbcc932c413d661451942c369'
        or any(
            channel['target'].get('node') == index
            for animation in scene.document.get('animations', [])
            for channel in animation['channels']
        )
    ):
        raise ValueError('A rocha verde deixou de ser uma malha visual independente.')
    scene_roots.remove(index)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error('Use um caminho de saída diferente da origem.')

    scene = Scene(args.source)
    binary = bytearray(scene.binary)
    before, after = trim_landing(scene, binary)
    remove_stray_rock(scene)
    binary.extend(b'\0' * (-len(binary) % 4))
    scene.document['buffers'][0]['byteLength'] = len(binary)
    write_glb(args.output, scene.document, binary)
    print(f'Patamar reduzido de {before} para {after} triângulos de pedra. Rocha verde retirada da cena.')


if __name__ == '__main__':
    main()
