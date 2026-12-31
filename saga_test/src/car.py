from kit import *
def car_mats():
    M={}
    m,t=new_mat('cpaint'); co=t.n('ShaderNodeTexCoord').outputs['Object']; v=t.n('ShaderNodeTexVoronoi'); t.put(v.inputs['Vector'],co); t.put(v.inputs['Scale'],55.); r=t.sep(v.outputs['Color'])[0]; h=t.m('MULTIPLY',t.m('POWER',t.m('SUBTRACT',1.,t.m('DIVIDE',v.outputs['Distance'],t.m('ADD',t.m('MULTIPLY',r,.45),.02)),clamp=True),.5),r)
    d=t.sstep(.42,.7,t.noise(co,3.,5,.7)); n=t.bump(h,.5,.006); finish(t,pbr(t,(.006,.007,.010),t.m('ADD',.24,t.m('MULTIPLY',d,.25)),.5,coat=1.,crough=.04,normal=n,cnormal=n)); M['paint']=m
    M['trim']=simple('ctrim',(.012,.012,.014),.45,.1); M['chrome']=simple('cchrome',(.25,.26,.28),.2,1.); M['rub']=simple('crub',(.012,.012,.012),.5)
    m,t=new_mat('cglass'); g=t.n('ShaderNodeBsdfGlossy'); t.put(g.inputs['Roughness'],.02); g.inputs[0].default_value=(1,1,1,1); tr=t.n('ShaderNodeBsdfTransparent'); t.put(tr.inputs[0],(.10,.12,.14)); f=t.n('ShaderNodeFresnel'); t.put(f.inputs[0],1.6); mx=t.n('ShaderNodeMixShader'); t.put(mx.inputs[0],f.outputs[0]); t.L(tr.outputs[0],mx.inputs[1]); t.L(g.outputs[0],mx.inputs[2]); finish(t,mx.outputs[0]); M['glass']=m
    M['head']=emis('chead',(.86,.93,1.),60.); M['drl']=emis('cdrl',(.8,.9,1.),18.); M['brake']=emis('cbrake',(1.,.02,.008),30.); M['amb']=emis('camb',(1.,.3,.03),8.)
    return M
