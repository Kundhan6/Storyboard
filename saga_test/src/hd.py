import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
from kit import *; import glob
s=reset(520,560,14); f=glob.glob(ROOT+'/dl/human/**/*.blend',recursive=True)[0]
with bpy.data.libraries.load(f) as (a,b): names=[n for n in a.objects if 'head' in n.lower() or 'eye' in n.lower() or 'sclera' in n.lower() or 'iris' in n.lower() or 'male' in n.lower()]; print(names); b.objects=[n for n in names if n.startswith('GEO-head_animation')]
for o in b.objects:
    if o is None: continue
    s.collection.objects.link(o); bpy.context.view_layer.update(); print(o.name,o.type,len(o.data.vertices) if o.type=='MESH' else '',[tuple(round(q,3) for q in o.matrix_world@Vector(c)) for c in(o.bound_box[0],o.bound_box[6])],[m.type for m in o.modifiers],o.parent)
o=[o for o in b.objects if o.name.startswith('GEO-head') and 'sclera' not in o.name.lower() and 'iris' not in o.name.lower()][0]; c=sum((o.matrix_world@Vector(c) for c in o.bound_box),Vector())/8; print(c)
light('AREA',(c[0]-1,c[1]-1.5,c[2]+.7),(1,1,1),30,.6,target=c); light('AREA',(c[0]+1.4,c[1]-.2,c[2]+.4),(.5,.7,1),40,.5,target=c); setfog(amount=0.)
v=sys.argv[1]; d=dict(front=(0,-1.2,0),side=(-1.2,-.15,0),q=(-.8,-.95,.05))[v]; camera(tuple(c+Vector(d)),c,85); render(ROOT+f'/out/hd_{v}.png')
