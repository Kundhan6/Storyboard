"""the garage: cables, cold noodles, three friends behind a chair, one screen"""
from shots import *
from dragon import *
from shots2 import COLD,SCR,digits,segs,RNG
import os,cv2,OpenEXR
from scipy.spatial import cKDTree
_M={}
def mon3d():
    if _M: return _M
    D=Dragon(L=300.,ds=3.0,na=24,seed=2,dense_head=.6); C=path([(0,0,0),(-34,4,4),(-80,20,26),(-140,10,20),(-200,-22,-20),(-262,-6,-22),(-320,20,12),(-380,10,8)]); P,c,sz,b,sd,ph,nr=D.place(C,0.,.36,jit=0.); t=cKDTree(P); pr=t.query_pairs(4.2,output_type='ndarray'); dl=np.linalg.norm(P[pr[:,0]]-P[pr[:,1]],axis=1); k=(dl>1.)&(RNG(3).random(len(pr))<.45); P=P+np.array([128.,0,0]); t2=cKDTree(P); nb=np.array([len(q) for q in t2.query_ball_point(P,6.)],float); w=np.minimum(1,(np.median(nb)/nb)**1.35); _M['w']=w; _M.update(P=P,sd=sd,b=b,ph=ph,ed=pr[k]); return _M
