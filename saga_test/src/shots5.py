"""the bridge: it splits, it rises, she does not brake"""
from shots3 import *
AMB=np.array([1.,.33,.035])
class Span(Road):
    """everything on the bridge. path parameter q: metres from the hinge along the road, uphill"""
    TH=24.; v=2.; q0=-70.; lanes=((-24,-4.2),(-27,3.6),(-34,-8.),(-37,.4),(-45,7.6),(-48,-4.6),(-57,3.),(-63,-8.4)); hlp=2200.; pose=(0,0)
    def ang(s,f): return s.TH
    def up(s,q,h=0.,y=0.,th=None):
        t=math.radians(s.TH if th is None else th); w=1.3; a=t*ease(-w,w,q); q2=max(q,0.); r=np.array([-75.+min(q,0)+q2*math.cos(t),y,q2*math.sin(t)]); return r+np.array([-math.sin(a),0,math.cos(a)])*h,a
    def q(s,f): return s.q0+s.v*f
    def hero(s,f): p,a=s.up(s.q(f)); return tuple(p+np.array([0,0,.004*nz(f,1,1.6)])),hero_rot(a+.006*nz(f,1,.7),0,0)
    def carpos(s,i,f): dx,y=s.lanes[i]; p,a=s.up(s.q(f)+dx,0,y); return p
    def per(s,S,f):
        if hasattr(S,'hz'): S.hair(f/24.,**s.hk)
        for m in(s.M['water'],s.M['led']): m.node_tree.nodes['time'].outputs[0].default_value=f/24.
    def base(s,S,hero=True,full=False,cars=6,wat=False,near=True):
        N=s.n; SIMPLEFOG[0]=True; pano_world(1.); setfog(zcam=1.,amount=1.); M=mats(); s.M=M; s.R=bridge(M,s.TH,full)
        if wat: water(M)
        if not full: roadmesh('r0',-420,-75.2,M); roadmesh('r9',75.2,420,M); mesh('rails',*join(rails(-420,-75.5)+rails(75.5,300)),M['struct'],smooth=False)
        if not full and near:
            L=[];H=[]; xs=list(np.arange(-400,-110,42.))+[118.,160.,202.]
            for x in xs:
                for sg in(-1,1): L+=[beam((x,sg*13.9,0),(x,sg*13.9,9.2),.22),beam((x,sg*13.9,9.2),(x,sg*10.9,9.8),.15)]; H.append(box((x,sg*11.4,9.66),(.42,1.7,.10)))
            mesh('poles',*join(L),M['struct'],smooth=False); mesh('heads',*join(H),M['lamp'],smooth=False)
        for sg in(-1,1): S.anim(s.R[sg],lambda f,sg=sg:((sg*75.,0,0),tuple(Euler((0,-math.radians(s.ang(f)),0 if sg<0 else math.pi)))),0,N)
        if hero:
            S.hero(); S.anim(S.root,s.hero,0,N); S.spin(S.rw,lambda f:f*s.v*.73,0,N); S.spin(S.fw,lambda f:f*s.v*.78,0,N)
            l=light('AREA',(-1.06,0,1.03),(1.,.03,.01),3.5,.14,size_y=.03,rot=(0,math.radians(90+12),0)); l.parent=S.root; l.data.spread=2.6; s.tl=l
            l=light('SPOT',(.93,0,.86),(.86,.93,1.),500,.03,spot=1.0,target=(12,0,-.1)); l.parent=S.root; s.hl=l
            l=light('AREA',(DC+DN*.02).tolist(),(.35,.8,1.),.35,.12,size_y=.07,target=(DC+DN).tolist()); l.parent=S.root; l.visible_glossy=False; l.visible_camera=False
        S.cars(); s.cr=[]
        for i in range(cars):
            o=S.carinst(); S.anim(o,lambda f,i=i:(tuple(s.carpos(i,f)),(0,-s.up(s.q(f)+s.lanes[i][0])[1],0)),0,N); s.cr.append(o)
            if i<4: S.headlamps(o,s.hlp)
        all_fg()
    # ---- the spinning lamps: on the leaf tips and on the portals
    def beacons(s,f):
        a=math.radians(s.ang(f)); L=[]
        for sg in(-1,1):
            for y in(-13.6,13.6):
                for q in(74.2,38.): L.append((np.array([sg*(75-q*math.cos(a)+1.9*math.sin(a)),y,q*math.sin(a)+1.9*math.cos(a)]),len(L)))
        for sg in(-1,1):
            for y in(-15.2,15.2): L.append((np.array([sg*77.,y,3.4]),len(L)))
        return L
    def spinlights(s,S,idx,power=9000.):
        for P,i in s.beacons(0):
            if i not in idx: continue
            l=light('SPOT',(0,0,0),tuple(AMB),power,.10,spot=.95,target=(1,0,0)); l.data.spot_blend=1.; l.visible_camera=False
            S.anim(l,lambda f,i=i:(tuple(s.beacons(f)[i][0]),(math.pi/2-.10,0,f*.36+i*1.9-math.pi/2)),0,s.n)
    def spin(s,im,f,mask=None,k=1.,idx=None,rays=True):
        for P,i in s.beacons(f):
            if idx is not None and i not in idx: continue
            a=f*.36+i*1.9; D=np.array([math.cos(a),math.sin(a),-.10]); v=s.cm.loc-P; d=np.linalg.norm(v); c=max(float(D@v)/d,0.); g=.35+6.*c**14; im=glow(im,s.cm,P,AMB,.55,1.5*g*k,mask); im=glow(im,s.cm,P,AMB*np.array([1,.8,.6]),3.2,.10*g*k,mask); im=glow(im,s.cm,P,np.array([1.,.62,.25]),.13,7.*k*(.5+g*.4),mask)
            if rays:
                for sg in(1,): t=np.linspace(.5,26,40)[:,None]; Q=P+D*t*sg; e=np.exp(-t/10.)*(.3+.7*(1-c)); splat(im,Q,Q,AMB[None]*e*.0011*k,.35+t[:,0]*.13,s.cm,s.cm,mask=mask,minr=1.,maxsig=90.,gain=1.)
        return im
