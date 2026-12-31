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
def mirror(P,z=ZW): Q=P.copy(); Q[:,2]=2*z-Q[:,2]; return Q