def monitor(path,f,front,w=1344,h=560,cold=1.):
    """main screen. the dragon turns slowly, thin lines like an x-ray"""
    if os.path.exists(path): return path
    m=mon3d(); a=math.radians(-8+.22*f); cam=Cam((math.sin(a)*430,-math.cos(a)*430,18),lookat((math.sin(a)*430,-math.cos(a)*430,18),(4,0,2)),33.,W=w,H=h); im=np.zeros((h,w,3))+np.array([.005,.012,.021]); P=m['P']; d=m['sd']-front+(m['ph']-.5)*12; k=np.clip(d/1.5,0,1)[:,None]; fl=np.exp(-((d-1.5)/3.)**2)[:,None]; col=COLD*(1-k)*.8*cold+np.array([1.,.035,.012])*k*1.3+np.array([1.,.7,.55])*fl*2.; w=m['w'][:,None]; col=col*w; e=m['ed']; xx=np.arange(-240,241,30.); z0=np.full(len(xx),-90.); segs(im,cam,np.stack([xx,xx*0+60,z0],1),np.stack([xx,xx*0+60,-z0],1),SCR*.10,.35); zz=np.arange(-90,91,30.); segs(im,cam,np.stack([zz*0-260,zz*0+60,zz],1),np.stack([zz*0+260,zz*0+60,zz],1),SCR*.10,.35)
    splat(im,P[e[:,0]],P[e[:,1]],(col[e[:,0]]+col[e[:,1]])*.10,.13,cam,cam,gain=5.,minr=.36); splat(im,P,P,col*(.6+.5*m['b'])[:,None],.40,cam,cam,gain=1.7,minr=.46)
    # side bars: numbers running
    r=RNG(int(f)//3); 
    for i in range(26):
        g=digits('%06d'%r.integers(0,999999)); q=np.stack([g[:,0]*1.0+196,g[:,0]*0-20,g[:,1]*1.0+70-i*5.8],1); splat(im,q,q,np.broadcast_to(COLD*(.34 if i%5 else .9),q.shape),.40,cam,cam,gain=1.6,minr=.4)
    im=PO.blur(im.astype(np.float32),.6)*.8+PO.blur(im.astype(np.float32),5.)*.35; os.makedirs(os.path.dirname(path),exist_ok=True); tmp=path+f'.{os.getpid()}.tmp.exr'; OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':im.astype(np.float16)}).write(tmp); os.replace(tmp,path); return path
def side(path,kind,w=480,h=640):
    if os.path.exists(path): return path
    r=RNG(kind); im=np.zeros((h,w,3),np.float32)+np.array([.004,.010,.016],np.float32); C=[(.35,.75,1.),(.15,.62,.80),(1.,.28,.08),(.45,.4,1.)][kind%4]; C=np.array(C)
    if kind%4==0:
        for y in range(14,h-14,15):
            x=18+int(r.integers(0,4))*22
            while x<w-60 and r.random()<.86: L=int(r.integers(8,70)); cv2.rectangle(im,(x,y),(x+L,y+5),tuple(float(q) for q in C*r.uniform(.12,.7)),-1); x+=L+9
    elif kind%4==1:
        for k in range(5):
            y0=60+k*125; x=np.arange(w); y=y0+30*np.sin(x*.05*(k+1)*.4+k)*np.exp(-((x-w*r.random())/90)**2)+r.normal(0,2.2,w)+12*np.sin(x*.017+k); cv2.polylines(im,[np.stack([x,y],1).astype(np.int32)],False,tuple(float(q) for q in C*.9),2,cv2.LINE_AA)
            for q in range(0,w,40): cv2.line(im,(q,y0-50),(q,y0+50),tuple(float(z) for z in C*.05),1)
    elif kind%4==2:
        for i in range(8):
            for j in range(11):
                if r.random()<.8: v=r.random()**2.5; cv2.rectangle(im,(20+i*56,20+j*56),(20+i*56+46,20+j*56+46),tuple(float(q) for q in C*(.05+.7*v)),-1 if v>.3 else 2)
    else:
        for i in range(9): cv2.circle(im,(w//2,h//2),24+i*28,tuple(float(q) for q in C*(.12+.5*(i%3==0))),1+(i%3==0),cv2.LINE_AA)
        for i in range(60): a=r.random()*6.28; d=r.random()*240; cv2.circle(im,(int(w/2+math.cos(a)*d),int(h/2+math.sin(a)*d)),2+int(r.integers(0,4)),tuple(float(q) for q in C),-1,cv2.LINE_AA)
    os.makedirs(os.path.dirname(path),exist_ok=True); OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':np.ascontiguousarray(im).astype(np.float16)}).write(path); return path
def scrmat(name,path,k,cam=1.,glo=1.):
    m,t=new_mat(name); uv=t.n('ShaderNodeUVMap').outputs[0]; x=t.n('ShaderNodeTexImage',interpolation='Cubic'); x.name='scr'; x.image=bpy.data.images.load(path); x.image.colorspace_settings.name='Linear Rec.709'; t.L(uv,x.inputs[0]); finish_=kit.finish; lp=t.n('ShaderNodeLightPath'); st=t.m('MULTIPLY',k,t.m('ADD',t.m('ADD',t.m('MULTIPLY',lp.outputs['Is Camera Ray'],cam-1.),t.m('MULTIPLY',lp.outputs['Is Glossy Ray'],glo-1.)),1.)); finish_(t,pbr(t,(.004,.004,.005),.10,0,emit=x.outputs[0],estr=st,coat=.6,crough=.04),fog=False); m.cycles.emission_sampling='FRONT'; return m
def panel(name,c,w,h,yaw,tilt,mat,curve=0.,col=None):
    """screen that faces -y"""
    n=16 if curve else 2; V=[];U=[]; F=[]
    for i in range(n):
        q=i/(n-1)-.5; 
        for j in(0,1): V.append((q*w,-curve*(1-4*q*q)*-1.,(j-.5)*h)); U.append((q+.5,j))
    F=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)]; R=np.array(Euler((tilt,0,yaw)).to_matrix()); V=np.array(V)@R.T+np.array(c); o=mesh(name,V,np.array(F),mat,smooth=False,col=col); u=o.data.uv_layers.new(name='UVMap'); li=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',li); u.data.foreach_set('uv',np.array(U,np.float32)[li].ravel())
    fr=[]; 
    for a,b in(((-.5,-.5),(.5,-.5)),((.5,-.5),(.5,.5)),((.5,.5),(-.5,.5)),((-.5,.5),(-.5,-.5))): fr.append(beam((a[0]*w*1.012,.0 if not curve else .0,a[1]*h*1.03),(b[0]*w*1.012,.0,b[1]*h*1.03),.030,.022))
    fr.append(box((0,.075+curve,0),(w*.98,.05,h*.96))); v,f=join(fr); mesh(name+'f',v@R.T+np.array(c),f,bpy.data.materials.get('gplast') or simple('gplast',(.010,.010,.011),.42,coat=.2),smooth=False,col=col); return o
def cap(p,a,b,ra,rb):
    a=np.array(a);b=np.array(b); d=b-a; t=np.clip(sum((p[i]-a[i])*d[i] for i in range(3))/(d@d),0,1); return np.sqrt(sum((p[i]-a[i]-d[i]*t)**2 for i in range(3)))-(ra+(rb-ra)*t)
def figure(name,J,mat,hood=True,seed=1,h=.012,bulk=1.):
    """a person in a big hoodie, seen from behind. J in metres"""
    from scipy.ndimage import gaussian_filter,map_coordinates
    V=lambda k:np.array(J[k],float); A=np.array([J[k] for k in('hip','chest','neck','head','shL','shR','elL','elR','wrL','wrR')],float); lo=A.min(0)-.26; hi=A.max(0)+.26; r=RNG(seed); fc=V('face'); fc[2]=0; fc/=np.linalg.norm(fc); lat=np.array([fc[1],-fc[0],0])
    def ncap(p,a,b,ra,rb,sq=.0):
        """capsule, flattened front to back"""
        d=b-a; t=np.clip(sum((p[i]-a[i])*d[i] for i in range(3))/(d@d),0,1); q=[p[i]-a[i]-d[i]*t for i in range(3)]; f=q[0]*fc[0]+q[1]*fc[1]; l=q[0]*lat[0]+q[1]*lat[1]; return np.sqrt((f*(1+sq))**2+l**2+q[2]**2)-(ra+(rb-ra)*t)
    def fn(X,Y,Z):
        p=(X,Y,Z); G=lambda s_:(lambda q:q/q.std())(gaussian_filter(r.standard_normal(X.shape).astype(np.float32),s_)); f1=1-np.abs(G((3.2,3.2,1.6)))*1.2; f2=G((5,5,3)); f3=1-np.abs(G((1.7,1.7,2.6)))*1.2; n3=G((.9,.9,.9))
        d=ncap(p,V('hip'),V('chest'),.215*bulk,.205*bulk,.42); d=smin(d,ncap(p,V('shL'),V('shR'),.094*bulk,.094*bulk),.12)
        for s in'LR': d=smin(d,ncap(p,V('neck')-np.array([0,0,.035]),V('sh'+s),.088,.080),.08); d=smin(d,ncap(p,V('sh'+s),V('el'+s),.092*bulk,.078*bulk),.06); d=smin(d,ncap(p,V('el'+s),V('wr'+s),.078*bulk,.060*bulk),.04)
        c=V('head')
        if hood:
            q=[p[i]-c[i] for i in range(3)]; al=q[0]*fc[0]+q[1]*fc[1]; la=q[0]*lat[0]+q[1]*lat[1]; hd=(np.sqrt((la/.122)**2+((al+.015)/.150)**2+((q[2]-.004)/.158)**2)-1)*.125; op=(np.sqrt((la/.090)**2+((q[2]-.0)/.125)**2)-1)*.09; hd=np.maximum(hd,-np.maximum(op,.050-al)); d=smin(d,hd,.045); d=smin(d,ncap(p,c-fc*.075+np.array([0,0,-.13]),V('neck')-fc*.06-np.array([0,0,.02]),.105,.115),.07)
        else: d=smin(d,ncap(p,V('neck'),V('neck')+(c-V('neck'))*.25,.080,.072),.03); d=smin(d,ncap(p,V('neck')-fc*.085-lat*.07+np.array([0,0,-.005]),V('neck')-fc*.085+lat*.07+np.array([0,0,-.005]),.062,.062),.035)     # hood lying in the neck
        cl=np.clip((c[2]-.02-Z)*8,0,1); return d+(f1*-.0075+f2*.0060+f3*-.0035)*(.35+.65*cl)+n3*.0008
    v,f=mc(fn,(lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]),h); return mesh(name,v,f,mat)
