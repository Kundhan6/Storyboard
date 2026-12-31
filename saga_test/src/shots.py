from scene import *
import kit,cv2
import post as PO
from post import splat,finish,FW,FH
RNG=np.random.default_rng
TAIL=np.array([1.,.03,.01]); HEAD=np.array([.86,.93,1.])
class Shot:
    n=48; clip=.01; hk={}; fstop=None; fog={}; spp=20; res=(1280,536); shutter=.5; ratio=1.6
    def __init__(s): s.id=type(s).__name__[1:]
    def camstate(s,f): k=s.camf(f); return Cam(k['loc'],lookat(k['loc'],k['tar'],k.get('roll',0),k.get('up',(0,0,1.))),k['lens'],s.fstop,k.get('focus',10.),ratio=s.ratio)
    def shut(s,f): return s.camstate(f-s.shutter/2),s.camstate(f+s.shutter/2)
    def fogk(s,f): return dict(s.fog)
    def per(s,S,f): pass
    def finishk(s,f): return {}
    def fx(s,im,fg,f,ca,cb): return im
    def comp(s,im,fg,f):
        im=im.astype(np.float64); a,b=s.shut(f)
        if getattr(s,'static',False):
            z=s.camf(f)['lens']/s.camf(0)['lens']
            if z>1.0005: M_=np.array([[z,0,(1-z)*FW/2],[0,z,(1-z)*FH/2]]); im=np.maximum(cv2.warpAffine(im,M_,(FW,FH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0); fg=cv2.warpAffine(fg,M_,(FW,FH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        s.cm=s.camstate(f); im=s.fx(im,fg.astype(np.float64),f,a,b); return finish(im,f,s.id,seed=int(s.id),**s.finishk(f))
def glow(im,cam,P,col,rad,k=1.,mask=None,fog=None,px=None):
    """light that hangs in the wet air around a lamp"""
    P=np.atleast_2d(P); x,y,d=cam.proj(P); T=PO.fogT(P,cam.loc,**(fog or {}))**.5
    for i in range(len(P)):
        if d[i]<.3: continue
        r=min((rad*cam.fp/d[i]) if px is None else px,420.); 
        if not(-r*3<x[i]<cam.W+r*3 and -r*3<y[i]<cam.H+r*3): continue
        x0,x1=int(max(0,x[i]-3*r)),int(min(cam.W,x[i]+3*r+1)); y0,y1=int(max(0,y[i]-3*r)),int(min(cam.H,y[i]+3*r+1)); 
        if x1<=x0 or y1<=y0: continue
        X=np.arange(x0,x1)-x[i]; Y=np.arange(y0,y1)-y[i]; q=(X[None]**2+Y[:,None]**2)/(r*r); g=(np.exp(-q*2.2)*.7+.3/(1+q*9.))*np.clip(1-q/9,0,1)**2; 
        if mask is not None: g=g*mask[y0:y1,x0:x1]
        im[y0:y1,x0:x1]+=g[...,None]*np.asarray(col)*k*T[i]
    return im
# ------------------------------------------------------------------ road
class Road(Shot):
    v=3.0; x0=-1150.; lanes=((-32,-4.2),(-37,3.6),(-46,-8.),(-49,.4),(-58,7.6),(-61,-4.6),(-70,3.),(-74,-8.4),(-83,.2),(-90,7.),(-99,-4.),(-104,3.4)); hlp=2400.
    def bx(s,f): return s.x0+s.v*f
    def hero(s,f): return (s.bx(f),0,.004*nz(f,1,1.6)),hero_rot(.006*nz(f,1,.7),0,0)
    def B(s,f,p): l,R=s.hero(f); return np.array(l)+R@np.array(p,float)
    def carpos(s,i,f): dx,y=s.lanes[i]; return np.array([s.bx(f)+dx+1.2*math.sin(f*.05+i*2.),y+.35*math.sin(f*.06+i),0.])
    def build(s,S,cars=None,lamps=True,hero=True):
        N=s.n; SIMPLEFOG[0]=True; pano_world(1.0); setfog(zcam=1.,amount=1.); M=mats(); s.M=M; S.hero(); xa=s.bx(0); xb=s.bx(N)
        roadmesh('road',xa-260,xb+700,M); S.rail=mesh('rails',*join(rails(xa-260,xb+500)),M['struct'],smooth=False)
        L=[];H=[]; xs=np.arange(math.floor((xa-250)/42)*42,xb+650,42)
        for x in xs:
            for sg in(-1,1): L+= [beam((x,sg*13.9,0),(x,sg*13.9,9.2),.22),beam((x,sg*13.9,9.2),(x,sg*10.9,9.8),.15)]; H.append(box((x,sg*11.4,9.66),(.42,1.7,.10)))
        mesh('poles',*join(L),M['struct'],smooth=False); mesh('heads',*join(H),M['lamp'],smooth=False); s.lampx=xs
        if lamps: S.motorway_lights([x for x in xs if xa-45<x<xb+45],900.)
        S.anim(S.root,s.hero,0,N); S.spin(S.rw,lambda f:f*2.2,0,N); S.spin(S.fw,lambda f:f*2.35,0,N)
        l=light('AREA',(-1.06,0,1.03),(1.,.03,.01),3.5,.14,size_y=.03,rot=(0,math.radians(90+12),0)); l.parent=S.root; l.data.spread=2.6      # tail lamp on the wet road
        l=light('AREA',(DC+DN*.02).tolist(),(.35,.8,1.),.35,.12,size_y=.07,target=(DC+DN).tolist()); l.parent=S.root; l.visible_glossy=False; l.visible_camera=False                             # display on her chin
        l=light('SPOT',(.93,0,.86),(.86,.93,1.),900,.03,spot=1.0,target=(12,0,-.1)); l.parent=S.root
        S.cars(); s.cr=[]
        for i in range(len(s.lanes) if cars is None else cars):
            o=S.carinst(); S.anim(o,lambda f,i=i:(s.carpos(i,f),(0,.004*nz(f,1,1.1,i),0)),0,N); s.cr.append(o)
            if i<6: S.headlamps(o,s.hlp)
        s.extra(S)
    def extra(s,S): pass
    def per(s,S,f): S.hair(f/24.,**s.hk); [setattr(m.node_tree.nodes['time'].outputs[0],'default_value',f/24.) for m in(s.M['water'],s.M['led'])]
    # ---- light in the air
    def spray(s,f,n=2600,seed=1,life=11.):
        r=RNG(seed); ph=r.random(n); age=((f/life+ph)%1.)*life; k=np.floor(f/life+ph); r2=RNG(seed+5); q=r2.random((n,5)); q=(q+np.outer(k,[.37,.71,.13,.57,.91]))%1.
        t0=f-age; bx=s.x0+s.v*t0-.72; w=(q[:,0]<.72); bx=np.where(w,bx,bx+1.45); sp=s.v*(.30+.45*q[:,1]); x=bx-.25+sp*age*np.exp(-age*.10); up=(.10+.17*q[:,2])*np.where(w,1.,.5); z=.05+up*age-.0085*age**2; y=(q[:,3]-.5)*(.10+.17*age*np.where(w,1.,1.5)); 
        v=np.stack([sp*np.exp(-age*.1),(q[:,3]-.5)*.17,up-.017*age],1); P=np.stack([x,y,np.maximum(z,.02)],1); a=(1-age/life)**1.3*np.clip(age/1.2,0,1); return P,v,a,q[:,4]
    def headglow(s,im,f,ca,mask,k=1.,rad=1.7):
        for i in range(len(s.cr) if hasattr(s,'cr') else len(s.lanes)):
            c=s.carpos(i,f)
            for sy in(-.58,.58): im=glow(im,s.cm,c+np.array([2.4,sy,.67]),HEAD*np.array([.80,.92,1.1]),rad,.55*k,mask)
        return im
class S01(Road):
    """the bike comes from behind, leaning into the lane change, almost scrapes the lens, and is gone"""
    n=80; fstop=2.8; v=3.05
    def lean(s,f): return math.radians(8+27*ease(-6,34,f)-20*ease(52,82,f))
    def hero(s,f): L=s.lean(f); y=1.5-2.0*ease(5,60,f); return (s.bx(f),y,.004*nz(f,1,1.6)),hero_rot(.006*nz(f,1,.7),L,-.05*math.sin(ease(5,60,f)*math.pi))
    def camf(s,f):
        rel=5.4-6.3*ease(-18,86,f); c=np.array([s.bx(f)+rel,-3.15+.02*nz(f,1,.5),.34+.012*nz(f,1,.9,2.)]); t=s.B(f,(.12,0,.70)); return dict(loc=c,tar=t+np.array([.30,0,.10]),lens=27.,roll=.012*nz(f,1,.33),focus=float(np.linalg.norm(t-c)))
    def fx(s,im,fg,f,ca,cb):
        m=1-fg; im=s.headglow(im,f,ca,m,.8,2.2); P,v,a,q=s.spray(f); d=s.shutter/2; c=np.where((q<.30)[:,None],TAIL*.55,HEAD*.30)*(a**1.6)[:,None]; w=np.array([s.v,0,0]); splat(im,P-(v*.55+w*.0)*d,P+(v*.55+w*.0)*d,c,.0038,ca,cb,mask=None,minr=.5,gain=5.)
        t=s.B(f,(-1.03,0,1.03)); return glow(im,s.cm,t,TAIL,.13,.30)
    def finishk(s,f): return dict(exp=2.1,bloom=.17)
class S02(Road):
    """the thin line of light. her hands only hold on"""
    n=48; fstop=2.4; x0=-900.; ratio=1.4; clip=.02
    def camf(s,f): k=ease(-10,60,f); c=s.B(f,(.10+.13*k,.050-.040*k,1.335-.055*k)); t=s.B(f,(.485-.015*k,-.003,1.045-.020*k)); return dict(loc=c,tar=t,lens=27.,roll=-.04+.03*k+.008*nz(f,1,.4),focus=float(np.linalg.norm(s.B(f,(.455,0,1.005))-c)))
    def extra(s,S):
        for o in bpy.data.objects:
            if o.name.split('.')[0] in('HAIR','REYE','drl','hl'): o.hide_render=True
        trim_body(lambda P:(P[:,0]<.17)|(np.abs(P[:,1])<.2)); dm=bpy.data.materials['display'].node_tree; [n for n in dm.nodes if n.type=='BSDF_PRINCIPLED'][0].inputs['Emission Strength'].default_value=1.15; s.disp=dm.nodes['scroll'].outputs[0]
        for sy in(-1,1): l=light('AREA',(.15,sy*.55,1.55),(.55,.75,1.),1.6,.25,target=(.43,sy*.33,.86)); l.parent=S.root
    def per(s,S,f): Road.per(s,S,f); s.disp.default_value=f/24.*1.5
    def fx(s,im,fg,f,ca,cb): return im
    def finishk(s,f): return dict(exp=1.9,bloom=.15)
def blood_lines(mat):
    """thin wet lines on the tank, pulled back by the wind"""
    t=NT(mat.node_tree); b=[n for n in t.N if n.type=='BSDF_PRINCIPLED'][0]; co=t.n('ShaderNodeTexCoord').outputs['Object']; x,y,z=t.sep(co); tm=t.n('ShaderNodeValue'); tm.name='bt'; T=tm.outputs[0]
    s_=t.m('SUBTRACT',z,t.m('MULTIPLY',y,.55)); H=None; Mk=None
    for sc,k,th in((88.,0.,.46),(150.,7.,.62)):
        wob=t.m('MULTIPLY',t.m('SUBTRACT',t.noise(t.comb(t.m('MULTIPLY',x,9.),k,t.m('MULTIPLY',s_,14.)),1.,3,.6),.5),1.7); u=t.m('ADD',t.m('ADD',t.m('MULTIPLY',s_,sc),wob),t.m('MULTIPLY',x,-9.)); i=t.m('FLOOR',u); fr=t.m('ABSOLUTE',t.m('SUBTRACT',t.m('FRACT',u),.5)); w=t.white(t.comb(i,k,1.)); r1,r2,r3=t.sep(w[1])
        run=t.m('FRACT',t.m('SUBTRACT',t.m('ADD',t.m('MULTIPLY',x,t.m('ADD',2.2,r2)),r3),t.m('MULTIPLY',T,t.m('MULTIPLY',t.m('ADD',.5,r1),-1.)))); bead=t.m('MULTIPLY',t.m('POWER',t.m('SUBTRACT',1.,run),3.),t.m('POWER',t.sstep(.0,.05,run),.6)); wd=t.m('MULTIPLY',t.m('ADD',t.m('ADD',.05,t.m('MULTIPLY',r1,.12)),t.m('MULTIPLY',bead,.20)),t.m('GREATER_THAN',r2,th))
        h=t.m('SUBTRACT',1.,t.m('DIVIDE',fr,t.m('ADD',wd,.0001)),clamp=True); H=h if H is None else t.m('MAXIMUM',H,h)
    reg=t.m('MULTIPLY',t.m('MULTIPLY',t.sstep(.02,.07,y),t.m('SUBTRACT',1.,t.sstep(.02,.16,t.m('ADD',x,t.m('MULTIPLY',t.m('SUBTRACT',t.noise(t.v('SCALE',co,sc=20.),1.,2),.5),.12))))),t.sstep(.775,.83,z)); H=t.m('MULTIPLY',H,reg); mk=t.sstep(.02,.22,H)
    bc=b.inputs['Base Color'].links[0].from_socket; t.L(t.mix(mk,bc,(.115,.0026,.0018)),b.inputs['Base Color'])
    m2=t.m('SUBTRACT',.6,t.m('MULTIPLY',mk,.6)); cw=b.inputs['Coat Weight']; c0=cw.links[0].from_socket if cw.links else cw.default_value; t.L(t.m('MULTIPLY',c0,t.m('SUBTRACT',1.,t.m('MULTIPLY',mk,.72))),cw); t.L(t.mix(mk,(1.,1.,1.),(1.,.10,.07)),b.inputs['Specular Tint']); t.L(m2,b.inputs['Metallic']); on=b.inputs['Coat Normal'].links[0].from_socket; bn=t.bump(t.m('POWER',H,.5),.9,.0035,on); t.L(bn,b.inputs['Coat Normal']); t.L(bn,b.inputs['Normal']); return T
class S03(Road):
    """blood over the tank. macro, hard-mounted, everything behind it dissolves"""
    n=40; fstop=2.8; x0=-800.; ratio=1.6
    def camf(s,f): c=s.B(f,(.30-.05*f/40,.78,1.13)); t=s.B(f,(.075-.03*f/40,.13,.925)); return dict(loc=c,tar=t,lens=62.,roll=.05+.008*nz(f,1,.5),focus=float(np.linalg.norm(t-c))-.012)
    def extra(s,S):
        bpy.data.objects['RBODY'].hide_render=True; bpy.data.objects['HAIR'].hide_render=True
        q=spline([(-.50,0,.98),(-.34,.0,1.09),(-.12,.0,1.175),(.06,.0,1.225),(.22,.0,1.30)],10,closed=False); v,fc=tube(q,np.interp(np.linspace(0,1,len(q)),[0,.3,.7,1],[.17,.165,.165,.14]),40); jm,t=new_mat('jk'); co=t.n('ShaderNodeTexCoord').outputs['Object']; n1=t.noise(co,95.,4,.6); n2=t.noise(t.v('MULTIPLY',co,(14.,3.,30.)),1.,3,.6); wet=t.sstep(.40,.62,t.noise(co,7.,3,.55)); nn_=t.bump(t.m('ADD',t.m('MULTIPLY',n1,.25),n2),.5,.012); kit.finish(t,pbr(t,t.mix(wet,(.010,.010,.012),(.060,.002,.002)),t.m('SUBTRACT',.5,t.m('MULTIPLY',wet,.34)),0.,coat=t.m('MULTIPLY',wet,1.),normal=nn_)); jo=mesh('jacket',v,fc,jm); jo.parent=S.root
        l=light('AREA',(-.35,.75,1.45),(.62,.80,1.),5.,.10,size_y=.7,target=(.05,.12,.93)); l.parent=S.root; l=light('AREA',(.75,.30,1.35),(1.,.06,.03),.35,.25,target=(.1,.1,.95)); l.parent=S.root; o=bpy.data.objects['tank']; m=o.data.materials[0].copy(); o.data.materials[0]=m; s.bt=blood_lines(m)
    def per(s,S,f): Road.per(s,S,f); s.bt.default_value=f/24.*1.1
    def finishk(s,f): return dict(exp=2.3,bloom=.14)
class S04(Road):
    hlp=1500.
    """long lens, head on. a wall of headlights. one flash - and her mirror is gone"""
    n=68; hk=dict(calm=.38,up=-.10,clump=.5); fstop=2.; x0=-1000.; hit=34; ratio=1.7; fogpos=None
    lanes=((-17,-3.4),(-19,3.3),(-25,-7.4),(-27,7.2),(-33,-1.2),(-38,4.6),(-42,-5.4),(-50,1.4),(-55,8.6),(-58,-8.8),(-66,-2.6),(-73,5.2),(-84,-6.),(-92,2.))
    def jolt(s,f): q=max(f-s.hit,0); return math.exp(-q*.16)*math.sin(q*1.15) if q>0 else 0.
    def hero(s,f): j=s.jolt(f); return (s.bx(f),.10*math.sin(f*.07)+.05*j,.004*nz(f,1,1.6)),hero_rot(.006*nz(f,1,.7),.05*math.sin(f*.08)-.085*j,.035*j)
    def camf(s,f): c=np.array([s.bx(f)+9.6-1.3*f/68.,.42+.02*nz(f,1,.3),.70+.012*nz(f,1,.6)]); return dict(loc=c,tar=np.array([s.bx(f),.03,.93]),lens=92.,roll=.006*nz(f,1,.27),focus=float(c[0]-s.bx(f)-.55))
    def extra(s,S):
        N=s.n; r=RNG(4); s.shp=[]
        for nm in('mirrorR_shell','mirrorR_glass','mirrorR_arm'): S.vis(bpy.data.objects[nm],lambda f:f<s.hit,0,N)
        g=bpy.data.materials['mglass']; pm=bpy.data.materials['paint']
        for i in range(34):
            a=r.uniform(.006,.026); P=np.array([(a*math.cos(q),a*math.sin(q)*r.uniform(.5,1),0) for q in np.sort(r.random(4)*6.28)]); P=np.vstack([P,P+np.array([0,0,.0025])]); o=mesh('sh',P,[(0,1,2,3),(7,6,5,4),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],g if i%3 else pm,smooth=False); o.hide_render=True
            p0=np.array([.52,-.355,1.035])+r.normal(0,.028,3); v=np.array([r.uniform(-.05,.06),r.uniform(-.055,.02),r.uniform(-.02,.055)]); w=r.uniform(-1.3,1.3,3); s.shp.append((p0,v))
            S.anim(o,lambda f,p0=p0,v=v,w=w:((s.B(s.hit,p0)+np.array([s.v*(f-s.hit),0,0])+v*(f-s.hit)-np.array([.004,0,.0085])*max(f-s.hit,0)**2*.5).tolist(),tuple(w*max(f-s.hit,0))),0,N); S.vis(o,lambda f:f>=s.hit,0,N)
        l=light('POINT',(0,0,0),(1.,.62,.28),0,.15); l.parent=s.cr[1]; l.location=(1.0,-1.15,1.25); S.power(l,lambda f:2.6e4 if f in(s.hit-1,) else (5e3 if f==s.hit else 0.),0,N)
        l=light('AREA',(0,0,0),(.9,.95,1.),0,.2); S.anim(l,lambda f:(s.B(f,(.75,-.65,1.35)).tolist(),(0,.9,-2.2)),0,N); S.power(l,lambda f:55. if f==s.hit else (18. if f==s.hit+1 else 0.),0,N)
    def fx(s,im,fg,f,ca,cb):
        m=1-fg; c=s.B(f,(.27,0,1.225)); x,y,d=s.cm.proj(c[None]); R=.112*s.cm.fp/d[0]; Y,X=np.mgrid[0:im.shape[0],0:im.shape[1]]; e=np.sqrt(((X-x[0])/(R*.80))**2+((Y-y[0])/(R*1.05))**2); k=1-.60*np.clip((1.12-e)/.34,0,1); im=im*k[...,None]                     # her face stays in the dark, only the edge of it is lit
        l=im.max(2,keepdims=True); w=np.clip((Y/im.shape[0]-.70)/.10,0,1)[...,None]; w=w*w*(3-2*w); im=im*(1-w)+w*im/(1+np.maximum(l-.10,0)*1.3)*np.array([.60,.76,1.])*.68; im=s.headglow(im,f,ca,m*.93+.07,.34,.62)
        if f in(s.hit-1,s.hit): 
            p=s.carpos(1,f)+np.array([1.2,-1.15,1.25]); k=1. if f<s.hit else .35; im=glow(im,s.cm,p,np.array([1.,.50,.18]),1.5,9.*k,m); im=glow(im,s.cm,p,np.array([1.,.8,.5]),.35,40.*k,m)
        if f>=s.hit:
            r=RNG(9); n=260; q=f-s.hit; p0=np.array([.52,-.355,1.035])+r.normal(0,.02,(n,3)); v=r.normal(0,1,(n,3))*np.array([.05,.045,.045])+np.array([.01,-.02,.02]); F=lambda a:np.stack([s.B(s.hit,(0,0,0))+np.array([s.v*(a-s.hit),0,0])]*n)+p0+v*max(a-s.hit,0)-np.array([.002,0,.004])*max(a-s.hit,0)**2; tw=np.clip(np.sin(r.random(n)*6.28+q*r.uniform(1,3,n)),0,1)**3; splat(im,F(f-.25),F(f+.25),HEAD[None]*tw[:,None]*math.exp(-q*.07),.0035,ca,cb,gain=9.,minr=.5)
        return im
    def finishk(s,f): return dict(exp=.86,bloom=.15,streak=.022,contrast=1.14,gr=.017)
REG={k[1:]:v for k,v in list(globals().items()) if k[0]=='S' and k[1:3].isdigit()}
