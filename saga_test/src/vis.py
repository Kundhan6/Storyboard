import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
import bpy,numpy as np,math
from mathutils import Vector; from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath='/tmp/claude-0/s/470096366369/scratchpad/ride0.blend')
dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[];own=[];n=0; names=[]
for o in bpy.data.objects:
    if o.type!='MESH': continue
    m=o.evaluated_get(dg).to_mesh(); a=np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',a); a=a.reshape(-1,3); M=np.array(o.matrix_world); a=a@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3)+n; V.append(a);F.append(t);own+= [len(names)]*len(t); names.append(o.name); n+=len(a); print(o.name,a.min(0).round(2),a.max(0).round(2))
V=np.vstack(V);F=np.vstack(F); own=np.array(own); T=BVHTree.FromPolygons(V.tolist(),F.tolist())
def see(tname,cond,C):
    i=[k for k,x in enumerate(names) if x.split('.')[0]==tname][0]; q=V[F[own==i]].mean(1); q=q[cond(q)]; q=q[np.random.default_rng(0).choice(len(q),min(60,len(q)),False)]; r=[]; bl={}
    for p in q:
        d=Vector((p-C).tolist()); L=d.length; h=T.ray_cast(Vector(C.tolist()),d.normalized(),L+1)
        ok=h[0] is not None and (h[3]>L-.012); r.append(ok)
        if not ok and h[0] is not None: b=names[own[h[2]]]; bl[b]=bl.get(b,0)+1
    return np.mean(r),bl,q.mean(0)
print('--- display')
R=[]
for x in np.arange(-.1,.45,.06):
    for y in(0,.06,.12,.2,.3,.42):
        for z in(1.12,1.2,1.28,1.36,1.45,1.6): C=np.array([x,y,z]); a,b,c=see('display',lambda q:q[:,0]>-9,C); R.append((a,x,y,z,b))
R.sort(key=lambda k:-k[0]); [print(r) for r in R[:28]]
print('--- tank left')
R=[]
for x in np.arange(-.9,.75,.15):
    for y in(.1,.25,.4,.6,.8,1.1):
        for z in(.7,.85,1.0,1.1,1.2,1.35,1.5): C=np.array([x,y,z]); a,b,c=see('tank',lambda q:(q[:,1]>.03)&(q[:,2]>.78)&(q[:,0]<.14)&(q[:,0]>-.2),C); R.append((round(a,2),round(x,2),y,z,b))
R.sort(key=lambda k:-k[0]); [print(r) for r in R[:36]]