def car(col,M,name='CAR',parts=False):
    """low armoured pursuit saloon, black. nose toward +X, origin on the ground at the centre"""
    root=empty(name,col=col); out={}
    def add(k,v,f,m,**kw): o=mesh(name+'_'+k,v,f,M[m],col=col,**kw); o.parent=root; out[k]=o; return o
    B=spline([(2.42,.42),(2.46,.60),(2.36,.74),(1.90,.84),(1.05,.94),(.20,.98),(-1.2,1.0),(-2.10,1.0),(-2.38,.96),(-2.42,.72),(-2.36,.38),(-1.9,.26),(0,.22),(1.9,.24)],8,sharp=(8,9))
    G=spline([(1.12,.90),(.38,1.30),(-.10,1.405),(-.70,1.415),(-1.30,1.33),(-2.0,1.02),(-1.6,.95),(.6,.90)],8,sharp=(0,5))
    win=spline([(.80,1.0),(.32,1.265),(-.08,1.345),(-.66,1.352),(-1.18,1.275),(-1.52,1.09),(-1.40,1.03),(-.2,1.01)],6,sharp=(0,5))
    ws=[(1.44,.33),(-1.46,.335)]
    def body(X,Y,Z):
        b=sdpoly(B,X[:,0,:],Z[:,0,:])[:,None,:]; g=sdpoly(G,X[:,0,:],Z[:,0,:])[:,None,:]
        w=.955-.10*np.clip((np.abs(X)-1.7)/.75,0,1)**2-.22*np.clip((.45-Z)/.3,0,1)**2*.5-.05*np.clip((Z-.80)/.2,0,1)**2; cr=.014*np.exp(-((Z-(.79-.02*X))/.03)**2); w=w+cr
        gw=.86-.55*np.maximum(Z-.93,0)**1.05-.06*np.clip((np.abs(X+.3)-.8),0,1)
        d=rint(b,np.abs(Y)-w,.07); d2=rint(g,np.abs(Y)-gw,.06); d=smin(d,d2,.03)
        for x,z in ws:
            r=np.hypot(X-x,Z-z); fl=np.maximum(np.abs(r-.41)-.02,.55-np.abs(Y)); fl=np.maximum(fl,np.abs(Y)-.985); d=smin(d,np.maximum(fl,.36-Z+0*X),.03); d=np.maximum(d,-np.maximum(r-.385,.58-np.abs(Y)))
        # glass recess
        si=sdpoly(win,X[:,0,:],Z[:,0,:])[:,None,:]; d=np.maximum(d,-np.maximum(si,gw-.055-np.abs(Y))); 
        # nose: intake + lamp slot
        d=np.maximum(d,-np.maximum(np.maximum(np.abs(Z-.42)-.085,np.abs(Y)-.62),2.20-X)); d=np.maximum(d,-np.maximum(np.maximum(np.abs(Z-(.655+.03*np.abs(Y)))-.030,np.abs(np.abs(Y)-.58)-.29),2.12-X)); d=np.maximum(d,-np.maximum(np.maximum(np.abs(Z-.80)-.028,np.abs(Y)-.83),X+2.33))
        # shut lines
        for xx in(.92,-.18,-1.18): d=np.maximum(d,-np.maximum(np.maximum(np.abs(X-xx+.10*(Z-.6))-.006,.86-np.abs(Y)),np.maximum(.30-Z,Z-1.0)))
        d=np.maximum(d,-np.maximum(np.maximum(np.abs(np.abs(Y)-(.72-.05*(X-1.)))-.006,np.maximum(1.05-X,X-2.2)),.75-Z))
        return d
    v,f=mc(body,(-2.5,2.52,-1.02,1.02,.18,1.46),.0165); add('body',v,f,'paint')
    # glass house: slightly smaller greenhouse
    def gl(X,Y,Z):
        g=sdpoly(G,X[:,0,:],Z[:,0,:])[:,None,:]; gw=.86-.55*np.maximum(Z-.93,0)**1.05-.06*np.clip((np.abs(X+.3)-.8),0,1); return np.maximum(rint(g+.004,np.abs(Y)-gw+.030,.05),.95-Z)
    v,f=mc(gl,(-2.1,1.2,-.9,.9,.93,1.44),.018); add('glass',v,f,'glass')
    # windscreen + rear screen: glass panels laid on the shell
    def pane(a,b,w0,w1,n=10):
        V=[];
        for i in range(n):
            q=i/(n-1); x=a[0]+(b[0]-a[0])*q; z=a[1]+(b[1]-a[1])*q+.026+.05*math.sin(q*math.pi); w=w0+(w1-w0)*q
            for j in range(13): s=(j/12-.5)*2; V.append((x-.06*s*s*np.sign(a[0]-b[0]),s*w,z-.018*s*s))
        return np.array(V),[(i*13+j,i*13+j+1,(i+1)*13+j+1,(i+1)*13+j) for i in range(n-1) for j in range(12)]
    add('screen',*pane((1.02,.945),(.30,1.335),.74,.60),'glass'); add('rear',*pane((-1.98,1.02),(-1.30,1.335),.70,.58),'glass')
    # lights
    L=[];D=[];BR=[]
    for s in(-1,1):
        for i in range(4): L.append(box((2.24-.035*i,s*(.36+.135*i),.665+.004*i),(.03,.095,.032),(0,0,-s*.25)))
        D.append(tube([(2.33,s*.30,.615),(2.26,s*.62,.622),(2.10,s*.88,.65)],.010,8))
        for i in range(2): BR.append(box((-2.36,s*.5,.80),(.02,.60,.022)))
    BR.append(box((-2.355,0,.80),(.02,.6,.010))); add('head',*join(L),'head',smooth=False); add('drl',*join(D),'drl'); add('brake',*join(BR),'brake',smooth=False)
    T=[box((2.22,0,.36+.032*i),(.05,1.2,.010)) for i in range(5)]+[box((2.30,0,.29),(.22,1.55,.02)),box((-2.30,0,.32),(.2,1.5,.10))]+[box((-2.2,s*.55,.34),(.35,.16,.07)) for s in(-1,1)]
    for s in(-1,1): T.append(beam((.62,s*.86,1.0),(.66,s*1.02,1.06),.03,.05)); T.append(box((.64,s*1.08,1.08),(.12,.20,.12),(0,0,s*.1))); T.append(box((0,s*.93,.27),(2.0,.06,.12)))
    add('trim',*join(T),'trim',smooth=False)
    W=[]
    for i,(x,z) in enumerate(ws):
        for s in(-1,1):
            h=.13; ty=[(.24,-h*.8),(.32,-h),(.335,-h*.8),(.337,0),(.335,h*.8),(.32,h),(.24,h*.8)]; v,f=lathe(ty,40); a=(v,f); rim,fr=lathe([(0,s*h*.45),(.05,s*h*.55),(.06,s*h*.35),(.22,s*h*.62),(.245,s*h*.85),(.25,s*h*.6),(.25,-s*h*.6)],40); sp=[beam((.05*math.cos(q),s*h*.5,.05*math.sin(q)),(.235*math.cos(q),s*h*.74,.235*math.sin(q)),.035,.03,up=(0,1,0)) for q in np.arange(9)*2*np.pi/9]
            e=empty(name+f'_w{i}{s}',(x,s*.80,z),col); e.parent=root; o=mesh(name+'_ty',*a,M['rub'],col=col); o.parent=e; o=mesh(name+'_ri',*join([(rim,fr)]+sp),M['trim'],smooth=False,col=col); o.parent=e; W.append(e)
    return root,out,W