class S11(Span):
    """steel groans. the teeth of the road let go"""
    n=42; fstop=2.8; ratio=1.5; TH=0.; spp=18
    def ang(s,f): return .12+10.5*ease(2,58,f)**1.1
    def lf(s,f,p,sg=-1):
        a=math.radians(s.ang(f)); x,y,z=p; return np.array([sg*(75-(x*math.cos(a)-z*math.sin(a))),y,x*math.sin(a)+z*math.cos(a)])
    def camf(s,f): k=f/42.; c=s.lf(f,(75.30,-3.4+.5*k,.92-.04*k)); t=s.lf(f,(75.46,-1.3+.5*k,.10)); return dict(loc=c,tar=t,lens=24.,roll=.03-.05*k,focus=2.1)
    def build(s,S):
        s.base(S,hero=False,cars=0,wat=True); M=s.M; m,t=new_mat('teeth'); co=t.n('ShaderNodeTexCoord').outputs['Object']; n=t.noise(co,6.,5,.65); n2=t.noise(t.v('MULTIPLY',co,(4.,60.,20.)),1.,3,.6); r=t.sstep(.50,.72,n); kit.finish(t,pbr(t,t.mix(r,(.13,.135,.145),(.060,.020,.007)),t.m('ADD',t.m('MULTIPLY',r,.40),t.m('MULTIPLY',n2,.32)),t.m('SUBTRACT',1.,r),normal=t.bump(t.m('ADD',n,t.m('MULTIPLY',n2,.4)),.5,.006)),fg=1)
        hz,t=new_mat('hazard'); co=t.n('ShaderNodeTexCoord').outputs['Object']; x,y,z=t.sep(co); st=t.m('GREATER_THAN',t.m('FRACT',t.m('MULTIPLY',t.m('ADD',x,y),1.6)),.5); w=t.sstep(.40,.62,t.noise(co,7.,5,.7)); kit.finish(t,pbr(t,t.mix(w,t.mix(st,(.012,.012,.013),(.34,.17,.012)),(.03,.03,.032)),.42,0,coat=.4,normal=t.bump(w,.4,.003)),fg=1)
        for sg in(-1,1):
            T=[]; 
            for k in range(-26,27): y=k*.46+(.23 if sg>0 else 0); T.append(box((75.10,y,-.055),(.62,.205,.13)))
            for y in(-12.2,12.2): pass
            T.append(box((74.62,0,-.04),(.42,25.6,.105))); o=mesh('teeth',*join(T),m,smooth=False); bevel(o,.012,2); o.parent=s.R[sg]
            B=[lathe([(0,.028),(.030,.028),(.036,.016),(.036,0)],6) for _ in range(1)]; bb=[]
            for k in range(-50,51): v,f=B[0]; bb.append((np.asarray(v)[:,[0,2,1]]+np.array([74.55,k*.25,.012]),[q[::-1] for q in f]))
            o=mesh('bolts',*join(bb),m,smooth=False); o.parent=s.R[sg]; o=mesh('haz',*box((74.18,0,.004),(.36,25.6,.012)),hz,smooth=False); o.parent=s.R[sg]
            bk=mesh('girder',*join([box((74.86,0,-.8),(.10,25.8,1.4)),box((74.92,0,-1.45),(.35,25.8,.10))]+[box((74.95,y,-.8),(.16,.06,1.35)) for y in np.arange(-12.5,12.6,1.25)]),M['struct'],smooth=False); bk.parent=s.R[sg]
        s.spinlights(S,(0,1,4,5),2600.); l=light('AREA',(6.,-9.,9.),(.55,.72,1.),160.,3.,target=(0,0,0)); l.visible_glossy=False; l=light('AREA',(-9,14.,10.),(.55,.72,1.),700.,3.,target=(0,1,0)); l.visible_glossy=False
        
        for y,e in((-1.5,60.),(3.,110.),(8.,170.)):
            l=light('AREA',(0,y,-1.),(1.,.34,.07),e,.5,size_y=3.,target=(0,y,4)); l.visible_camera=False; S.anim(l,lambda f,y=y:((0,y,75*math.sin(math.radians(s.ang(f)))-2.4),(math.pi,0,0)),0,s.n)
    def per(s,S,f): [setattr(m.node_tree.nodes['time'].outputs[0],'default_value',f/24.) for m in(s.M['water'],s.M['led'])]
    def fx(s,im,fg,f,ca,cb):
        m=1-fg; r=RNG(2); n=900; t0=r.uniform(-14,40,n); a=f-t0; y=r.uniform(-6,8,n); p0=np.array([s.lf(8+0*f,(75.15,0,-.10))]*n); p0[:,1]=y; p0[:,0]+=r.normal(0,.10,n); v=np.stack([r.normal(0,.010,n),r.normal(0,.006,n),r.uniform(-.02,.03,n)],1)
        up=s.lf(f,(75.,0,0))[2]-s.lf(8,(75.,0,0))[2]; P=lambda q:p0+v*(q-t0)[:,None]+np.stack([0*t0,0*t0,-.0082*np.maximum(q-t0,0)**2+up*0],1)
        k=(a>0)&(a<26); c=np.where((r.random(n)<.5)[:,None],AMB,np.array([.55,.75,1.]))*r.uniform(.2,1.,n)[:,None]*k[:,None]; splat(im,P(f-.12)+np.array([0,0,up*.8]),P(f+.12)+np.array([0,0,up*.8]),c,.0016,ca,cb,gain=5.,minr=.5); r=RNG(8); y=np.linspace(-3.,12,60); g=math.radians(s.ang(f)); M_=np.stack([0*y,y,0*y+75*math.sin(g)-.5],1); splat(im,M_,M_,AMB[None]*.034*ease(6,26,f)*(.6+.8*r.random((60,1))),.42,ca,ca,mask=1-fg*.75,minr=1.,maxsig=120.); return s.spin(im,f,1-fg*.7,.8,idx=(4,5,2,3,6,7),rays=True)
    def finishk(s,f): return dict(exp=2.0,bloom=.17,contrast=1.10)
