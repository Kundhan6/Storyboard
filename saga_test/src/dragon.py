"""The Voss dragon: a formation of separate drones. every drone = one light. no skin, no surface."""
import numpy as np, math
R0=13.0; HL=30.0          # body radius, head length (m)
RED=np.array([1.,.026,.010]); HOT=np.array([1.,.085,.022]); DEEP=np.array([.55,.008,.012]); BLUE=np.array([.030,.20,1.]); ICE=np.array([.30,.62,1.])
def _i(x,xs,ys): return np.interp(x,xs,ys)
class Dragon:
    def __init__(s,L=760.,ds=1.18,na=56,seed=1,dense_head=1.0):
        rg=np.random.default_rng(seed); s.L=L; s.rg=rg; A=[]     # columns: s, a(side), b(up), kind, r,g,b, size, bright, phase
        def add(sv,a,b,kind,col,size,br):
            n=len(sv); q=np.zeros((n,11)); q[:,10]={0:1,1:-1,2:0}[kind]; q[:,0]=sv;q[:,1]=a;q[:,2]=b;q[:,3]=kind;q[:,4:7]=col;q[:,7]=size;q[:,8]=br;q[:,9]=rg.random(n); A.append(q)
        s.rad=lambda x: R0*_i(x,[0,12,40,L*.30,L*.6,L*.85,L-20,L],[.86,.84,.93,1.,.92,.60,.24,.05])
        # ---- body: scales in staggered rows
        rows=np.arange(2.,L,ds)
        for i,x in enumerate(rows):
            r=s.rad(x); n=max(8,int(na*(r/R0)**.8)); th=(np.arange(n)+.5*(i%2))*2*np.pi/n
            scale=1+.055*np.where(i%5==0,1,0)                                   # every fourth row lifts: the scale edge
            top=np.sin(th); edge=(i%5==0); br=np.where(edge,1.5,.55)*(.75+.45*np.clip(top,-.4,1))*rg.uniform(.75,1.15,n)
            col=np.where((rg.random(n)<.16)[:,None],HOT,RED); col=np.where((top<-.55)[:,None],DEEP*1.1,col); bl=rg.random(n)<.035; col=np.where(bl[:,None],BLUE,col)
            add(np.full(n,x)+rg.normal(0,.10,n),np.cos(th)*r*scale,np.sin(th)*r*scale*.94,0,col,.12,br)
        # ---- cold blue ribs, inside
        for x in np.arange(9.,L*.93,9.5):
            r=s.rad(x)*.86; n=int(56*r/R0)+8; th=np.arange(n)*2*np.pi/n
            for k,dx in enumerate((-.45,.45)): add(x+dx+1.4*np.cos(th*2)*0+(np.sin(th)<-.2)*0,np.cos(th)*r,np.sin(th)*r*.94,1,np.where((rg.random(n)<.35)[:,None],ICE*.8,BLUE),.125,np.full(n,.95))
        # ---- dorsal fins
        for x in np.arange(16.,L*.95,6.2):
            r=s.rad(x); H=r*.62*(.8+.25*math.sin(x*.13)); m=6
            for j in range(m):
                q=j/(m-1); w=int(5*(1-q))+1; xx=x+q*4.2+np.linspace(0,3.6*(1-q),w); add(xx,rg.normal(0,.12,w),np.full(w,r*.98+q*H),2,HOT*(1-q)+BLUE*q if q>.6 else HOT,.17,1.2+.5*q)
        # side line
        for sg in(-1,1):
            x=np.arange(6.,L*.95,1.1); r=s.rad(x); add(x,sg*r*1.05,r*.05+.25*np.sin(x*.4),2,HOT,.15,1.0)
        s.body=np.vstack(A)
        # ================= head (local: f forward, y side, z up), jaw flag 1 = lower jaw
        Hd=[]
        def ah(f,y,z,jaw,col,size,br,face=0):
            f,y,z=np.broadcast_arrays(*[np.atleast_1d(np.asarray(q,float)) for q in(f,y,z)]); n=len(f); q=np.zeros((n,11)); q[:,10]=face; q[:,0]=f;q[:,1]=y;q[:,2]=z;q[:,3]=jaw;q[:,4:7]=col;q[:,7]=size;q[:,8]=br;q[:,9]=rg.random(n); Hd.append(q)
        U=[0,.12,.28,.42,.55,.70,.85,.94,1.]
        W=lambda u:R0*_i(u,U,[.86,.98,1.02,.84,.62,.50,.46,.42,.26]); H=lambda u:R0*_i(u,U,[.84,.92,.98,.84,.52,.40,.40,.44,.22])
        nu=int(52*dense_head)
        for i in range(nu):
            u=(i+.5)/nu; w,h=W(u),H(u); n=int((w+h)*3.1*dense_head)+8; v=(np.arange(n)+.5*(i%2))/n*np.pi; y=np.cos(v)*w; z=np.abs(np.sin(v))**.85*h
            # brow ridge + eye hollow (no glowing eyes: the eyes are holes in the light)
            ey=np.hypot((u-.455)*HL/2.7,(np.abs(y)-w*.80)/2.1+0*(z)); ez=np.hypot((u-.455)*HL/2.9,(z-h*.55)/2.0); hole=(ez<1.)&(np.abs(y)>w*.45); rim=(ez>=1.)&(ez<1.35)&(np.abs(y)>w*.45)
            edge=(i%3==0); br=np.where(edge,1.25,.6)*(.7+.5*np.sin(v)); br=np.where(rim,2.4,br); col=np.where((rg.random(n)<.2)[:,None],HOT,RED); col=np.where(rim[:,None],HOT,col); k=~hole
            ah(u*HL,y[k],z[k]+R0*.02,0,col[k],.15,br[k],1)
            # palate: rows and rows
            if i%2==0 and u<.96: n=int(w*2.0); q=np.linspace(-1,1,n); ah(u*HL,q*w*.93,R0*(.05+.17*(1-q*q)),0,HOT if i%4==0 else BLUE*.9,.15,.95,-1)
            if u<.93:
                h2=R0*_i(u,[0,.3,.6,.9,1],[.70,.46,.32,.26,.16]); w2=W(u)*.93; n=int((w2+h2)*2.6*dense_head)+6; v=(np.arange(n)+.5*(i%2))/n*np.pi; ah(u*HL,np.cos(v)*w2,-np.abs(np.sin(v))**.85*h2,1,np.where((rg.random(n)<.2)[:,None],HOT,RED),.15,np.where(edge,1.15,.55),1)
                if i%2==0: n=int(w2*2.0); q=np.linspace(-1,1,n); ah(u*HL,q*w2*.90,-R0*(.02+.12*(1-q*q)),1,HOT if i%4==0 else BLUE*.9,.15,.85,-1)
        # lips: continuous bright edge
        for jaw,z0,um in((0,0.,1.),(1,-.0,.93)):
            u=np.linspace(.10,um,int(95*dense_head)); 
            for sg in(-1,1): ah(u*HL,sg*W(u)*(1. if not jaw else .93),z0,jaw,HOT,.17,1.8)
        q=np.linspace(-1,1,15); ah(HL*(1.0+.012*(1-q*q)),q*W(1.),0,0,HOT,.17,1.8); ah(HL*(.93+.03*(1-q*q)),q*W(.93)*.93,0,1,HOT,.17,1.8)
        # teeth
        def tooth(u,sg,Ln,jaw,wd=.42):
            y0=sg*W(u)*(.96 if not jaw else .90); d=-1 if not jaw else 1; m=int(5+Ln*2.6)
            for j in range(m):
                q=j/(m-1); w=wd*(1-q)*Ln*.42+.02; k=max(1,int(5*(1-q)+.5)); a=np.arange(k)*2*np.pi/k; ah(u*HL+np.cos(a)*w-q*q*Ln*.20,y0+np.sin(a)*w-sg*q*.12*Ln,d*q*Ln,jaw,ICE*(.5+.5*q)+HOT*.10,.13,1.0+.7*q)
        for sg in(-1,1):
            for u in np.linspace(.36,.86,11): tooth(u,sg,1.9+.7*math.sin(u*40),0)
            for u in np.linspace(.36,.80,10): tooth(u,sg,1.7+.6*math.cos(u*37),1)
            tooth(.955,sg,5.6,0,.34); tooth(.70,sg,3.6,0,.36); tooth(.885,sg,4.9,1,.34); tooth(.62,sg,3.0,1,.36)
        for q in np.linspace(-.72,.72,6): 
            y=q*W(.99); m=6
            for j in range(m): t=j/(m-1); ah(HL*.99,y,-t*2.0,0,ICE*.8,.13,1.3); ah(HL*.92,y,t*1.8,1,ICE*.8,.13,1.2)
        # nostrils, brow, crest lines
        for sg in(-1,1):
            a=np.linspace(0,2*np.pi,16); ah(HL*(.93+.028*np.cos(a)),sg*(W(.93)*.55+.75*np.sin(a)),H(.93)*1.03,0,HOT,.15,1.6)
            u=np.linspace(.22,.66,44); br=np.exp(-((u-.42)/.12)**2); ah(u*HL,sg*W(u)*(.72-.12*(u-.4)),H(u)*(.80+.28*br),0,HOT,.18,2.0); ah(u*HL,sg*W(u)*(.66-.12*(u-.4)),H(u)*(.86+.28*br),0,HOT,.16,1.4)
            for k in range(3): u=np.linspace(.02,.60-.1*k,46); ah(u*HL,sg*W(u)*(.90-.02*k),H(u)*(.20+.13*k)+.4*np.sin(u*16+k),0,RED if k else HOT,.15,1.1)
        s.head=np.vstack(Hd)
        # ---- strands: horns, mane, whiskers, beard. (root, dir, length, ...) evaluated in time
        s.str=[]
        def strand(root,dirs,Ln,n,th,wave,col0,col1,br,jaw=0,ph=0.,multi=1):
            for j in range(multi): a=2*np.pi*j/max(multi,1); s.str.append(dict(root=np.array(root,float),dirs=np.array(dirs,float),L=Ln,n=n,th=th if multi>1 else 0,a=a,wave=wave,c0=np.array(col0),c1=np.array(col1),br=br,jaw=jaw,ph=ph))
        for sg in(-1,1):
            strand((HL*.17,sg*R0*.42,R0*.93),[(-.55,sg*.25,.95),(-1.,sg*.42,.45),(-1.,sg*.10,.55)],R0*2.05,46,1.15,0.,HOT,ICE,1.9,multi=5)
            strand((HL*.27,sg*R0*.72,R0*.70),[(-.6,sg*.8,.45),(-1.,sg*.5,.25),(-1.,sg*.1,.35)],R0*1.15,26,.65,0.,HOT,BLUE,1.5,multi=3)
            strand((HL*.95,sg*R0*.24,R0*.22),[(.45,sg*1.,.35),(-.4,sg*.9,.25),(-1.,sg*.25,-.05),(-1.,sg*.05,.0)],R0*4.6,120,0,3.4,HOT,DEEP,1.4,ph=sg)
            strand((HL*.97,sg*R0*.18,R0*.10),[(.5,sg*.8,-.4),(-.5,sg*.7,-.5),(-1.,sg*.15,-.1)],R0*2.5,64,0,2.2,HOT,RED,1.2,ph=sg*2.)
        for k in range(46):
            a=math.radians(-28+236*k/45); y,z=math.cos(a),math.sin(a); L_=R0*rg.uniform(1.5,2.7)*(.75+.5*max(z,0)); strand((HL*rg.uniform(.02,.16),y*R0*.98,z*R0*.92),[(-.55,y*.95,z*.85),(-1.,y*.38,z*.32),(-1.,y*.12,z*.10)],L_,int(L_*1.75),0,1.5,HOT if k%3 else RED,BLUE if k%6==0 else DEEP,1.0,ph=k*1.3)
        for k in range(9):
            y=(k-4)/4; strand((HL*.62-abs(y)*3,y*R0*.32,-R0*.30),[(-.35,y*.3,-.9),(-.95,y*.2,-.35)],R0*rg.uniform(.7,1.1),18,0,1.,RED,BLUE,1.0,jaw=1,ph=k)
        s.sphase=[rg.random(q['n']) for q in s.str]
    # ------------------------------------------------------------------
    @staticmethod
    def frames(C,up=(0,0,1.)):
        C=np.asarray(C,float); d=np.linalg.norm(np.diff(C,axis=0),axis=1); S=np.r_[0,np.cumsum(d)]; T=-np.gradient(C,S,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]   # T points toward the head
        up=np.broadcast_to(np.asarray(up,float),C.shape); A=np.cross(up,T); A/=np.linalg.norm(A,axis=1)[:,None]+1e-9; B=np.cross(T,A); return S,C,T,A,B      # A = left side
    def place(s,C,t=0.,jaw=.25,up=(0,0,1.),jit=.22,tail_cut=None,headonly=False,mouth_f=None):
        """C: spine polyline, head joint first. returns pos,col,size,bright,sdist(0 head..L tail),phase"""
        S,C,T,A,B=s.frames(C,up); out=[]
        def at(x): return [np.stack([np.interp(x,S,Q[:,k]) for k in range(3)],1) for Q in(C,T,A,B)]
        q=s.body; k=q[:,0]<S[-1]; q=q[k]; c,tt,a,b=at(q[:,0]); P=c+a*q[:,1:2]+b*q[:,2:3]
        ph=q[:,9]*6.283; J=np.stack([np.sin(ph*7+t*2.1),np.sin(ph*13+t*1.7),np.sin(ph*17+t*2.5)],1)*jit; nr=a*q[:,1:2]+b*q[:,2:3]; nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-9; out.append((P+J,q[:,4:7],q[:,7],q[:,8]*(.88+.12*np.sin(ph*5+t*9)),q[:,0],q[:,9],nr*q[:,10:11]))
        T0,A0,B0,C0=T[0],A[0],B[0],C[0]
        def jawrot(f,z,j):
            hf,hz=HL*.06,-R0*.02; ca,sa=math.cos(jaw),math.sin(jaw); up_=-jaw*.42; cu,su=math.cos(up_),math.sin(up_); f1,z1=f-hf,z-hz
            fl=hf+f1*ca+z1*sa; zl=hz-f1*sa+z1*ca; fu=hf+f1*cu+z1*su; zu=hz-f1*su+z1*cu; return np.where(j>0,fl,fu),np.where(j>0,zl,zu)
        h=s.head; f,z=jawrot(h[:,0],h[:,2],h[:,3]); P=C0+T0*f[:,None]+A0*h[:,1:2]+B0*z[:,None]; ph=h[:,9]*6.283; J=np.stack([np.sin(ph*7+t*2.1),np.sin(ph*13+t*1.7),np.sin(ph*17+t*2.5)],1)*jit*.55
        out.append((P+J,h[:,4:7],h[:,7],h[:,8]*(.9+.1*np.sin(ph*5+t*9)),-h[:,0],h[:,9],None)); nr=A0*h[:,1:2]+B0*h[:,2:3]*1.1+T0*(np.clip(h[:,0]/HL-.8,0,1)*R0*1.2)[:,None]; nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-9; out[-1]=out[-1][:6]+(nr*h[:,10:11],)
        for d,phs in zip(s.str,s.sphase):
            n=d['n']; q=np.linspace(0,1,n); D=d['dirs']; D=D/np.linalg.norm(D,axis=1)[:,None]; dd=np.stack([np.interp(q,np.linspace(0,1,len(D)),D[:,k]) for k in range(3)],1); dd/=np.linalg.norm(dd,axis=1)[:,None]
            p=d['root']+np.cumsum(dd,0)*d['L']/n
            if d['wave']: w=d['wave']*q**1.2; p[:,1]+=w*np.sin(q*7.-t*2.6+d['ph']*2.); p[:,2]+=w*.8*np.sin(q*6.-t*2.2+d['ph']*3.+1.)
            if d['th']: r=d['th']*(1-q)**.8; p[:,1]+=r*np.cos(d['a']+q*2.); p[:,2]+=r*np.sin(d['a']+q*2.)
            f,z=jawrot(p[:,0],p[:,2],np.full(n,d['jaw'])); k_=np.clip((q[:,None]-.62)/.2,0,1); col=d['c0']*(1-k_)+d['c1']*k_; out.append((C0+T0*f[:,None]+A0*p[:,1:2]+B0*z[:,None],col,np.full(n,.15),d['br']*(1-.45*q),-p[:,0],phs,np.zeros((n,3))))
        return [np.concatenate([o[k] for o in out]) for k in range(7)]
def shade(P,nr,eye,back=.10,rim=.25):
    """drone lamps point outward: the near side is bright, the far side only glimmers through the gaps"""
    v=eye-P; v/=np.linalg.norm(v,axis=1)[:,None]+1e-9; k=(nr*v).sum(1); m=np.abs(nr).sum(1)>1e-6; f=np.where(k>0,rim+(1-rim)*np.maximum(k,0)**.8,back+(rim-back)*np.clip(1+k*2.5,0,1)); return np.where(m,f,.8)
def path(P,step=2.):
    """dense, smooth polyline through control points"""
    from scipy.interpolate import CubicSpline
    P=np.asarray(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.7)]; cs=CubicSpline(d,P); q=cs(np.linspace(0,d[-1],1500)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; x=np.arange(0,L[-1],step); return np.stack([np.interp(x,L,q[:,k]) for k in range(3)],1)
