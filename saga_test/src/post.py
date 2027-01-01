import numpy as np, cv2, math
from numba import njit, prange
FW,FH=1920,804
@njit(parallel=True,fastmath=True,cache=True)
def _splat(img,x0,y0,x1,y1,sig,disc,rx,col,mask,usem,H,W):
    n=len(x0); nb=8
    for b in prange(nb):
        r0=b*H//nb; r1=(b+1)*H//nb
        for i in range(n):
            if disc[i]>0.: ext=disc[i]+1.5; ex=ext
            else: ext=3.2*sig[i]; ex=ext
            ya=max(r0,int(math.floor(min(y0[i],y1[i])-ext))); yb=min(r1-1,int(math.ceil(max(y0[i],y1[i])+ext)))
            if ya>yb: continue
            xa=max(0,int(math.floor(min(x0[i],x1[i])-ex))); xb=min(W-1,int(math.ceil(max(x0[i],x1[i])+ex)))
            if xa>xb: continue
            dx=x1[i]-x0[i]; dy=y1[i]-y0[i]; L2=dx*dx+dy*dy; L=math.sqrt(L2)
            if disc[i]>0.:
                R=disc[i]; norm=1./(3.14159*R*R*rx+2*R*L+1e-6)
                for y in range(ya,yb+1):
                    for x in range(xa,xb+1):
                        if L2>1e-6: t=((x-x0[i])*dx+(y-y0[i])*dy)/L2; t=0. if t<0 else (1. if t>1 else t)
                        else: t=0.
                        ddx=(x-x0[i]-t*dx)/rx; ddy=y-y0[i]-t*dy; d=math.sqrt(ddx*ddx+ddy*ddy); a=R-d+.5
                        if a<=0: continue
                        if a>1: a=1.
                        a*=(.72+.5*(d/R)**4)*norm
                        if usem: a*=mask[y,x]
                        img[y,x,0]+=a*col[i,0];img[y,x,1]+=a*col[i,1];img[y,x,2]+=a*col[i,2]
            else:
                s=sig[i]; k=-.5/(s*s); norm=1./(6.2832*s*s+2.5066*s*L)
                for y in range(ya,yb+1):
                    for x in range(xa,xb+1):
                        if L2>1e-6: t=((x-x0[i])*dx+(y-y0[i])*dy)/L2; t=0. if t<0 else (1. if t>1 else t)
                        else: t=0.
                        ddx=x-x0[i]-t*dx; ddy=y-y0[i]-t*dy; a=math.exp(k*(ddx*ddx+ddy*ddy))*norm
                        if usem: a*=mask[y,x]
                        img[y,x,0]+=a*col[i,0];img[y,x,1]+=a*col[i,1];img[y,x,2]+=a*col[i,2]
class Cam:
    """same camera as in Blender: loc, 3x3 rotation (camera looks along -z), lens mm on 36 mm width"""
    def __init__(s,loc,rot,lens,f=None,focus=10.,W=FW,H=FH,ratio=1.6): s.loc=np.asarray(loc,float);s.rot=np.asarray(rot,float);s.lens=lens;s.f=f;s.focus=focus;s.W=W;s.H=H;s.fp=lens/36.*W;s.ratio=ratio;s.cy=H/2
    def tall(s,k):
        import copy
        c=copy.copy(s); c.H=int(s.H*k); return c
    def proj(s,P):
        q=(P-s.loc)@s.rot; d=-q[:,2]; dd=np.maximum(d,1e-3); return s.W/2+q[:,0]/dd*s.fp-.5, s.cy-q[:,1]/dd*s.fp-.5, d
    def coc(s,d):
        if not s.f: return np.zeros_like(d)
        A=s.lens/1000./s.f; return np.abs(d-s.focus)/np.maximum(d,1e-3)*A*(s.lens/1000.)/max(s.focus-s.lens/1000.,1e-3)/.036*s.W/2      # radius px
