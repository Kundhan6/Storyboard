import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
from kit import *
ZW=-30.
class Acc:
    def __init__(s): s.v=[];s.uv=[];s.c=[];s.sd=[]
    def quad(s,p,uv,c=(1,1,1),sd=0.): s.v.append(p); s.uv.append(uv); s.c.append(c); s.sd.append(sd)
    def obj(s,name,mat,col=None):
        if not s.v: return None
        V=np.array(s.v,np.float32).reshape(-1,3); n=len(s.v); F=np.arange(n*4).reshape(-1,4); o=mesh(name,V,F,mat,smooth=False,col=col); me=o.data
        u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array(s.uv,np.float32).ravel())
        a=me.attributes.new('col','FLOAT_VECTOR','FACE'); a.data.foreach_set('vector',np.array(s.c,np.float32).ravel()); a=me.attributes.new('seed','FLOAT','FACE'); a.data.foreach_set('value',np.array(s.sd,np.float32)); return o
def glyphs(path,n=16,seed=5):
    import cv2
    rg=np.random.default_rng(seed); W,H=96,1024; A=np.zeros((H,W*n),np.uint8)
    for k in range(n):
        y=20; big=k%3==0
        while y<H-90:
            s=76 if big else 56; x0=k*W+(W-s)//2; g=np.zeros((s,s),np.uint8); m=rg.integers(3,7); t=6 if big else 4
            for _ in range(m):       # invented letters: strokes on a 4x4 grid
                a=rg.integers(0,4,2)*(s-12)//3+6; q=rg.integers(0,4); L=[(s-12)//3,(s-12)*2//3,(s-12)][rg.integers(0,3)]
                b=a+np.array([[L,0],[0,L],[L//2,L//2],[0,L]])[q]; cv2.line(g,tuple(int(i) for i in a),tuple(int(min(i,s-6)) for i in b),255,t,cv2.LINE_AA)
            if rg.random()<.35: cv2.circle(g,(s//2,s//2),s//2-6,255,t-1,cv2.LINE_AA)
            if rg.random()<.25: cv2.rectangle(g,(6,6),(s-6,s-6),255,t-1)
            A[y:y+s,x0:x0+s]=g; y+=s+(18 if big else 12)
            if rg.random()<.12: y+=50
    cv2.imwrite(path,A); return path
def mats():
    M={}
    m,t=new_mat('facade'); u,v,_=t.sep(t.n('ShaderNodeUVMap').outputs[0]); sd=t.n('ShaderNodeAttribute',attribute_name='seed').outputs['Fac']
    cu=t.m('DIVIDE',u,1.7);cv=t.m('DIVIDE',v,3.8); fu=t.m('FRACT',cu);fv=t.m('FRACT',cv);iu=t.m('FLOOR',cu);iv=t.m('FLOOR',cv)
    w1=t.white(t.comb(iu,iv,0),sd); w2=t.white(t.comb(t.m('FLOOR',t.m('DIVIDE',iu,7.)),iv,3.),sd); 
    blk=t.noise(t.comb(t.m('DIVIDE',u,34.),t.m('DIVIDE',v,60.),t.m('MULTIPLY',sd,7.)),1.,2,.6); thr=t.m('SUBTRACT',1.005,t.m('MULTIPLY',t.sstep(.46,.74,blk),.13))
    lit=t.m('GREATER_THAN',w1[0],thr); row=t.m('GREATER_THAN',w2[0],.988); lit=t.m('MAXIMUM',lit,t.m('MULTIPLY',row,.45))
    sh=t.m('MULTIPLY',t.m('MULTIPLY',t.m('GREATER_THAN',fu,.22),t.m('LESS_THAN',fu,.78)),t.m('MULTIPLY',t.m('GREATER_THAN',fv,.36),t.m('LESS_THAN',fv,.66)))
    r,g,b=t.sep(w1[1]); wc=t.ramp(g,[(0,(1.,.46,.17)),(.34,(1.,.62,.32)),(.36,(.55,.78,1.)),(.80,(.75,.9,1.)),(.82,(.25,.85,.9)),(1,(.2,.7,.95))],'LINEAR')
    e=t.m('MULTIPLY',t.m('MULTIPLY',lit,sh),t.m('ADD',.5,t.m('MULTIPLY',t.m('POWER',b,3.),4.2)))
    pan=t.m('MAXIMUM',t.m('LESS_THAN',fu,.07),t.m('LESS_THAN',fv,.10)); nn=t.n('ShaderNodeNewGeometry').outputs['Normal']; tilt=t.v('ADD',nn,t.v('SCALE',t.v('SUBTRACT',w1[1],(.5,.5,.5)),sc=.035)); tilt=t.v('NORMALIZE',tilt); bn=t.bump(t.m('MULTIPLY',pan,-1.),.5,.35,tilt)
    bc=t.mix(t.m('MULTIPLY',w1[0],.7),(.016,.021,.032),(.034,.043,.060)); ro=t.m('ADD',.22,t.m('MULTIPLY',r,.20)); ro=t.m('ADD',ro,t.m('MULTIPLY',pan,.3))
    finish(t,pbr(t,bc,ro,.35,normal=bn,emit=wc,estr=e)); m.cycles.emission_sampling='NONE'; M['facade']=m
    m,t=new_mat('struct'); co=t.n('ShaderNodeNewGeometry').outputs['Position']; ns=t.noise(co,.35,5,.65); ns2=t.noise(co,3.,4,.7)
    finish(t,pbr(t,t.mix(ns,(.012,.015,.021),(.030,.035,.045)),t.m('ADD',.30,t.m('MULTIPLY',ns2,.35)),.6,normal=t.bump(ns2,.25,.05))); M['struct']=m
    m,t=new_mat('edge'); c=t.n('ShaderNodeAttribute',attribute_name='col').outputs['Vector']; e=t.n('ShaderNodeEmission'); t.put(e.inputs[0],c); t.put(e.inputs[1],1.); finish(t,e.outputs[0]); m.cycles.emission_sampling='NONE'; M['edge']=m
    m,t=new_mat('sign'); uv=t.n('ShaderNodeUVMap').outputs[0]; u,v,_=t.sep(uv); g=t.img(glyphs(ROOT+'/glyph.png'),uv,'Non-Color'); c=t.n('ShaderNodeAttribute',attribute_name='col').outputs['Vector']; sd=t.n('ShaderNodeAttribute',attribute_name='seed').outputs['Fac']
    inv=t.m('GREATER_THAN',sd,.6); g=t.m('ADD',t.m('MULTIPLY',t.sep(g)[0],t.m('SUBTRACT',1.,inv)),t.m('MULTIPLY',t.m('SUBTRACT',1.,t.m('MULTIPLY',t.sep(g)[0],.93)),t.m('MULTIPLY',inv,.55)))
    b=pbr(t,(.01,.01,.012),.3,0,emit=c,estr=t.m('ADD',t.m('MULTIPLY',g,9.),.08)); finish(t,b); m.cycles.emission_sampling='NONE'; M['sign']=m
    m,t=new_mat('led'); uv=t.n('ShaderNodeUVMap').outputs[0]; u,v,_=t.sep(uv); sd=t.n('ShaderNodeAttribute',attribute_name='seed').outputs['Fac']; c=t.n('ShaderNodeAttribute',attribute_name='col').outputs['Vector']
    tm=t.n('ShaderNodeValue'); tm.name='time'; tm.outputs[0].default_value=0.; T=tm.outputs[0]; pt=1.15; du=t.m('DIVIDE',u,pt);dv=t.m('DIVIDE',v,pt); a=t.m('SUBTRACT',t.m('FRACT',du),.5);b_=t.m('SUBTRACT',t.m('FRACT',dv),.5); d=t.m('SQRT',t.m('ADD',t.m('MULTIPLY',a,a),t.m('MULTIPLY',b_,b_))); dot=t.m('SUBTRACT',1.,t.sstep(.26,.44,d))
    q=t.comb(t.m('ADD',t.m('MULTIPLY',t.m('FLOOR',du),.012),t.m('MULTIPLY',sd,31.)),t.m('ADD',t.m('MULTIPLY',t.m('FLOOR',dv),.010),t.m('MULTIPLY',T,-.05)),t.m('MULTIPLY',T,.09)); n1=t.noise(q,2.2,3,.55,dist=1.6); wv=t.m('SINE',t.m('ADD',t.m('MULTIPLY',n1,30.),t.m('MULTIPLY',T,1.2))); pat=t.m('MULTIPLY',t.sstep(-.1,.95,wv),t.sstep(.36,.62,n1)); n2=t.noise(q,.9,2); 
    c2=t.mix(t.sstep(.40,.60,n2),c,t.v('MULTIPLY',c,(.35,.55,1.6))); spk=t.m('GREATER_THAN',t.white(t.comb(t.m('FLOOR',du),t.m('FLOOR',dv),t.m('FLOOR',t.m('MULTIPLY',T,3.))),sd)[0],.988)
    s_=t.m('MULTIPLY',dot,t.m('ADD',t.m('ADD',.06,t.m('MULTIPLY',pat,4.6)),t.m('MULTIPLY',spk,3.)))
    finish(t,pbr(t,(.012,.014,.018),.35,.3,emit=c2,estr=s_)); m.cycles.emission_sampling='NONE'; M['led']=m
    # water
    m,t=new_mat('water'); co=t.n('ShaderNodeNewGeometry').outputs['Position']; x,y,z=t.sep(co); tm=t.n('ShaderNodeValue'); tm.name='time'; tm.outputs[0].default_value=0.; T=tm.outputs[0]
    p=t.comb(t.m('ADD',x,t.m('MULTIPLY',T,1.3)),t.m('ADD',y,t.m('MULTIPLY',T,.8)),t.m('MULTIPLY',T,.55)); p2=t.comb(t.m('SUBTRACT',x,t.m('MULTIPLY',T,.9)),t.m('MULTIPLY',y,1.35),t.m('MULTIPLY',T,.8))
    h=t.m('ADD',t.m('MULTIPLY',t.noise(p,.055,3,.55),2.0),t.m('MULTIPLY',t.noise(p2,.24,4,.6,dist=.4),.75)); calm=t.sstep(.35,.65,t.noise(co,.012,2)); h=t.m('MULTIPLY',h,t.m('ADD',.55,t.m('MULTIPLY',calm,.65)))
    finish(t,pbr(t,(.004,.010,.018),.055,0,normal=t.bump(h,1.,.62),spec=.6,ior=1.33)); M['water']=m
    # wet asphalt
    m,t=new_mat('road'); uv=t.n('ShaderNodeUVMap').outputs[0]; u,v,_=t.sep(uv); tx=t.v('SCALE',uv,sc=1/3.); A='dl/tex/asphalt_02/'
    dc=t.img(ROOT+'/'+A+'Diffuse.jpg',tx); dr=t.sep(t.img(ROOT+'/'+A+'Rough.jpg',tx,'Non-Color'))[0]; dh=t.sep(t.img(ROOT+'/'+A+'Displacement.jpg',tx,'Non-Color'))[0]
    pud=t.noise(t.comb(t.m('MULTIPLY',u,.16),t.m('MULTIPLY',v,.42),0),1.,4,.55); rut=t.m('EXPONENT',t.m('MULTIPLY',t.m('POWER',t.m('SUBTRACT',t.m('ABSOLUTE',t.m('SUBTRACT',t.m('FRACT',t.m('ADD',t.m('DIVIDE',v,4.),.5)),.5)),.21),2.),-90.)); w=t.sstep(.44,.60,t.m('ADD',pud,t.m('MULTIPLY',rut,.09)))
    # lane paint, worn
    lane=t.m('SUBTRACT',t.m('FRACT',t.m('ADD',t.m('DIVIDE',v,4.),.5)),.5); ln=t.m('LESS_THAN',t.m('ABSOLUTE',lane),.020); ds=t.m('LESS_THAN',t.m('FRACT',t.m('DIVIDE',u,12.)),.42); edge_=t.m('GREATER_THAN',t.m('ABSOLUTE',v),11.7); ins=t.m('LESS_THAN',t.m('ABSOLUTE',v),11.); ed=t.m('MULTIPLY',edge_,t.m('LESS_THAN',t.m('ABSOLUTE',v),11.88)); pt_=t.m('MAXIMUM',t.m('MULTIPLY',t.m('MULTIPLY',ln,ds),ins),ed); pt_=t.m('MULTIPLY',pt_,t.sstep(.30,.52,t.noise(uv,5.,5,.7)))
    bc=t.mix(pt_,t.mix(1.,dc,(.24,.26,.31),'MULTIPLY'),(.42,.43,.42)); bc=t.mix(t.m('MULTIPLY',w,.55),bc,(.006,.007,.009))
    hh=t.m('MULTIPLY',dh,t.m('SUBTRACT',1.,t.m('MULTIPLY',w,.93))); rp=t.noise(uv,16.,2); hh=t.m('ADD',hh,t.m('MULTIPLY',t.m('MULTIPLY',rp,w),.05))
    ro=t.m('ADD',t.m('MULTIPLY',t.m('SUBTRACT',1.,w),t.m('ADD',.20,t.m('MULTIPLY',dr,.30))),t.m('MULTIPLY',w,.035)); finish(t,pbr(t,bc,ro,0,normal=t.bump(hh,.75,.028),spec=.55)); M['road']=m
    m,t=new_mat('lamp'); e=t.n('ShaderNodeEmission'); t.put(e.inputs[0],(.72,.86,1.)); t.put(e.inputs[1],22.); finish(t,e.outputs[0]); m.cycles.emission_sampling='NONE'; M['lamp']=m
    return M
CY=(.10,.75,.95);BW=(.50,.76,1.);VI=(.30,.22,1.);RD=(1.,.045,.02);OR=(1.,.26,.05);TL=(.05,.85,.70)
class City:
    def __init__(s,M,col=None): s.M=M;s.F=Acc();s.E=Acc();s.S=Acc();s.L=Acc();s.G=[];s.beacons=[];s.col=col;s.lights=[]
    def prism(s,c,w,d,h,rot,cut,zb,sd,edges=(),ec=BW,es=3.):
        """slab with a knife-cut top. cut=(slope along w, slope along d)"""
        cr,sr=math.cos(rot),math.sin(rot); P=[]
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):
            x,y=a*w/2,b*d/2; P.append((c[0]+x*cr-y*sr,c[1]+x*sr+y*cr,h+a*cut[0]/2+b*cut[1]/2))
        u=0
        for i in range(4):
            a,b=P[i],P[(i+1)%4]; L=math.hypot(a[0]-b[0],a[1]-b[1]); s.F.quad([(a[0],a[1],zb),(b[0],b[1],zb),b,a],[(u,zb),(u+L,zb),(u+L,b[2]),(u,a[2])],sd=sd); u+=math.ceil(L/1.7)*1.7
        s.F.quad(P,[(0,0)]*4,sd=sd)
        for i in edges:
            if i<4: a=P[i]; s.strip((a[0],a[1],zb+h*.06),a,.38,ec,es)
            else: a,b=P[i-4],P[(i-3)%4]; s.strip(a,b,.38,ec,es)
        return P
    def strip(s,a,b,w,c,e):
        v,f=beam(a,b,w); c=tuple(np.array(c)*e)
        for q in f: s.E.quad([v[i] for i in q],[(0,0)]*4,c)
    def face(s,c,w,d,rot,side,off=.5):
        n=[(0,-1),(1,0),(0,1),(-1,0)][side]; L=w if side%2==0 else d; D=(d if side%2==0 else w)/2+off; t=(-n[1],n[0]); R=lambda x,y:(c[0]+x*math.cos(rot)-y*math.sin(rot),c[1]+x*math.sin(rot)+y*math.cos(rot)); return lambda q,z:(*R(n[0]*D+t[0]*q,n[1]*D+t[1]*q),z),L
    def sign(s,f,x,z0,z1,w,c,k,inv=False): 
        n=16; s.S.quad([f(x-w/2,z0),f(x+w/2,z0),f(x+w/2,z1),f(x-w/2,z1)],[(k/n,0),((k+1)/n,0),((k+1)/n,1),(k/n,1)],c,1. if inv else 0.); s.G+= [beam(f(x-w/2-.3,z0),f(x-w/2-.3,z1),.5),beam(f(x+w/2+.3,z0),f(x+w/2+.3,z1),.5)]
    def wall(s,f,x0,x1,z0,z1,c,sd): s.L.quad([f(x0,z0),f(x1,z0),f(x1,z1),f(x0,z1)],[(x0,z0),(x1,z0),(x1,z1),(x0,z1)],c,sd); s.G+= [beam(f(x0,z0),f(x1,z0),1.),beam(f(x0,z1),f(x1,z1),1.),beam(f(x0,z0),f(x0,z1),1.),beam(f(x1,z0),f(x1,z1),1.)]
    def tower(s,x,y,h,w,d,rot,rg,front,rich=1.,zb=ZW):
        """front = side that faces the camera/water: it gets the signs"""
        sd=float(rg.random()*50); cut=(rg.choice([-1,1])*w*rg.uniform(.3,1.1),rg.choice([-1,0,1])*d*rg.uniform(0,.6)); c=(x,y); k=rg.random(); P1=[CY,BW,VI,TL,BW,CY]; P2=[RD,OR,RD]
        col=(P1[rg.integers(6)] if rg.random()<.74 else P2[rg.integers(3)])
        ed=[] 
        if rg.random()<.40*rich: ed=list(rg.choice([[1],[0,4],[1,5],[0],[2,5],[0,1,4]] ,1)[0]) if False else [[1],[0,4],[1,5],[0],[2,5],[0,1,4]][rg.integers(6)]
        P=s.prism(c,w,d,h,rot,cut,zb,sd,ed,col,rg.uniform(1.8,4.6))
        # companion slab: shifted, lower, own cut
        if k<.65:
            a=rg.uniform(.55,.85); ox=rg.choice([-1,1])*w*.42; oy=rg.uniform(-.2,.2)*d; cr,sr=math.cos(rot),math.sin(rot); s.prism((x+ox*cr-oy*sr,y+ox*sr+oy*cr),w*rg.uniform(.4,.7),d*rg.uniform(.7,1.25),h*a,rot,(rg.choice([-1,1])*w*.4,0),zb,sd+3)
        # fins and belts
        for side in range(4):
            f,L=s.face(c,w,d,rot,side,.35); n=int(L/rg.uniform(5,10)); top=h-abs(cut[0])/2-abs(cut[1])/2
            if side in(front,(front+1)%4,(front+3)%4):
                for i in range(n+1): q=-L/2+i*L/max(n,1); s.G.append(beam(f(q,zb),f(q,top),.55,.9))
                for z in np.arange(zb+h*.12,top,rg.uniform(26,70)): s.G.append(beam(f(-L/2,z),f(L/2,z),2.2,1.5))
        # roof
        top=h; m=rg.integers(1,4)
        for i in range(m): px,py=x+rg.uniform(-.3,.3)*w,y+rg.uniform(-.3,.3)*d; hh=rg.uniform(8,34); s.G.append(beam((px,py,top-abs(cut[0])*.4),(px,py,top+hh),.8)); s.beacons.append((px,py,top+hh))
        # feet
        if rg.random()<.30:
            for a in(-1,1):
                for b in(-1,1): cr,sr=math.cos(rot),math.sin(rot); fx,fy=a*w*.62,b*d*.62; s.G.append(beam((x+fx*cr-fy*sr,y+fx*sr+fy*cr,zb),(x+(a*w*.45)*cr-(b*d*.45)*sr,y+(a*w*.45)*sr+(b*d*.45)*cr,zb+h*.30),7.,5.))
        f,L=s.face(c,w,d,rot,front,1.4); top=h-abs(cut[0])/2-abs(cut[1])/2
        if rg.random()<.52*rich:
            ww=rg.uniform(2.4,5.2); L_=min(top*.5,rg.uniform(34,110)); z1=top*rg.uniform(.60,.97); sc=(P1+P2+P2)[rg.integers(12)]; s.sign(f,rg.choice([-1,1])*(L/2-ww),z1-L_,z1,ww,sc,int(rg.integers(16)),rg.random()<.25); s.lights.append((f(0,z1-L_/2),sc,L_,front,rot))
        if rg.random()<.30*rich:
            a=rg.uniform(.45,.92); z0=top*rg.uniform(.25,.5); z1=min(top*.97,z0+L*rg.uniform(.9,2.4)); q0=-L*a/2; sc=P1[rg.integers(6)] if rg.random()<.8 else P2[rg.integers(3)]; s.wall(f,q0,-q0,z0,z1,sc,float(rg.random())); s.lights.append((f(0,(z0+z1)/2),sc,L,front,rot))
        f2,L2=s.face(c,w,d,rot,(front+rg.choice([1,3]))%4,1.2)
        if rg.random()<.30*rich: ww=rg.uniform(2,4); z1=top*rg.uniform(.5,.95); s.sign(f2,rg.uniform(-.3,.3)*L2,z1-60,z1,ww,(P1+P2)[rg.integers(9)],int(rg.integers(16)))
        return top
    def build(s):
        M=s.M; o=[s.F.obj('FACADE',M['facade'],s.col),s.E.obj('EDGES',M['edge'],s.col),s.S.obj('SIGNS',M['sign'],s.col),s.L.obj('LED',M['led'],s.col)]; 
        if s.G: o.append(mesh('STRUCT',*join(s.G),M['struct'],smooth=False,col=s.col))
        return o
VT=(1250.,60.)      # Voss tower
VH=1050.; VW=104.
def voss(s,rg):
    """black monolith: two blades with one knife cut, vertical ribs that catch the dragon light"""
    x,y=VT; G=[]; m=s.M
    def blade(cx,cy,w,d,h,cut,n=4):
        P=[(cx-w/2,cy-d/2),(cx+w/2,cy-d/2),(cx+w/2,cy+d/2),(cx-w/2,cy+d/2)]; hs=[h-cut*(0 if q[1]<cy else 1) for q in P]; V=[(a,b,ZW) for a,b in P]+[(a,b,k) for (a,b),k in zip(P,hs)]; return np.array(V,float),[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
    G.append(blade(x,y,VW,VW*.78,VH,190)); G.append(blade(x-10,y-VW*.36,VW*.86,VW*.30,VH*.80,60)); G.append(blade(x-6,y+VW*.36,VW*.92,VW*.28,VH*.64,-70))
    R=[]
    for q in np.linspace(-VW*.37,VW*.37,17): h=VH-190*(q/(VW*.78)+.5)-3; R.append(beam((x-VW/2-.8,y+q,ZW),(x-VW/2-.8,y+q,h),1.3,2.4,up=(1,0,0)))
    for q in np.linspace(-VW*.5,VW*.5,20): R.append(beam((x+q,y-VW*.51,ZW),(x+q,y-VW*.51,VH*.80),1.2,2.4,up=(0,1,0)))
    for z in np.arange(40,VH*.8,38): R.append(beam((x-VW/2-.6,y-VW*.39,z),(x-VW/2-.6,y+VW*.39,z),1.,1.6))
    mm,t=new_mat('voss'); co=t.n('ShaderNodeNewGeometry').outputs['Position']; cx,cy,cz=t.sep(co); pan=t.white(t.comb(t.m('FLOOR',t.m('DIVIDE',cx,5.2)),t.m('FLOOR',t.m('DIVIDE',cy,5.2)),t.m('FLOOR',t.m('DIVIDE',cz,7.6)))); fz=t.m('LESS_THAN',t.m('FRACT',t.m('DIVIDE',cz,7.6)),.06)
    nn=t.v('NORMALIZE',t.v('ADD',t.n('ShaderNodeNewGeometry').outputs['Normal'],t.v('SCALE',t.v('SUBTRACT',pan[1],(.5,.5,.5)),sc=.03)))
    finish(t,pbr(t,t.mix(pan[0],(.006,.007,.010),(.014,.016,.022)),t.m('ADD',.20,t.m('MULTIPLY',t.sep(pan[1])[1],.16)),.7,normal=t.bump(t.m('MULTIPLY',fz,-1.),.5,.4,nn))); 
    mesh('VOSS',*join(G),mm,smooth=False,col=s.col); mesh('VOSSR',*join(R),mm,smooth=False,col=s.col); s.beacons+= [(x-VW/2,y-VW*.39,VH+4),(x+VW/2,y-VW*.39,VH+4)]
def skyline(s,seed=11,side=True,n=1.):
    rg=np.random.default_rng(seed)
    # ahead: dense core behind the bridge, fading outward
    cnt=0
    for i in range(int(150*n)):
        x=rg.uniform(430,2300); y=rg.normal(0,1)*(260+.28*x)+rg.choice([-1,1])*rg.uniform(20,260)
        if abs(y-VT[1])<115 and x<VT[0]+90: continue
        if abs(y)<70+0*x and x<700: continue
        core=math.exp(-((y-60)/700)**2); h=(130+rg.gamma(2.2,70))*(.65+.75*core); h=min(h,620); w=rg.uniform(24,58); d=rg.uniform(24,56); s.tower(x,y,h,w,d,rg.uniform(-.22,.22)+rg.choice([0,0,.5]),rg,3,rich=1.25 if x<1000 else .8); cnt+=1
    if side: # both shores along the estuary
        for sg in(-1,1):
            for i in range(int(58*n)):
                x=rg.uniform(-1500,520); y=sg*(rg.uniform(330,1050) if sg>0 else rg.uniform(380,1150)); h=min((90+rg.gamma(2.,62))*rg.uniform(.7,1.35),430); s.tower(x,y,h,rg.uniform(24,54),rg.uniform(22,50),rg.uniform(-.2,.2),rg,0 if sg>0 else 2,rich=1.15 if abs(y)<620 else .7)
    # black giants, tops never seen
    for x,y,w,d,h in((330,470,150,120,1500),(260,-560,170,130,1600),(1500,-1050,210,160,1700),(-700,760,190,150,1500),(-820,-720,180,150,1500),(1900,900,220,170,1700)):
        s.prism((x,y),w,d,h,rg.uniform(-.1,.1),(0,0),ZW,99.); f,L=s.face((x,y),w,d,0,3,1.)
        for q in np.linspace(-L/2,L/2,9): s.G.append(beam(f(q,ZW),f(q,h),3.,3.))
        for z in np.arange(60,h,95): s.G+= [beam(f(-L/2-9,z),f(-L/2+4,z),3.,2.5),beam(f(L/2-4,z),f(L/2+9,z),3.,2.5)]
    # low quay clutter
    for i in range(int(160*n)):
        sg=rg.choice([-1,1]); x=rg.uniform(-1400,900); y=sg*rg.uniform(285,340); h=rg.uniform(6,26); s.G.append(box((x,y,ZW+h/2),(rg.uniform(10,40),rg.uniform(10,30),h)))
    for sg in(-1,1): s.G.append(box((-300,sg*(1300+280),ZW+2),(3400,2600,6))); 
    s.G.append(box((1700,0,ZW+2),(2500,5000,6)))
def lights(s,maxn=26,near=(0,0),power=1.):
    """the big signs really light the walls around them"""
    L=sorted(s.lights,key=lambda q:math.hypot(q[0][0]-near[0],q[0][1]-near[1]))[:maxn]
    for p,c,sz,fr,rot in L:
        n=[(0,-1),(1,0),(0,1),(-1,0)][fr]; n=(n[0]*math.cos(rot)-n[1]*math.sin(rot),n[0]*math.sin(rot)+n[1]*math.cos(rot)); loc=(p[0]+n[0]*40,p[1]+n[1]*40,p[2]); l=light('POINT',loc,tuple(.12+.88*np.array(c)),1.5e6*power,34.); l.visible_glossy=False; l.data.use_shadow=True
def water(M,col=None): return mesh('WATER',np.array([(-6000,-6000,ZW),(6000,-6000,ZW),(6000,6000,ZW),(-6000,6000,ZW)]),np.array([[0,1,2,3]]),M['water'],smooth=False,col=col)
def roadmesh(name,x0,x1,M,w=13.,col=None,org=None):
    o=mesh(name,np.array([(x0,-w,0),(x1,-w,0),(x1,w,0),(x0,w,0)]),np.array([[0,1,2,3]]),M['road'],smooth=False,col=col); u=o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array([(x0,-w),(x1,-w),(x1,w),(x0,w)],np.float32).ravel()); return o
def rails(x0,x1,w=13.,step=4.,z=0):
    P=[]
    for sg in(-1,1):
        y=sg*w; P.append(box(((x0+x1)/2,y+sg*.30,z+.36),(x1-x0,.42,.72))); P.append(box(((x0+x1)/2,y+sg*.18,z+1.02),(x1-x0,.10,.16))); P.append(box(((x0+x1)/2,y+sg*.18,z+1.34),(x1-x0,.10,.10)))
        for x in np.arange(x0+.5,x1,step): P.append(box((x,y+sg*.2,z+.95),(.14,.14,.95)))
    return P
def truss_leaf(L,w=13.,arch=True):
    """one bridge leaf in local space: hinge at x=0, tip at x=L. woven steel arches both sides, trusses below"""
    P=[];lamps=[]; P+=rails(0,L-.2,w,3.)
    # deck body
    P.append(box((L/2,0,-.55),(L,2*w+1.2,1.0)))
    for x in np.arange(1,L,3.): P.append(box((x,0,-1.5),(.5,2*w,1.0)))
    dep=lambda x:6.2-3.6*(x/L)
    for y in(-w+.5,-w*.35,w*.35,w-.5):
        xs=np.arange(0,L+.1,L/14); 
        for i in range(14):
            a,b=xs[i],xs[i+1]; P.append(beam((a,y,-dep(a)),(b,y,-dep(b)),.55)); P.append(beam((a,y,-1.),(a,y,-dep(a)),.35)); P.append(beam((a,y,-1.) if i%2 else (a,y,-dep(a)),(b,y,-dep(b)) if i%2 else (b,y,-1.),.35))
    if arch:
        span=26.; hgt=lambda q:11.5*(1-(q/L)*.42)
        for sg in(-1,1):
            y=sg*(w+1.5)
            for x0 in np.arange(-span*.5,L-3,span/3.2):
                x1=x0+span; q=np.linspace(0,1,18); xx=x0+q*span; k=(xx>=-1)&(xx<=L); 
                if k.sum()<3: continue
                pts=np.stack([xx,np.full(18,y)+sg*.9*np.sin(q*np.pi),hgt(x0+span/2)*4*q*(1-q)*.98-.3],1)[k]; P.append(tube(pts,.27,8)); pts2=pts+np.array([0,sg*1.1,-.5]); P.append(tube(pts2,.17,6))
                for j in range(0,len(pts)-1): P.append(beam(pts[j],pts2[j+1],.09)); P.append(beam(pts[j],pts2[j],.09))
            # tie, hangers, lamps
            for x in np.arange(2.,L,span/6.4): 
                P.append(beam((x,y,-.2),(x,y,min(6.8,hgt(x)*.62)),.13))
            for i,x in enumerate(np.arange(span*.16,L,span/3.2)): z=hgt(x)*.90; lamps.append((x,y-sg*.35,z-.5)); P.append(box((x,y-sg*.2,z-.25),(.7,.5,.25)))
    return P,lamps
def pylon(x,sg,H=74.,w=13.):
    P=[]; y=sg*(w+6.); 
    V=np.array([(x-6,y-4,ZW-2),(x+6,y-4,ZW-2),(x+6,y+4,ZW-2),(x-6,y+4,ZW-2),(x-3.2,y-2.2,H),(x+3.2,y-2.2,H-7),(x+3.2,y+2.2,H-7),(x-3.2,y+2.2,H)]); P.append((V,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]))
    for z in np.arange(ZW+8,H-10,7.5): f=(z-ZW)/(H-ZW); a=6-2.8*f; b=4-1.8*f; P.append(box((x,y,z),(2*a+.8,2*b+.8,.9)))
    return P
