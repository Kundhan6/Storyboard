import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
from shots import *
S=Stage(64,64,1); S.hero(); o=bpy.data.objects['RBODY']; P=np.array([v.co for v in o.data.vertices]); print([m.name for m in o.data.materials]); 
for e in('REYE','REYE.001'): q=bpy.data.objects[e]; V=np.array([q.matrix_world@v.co for v in q.data.vertices]); print(e,V.mean(0).round(3),V.min(0).round(3),V.max(0).round(3))
k=(P[:,2]>1.12)&(P[:,0]>.05)&(np.abs(P[:,1])<.14); H=P[k]; print('head',H.min(0).round(3),H.max(0).round(3))
for z in np.arange(1.14,1.46,.02): q=H[(np.abs(H[:,2]-z)<.008)&(np.abs(H[:,1])<.02)]; print(round(z,2),q[:,0].max().round(3) if len(q) else None, end=' | ')
h=S.hairo.data; r=S.hz[0]; print('\nhair roots',r.shape,r.min(0).round(3),r.max(0).round(3)); print([m.name for m in h.materials])
sm=[m for m in o.data.materials if 'skin' in m.name.lower()]