def fogT(P,loc,rho=.0021,H=48.,base=.00030,z0=-30.,amount=1.,**k):
    d=np.linalg.norm(P-loc,axis=1); zc=loc[2]; zz=np.maximum(P[:,2],z0); ea=math.exp(-(zc-z0)/H); eb=np.exp(-(zz-z0)/H); dz=(zz-zc)/H; dz=np.where(np.abs(dz)<.02,.02*np.where(dz<0,-1,1),dz); return np.exp(-amount*d*(rho*np.abs((ea-eb)/dz)*1.0+base))
def splat(img,P0,P1,col,size,cam0,cam1,fog=None,mask=None,minr=.62,near=.15,gain=1.,maxsig=60.,vis=None,wmin=None):
    """P0,P1: positions at shutter open/close"""
    x0,y0,d0=cam0.proj(P0); x1,y1,d1=cam1.proj(P1); k=(d0>near)&(d1>near); m=300; k&=(np.maximum(x0,x1)>-m)&(np.minimum(x0,x1)<cam0.W+m)&(np.maximum(y0,y1)>-m)&(np.minimum(y0,y1)<cam0.H+m)
    if vis is not None: k&=vis
    if not k.any(): return img
    x0,y0,x1,y1,d=x0[k],y0[k],x1[k],y1[k],(d0[k]+d1[k])/2; c=np.asarray(col)[k]; sz=np.broadcast_to(size,(len(P0),))[k]; r=sz*cam0.fp/d; rr=np.clip(r,minr,maxsig); coc=cam0.coc(d); fl=rr*rr*6.2832*gain
    T=fogT(((P0+P1)/2)[k],cam0.loc,**fog) if fog else 1.; c=c*(fl*T)[:,None]; disc=np.where(coc>1.6*rr,np.hypot(coc,rr),0.); sig=np.hypot(rr*.75,coc*.5)
    # clamp streak length for sanity
    _splat(img,x0,y0,x1,y1,sig.astype(np.float64),disc.astype(np.float64),1./cam0.ratio if cam0.f else 1.,c.astype(np.float64),(mask if mask is not None else np.ones((1,1))).astype(np.float64),mask is not None,cam0.H,cam0.W); return img
