"""volumetric fire and smoke, ray-marched. puffs = moving spheres eaten by turbulence"""
import numpy as np, math, cv2
from numba import njit,prange
_r=np.random.default_rng(77); LAT=_r.random((64,64,64)).astype(np.float32)
@njit(fastmath=True,inline='always')
def vn(L,x,y,z):
    xi=math.floor(x);yi=math.floor(y);zi=math.floor(z); fx=x-xi;fy=y-yi;fz=z-zi; fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);fz=fz*fz*(3-2*fz); a=int(xi)&63;b=int(yi)&63;c=int(zi)&63; A=(a+1)&63;B=(b+1)&63;C=(c+1)&63
    return ((L[a,b,c]*(1-fx)+L[A,b,c]*fx)*(1-fy)+(L[a,B,c]*(1-fx)+L[A,B,c]*fx)*fy)*(1-fz)+((L[a,b,C]*(1-fx)+L[A,b,C]*fx)*(1-fy)+(L[a,B,C]*(1-fx)+L[A,B,C]*fx)*fy)*fz
@njit(fastmath=True,inline='always')
def fbm(L,x,y,z,o):
    s=0.;a=.5
    for i in range(o): s+=a*abs(vn(L,x,y,z)*2-1); a*=.5; x=x*2.03+17.1;y=y*2.03+3.7;z=z*2.03+9.2
    return s
@njit(parallel=True,fastmath=True,cache=True)
def _march(L,loc,R,fp,W,H,x0,y0,x1,y1,st,C,rad,heat,dens,seed,rise,steps,octv,frq,lightdir,amb,sunc):
    h=(y1-y0)//st+1; w=(x1-x0)//st+1; out=np.zeros((h,w,4),np.float32); n=len(C)
    for j in prange(h):
        for i in range(w):
            px=x0+i*st; py=y0+j*st; dx=(px-W/2+.5)/fp; dy=-(py-H/2+.5)/fp; q=1./math.sqrt(dx*dx+dy*dy+1); d0=(R[0,0]*dx+R[0,1]*dy-R[0,2])*q; d1=(R[1,0]*dx+R[1,1]*dy-R[1,2])*q; d2=(R[2,0]*dx+R[2,1]*dy-R[2,2])*q
            tn=1e9;tf=-1.
            for k in range(n):
                ox=C[k,0]-loc[0];oy=C[k,1]-loc[1];oz=C[k,2]-loc[2]; b=ox*d0+oy*d1+oz*d2; c=ox*ox+oy*oy+oz*oz-b*b; r2=(rad[k]*1.25)**2
                if c<r2: s=math.sqrt(r2-c); tn=min(tn,b-s); tf=max(tf,b+s)
            if tf<=.05: out[j,i,3]=1.; continue
            tn=max(tn,.05); dt=(tf-tn)/steps; T=1.; cr=0.;cg=0.;cb=0.; jj=.06711056*px+.00583715*py; jj=52.9829189*(jj-math.floor(jj)); jit=jj-math.floor(jj)
            for s in range(steps):
                t=tn+(s+jit)*dt; x=loc[0]+d0*t;y=loc[1]+d1*t;z=loc[2]+d2*t; D=0.;Ht=0.
                for k in range(n):
                    ax=(x-C[k,0])/rad[k];ay=(y-C[k,1])/rad[k];az=(z-C[k,2])/rad[k]; rr=ax*ax+ay*ay+az*az
                    if rr>1.56: continue
                    f=fbm(L,ax*frq+seed[k],ay*frq+seed[k]*1.7,az*frq-rise[k],octv); e=1.-math.sqrt(rr)+(.42-f*1.75)*.95
                    if e>0: e=min(e*2.6,1.); D+=e*dens[k]; Ht=max(Ht,heat[k]*e*(1.25-1.9*f)*(1.15-.55*math.sqrt(rr)))
                if D>.002:
                    a=1-math.exp(-D*dt); h2=max(Ht,0.)
                    # black body: deep red -> orange -> pale yellow
                    er=h2**1.35*7.; eg=h2**2.35*3.1; eb=h2**3.9*.95; lit=.5+.5*(d0*lightdir[0]+d1*lightdir[1]+d2*lightdir[2])
                    cr+=T*a*(er+amb[0]+sunc[0]*lit);cg+=T*a*(eg+amb[1]+sunc[1]*lit);cb+=T*a*(eb+amb[2]+sunc[2]*lit); T*=1-a
                    if T<.01: break
            out[j,i,0]=cr;out[j,i,1]=cg;out[j,i,2]=cb;out[j,i,3]=T
    return out
def fire(im,cam,C,rad,heat,dens,seed,rise,mask=None,st=2,steps=36,octv=4,frq=2.1,amb=(.010,.013,.022),sunc=(0,0,0),lightdir=(0,0,1),gain=1.,fogt=1.):
    C=np.atleast_2d(np.asarray(C,float)); n=len(C); B=lambda v:np.broadcast_to(np.asarray(v,float),(n,)).copy(); rad,heat,dens,seed,rise=map(B,(rad,heat,dens,seed,rise)); x,y,d=cam.proj(C); k=(d>.5)&(rad>0)
    if not k.any(): return im
    C,rad,heat,dens,seed,rise,x,y,d=[q[k] for q in(C,rad,heat,dens,seed,rise,x,y,d)]; pr=rad*1.3*cam.fp/np.maximum(d,.5); x0=int(max(0,(x-pr).min()));x1=int(min(cam.W-1,(x+pr).max()));y0=int(max(0,(y-pr).min()));y1=int(min(cam.H-1,(y+pr).max()))
    if x1<=x0+2 or y1<=y0+2: return im
    dens=dens/rad*3.2
    o=_march(LAT,cam.loc,cam.rot,cam.fp,cam.W,cam.H,x0,y0,x1,y1,st,C,rad,heat,dens,seed,rise,steps,octv,frq,np.array(lightdir,float),np.array(amb,float),np.array(sunc,float)); h,w=y1-y0+1,x1-x0+1
    if st>1: o=cv2.resize(o,(o.shape[1]*st,o.shape[0]*st),interpolation=cv2.INTER_CUBIC)[:h,:w]; o=cv2.GaussianBlur(o,(0,0),st*.62); h,w=o.shape[:2]; o[...,:3]=np.maximum(o[...,:3],0); o[...,3]=np.clip(o[...,3],0,1)
    m=mask[y0:y0+h,x0:x0+w,None] if mask is not None else 1.; T=1-(1-o[...,3:])*m*(.25+.75*fogt); im[y0:y0+h,x0:x0+w]=im[y0:y0+h,x0:x0+w]*T+o[...,:3]*m*gain*fogt; return im