def cloth(name,c,sheen=.6):
    m,t=new_mat(name); co=t.n('ShaderNodeTexCoord').outputs['Object']; w=t.noise(co,260.,2,.6); n=t.noise(co,22.,5,.6); kit.finish(t,pbr(t,t.mix(n,tuple(q*.6 for q in c),c),.86,0,sheen=sheen,normal=t.bump(t.m('ADD',t.m('MULTIPLY',w,.35),n),.35,.008))); return m
def prop(name,loc,rz=0.,sc=1.,rot=None,only=None):
    b=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ROOT+f'/dl/ph/{name}/{name}.gltf'); n=[o for o in bpy.data.objects if o not in b]; e=empty('p_'+name,loc); e.rotation_euler=rot or (0,0,rz); e.scale=(sc,)*3
    for o in n:
        if o.parent is None: o.parent=e
    return e
def cable(a,b,sag,r=.006,n=26,seed=0,wob=.02):
    g=RNG(seed); q=np.linspace(0,1,n)[:,None]; P=np.array(a)*(1-q)+np.array(b)*q; P[:,2]-=sag*4*(q*(1-q))[:,0]; w=g.normal(0,1,(4,3)); 
    for k in range(4): P+=w[k]*wob*np.sin((k+1)*np.pi*q)/(k+1)
    return tube(P,r,7)
