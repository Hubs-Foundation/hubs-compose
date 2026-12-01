import bpy,sys
from pathlib import Path
a,out=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a)
s=bpy.context.scene
c=bpy.data.objects.new("Planta",bpy.data.cameras.new("Planta"))
s.collection.objects.link(c);s.camera=c;c.data.type='ORTHO';c.data.clip_end=3500
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='FLAT';s.display.shading.color_type='MATERIAL'
s.display.shading.show_shadows=False;s.display.shading.show_cavity=False;s.view_settings.view_transform='Standard'
for o in s.objects:
 if o.type=='MESH' and any(n in o.name.lower() for n in ('navmesh','trimesh','colisao','colisão')):o.hide_render=True
for name,x,y,scale,w,h in [('xepa-planta-revisada',130,0,2820,2600,2300),('xepa-planta-revisada-centro',155,-75,820,2050,1400)]:
 c.location=(x,y,1200);c.data.ortho_scale=scale
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
 s.render.filepath=str(Path(out)/(name+'.png'));bpy.ops.render.render(write_still=True)
