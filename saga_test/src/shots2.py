"""tower, garage, screens"""
from shots import *
from dragon import *
import fire as FI
COLD=np.array([.42,.78,1.]); SCR=np.array([.16,.52,.80])
def digits(txt):
    G={'0':'757','1':'262','2':'0'}; F={'0':(7,5,5,5,7),'1':(2,6,2,2,7),'2':(7,1,7,4,7),'3':(7,1,7,1,7),'4':(5,5,7,1,1),'5':(7,4,7,1,7),'6':(7,4,7,5,7),'7':(7,1,1,2,2),'8':(7,5,7,5,7),'9':(7,5,7,1,7)}; P=[]
    for i,c in enumerate(txt):
        for r,b in enumerate(F[c]):
            for k in range(3):
                if b>>(2-k)&1: P.append((i*4+k,-r))
    return np.array(P,float)
class XRay:
    """the dragon as data: dots, thin lines, a number on every dot. lives on the plane of a monitor, in metres"""
    def __init__(s,scale=1/190.,L=330.,seed=2):
        D=Dragon(L=L,ds=3.4,na=22,seed=seed,dense_head=.55); C=path([(0,0,0),(-34,0,3),(-80,0,24),(-140,0,18),(-200,0,-22),(-262,0,-20),(-330,0,14),(-390,0,8)]); P,c,sz,b,sd,ph,nr=D.place(C,0.,.34,jit=0.); s.P=np.stack([P[:,0],P[:,2]+P[:,1]*.16,P[:,1]*0],1)*scale; s.s=sd; s.ph=ph; s.b=b; s.L=L; s.sc=scale; s.C=C*scale; r=RNG(3); s.num=[('%04d'%q) for q in r.integers(0,9999,len(P))]
        # thin lines: neighbours along each row and along the spine
        from scipy.spatial import cKDTree
        t=cKDTree(P); pr=t.query_pairs(4.4,output_type='ndarray'); dl=np.linalg.norm(P[pr[:,0]]-P[pr[:,1]],axis=1); k=(dl>1.0)&(r.random(len(pr))<.42); s.ed=pr[k]; s.depth=P[:,1]
        q=np.arange(len(P)); s.lab=q[(r.random(len(q))<.9)&(np.abs(nr).sum(1)>0)&(s.depth<0)]; pts=[];own=[]
        for i in s.lab: g=digits(s.num[i]); pts.append(g); own.append(np.full(len(g),i))
        s.gp=np.vstack(pts); s.go=np.concatenate(own)
    def state(s,front,soft=6.):
        """0 = still theirs, 1 = his. front runs tail -> head"""
        d=s.s-front+(s.ph-.5)*soft*2.2; k=np.clip(d/1.2,0,1); fl=np.exp(-((d-1.)/2.0)**2); return k,fl
    def draw(s,im,ca,cb,front,gain=1.,labels=True,px=.0011,lines=1.,off=0.,wh=np.eye(3),org=np.zeros(3)):
        k,fl=s.state(front); col=COLD*(1-k[:,None])*.75+np.array([1.,.035,.012])*k[:,None]*1.35+np.array([1.,.75,.6])*fl[:,None]*2.2; far=np.where(s.depth<0,1.,.42); X=lambda q:org+q@wh.T
        a,b=s.ed.T; e=(col[a]+col[b])*.5*(np.minimum(far[a],far[b])*.24)[:,None]*lines; splat(im,X(s.P[a]),X(s.P[b]),e,px*.32,ca,cb if False else ca,gain=gain*np.linalg.norm(s.P[a]-s.P[b],axis=1).mean()/px*.55,minr=.45)
        P=X(s.P); splat(im,P,P,col*(far*(.6+.5*s.b)*(1+fl*1.5))[:,None],px,ca,ca,gain=gain*1.9,minr=.5)
        if labels: q=s.P[s.go]+np.concatenate([s.gp*px*.62+np.array([px*2.1,px*1.6]),np.zeros((len(s.gp),1))],1); splat(im,X(q),X(q),col[s.go]*.50,px*.27,ca,ca,gain=gain*2.0,minr=.38)
        return im
    def spine(s,x): S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.C,axis=0),axis=1))]; return np.array([np.interp(x*s.sc,S,s.C[:,0]),np.interp(x*s.sc,S,s.C[:,2]),0.])
def segs(im,ca,A,B,col,w,gain=1.): A,B=np.atleast_2d(A).astype(float),np.atleast_2d(B).astype(float); L=np.linalg.norm(A-B,axis=1); return splat(im,A,B,np.broadcast_to(col,(len(A),3))*(1+L/w*.4)[:,None],w,ca,ca,gain=gain,minr=.45)
_X=[None]
def xray():
    if _X[0] is None: _X[0]=XRay()
    return _X[0]