def noodles(c,R=.085,n=95,seed=3):
    g=RNG(seed); L=[]
    for i in range(n):
        a=g.random()*6.283; rr=R*.80*math.sqrt(g.random()); x,y=math.cos(a)*rr,math.sin(a)*rr; th=g.random()*6.28; P=[]; k=g.uniform(-1,1)*26; z=g.uniform(-.004,.012)*(1-.5*(rr/R)**2)
        for j in range(26):
            th+=k*.0075+g.normal(0,.16); x+=math.cos(th)*.0075; y+=math.sin(th)*.0075; q=math.hypot(x,y)
            if q>R*.86: x*=R*.86/q; y*=R*.86/q; th+=.55
            P.append((c[0]+x,c[1]+y,c[2]+z+.0045*math.sin(j*.7+i)+.006*(1-(q/R)**2)))
        L.append(tube(spline(P,3,False),.0021,7))
    return join(L)
def friend(loc,yaw,pitch=0.,roll=0.):
    with bpy.data.libraries.load(ROOT+'/friend.blend') as (a,b): b.collections=['FRIENDC']
    c=b.collections[0]; bpy.context.scene.collection.children.link(c); r=[o for o in c.objects if o.name.startswith('FRIEND')][0]; r.location=loc; r.rotation_mode='XYZ'; r.rotation_euler=(pitch,roll,yaw); return r
def plain(loc,yaw,pitch=0.,sc=1.):
    m=bpy.data.meshes.get('PLAINM')
    if not m:
        with bpy.data.libraries.load(ROOT+'/friend.blend') as (a,b): b.objects=['PLAIN']
        m=b.objects[0].data; m.name='PLAINM'
    o=bpy.data.objects.new('ph',m); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(pitch,0,yaw); o.scale=(sc,)*3; return o