def blur(a,s):
    f=1
    while s/f>6: f*=2
    if f>1: b=cv2.resize(a,(max(2,a.shape[1]//f),max(2,a.shape[0]//f)),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur(b,(0,0),s/f,borderType=cv2.BORDER_REPLICATE); return cv2.resize(b,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(a,(0,0),s,borderType=cv2.BORDER_REPLICATE)
_g={}
def grain(fr,H,W,seed=0):
    r=np.random.default_rng(1000*seed+fr); n=r.standard_normal((H,W,3)).astype(np.float32); a=cv2.GaussianBlur(n,(0,0),.62)*1.9; b=cv2.GaussianBlur(n[:,:,::-1].copy(),(0,0),1.5)*3.4; g=a*.75+b*.35; l=g.mean(2,keepdims=True); return l*.8+g*.35
def finish(img,fr=0,shot='',exp=1.,bloom=.16,streak=.02,hal=.05,vig=.30,sat=1.04,tint=(1.,1.,1.),lift=(.0045,.0085,.0145),gr=.020,soft=.55,contrast=1.06,label=True,seed=0,fade=1.,bloomcap=40.):
    """lens, film, print"""
    H,W=img.shape[:2]; x=np.maximum(img.astype(np.float32),0)*exp; hi=np.minimum(x,bloomcap)
    B=blur(hi,3.5)*.34+blur(hi,11)*.27+blur(hi,34)*.22+blur(hi,95)*.17; x=x*(1-bloom)+B*bloom
    if streak: # anamorphic glass: only real lamps leave a line
        br=np.maximum(hi-2.5,0); s=cv2.resize(br,(W//4,H//4),interpolation=cv2.INTER_AREA); s=cv2.GaussianBlur(s,(0,0),sigmaX=70,sigmaY=.8); s=cv2.resize(s,(W,H)); w=np.clip((s[...,:1]-s[...,2:])/(s[...,:1]+1e-6),0,1); x+=s*streak*((1-w)*np.array([.45,.75,1.25],np.float32)+w*np.array([.95,.42,.60],np.float32))*3
    if hal: h=blur(np.maximum(hi-.8,0),7.)-0; x+=h*hal*np.array([1.,.22,.05],np.float32)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r2=((xx-W/2)/(W/2))**2+((yy-H/2)/(W/2))**2
    if soft: s=blur(x,2.0); k=np.clip((r2-.22)*1.2,0,1)[...,None]*soft; x=x*(1-k)+s*k
    x*=(1-vig*np.clip(r2/1.17,0,1)**1.1)[...,None]; x*=np.array(tint,np.float32)
    l=(x@np.array([.25,.62,.13],np.float32))[...,None]; x=np.maximum(l+(x-l)*sat,0)
    T=lambda v:(v*(1.45*v+.06))/(v*(1.35*v+.72)+.055)                      # toe + shoulder
    n=x.max(2,keepdims=True)+1e-6; t=T(n); a=x/n*t; a=a+(1-a)*np.clip(t-.80,0,1)**2*4.2*.55; b=T(x); y=np.clip(a*.62+b*.38,0,1)
    y=y*(1-np.array(lift,np.float32))+np.array(lift,np.float32); y*=fade; s=np.where(y<=.0031308,12.92*y,1.055*np.power(np.maximum(y,1e-6),1/2.4)-.055)
    s=np.clip(.36+(s-.36)*contrast,0,1) if contrast!=1 else s
    if gr: lum=s.mean(2,keepdims=True); s=s+grain(fr,H,W,seed)*gr*(.55+1.0*np.sqrt(np.clip(lum,0,1)))*(1-.55*lum)
    o=(np.clip(s,0,1)*255+.5).astype(np.uint8)[:,:,::-1].copy()
    if label and shot: put_label(o,shot)
    return o
ORDER=['01','02','03','04','05','30','06','07','08','09','10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26']
def put_label(o,txt):
    txt='%02d'%(ORDER.index(txt)+1) if txt in ORDER else txt
    H,W=o.shape[:2]; m=np.zeros((H,W),np.uint8); cv2.putText(m,txt,(34,H-28),cv2.FONT_HERSHEY_SIMPLEX,.62,255,1,cv2.LINE_AA); y0,x1=H-70,120; k=m[y0:,:x1].astype(np.float32)/255; bg=cv2.GaussianBlur(o[y0:,:x1].astype(np.float32).mean(2)/255,(0,0),8); sh=np.clip(cv2.GaussianBlur(k,(0,0),5)*5.,0,1)*(.45+.42*np.clip((bg-.30)/.25,0,1)); r=o[y0:,:x1].astype(np.float32)*(1-sh[...,None]); r=r*(1-.72*k[...,None])+225*.72*k[...,None]; o[y0:,:x1]=np.clip(r,0,255).astype(np.uint8)
def load(path,W=FW,H=FH):
    import OpenEXR
    f=OpenEXR.File(path); r={}
    for p in f.parts:
        for k,c in p.channels.items(): r[k]=np.asarray(c.pixels,np.float32)
    im=[v for k,v in r.items() if k.endswith('Combined')][0][...,:3]; fg=[v for k,v in r.items() if '.fg' in k]; fg=fg[0] if fg else np.zeros(im.shape[:2],np.float32)
    im=np.nan_to_num(im,nan=0,posinf=50,neginf=0)
    if im.shape[1]!=W:
        l=np.log1p(np.maximum(im,0)); l=cv2.resize(l,(W,H),interpolation=cv2.INTER_CUBIC); s=cv2.GaussianBlur(l,(0,0),1.3); l=np.maximum(l+(l-s)*.45,0); im=np.expm1(l); fg=np.clip(cv2.resize(fg,(W,H),interpolation=cv2.INTER_LINEAR),0,1)
    return im,fg
def lookat(loc,tar,roll=0,up=(0,0,1.)):
    d=np.asarray(tar,float)-np.asarray(loc,float); d/=np.linalg.norm(d); x=np.cross(d,up); x/=np.linalg.norm(x); y=np.cross(x,d); R=np.stack([x,y,-d],1); c,s=math.cos(roll),math.sin(roll); return R@np.array([[c,-s,0],[s,c,0],[0,0,1]])