def crt(im,f,k=1.,seed=3):
    """monitor glass: faint smear, dust, a slow refresh bar"""
    H,W=im.shape[:2]; r=RNG(seed); base=np.array([.0045,.0085,.0150]); y=np.arange(H)[:,None]; bar=1+.10*np.sin((y/H*1.3-f*.021)*6.283); im+=base*bar[...,None]*k; return im
class S08(Shot):
    """macro on the monitor. the lock on the tail breaks, then the red runs from tail to head, dot by dot"""
    T0=17; n=109; fstop=5.6; noplate=True; ratio=1.5
    def front(s,f): return 334-376*ease(0,86,f-s.T0)**.92
    def camf(s,f):
        X=xray(); d0=.012*(1-min(f/s.T0,1.)); fr=max(s.front(f)*.86+22,-6)+18.*(1-ease(-6,22,f-s.T0)); f=max(f-s.T0,0.); p=X.spine(max(fr,0))+np.array([max(-fr,0)*X.sc+.02,-.005+.035*ease(50,90,f),0]); z=.44+.33*ease(44,92,f); loc=p+np.array([-.16+.10*f/92-d0,-.21+.07*f/92-d0,z]); return dict(loc=loc,tar=p+np.array([.03+.05*ease(40,92,f),.012,0]),lens=58.,up=(0,1.,0),roll=.16-.13*f/92,focus=float(np.linalg.norm(loc-p)))
    def lock(s,im,a,X,f):
        """forty pins around the tip of the tail. they turn, one by one, and it springs open"""
        red=np.array([1.,.04,.014]); wh=COLD; c0=X.spine(322.)[:2]+np.array([0,.002]); n=40; op=ease(10,18,f); aw=1-ease(18,34,f); th=np.arange(n)*2*np.pi/n+1.2
        if aw<=.01: return
        r0=.036+.055*ease(12,34,f)**1.5; rr=r0+.012*op*(np.arange(n)%2); tw=op*.9+.012*f; C=lambda t,r: np.stack([c0[0]+np.cos(t)*r,c0[1]+np.sin(t)*r,t*0],1); on=(np.arange(n)/n)<(f+1)/11.; col=np.where(on[:,None],red*1.25,wh*.62)*aw; hot=np.exp(-((np.arange(n)/n-(f+.5)/11.)*n/1.6)**2)[:,None]*np.array([1.,.7,.55])*1.6*aw; W=.0010
        segs(im,a,C(th+tw,rr),C(th+tw,rr+.0085),col+hot,W,1.1); t=np.linspace(0,2*np.pi*(1-.30*op),90)+1.2+op*1.5; R=lambda r,k,q:segs(im,a,C(t[:-1]*q,np.full(89,r)),C(t[1:]*q,np.full(89,r)),k,W*.55); R(r0-.006,(wh*(1-op)*.55+red*op*1.1)*aw,1.); R(r0+.0125,(wh*(1-op)*.30+red*op*.6)*aw,1.)
        u=np.arange(3)*2*np.pi/3+.5-op*1.7; segs(im,a,C(u,np.full(3,r0-.018-.010*op)),C(u,np.full(3,r0-.007)),(wh*(1-op)*.7+red*op*1.3)*aw,W*1.4)
        e=math.exp(-((f-13.5)/1.8)**2); th2=np.linspace(0,6.283,120); q=C(th2,np.full(120,r0+.004)); splat(im,q,q,np.broadcast_to(np.array([1.,.16,.07])*e*.20,(120,3)),.0055,a,a,gain=1.6)
    def comp(s,_,__,f):
        im=np.zeros((FH,FW,3)); a,b=s.shut(f); X=xray(); crt(im,f); g=np.arange(-2.6,.8,.12); G=np.arange(-1.2,1.2,.12)
        segs(im,a,np.stack([g,np.full(len(g),-1.2),g*0],1),np.stack([g,np.full(len(g),1.2),g*0],1),SCR*.045,.0006,1.); segs(im,a,np.stack([np.full(len(G),-2.6),G,G*0],1),np.stack([np.full(len(G),.8),G,G*0],1),SCR*.045,.0006,1.)
        g=f-s.T0; X.draw(im,a,b,s.front(f),gain=1.15-.86*ease(40,84,g),px=.00125-.00035*ease(44,84,g),lines=1-.3*ease(44,84,g)); s.lock(im,a,X,f)
        return finish(im,f,s.id,exp=1.35,bloom=.24,seed=8,hal=.08,vig=.5,gr=.026)
