"""the jump, the mouth, the inside"""
from shots5 import *
T24=math.radians(24.); UDIR=np.array([math.cos(T24),0,math.sin(T24)]); UNRM=np.array([-math.sin(T24),0,math.cos(T24)])
def ramp(q,y=0.,h=0.): return np.array([-75.,0,0])+UDIR*q+UNRM*h+np.array([0,y,0])
def smoothfront(sd,ph,fr,w=8.): d=sd-fr+(ph-.5)*w; return np.clip(d/1.5,0,1)*(1+2.2*np.exp(-(d/9.)**2)*(d>0))
def air(d,cam,k=.14,s=60.): f=d.astype(np.float32); return PO.blur(f,cam.fp*s/1400)*k*np.array([1.,.55,.6])+PO.blur(f,cam.fp*s*3./1400)*k*.7*np.array([1.,.5,.6])
def unmask(pred):
    """objects that stand behind the dragon must not cover it"""
    C={}
    for o in bpy.data.objects:
        if o.type!='MESH' or not pred(o): continue
        for sl in o.material_slots:
            m=sl.material
            if m is None: continue
            if m.name not in C:
                c=m.copy(); C[m.name]=c
                for n in c.node_tree.nodes:
                    if n.type=='OUTPUT_AOV':
                        for l in list(n.inputs['Value'].links): c.node_tree.links.remove(l)
                        n.inputs['Value'].default_value=0.
            sl.link='OBJECT'; sl.material=C[m.name]
def farside(s): kids=set(o.name for o in s.R[1].children); return lambda o:o.name in kids or o.name.split('.')[0] in('pyl','r9','rails','poles','heads')
def loose(S,t,L=.30,m=22):
    """strands that came free and hang across her face"""
    r,nn,rnd=S.hz; k=np.where((r[:,0]>.250)&(np.abs(r[:,1])<.070)&(np.abs(r[:,1])>.010))[0]; k=np.random.default_rng(4).permutation(k)[:520]; r,nn,rnd=r[k],nn[k],rnd[k]; n=len(r); g=np.random.default_rng(9); G=15; gi=np.arange(G); lk=np.argmin(np.linalg.norm(r[:,None]-r[gi][None],axis=2),1); la=g.uniform(-1,1,G)[lk]; lb=g.random(G)[lk]; sd=np.where(r[:,1]+.02*la>0,1.,-1.); out=np.zeros((n,m,3)); out[:,0]=r; p=r+nn*.002; st=L*(.45+.75*lb)*(.85+.3*rnd[:,0])/(m-1); d=nn*.5+np.stack([0*sd+.2,sd*.6,0*sd-.4],1); d/=np.linalg.norm(d,axis=1)[:,None]; T_,HP,HN=S.htree
    for i in range(1,m):
        s=i/(m-1); w=np.clip((s-.18-.22*lb)/.45,0,1)[:,None]; a=2.2*t+la*5-s*4.; tg=np.stack([-.25+.2*np.sin(s*9+la*7),sd*(1.15+.45*la)+.25*np.sin(s*11+lb*9),-.62+.3*np.sin(s*7+la*5)],1)*(1-w)+np.stack([-.95+0*sd,sd*(.45+.3*np.sin(a)),.10+.45*np.sin(a*.8+lb*6)],1)*w+(rnd[:,1:4]-.5)*.34; d=d*.62+tg*.38; d/=np.linalg.norm(d,axis=1)[:,None]; q=p+d*st[:,None]; dd,j=T_.query(q); h=((q-HP[j])*HN[j]).sum(1); push=np.where(dd<.05,np.maximum(.0035+.004*lb-h,0),0); q=q+HN[j]*push[:,None]; d=q-p; d/=np.linalg.norm(d,axis=1)[:,None]; p=p+d*st[:,None]; out[:,i]=p
    c=np.stack([out[lk==j].mean(0) if (lk==j).any() else out[0] for j in range(G)])[lk]; q=(np.linspace(0,1,m)**.7)[None,:,None]*.80; return out*(1-q)+c*q