class S12(Span):
    """the whole bridge opens like a mouth. low over the water"""
    n=84; TH=0.; res=(1280,536); spp=14; v=1.6; q0=-150.; hlp=3000.
    def ang(s,f): return 1.2+22.8*ease(-14,96,f)
    def camf(s,f): k=ease(-6,90,f); return dict(loc=np.array([-104.+9*k,-176.,-24.+1.5*k]),tar=np.array([-15.+4*k,0,17.]),lens=27.,roll=0.)
    def build(s,S): s.base(S,hero=True,full=True,cars=8,wat=True); s.spinlights(S,(0,1,2,3,4,5,8,9),26000.)
    def per(s,S,f): [setattr(m.node_tree.nodes['time'].outputs[0],'default_value',f/24.) for m in(s.M['water'],s.M['led'])]
    def fx(s,im,fg,f,ca,cb):
        r=np.zeros_like(im); 
        def lamps(o,mir=False):
            Z=lambda P:WX.mirror(np.atleast_2d(P)) if mir else np.atleast_2d(P)
            for i in range(len(s.lanes)):
                c=s.carpos(i,f)
                for sy in(-.58,.58): o=glow(o,s.cm,Z(c+np.array([2.4,sy,.7])),HEAD*np.array([.8,.92,1.1]),1.6,.9,None if mir else m)
            h=np.array(s.hero(f)[0]); o=glow(o,s.cm,Z(h+np.array([-1.,0,1.])),TAIL,.9,2.2,None if mir else m); o=glow(o,s.cm,Z(h+np.array([.9,0,.86])),HEAD,1.2,1.6,None if mir else m); return o
        m=1-fg*.75; im=WX.citywater(im,s.cm,fg,f/24.); im=WX.lowfog(im,s.cm,fg,f/24.); im=lamps(im); im=s.spin(im,f,1-fg*.6,1.5)
        for P,i in s.beacons(f): r=glow(r,s.cm,WX.mirror(P[None]),AMB,2.2,1.6)
        r=lamps(r,True); tw=ground_mask(s.cm,fg); return im+WX.reflect(r,s.cm,f/24.,tw,slope=.07,k=1.5)
    def finishk(s,f): return dict(exp=1.6,bloom=.18,contrast=1.12)
