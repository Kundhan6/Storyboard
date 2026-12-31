import bpy,math,numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
p='dl/human/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
with bpy.data.libraries.load(p) as (a,b): b.objects=['GEO-body_female_realistic','GEO-body_female_realistic.eye.L','GEO-body_female_realistic.eye.R','GEO-head_animation_realistic']
s=bpy.context.scene
for o in b.objects: s.collection.objects.link(o); print(o.name,o.location[:],o.parent,[ (m.type,m.total_levels) for m in o.modifiers if m.type=='MULTIRES'], [v.name for v in o.vertex_groups][:20], [a.name for a in o.data.attributes][:12])
bo=b.objects[0]; hd=b.objects[3]; bpy.context.view_layer.update()
for m in bo.modifiers: m.levels=0; m.render_levels=1
for m in hd.modifiers: m.render_levels=2
bo.location.x=0; hd.location=(.85,0,1.0); bpy.context.view_layer.update()
V=np.array([bo.matrix_world@v.co for v in bo.data.vertices]); print(V.min(0),V.max(0))
# slices to find landmarks
for z in (1.6,1.5,1.45,1.38,1.3,1.1,.95,.85,.5,.25,.08):
    q=V[abs(V[:,2]-z)<.02]; print(z,len(q),q[:,0].min().round(3),q[:,0].max().round(3),q[:,1].min().round(3),q[:,1].max().round(3))
r=V[V[:,0]>.28]; i=V[:,0].argmax(); print('hand tip',V[i]); 
for x in (.2,.25,.3,.35,.38): q=V[abs(V[:,0]-x)<.012]; q=q[q[:,2]>.6]; print('arm',x,q.mean(0).round(3),q[:,2].min().round(3),q[:,2].max().round(3))
s.render.engine='CYCLES'; s.cycles.samples=16; s.render.resolution_x=1200; s.render.resolution_y=700
w=bpy.data.worlds.new('w'); s.world=w; w.node_tree.nodes['Background'].inputs[0].default_value=(.4,.4,.4,1)
bpy.ops.object.light_add(type='AREA',location=(2,-3,3)); L=bpy.context.object; L.data.energy=150; L.rotation_euler=(math.radians(50),0,math.radians(35))
bpy.ops.object.camera_add(location=(0.35,-6,.95),rotation=(math.radians(90),0,0)); c=bpy.context.object; c.data.lens=75; s.camera=c
s.render.filepath='//'; s.render.filepath='/tmp/claude-0/s/470096366369/scratchpad/out/body.png'; bpy.ops.render.render(write_still=True)
