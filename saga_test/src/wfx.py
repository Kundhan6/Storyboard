"""water in post: what the splats and the fire look like in the waves"""
import numpy as np,cv2,math
ZW=-30.
_N=None
def _noise():
    global _N
    if _N is None:
        r=np.random.default_rng(21); n=1024; a=np.zeros((n,n),np.float32); fx=np.fft.fftfreq(n)[:,None]*n; fy=np.fft.fftfreq(n)[None]*n; k=np.hypot(fx,fy); k[0,0]=1; amp=(k>6)*(k<170)*k**-1.15; ph=r.random((n,n))*6.283; a=np.fft.ifft2(amp*np.exp(1j*ph)).real; a=(a-a.mean())/a.std(); gx=np.roll(a,-1,1)-np.roll(a,1,1); gy=np.roll(a,-1,0)-np.roll(a,1,0); _N=((gx/gx.std()).astype(np.float32),(gy/gy.std()).astype(np.float32))
    return _N
def ground(cam,z=ZW):
    x,y=np.meshgrid((np.arange(cam.W)-cam.W/2+.5)/cam.fp,-(np.arange(cam.H)-cam.H/2+.5)/cam.fp); D=np.stack([x,y,-np.ones_like(x)],-1)@cam.rot.T; t=np.where(D[...,2]<-1e-4,(z-cam.loc[2])/np.minimum(D[...,2],-1e-4),1e5); return cam.loc[0]+D[...,0]*t,cam.loc[1]+D[...,1]*t,t*np.linalg.norm(D,axis=-1),D
def reflect(layer,cam,t,mask,slope=.035,k=.55,tile=150.,n=7,seed=0):
    """layer: image of the mirrored lights seen by the same lens. the waves tear it into stripes"""
    X,Y,d,D=ground(cam); gx,gy=_noise(); S=1024/tile; a=math.atan2(cam.rot[1,2],cam.rot[0,2]); out=np.zeros((cam.H,cam.W,3),np.float32); L=layer.astype(np.float32); xx,yy=np.meshgrid(np.arange(cam.W,dtype=np.float32),np.arange(cam.H,dtype=np.float32)); el=np.arcsin(np.clip(-D[...,2]/np.linalg.norm(D,axis=-1),0,1)); fade=np.clip(1.6-d*cam.fp**-1*2.2,.35,1.)
    smp=lambda g,u,v:cv2.remap(g,((u*S)%1023).astype(np.float32),((v*S)%1023).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    s1=smp(gy,X+t*1.5,Y+t*.9)+.8*smp(gx,X*2.3-t*2.1,Y*2.3+t*1.3)+.55*smp(gy,X*.31+t*.5,Y*.31-t*.4); s2=smp(gx,X-t*1.1,Y+t*1.2)+.7*smp(gy,X*2.1+t*1.7,Y*2.1)
    r=np.random.default_rng(3+seed)
    for i in range(n):
        q=(i-(n-1)/2)/(n-1)*2 if n>1 else 0.; dy=(s1*slope+q*slope*1.25)*2*cam.fp; dx=(s2*slope*.8+r.normal()*slope*.3)*2*cam.fp*np.sin(el); out+=cv2.remap(L,(xx+dx).astype(np.float32),(yy+dy).astype(np.float32),cv2.INTER_LINEAR,borderValue=(0,0,0))/n
    F=.04+.96*(1-np.sin(np.clip(el,0,1.5)))**5; F=np.clip(F*1.25,.05,.9); return out*(F*k*mask)[...,None]
def horizon(cam):
    D=ground(cam)[3][...,2]; c=D[:,cam.W//2]; return int(np.argmax(c<0))
def nearsteel(fg,hy):
    """what stands in front of the water: below the waterline the plate marks the water too, so take the columns just above it"""
    f=np.clip(fg if fg.ndim==2 else fg[...,0],0,1).copy(); f[hy:]=np.median(f[max(hy-40,0):max(hy-6,1)],0)[None]; return f
def citywater(im,cam,fg,t,k=1.5,slope=.12,thr=.05,sat=1.35,mask=None):
    """the signs of the finished picture, folded down at the waterline and torn into long stripes by the waves"""
    hy=horizon(cam); F2=fg if fg.ndim==2 else fg[...,0]; up=im[:hy]*(1-np.clip(F2[:hy],0,1))[...,None]; l=up.max(-1,keepdims=True); e=up*np.clip((l-thr)/(thr*2.5),0,1); g=e.mean(-1,keepdims=True); e=np.clip(g+(e-g)*sat,0,1.6)
    L=np.zeros((max(cam.H,hy*2),cam.W,3),np.float32); L[hy:hy*2]=e[::-1]; L=cv2.GaussianBlur(L,(0,0),2.2); X,Y,d,D=ground(cam); m=((D[...,2]<-1e-3)*(1-cv2.GaussianBlur(nearsteel(fg,hy).astype(np.float32),(0,0),1.2))).astype(np.float64)
    if mask is not None: m=(D[...,2]<-1e-3)*np.clip(mask if mask.ndim==2 else mask[...,0],0,1)
    return im+reflect(L,cam,t,m,slope=slope,k=k,n=9)
def lowfog(im,cam,fg,t,col=(.052,.062,.105),up=70.,dn=26.,k=.6,seed=3):
    """a thin sheet of fog that lies on the water, behind the near steel"""
    hy=horizon(cam); y=np.arange(cam.H)[:,None]-hy; r=np.random.default_rng(seed); n=__import__('scipy.ndimage',fromlist=['x']).gaussian_filter(r.normal(size=(64,512)),5.,mode='wrap').astype(np.float32); n=(n-n.min())/np.ptp(n); xx,yy=np.meshgrid(np.arange(cam.W,dtype=np.float32),np.arange(cam.H,dtype=np.float32)); n=cv2.remap(n,((xx*.11+t*1.3)%511).astype(np.float32),np.clip((yy-hy)*.10+32,0,63).astype(np.float32),cv2.INTER_LINEAR)
    h=up*(.45+1.1*n); a=np.where(y<0,np.exp(-(y/h)**2),np.exp(-(y/dn)**2))*k*(.55+.6*n); f=nearsteel(fg,hy); a=(a*(1-.86*f))[...,None]; return im*(1-a)+np.array(col)*a
def mirror(P,z=ZW): Q=P.copy(); Q[:,2]=2*z-Q[:,2]; return Q
