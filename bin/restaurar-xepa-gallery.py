"""Recupera os acabamentos e o cubo da Xepa Gallery na base otimizada."""
import argparse
import hashlib
import json
import math
import struct
import sys
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'assets' / 'integracao_omnicloud_3_2_7'))
from exportar_piloto_zonas import read_glb, texture_refs, write_glb
from revisar_paredes_galeria import unpack_accessor

POSITIONS = {('VEC3', 5126): '<fff'}
UVS = {('VEC2', 5126): '<ff'}
INDICES = {('SCALAR', 5121): '<B', ('SCALAR', 5123): '<H', ('SCALAR', 5125): '<I'}
HUBS = 'MOZ_hubs_components'


def rotate(point, quaternion):
    x, y, z = point
    qx, qy, qz, qw = quaternion
    a, b, c = 2 * (qy * z - qz * y), 2 * (qz * x - qx * z), 2 * (qx * y - qy * x)
    return (x + qw * a + qy * c - qz * b,
            y + qw * b + qz * a - qx * c,
            z + qw * c + qx * b - qy * a)


def bounds(points):
    return [list(map(min, zip(*points))), list(map(max, zip(*points)))]


class Scene:
    def __init__(self, path):
        self.document, self.binary = read_glb(path)
        self.nodes = self.document['nodes']
        self.names = {n['name']: i for i, n in enumerate(self.nodes) if 'name' in n}
        self.parents = {child: i for i, n in enumerate(self.nodes) for child in n.get('children', [])}

    def world(self, point, index):
        while index is not None:
            node = self.nodes[index]
            if 'matrix' in node:
                raise ValueError(f"Matriz inesperada em {node['name']}")
            scaled = tuple(a * b for a, b in zip(point, node.get('scale', [1, 1, 1])))
            rotated = rotate(scaled, node.get('rotation', [0, 0, 0, 1]))
            point = tuple(a + b for a, b in zip(rotated, node.get('translation', [0, 0, 0])))
            index = self.parents.get(index)
        return point

    def primitives(self, index):
        return self.document['meshes'][self.nodes[index]['mesh']]['primitives']

    def material(self, index):
        primitive, = self.primitives(index)
        return self.document['materials'][primitive['material']]

    def attribute(self, primitive, key, layouts):
        accessor = primitive['indices'] if key == 'indices' else primitive['attributes'][key]
        return unpack_accessor(self.document, self.binary, accessor, layouts)

    def placement(self, index, primitive):
        positions = self.attribute(primitive, 'POSITION', POSITIONS)
        vertices = sorted({v for (v,) in self.attribute(primitive, 'indices', INDICES)})
        return bounds([self.world(positions[v], index) for v in vertices])


def map_artworks(backup, city):
    candidates = []
    for index, node in enumerate(city.nodes):
        if not node.get('name', '').startswith('ORIG__') or 'mesh' not in node:
            continue
        for ordinal, primitive in enumerate(city.primitives(index)):
            if 'material' not in primitive:
                continue
            material = city.document['materials'][primitive['material']]
            name = material.get('name', '')
            if name.startswith(('V6_Art_Atlas_BAKED.', 'V7_Neon_porta', 'Rainbow-passion_BAKED')):
                candidates.append((index, ordinal, primitive, material, city.placement(index, primitive)))

    gallery = backup.names['xepa gallery 1.7b.glb']
    root, = backup.nodes[gallery]['children']
    original = [index for index in backup.nodes[root]['children'] if backup.nodes[index]['name'] != 'moldura_teto']
    if len(original) != len(candidates) or len(original) != 119:
        raise ValueError(f'Inventário inesperado de obras: {len(original)} / {len(candidates)}')

    result = []
    for index in original:
        primitive, = backup.primitives(index)
        original_bounds = backup.placement(index, primitive)

        def distance(candidate):
            return max(math.dist(a, b) for a, b in zip(original_bounds, candidate[-1]))

        match = min(candidates, key=distance)
        error = distance(match)
        if error > 0.02:
            raise ValueError(f"Posição divergente em {backup.nodes[index]['name']}: {error:.5f} m")
        candidates.remove(match)
        node, ordinal, primitive, material, current_bounds = match
        texture = material['pbrMetallicRoughness']['baseColorTexture']
        uv = f"TEXCOORD_{texture.get('texCoord', 0)}"
        uv_bounds = bounds(city.attribute(primitive, uv, UVS))
        if any(ref.get('texCoord', 0) != texture.get('texCoord', 0) for ref in texture_refs(material)):
            raise ValueError(f'Material com canais UV diferentes em {city.nodes[node]["name"]}')
        if uv != 'TEXCOORD_0':
            primitive['attributes']['TEXCOORD_0'] = primitive['attributes'][uv]
            del primitive['attributes'][uv]
        result.append({
            'obra': backup.nodes[index]['name'],
            'noOriginal': index,
            'limitesOriginais': original_bounds,
            'noAtual': city.nodes[node]['name'],
            'primitivaAtual': ordinal,
            'material': material['name'],
            'texturaGlb': texture['index'],
            'canalUV': 'TEXCOORD_0',
            'recorteUV': uv_bounds,
            'limitesAtuais': current_bounds,
            'desvioMaximoMetros': error,
        })
    for material in city.document['materials']:
        if material.get('name') == 'Rainbow-passion_BAKED':
            for reference in texture_refs(material):
                reference.pop('texCoord', None)
    return result