def room(main,k=6.,front=True):
    """camera side is -y, screens at +y"""
    kit.world(); w=bpy.context.scene.world; b=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; [w.node_tree.links.remove(l) for l in list(b.inputs[0].links)]; b.inputs[0].default_value=(.004,.006,.011,1)
    co=lambda t:t.n('ShaderNodeTexCoord').outputs['Object']; T=ROOT+'/dl/tex/'
    def texm(name,tex,sc,tint,wet=0.,rough=1.):
        m,t=new_mat(name); p=t.v('SCALE',co(t),sc=sc); d=t.img(T+tex+'/Diffuse.jpg',p,proj='BOX'); r=t.sep(t.img(T+tex+'/Rough.jpg',p,'Non-Color',proj='BOX'))[0]; h=t.sep(t.img(T+tex+'/Displacement.jpg',p,'Non-Color',proj='BOX'))[0]; n=t.noise(co(t),1.3,5,.6); g=t.sstep(.38,.72,n); kit.finish(t,pbr(t,t.mix(t.m('MULTIPLY',g,.7),t.mix(1.,d,tint,'MULTIPLY'),(.006,.006,.007)),t.m('MULTIPLY',r,t.m('SUBTRACT',rough,t.m('MULTIPLY',g,wet))),0,normal=t.bump(h,.7,.03))); return m
    wall=texm('gwall','concrete_wall_008',.55,(.34,.36,.40)); fl=texm('gfloor','concrete_floor_worn_001',.5,(.30,.30,.32),.62,.75); cor=texm('gcor','corrugated_iron_02',.6,(.28,.30,.34),.2,.8)
    for n,c,s,m in(('back',(0,1.62,1.5),(6,.2,3.4),wall),('left',(-2.75,-1.,1.5),(.2,7,3.4),cor),('right',(2.75,-1.,1.5),(.2,7,3.4),wall),('floor',(0,-1.,-.05),(6,7,.1),fl),('ceil',(0,-1.,3.05),(6,7,.1),wall)): mesh(n,*box(c,s),m,smooth=False)
    st=simple('gsteel',(.05,.052,.058),.38,.8); rub=simple('gcab',(.010,.010,.011),.45); cr=simple('gcabr',(.16,.012,.008),.42); cb=simple('gcabb',(.012,.030,.075),.42); cy=simple('gcaby',(.20,.115,.012),.45); wood=simple('gdesk',(.028,.020,.016),.5,coat=.15)
    mesh('desk',*join([box((0,.62,.745),(3.6,.95,.045)),box((-1.72,.62,.36),(.05,.9,.74)),box((1.72,.62,.36),(.05,.9,.74)),box((0,1.05,.42),(3.5,.03,.6))]),wood,smooth=False)
    sm=scrmat('MAIN',main,k,cam=.105); panel('main',(0,.84,1.50),1.98,.825,0,math.radians(-2),sm,curve=.06); mesh('stand',*join([box((0,.90,.92),(.10,.05,.34)),box((0,.88,.775),(.40,.26,.02))]),st,smooth=False)
    P=ROOT+'/mon/'; 
    for i,(c,w_,h_,yaw,ti,kd) in enumerate([((-1.36,.60,1.36),.42,.70,.52,-.02,4),((-1.50,.18,1.02),.36,.28,.85,-.2,1),((1.42,.60,1.30),.52,.36,-.50,-.05,2),((1.44,.66,1.72),.52,.36,-.50,.12,8),((-.50,.98,2.18),.62,.36,.10,.22,3),((.36,.98,2.20),.62,.36,-.06,.22,5),((1.56,.10,1.02),.30,.40,-.95,-.1,7)]): panel(f'sc{i}',c,w_,h_,yaw,ti,scrmat(f'SC{i}',side(P+f'side{kd}.exr',kd),k*.55,cam=.40))
    # keyboards, junk
    kb=[]; 
    for i in range(15):
        for j in range(5): kb.append(box((-.17+i*.0235,.30+j*.0235,.786),(.0195,.0195,.010)))
    mesh('kb',*join(kb+[box((-.005,.348,.775),(.38,.135,.014))]),bpy.data.materials['gplast'],smooth=False)
    prop('classic_laptop',(-.80,.42,.768),.45,.8); prop('retro_multimeter',(.52,.36,.768),-.4); prop('russian_food_cans_01',(.72,.40,.768),.2,1.6); prop('spray_paint_bottles',(-.42,.55,.768),.1); prop('circuit_board',(.95,.36,.772),.6,.7); prop('metal_toolbox',(1.45,.45,.768),-.3); prop('worn_metal_rack',(-2.30,.75,0),0,1.1); prop('worn_metal_rack',(2.32,.55,0),0.2,1.1); prop('Television_01',(-2.30,.62,1.12),.55,.8); prop('television_02',(-2.35,.66,.60),.35,.9); prop('boombox',(2.28,.45,1.22),-.5,.7); prop('metal_tool_chest',(2.25,-.55,0),-1.3); prop('tool_cart',(-2.2,-.75,0),1.2); prop('old_tyre',(2.45,-1.35,.32),1.2); prop('korean_fire_extinguisher_01',(-2.45,-1.6,.0),1.); prop('plastic_crate_02',(2.2,.45,.62),.2); prop('modular_airduct_circular_01',(.6,.4,2.60),0,.55); prop('modular_industrial_pipes_01',(-1.9,1.45,2.0),0,.9); prop('mounted_fluorescent_lights',(-.2,-.9,2.99),1.57,1.)
    # cables. a lot
    g=RNG(8); L=[[],[],[],[]]
    for i in range(46): x=g.uniform(-1.6,1.6); L[g.choice(4,p=[.70,.12,.10,.08])].append(cable((x,g.uniform(.95,1.15),g.uniform(.8,1.9)),(x+g.normal(0,.5),g.uniform(.9,1.4),2.95),g.uniform(-.05,.12),g.uniform(.0035,.009),seed=i,wob=.06))
    for i in range(26): a=(g.uniform(-2.4,2.4),g.uniform(-.8,1.),g.uniform(2.75,2.95)); L[g.choice(4,p=[.74,.12,.08,.06])].append(cable(a,(a[0]+g.uniform(-2.2,2.2),a[1]+g.uniform(-1.4,.4),g.uniform(2.75,2.95)),g.uniform(.12,.55),g.uniform(.004,.011),seed=50+i,wob=.05))
    for i in range(34): x=g.uniform(-1.6,1.6); L[g.choice(4,p=[.72,.14,.08,.06])].append(cable((x,.95,.72),(g.uniform(-2.2,2.2),g.uniform(-2.2,.2),.012),g.uniform(-.02,.10),g.uniform(.004,.010),seed=90+i,wob=.16))
    for q,m in zip(L,(rub,cr,cb,cy)): mesh('cab',*join(q),m)
    # little machines with status lamps
    B=[];LE=[[],[],[]]
    for i in range(9): z=.30+i*.205; B.append(box((2.33,.52,z),(.62,.45,.16)) if i<4 else box((-2.32,.75,z*.98),(.6,.4,.13)));  [LE[g.integers(3)].append(box(((2.33 if i<4 else -2.32)-.25+j*.05,.52-.23 if i<4 else .75-.205,z+.03),(.010,.004,.010))) for j in range(9)]
    mesh('mach',*join(B),st,smooth=False)
    for q,c in zip(LE,((1.,.05,.02),(.1,.9,.6),(1.,.42,.06))):
        if q: mesh('led',*join(q),emis('gl%d'%(c[0]*10+c[1]*7),c,26.,fog=False),smooth=False)