def ground_mask(cam,fg):
    X,Y,d,D=WX.ground(cam); return (D[...,2]<-1e-3).astype(np.float64)
class S13(Span):
    """behind her, a hand above the road. tyre, tail light, and a road that goes up into nothing. we stop, she does not"""
    n=62; fstop=3.2; ratio=1.6; v=1.32; q0=-36.; spp=18; hlp=2600.
    def qc(s,f): x=min(f,8.); e=max(f-8.,0.); return s.q(x)-4.2+s.v*10.*(1-math.exp(-e/10.))
    def camf(s,f):
        q=s.qc(f); p,a=s.up(q,.27+.02*nz(f,1,.6)*math.exp(-max(f-8,0)/20.),-.62+.10*f/66); k=ease(6,50,f); e=.105+.085*k; return dict(loc=p,tar=p+np.array([math.cos(e),.105-.045*k,math.sin(e)]),lens=24.+7*k,roll=-.03+.03*k+.010*nz(f,1,.33)*(1-k),focus=min(max(s.q(f)-q-1.0,3.0),30.))
    def build(s,S):
        s.base(S,cars=6); s.spinlights(S,(0,1,2,3,8,9),16000.)
        for sy in(-3.4,2.8):                                                                                         # the wall of headlights: it throws her shadow up the ramp
            l=light('SPOT',(0,0,0),(.84,.92,1.),9000.,.10,spot=.75,target=(1,0,0)); l.data.spot_blend=.9; S.anim(l,lambda f,sy=sy:(tuple(s.up(s.qc(f)-12.,.72,sy)[0]),(math.pi/2-.02+.10*ease(10,40,f),0,-math.pi/2-sy*.045)),0,s.n); S.power(l,lambda f:9000.*(1-.93*ease(26,40,f)),0,s.n)
    def fx(s,im,fg,f,ca,cb):
        P,v,al,q=s.spray2(f,3600); d=s.shutter/2; oc=0. if 42<=f<=45 else 1.; al=oc*al*np.clip((np.linalg.norm(P-s.cm.loc,axis=1)-2.2)/2.2,0,1); splat(im,P-v*.5*d,P+v*.5*d,np.where((q<.5)[:,None],TAIL*.6,HEAD*.4)*(al**2.2)[:,None],.0021,ca,cb,minr=.45,gain=.50); im=s.spin(im,f,1-fg,1.,idx=range(8)); return glow(im,s.cm,s.B(f,(-1.04,0,1.03)),TAIL,.16,.5*oc)          # frames 42 to 45: a guard car passes over the lens and hides her
    def spray2(s,f,n,seed=1,life=9.):
        r=RNG(seed); ph=r.random(n); age=((f/life+ph)%1.)*life; q=r.random((n,5)); t0=f-age; P=[];V=[]
        base=np.array([s.up(s.q(a)-.72)[0] for a in t0]); th=np.array([s.up(s.q(a)-.72)[1] for a in t0]); T=np.stack([np.cos(th),0*th,np.sin(th)],1); U=np.stack([-np.sin(th),0*th,np.cos(th)],1); sp=s.v*(.25+.4*q[:,1]); up=.08+.15*q[:,2]; P=base+T*((sp*age*np.exp(-age*.1)-.25)[:,None])+U*np.maximum(.05+up*age-.0085*age**2,.02)[:,None]; P[:,1]+=(q[:,3]-.5)*(.1+.2*age); V=T*sp[:,None]+U*(up-.017*age)[:,None]; return P,V,(1-age/life)**1.3*np.clip(age/1.2,0,1),q[:,4]
    def finishk(s,f): return dict(exp=1.45,bloom=.17,contrast=1.10)