def closeup(s,S):
    """what the long lens sees: water on the skin, loose hair, lashes, a little blood"""
    o=bpy.data.objects['RBODY']; me=o.data; n=len(me.vertices); P=np.empty(n*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3).astype(float); Nn=np.empty(n*3,np.float32); me.vertices.foreach_get('normal',Nn); Nn=Nn.reshape(-1,3).astype(float); g=RNG(7)
    k=np.where((P[:,0]>.17)&(P[:,2]>1.13)&(P[:,2]<1.345)&(np.abs(P[:,1])<.085)&(Nn[:,0]>-.2))[0]; ec=np.array([[.292,.033,1.245],[.291,-.033,1.245]]); k=k[np.min(np.linalg.norm(P[k][:,None]-ec[None],axis=2),1)>.021]
    f=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',f); 
    v0,f0=lathe([(0,.62),(.5,.50),(.86,.22),(1.,-.05),(.9,-.2)],14); v0=v0[:,[0,2,1]]; D=[];B=[]
    for i in range(260):
        a=g.choice(k); b=k[np.argsort(np.linalg.norm(P[k]-P[a],axis=1))[int(g.integers(1,4))]]; q=g.random(); c=P[a]*(1-q)+P[b]*q; nn=Nn[a]*(1-q)+Nn[b]*q; nn/=np.linalg.norm(nn); t=np.cross(nn,(0,0,1.)); t/=np.linalg.norm(t)+1e-9; u=np.cross(nn,t); z=.00042+.0011*g.random()**3; R=np.stack([t,u*(1.+.5*g.random()),nn*.75],1); (B if (i%90==0 and c[1]>0) else D).append((v0@R.T*z+c,[w[::-1] for w in f0]))
    w,t=new_mat('drops'); tr=t.n('ShaderNodeBsdfTransparent'); gl=t.n('ShaderNodeBsdfGlossy'); gl.inputs[1].default_value=.03; fr=t.n('ShaderNodeFresnel'); fr.inputs[0].default_value=1.45; mx=t.n('ShaderNodeMixShader'); t.L(t.m('ADD',t.m('MULTIPLY',fr.outputs[0],1.3),.03),mx.inputs[0]); t.L(tr.outputs[0],mx.inputs[1]); t.L(gl.outputs[0],mx.inputs[2]); kit.finish(t,mx.outputs[0],fog=False,fg=1); mesh('drops',*join(D),w).parent=S.root; b=simple('bdrops',(.25,.004,.003),.05,0.,coat=1.,fg=1); mesh('bdrops',*join(B),b).parent=S.root if B else None
    L=[]
    for e in ec:
        for i in range(44):
            q=i/43*2-1; ph=q*.95; ep=.40-.30*q*q; dr=np.array([math.cos(ph)*math.cos(ep),math.sin(ph)*math.cos(ep),math.sin(ep)]); p0=e+dr*.0126; dd=dr*.8+np.array([.1,.45*q,.42]); dd/=np.linalg.norm(dd); l_=.0052*(1-.35*abs(q))*g.uniform(.8,1.1); T=np.linspace(0,1,5)[:,None]; L.append(tube(p0+dd*T*l_+np.array([0,0,1.])*T**2*l_*.45,[.00011,.0001,.00008,.00005,.00002],5))
    mesh('lash',*join(L),simple('lashm',(.006,.005,.005),.5,fg=1)).parent=S.root
    h=RD.hair_object(loose(S,0.),bpy.data.materials['hair'],S.hairo.users_collection[0],name='LOOSE',rad=.00007); h.parent=S.root; s.lo=h
def setloose(s,S,t): s.lo.data.position_data.foreach_set('vector',loose(S,t).astype(np.float32).ravel()); s.lo.data.update_tag()
class Air(Span):
    """she is in the air. time almost stands"""
    v=.034; q0=76.6
    def hero(s,f): q=s.q(f); p=ramp(q,0,.10+.010*f**.9); return tuple(p),hero_rot(T24-.0011*f,.03*math.sin(f*.02),0)
