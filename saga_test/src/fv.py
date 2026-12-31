import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
from kit import *
bpy.ops.wm.open_mainfile(filepath=ROOT+'/friend.blend'); s=bpy.context.scene; s.render.resolution_x=640; s.render.resolution_y=560; s.cycles.samples=16; setfog(amount=0.); w=s.world; b=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; [w.node_tree.links.remove(l) for l in list(b.inputs[0].links)]; b.inputs[0].default_value=(.02,.025,.035,1)
light('AREA',(-.45,-.75,.15),(.6,.85,1),7,.5,size_y=.3,target=(0,0,0)); light('AREA',(.6,.3,.3),(1,.35,.15),5,.3,target=(0,0,0)); light('AREA',(-.5,.5,.5),(.6,.7,1),4,.3,target=(0,0,0))
C={'q':((-.75,-.85,.03),(0,0,.0),85),'s':((-1.1,-.12,.02),(0,-.01,.01),85),'e':((-.42,-.50,.035),(-.035,-.05,.022),85)}[sys.argv[1]]; camera(*C); render(ROOT+f'/out/fv_{sys.argv[1]}.png')
