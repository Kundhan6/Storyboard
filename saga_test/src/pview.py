import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
import OpenEXR,numpy as np,cv2,post as PO
f=OpenEXR.File('/tmp/claude-0/s/470096366369/scratchpad/bake/pano.exr'); r={k:np.asarray(c.pixels,np.float32) for p in f.parts for k,c in p.channels.items()}; im=[v for v in r.values() if v.ndim==3][0][...,:3]; print(im.shape)
H,W=im.shape[:2]
def view(yaw,pitch,lens,w=1920,h=804):
    x,y=np.meshgrid((np.arange(w)-w/2)/(lens/36*w),-(np.arange(h)-h/2)/(lens/36*w)); c,s=np.cos(np.radians(pitch)),np.sin(np.radians(pitch)); fx=c-y*s; fz=s+y*c; fy=-x; a=np.radians(yaw); X=fx*np.cos(a)-fy*np.sin(a); Y=fx*np.sin(a)+fy*np.cos(a); n=np.sqrt(X*X+Y*Y+fz*fz); az=np.arctan2(Y,X); el=np.arcsin(fz/n); u=(.5-az/(2*np.pi))*W; v=(.5-el/np.pi)*H; return cv2.remap(im,((u)%W).astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
A=[PO.finish(view(*q),0,'',exp=1.8) for q in((0,14,24),(0,22,17),(180,5,24),(-90,6,28))]; cv2.imwrite('/tmp/claude-0/s/470096366369/scratchpad/out/a.jpg',cv2.resize(np.vstack(A),(1000,1675),interpolation=cv2.INTER_AREA),[1,90])