class S16(Air):
    """THE picture. behind her: black. then the thing that lived on the tower is there, and opens its mouth"""
    n=118; fstop=None; spp=16; shutter=.5; v=.125; q0=76.8
    def camf(s,f): k=ease(-10,84,f); c=ramp(66.0+.046*f+7.0*k,.5-.4*k,.55+.75*k); e=T24+.03-.015*k; return dict(loc=c,tar=c+np.array([math.cos(e),-.012+.010*k,math.sin(e)]),lens=22.+2.*k,roll=.035*(1-k),focus=13.)
    def front(s,f): return 800-845*ease(16,37,f)**1.35
    def jaw(s,f): return .05+.47*ease(44,104,f)+.010*math.sin(f*.11)
    def spine(s,f): 
        q=150.-.030*f; H=2.2; a=math.tan(math.radians(25.)*(1-ease(52,112,f))+.02); return path([ramp(q,0,H),ramp(q+26,0,H+26*a),ramp(q+58,0,H+52*a+3),ramp(q+90,2,60*a+6),(160,34,120),(214,84,128),(280,96,104),(330,30,72),(400,-70,84),(480,-118,130),(580,-70,205),(690,40,262),(800,120,300),(900,160,320)])
    def glowk(s,f): return ease(28,40,f)*(.55+.45*ease(46,100,f))
    def build(s,S):
        s.base(S,cars=0); N=s.n; s.hl.data.energy=60.
        for q,h,e,sz in((104.,2.,3.0e4,9.),(100.,9.,1.2e4,5.)):
            l=light('AREA',tuple(ramp(q+14,0,h)),(1.,.045,.014),0,sz,target=tuple(ramp(80,0,0))); l.visible_glossy=False; S.power(l,lambda f,e=e:e*s.glowk(f),0,N); l.visible_camera=False
        l=light('AREA',tuple(ramp(118.,0,-3.)),(.10,.30,1.),0,6.,target=tuple(ramp(80,0,0))); l.visible_glossy=False; S.power(l,lambda f:1.1e4*s.glowk(f)*ease(60,100,f),0,N); l.visible_camera=False
        for sy in(-5.,5.): l=light('AREA',tuple(ramp(56.,sy,3.)),(.62,.78,1.),420.,1.2,target=tuple(ramp(80,0,.8))); l.visible_camera=False; l.visible_glossy=False                              # guards behind us
        unmask(farside(s))
    def per(s,S,f): S.hair(f/24.*.16+3.,**s.hk)
    def dragon(s,im,f,ca,cb,mask,gain=1.0):
        D=drag(760.); t=f/24.*.35; h=s.shutter/2; A=D.place(s.spine(f-h),t-h/24*.35,s.jaw(f-h),jit=.10); B=D.place(s.spine(f+h),t+h/24*.35,s.jaw(f+h),jit=.10); P,c,sz,b,sd,ph,nr=A; on=smoothfront(sd,ph,s.front(f)); sh=shade(P,nr,s.cm.loc,.03,.16); ax=(P-ramp(150.-.03*f,0,2.2))@UDIR; rr=np.linalg.norm(P-ramp(150.-.03*f,0,2.2)-np.outer(ax,UDIR),axis=1); thr=(sd>1)&(ax>0)&(ax<78)&(rr<14.); sh=np.where(thr,np.maximum(sh,.62*np.exp(-ax/60.)),sh); b=b*sh*on*np.where(np.arange(len(b))>=len(D.body)+len(D.head),.30,1.); d=np.zeros_like(im); splat(d,P,B[0],c*b[:,None],sz*.72,ca,cb,fog=dict(rho=.0009,H=60.,base=.0006),mask=mask,gain=gain,minr=.6); return d
    def fx(s,im,fg,f,ca,cb):
        m=1-fg; traffic(im,s.cm,f*.2,mask=m,gain=.5); d=s.dragon(im,f,ca,cb,m); im=im+d+air(d,s.cm,.10)*(m*.82+.18)[...,None]
        r=RNG(3); n=260; g=s.glowk(f); p0=ramp(76.4)+np.outer(r.uniform(-3,4,n),UDIR)+np.outer(np.abs(r.normal(.2,.6,n)),UNRM); p0[:,1]=r.normal(0,.7,n); v=np.outer(r.uniform(0,.02,n),UDIR)+np.outer(r.uniform(-.003,.008,n),UNRM); P=p0+v*f; tw=np.clip(np.sin(r.random(n)*6.28+f*r.uniform(.03,.2,n)),0,1)**2*np.clip(np.linalg.norm(P-s.cm.loc,axis=1)/3.5-1.,0,1); splat(im,P,P,(np.array([1.,.10,.04])*g*1.3+HEAD*.35)[None]*tw[:,None],.006*r.uniform(.4,1.4,n),ca,cb,gain=2.2,minr=.45)
        return glow(im,s.cm,s.B(f,(-1.04,0,1.03)),TAIL,.16,.35)
    def finishk(s,f): return dict(exp=1.45,bloom=.17,contrast=1.13)
