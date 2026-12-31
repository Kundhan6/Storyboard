import sys,argparse,os; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
a=argparse.ArgumentParser(); a.add_argument('id'); a.add_argument('--f',type=int,nargs='*'); a.add_argument('--test',action='store_true'); a.add_argument('--force',action='store_true'); A=a.parse_args()
import cv2; from allshots import REG; import post as PO; R=PO.os if hasattr(PO,'os') else None
ROOT='/tmp/claude-0/s/470096366369/scratchpad'; sh=REG[A.id](); d=ROOT+('/test/' if A.test else '/plates/')+A.id; o=ROOT+('/test/' if A.test else '/frames/')+A.id; os.makedirs(o,exist_ok=True)
for f in (A.f if A.f else range(sh.n)):
    p=f'{d}/{0 if getattr(sh,"static",False) else f:04d}.exr'; q=f'{o}/{f:04d}.png'
    if (not os.path.exists(p) and not getattr(sh,'noplate',False)) or (os.path.exists(q) and not A.test and not A.force): continue
    im,fg=PO.load(p) if not getattr(sh,'noplate',False) else (None,None); r=sh.comp(im,fg,f); cv2.imwrite(q+'.tmp.png',r,[cv2.IMWRITE_PNG_COMPRESSION,2]); os.replace(q+'.tmp.png',q)
