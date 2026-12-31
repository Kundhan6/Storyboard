import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
from kit import *; import glob
reset(64,64,1)
for d in sorted(glob.glob(ROOT+'/dl/ph/*/')):
    n=d.split('/')[-2]; b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=d+n+'.gltf'); o=[q for q in bpy.data.objects if q not in b and q.type=='MESH']; P=np.array([(q.matrix_world@Vector(c))[:] for q in o for c in q.bound_box]); print(n,len(o),sum(len(q.data.polygons) for q in o),P.min(0).round(2),P.max(0).round(2))
