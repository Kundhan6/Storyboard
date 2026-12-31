import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
from kit import *
RA=(-.72,.325); FA=(.74,.305); RR=.325; FR=.305      # axles, radii
RAKE=math.radians(24)
def fdir(t): return FA[0]-t*math.sin(RAKE), FA[1]+t*math.cos(RAKE)
def materials():
    M={}
    # wet black paint: deep blue-black clear coat with rain beads
    def drops(t,scale,amt):
        co=t.n('ShaderNodeTexCoord').outputs['Object']
        v=t.n('ShaderNodeTexVoronoi'); t.put(v.inputs['Vector'],co); t.put(v.inputs['Scale'],scale); 
        rnd=t.sep(v.outputs['Color'])[0]; r=t.m('MULTIPLY',rnd,.45); d=v.outputs['Distance']
        h=t.m('SUBTRACT',1.,t.m('DIVIDE',d,t.m('ADD',r,.02)),clamp=True); return t.m('MULTIPLY',t.m('POWER',h,.5),t.m('MULTIPLY',r,amt)),co
    m,t=new_mat('paint'); h,co=drops(t,95,1.); h2,_=drops(t,230,.4); n=t.bump(t.m('ADD',h,h2),.55,.004)
    dirt=t.sstep(.45,.75,t.noise(co,6,6,.7)); fl=t.noise(co,1800,0)
    finish(t,pbr(t,t.mix(t.sstep(.55,.8,fl),(.004,.005,.009),(.02,.03,.05)),t.m('ADD',.22,t.m('MULTIPLY',dirt,.25)),.6,coat=1.,crough=.03,cnormal=n,normal=n),fg=1); M['paint']=m
    m,t=new_mat('paint2'); h,co=drops(t,110,1.); n=t.bump(h,.5,.004)
    finish(t,pbr(t,(.09,.012,.010),.3,.55,coat=1.,crough=.05,cnormal=n,normal=n),fg=1); M['paint2']=m
    m,t=new_mat('carbon'); co=t.n('ShaderNodeTexCoord').outputs['Object']; c=t.n('ShaderNodeTexChecker'); t.put(c.inputs[0],co); t.put(c.inputs['Scale'],260.); h,_=drops(t,120,1.)
    finish(t,pbr(t,t.mix(c.outputs[1],(.008,.009,.011),(.028,.030,.034)),t.m('ADD',.28,t.m('MULTIPLY',c.outputs[1],.15)),.2,coat=.7,crough=.12,cnormal=t.bump(h,.4,.003)),fg=1); M['carbon']=m
    m,t=new_mat('metal'); co=t.n('ShaderNodeTexCoord').outputs['Object']; ns=t.noise(co,40,5,.7); h,_=drops(t,140,1.)
    finish(t,pbr(t,(.20,.205,.22),t.m('ADD',.2,t.m('MULTIPLY',ns,.3)),1.,normal=t.bump(t.m('ADD',ns,t.m('MULTIPLY',h,1.5)),.22,.002)),fg=1); M['metal']=m
    m,t=new_mat('dark'); co=t.n('ShaderNodeTexCoord').outputs['Object']; ns=t.noise(co,60,5,.7)
    finish(t,pbr(t,(.022,.023,.026),t.m('ADD',.32,t.m('MULTIPLY',ns,.3)),.7,normal=t.bump(ns,.25,.002)),fg=1); M['dark']=m
    m,t=new_mat('gold'); co=t.n('ShaderNodeTexCoord').outputs['Object']
    finish(t,pbr(t,(.42,.22,.06),.22,1.),fg=1); M['gold']=m
    m,t=new_mat('disc'); P=t.n('ShaderNodeTexCoord').outputs['Object']; x,y,z=t.sep(P); r=t.m('SQRT',t.m('ADD',t.m('MULTIPLY',x,x),t.m('MULTIPLY',z,z)))
    finish(t,pbr(t,(.32,.32,.34),.24,1.,aniso=.6,normal=t.bump(t.noise(t.comb(t.m('MULTIPLY',r,900.),0,0),1,2),.12,.001)),fg=1); M['disc']=m
    m,t=new_mat('rubber'); co=t.n('ShaderNodeTexCoord').outputs['Object']; x,y,z=t.sep(co)
    ang=t.m('ARCTAN2',z,x); ay=t.m('ABSOLUTE',y)
    g=t.m('FRACT',t.m('ADD',t.m('MULTIPLY',ang,14/6.28318),t.m('MULTIPLY',ay,5.5))); g=t.m('MULTIPLY',t.sstep(.0,.05,g),t.m('SUBTRACT',1.,t.sstep(.12,.17,g)))
    band=t.m('MULTIPLY',t.sstep(.018,.024,ay),t.m('SUBTRACT',1.,t.sstep(.070,.078,ay))); gv=t.m('MULTIPLY',g,band)
    ns=t.noise(co,300,4,.7); wet=t.sstep(.4,.62,t.noise(co,14,4,.6))
    finish(t,pbr(t,(.012,.012,.013),t.m('SUBTRACT',.55,t.m('MULTIPLY',wet,.35)),0,normal=t.bump(t.m('ADD',t.m('MULTIPLY',gv,-1.),t.m('MULTIPLY',ns,.12)),.9,.004),spec=.5),fg=1); M['rubber']=m
    m,t=new_mat('seat'); co=t.n('ShaderNodeTexCoord').outputs['Object']; ns=t.noise(co,220,5,.7)
    finish(t,pbr(t,(.014,.014,.016),.5,0,normal=t.bump(ns,.35,.002)),fg=1); M['seat']=m
    m,t=new_mat('glass'); g=t.n('ShaderNodeBsdfGlossy'); t.put(g.inputs['Roughness'],.03); tr=t.n('ShaderNodeBsdfTransparent'); t.put(tr.inputs[0],(.50,.56,.62)); f=t.n('ShaderNodeFresnel'); t.put(f.inputs[0],1.5)
    h,co=drops(t,70,1.); n=t.bump(h,.6,.004); t.put(g.inputs['Normal'],n); t.put(f.inputs['Normal'],n)
    mx=t.n('ShaderNodeMixShader'); t.put(mx.inputs[0],f.outputs[0]); t.L(tr.outputs[0],mx.inputs[1]); t.L(g.outputs[0],mx.inputs[2]); finish(t,mx.outputs[0],fog=False,fg=1); M['glass']=m
    M['tail']=emis('tail',(1.,.018,.008),26.,fg=1); M['drl']=emis('drl',(.72,.86,1.),14.,fg=1); M['hl']=emis('hl',(.8,.9,1.),40.,fg=1)
    # the display: a thin line of light, the route
    m,t=new_mat('display'); uv=t.n('ShaderNodeUVMap').outputs[0]; u,v,_=t.sep(uv); 
    sc=t.n('ShaderNodeValue'); sc.name='scroll'; sc.outputs[0].default_value=0.; edge=t.n('ShaderNodeValue'); edge.name='edge'; edge.outputs[0].default_value=2.
    # perspective of a road: x offset grows with noise of (v+scroll)
    dep=t.m('DIVIDE',.16,t.m('ADD',t.m('SUBTRACT',1.,v),.10))   # v=0 near ... v=1 far
    wv=t.m('MULTIPLY',t.m('SUBTRACT',t.noise(t.comb(t.m('ADD',t.m('MULTIPLY',v,.7),t.m('MULTIPLY',sc.outputs[0],.35)),0,0),1.6,1),.5),t.m('MULTIPLY',v,.55))
    cx=t.m('SUBTRACT',t.m('SUBTRACT',u,.5),wv); wd=t.m('ADD',.004,t.m('MULTIPLY',t.m('SUBTRACT',1.,v),.007))
    core=t.m('SUBTRACT',1.,t.sstep(t.m('MULTIPLY',wd,.55),wd,t.m('ABSOLUTE',cx))); glow=t.m('EXPONENT',t.m('MULTIPLY',t.m('ABSOLUTE',cx),-38.))
    vis=t.sstep(.06,.10,v); vis=t.m('MULTIPLY',vis,t.m('SUBTRACT',1.,t.sstep(.93,.97,v)))
    w2=t.m('ADD',.045,t.m('MULTIPLY',t.m('SUBTRACT',1.,v),.13)); re=t.m('SUBTRACT',1.,t.sstep(.0012,.003,t.m('ABSOLUTE',t.m('SUBTRACT',t.m('ABSOLUTE',cx),w2))))
    dash=t.m('GREATER_THAN',t.m('FRACT',t.m('ADD',t.m('DIVIDE',2.2,t.m('ADD',1.25,t.m('MULTIPLY',v,-1.))),t.m('MULTIPLY',sc.outputs[0],-3.))),.45)
    beyond=t.m('GREATER_THAN',v,edge.outputs[0]); re=t.m('MULTIPLY',re,t.m('SUBTRACT',1.,beyond))
    lip=t.m('SUBTRACT',1.,t.sstep(.004,.009,t.m('ABSOLUTE',t.m('SUBTRACT',v,edge.outputs[0])))); lip=t.m('MULTIPLY',lip,t.m('LESS_THAN',t.m('ABSOLUTE',cx),t.m('MULTIPLY',w2,1.5)))
    line=t.m('MULTIPLY',t.m('ADD',core,t.m('MULTIPLY',glow,.10)),vis)
    col=t.v('ADD',t.v('SCALE',(.45,.9,1.),sc=t.m('MULTIPLY',line,9.)),t.v('SCALE',(.10,.28,.42),sc=t.m('MULTIPLY',t.m('MULTIPLY',re,dash),vis)))
    col=t.v('ADD',col,t.v('SCALE',(1.,.10,.03),sc=t.m('MULTIPLY',lip,7.)))
    # side bars, invented
    bar=t.m('MULTIPLY',t.m('LESS_THAN',t.m('ABSOLUTE',t.m('SUBTRACT',u,.93)),.016),t.m('LESS_THAN',v,.78)); bar=t.m('MULTIPLY',bar,t.m('GREATER_THAN',t.m('FRACT',t.m('MULTIPLY',v,26.)),.4)); bar=t.m('MULTIPLY',bar,t.m('GREATER_THAN',v,.12))
    col=t.v('ADD',col,t.v('SCALE',t.mix(t.sstep(.55,.75,v),(.12,.5,.7),(1.,.09,.03)),sc=t.m('MULTIPLY',bar,1.3)))
    b=t.n('ShaderNodeBsdfPrincipled'); t.put(b.inputs['Base Color'],(.004,.005,.007)); t.put(b.inputs['Roughness'],.12); t.put(b.inputs['Emission Color'],col); t.put(b.inputs['Emission Strength'],1.); finish(t,b.outputs[0],fog=False,fg=1); m.cycles.emission_sampling='NONE'; M['display']=m
    return M
