"""Prepara uma pista Objectos com materiais e luz pré-calculada."""
import argparse
import math
from pathlib import Path
from runpy import run_path

festival = run_path(str(Path(__file__).with_name('reformar-passarela-festival.py')))
Scene = festival['Scene']
helpers = festival['helpers']
append = festival['append']
accessor = festival['accessor']

LAMPS = [(-137.5, 33), (-137.5, 5), (-137.5, -27), (-114, 31), (-114, -12), (-114, -32)]
FORMS = ('V10_Bank_sul', 'V10_Deck_bank', 'V10_Deck_quarter', 'V10_Quarter_pipe_curvo',
         'V10_Manual_pad', 'V10_Ledge_funbox', 'V10_Funbox_descida', 'V10_Funbox_mesa',
         'V10_Funbox_subida', 'V10_Street_deck', 'V10_Street_degrau')
RAILS = ('V10_Flatbar', 'V10_Pe_flatbar', 'V10_Coping_', 'V10_Grade_', 'V10_Pe_grade', 'V10_Montante_deck')
WALL = ('V11_Muro_tijolo', 'V11_Pilastra_tijolo', 'V11_Retorno_muro')


def illumination(point, normal_y, shade):
    x, y, z = point
    pool = max(math.exp(-(((x-a)/7)**2 + ((z-b)/9)**2)) for a, b in LAMPS)
    shadows = max(math.exp(-(((x-a)/w)**2 + ((z-b)/h)**2))
                  for a,b,w,h in [(-127,-24,10,3),(-129,2.5,5,8),(-127,32,8,3),(-136,-10,2,5)])
    wall = math.exp(-max(0, x + 140)**2 / 12)
    level = (0.26 + .36*pool - .075*shadows) * (0.63 + .37*max(0, normal_y))
    return tuple(min(1, shade[k]*(level + bias*pool + wash*wall))
                 for k,(bias,wash) in enumerate(((.10,0),(.045,.075),(0,.09))))


def triangle_rows(scene, index):
    for p in scene.primitives(index):
        xyz = scene.attribute(p,'POSITION',helpers['POSITIONS'])
        idx = [i for i, in scene.attribute(p,'indices',helpers['INDICES'])]
        world = [scene.world(v,index) for v in xyz]
        for start in range(0,len(idx),3):
            yield tuple(world[i] for i in idx[start:start+3])


def emit(scene, blob, name, mat, triangles, tint, brick=False):
    vertices, indices = {}, []
    for tri in triangles:
        a,b,c = tri
        u = [q-p for p,q in zip(a,b)]
        v = [q-p for p,q in zip(a,c)]
        normal = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        length = math.hypot(*normal)
        if length < 1e-8:
            continue
        for point in tri:
            x,y,z = point
            if brick:
                uv = ((z if abs(normal[0])>abs(normal[2]) else x)/2.2, -y/2.2)
            else:
                uv = (x/3.5, -z/3.5)
            light = illumination(point, normal[1]/length, tint)
            key = (*point,*uv,*light)
            indices.append(vertices.setdefault(key,len(vertices)))
    attributes = {
        'POSITION': accessor(scene,blob,[v[:3] for v in vertices],'VEC3',34962),
        'TEXCOORD_0': accessor(scene,blob,[v[3:5] for v in vertices],'VEC2',34962),
        'COLOR_0': accessor(scene,blob,[v[5:] for v in vertices],'VEC3',34962),
    }
    p = {'attributes':attributes,'indices':accessor(scene,blob,indices,'SCALAR',34963),'material':mat}
    mesh = append(scene,'meshes',{'name':name,'primitives':[p]})
    index = append(scene,'nodes',{'name':name,'mesh':mesh})
    scene.document['scenes'][scene.document['scene']]['nodes'].append(index)
    return len(indices)//3


def matches(name, prefixes):
    return any(name == p or name.startswith(p+'.') or (p.endswith('_') and name.startswith(p)) for p in prefixes)


def rebuild(scene, blob):
    doc = scene.document
    roots = doc['scenes'][doc['scene']]['nodes']
    mats = {mat['name']:mat for mat in doc['materials']}
    concrete = mats['V11_Concreto_texturizado_PBR']['pbrMetallicRoughness']['baseColorTexture']['index']
    brick = mats['V11_Tijolo_preto_PBR']['pbrMetallicRoughness']['baseColorTexture']['index']
    mat_floor = festival['material'](scene,'Objectos | Concreto grafite com luz assada',[1,1,1,1],concrete)
    mat_forms = festival['material'](scene,'Objectos | Concreto mineral das formas',[1,1,1,1],concrete)
    mat_brick = festival['material'](scene,'Objectos | Tijolo e contraluz assada',[1,1,1,1],brick)
    mat_steel = festival['material'](scene,'Objectos | Aço acetinado',[1,1,1,1])
    index = scene.names['V10_Plataforma_skate']
    p, = scene.primitives(index)
    (x0,_,z0),(x1,y,z1) = scene.placement(index,p)
    floor = [tri for tri in triangle_rows(scene,index) if any(abs(v[1]-y)>1e-5 for v in tri)]
    for i in range(13):
        l,r = (x0+(x1-x0)*j/13 for j in (i,i+1))
        for k in range(35):
            n,f = (z0+(z1-z0)*j/35 for j in (k,k+1))
            a,b,c,d = (l,y,f),(r,y,f),(r,y,n),(l,y,n)
            floor.extend(((a,b,c),(a,c,d)))
    roots.remove(index)
    forms, bricks, rails = [], [], []
    removed = 1
    for index in roots[:]:
        name = scene.nodes[index]['name']
        if matches(name, FORMS):
            for tri in triangle_rows(scene,index):
                heights = [v[1] for v in tri]
                xs = [v[0] for v in tri]
                zs = [v[2] for v in tri]
                vertical = min(max(xs)-min(xs),max(zs)-min(zs)) < 1e-4 and max(heights)-min(heights)>.07
                (bricks if vertical else forms).append(tri)
        elif matches(name, WALL):
            bricks.extend(triangle_rows(scene,index))
        elif matches(name, RAILS):
            rails.extend(triangle_rows(scene,index))
        else:
            continue
        roots.remove(index)
        removed += 1

    total = emit(scene,blob,'Objectos | Pista e luz das luminárias',mat_floor,floor,(.64,.71,.80))
    total += emit(scene,blob,'Objectos | Rampas e obstáculos',mat_forms,forms,(1.08,1.14,1.22))
    total += emit(scene,blob,'Objectos | Muro e faces de tijolo',mat_brick,bricks,(1.18,1.15,1.19),brick=True)
    total += emit(scene,blob,'Objectos | Barras e copings',mat_steel,rails,(.65,.78,.94))
    return removed,total


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    if args.source.resolve()==args.output.resolve():
        p.error('A saída deve ter outro caminho.')
    scene=Scene(args.source)
    blob=bytearray(scene.binary)
    count,triangles=rebuild(scene,blob)
    blob.extend(b'\0'*(-len(blob)%4))
    scene.document['buffers'][0]['byteLength']=len(blob)
    helpers['write_glb'](args.output,scene.document,blob)
    print(f'{count} malhas originais agrupadas em 4 lotes, {triangles} triângulos nos lotes.')
if __name__=='__main__':
    main()
