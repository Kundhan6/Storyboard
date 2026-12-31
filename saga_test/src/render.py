import sys,argparse; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
a=argparse.ArgumentParser(); a.add_argument('id'); a.add_argument('--f',type=int,nargs='*'); a.add_argument('--scale',type=float,default=1.); a.add_argument('--spp',type=int); a.add_argument('--test',action='store_true'); a.add_argument('--thr',type=int,default=0); A=a.parse_args()
import importlib,time,os; from allshots import REG; from scene import *
sh=REG[A.id](); W,H=sh.res; W=int(W*A.scale)//2*2; H=int(H*A.scale)//2*2; S=Stage(W,H,A.spp or (sh.spp if getattr(sh,'static',False) else max(14 if (sh.fstop or 9)<=2.8 else 10,round(sh.spp*.55)))); t0=time.time(); sh.build(S); s=S.s
if sh.fstop is not None or not hasattr(S,'co'): S.cam(sh.camf,0,sh.n,sh.fstop,ratio=sh.ratio)
S.co.data.clip_start=sh.clip; s.render.use_motion_blur=True; s.render.motion_blur_shutter=sh.shutter; s.render.motion_blur_position='CENTER'
if A.thr: s.render.threads_mode='FIXED'; s.render.threads=A.thr
if hasattr(sh,'fogset'): setfog(**sh.fogset)
d=ROOT+('/test/' if A.test else '/plates/')+A.id; os.makedirs(d,exist_ok=True); fr=[0] if getattr(sh,'static',False) else (A.f if A.f else range(sh.n)); print('built',round(time.time()-t0,1),flush=True)
for f in fr:
    p=f'{d}/{f:04d}.exr'
    if os.path.exists(p) and not A.test: continue
    lock=p+'.lock'
    if not A.test:
        try: os.close(os.open(lock,os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
    t=time.time(); s.frame_set(f); sh.per(S,f); k=sh.camf(f); setfog(zcam=float(k['loc'][2])); set_exr(); s.render.filepath=p[:-4]+'.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(p[:-4]+'.tmp.exr',p)
    if os.path.exists(lock): os.remove(lock)
    print('FRAME',A.id,f,round(time.time()-t,1),flush=True)