class S09(Shot):
    """the second screen. now the bridge listens to him: it opens as a drawing"""
    n=40; fstop=4.; noplate=True; ratio=1.5
    def camf(s,f): t=np.array([-.004+.012*f/44,.040,0]); loc=t+np.array([.16-.06*f/44,-.20,.60-.07*f/44]); return dict(loc=loc,tar=t,lens=42.,up=(0,1.,0),roll=-.07+.04*f/44,focus=float(np.linalg.norm(loc-t)))
    def comp(s,_,__,f):
        im=np.zeros((FH,FW,3)); a,b=s.shut(f); crt(im,f); go=ease(6,38,f); ang=math.radians(26)*go; W=.0011; red=np.array([1.,.04,.014]); wh=COLD; g=np.arange(-.9,.9,.06)
        segs(im,a,np.stack([g,np.full(len(g),-.5),g*0],1),np.stack([g,np.full(len(g),.6),g*0],1),SCR*.05,.0005); segs(im,a,np.stack([np.full(len(g),-.9),g,g*0],1),np.stack([np.full(len(g),.9),g,g*0],1),SCR*.05,.0005)
        A=[];B=[]; u=1/420.
        def L(p,q): A.append((*p,0));B.append((*q,0))
        for sg in(-1,1):
            h=np.array([sg*75.,0]); c,q=math.cos(ang),math.sin(ang); R=lambda x,y:tuple((h+np.array([-sg*(x*c-y*q),x*q+y*c]))*u)
            L(R(0,0),R(75,0)); L(R(0,-6),R(75,-2.6)); L(R(0,0),R(0,-6)); L(R(75,0),R(75,-2.6)); xs=np.linspace(0,75,15)
            for i in range(14): y0=-6+3.4*i/14; L(R(xs[i],0) if i%2 else R(xs[i],y0),R(xs[i+1],y0+.25) if i%2 else R(xs[i+1],0))
            for x0 in np.arange(-13,72,8.1):
                t=np.linspace(0,1,13); xx=x0+t*26; yy=11.5*(1-(x0+13)/75*.42)*4*t*(1-t)
                for i in range(12):
                    if 0<=xx[i] and xx[i+1]<=75: L(R(xx[i],yy[i]),R(xx[i+1],yy[i+1]))
            L((sg*76*u,-38*u),(sg*79*u,74*u)); L((sg*88*u,-38*u),(sg*85*u,68*u)); L((sg*79*u,74*u),(sg*85*u,68*u)); L((sg*88*u,0),(sg*300*u,0)); L((sg*88*u,-3*u),(sg*300*u,-3*u))
            for x in range(110,300,36): L((sg*x*u,-3*u),(sg*x*u,-30*u))
        nb=len(A); r=RNG(12)
        for sg in(-1,1):
            for j in range(9): L((sg*80*u,(72-j*3.2)*u),(sg*(104+j*22)*u,0))                 # stays
        nst=len(A); x=-360.
        while x<360: w=r.uniform(9,24); h=r.uniform(40,170)*(1.25-abs(x)/420); c_=r.uniform(-9,9); L((x*u,-30*u),(x*u,(h+c_)*u)); L((x*u,(h+c_)*u),((x+w)*u,(h-c_)*u)); L(((x+w)*u,(h-c_)*u),((x+w)*u,-30*u)); x+=w+r.uniform(3,20)   # the city behind, very faint
        ncity=len(A); k=np.clip((f-3)/4,0,1); col=wh*(1-k)*.55+red*k*.95; A=np.array(A);B=np.array(B); segs(im,a,A[:nb],B[:nb],col,W*.62,1.); segs(im,a,A[nb:nst],B[nb:nst],col*.30,W*.45,1.); segs(im,a,A[nst:],B[nst:],SCR*.16,W*.5,1.); dd=np.vstack([A[:nb],B[:nb]]); splat(im,dd,dd,np.broadcast_to(col*1.6,dd.shape),W*.9,a,a,gain=2.2,minr=.6)
        x=np.linspace(-.8,.8,90); y=-30*u+.0025*np.sin(x*60+f*.3); segs(im,a,np.stack([x[:-1],y[:-1],0*x[1:]],1),np.stack([x[1:],y[1:],0*x[1:]],1),SCR*.45,.0006)
        for i,(px,py) in enumerate([(-.075,-.040),(.050,-.040)]): g_=digits('%03d'%int(260*go)); q=np.concatenate([g_*.0032+np.array([px,py]),np.zeros((len(g_),1))],1); splat(im,q,q,np.broadcast_to(col,(len(q),3)),.0013,a,a,gain=1.5)
        return finish(im,f,s.id,exp=1.3,bloom=.24,seed=9,hal=.08,vig=.5,gr=.026)
REG={k[1:]:v for k,v in list(globals().items()) if k[0]=='S' and k[1:3].isdigit() and isinstance(v,type) and v.__module__==__name__}