class S14(Span):
    """she lies flat. the road on the display ends. the line does not"""
    n=36; fstop=2.2; ratio=1.4; clip=.02; v=1.35; q0=12.; spp=18
    def camf(s,f): k=ease(-6,40,f); c=s.B(f,(.105+.070*k,.090-.045*k,1.330-.070*k)); t=s.B(f,(.500-.02*k,-.004+.004*k,1.075-.040*k)); return dict(loc=c,tar=t,lens=29.+5*k,roll=-.06+.05*k+.010*nz(f,1,.5),focus=float(np.linalg.norm(s.B(f,(.452,0,1.012))-c)))
    def build(s,S):
        s.base(S,cars=0)
        for o in bpy.data.objects:
            if o.name.split('.')[0] in('HAIR','REYE','drl','hl'): o.hide_render=True
        trim_body(lambda P:(P[:,0]<.17)|(np.abs(P[:,1])<.2)); dm=bpy.data.materials['display'].node_tree; [n for n in dm.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Emission Strength'].default_value=1.15; s.disp=dm.nodes['scroll'].outputs[0]; s.edge=dm.nodes['edge'].outputs[0]
        for sy in(-1,1): l=light('AREA',(.15,sy*.55,1.55),(.55,.75,1.),4.5,.25,target=(.43,sy*.33,.86)); l.parent=S.root
        l=light('AREA',(-.2,.8,1.5),tuple(AMB),0,.3,target=(.43,.1,.95)); l.parent=S.root; S.power(l,lambda f:7.*max(math.sin(f*.36),0)**4,0,s.n); s.spinlights(S,(0,1,2,3),16000.)
    def per(s,S,f): s.disp.default_value=f/24.*1.5; s.edge.default_value=1.02-.50*ease(0,30,f)
    def fx(s,im,fg,f,ca,cb): return s.spin(im,f,1-fg,1.,idx=range(8))
    def finishk(s,f): return dict(exp=1.9,bloom=.15)
class S15(Span):
    """all sound dies. the wheel leaves the road and does not know it yet"""
    n=52; fstop=2.; ratio=1.7; v=.019; q0=75.28; spp=20; lanes=((-30,-4.2),(-33,3.6),(-41,-8.),(-44,.4),(-53,7.6),(-56,-4.6),(-66,3.),(-72,-8.4)); hlp=420.
    def hero(s,f): q=s.q(f); t=math.radians(24); a=t-.0016*f; h=.012+.0034*f; return tuple(np.array([-75+q*math.cos(t),0,q*math.sin(t)])+np.array([-math.sin(t),0,math.cos(t)])*h),hero_rot(a,.02,0)
    def loc_(s,q,y,h): t=math.radians(24); return np.array([-75+q*math.cos(t)-h*math.sin(t),y,q*math.sin(t)+h*math.cos(t)])
    def carpos(s,i,f): dx,y=s.lanes[i]; p,a=s.up(75.+dx+.05*f,0,y); return p
    def camf(s,f): k=f/52.; c=s.loc_(77.15-.10*k,-1.30+.16*k,.10+.02*k); t=s.loc_(75.18+.22*k,-.12,.255+.05*k); return dict(loc=c,tar=t,lens=42.,roll=.05,focus=float(np.linalg.norm(s.loc_(75.05+.02*f,-.10,.20)-c)))
    def build(s,S):
        s.base(S,cars=8); N=s.n; tm,t=new_mat('teethm'); co=t.n('ShaderNodeTexCoord').outputs['Object']; n=t.noise(co,7.,6,.68); n2=t.noise(t.v('MULTIPLY',co,(9.,34.,160.)),1.,4,.62); n3=t.noise(co,85.,4,.7); rr=t.sstep(.60,.76,t.m('ADD',n,t.m('MULTIPLY',t.m('SUBTRACT',n3,.5),.35))); gr=t.sstep(.50,.70,t.noise(t.v('ADD',co,(3.,5.,1.)),4.5,5,.6))          # worn steel: rust, wipe marks, grease
        cc=t.mix(gr,t.mix(rr,(.20,.225,.26),(.045,.020,.012)),(.008,.009,.011)); kit.finish(t,pbr(t,cc,t.m('ADD',t.m('ADD',t.m('MULTIPLY',rr,.38),t.m('MULTIPLY',n2,.26)),.16),t.m('SUBTRACT',1.,t.m('MAXIMUM',rr,gr)),coat=t.m('MULTIPLY',gr,.6),normal=t.bump(t.m('ADD',t.m('ADD',n,t.m('MULTIPLY',n2,.12)),t.m('MULTIPLY',n3,.42)),.70,.006)),fg=1)
        o=mesh('teeth',*join([box((75.05,k*.46,-.055),(.5,.205,.13)) for k in range(-26,27)]+[box((74.62,0,-.04),(.42,25.6,.105))]),tm,smooth=False); bevel(o,.016,3); o.parent=s.R[-1]; S.spin(S.rw,lambda f:f*.34,0,N); s.spinlights(S,(0,1,2,3),7000.)
        r=RNG(6); m,t=new_mat('grit'); co=t.n('ShaderNodeTexCoord').outputs['Object']; kit.finish(t,pbr(t,(.045,.045,.05),.55,0,normal=t.bump(t.noise(co,160.,4,.7),.8,.002)),fg=1)
        bl=simple('blood',(.62,.012,.008),.02,0.,coat=1.,fg=1,trans=.75,ior=1.36); s.dr=[]
        import bmesh
        for i in range(64):
            bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1.); 
            z=r.uniform(.004,.013) if i%5 else r.uniform(.013,.024)
            for v in bm.verts: n=v.co.normalized(); v.co=v.co*(1+.33*math.sin(n.x*3.1+i)+.25*math.sin(n.y*4.3+i*2)+.2*math.sin(n.z*5.7+i*3))*z*Vector((1,.8,.65))
            me=bpy.data.meshes.new('g'); bm.to_mesh(me); bm.free(); me.materials.append(m); o=bpy.data.objects.new('grit',me); S.s.collection.objects.link(o)
            p0=np.array([r.uniform(74.5,76.3),r.uniform(-.80,.45),abs(r.normal(.02,.17))+.015]); v=np.array([r.uniform(-.001,.007),r.normal(0,.0016),r.uniform(.0005,.0045)]); w=r.normal(0,.05,3); S.anim(o,lambda f,p0=p0,v=v,w=w:(tuple(s.loc_(*(p0+v*f))),tuple(w*f+p0)),0,N)
        for i in range(30):
            bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1.); me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); me.materials.append(bl); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); o=bpy.data.objects.new('drop',me); S.s.collection.objects.link(o); z=r.uniform(.006,.011) if i%4 else r.uniform(.013,.021); o.scale=(z*r.uniform(1.,1.35),z,z*r.uniform(.85,1.))
            p0=np.array([r.uniform(74.7,76.2),r.uniform(-.85,-.05),r.uniform(.12,.62)]); v=np.array([r.uniform(.002,.008),r.normal(0,.0012),r.uniform(-.0015,.0012)]); w=r.normal(0,.02,3); S.anim(o,lambda f,p0=p0,v=v,w=w:(tuple(s.loc_(*(p0+v*f))),tuple(w*f)),0,N)
        for q,y,h,e,c in((71.5,-1.2,1.3,13.,(.70,.85,1.)),(71.8,2.0,.8,26.,(.7,.85,1.)),(74.2,.9,1.1,5.,(1.,.05,.02)),(76.6,2.3,.05,1.3,(1.,.46,.18)),(77.3,-.9,-.35,3.2,(.42,.62,1.))): l=light('AREA',tuple(s.loc_(q,y,h)),c,e,.35,target=tuple(s.loc_(75.2,-.2,.3))); l.visible_camera=False
        l=light('AREA',tuple(s.loc_(77.5,-2.2,2.0)),(.40,.56,1.),4.,1.,target=tuple(s.loc_(75.,0,.3))); l.visible_camera=False
    def fx(s,im,fg,f,ca,cb):
        r=RNG(3); n=170; p0=np.stack([r.uniform(73.6,76.1,n),r.uniform(-1.2,.6,n),np.abs(r.normal(.0,.35,n))],1); t=math.radians(24); v=np.stack([r.uniform(0,.006,n),r.normal(0,.001,n),r.uniform(.0,.004,n)],1); q=p0+v*f; P=np.stack([-75+q[:,0]*math.cos(t)-q[:,2]*math.sin(t),q[:,1],q[:,0]*math.sin(t)+q[:,2]*math.cos(t)],1); tw=np.clip(np.sin(r.random(n)*6.28+f*r.uniform(.05,.3,n)),0,1)**3; splat(im,P,P,HEAD[None]*tw[:,None],.0009,ca,cb,gain=3.,minr=.45)
        H_,W_=fg.shape; yy,xx=np.mgrid[0:H_,0:W_]; r_,g_,b_=[im[...,q]+1e-5 for q in range(3)]; w=np.clip((g_/r_-.30)/.14,0,1)*np.clip((1.02-b_/r_)/.30,0,1)*np.clip((yy/H_-.60-.10*(xx/W_<.5))/.05,0,1)*np.clip((xx/W_-.28)/.06,0,1)*fg; w=cv2.GaussianBlur(w.astype(np.float32),(0,0),2.5)[...,None]; l=(.35*im[...,:1]+.5*im[...,1:2]+.15*im[...,2:]); im=im*(1-w)+w*np.maximum(l*.62-.004,0)*np.array([.66,.82,1.06])          # the teeth stay cold steel
        m=1-fg; im=s.headglow(im,f,ca,m*.9+.1,.35,1.1); return s.spin(im,f*.3,m,.8,idx=range(8),rays=False)
    def finishk(s,f): return dict(exp=1.45,bloom=.17,contrast=1.10)
REG={k[1:]:v for k,v in list(globals().items()) if k[0]=='S' and k[1:3].isdigit() and isinstance(v,type) and v.__module__==__name__}
