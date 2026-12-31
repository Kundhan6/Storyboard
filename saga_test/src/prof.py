import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
from allshots import REG; from scene import *
sh=REG['01'](); S=Stage(1280,536,12); sh.build(S); s=S.s; S.cam(sh.camf,0,sh.n,sh.fstop); s.render.use_motion_blur=True; set_exr(); s.render.filepath=ROOT+'/out/p.exr'
def go(n,f):
    t=time.time(); s.frame_set(f); sh.per(S,f); t1=time.time(); bpy.ops.render.render(write_still=True); print('PROF',n,'per',round(t1-t,2),'render',round(time.time()-t1,1),flush=True)
import cycles
go('new',40); go('new2',41)
