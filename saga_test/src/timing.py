import bpy,time,math,random
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'
s.render.resolution_x=1280; s.render.resolution_y=536
random.seed(1)
m=bpy.data.materials.new('b'); 
g=bpy.data.materials.new('w'); b=g.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.15; b.inputs['Base Color'].default_value=(.02,.02,.03,1)
for i in range(150):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(random.uniform(-200,200),random.uniform(20,400),30)); o=bpy.context.object; o.scale=(10,10,random.uniform(40,120)); o.data.materials.append(m)
bpy.ops.mesh.primitive_plane_add(size=2000); bpy.context.object.data.materials.append(g)
bpy.ops.object.light_add(type='AREA',location=(0,50,100)); bpy.context.object.data.energy=1e5; bpy.context.object.data.size=30
bpy.ops.object.camera_add(location=(0,-40,5),rotation=(math.radians(95),0,0)); s.camera=bpy.context.object
c.samples=24; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=4
c.use_adaptive_sampling=True; c.adaptive_threshold=.03
s.render.use_persistent_data=True
for k in range(2):
    t=time.time(); s.render.filepath=f'/tmp/claude-0/s/470096366369/scratchpad/out/t{k}.png'; bpy.ops.render.render(write_still=True); print('TIME',time.time()-t)
c.denoising_quality='BALANCED' if hasattr(c,'denoising_quality') else 0
t=time.time(); bpy.ops.render.render(write_still=True); print('TIME bal',time.time()-t)