class S17(Air):
    """the light of the mouth arrives on her face. profile, nearly black, one red edge"""
    n=52; fstop=2.0; ratio=1.5; v=.018; q0=80.; spp=26; hk=dict(calm=1.35,up=.03,clump=.90,L=.50)
    def camf(s,f): k=f/52.; c=s.B(f,(.60-.16*k,-2.02+.10*k,1.16+.03*k)); t=s.B(f,(.245-.02*k,.0,1.212)); return dict(loc=c,tar=t,lens=92.,up=(0,0,1.),roll=.05-.02*k,focus=float(np.linalg.norm(s.B(f,(.285,-.035,1.24))-c)))
    def build(s,S):
        s.hlp=60.; s.base(S,cars=4); N=s.n; closeup(s,S); dl=[o for o in bpy.data.objects if o.type=='LIGHT' and abs(o.data.energy-.35)<.01][0]; dl.data.energy=.05; s.hl.data.energy=60.
        def A(p,c,e,z,fn=None,zy=None): l=light('AREA',p,c,e if fn is None else 0,z,size_y=zy or z,target=(.2,0,1.22)); l.parent=S.root; l.visible_camera=False; (S.power(l,lambda f:e*fn(f),0,N) if fn else None); return l
        A((2.6,1.5,1.5),(1.,.05,.016),62.,.55,lambda f:ease(2,24,f)**1.2); A((3.6,-.15,.55),(1.,.045,.014),80.,.8,lambda f:ease(16,46,f)**1.4)                     # first only the edge, then it opens over the face
        A((-1.5,1.9,2.3),(.45,.68,1.),46.,.5); A((-2.4,1.2,.9),(1.,.10,.04),26.,.5,lambda f:ease(10,40,f)); A((-2.6,-.6,1.9),(.40,.62,1.),9.,.5); A((-1.1,-1.5,2.5),(.42,.62,1.),17.,.35); A((1.2,-3.,3.4),(.30,.42,.70),2.2,1.6)
    def per(s,S,f): S.hair(f/24.*.20+1.,**s.hk); setloose(s,S,f/24.*.9)
    def fx(s,im,fg,f,ca,cb):
        w=np.clip(fg if fg.ndim==2 else fg[...,0],0,1)[...,None]; R,G,B=im[...,0],im[...,1],im[...,2]; red=np.maximum(R-1.55*np.maximum(G,B),0); base=im.copy(); base[...,0]=R-red; base[...,1]=np.minimum(G,.5*(base[...,0]+B)*.98); l=base.max(-1,keepdims=True); q=.46+.54*np.clip((l-.16)/.30,0,1); q=np.minimum(q,1.); g=base*q*np.array([.90,.97,1.12]); g[...,0]+=red*1.12; im=im*(1-w)+g*w          # she stays a dark shape: only the dragon may light her
        r=RNG(4); n=9000; k=r.integers(0,60,n); an=r.integers(0,84,n)/84.*6.283+k*.05; x=-9.+k*.62-f*.045; R=8.4+.9*np.sin(k*1.7); y=R*np.cos(an)*1.05; z=1.1+R*np.sin(an)*.92; g=np.clip((f*1.2-4+ (x+9)*.0+k*.0-(37.-k*.62)*.42)/9.,0,1)
        P=np.array([s.B(f,q) for q in np.stack([x,y,z],1)[:]]) if n<400 else np.stack([x,y,z],1)@np.array(s.hero(f)[1]).T+np.array(s.hero(f)[0]); c=np.where((k%5==0)[:,None],np.array([.75,.86,1.])*.55,np.where((r.random(n)<.16)[:,None],BLUE,np.where((r.random(n)<.35)[:,None],HOT,RED))); u=np.unique(k*100+np.round((an-k*.05)*84/6.283).astype(int),return_index=True)[1]; im=splat(im,P[u],P[u],c[u]*(g*r.uniform(.15,1.,n)**1.5*.8)[u][:,None],.05,ca,cb,mask=1-fg,gain=1.5,minr=.6)
        n=20; p=np.stack([r.uniform(-.3,.9,n),r.uniform(-.22,.12,n),r.uniform(1.02,1.5,n)],1)+np.outer(np.full(n,f),[-.0015,0,.0006]); P=np.array([s.B(f,q) for q in p]); g=ease(4,38,f); return splat(im,P,P,(np.array([1.,.08,.03])*(.1+g*.6)+HEAD*.05)[None]*r.uniform(.1,1,n)[:,None],.0010,ca,cb,gain=1.6,minr=.5)
    def finishk(s,f): return dict(exp=1.5,bloom=.17,contrast=1.08)