def wheel(col,M,R,rim,tw,name,sprocket=False):
    h=tw/2; a=np.linspace(-1,1,23); prof=[(rim-.012,-h*.72)]
    for q in a: prof.append((R-(1-math.cos(q*1.22))*h*1.05, h*math.sin(q*1.22)/math.sin(1.22)))
    prof+= [(rim-.012,h*.72)]
    root=empty(name,col=col); P=[]
    v,f=lathe(prof,128); P.append(mesh(name+'_tyre',v,f,M['rubber'],col=col))
    lip=[(rim-.014,-h*.74),(rim+.004,-h*.76),(rim+.004,-h*.70),(rim-.016,-h*.62),(rim-.030,-h*.3),(rim-.030,h*.3),(rim-.016,h*.62),(rim+.004,h*.70),(rim+.004,h*.76),(rim-.014,h*.74),(rim-.024,h*.60),(rim-.042,h*.28),(rim-.042,-h*.28),(rim-.024,-h*.60),(rim-.014,-h*.74)]
    v,f=lathe(lip,128); P.append(mesh(name+'_rim',v,f,M['metal'],col=col))
    # red pinstripe reflective ring
    v,f=lathe([(rim-.001,h*.765),(rim-.006,h*.768)],128); P.append(mesh(name+'_pin',v,f,M['paint2'],col=col,mirror=True))
    # split Y spokes
    S=[]
    for i in range(5):
        A=2*math.pi*i/5
        for s in(-1,1):
            for y in(-1,1):
                a0=A+s*.10;a1=A+s*.34; p0=np.array([.035*math.cos(a0),y*h*.30,.035*math.sin(a0)]);p1=np.array([(rim-.035)*math.cos(a1),y*h*.34,(rim-.035)*math.sin(a1)])
                mid=(p0+p1)/2; mid[1]=y*h*.12
                S.append(tube(spline([p0,mid,p1],8,False),np.linspace(.013,.0085,17),10))
    v,f=join(S); P.append(mesh(name+'_spokes',v,f,M['dark'],col=col))
    v,f=lathe([(0,-h*.7),(.030,-h*.7),(.034,-h*.6),(.038,-.02),(.038,.02),(.034,h*.6),(.030,h*.7),(0,h*.7)],48); P.append(mesh(name+'_hub',v,f,M['metal'],col=col))
    # discs with drilled holes
    def disc(y,r0,r1):
        n=180; vs=[];fs=[]; 
        for i in range(n):
            q=2*np.pi*i/n; w=1+.012*math.cos(q*20)
            for r,yy in((r0,-.0026),(r1*w,-.0026),(r1*w,.0026),(r0,.0026)): vs.append((r*math.cos(q),y+yy,r*math.sin(q)))
        for i in range(n):
            j=(i+1)%n
            for k in range(4): fs.append((i*4+k,i*4+(k+1)%4,j*4+(k+1)%4,j*4+k))
        C=[]
        for i in range(10):
            q=2*np.pi*(i+.5)/10; C.append(beam((.04*math.cos(q),y,.04*math.sin(q)),((r0+.004)*math.cos(q+.16),y,(r0+.004)*math.sin(q+.16)),.014,.005,up=(0,1,0)))
        H=[]
        for i in range(60):
            q=2*np.pi*i/60; r=r0+(r1-r0)*(.25+.25*(i%3)); 
            ring=[(r*math.cos(q)+.0042*math.cos(b),y+.0028,r*math.sin(q)+.0042*math.sin(b)) for b in np.arange(8)*np.pi/4]; ring2=[(a,2*y-b,c) for a,b,c in ring]; H.append((np.array(ring),[tuple(range(8))[::-1]])); H.append((np.array(ring2),[tuple(range(8))]))
        return (np.array(vs),fs),join(C),join(H)
    ds=[(h*.95,.105,.160),(-h*.95,.105,.160)] if not sprocket else [(-h*.62,.075,.110)]
    for y,r0,r1 in ds:
        a_,b_,c_=disc(y,r0,r1); P.append(mesh(name+'_disc',*a_,M['disc'],smooth=False,col=col)); P.append(mesh(name+'_car',*b_,M['gold' if not sprocket else 'dark'],smooth=False,col=col)); P.append(mesh(name+'_hol',*c_,M['dark'],smooth=False,col=col))
    if sprocket:
        vs=[];n=88
        for i in range(n):
            q=2*np.pi*i/n; r=.098+(.007 if i%2 else 0)
            for rr,yy in((.07,.0),(r,.0),(r,.006),(.07,.006)): vs.append((rr*math.cos(q),h*.62+yy,rr*math.sin(q)))
        fs=[(i*4+k,i*4+(k+1)%4,((i+1)%n)*4+(k+1)%4,((i+1)%n)*4+k) for i in range(n) for k in range(4)]; P.append(mesh(name+'_spr',np.array(vs),fs,M['gold'],smooth=False,col=col))
        P.append(mesh(name+'_sprc',*join([beam((.03*math.cos(q),h*.62,.03*math.sin(q)),(.072*math.cos(q),h*.62,.072*math.sin(q)),.02,.006,up=(0,1,0)) for q in np.arange(5)*2*np.pi/5]),M['dark'],smooth=False,col=col))
    for p in P: p.parent=root
    return root