class Restore:
    def __init__(self, backup, city):
        self.backup = backup
        self.city = city
        self.source = backup.document
        self.target = city.document
        self.binary = bytearray(city.binary)
        self.textures = {}
        self.images = {}
        self.samplers = {}

    def add(self, key, value):
        sequence = self.target.setdefault(key, [])
        sequence.append(value)
        return len(sequence) - 1

    def copy_view(self, index, reuse=False):
        original = self.source['bufferViews'][index]
        offset = original.get('byteOffset', 0)
        data = self.backup.binary[offset:offset + original['byteLength']]
        if reuse:
            for image in self.target['images']:
                view_index = image['bufferView']
                view = self.target['bufferViews'][view_index]
                start = view.get('byteOffset', 0)
                if view['byteLength'] == len(data) and self.binary[start:start + len(data)] == data:
                    return view_index
        self.binary.extend(b'\0' * (-len(self.binary) % 4))
        view = {**original, 'byteOffset': len(self.binary)}
        self.binary.extend(data)
        return self.add('bufferViews', view)

    def copy_texture(self, index):
        if index in self.textures:
            return self.textures[index]
        texture = deepcopy(self.source['textures'][index])
        image_index = texture['source']
        if image_index not in self.images:
            image = deepcopy(self.source['images'][image_index])
            image['bufferView'] = self.copy_view(image['bufferView'], reuse=True)
            self.images[image_index] = self.add('images', image)
        texture['source'] = self.images[image_index]
        if 'sampler' in texture:
            sampler = texture['sampler']
            if sampler not in self.samplers:
                value = self.source['samplers'][sampler]
                existing = self.target['samplers']
                self.samplers[sampler] = existing.index(value) if value in existing else self.add('samplers', value)
            texture['sampler'] = self.samplers[sampler]
        self.textures[index] = self.add('textures', texture)
        return self.textures[index]

    def surface(self, name, ordinal, original_index, label, opacity=None, emissive=False):
        node_index = self.city.names[name]
        primitive = self.city.primitives(node_index)[ordinal]
        original = deepcopy(self.backup.material(original_index))
        original.pop('normalTexture', None)
        original['name'] = label
        if opacity is None:
            original.pop('alphaMode', None)
        else:
            original['alphaMode'] = 'BLEND'
            original['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, opacity]
        pbr = original['pbrMetallicRoughness']
        info = original['emissiveTexture'] if emissive else pbr['baseColorTexture']
        if 'TEXCOORD_0' not in primitive['attributes'] or info.get('texCoord', 0) != 0:
            raise ValueError(f'UV original ausente em {name}')
        info['index'] = self.copy_texture(info['index'])
        primitive['material'] = self.add('materials', original)
        return label

    def cube(self):
        root = self.backup.names['CUBE XEPA4.glb']
        animation_index, = self.backup.nodes[root]['extensions'][HUBS]['loop-animation']['activeClipIndices']
        clip = deepcopy(self.source['animations'][animation_index])
        channel, = clip['channels']
        node_index = self.city.names['ORIG__cube0liso']
        target = self.city.nodes[node_index]
        original_node = channel['target']['node']
        if channel['target']['path'] != 'rotation':
            raise ValueError('A faixa original do cubo não é de rotação')
        if math.dist(target['translation'], self.backup.world((0, 0, 0), original_node)) > 0.001:
            raise ValueError('O pivô atual não coincide com o pivô original')
        # Eleva a caixa inteira para liberar a face inferior acima do vidro.
        roof_index = self.city.names['ORIG__CombinedMesh.018']
        roof = self.city.primitives(roof_index)[1]
        roof_height = self.city.placement(roof_index, roof)[1][1]
        lowest_face = min(
            self.city.placement(i, primitive)[0][1]
            for i in [node_index, *target['children']] for primitive in self.city.primitives(i)
        )
        elevation = max(0, roof_height + 0.15 - lowest_face)
        channel['target']['node'] = node_index
        sampler, = clip['samplers']
        for key in ('input', 'output'):
            accessor = deepcopy(self.source['accessors'][sampler[key]])
            accessor['bufferView'] = self.copy_view(accessor['bufferView'])
            sampler[key] = self.add('accessors', accessor)
        clip['name'] = 'Xepa Gallery | Cubo XEPA'
        index = self.add('animations', clip)
        # O contêiner garante que o alvo esteja na subárvore do loop no Hubs.
        parent = self.add('nodes', {
            'name': 'Xepa Gallery | Letreiro animado',
            'children': [node_index],
            'translation': [0, elevation, 0],
            'extensions': {HUBS: {'loop-animation': {'activeClipIndices': [index]}}},
        })
        scene = self.target['scenes'][self.target['scene']]
        scene['nodes'][scene['nodes'].index(node_index)] = parent
        return {
            'clip': clip['name'],
            'duracaoSegundos': self.target['accessors'][sampler['input']]['max'][0],
            'elevacaoSobreOriginalMetros': elevation,
        }


def media_inventory(backup):
    roots = ['paste in place', 'rafa spif', 'lumanzin', 'cechk', 'vivi', 'amanda', 'objectos', 'leobons']
    groups = {name: backup.nodes[backup.names[name]].get('children', []) for name in roots}
    groups['Xepa Gallery'] = [216, 217]
    media = []
    for group, indices in groups.items():
        for index in indices:
            node = backup.nodes[index]
            components = node.get('extensions', {}).get(HUBS, {})
            for kind in ('image', 'video'):
                if kind in components:
                    media.append({
                        'grupo': group, 'noOriginal': index, 'tipo': kind,
                        'posicao': backup.world((0, 0, 0), index),
                        'noGltf': deepcopy(node),
                        'transformacaoPai': {
                            key: backup.nodes[backup.parents[index]][key]
                            for key in ('translation', 'rotation', 'scale')
                            if index in backup.parents and key in backup.nodes[backup.parents[index]]
                        },
                    })
    return media


def restore_media(restore, inventory, urls):
    available = {str(entry['noOriginal']): entry for entry in inventory}
    if not isinstance(urls, dict) or urls.keys() - available.keys():
        raise ValueError('As chaves de --midias devem ser IDs noOriginal do inventário.')
    scene_nodes = restore.target['scenes'][restore.target['scene']]['nodes']
    groups = {}
    for key, url in urls.items():
        parsed = urlsplit(url) if isinstance(url, str) else None
        if not parsed or parsed.scheme not in ('http', 'https') or not parsed.hostname:
            raise ValueError(f'URL de mídia inválida para o nó {key}')
        entry = available[key]
        node = deepcopy(entry['noGltf'])
        kind = entry['tipo']
        media = node['extensions'][HUBS][kind]
        media.update(src=url, controls=True)
        if kind == 'video':
            media['autoPlay'] = False
        name = entry['grupo']
        if name not in groups:
            group = {'name': f'Gallery | {name}', 'children': [], **entry['transformacaoPai']}
            groups[name] = group
            scene_nodes.append(restore.add('nodes', group))
        groups[name]['children'].append(restore.add('nodes', node))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('base', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('mapping', type=Path)
    parser.add_argument('--midias', type=Path, help='JSON com IDs noOriginal e novas URLs das mídias externas')
    args = parser.parse_args()
    if len({path.resolve() for path in (args.output, args.mapping, args.original, args.base)}) != 4:
        parser.error('Use caminhos distintos para as duas fontes e as duas saídas.')
    backup, city = Scene(args.original), Scene(args.base)
    artworks = map_artworks(backup, city)
    restore = Restore(backup, city)
    surfaces = [
        restore.surface('ORIG__CombinedMesh.019', 0, 238, 'Gallery | Concreto original do piso'),
        restore.surface('ORIG__CombinedMesh.025', 0, 244, 'Gallery | Piso escuro opaco'),
        restore.surface('V7_Piso_interior_continuo', 0, 238, 'Gallery | Concreto da passagem interna'),
        restore.surface('ORIG__CombinedMesh.018', 1, 237, 'Gallery | Teto de vidro', opacity=0.35),
        restore.surface('ORIG__moldura_teto', 0, 72, 'Gallery | Moldura rosa original', emissive=True),
    ]
    cube = restore.cube()
    inventory = media_inventory(backup)
    urls = json.loads(args.midias.read_text(encoding='utf-8-sig')) if args.midias else {}
    restore_media(restore, inventory, urls)
    restore.binary.extend(b'\0' * (-len(restore.binary) % 4))
    restore.target['buffers'][0]['byteLength'] = len(restore.binary)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.mapping.parent.mkdir(parents=True, exist_ok=True)
    write_glb(args.output, restore.target, restore.binary)
    with args.output.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    report = {
        'original': args.original.name, 'base': args.base.name, 'candidato': args.output.name,
        'sha256Candidato': digest,
        'obras': artworks, 'midiasExternas': inventory, 'midiasReintegradas': list(urls),
        'superficies': surfaces, 'cubo': cube,
    }
    args.mapping.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"{len(artworks)} superfícies mapeadas, {len(report['midiasExternas'])} mídias externas inventariadas.")


if __name__ == '__main__':
    main()