class S18(Air):
    """full speed. sand in a storm"""
    n=54; fstop=None; spp=16; shutter=.6; W=5.3
    def hero(s,f): return (0,.05*math.sin(f*.21),.04*math.sin(f*.33)),hero_rot(.02*math.sin(f*.27),.10*math.sin(f*.13),0)
    def camf(s,f): k=f/54.; c=np.array([-6.6+1.5*k,-.95+1.5*k,1.25+.35*math.sin(k*3.)]); c+=np.array([.05*nz(f,1,1.9),.05*nz(f,1,2.3,1),.045*nz(f,1,2.1,2)]); return dict(loc=c,tar=np.array([8.,.15*nz(f,1,.8),.85]),lens=19.,roll=-.22+.42*k,focus=8.)
    def build(s,S):
        SIMPLEFOG[0]=True; pano_world(.55); setfog(zcam=1.); M=mats(); s.M=M; S.hero(); N=s.n; S.anim(S.root,s.hero,0,N); S.spin(S.rw,lambda f:f*1.6,0,N); S.spin(S.fw,lambda f:f*1.5,0,N); all_fg()
        for i,(p,c,e,sz) in enumerate([((3.,0,5.5),(1.,.04,.012),900.,2.2),((1.,4.6,1.5),(1.,.06,.015),620.,1.6),((1.,-4.6,1.2),(1.,.04,.012),620.,1.6),((4.5,0,-3.5),(.08,.28,1.),520.,2.),((-1.5,2.5,4.),(.10,.32,1.),420.,1.),((8.,0,1.2),(1.,.05,.015),900.,2.)]):
            l=light('AREA',p,c,0,sz,target=(0,0,1.)); l.visible_camera=False; r=RNG(i); w=r.uniform(.35,.8); S.power(l,lambda f,e=e,w=w,i=i:e*(.35+1.1*max(math.sin(f*w*2.2+i*2.),0)**2),0,N)
    def per(s,S,f): S.hair(f/24.,**s.hk)
    def spine(s,f): h=-(70+s.W*f); x=np.arange(h,h+800,4.); return np.stack([x,5.*np.sin(x*.011+f*.02),1.+4.*np.sin(x*.013+1.+f*.017)-0*x],1)+np.array([0,-5.*math.sin(f*.02),-4.*math.sin(1.+f*.017)])
    def fx(s,im,fg,f,ca,cb):
        m=1-fg; D=drag(760.); h=s.shutter/2; A=D.place(s.spine(f-h),f/24.,.5,jit=.25); B=D.place(s.spine(f+h),f/24.,.5,jit=.25); P,c,sz,b,sd,ph,nr=A; d=np.zeros_like(im); k=(P[:,0]>-12)&(sd>2); fr=np.where(np.abs(nr).sum(1)>0,.75,.5)*np.exp(-np.maximum(P[:,0],0)/75.)*np.where(c[:,2]>c[:,0],.70,1.)*(.30+1.0*np.exp(-np.maximum(P[:,0],0)/26.)); dist=np.linalg.norm(P-s.cm.loc,axis=1); near=np.clip(dist/9.,.25,1.); splat(d,P[k],B[0][k],(c*(b*fr*near)[:,None])[k],.10,ca,cb,mask=None,gain=1.35,minr=.55)
        r=RNG(21); n=2600; q=r.random((n,4)); x=((q[:,0]*170-s.W*1.25*f)%170)-14; a=q[:,1]*6.283+x*.02+f*.03; R=1.5+7.5*np.sqrt(q[:,2]); Q=np.stack([x,np.cos(a)*R,1.+np.sin(a)*R],1); V=np.array([-s.W*1.25*s.shutter,0,0]); col=np.where((q[:,3]<.12)[:,None],BLUE*np.array([.3,.9,.9]),np.where((q[:,3]<.5)[:,None],HOT,RED)); splat(d,Q,Q+V,col*(.35+.9*r.random(n))[:,None]*np.exp(-np.maximum(x,0)/60.)[:,None],.045,ca,cb,gain=1.9,minr=.5)
        x,y,_=s.cm.proj(np.array([[120.,0,1.]])); yy,xx=np.mgrid[0:s.cm.H,0:s.cm.W]; g=np.exp(-(((xx-x[0])/620.)**2+((yy-y[0])/360.)**2)); d=d+(g[...,None]*np.array([.016,.001,.001]))
        near=im*fg[...,None]; far=im*(1-fg[...,None]); return far*.42+near+(d+air(d,s.cm,.055)*np.array([1.,.45,.55]))*(m*.93+.07)[...,None]
    def finishk(s,f): return dict(exp=1.35,bloom=.12,contrast=1.24)
