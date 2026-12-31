import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
from allshots import REG; from scene import *
sh=REG['01'](); S=Stage(1280,536,12); sh.build(S); s=S.s; S.cam(sh.camf,0,sh.n,sh.fstop); s.render.use_motion_blur=True; set_exr(); s.render.filepath=ROOT+'/out/p2.exr'
s.render.resolution_percentage=8
F=[40]
def go(n,hair=True):
    F[0]+=1; t=time.time(); s.frame_set(F[0]); 
    if hair: sh.per(S,F[0])
    t1=time.time(); bpy.ops.render.render(write_still=True); print('PROF',n,'per',round(t1-t,2),'render',round(time.time()-t1,1),flush=True)
go('first tiny'); go('tiny'); go('tiny no hair update',False)
S.hairo.hide_render=True; go('hair hidden',False); go('hair hidden2',False)
for o in sh.cr[3:]: o.hide_render=True
go('3 cars',False); go('3 cars b',False)
for o in sh.cr: o.hide_render=True
go('0 cars',False); go('0 cars b',False)
s.render.use_motion_blur=False; go('no mb',False)
