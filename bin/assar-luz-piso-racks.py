"""Assa a contribuição das luminárias dos racks no piso original do OmniCloud."""

from pathlib import Path
import sys

import bpy
import bmesh


def main(output, ao=False):
    scene = bpy.context.scene
    floor = scene.objects["V2_Piso_interior"]
    lights = [
        obj for obj in scene.objects
        if obj.type == "LIGHT" and obj.name.startswith("V322_Luz_racks_")
    ]
    if len(lights) != 8:
        raise ValueError("A revisão 3.2.7 deve conter oito luzes dos racks.")
    if output.suffix.lower() != ".exr" or output.exists():
        raise ValueError("Informe um arquivo EXR novo.")

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.world = bpy.data.worlds.new("Mundo escuro para bake local")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0
    for obj in scene.objects:
        if obj.type == "LIGHT":
            obj.hide_render = obj not in lights
    for obj in lights:
        obj.data.use_shadow = True
        obj.data.color = (1.0, 0.87, 0.71)

    floor.data = floor.data.copy()
    uv = floor.data.uv_layers.new(name="Lightmap", do_init=False)
    points = [vertex.co for vertex in floor.data.vertices]
    min_x, max_x = min(p.x for p in points), max(p.x for p in points)
    min_y, max_y = min(p.y for p in points), max(p.y for p in points)
    for loop in floor.data.loops:
        point = points[loop.vertex_index]
        uv.data[loop.index].uv = (
            0.02 + 0.96 * (point.x - min_x) / (max_x - min_x),
            0.02 + 0.96 * (point.y - min_y) / (max_y - min_y),
        )

    if ao:
        mesh = bmesh.new()
        mesh.from_mesh(floor.data)
        bmesh.ops.delete(mesh, geom=[face for face in mesh.faces if face.normal.z < 0.9], context="FACES_ONLY")
        mesh.to_mesh(floor.data)
        mesh.free()
    size = 1024 if ao else 512
    image = bpy.data.images.new("Bake do piso dos racks", size, size, alpha=False, float_buffer=True)
    target = bpy.data.materials.new("Piso para bake de iluminância")
    target.use_nodes = True
    texture = target.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = image
    target.node_tree.nodes.active = texture
    floor.data.materials.clear()
    floor.data.materials.append(target)
    bpy.ops.object.select_all(action="DESELECT")
    floor.select_set(True)
    bpy.context.view_layer.objects.active = floor
    if ao:
        occlusion = target.node_tree.nodes.new("ShaderNodeAmbientOcclusion")
        occlusion.samples = 16
        occlusion.inputs["Distance"].default_value = 0.85
        emission = target.node_tree.nodes.new("ShaderNodeEmission")
        links = target.node_tree.links
        links.new(occlusion.outputs["AO"], emission.inputs["Color"])
        links.new(emission.outputs[0], target.node_tree.nodes["Material Output"].inputs["Surface"])
        bpy.ops.object.bake(type="EMIT", uv_layer="Lightmap", margin=6)
        pixels = list(image.pixels[:])
        contacts = 0
        for row in range(size):
            y = min_y + ((row + 0.5) / size - 0.02) / 0.96 * (max_y - min_y)
            for column in range(size):
                x = min_x + ((column + 0.5) / size - 0.02) / 0.96 * (max_x - min_x)
                offset = (row * size + column) * 4
                # Keep only the B rack group and fade the mask at its boundaries.
                weight = max(0, min(1, x - 8, 23 - x, y + 8, 7 - y))
                value = 1 - weight * (1 - pixels[offset])
                contacts += value < 0.85
                pixels[offset:offset + 3] = [value] * 3
        if not contacts:
            raise RuntimeError("Nenhuma sombra de contato no recorte B.")
        image.pixels[:] = pixels
        print(f"AO: {contacts} texels com valor abaixo de 0,85")
    else:
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, uv_layer=uv.name, margin=6)

    peak = max(image.pixels[0::4])
    if peak <= 0.001:
        raise RuntimeError("O bake não registrou contribuição luminosa no piso.")
    image.filepath_raw = str(output)
    image.file_format = "OPEN_EXR"
    image.save()
    print(f"Bake criado em {output}, pico do canal vermelho {peak:.4f}")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    if not args or args[1:] not in ([], ["--ao"]):
        sys.exit("Uso: blender ARQUIVO.blend --python assar-luz-piso-racks.py -- BAKE.exr [--ao]")
    main(Path(args[0]).resolve(), args[1:] == ["--ao"])