class S19(Air):
    """one of them passes a finger away from her cheek"""
    n=40; fstop=2.4; ratio=1.6; spp=24; shutter=.5; hk=dict(calm=.35,up=-.02,clump=.5)
    def hero(s,f): return (0,.008*math.sin(f*.21),.006*math.sin(f*.33)),hero_rot(.01*math.sin(f*.17),.03*math.sin(f*.09),0)
    def camf(s,f): k=f/40.; return dict(loc=np.array([1.22-.10*k,-.62+.10*k,1.36+.03*k]),tar=np.array([.27,.070,1.236]),lens=74.,roll=.05-.03*k,focus=float(np.linalg.norm(np.array([.29,.02,1.24])-np.array([1.22-.10*k,-.62+.10*k,1.36+.03*k]))))
    def dx(s,f): u=(f-20.)/20.; return .27-.42*u-1.7*np.sign(u)*max(abs(u)-.55,0)**1.6*3.
    def build(s,S):
        SIMPLEFOG[0]=True; pano_world(.35); setfog(zcam=1.); M=mats(); s.M=M; S.hero(); N=s.n; S.anim(S.root,s.hero,0,N); closeup(s,S); all_fg(); r=RNG(3)
        def dr(name,fn,rs,k):
            R=empty(name); lm=bpy.data.materials.get('dlamp') or emis('dlamp',(1.,.05,.014),26.,fog=False,fg=1); lb=bpy.data.materials.get('dlampb') or emis('dlampb',(.06,.28,1.),22.,fog=False,fg=1)
            for q,(g_,mm) in CR.drone().items(): o=mesh(name+q,*g_,(lb if k%4==3 else lm) if q=='lamp' else mm,smooth=False); o.parent=R
            S.anim(R,fn,0,N); return R
        s.d0=lambda f:(s.dx(f),.158+.006*math.sin(f*.13),1.238+.006*math.sin(f*.2)); dr('D0',lambda f:(s.d0(f),(-1.02+.10*math.sin(f*.16),-.10,.10+f*.006)),1.,0)
        L=[]
        for i in range(9):
            y=r.uniform(.55,1.9)*(1 if r.random()<.6 else -1); z=r.uniform(.7,2.); x0=r.uniform(-1.5,3.2); v=r.uniform(.05,.12); fn=lambda f,x0=x0,y=y,z=z,v=v:((x0-v*(f-20),y,z),(.1,-.1,.3)); dr('D%d'%(i+1),fn,1.,i); L.append(fn)
        s.others=L
        for p,c,e,sz in(((1.5,1.5,1.9),(1.,.05,.014),26.,.6),((.3,1.4,.9),(1.,.05,.014),12.,.4),((-1.2,.9,2.),(.10,.32,1.),24.,.5),((-1.,-1.4,1.7),(.12,.36,1.),16.,.5),((2.2,-1.6,2.),(.40,.5,1.),3.2,.5)): l=light('AREA',p,c,e,sz,target=(.25,0,1.24)); l.visible_camera=False
        l=light('POINT',(0,0,0),(1.,.06,.016),1.6,.05); S.anim(l,lambda f:((s.d0(f)[0]+.02,s.d0(f)[1]-.02,s.d0(f)[2]+.03),(0,0,0)),0,N); l.visible_camera=False
    def per(s,S,f): S.hair(f/24.*.6+2.,**s.hk); setloose(s,S,f/24.*2.2)
    def fx(s,im,fg,f,ca,cb):
        r=RNG(9); n=620; q=r.random((n,5)); x=((q[:,0]*16-.34*f*(1+q[:,4]))%16)-4; a=q[:,1]*6.283; R=.9+5.*q[:,2]; P=np.stack([x,np.cos(a)*R,1.3+np.sin(a)*R],1); V=np.stack([-.34*(1+q[:,4])*s.shutter,0*x,0*x],1); col=np.where((q[:,3]<.3)[:,None],BLUE,np.where((q[:,3]<.55)[:,None],HOT,RED)); near=np.linalg.norm(P-s.cm.loc,axis=1)>.8; d=np.zeros_like(im); splat(d,P,P+V,col*near[:,None],.03,ca,cb,gain=2.2,minr=.6); d=.62*cv2.GaussianBlur(d.astype(np.float32),(0,0),7.)+.38*cv2.GaussianBlur(d.astype(np.float32),(0,0),2.2)
        return im+(d+air(d,s.cm,.10,20.))*(1-fg*.97)[...,None]+np.array([.010,.002,.004])*(1-fg)[...,None]
    def finishk(s,f): return dict(exp=1.45,bloom=.17,contrast=1.10)