def build(col):
    M=materials(); root=empty('BIKE',col=col); steer=empty('STEER',col=col); steer.parent=root; steer.location=(FA[0],0,FA[1]); steer.rotation_euler=(0,-RAKE,0)
    H=[]; S=[]
    def add(o,st=False): (S if st else H).append(o); return o
    # ---------- main fairing (shell, both sides)
    O=spline([(.88,.845),(.72,.925),(.50,.965),(.31,.93),(.22,.80),(.13,.66),(.00,.50),(-.10,.36),(-.36,.235),(-.52,.215),(-.50,.165),(-.20,.135),(.16,.150),(.33,.215),(.40,.36),(.445,.50),(.56,.64),(.70,.735),(.82,.79)],8,sharp=(0,3,9,10,13,18))
    cut1=spline([(.36,.60),(.20,.52),(.06,.36),(.02,.27),(.12,.30),(.24,.42),(.36,.52)],6,sharp=(0,3)); 
    gills=[[(.30-.085*i,.47-.075*i),(.335-.085*i,.495-.075*i),(.25-.085*i,.335-.075*i),(.225-.085*i,.325-.075*i)] for i in range(0)]
    slot=[[(.62+.0*i,.80-.035*i),(.40,.775-.045*i),(.39,.76-.045*i),(.61,.788-.035*i)] for i in range(2)]
    def yw(X,Z):
        base=.205-.55*np.maximum(X-.30,0)**1.55-.50*np.maximum(.45-Z,0)**1.35-.55*np.maximum(Z-.80,0)**1.2-.12*np.maximum(-X,0)
        zc=.70+.10*(X-.3); cre=np.exp(-((Z-zc)/.035)**2)*.010*np.clip((.75-X)*4,0,1)      # crease
        step=.016*np.clip((Z-(.55+.35*(X-.2)))/.012,-1,1)*np.clip((X+.1)*3,0,1)*np.clip((.60-X)*5,0,1)
        return base+cre+step*.7
    def fair(X,Y,Z):
        xx,zz=X[:,0,:],Z[:,0,:]; d=sdpoly(O,xx,zz)
        d=smax(d,-sdpoly(cut1,xx,zz),.004)
        for s in slot: d=np.maximum(d,-sdpoly(s,xx,zz))
        d=d[:,None,:]; w=yw(X,Z); s=rint(d,np.abs(Y-(w-.007))-.007,.005); return s
    v,f=mc(fair,(-.56,.90,.02,.235,.11,1.0),.0040); add(mesh('fairing',v,f,M['paint'],col=col,mirror=True))
    # dark liner behind so that gaps read deep
    def liner(X,Y,Z):
        d=sdpoly(O,X[:,0,:],Z[:,0,:])[:,None,:]+.03; return rint(d,np.abs(Y-(yw(X,Z)-.05))-.012,.006)
    v,f=mc(liner,(-.56,.86,.0,.22,.13,.96),.008); add(mesh('liner',v,f,M['dark'],col=col,mirror=True))
    # winglets
    W=[]
    for zz,xx,sp in((.70,.60,.115),(.60,.53,.10)):
        def wing(X,Y,Z,zz=zz,xx=xx,sp=sp):
            q=(Y-.15)/sp; cx=xx-.05*q; th=.0055*(1-.4*q); c=np.maximum(np.abs(X-cx)-.055*(1-.35*q),np.abs(Z-(zz-.05*q**2-.10*(X-cx)))-th); return np.maximum(smax(c,Y-(.15+sp),.004),.13-Y)
        v,f=mc(wing,(xx-.14,xx+.08,.12,.15+sp+.01,zz-.09,zz+.03),.0032); W.append((v,f))
    for v,f in W: add(mesh('wing',v,f,M['carbon'],col=col,mirror=True))
    # ---------- nose
    def nose(X,Y,Z):
        ay=np.abs(Y); top=.985-.50*np.maximum(X-.56,0)**1.05-1.0*ay**1.7; bot=.80+.05*np.maximum(X-.6,0)+.18*ay; side=.150-.42*np.maximum(X-.50,0)**1.25
        d=smax(smax(Z-top,bot-Z,.012),ay-side,.018); d=smax(d,X-(.915-1.5*ay**1.6),.014); d=np.maximum(d,.40-X)
        # intake + lamp slits
        ins=smax(np.abs(Z-(.845+.30*ay))-.012,np.maximum(.03-ay,ay-.125),.003); d=np.maximum(d,-np.maximum(ins,.70-X))
        c=smax(ay-.026,np.abs(Z-.862)-.030,.004); d=np.maximum(d,-np.maximum(c,.66-X))
        return d
    v,f=mc(nose,(.38,.93,-.18,.18,.78,1.01),.0038); add(mesh('nose',v,f,M['paint'],col=col))
    L=[]
    for s in(-1,1): L.append(tube(spline([(.862,s*.034,.854),(.838,s*.075,.866),(.775,s*.118,.880)],8,False),.0042,8))
    add(mesh('drl',*join(L),M['drl'],col=col)); add(mesh('hl',*join([box((.815,s*.07,.868),(.02,.035,.010),(0,0,-s*.6)) for s in(-1,1)]),M['hl'],smooth=False,col=col))
    add(mesh('intake',*join([box((.72,0,.862),(.01,.06,.066))]+[box((.78,0,.838+.012*i),(.05,.054,.0025)) for i in range(5)]),M['dark'],smooth=False,col=col))
    # ---------- windscreen
    n1,n2=26,30; V=[];F=[]
    for i in range(n1):
        u=i/(n1-1); x=.745-.36*u; z=.955+.205*u**.80; w=.115+.055*u-.02*u**3
        for j in range(n2):
            a=(j/(n2-1)-.5)*2; aa=a*1.32; V.append((x-.11*(1-math.cos(aa))*1.0,w*math.sin(aa)/math.sin(1.32)*1.0,z-(1-math.cos(aa))*(.075+.05*u)))
    F=[(i*n2+j,i*n2+j+1,(i+1)*n2+j+1,(i+1)*n2+j) for i in range(n1-1) for j in range(n2-1)]
    g=add(mesh('screen',np.array(V),F,M['glass'],col=col)); 
    e=[V[(n1-1)*n2+j] for j in range(n2)]; add(mesh('screenrim',*tube(e,.0035,8),M['dark'],col=col))
    # ---------- tank
    TO=spline([(.335,.90),(.28,1.005),(.14,1.045),(-.02,1.025),(-.13,.945),(-.215,.865),(-.20,.77),(.0,.74),(.22,.76)],8,sharp=(5,6))
    def tank(X,Y,Z):
        d=sdpoly(TO,X[:,0,:],Z[:,0,:])[:,None,:]; ay=np.abs(Y); w=.165-.30*np.maximum(-X+.02,0)**1.1-.9*np.maximum(Z-.90,0)**1.65-.22*np.maximum(X-.15,0)
        kn=.022*np.exp(-(((X+.04)/.16)**2+((Z-.84)/.10)**2)); s=rint(d,ay-(w-kn),.045)
        rid=np.abs(ay-.055)-.0012; s=np.maximum(s,-np.maximum(rid,-(s+.0028))) if False else s
        ch=.010*np.exp(-((ay-.0)/.035)**2)*np.clip((X+.12)*6,0,1); s=s+ch*np.exp(-((Z-1.03)/.05)**2)
        return s
    v,f=mc(tank,(-.23,.35,-.18,.18,.73,1.06),.0040); add(mesh('tank',v,f,M['paint'],col=col))
    v,f=lathe([(0,.004),(.022,.004),(.026,.002),(.034,.002),(.036,-.004),(.036,-.012)],40); R=np.array(Euler((math.radians(90),0,0)).to_matrix()); v=v@R.T; v=v@np.array(Euler((0,.12,0)).to_matrix()).T; add(mesh('cap',v+np.array([.16,0,1.040]),f,M['metal'],col=col))
    add(mesh('capb',*join([box((.16+.029*math.cos(a),.029*math.sin(a),1.044),(.006,.006,.004)) for a in np.arange(6)*math.pi/3]),M['dark'],smooth=False,col=col))
    # ---------- seat + tail
    SO=spline([(-.19,.862),(-.30,.842),(-.44,.858),(-.52,.895),(-.52,.85),(-.36,.80),(-.20,.80)],8,sharp=(0,3,4))
    v,f=mc(lambda X,Y,Z: rint(sdpoly(SO,X[:,0,:],Z[:,0,:])[:,None,:],np.abs(Y)-(.075+.28*np.maximum(-X-.2,0)-.5*np.maximum(-X-.36,0)),.022),(-.54,-.17,-.16,.16,.79,.91),.004); add(mesh('seat',v,f,M['seat'],col=col))
    T=spline([(-.49,.90),(-.60,.965),(-.76,1.010),(-1.01,1.052),(-1.03,1.030),(-.90,.965),(-.70,.880),(-.52,.79),(-.36,.755),(-.18,.775),(-.18,.815),(-.36,.80),(-.49,.845)],8,sharp=(0,3,4,9,10))
    def tail(X,Y,Z):
        d=sdpoly(T,X[:,0,:],Z[:,0,:])[:,None,:]; ay=np.abs(Y); w=.122-.135*np.maximum(-X-.50,0)**1.0-.16*np.maximum(X+.36,0)-.35*np.maximum(Z-(.93-.12*(X+.6)),0)
        s=rint(d,ay-w,.016); duct=smax(np.abs(ay-.055)-.022,np.abs(Z-(.985-.20*(X+.85)))-.013,.006); s=np.maximum(s,-np.maximum(duct,X+.80)); return s
    v,f=mc(tail,(-1.05,-.16,-.14,.14,.74,1.07),.0036); add(mesh('tail',v,f,M['paint'],col=col))
    # tail light: one thin red blade wrapping the end
    P=[]
    for s in(-1,1): P.append(tube(spline([(-1.032,0,1.040),(-1.026,s*.028,1.038),(-.985,s*.056,1.026),(-.90,s*.074,1.004)],10,False),.0052,8))
    P.append(tube([(-1.0,-.034,1.012),(-1.0,.034,1.012)],.004,8)); add(mesh('taillight',*join(P),M['tail'],col=col))
    # ---------- frame spars, subframe
    def spar(X,Y,Z):
        q=spline([(.47,.90),(.52,.80),(.36,.70),(.06,.60),(-.08,.52),(-.12,.36),(-.20,.36),(-.20,.54),(-.10,.66),(.10,.74),(.30,.86)],6,sharp=()); d=sdpoly(q,X[:,0,:],Z[:,0,:])[:,None,:]; w=.072+.075*np.clip((.5-X)/.35,0,1); return rint(d,np.abs(np.abs(Y)-w)-.017,.008)
    v,f=mc(spar,(-.22,.54,-.18,.18,.34,.92),.005); add(mesh('frame',v,f,M['metal'],col=col))
    # ---------- engine block + detail
    E=[box((.10,0,.44),(.34,.24,.20),(0,-.25,0)),box((.21,0,.58),(.16,.24,.16),(0,-.55,0)),box((-.06,0,.36),(.20,.22,.20)),box((.26,0,.655),(.13,.21,.06),(0,-.55,0))]
    for i in range(9): E.append(box((.20+.010*i*0,0,.52+.014*i),(.19,.262,.004),(0,-.55,0)))
    o=add(mesh('engine',*join(E),M['dark'],smooth=False,col=col)); bevel(o,.006)
    C=[]
    for s in(-1,1):
        for x,z,r,w in((.02,.40,.085,.125),(.155,.42,.05,.12),(-.10,.36,.055,.118)):
            v,f=lathe([(0,.012),(r*.55,.012),(r*.6,.006),(r*.86,.004),(r,-.004),(r,-.03)],48); v=v*np.array([1,s,1])+np.array([x,s*w,z]); C.append((v,f if s>0 else [q[::-1] for q in f]))
            for k in range(8): a=k*math.pi/4; C.append(tube([(x+r*.86*math.cos(a),s*(w-.004),z+r*.86*math.sin(a)),(x+r*.86*math.cos(a),s*(w+.012),z+r*.86*math.sin(a))],.0045,6))
    add(mesh('covers',*join(C),M['metal'],col=col))
    rng=random.Random(4); G=[]
    for i in range(16):
        s=rng.choice((-1,1)); y=s*rng.uniform(.10,.135); a=(rng.uniform(-.15,.3),y,rng.uniform(.30,.68)); b=(a[0]+rng.uniform(-.18,.18),s*rng.uniform(.10,.14),a[2]+rng.uniform(-.16,.16)); m_=((a[0]+b[0])/2,s*.15,(a[2]+b[2])/2-.03); G.append(tube(spline([a,m_,b],8,False),rng.uniform(.003,.0075),8))
    add(mesh('hoses',*join(G),M['rubber'],col=col))
    # airbox / subframe mass that closes the hole under the seat
    def mass(X,Y,Z):
        q=spline([(.12,.74),(.10,.56),(-.06,.50),(-.20,.52),(-.30,.62),(-.42,.72),(-.50,.80),(-.40,.79),(-.20,.80),(0,.78)],6); d=sdpoly(q,X[:,0,:],Z[:,0,:])[:,None,:]; w=.088+.02*np.sin(X*60)*0-.10*np.maximum(-X-.25,0); d=rint(d,np.abs(Y)-w,.02)
        g=smax(np.abs(((X*.8+Z*.6)/.022)%1-.5)*.022-.0035,-(np.abs(Y)-(w-.006)),.001); return np.maximum(d,-np.maximum(g,np.maximum(Z-.72,.56-Z)))
    v,f=mc(mass,(-.52,.14,-.13,.13,.48,.82),.005); add(mesh('airbox',v,f,M['dark'],col=col))
    SF=[]
    for sgn in(-1,1):
        SF+= [tube(spline([(-.08,sgn*.125,.62),(-.28,sgn*.115,.70),(-.55,sgn*.075,.83)],8,False),.011,10),tube([(-.14,sgn*.12,.50),(-.42,sgn*.10,.76)],.010,10),tube([(-.25,sgn*.12,.58),(-.24,sgn*.12,.70)],.008,8)]
    add(mesh('subframe',*join(SF),M['metal'],col=col))
    # radiator
    add(mesh('rad',*join([box((.415,0,.50),(.022,.26,.26),(0,-.25,0))]+[box((.43+.002,0,.39+.0085*i),(.012,.25,.0022),(0,-.25,0)) for i in range(27)]),M['dark'],smooth=False,col=col))
    # headers
    X=[]
    for y in(-.075,-.025,.025,.075): X.append(tube(spline([(.33,y,.60),(.40,y,.52),(.36,y*.9,.34),(.18,y*.6-.02,.215),(-.05,-.03,.195)],8,False),.019,12))
    X.append(tube(spline([(-.05,-.03,.195),(-.22,-.06,.20),(-.33,-.13,.25)],8,False),.032,14)); add(mesh('header',*join(X),M['gold'],col=col))
    # muffler, short, right side
    p0,p1=np.array([-.30,-.150,.245]),np.array([-.60,-.185,.385]); d=(p1-p0)/np.linalg.norm(p1-p0); L_=np.linalg.norm(p1-p0)
    t=np.array([0,.02,.06,.5,.92,.97,1.0,1.0,.90]); r=np.array([.022,.034,.047,.054,.052,.047,.043,.034,.032]); add(mesh('muffler',*tube(p0+d*(t*L_)[:,None],r,28,cap=False),M['carbon'],col=col)); add(mesh('muffin',*tube([p0+d*L_*.86,p0+d*L_*.87],.033,20),M['dark'],col=col))
    add(mesh('mufring',*tube(p0+d*(np.array([.93,.985])*L_)[:,None],np.array([.0535,.0495]),28,cap=False),M['metal'],col=col))
    # ---------- swingarm
    def swing(X,Y,Z):
        q=spline([(-.10,.47),(-.08,.40),(-.24,.33),(-.52,.285),(-.77,.285),(-.79,.325),(-.77,.360),(-.58,.375),(-.38,.44),(-.22,.50)],6); h_=spline([(-.24,.43),(-.27,.375),(-.44,.335),(-.52,.345),(-.42,.39)],6); d=smax(sdpoly(q,X[:,0,:],Z[:,0,:]),-sdpoly(h_,X[:,0,:],Z[:,0,:]),.006)[:,None,:]; w=.105+.030*np.clip((-X-.2)/.25,0,1); a=rint(d,np.abs(np.abs(Y)-w)-.016,.008)
        br=rint(np.hypot(X+.235,Z-.44)-.045,np.abs(Y)-.11,.01); return smin(a,br,.02)
    v,f=mc(swing,(-.81,-.06,-.17,.17,.26,.52),.0042); add(mesh('swingarm',v,f,M['metal'],col=col))
    ax=[tube([(RA[0],s*.09,RA[1]),(RA[0],s*.165,RA[1])],.021,24) for s in(-1,1)]+[tube([(RA[0],s*.165,RA[1]),(RA[0],s*.172,RA[1])],.014,6) for s in(-1,1)]; add(mesh('axle',*join(ax),M['dark'],col=col))
    # shock, hugger, chain
    sp=[(-.16+.022*math.cos(a)-.05*a/50,.022*math.sin(a),.50+.0036*a) for a in np.linspace(0,50,320)]; add(mesh('spring',*tube(sp,.0050,8),M['paint2'],col=col))
    n1,n2=22,17; V=[]
    for i in range(n1):
        a=math.radians(38+i*95/(n1-1))
        for j in range(n2): q=(j/(n2-1)-.5)*2; rr=RR+.022-.035*q*q; V.append((RA[0]+rr*math.cos(a),q*.108,RA[1]+rr*math.sin(a)))
    o=add(mesh('hugger',np.array(V),[(i*n2+j,i*n2+j+1,(i+1)*n2+j+1,(i+1)*n2+j) for i in range(n1-1) for j in range(n2-1)],M['carbon'],col=col)); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.004
    yc=.0625*1.0+.004; ch=[]; r0=.100;r1=.034; pv=np.array([-.10,.40]); ra=np.array(RA)
    path=[]; 
    for a in np.linspace(math.radians(100),math.radians(265),40): path.append((ra[0]+r0*math.cos(a),ra[1]+r0*math.sin(a)))
    for a in np.linspace(math.radians(-80),math.radians(85),24): path.append((pv[0]+r1*math.cos(a),pv[1]+r1*math.sin(a)))
    path=np.array(path+[path[0]]); seg=np.r_[0,np.cumsum(np.hypot(*np.diff(path,axis=0).T))]; nl=104
    q=np.linspace(0,seg[-1],nl,endpoint=False); cx=np.interp(q,seg,path[:,0]);cz=np.interp(q,seg,path[:,1])
    for i in range(nl): j=(i+1)%nl; w=.0045 if i%2 else .008; [ch.append(beam((cx[i],yc+s*w,cz[i]),(cx[j],yc+s*w,cz[j]),.0025,.011)) for s in(-1,1)]
    add(mesh('chain',*join(ch),M['metal'],smooth=False,col=col))
    # ---------- pegs, levers
    Q=[]
    for s in(-1,1):
        Q+= [tube([(-.40,s*.15,.46),(-.40,s*.245,.46)],.0105,12),beam((-.24,s*.145,.50),(-.40,s*.155,.46),.012,.035),beam((-.24,s*.145,.42),(-.40,s*.155,.45),.010,.022),tube(spline([(-.40,s*.168,.475),(-.30,s*.175,.455),(-.235,s*.185,.44),(-.235,s*.215,.44)],6,False),.0055,8)]
        Q.append(beam((-.42,s*.15,.44),(-.44,s*.152,.56),.004,.07))
    o=add(mesh('pegs',*join(Q),M['dark'],smooth=False,col=col))
    # ---------- cockpit
    ck=[box((.455,0,1.005),(.012,.185,.115),(0,-1.02,0))]; o=add(mesh('dash',*ck[0],M['dark'],smooth=False,col=col)); bevel(o,.006,3)
    dv=np.array([(0,-.082,-.047),(0,.082,-.047),(0,.082,.047),(0,-.082,.047)]); R=np.array(Euler((0,-1.02,0)).to_matrix()); dv=(dv+np.array([-.0068,0,0]))@R.T+np.array([.455,0,1.005])
    o=add(mesh('display',dv,[(0,3,2,1)],M['display'],smooth=False,col=col)); uv=o.data.uv_layers.new(name='UVMap')
    for lp in o.data.loops: uv.data[lp.index].uv={0:(1,0),1:(0,0),2:(0,1),3:(1,1)}[lp.vertex_index]
    # stay
    add(mesh('stay',*join([tube([(.50,s*.05,.90),(.468,s*.05,.985)],.006,8) for s in(-1,1)]),M['dark'],col=col))
    # ---------- steering parts in steer space (local z = fork axis, origin at front axle)
    Fk=[];Fd=[];Gd=[]
    for s in(-1,1):
        Fk.append(tube([(.028,s*.108,.04),(.028,s*.108,.30)],.0205,24)); Gd.append(tube([(.028,s*.108,.28),(.028,s*.108,.70)],.0275,28)); Fd.append(tube([(.028,s*.108,.275),(.028,s*.108,.295)],.030,24))
        Fd.append(beam((.028,s*.108,.06),(0,s*.108,-.012),.03,.05)); Fd.append(tube([(0,s*.07,0),(0,s*.128,0)],.017,20))
        # caliper
        Fd.append(beam((-.125,s*.077,.055),(-.095,s*.077,.150),.052,.044)); 
        for k in range(2): Fd.append(tube([(-.120+.02*k,s*.078,.080+.05*k),(-.120+.02*k,s*.108,.080+.05*k)],.017,16))
        Fd.append(tube(spline([(-.09,s*.10,.16),(-.02,s*.125,.26),(-.06,s*.13,.45),(-.06,s*.07,.66)],8,False),.004,8))
    Fd+= [box((.012,0,.50),(.075,.275,.035)),box((.012,0,.675),(.075,.265,.028)),tube([(-.02,0,.47),(-.02,0,.70)],.022,20)]
    bar=[];grip=[]
    for s in(-1,1):
        bar.append(tube([(.02,s*.115,.625),(-.062,s*.375,.590)],.0105,14)); grip.append(tube([(-.028,s*.262,.605),(-.060,s*.372,.5905)],.0165,20)); bar.append(tube([(.028,s*.108,.60),(.028,s*.108,.65)],.033,24)); bar.append(tube([(-.0605,s*.374,.5905),(-.066,s*.394,.588)],.015,16))
        bar.append(tube(spline([(.028,s*.225,.612),(.060,s*.235,.604),(.022,s*.30,.592),(-.008,s*.365,.586)],8,False),.0052,8)); bar.append(box((-.01,s*.225,.615),(.04,.04,.035),(0,0,0)))
        # lever guard
        bar.append(tube(spline([(-.066,s*.394,.588),(-.03,s*.41,.585),(.045,s*.385,.590),(.062,s*.32,.595)],8,False),.006,8))
    # fender
    n1,n2=30,17; V=[]
    for i in range(n1):
        a=math.radians(20+i*118/(n1-1))
        for j in range(n2): q=(j/(n2-1)-.5)*2; rr=FR+.018-.055*q*q-.10*abs(q)**5; V.append((rr*math.cos(a),q*.078,rr*math.sin(a)))
    ff=[(i*n2+j,i*n2+j+1,(i+1)*n2+j+1,(i+1)*n2+j) for i in range(n1-1) for j in range(n2-1)]; o=add(mesh('fender',np.array(V),ff,M['paint'],col=col),1); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.004
    add(mesh('forks',*join(Fk),M['disc'],col=col),1); add(mesh('forkgold',*join(Gd),M['dark'],col=col),1); o=add(mesh('forkdark',*join(Fd),M['metal'],smooth=False,col=col),1); bevel(o,.003); add(mesh('bars',*join(bar),M['dark'],col=col),1); add(mesh('grips',*join(grip),M['seat'],col=col),1)
    # mirrors on fairing
    for s,nm in((1,'mirrorL'),(-1,'mirrorR')):
        me=empty(nm,(.58,s*.155,.955),col); me.parent=root
        a=mesh(nm+'_arm',*tube(spline([(0,0,0),(-.01,s*.09,.055),(-.03,s*.16,.075)],8,False),np.linspace(.011,.007,17),12),M['paint'],col=col)
        def mir(X,Y,Z):
            q=spline([(-.075,-.012),(-.03,-.036),(.085,-.028),(.115,.010),(.06,.034),(-.05,.030)],8,sharp=(3,)); d=sdpoly(q,Y[0,:,:],Z[0,:,:])[None]; return smax(d-.004+3.5*np.maximum(X-.006,0),np.maximum(-X-.012,X-.045),.006)
        v,f=mc(mir,(-.016,.05,-.09,.13,-.045,.045),.003); v=v*np.array([1,s,1])+np.array([-.045,s*.185,.080]); a2=mesh(nm+'_shell',v,f if s>0 else f[:,::-1],M['paint'],col=col)
        q=spline([(-.070,-.010),(-.03,-.032),(.082,-.025),(.106,.009),(.058,.030),(-.047,.026)],6,sharp=(3,)); gl=mesh(nm+'_glass',np.array([(-.0585,s*(.185+a_),.080+b_) for a_,b_ in q]),[tuple(range(len(q)))[::(1 if s<0 else -1)]],None,smooth=False,col=col)
        gl.data.materials.append(bpy.data.materials.get('mglass') or simple('mglass',(.7,.72,.75),.03,1.,fg=1))
        for x in(a,a2,gl): x.parent=me
    for o in H: o.parent=root
    for o in S: o.parent=steer
    rw=wheel(col,M,RR,.218,.20,'RW',True); rw.parent=root; rw.location=(RA[0],0,RA[1]); fw=wheel(col,M,FR,.218,.122,'FW'); fw.parent=steer
    return root
if __name__=='__main__':
    s=reset(1200,560,16); col=bpy.data.collections.new('BIKE'); s.collection.children.link(col); t0=time.time(); build(col); print('built',time.time()-t0,sum(len(o.data.polygons) for o in col.objects if o.type=='MESH'))
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/bike.blend')