def drone(col=None,scale=1.,mats_=None):
    """one unit of the dragon: carbon frame, four ducted rotors, lamp ring. ~0.34 m"""
    dk=bpy.data.materials.get('dk') or simple('dk',(.02,.021,.024),.35,.5); mt=bpy.data.materials.get('dkm') or simple('dkm',(.22,.22,.24),.28,1.); ro=bpy.data.materials.get('dkr')
    if not ro:
        ro,t=new_mat('dkr'); g=t.n('ShaderNodeBsdfGlossy'); t.put(g.inputs[0],(.5,.5,.55)); g.inputs[1].default_value=.35; tr=t.n('ShaderNodeBsdfTransparent'); mx=t.n('ShaderNodeMixShader'); mx.inputs[0].default_value=.16; t.L(tr.outputs[0],mx.inputs[1]); t.L(g.outputs[0],mx.inputs[2]); finish(t,mx.outputs[0])
    A=[];B=[];R=[];L=[]
    A.append(box((0,0,0),(.17,.075,.036))); A.append(box((.03,0,.022),(.10,.05,.020))); A.append(box((-.075,0,.010),(.05,.05,.04)))
    for sx in(-1,1):
        for sy in(-1,1):
            c=(sx*.115,sy*.125,.012); A.append(beam((sx*.05,sy*.03,.004),c,.016,.012)); v,f=lathe([(.074,-.012),(.080,-.014),(.083,0),(.080,.014),(.074,.012),(.074,-.012)],28); A.append((v[:,[0,2,1]]+np.array(c),[q[::-1] for q in f])); B.append(tube([(c[0],c[1],-.012),(c[0],c[1],.016)],.013,12)); v,f=lathe([(.010,0),(.072,.001)],28); R.append((v[:,[0,2,1]]+np.array(c),f))
            for k in range(3): q=k*2.094+sx; A.append(beam((c[0],c[1],-.008),(c[0]+.074*math.cos(q),c[1]+.074*math.sin(q),-.008),.006,.004))
    B.append(tube([(.085,0,-.004),(.102,0,-.004)],.017,16)); 
    v,f=lathe([(.024,-.004),(.030,-.004),(.030,.004),(.024,.004),(.024,-.004)],24); L.append((v[:,[1,0,2]]+np.array([-.105,0,.012]),f)); L.append(box((0,.040,.004),(.09,.004,.008))); L.append(box((0,-.040,.004),(.09,.004,.008)))
    return dict(frame=(join(A),dk),metal=(join(B),mt),rotor=(join(R),ro),lamp=(join(L),None))
if __name__=='__main__':
    s=reset(900,420,20); col=bpy.data.collections.new('CARC'); s.collection.children.link(col); M=car_mats(); car(col,M); print(sum(len(o.data.polygons) for o in col.objects if o.type=='MESH')); bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/car.blend')
    setfog(amount=0.); w=s.world; b=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; [w.node_tree.links.remove(l) for l in list(b.inputs[0].links)]; b.inputs[0].default_value=(.05,.06,.08,1)
    mesh('gr',*box((0,0,-.05),(60,60,.1)),simple('gr',(.03,.03,.035),.3),smooth=False); light('AREA',(-2,4,4),(.8,.9,1),500,3,target=(0,0,.5)); light('AREA',(5,-4,3),(1,.8,.7),200,2,target=(0,0,.5)); light('AREA',(0,-1,5),(.7,.8,1.),200,4,size_y=.5,target=(0,0,1))
    camera((6.4,-4.2,1.5),(0,0,.62),50); render(ROOT+'/out/car.png')