# ---- over the bridge
_P={}
def overpath():
    if 'o' not in _P: _P['o']=path([(-1700,0,13.4),(-1000,0,13.4),(-420,0,13.4),(-200,0,13.4),(-110,0,13.4),ramp(3,0,13.2),ramp(38,0,13.2),ramp(76,0,14.),(24,0,54),(62,2,66),(120,14,78),(190,44,86),(270,60,104),(360,30,142),(460,-24,196),(580,-30,262),(710,40,322),(850,120,380),(1000,130,430)])
    return _P['o']
def headat(x): C=overpath(); return C[int(np.argmin(np.abs(C[:,0]-x))):]
def slide(u):
    """spine whose head joint has moved u metres along the path, from far to near"""
    C=overpath(); n=len(C); i=u/2.; k=max(n-1-int(math.floor(i)),1); q=i-math.floor(i); h=C[k]*(1-q)+C[k-1]*q; return np.vstack([h,C[k:] if q>.02 else C[k+1:]])
def usel(x): C=overpath(); return (len(C)-1-int(np.argmin(np.abs(C[:,0]-x))))*2.
def structfg(M,v=1.):
    for k in('struct','road','lamp'):
        for n in M[k].node_tree.nodes:
            if n.type=='OUTPUT_AOV':
                for l in list(n.inputs['Value'].links): M[k].node_tree.links.remove(l)
                n.inputs['Value'].default_value=v
