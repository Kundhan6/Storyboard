import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
from kit import *
v=sys.argv[1]; W,H=int(sys.argv[2]),int(sys.argv[3])
bpy.ops.wm.open_mainfile(filepath=ROOT+'/'+(sys.argv[4] if len(sys.argv)>4 else 'bike.blend')); s=bpy.context.scene; s.render.resolution_x=W; s.render.resolution_y=H; s.cycles.samples=20
setfog(amount=0.); w=s.world; b=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; [w.node_tree.links.remove(l) for l in list(b.inputs[0].links)]; b.inputs[0].default_value=(.10,.12,.16,1)
mesh('gr',*box((0,0,-.05),(40,40,.1)),simple('gr',(.05,.05,.055),.35),smooth=False)
light('AREA',(-1,3,3.5),(.8,.9,1),260,2.5,target=(0,0,.5)); light('AREA',(2.5,-2.5,2.2),(1,.75,.6),120,1.2,target=(0,0,.5)); light('AREA',(-3,-1.5,1.6),(.6,.7,1),160,1.5,target=(0,0,.6)); light('AREA',(0,-3,3.),(.9,.95,1.),160,3,size_y=.4,target=(0,0,.6))
C={'side':((0,-6,.85),(0.02,0,.76),85),'q':((3.0,-2.3,1.0),(0.05,0,.6),62),'rear':((-2.9,-1.6,.75),(-.05,0,.62),62),'front':((4.2,-.5,.8),(0,0,.65),80),'cock':((-.55,-.05,1.55),(.45,0,.95),32),'rq':((-2.1,1.9,1.35),(-.02,0,.85),58),'hd':((1.35,-.75,1.32),(.18,0,1.22),70),'side2':((0,6,.75),(0.02,0,.68),85)}[v]
camera(*C); render(ROOT+f'/out/bk_{v}.png')
