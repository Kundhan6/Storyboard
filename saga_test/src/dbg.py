import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
from kit import *
bpy.ops.wm.open_mainfile(filepath=ROOT+'/bike.blend'); s=bpy.context.scene; s.render.resolution_x=700; s.render.resolution_y=420; s.cycles.samples=12
setfog(amount=0.); w=s.world; b=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; [w.node_tree.links.remove(l) for l in list(b.inputs[0].links)]; b.inputs[0].default_value=(.10,.12,.16,1)
if sys.argv[1]=='1': C=((-.55,-.05,1.55),(.45,0,.98),85)
else: C=((.13,.0,1.42),(.455,0,1.0),30)
camera(*C); render(ROOT+f'/out/d{sys.argv[1]}.png')
d=bpy.data.objects['display']; M=d.matrix_world; print([tuple(round(q,3) for q in (M@v.co)) for v in d.data.vertices],[p.normal[:] for p in d.data.polygons], [tuple(l.uv) for l in d.data.uv_layers[0].data])