class Wide(Span):
    static=True; fstop=None; res=(1920,804); spp=24; near=(100,0); blue=.32; tall=1.
    def city(s,S,hero=False):
        from world import full_city; M,c=full_city(maxl=40,near=s.near); water(M); s.R=bridge(M,24.,True); setfog(zcam=float(s.camf(0)['loc'][2]),amount=.62); s.M=M; structfg(M)
    def body(s,im,fg,f,ca,cb,u,jaw=.3,gain=2.4,on=None,k=.10,refl=1.5,tint=1.):
        D=drag(760.); t=f/24.; h=s.shutter/2; w=s.W; A=D.place(slide(u-w*h),t-h/24,jaw,jit=.12); B=D.place(slide(u+w*h),t+h/24,jaw,jit=.12); P,c,sz,b,sd,ph,nr=A; b=b*shade(P,nr,s.cm.loc,.06,.24)*(1. if on is None else on(P,sd,ph))*np.where(c[:,2]>c[:,0],s.blue,1.)*np.where(np.arange(len(b))>=len(D.body)+len(D.head),.45,1.); vis=~hidden(P,s.cm.loc); F=dict(rho=.0009,H=60.,base=.00030); d=np.zeros_like(im); splat(d,P,B[0],c*(b*tint)[:,None],sz,ca,cb,fog=F,mask=1-fg,gain=gain,minr=.6,vis=vis)
        r=np.zeros((int(im.shape[0]*s.tall),im.shape[1],3)); splat(r,WX.mirror(P),WX.mirror(B[0]),c*(b*tint)[:,None],sz,ca.tall(s.tall),cb.tall(s.tall),fog=F,gain=gain*1.2,minr=.8,vis=vis); s.refl=r; return d+air(d,s.cm,k)*(1-fg*.6)[...,None]
class S20(Wide):
    """from outside: still a dragon. every scale in place"""
    n=58; W=2.3; tall=2.2
    def camf(s,f): return dict(loc=np.array([-205.,-232.,-21.]),tar=np.array([-205+300*math.cos(.575),-232+300*math.sin(.575),1.]),lens=26.*(1+.05*f/58),roll=0.)
    def build(s,S): s.city(S)
    def fx(s,im,fg,f,ca,cb):
        g=ground_mask(s.cm,fg); g[:int(402+122*(1+.05*f/58)/1.026)]=0; im=WX.citywater(im,s.cm,fg,f/24.,k=1.7,slope=.14,mask=g*(1-fg)); im=WX.lowfog(im,s.cm,fg,f/24.,up=46.,dn=22.,k=.5); traffic(im,s.cm,f+60,mask=1-fg,gain=.6); d=s.body(im,fg,f,ca,cb,usel(70.)+s.W*f,.32); im=im+d; im=s.spin(im,f,None,1.3,rays=False); r_=WX.reflect(s.refl,s.cm,f/24.,g*(1-fg),slope=.085,k=1.9,n=17); l=np.clip(r_[...,:1]*2.2,0,.55); return im*(1-l)+r_*np.array([1.12,.34,.30])+r_.min(-1,keepdims=True)*np.array([0,.25,.7])          # red light on dark water stays red
    def finishk(s,f): return dict(exp=1.62,bloom=.19,contrast=1.22)
REG={k[1:]:v for k,v in list(globals().items()) if k[0]=='S' and k[1:3].isdigit() and isinstance(v,type) and v.__module__==__name__}
