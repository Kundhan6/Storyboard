"""the cars, the fire, the other side"""
from shots6 import *
from fire import fire
ORANGE=np.array([1.,.36,.06])
def roadval(M,v=.8):
    for n in M['road'].node_tree.nodes:
        if n.type=='OUTPUT_AOV': n.inputs['Value'].default_value=v
def fgm(fg): return np.clip(1-fg*1.28,0,1)
def roadm(fg): return np.clip(1-np.abs(fg-.8)/.10,0,1)*(fg>.5)
def flip(P,ramp_=False):
    if not ramp_: Q=P.copy(); Q[:,2]=-Q[:,2]; return Q
    d=(P-np.array([-75.,0,0]))@UNRM; return P-2*np.outer(d,UNRM)
def rampsmear(r,cam,im=None):
    """rough wet asphalt that faces us: long soft vertical streaks"""
    H,W=r.shape[:2]; f=cv2.resize(r.astype(np.float32),(W//2,H//4),interpolation=cv2.INTER_AREA); f=cv2.GaussianBlur(f,(0,0),sigmaX=2.2,sigmaY=11.)*.55+cv2.GaussianBlur(f,(0,0),sigmaX=9.,sigmaY=34.)*.75; f=cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC); g=RNG(5).standard_normal((H//10,W//22)).astype(np.float32); g=cv2.resize(cv2.GaussianBlur(g,(0,0),1.),(W,H),interpolation=cv2.INTER_CUBIC); o=np.maximum(f,0)*np.clip(.8+.45*g,.3,1.6)[...,None]*.42*np.array([1.,.20,.20])
    if im is None: return o
    l=im.max(-1).astype(np.float32); q=(l+.002)/(cv2.GaussianBlur(l,(0,0),9.)+.002); o=o*np.clip(q,.25,2.2)[...,None]**1.5          # the grain of the asphalt breaks the shine
    p=o.max(-1,keepdims=True); return o*(1/(1+p/.20))                                                                                    # never brighter than the dragon itself
def hingemask(cam,flat=True):
    """which road pixels belong to the flat road, which to the raised leaf"""
    X,Y,d,D=WX.ground(cam,0.); m=((X<-75.)&(D[...,2]<-1e-4)).astype(np.float64); return m if flat else 1-m
def puff(t,life,R,c,seed,n=5,rise=.10,spread=.55,dens=1.,hot=1.,scale=1.,cool=2.3):
    """one explosion, t frames after ignition: list of puffs"""
    if t<0 or t>life: return []
    r=RNG(seed); q=t/life; g=1-math.exp(-t/5.); o=[]
    for i in range(n):
        d=r.normal(0,1,3); d[2]=abs(d[2])*.8; d/=np.linalg.norm(d); o.append((np.array(c)+d*R*spread*g*(1+.5*q)+np.array([0,0,rise*t*r.uniform(.6,1.3)]),R*scale*(.38+.62*g)*(.45+.65*r.random())*(1+.35*q),max(1.35*hot*math.exp(-q*cool)*(1 if t>1 else 1.4)-.12*r.random(),0.),dens*(1-q)**.7,r.random()*90,t*.03))
    return o
def draw(im,cam,L,mask=None,**k):
    if not L: return im
    C,R,H,D,S,Z=[np.array(q) for q in zip(*L)]; return fire(im,cam,C,R,H,D,S,Z,mask=mask,**k)
def flash(t,k=1.): return 0. if t<0 else k*(math.exp(-t/2.2)*1.6+math.exp(-t/14.)*.5)
class S24(Wide):
    """from far over the water. it swallows the whole road, and keeps its shape"""
    n=112; W=3.1; near=(-250,200); blue=.75
    EX=[(8,-128,-3),(17,-166,4),(25,-205,-5),(34,-238,2),(41,-268,6),(43,-279,-4),(45,-292,0),(47,-304,5),(49,-318,-3),(61,-352,3),(70,-388,-4),(80,-430,2),(90,-470,-2)]
    def camf(s,f): return dict(loc=np.array([-318.,-272.,-25.]),tar=np.array([-226.,0.,19.]),lens=22.*(1+.05*f/112),roll=0.)
    def build(s,S): s.city(S)
    def fx(s,im,fg,f,ca,cb):
        m=1-fg; im=WX.citywater(im,s.cm,fg,f/24.,k=1.7,slope=.14,mask=ground_mask(s.cm,fg)*(1-fg)); im=WX.lowfog(im,s.cm,fg,f/24.,up=46.,dn=22.,k=.5); traffic(im,s.cm,f+20,mask=m,gain=.5)
        def on(P,sd,ph):
            k=np.ones(len(P))
            for t0,x,y in s.EX:
                t=f-t0
                if 0<=t<26: d=np.linalg.norm(P-np.array([x,y,9.]),axis=1); R=11.*math.exp(-t/9.)*min(1,t/2.+.3); k*=np.clip((d-R)/2.5,0,1); k*=1+1.6*np.exp(-((d-R-1.5)/2.)**2)*math.exp(-t/8.)
            return k
        lit=np.zeros_like(im); rf=np.zeros_like(im); L=[];Lm=[]; g=0
        for i,(t0,x,y) in enumerate(s.EX):
            t=f-t0; E_=puff(t,50,8.6,(x,y,7.5),i+3,n=13,rise=.15,spread=.95,scale=.50,dens=2.6,hot=.92); L+=E_; Lm.append(E_); e=flash(t)
            if e>.01: lit=glow(lit,s.cm,np.array([x,y,9.]),ORANGE,15.,.55*e); lit=glow(lit,s.cm,np.array([x,y,9.]),ORANGE*np.array([1,1.4,2.]),3.,1.5*e*math.exp(-max(t,0)/3.)); rf=glow(rf,s.cm,np.array([[x,y,-69.]]),ORANGE,11.,5.*e)
        d=s.body(im,fg,f,ca,cb,usel(-205.)+s.W*f,.30,gain=2.5,on=on,k=.10); fr=np.zeros_like(im); T=np.ones_like(im); 
        
        for E_ in Lm: im=draw(im,s.cm,E_,mask=m,steps=40,octv=5,gain=.95,st=1,frq=1.75,amb=(.030,.014,.018))
        im=im+d+lit*(m*.8+.2)[...,None]; im=s.spin(im,f,None,1.2,rays=False)
        L2=[(np.array([c[0],c[1],-60-c[2]]),R,H,D,S_,Z) for c,R,H,D,S_,Z in L]; draw(fr,s.cm,L2,steps=16,octv=3,gain=1.5,st=4); 
        for i in range(14): c=np.array([-440+i*27.+2.*f*0,(-6+4*(i%4)),.8]); 
        gm=ground_mask(s.cm,fg)*(1-fg); r_=WX.reflect(s.refl,s.cm,f/24.,gm,slope=.06,k=1.6); l=np.clip(r_[...,:1]*2.2,0,.5); return im*(1-l)+np.maximum(r_*np.array([1.1,.30,.26])+r_.min(-1,keepdims=True)*np.array([-.75,.22,.50]),0)+WX.reflect(fr+rf,s.cm,f/24.,gm,slope=.06,k=1.6)
    def finishk(s,f): return dict(exp=1.6,bloom=.19,contrast=1.14)
def splitpyl(s):
    """the far portals stand behind the dragon"""
    from city import pylon
    o=bpy.data.objects['pyl']; bpy.data.objects.remove(o)
    for x in(-82,82): mesh('pylN' if x<0 else 'pylF',*join(pylon(x,-1)+pylon(x,1)+[box((math.copysign(76.5,x),0,-.2),(2.6,26.6,.35))]),s.M['struct'],smooth=False)
    all_fg(); roadval(s.M); unmask(lambda o:o.name=='pylF' or o.name in set(q.name for q in s.R[1].children))
class Down(Span):
    """the dragon on the raised leaf and on the road"""
    spd=2.4; hlp=1500.
    def u(s,f): return usel(60.)+s.spd*f
    def headpos(s,f): return slide(s.u(f))[0]
    def drg(s,im,fg,f,ca,cb,jaw=.34,gain=1.5,mask=None,refl=True,on=None,inner=.05,grow=1.):
        D=drag(760.); t=f/24.; h=s.shutter/2; A=D.place(slide(s.u(f-h)),t-h/24,jaw,jit=.10); B=D.place(slide(s.u(f+h)),t+h/24,jaw,jit=.10); P,c,sz,b,sd,ph,nr=A; b=b*shade(P,nr,s.cm.loc,inner,.20)*np.where(np.arange(len(b))>=len(D.body)+len(D.head),.32,1.); b=b*np.clip(np.linalg.norm(P-s.cm.loc,axis=1)/12.,.15,1.)
        if on is not None: b=b*on(P,sd,ph)
        m=fgm(fg) if mask is None else mask; F=dict(rho=.0009,H=60.,base=.0006); d=np.zeros_like(im); splat(d,P,B[0],c*b[:,None],sz*.75*grow,ca,cb,fog=F,mask=m,gain=gain,minr=.6); o=d+air(d,s.cm,.10)*(m*.85+.15)[...,None]
        if refl:
            r1=np.zeros_like(im);r2=np.zeros_like(im); k=P[:,0]>-1e9; splat(r1,flip(P),flip(B[0]),c*b[:,None],sz,ca,cb,gain=gain*1.3,minr=1.); splat(r2,flip(P,True),flip(B[0],True),c*b[:,None],sz,ca,cb,gain=gain*1.3,minr=1.); hm=hingemask(s.cm); rm=roadm(fg); o=o+WX.reflect(r1,s.cm,1.,rm*hm,slope=.055,k=.75,tile=9.,n=9)+rampsmear(r2,s.cm,im)*(rm*(1-hm))[...,None]
        return o
class S21(Down):
    """it comes down the ramp like a train. the first driver brakes"""
    n=62; fstop=None; spp=16; spd=2.35; lanes=((0,-3.6),(0,3.4),(0,-8.2),(0,8.4),(0,.2))
    st=((-121.,-2.6,1.05,.34),(-131.,4.2,.95,-.20),(-112.,8.4,1.18,.12),(-108.,-8.2,1.1,-.06),(-146.,.6,1.0,.05))
    def cx(s,i,f): x0,y,v,yw=s.st[i]; x0-=7.; t0=8+i*2.; T=20.; a=min(max(f-t0,0),T); return x0+v*min(f,t0)+v*(a-a*a/(2*T)),y+(.9 if yw>0 else -.6)*ease(t0+4,t0+T,f),yw*ease(t0+4,t0+T,f)*1.9,1. if f>t0 else 0.
    def carpos(s,i,f): x,y,yw,b=s.cx(i,f); return s.up(x+75.,0,y)[0]
    def u(s,f): return usel(96.)+s.spd*f+.004*f*f
    def camf(s,f): k=f/62.; return dict(loc=np.array([-142.+7.*k,-5.6+.6*k,.62+.10*k])+np.array([0,.02*nz(f,1,1.2)*k,.03*nz(f,1,1.5)*k]),tar=np.array([-80.,-.6,11.5+1.5*k]),lens=27.,roll=.03-.02*k,focus=30.)
    def build(s,S):
        s.base(S,hero=False,cars=0); roadval(s.M); unmask(lambda o:o.name in set(q.name for q in s.R[1].children)); splitpyl(s); N=s.n; s.cr=[]; s.spinlights(S,(0,1,2,3,8,9),14000.)
        for i in range(5):
            o=S.carinst(); S.anim(o,lambda f,i=i:(tuple(s.carpos(i,f)),(0,-s.up(s.cx(i,f)[0]+75.)[1]+.028*s.cx(i,f)[3]*math.exp(-max(f-34-i*3,0)/6.),s.cx(i,f)[2])),0,N); s.cr.append(o); S.headlamps(o,1500.)
            for sy in(-.55,.55): l=light('AREA',(-2.42,sy,.80),(1.,.03,.01),0,.5,size_y=.05,rot=(0,math.radians(95),0)); l.parent=o; S.power(l,lambda f,i=i:3.+42.*s.cx(i,f)[3],0,N); l.visible_camera=False
        for dz,e,sz in((2.,1.,14.),(-6.,.35,8.)):
            l=light('AREA',(0,0,0),(1.,.045,.014),0,sz); l.visible_glossy=False; l.visible_camera=False
            def pos(f,dz=dz): h=s.headpos(f); q=slide(s.u(f)); d=q[0]-q[6]; d/=np.linalg.norm(d); return h+d*33.+np.array([0,0,dz]),d
            S.anim(l,lambda f:(tuple(pos(f)[0]),quat(lookat(pos(f)[0],pos(f)[0]+pos(f)[1]+np.array([0,0,-.25])))),0,N); S.power(l,lambda f,e=e:e*5.5e4*(.35+.65*ease(0,50,f)),0,N)
    def fx(s,im,fg,f,ca,cb):
        m=fgm(fg); o=s.drg(im,fg,f,ca,cb,jaw=.30+.25*ease(20,60,f),gain=1.25); im=im+o
        for i in range(5):
            x,y,yw,b=s.cx(i,f); p,a=s.up(x+75.,.80,y); R=np.array([math.cos(yw),math.sin(yw),0]); 
            for sy in(-.55,.55): q=p-R*2.45+np.array([-math.sin(yw),math.cos(yw),0])*sy; im=glow(im,s.cm,q,TAIL,.34,.5+1.7*b)
            if b and f<44+i*3:                                                                                     # tyre smoke, lit red
                L=[(p-R*(2.0+1.1*j)+np.array([0,.5*math.sin(j*2.+i),-.35+.16*j]),.34+.26*j,0.,.40*math.exp(-j*.45),i*7.+j*3.,f*.05) for j in range(5)]; im=draw(im,s.cm,L,steps=14,octv=3,st=4,amb=(.060,.022,.030),gain=1.)
        return s.spin(im,f,m,1.,idx=(0,1,2,3,8,9))
    def finishk(s,f): return dict(exp=1.45,bloom=.18,contrast=1.12)
def voronoi(w,h,n,seed):
    from scipy.spatial import Voronoi
    r=RNG(seed); p=r.random((n,2)); c=np.array([.62,.55]); p[:n//2]=c+r.normal(0,.17,(n//2,2)); p=np.clip(p,.004,.996); q=np.vstack([p]+[p*np.array(a)+np.array(b) for a,b in(((-1,1),(0,0)),((-1,1),(2,0)),((1,-1),(0,0)),((1,-1),(0,2)))]); V=Voronoi(q); return [(p[i],V.vertices[V.regions[V.point_region[i]]]) for i in range(n)]
def crazed(n,seed,asp,hot):
    """safety glass: crumbs, finest around the places that are hit"""
    from scipy.spatial import Voronoi
    r=RNG(seed); m=n//2; p=r.random((n,2)); h=np.array(hot)[r.integers(0,len(hot),m)]; p[:m]=h+r.normal(0,1,(m,2))*np.array([.085,.16]); p=np.clip(p,.004,.996); S_=np.array([asp,1.]); q=np.vstack([p]+[p*np.array(a)+np.array(b) for a,b in(((-1,1),(0,0)),((-1,1),(2,0)),((1,-1),(0,0)),((1,-1),(0,2)))])*S_; V=Voronoi(q); return [(p[i],V.vertices[V.regions[V.point_region[i]]]/S_) for i in range(n)]
class S22(Down):
    """inside the first car. the grains come through the glass, the seats, and out at the back"""
    n=56; fstop=2.4; ratio=1.6; spp=22; spd=.30; O=np.array([-116.,1.2,0.]); hit=18; clip=.02; hits=((18,.62,.55),(20,.30,.62),(23,.80,.35),(25,.45,.30),(28,.15,.45),(29,.70,.80))
    def u(s,f): return usel(-60.)+1.35*min(f,24.)+.55*max(f-24.,0.)
    def grains(s):
        r=RNG(33); L=[]
        for i in range(30):
            if i<6: h,x,y=s.hits[i]; y0=(x-.5)*1.3; z0=.95+.38*y; tc=h
            else: tc=r.uniform(22,64); y0=r.uniform(-.62,.62); z0=r.uniform(.98,1.30)
            v=-(.27+.05*r.random()); L.append(lambda f,tc=tc,y0=y0,z0=z0,v=v:(.55+v*(f-tc),y0,z0-.001*(f-tc)))
        return L
    def camf(s,f): k=f/56.; j=ease(s.hit,s.hit+3,f)*math.exp(-max(f-s.hit,0)/16.); return dict(loc=s.O+np.array([-1.02-.06*k,-.10+.05*k,1.205])+np.array([.012*nz(f,1,2.1),.02*nz(f,1,2.7,1),.02*nz(f,1,2.4,2)])*j,tar=s.O+np.array([1.2,.07,1.105+.05*k]),lens=24.,roll=.02+.02*nz(f,1,1.9)*j,focus=1.75)
    def build(s,S):
        s.base(S,hero=False,cars=0); splitpyl(s); N=s.n; O=s.O; T=lambda v:np.asarray(v,float)+O
        lea=new_mat('lea'); m,t=lea; co=t.n('ShaderNodeTexCoord').outputs['Object']; vo=t.n('ShaderNodeTexVoronoi'); t.put(vo.inputs['Vector'],co); t.put(vo.inputs['Scale'],220.); kit.finish(t,pbr(t,(.012,.012,.014),.42,0,coat=.25,crough=.3,normal=t.bump(t.m('ADD',vo.outputs['Distance'],t.m('MULTIPLY',t.noise(co,9.,4,.6),1.5)),.35,.004)),fg=1); pl=simple('cpl',(.010,.010,.012),.5,fg=1); me=simple('cme',(.16,.165,.18),.28,1.,fg=1)
        for sy in(-.37,.37):                                                                                              # seats
            def seat(X,Y,Z):
                Z=Z+.17
                y=np.abs(Y-sy); x0=-.42-.30*(Z-.6); b=np.maximum(np.maximum(np.abs(X-x0)-.075-.03*np.clip((y-.14)/.1,0,1),y-(.245-.05*np.clip((Z-.88)/.2,0,1))),np.abs(Z-.70)-.38)-.03; h=np.maximum(np.maximum(np.abs(X+.60)-.045,y-.095),np.abs(Z-1.20)-.055)-.030; return smin(b,h,.03)+.004*np.cos((Z-.5)*46)*(y<.15)
            v,f=mc(seat,(-.95,-.15,sy-.32,sy+.32,.08,1.20),.012); ls_=bpy.data.materials.get('leas') or simple('leas',(.0075,.0075,.009),.72,fg=1,spec=.16,normal=None); mesh('seat',T(v),f,ls_); 
            for q in(-.05,.05): mesh('st',*(lambda a:(T(a[0]),a[1]))(tube([(-.56,sy+q,.85),(-.60,sy+q,1.00)],.007,8)),me)
        def dash(X,Y,Z):
            hood=np.exp(-((Y-.37)/.20)**4); zt=.845+.065*hood*np.clip((1.0-X)/.25,0,1)-.075*np.clip((.74-X)/.20,0,1)**2*(1-.55*hood)-.03*np.clip((X-.85)/.25,0,1)+.010*np.cos(Y*3.)
            d=np.maximum(np.maximum(np.abs(X-.80)-.26+.13*np.clip((.80-Z)/.2,0,1),np.abs(Y)-.80),np.abs(Z-(zt-.15))-.15)-.02
            d=np.maximum(d,-(np.maximum(np.abs(Z-.735)-.006,.60-X+0*Y-.10)))                                                                     # seam
            for yv in(-.66,-.30): d=np.maximum(d,-(np.maximum(np.sqrt((Y-yv)**2+(Z-.785)**2)-.044,X-.66)))
            return d
        v,f=mc(dash,(.45,1.15,-.9,.9,.5,1.0),.0085); ld,t=new_mat('lead'); co=t.n('ShaderNodeTexCoord').outputs['Object']; vo=t.n('ShaderNodeTexVoronoi'); t.put(vo.inputs['Vector'],co); t.put(vo.inputs['Scale'],260.); kit.finish(t,pbr(t,(.0052,.0052,.0062),.58,0,coat=.04,crough=.4,spec=.26,normal=t.bump(t.m('ADD',vo.outputs['Distance'],t.m('MULTIPLY',t.noise(co,14.,4,.6),1.2)),.55,.004)),fg=1); mesh('dash',T(v),f,ld)
        for yv in(-.66,-.30):
            a_=np.linspace(0,2*np.pi,33)[:-1]; mesh('vr',*(lambda q:(T(q[0]),q[1]))(tube(np.stack([0*a_+.560,yv+.045*np.cos(a_),.785+.045*np.sin(a_)],1),.0045,8,closed=True)),me); mesh('vb',*(lambda q:(T(q[0]),q[1]))(join([box((.585,yv,.785+k_*.020),(.030,.082-.012*abs(k_)*2,.0035),(0,.35,0)) for k_ in(-1,0,1)])),pl)
        mesh('dline',*(lambda q:(T(q[0]),q[1]))(tube([(.560,-.77,.842),(.556,-.50,.846),(.556,-.17,.846)],.0016,6)),emis('dline',(.10,.62,1.),2.2,fog=False,fg=1)); import garage as GA; GA.panel('dscr',tuple(T((.50,-.04,.90))),.34,.15,-math.pi/2,-.30,GA.scrmat('dscr',GA.side(ROOT+'/mon/side12.exr',12,680,300),1.1)); [setattr(n_.inputs['Value'],'default_value',1.) for mm in('dscr','gplast') for n_ in bpy.data.materials[mm].node_tree.nodes if n_.type=='OUTPUT_AOV']; mesh('dscr2',*box(tuple(T((.555,.37,.905))),(.010,.24,.06),(0,-.25,0)),emis('dscr2',(1.,.12,.04),.8,fog=False,fg=1),smooth=False)
        a=np.linspace(0,2*np.pi,41)[:-1]; ti=.42; ring=np.stack([.36+.165*np.sin(a)*math.sin(ti)*1.,.37+.175*np.cos(a),.905+.165*np.sin(a)*math.cos(ti)],1); mesh('whl',*(lambda q:(T(q[0]),q[1]))(tube(ring,.015,10,closed=True)),lea[0]); mesh('whl2',*(lambda q:(T(q[0]),q[1]))(join([beam((.37,.37,.90),(.36,.37+.16*c,.905+.02),.03,.02) for c in(-1,1)]+[box((.375,.37,.90),(.04,.12,.08))])),pl)
        P=[]                                                                                                              # pillars, roof, mirror
        for sg in(-1,1): P+=[tube([(1.04,sg*.78,.93),(.66,sg*.70,1.16),(.28,sg*.60,1.345),(-.2,sg*.585,1.39)],.036,10),tube([(-.12,sg*.60,1.385),(-.20,sg*.80,.92)],.045,10),]
        for sg in(-1,1):
            def door(X,Y,Z,sg=sg): y=Y*sg; zt=.905+.03*np.clip((-.2-X)/.8,0,1); b=np.maximum(np.maximum(np.abs(X+.30)-1.36,np.abs(y-.875)-.035+.02*np.clip((Z-.84)/.07,0,1)**2),np.abs(Z-(zt-.30))-.30)-.018; a=np.maximum(np.maximum(np.abs(X+.18)-.34,np.abs(y-.80)-.030),np.abs(Z-.70)-.014)-.022; d=smin(b,a,.05); return np.maximum(d,-(np.maximum(np.abs(Z-.80)-.0045,y-.845)))
            v,f=mc(door,(-1.72,1.12,min(sg*.68,sg*1.0),max(sg*.68,sg*1.0),.25,1.02),.0135); mesh('door',T(v),f,ld)
        def roof(X,Y,Z): z0=1.400+.016*(1-(Y/.62)**2)-.030*np.clip((X+.02)/.30,0,1)**2; d=np.maximum(np.maximum(np.abs(X+.55)-.84,np.abs(Y)-.63),np.abs(Z-z0-.03)-.03)-.008; return np.maximum(d,-(np.maximum(np.abs(X+.34)-.004,Z-z0+.002)))
        v,f=mc(roof,(-1.45,.36,-.70,.70,1.33,1.50),.0125); hl=GA.cloth('hl',(.0085,.0085,.0105),.15); [setattr(n_.inputs['Value'],'default_value',1.) for n_ in hl.node_tree.nodes if n_.type=='OUTPUT_AOV']; mesh('roof',T(v),f,hl)
        rb=lambda c,hh,rr:(lambda X,Y,Z:np.sqrt(np.maximum(np.abs(X-c[0])-hh[0],0)**2+np.maximum(np.abs(Y-c[1])-hh[1],0)**2+np.maximum(np.abs(Z-c[2])-hh[2],0)**2)-rr)
        for sg in(-1,1): v,f=mc(rb((.14,sg*.33,1.362),(.060,.155,.0005),.0105),(.05,.23,sg*.33-.19,sg*.33+.19,1.335,1.39),.0055); mesh('visor',T(v),f,ld)
        v,f=mc(lambda X,Y,Z:smin(rb((.345,0,1.272),(.006,.092,.018),.0165)(X,Y,Z),GA.cap((X,Y,Z),(.352,0,1.285),(.315,0,1.365),.010,.014),.012),(.29,.40,-.125,.125,1.225,1.385),.005); mesh('mirb',T(v),f,pl); mg=simple('mglass',(.62,.68,.74),.03,1.,fg=1); v,f=mc(rb((.3215,0,1.272),(.0005,.088,.0145),.0115),(.305,.345,-.11,.11,1.24,1.305),.004); mesh('mirg',T(v)*1.,f,mg)
        P+=[tube([(.27,-.62,1.352),(.27,.62,1.352)],.026,10),box((.42,-.02,.56),(.9,.20,.30))]; mesh('cab',*(lambda q:(T(q[0]),q[1]))(join(P)),pl,smooth=False)
        # the driver: a black shape against the light
        cl=GA.cloth('drv',(.012,.013,.017)); GA.figure('DRV',dict(hip=T((-.20,.37,.50)),chest=T((-.27,.37,.90)),neck=T((-.25,.37,1.03)),head=T((-.22,.37,1.17)),shL=T((-.27,.56,.965)),shR=T((-.27,.18,.965)),elL=T((-.02,.62,.80)),elR=T((-.02,.12,.80)),wrL=T((.30,.52,.93)),wrR=T((.30,.22,.93)),face=(1,0,0)),cl,False,11); hd=GA.plain(tuple(T((-.215,.37,1.165))),math.pi/2+.10,.04)
        
        def helm(X,Y,Z):
            x=X+.222; y=np.abs(Y-.37); z=Z-1.192; e=(np.sqrt((x/.128)**2+(y/.104)**2+(z/.118)**2)-1)*.108; lo=-.012-.045*np.clip((-x-.02)/.08,0,1)+.05*np.clip((x-.03)/.08,0,1); d=np.maximum(e,lo-z)-.004; ridge=np.maximum(np.maximum(e-.008,y-.018),.03-z)-.003; rail=np.maximum(np.maximum(e-.010,np.abs(z-.022)-.009),np.abs(x)-.085)-.002; cup=np.maximum(np.sqrt((x-.004)**2*1.1+(z+.040)**2*.8)-.040,np.abs(y-.098)-.016)-.008; return np.minimum(np.minimum(smin(d,ridge,.006),rail),cup)
        v,f=mc(helm,(-.38,-.06,.22,.52,1.06,1.33),.0055); hm_=simple('helm',(.010,.011,.013),.38,fg=1); mesh('helm',T(v),f,hm_); a_=np.linspace(0,2*np.pi,29)[:-1]; mesh('coll',*(lambda q:(T(q[0]),q[1]))(tube(np.stack([-.245+.078*np.cos(a_),.37+.084*np.sin(a_),1.030+.018*np.cos(a_)],1),.024,10,closed=True)),cl); mesh('hled',*box(tuple(T((-.240,.2445,1.150))),(.014,.003,.004)),emis('hled',(.10,.62,1.),9.,fog=False,fg=1),smooth=False)
        for mm in(cl,)+tuple(q for q in hd.data.materials): 
            for n in mm.node_tree.nodes:
                if n.type=='OUTPUT_AOV': n.inputs['Value'].default_value=1.
        # the windscreen, already in pieces
        gm,t=new_mat('wglass'); tr=t.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.86,.93,.95,1); g=t.n('ShaderNodeBsdfGlossy'); g.inputs[0].default_value=(1,1,1,1); g.inputs[1].default_value=.03; mx=t.n('ShaderNodeMixShader'); fr=t.n('ShaderNodeFresnel'); fr.inputs[0].default_value=1.5; t.L(t.m('ADD',t.m('MULTIPLY',fr.outputs[0],.8),.02),mx.inputs[0]); t.L(tr.outputs[0],mx.inputs[1]); t.L(g.outputs[0],mx.inputs[2]); kit.finish(t,mx.outputs[0],fog=False,fg=0)
        em,t=new_mat('wedge'); tl=t.n('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(.80,.95,1.,1); gs=t.n('ShaderNodeBsdfGlossy'); gs.inputs[0].default_value=(.8,.95,1.,1); gs.inputs[1].default_value=.12; mx=t.n('ShaderNodeMixShader'); mx.inputs[0].default_value=.45; t.L(tl.outputs[0],mx.inputs[1]); t.L(gs.outputs[0],mx.inputs[2]); kit.finish(t,mx.outputs[0],fog=False,fg=1); A0=np.array([1.02,0,.945]);A1=np.array([.30,0,1.335]); up=A1-A0; nn=np.array([up[2],0,-up[0]]); nn/=np.linalg.norm(nn); r=RNG(3); 
        pt=lambda q:A0+up*q[1]+np.array([0,(q[0]-.5)*2*(.74-.14*q[1]),0])+nn*(.045*math.sin(q[1]*math.pi)); gu,gv=np.meshgrid(np.linspace(0,1,13),np.linspace(0,1,13)); wv=np.array([pt((a_,b_)) for a_,b_ in zip(gu.ravel(),gv.ravel())]); wf=[(13*j+i,13*j+i+1,13*j+i+14,13*j+i+13) for j in range(12) for i in range(12)]; pane=mesh('pane',T(wv),np.array(wf),gm); S.vis(pane,lambda f:f<s.hit,0,N)          # whole until the first hit
        for c,poly in crazed(430,5,3.0,[(x,y) for h,x,y in s.hits[:4]]):
            pt=lambda q:A0+up*q[1]+np.array([0,(q[0]-.5)*2*(.74-.14*q[1]),0])+nn*(.045*math.sin(q[1]*math.pi)); C0=pt(c); V=np.array([pt(c+(q-c)*.985)-C0 for q in poly]); th=.005; V=np.vstack([V+nn*th/2,V-nn*th/2]); n=len(poly); F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
            o=mesh('gl',V,F,gm,smooth=False); o.data.materials.append(em); o.data.polygons.foreach_set('material_index',np.array([0,0]+[1]*n,np.int32)); 
            tb=min(h+np.hypot((c[0]-x)*1.5,c[1]-y)*46. for h,x,y in s.hits)+r.uniform(0,3); vv=np.array([-r.uniform(.02,.085),r.normal(0,.010)+(c[0]-.5)*.03,r.normal(.004,.010)]); w=r.normal(0,.11,3); fly=r.random()<.82 or tb<24
            S.vis(o,lambda f:f>=s.hit,0,N); S.anim(o,lambda f,C0=C0,vv=vv,w=w,tb=tb,fly=fly:(tuple(T(C0+(vv*max(f-tb,0)+np.array([0,0,-.0004])*max(f-tb,0)**2)*fly)),tuple(w*max(f-tb,0)*fly)),0,N)
        # the grains: real units, coming straight at us
        lm=emis('dlamp',(1.,.05,.014),24.,fog=False,fg=1); lb=emis('dlampb',(.06,.28,1.),20.,fog=False,fg=1); s.gr=[]
        for i,fn in enumerate(s.grains()):
            R=empty('gr%d'%i); R.scale=(.72,)*3
            for q,(g_,mm) in CR.drone().items(): o=mesh('g'+q,*g_,(lb if i%5==4 else lm) if q=='lamp' else mm,smooth=False); o.parent=R
            for q in('dk','dkm','dkr'):
                for n_ in bpy.data.materials[q].node_tree.nodes:
                    if n_.type=='OUTPUT_AOV': n_.inputs['Value'].default_value=1.
            S.anim(R,lambda f,fn=fn,i=i:(tuple(T(fn(f))),(.5*math.sin(i*2.+f*.03),.1*math.sin(i),math.pi+.3*math.sin(i*1.3))),0,N); pass
        fo=simple('foam',(.30,.27,.22),.9,fg=1,sss=.2); s.fm=[]
        for i in range(90):                                                                                                # stuffing of the empty seat
            z=r.uniform(.004,.016); V=r.normal(0,1,(7,3)); V/=np.linalg.norm(V,axis=1)[:,None]; import bmesh; bm=bmesh.new(); [bm.verts.new(q*z*r.uniform(.6,1.3)) for q in V]; bmesh.ops.convex_hull(bm,input=bm.verts); me2=bpy.data.meshes.new('f'); bm.to_mesh(me2); bm.free(); me2.materials.append(fo); o=bpy.data.objects.new('foam',me2); S.s.collection.objects.link(o); o.hide_render=True
            tb=24+r.uniform(0,9); p0=np.array([-.62,-.36+r.normal(0,.07),.95+r.normal(0,.08)]); vv=np.array([-r.uniform(.004,.045),r.normal(0,.014),r.normal(.006,.012)]); w=r.normal(0,.15,3); S.anim(o,lambda f,p0=p0,vv=vv,w=w,tb=tb:(tuple(T(p0+vv*max(f-tb,0))),tuple(w*(f-tb))),0,N); S.vis(o,lambda f,tb=tb:f>=tb,0,N)
        l=light('AREA',tuple(T((9.,-.5,3.6))),(1.,.045,.014),0,5.,target=tuple(T((0,0,1.)))); l.visible_camera=False; S.power(l,lambda f:5200.*(.25+.75*ease(0,24,f)),0,N); l=light('AREA',tuple(T((5.,-3.,2.))),(.12,.34,1.),0,2.,target=tuple(T((0,0,1.)))); l.visible_camera=False; S.power(l,lambda f:330.*ease(10,34,f),0,N)
        l=light('AREA',tuple(T((-2.2,.5,1.9))),(.4,.55,1.),3.,.6,target=tuple(T((0,0,1.)))); l.visible_camera=False
        for sg in(-1,1): l=light('SPOT',tuple(T((2.4,sg*.6,.66))),(.86,.93,1.),1600.,.1,spot=1.1,target=tuple(T((20.,sg*.8,0.))))
    def fx(s,im,fg,f,ca,cb):
        m=1-fg; o=s.drg(im,fg,f,ca,cb,jaw=.62,gain=1.2,mask=m,refl=False,inner=.42); im=im+o*.8
        r=RNG(2); n=1100; tc=r.uniform(12,80,n); y=r.uniform(-6,6,n); z=r.uniform(.3,6.5,n); x=2.+(tc-f)*.75+r.uniform(0,9,n); P=s.O+np.stack([x,y,z],1); V=np.array([-.37,0,0]); k=(x>1.05); c=np.where((r.random(n)<.16)[:,None],BLUE,np.where((r.random(n)<.4)[:,None],HOT,RED))*(k*ease(4,20,f)*r.uniform(.3,1.,n))[:,None]; splat(im,P,P+V,c,.05,ca,cb,mask=m,gain=2.,minr=.6)
        for i,fn in enumerate(s.grains()): 
            p=np.array(fn(f)); d=np.linalg.norm(p-(s.cm.loc-s.O))
            if p[0]<1.6 and p[0]>-1.0: im=glow(im,s.cm,s.O+p,BLUE if i%5==4 else RED,.10,.8)
        n=420; tb=18+r.uniform(0,26,n); q=np.maximum(f-tb,0); p0=np.stack([r.uniform(.4,.9,n),r.uniform(-.6,.6,n),r.uniform(.95,1.3,n)],1); vv=np.stack([-r.uniform(.01,.12,n),r.normal(0,.018,n),r.normal(.0,.016,n)],1); P=s.O+p0+vv*q[:,None]; tw=np.clip(np.sin(r.random(n)*6.28+f*r.uniform(.4,1.4,n)),0,1)**4*(q>0)*np.clip((np.linalg.norm(P-s.cm.loc,axis=1)-.45)/.5,0,1); splat(im,P-vv*.16,P+vv*.16,np.where((r.random(n)<.6)[:,None],np.array([1.,.22,.12]),HEAD)*tw[:,None],.0007,ca,cb,gain=6.,minr=.5); return im
    def finishk(s,f): return dict(exp=1.5,bloom=.18,contrast=1.10)
def chunks(S,s):
    """the car comes apart along its own seams"""
    import bmesh
    with bpy.data.libraries.load(ROOT+'/car.blend') as (a,b): b.collections=['CARC']
    c=b.collections[0]; S.s.collection.children.link(c); refog(); all_fg(); roadval(s.M); O={o.name:o for o in c.objects}; body=[o for o in c.objects if o.name.split('.')[0]=='CAR_body'][0]; root=[o for o in c.objects if o.name.split('.')[0]=='CAR'][0]
    def cut(name,planes):
        bm=bmesh.new(); bm.from_mesh(body.data)
        for co,no in planes: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_inner=True)
        me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.clear(); [me.materials.append(q) for q in body.data.materials]; me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); C=np.zeros(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',C); C=C.reshape(-1,3); cc=(C.min(0)+C.max(0))/2; me.vertices.foreach_set('co',(C-cc).ravel()); o=bpy.data.objects.new(name,me); S.s.collection.objects.link(o); return o,cc.astype(float)
    X,Y,Z=(1,0,0),(0,1,0),(0,0,1); N_=lambda v:tuple(-q for q in v)
    P=[cut('k0',[((.95,0,0),X),((0,0,.70),Z)]),cut('k1',[((.95,0,0),X),((0,0,.70),N_(Z))]),cut('k2',[((-1.15,0,0),X),((.95,0,0),N_(X)),((0,0,1.0),Z)]),cut('k3',[((-1.15,0,0),X),((.95,0,0),N_(X)),((0,0,1.0),N_(Z)),((0,.15,0),Y)]),cut('k4',[((-1.15,0,0),X),((.95,0,0),N_(X)),((0,0,1.0),N_(Z)),((0,.15,0),N_(Y))]),cut('k5',[((-1.15,0,0),N_(X)),((0,0,.72),Z)]),cut('k6',[((-1.15,0,0),N_(X)),((0,0,.72),N_(Z))])]
    return c,root,body,P
class S23(Down):
    """it lifts. it opens. it explodes. then the next. then five at once"""
    n=84; fstop=None; spp=16; spd=1.35; hlp=900.; A=np.array([-112.,-1.4,0.]); T0=(9,23,28)       # hit, opens, fire
    NX=((-101.,4.2,40),(-93.,-5.4,56),(-88.,1.,57),(-83.,7.,58),(-80.,-2.,59),(-76.,4.,60))
    def u(s,f): return usel(-150.)+s.spd*f
    def camf(s,f): k=f/84.; sh=sum(math.exp(-max(f-t,0)/6.)*(f>=t) for t in(30,42,58)); return dict(loc=np.array([-120.2-7.6*k,-2.9-1.6*k,.62+.70*k])+np.array([0,.05*nz(f,1,2.6),.05*nz(f,1,2.2,1)])*sh,tar=np.array([-108.,-1.1+1.6*k,2.75+.6*k]),lens=29.,roll=.02+.012*nz(f,1,2.4,2)*sh,focus=14.)
    def lift(s,f): t=max(f-s.T0[0],0.); return .020*t+.0040*t*t if t<24 else .48+2.304+.10*(t-24),.0013*t*t if t<20 else .52+.052*(t-20),.010*t
    def build(s,S):
        s.base(S,hero=False,cars=0); splitpyl(s); N=s.n; c,root,body,P=chunks(S,s); structfg(s.M,.9); roadval(s.M); hit,op,ex=s.T0; r=RNG(5)
        W=lambda f:(lambda z,p,q:(s.A+np.array([-.05*max(f-hit,0),.02*max(f-hit,0),z]),np.array(Euler((q*1.4,-p,.18+q)).to_matrix())))(*s.lift(f))
        S.anim(root,lambda f:(tuple(W(f)[0]),W(f)[1]),0,N); S.vis(body,lambda f:f<op-6,0,N)
        for o in c.objects:
            n=o.name.split('.')[0]
            if n in('CAR_glass','CAR_screen','CAR_rear'): S.vis(o,lambda f:f<hit+(3 if n=='CAR_screen' else 9),0,N)
            elif n in('CAR_head','CAR_drl','CAR_brake','CAR_trim'): S.vis(o,lambda f:f<op+1,0,N)
        dirs=[(.05,0,.10),(.09,.02,-.01),(-.03,.0,.17),(0,.13,.03),(0,-.13,.03),(-.11,.01,.12),(-.09,0,0)]
        for (o,cc),d in zip(P,dirs):
            w=r.normal(0,.055,3); d=np.array(d)
            def fn(f,cc=cc,d=d,w=w):
                L,R=W(f); t=max(f-op+6,0.); e=.12*t+.02*t*t*.5 if t<12 else 2.9+1.05*(t-12); g=np.array([0,0,-.010*max(t-14,0)**2]); return tuple(L+R@cc+R@(d*e)+g),R@np.array(Euler(tuple(w*t*(1+.06*t))).to_matrix())
            S.anim(o,fn,0,N); S.vis(o,lambda f:f>=op-6,0,N)
        for q in [o for o in c.objects if o.name.startswith('CAR_w')]:                                                    # wheels fly off
            p0=np.array(q.location); d=np.array([.05*np.sign(p0[0]),.16*np.sign(p0[1]),.04]); q.parent=None
            def fw(f,p0=p0,d=d): L,R=W(f); t=max(f-ex+2,0.); return tuple(L+R@p0+R@(d*t*1.6)+np.array([0,0,-.008*t*t])),R@np.array(Euler((.04*t,.3*f if t==0 else .3*f,.05*t)).to_matrix())
            S.anim(q,fw,0,N)
        S.cars(); 
        for i,(x,y,t0) in enumerate(s.NX):
            o=S.carinst(); w=r.normal(0,.03,3); S.anim(o,lambda f,x=x,y=y,t0=t0,w=w:((x-.05*max(f-t0+12,0),y,.006*max(f-t0+12,0)**2),tuple(np.array([0,-.0022*max(f-t0+12,0)**2,.1])+w*max(f-t0,0))),0,N); S.headlamps(o,900.)
        def lamp(p,c,fn,sz=1.): l=light('POINT',tuple(p),c,0,sz); S.power(l,fn,0,N); l.visible_camera=False; return l
        lamp(s.A+np.array([0,0,2.4]),(1.,.36,.08),lambda f:5200.*flash(f-ex)+420.*ease(op-5,ex,f)*(f<ex)+1500.*(f>ex)*math.exp(-max(f-ex,0)/40.),1.4)
        for x,y,t0 in s.NX[:3]: lamp((x,y,3.),(1.,.36,.08),lambda f,t0=t0:11000.*flash(f-t0)+2600.*(f>t0)*math.exp(-max(f-t0,0)/40.),2.)
        for p,cc_,e,sz in(((-104.,0,12.5),(1.,.045,.014),5200.,9.),((-122.,4.,7.),(1.,.05,.015),5200.,4.),((-117.,-9.,4.),(.10,.32,1.),4200.,2.5),((-104.,-7.,5.),(.5,.65,1.),4200.,2.)): l=light('AREA',p,cc_,e,sz,target=(-112.,0,0)); l.visible_camera=False; l.visible_glossy=False
    def fx(s,im,fg,f,ca,cb):
        hit,op,ex=s.T0; m=fgm(fg)
        def on(P,sd,ph):
            k=np.ones(len(P))
            for x,y,t0 in ((s.A[0],s.A[1],ex),)+s.NX:
                t=f-t0
                if 0<=t<26: d=np.linalg.norm(P-np.array([x,y,3.]),axis=1); R=6.5*math.exp(-t/10.); k*=np.clip((d-R)/1.5,0,1)
            return k
        o=s.drg(im,fg,f,ca,cb,jaw=.2,gain=1.0,inner=.50,on=on); im=im+o*.75
        L=[]; far=[]
        for i,(x,y,t0) in enumerate(s.NX): far.append(puff(f-t0,60,4.6+.5*(i%3),(x,y,2.6),i+31,n=15,rise=.06,spread=1.0,scale=.52,dens=2.3,hot=.90,cool=3.3))
        lz=s.lift(min(f,ex+4))[0]; near=puff(f-ex,64,3.5,s.A+np.array([-.05*max(f-hit,0),.3,1.+lz]),9,n=22,rise=.055,spread=1.02,scale=.44,dens=2.4,hot=.92,cool=3.3)
        if op-7<=f<ex+2: e=ease(op-7,ex,f); im=glow(im,s.cm,s.A+np.array([-.05*max(f-hit,0),0,.8+lz]),ORANGE,.7+.8*e,1.5*e); im=glow(im,s.cm,s.A+np.array([-.05*max(f-hit,0),0,.8+lz]),ORANGE*np.array([1.,1.35,2.]),.22+.25*e,2.6*e)          # the glow inside the seams
        X,Y,_,D_=WX.ground(s.cm,0.); gr=(D_[...,2]<-1e-4); car_=np.clip((fg-.93)/.05,0,1); mk=lambda x0:cv2.GaussianBlur(1.-(gr&(X<x0)).astype(np.float32),(0,0),5.).astype(np.float64); sm=(.034,.014,.017); fm_=mk(-105.)*(1-car_*.7)
        for E_ in far: im=draw(im,s.cm,E_,mask=fm_,steps=34,octv=5,st=2,frq=1.8,gain=.85,amb=sm)
        im=draw(im,s.cm,near,steps=52,octv=5,st=2,frq=1.75,gain=.85,amb=sm,mask=mk(-117.)*(1-car_*(.75 if f<ex+3 else .35))); 
        for p,t0,R in [(s.A+np.array([0,0,1.4+lz]),ex,2.6)]+[(np.array([x,y,2.8]),t0,3.6) for x,y,t0 in s.NX]:
            e=flash(f-t0)
            if e>.02: im=glow(im,s.cm,p,ORANGE,R*2.4,.13*e); im=glow(im,s.cm,p,ORANGE*np.array([1.,1.5,2.4]),R*.5,.55*e*math.exp(-max(f-t0,0)/4.))
        # grains: a storm at the height of the car, streaking at us
        r=RNG(2); n=2600; W=80.; x=-142.+((r.random(n)*W-s.spd*1.15*f)%W); y=r.uniform(-12.,12.,n); z=.25+8.5*r.random(n)**1.5; P=np.stack([x,y,z],1); V=np.array([-s.spd*1.15*.5,0,0]); d=np.linalg.norm(P-s.cm.loc,axis=1); incar=(np.abs(P[:,0]-s.A[0])<2.4)&(np.abs(P[:,1]-s.A[1])<1.)&(z<1.4+lz); c=np.where((r.random(n)<.14)[:,None],BLUE,np.where((r.random(n)<.4)[:,None],HOT,RED))*(r.uniform(.3,1.,n)*np.clip(d/7.,.0,1.)*(~incar))[:,None]; fr=x<s.A[0]-2.4; ly=np.zeros_like(im); splat(ly,P[~fr],P[~fr]+V,c[~fr],.05,ca,cb,mask=m,gain=1.5,minr=.55); splat(ly,P[fr],P[fr]+V,c[fr],.05,ca,cb,gain=1.5,minr=.55); im=im+ly
        # sparks: where they enter and where they leave
        for t0,n,p0,vv,col in((hit,480,s.A+np.array([-2.3,0,.75]),(-.34,0,.05),1.),(ex,1500,s.A+np.array([0,0,1.2+lz]),(0,0,.12),1.)):
            q=f-t0
            if q<0: continue
            r=RNG(t0); tb=r.uniform(0,20 if t0==hit else 3,n); a=np.maximum(q-tb,0); v=r.normal(0,1,(n,3))*np.array([.12,.11,.10] if t0==hit else [.34,.34,.24])+np.array(vv); base=np.array(p0)+r.normal(0,1,(n,3))*np.array([.1,.55,.12]); PP=lambda e:base+v*((1-np.exp(-(a+e)*.06))/.06)[:,None]+np.stack([0*a,0*a,-.0045*(a+e)**2],1); k=(a>0)*np.exp(-a/16.)*r.uniform(.3,1.,n); splat(im,PP(-.25),PP(.25),np.array([1.,.42,.10])[None]*k[:,None],.0050,ca,cb,gain=9.,minr=.42)
        return im
    def finishk(s,f): return dict(exp=1.30,bloom=.18,contrast=1.10)
_TP={}
def tailpath():
    if 't' not in _TP: _TP['t']=path([(-1750,0,13.4),(-1000,0,13.4),(-420,0,13.4),(-200,0,13.4),(-110,0,13.4),ramp(3,0,13.2),ramp(40,-3,13.2),(-27,-15,49.),(-10,-22,56.),(8,-17,53.),(24,-5.5,42.),(40,.6,32.),(58,2.,22.5)])
    return _TP['t']
class S25(Span):
    """out of the tail, out of the sky. the far road hits her, not the other way round"""
    n=64; fstop=2.8; ratio=1.6; spp=18; LD=21; hk=dict(calm=1.1)
    def path_(s,f):
        L=s.LD
        if f<L: x=36.+2.2*f; z=30.5-.62*f-(30.5-.62*L)/L**2*f*f; return x,z
        t=f-L; x=36.+2.2*L+37.*(1-math.exp(-t/23.)); z=.16*abs(math.sin(t*.42))*math.exp(-t/6.); return x,z
    def hero(s,f):
        x,z=s.path_(f); L=s.LD; t=f-L
        if t<0: p=.10-.26*ease(0,L,f); ro=.10*math.sin(f*.17); y=.0
        else: p=-.16*math.exp(-t/2.5)+.09*math.exp(-t/7.)*math.sin(t*.55); ro=-.42*math.exp(-t/13.)*math.sin(t*.36+.2); y=.12*math.exp(-t/12.)*math.sin(t*.5)
        return (x,-.4-.35*ease(L,L+30,f)+y*4*.4,z),hero_rot(p,ro,y)
    def steer(s,f): t=f-s.LD; return .06*math.sin(f*.2) if t<0 else -.62*math.exp(-t/8.)*math.cos(t*.78)
    def camf(s,f):
        h=np.array(s.hero(f)[0]); L=s.LD; k=ease(L,60,f); sh=math.exp(-max(f-L,0)/7.)*(f>=L); u_,v_=92.5/2.6,(h[0]+5.5)/2.6; cx=2.6*(max(u_,v_)+math.log1p(math.exp(-abs(u_-v_)))); c=np.array([cx,-2.9-.5*k,.46+.22*k])+np.array([0,.045*nz(f,1,2.8),.05*nz(f,1,2.5,1)])*sh; t=h+np.array([.1,.10*k,.80-.06*k]); return dict(loc=c,tar=t,lens=36.,roll=.03-.04*k+.01*nz(f,1,2.2)*sh,focus=max(float(np.linalg.norm(h+np.array([.6,0,.75])-c)),1.4))
    def build(s,S):
        s.base(S,cars=0); N=s.n; roadval(s.M); st=S.steer; st.rotation_mode='XYZ'; e0=tuple(st.rotation_euler)
        for f in range(-2,N+3): st.rotation_euler=(e0[0],e0[1],e0[2]+s.steer(f)); st.keyframe_insert('rotation_euler',frame=f)
        S.lin(st); S.motorway_lights([112.,150.],900.); s.spinlights(S,(4,5,10,11),16000.); s.hl.data.energy=160.
        for P_,c_,e_,z_ in(((-1.8,1.3,2.1),(1.,.34,.08),34.,.5),((2.4,-2.6,2.3),(.58,.74,1.),26.,1.1),((-1.2,-1.6,1.7),(1.,.10,.03),16.,.4)): l=light('AREA',P_,c_,e_,z_,target=(.1,0,.9)); l.parent=S.root; l.visible_camera=False; l.visible_glossy=(z_>1)
        l=light('POINT',(.0,0,.12),(1.,.45,.12),0,.12); l.parent=S.root; l.visible_camera=False; S.power(l,lambda f:(70.*math.exp(-max(f-s.LD,0)/5.)+22.*math.exp(-max(f-s.LD,0)/18.))*(f>=s.LD)*(.7+.3*math.sin(f*2.9)),0,N)
        for p,cc_,fn,sz in(((40.,0,34.),(1.,.05,.015),lambda f:2.6e4*(1-.8*ease(6,40,f)),7.),((30.,-8.,30.),(1.,.34,.07),lambda f:1.3e4*(.6+.4*math.sin(f*.7)*math.sin(f*.31)),5.)): l=light('AREA',p,cc_,0,sz,target=(95.,0,.5)); l.visible_camera=False; l.visible_glossy=False; S.power(l,fn,0,N)
    def fx(s,im,fg,f,ca,cb):
        m=fgm(fg); C=tailpath(); D=drag(760.); W=2.5; it=lambda q:int(np.argmin(np.abs(C[:,0]-38.)))-q*W/2.
        def sp(q): i=it(q); k=int(math.floor(i)); w=i-k; A=C[k-383:k+1]; B=C[k-382:k+2]; return A*(1-w)+B*w
        h=s.shutter/2; A=D.place(sp(f-h),f/24.,.2,jit=.22); B=D.place(sp(f+h),f/24.,.2,jit=.22); P,c,sz,b,sd,ph,nr=A; k=P[:,0]>-260; b=b*shade(P,nr,s.cm.loc,.22,.40); d=np.zeros_like(im); splat(d,P[k],B[0][k],(c*b[:,None])[k],sz[k],ca,cb,fog=dict(rho=.0009,H=60.,base=.0006),mask=m,gain=1.35,minr=.5)
        r=RNG(4); n=420; q=max(f+1.,0); an=r.random(n)*6.283; rg=r.random(n); tw=.05*np.sin(an*3.+rg*5.); ca_,sa_=np.cos(an+.5*rg),np.sin(an+.5*rg); v=np.stack([.35+1.05*rg+r.normal(0,.05,n),(.10+.30*rg**1.5+tw)*ca_,(.10+.30*rg**1.5+tw)*sa_-.04],1)+r.normal(0,.014,(n,3)); R0=2.3+.5*r.random(n); base=np.stack([36.-3.5*(1-rg),R0*ca_,31.4+R0*sa_],1)+r.normal(0,.10,(n,3));          # the ring opens like a hand
        PP=lambda e:base+v*((1-math.exp(-(q+e)*.075))/.075)+np.outer(np.full(n,-W*max(q+e-10.,0)*.6),[1,0,-.0])+np.array([0,0,.25*max(q+e-10,0)]); splat(d,PP(-h),PP(h),np.where((r.random(n)<.10)[:,None],BLUE*np.array([.2,.8,1.]),np.where((r.random(n)<.5)[:,None],HOT,RED))*(r.uniform(.4,1.2,n)*math.exp(-q/30.))[:,None],.075,ca,cb,mask=m,gain=1.35,minr=.5)     # she tears through the last grains, they swing back into line
        im=im+d+air(d,s.cm,.05)*np.array([1.,.5,.5])*(m*.8+.2)[...,None]; L=[]
        for i,(x,y,z,R) in enumerate([(-20.,-6.,27.,7.),(-34.,5.,24.,8.),(-50.,0.,20.,9.)]): L+=[((x+3*math.sin(j*2.+i),y+3*math.cos(j*3.+i),z+j*2.7+((f*.12+i)%2.)),R*(.75-.10*j),1.0-.20*j,.8,i*9.+j*3.,f*.035) for j in range(4)]
        im=draw(im,s.cm,L,mask=m,steps=22,octv=4,st=3,gain=.8); im=glow(im,s.cm,np.array([-22.,0,31.]),ORANGE,17.,.22+.05*math.sin(f*.9),m*.6+.4)
        t=f-s.LD
        if t>=0:
            r=RNG(8); n=4200; tb=r.uniform(0,30,n)**1.15; a=t-tb; pos=np.array([s.path_(s.LD+max(q,0)) for q in np.minimum(tb,60)]); vx=37./23.*np.exp(-tb/23.); y0=np.array([s.hero(s.LD+q)[0][1] for q in tb]); base=np.stack([pos[:,0]+r.uniform(-.75,.35,n),y0+r.normal(0,.10,n),np.full(n,.05)],1); v=np.stack([vx*r.uniform(-.1,.75,n),r.normal(0,.085,n),r.uniform(.0,.17,n)],1); on=(a>0)&(r.random(n)<np.exp(-tb/13.)*1.2); PP=lambda e:(lambda Q:np.stack([Q[:,0],Q[:,1],np.abs(Q[:,2])*np.where(Q[:,2]<0,.45,1.)+.01],1))(base+v*np.maximum(a+e,0)[:,None]*np.array([1,1,1])+np.stack([0*a,0*a,-.0085*np.maximum(a+e,0)**2],1)); k=on*np.exp(-np.maximum(a,0)/9.)*r.uniform(.25,1.,n); col=np.stack([np.ones(n),.30+.35*np.exp(-np.maximum(a,0)/5.),.05+.22*np.exp(-np.maximum(a,0)/3.)],1)*k[:,None]; near=np.linalg.norm(PP(0)-s.cm.loc,axis=1)>.7; splat(im,PP(-h),PP(h),col*near[:,None],.0042,ca,cb,gain=15.,minr=.5); im=glow(im,s.cm,s.B(f,(-.1,0,.06)),ORANGE,.6,.55*math.exp(-t/9.))
        im=glow(im,s.cm,s.B(f,(.93,0,.86)),HEAD,.16,.8); return s.spin(im,f,m,1.,idx=(4,5,6,7,10,11))
    def finishk(s,f): return dict(exp=1.45,bloom=.18,contrast=1.10)
def wfg0(M):
    for k,m in M.items():
        if 'wat' in k:
            for n in m.node_tree.nodes:
                if n.type=='OUTPUT_AOV': 
                    for l in list(n.inputs['Value'].links): m.node_tree.links.remove(l)
                    n.inputs['Value'].default_value=0.
class S26(Span):
    """she is on the other side. behind her it rains burning metal"""
    n=124; fstop=2.6; ratio=1.7; spp=18; hk=dict(calm=.9)
    def hero(s,f): e=math.exp(-f/55.); return (146.+.55*f,-8.2+.22*math.sin(f*.07)*e,.003*nz(f,1,1.2)),hero_rot(.004*nz(f,1,.7),.12*math.sin(f*.095)*e,.035*math.sin(f*.095+.8)*e)
    def camf(s,f):
        k=ease(2,94,f); h=np.array(s.hero(f)[0]); c=h+np.array([27.,-2.6,13.5])*(1-k)+np.array([12.6-1.2*ease(80,124,f),-2.15,1.22])*k+np.array([0,.015*nz(f,1,.8),.015*nz(f,1,.9,1)]); y=math.radians(-7.5*(1-k)-.8*k); p=math.radians(-8.*(1-k)+.4*k); return dict(loc=c,tar=c+30.*np.array([-math.cos(y)*math.cos(p),math.sin(y)*math.cos(p),math.sin(p)]),lens=50.+14.*k,roll=0.,focus=float(np.linalg.norm(h+np.array([.35,0,.9])-c)))
    def debris(s):
        r=RNG(12); L=[]
        for i in range(34): t0=r.uniform(-120,112); L.append((t0,np.array([r.uniform(-50,-4),-14.,r.uniform(14,34)]),np.array([r.uniform(-.10,.45),-r.uniform(.14,.62),r.uniform(.05,.75)]),.55+3.1*r.random()**2.2,r.random()*90))
        return L
    def dp(s,d,f): t0,p,v,R,sd=d; t=max(f-t0,0.); return p+v*t+np.array([0,0,-.0085*t*t])
    def build(s,S):
        s.base(S,cars=0,wat=True,near=False); N=s.n; M=s.M; roadval(M); L=[];H=[]; xs=np.arange(118.,330,42.)
        for x in xs:
            for sg in(-1,1)[int(x<215):]: L+=[beam((x,sg*13.9,0),(x,sg*13.9,9.2),.22),beam((x,sg*13.9,9.2),(x,sg*10.9,9.8),.15)]; H.append(box((x,sg*11.4,9.66),(.42,1.7,.10)))
        mesh('poles',*join(L),M['struct'],smooth=False); mesh('heads',*join(H),M['lamp'],smooth=False); all_fg(); roadval(M); wfg0(M); S.motorway_lights([x for x in xs if x<290],330.); s.hl.data.energy=140.
        for p,c,e,sz in(((60.,-70.,30.),(1.,.33,.07),1.1e5,14.),((20.,0.,40.),(1.,.22,.045),6.e4,10.)): l=light('AREA',p,c,0,sz,target=(170.,-7.,.8)); l.visible_camera=False; l.visible_glossy=False; S.power(l,lambda f,e=e:e*(.8+.2*math.sin(f*.83)*math.sin(f*.37+1.)),0,N)
        l=light('AREA',(-1.6,-1.5,1.9),(1.,.36,.09),52.,.5,target=(.1,0,1.)); l.parent=S.root; l.visible_camera=False; l=light('AREA',(2.2,2.8,2.4),(.55,.72,1.),13.,.8,target=(.2,0,1.)); l.parent=S.root; l.visible_camera=False
    def fx(s,im,fg,f,ca,cb):
        m=fgm(fg); r=np.zeros_like(im); L=[]; h=s.shutter/2; cm=s.cm; bl=min(float(cm.coc(np.array([190.]))[0]),16.)
        ly=np.zeros_like(im); A_=np.zeros_like(im); T0=np.ones_like(im)
        for i,(x,y,z,R) in enumerate([(-10.,-9.,30.,6.),(-24.,5.,30.,8.),(-40.,-5.,24.,8.),(-60.,3.,17.,9.)]): L+=[((x+3*math.sin(j*2.+i),y+3*math.cos(j*3.+i),z+j*2.9+((f*.10+i)%2.)),R*(.78-.10*j),1.05-.19*j,.8,i*9.+j*3.,f*.03) for j in range(5)]
        K=[]; sp=[]
        for d in s.debris():
            t=f-d[0]
            if t<0: continue
            p=s.dp(d,f); v=p-s.dp(d,f-1); R=d[3]
            if p[2]>-30.:
                g=RNG(int(d[4]*50)); ph_=g.random(3)*6.28; E_=[(p-v*.20*j+np.array([math.sin(j*.35-f*.5+ph_[0]),math.sin(j*.29-f*.43+ph_[1]),0])*R*.030*j+np.array([0,0,.005*j*j]),R*(.50+.10*math.sin(j*.8+f*.9+ph_[2]))*(1.-.021*j)*(.8+.02*min(j,10)),max(1.12-.052*j,0.),1.0*(1-.022*j),d[4]+j*.12,f*.06) for j in range(40)]; K.append(E_); ly=glow(ly,cm,p,ORANGE,R*3.6,.26); r=glow(r,cm,WX.mirror(p[None]),ORANGE,R*3.,4.0); g=RNG(int(d[4]*100)); n=60; a=g.uniform(0,30,n); e=np.array([s.dp(d,f-u) for u in a]); e=e+g.normal(0,.10,(n,3))*a[:,None]; ly=splat(ly,e-v*h,e+v*h,np.array([1.,.40,.09])[None]*np.exp(-a/12.)[:,None],.07,ca,cb,gain=5.,minr=.6)
            else:
                te=f-(d[0]+(d[2][2]+math.sqrt(d[2][2]**2+4*.0085*(d[1][2]+30)))/(2*.0085))
                if 0<=te<30: c=s.dp(d,f-te); c[2]=-30.; g=RNG(int(d[4]*77)); n=700; an=g.random(n)*6.283; u=np.abs(g.normal(0,.10,n))*R**.5; u=u+.035*g.random(n)*R**.5; vz=g.uniform(.03,.50,n)**1.0*g.uniform(.3,1.,n)*R**.5*np.exp(-(u/.34)**2); q=lambda te:c+np.stack([np.cos(an)*u*te,np.sin(an)*u*te,np.maximum(vz*te-.0085*te*te,0)],1); ly=splat(ly,q(te-.5),q(te+.5),(np.array([.60,.62,.70])*.35+ORANGE*.30)[None]*math.exp(-te/9.)*g.uniform(.2,1.,n)[:,None],.07,ca,cb,gain=.62,minr=.42); ly=glow(ly,cm,c+np.array([0,0,2.+.12*te]),np.array([.55,.42,.40]),2.2+.22*te,.10*math.exp(-te/12.)); r=glow(r,cm,c[None],ORANGE,3.,2.*math.exp(-te/5.))
        ly=draw(ly,cm,L,steps=20,octv=4,st=3,gain=.8); 
        for E_ in K: ly=draw(ly,cm,E_,steps=30,octv=5,st=2,frq=1.7,gain=1.05,amb=(.026,.016,.018))
        ly=glow(ly,cm,np.array([-20.,-4.,34.]),ORANGE,22.,.30+.04*math.sin(f*.9)); X,Y,dd,D_=WX.ground(cm); wm=(D_[...,2]<-1e-3).astype(np.float64); ly=ly+WX.reflect(r,cm,f/24.,wm,slope=.07,k=1.8)
        if bl>1.2: k=np.zeros((2*int(bl)+3,)*2,np.float32); q=k.shape[0]//2; yy,xx=np.mgrid[-q:q+1,-q:q+1]; k[(xx*1.6)**2+yy**2<=bl*bl]=1; k/=k.sum(); ly=cv2.filter2D(ly.astype(np.float32),-1,k).astype(np.float64)       # same lens blur as the plate
        im=im+ly*m[...,None]; im=im+air(ly,cm,.05,40.)*(m*.5+.5)[...,None]; im=glow(im,cm,s.B(f,(.93,0,.86)),HEAD,.12,.7); return s.spin(im,f,m,1.,idx=(4,5,6,7,10,11),rays=False)
    def finishk(s,f): return dict(exp=1.45,bloom=.18,contrast=1.10)
REG={k[1:]:v for k,v in list(globals().items()) if k[0]=='S' and k[1:3].isdigit() and isinstance(v,type) and v.__module__==__name__}
