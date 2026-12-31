import bpy,bmesh,math,numpy as np,os,random,time
from mathutils import Vector,Matrix,Euler
from skimage import measure
ROOT='/tmp/claude-0/s/470096366369/scratchpad'
# ---------------------------------------------------------------- sdf helpers
def sdpoly(P,X,Z):
    P=np.asarray(P,float); d=np.full(X.shape,1e9); s=np.ones(X.shape)
    n=len(P)
    for i in range(n):
        a=P[i]; b=P[i-1]; ex,ez=b-a; wx=X-a[0]; wz=Z-a[1]
        t=np.clip((wx*ex+wz*ez)/(ex*ex+ez*ez+1e-12),0,1)
        d=np.minimum(d,(wx-ex*t)**2+(wz-ez*t)**2)
        c1=Z>=a[1]; c2=Z<b[1]; c3=ex*wz>ez*wx
        s=np.where((c1&c2&c3)|(~c1&~c2&~c3),-s,s)
    return s*np.sqrt(d)
def spline(P,n=8,closed=True,sharp=()):
    """catmull-rom; indices in sharp stay as corners"""
    P=np.asarray(P,float); N=len(P); out=[]
    rng=range(N if closed else N-1)
    for i in rng:
        p0=P[(i-1)%N] if closed or i>0 else P[i]; p1=P[i]; p2=P[(i+1)%N]
        p3=P[(i+2)%N] if closed or i+2<N else p2
        m1=(p2-p0)/2 if i not in sharp else (p2-p1)*.6
        m2=(p3-p1)/2 if ((i+1)%N) not in sharp else (p2-p1)*.6
        for k in range(n):
            t=k/n; out.append((2*t**3-3*t**2+1)*p1+(t**3-2*t**2+t)*m1+(-2*t**3+3*t**2)*p2+(t**3-t**2)*m2)
    if not closed: out.append(P[-1])
    return np.array(out)
def rint(a,b,r):  # rounded intersection
    return np.minimum(np.maximum(a+r,b+r),0)+np.hypot(np.maximum(a+r,0),np.maximum(b+r,0))-r
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def grid(b,h):
    ax=[np.arange(b[2*i],b[2*i+1]+h,h,dtype=np.float32) for i in range(3)]
    return np.meshgrid(*ax,indexing='ij')
def mc(fn,b,h=.004,smooth=1):
    X,Y,Z=grid(b,h); d=fn(X,Y,Z).astype(np.float32)
    d[0]=d[-1]=1;d[:,0]=d[:,-1]=1;d[:,:,0]=d[:,:,-1]=1
    v,f,_,_=measure.marching_cubes(d,0,spacing=(h,h,h)); v+=np.array([b[0],b[2],b[4]])
    return v,f[:,::-1]
def mesh(name,v,f,mat=None,smooth=True,col=None,mirror=False):
    v=np.asarray(v,np.float32)
    me=bpy.data.meshes.new(name)
    if isinstance(f,np.ndarray):
        k=f.shape[1]
        if mirror:
            v2=v*np.array([1,-1,1],np.float32); f=np.vstack([f,f[:,::-1]+len(v)]); v=np.vstack([v,v2])
        me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel())
        me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel())
        me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32))
        me.update(calc_edges=True)
    else:
        if mirror:
            n=len(v); v=np.vstack([v,v*np.array([1,-1,1])]); f=list(f)+[tuple(i+n for i in q[::-1]) for q in f]
        me.from_pydata([tuple(p) for p in v],[],[tuple(int(i) for i in q) for q in f])
    me.validate()
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    o=bpy.data.objects.new(name,me); (col or bpy.context.scene.collection).objects.link(o)
    if mat: me.materials.append(mat)
    return o
def tube(path,r,n=10,closed=False,cap=True):
    P=np.asarray(path,float); N=len(P); R=np.broadcast_to(r,(N,)) if np.ndim(r)<2 else r
    T=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0)
    T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    u=np.cross(T[0],[0,0,1.]); 
    if np.linalg.norm(u)<1e-3: u=np.cross(T[0],[0,1.,0])
    u/=np.linalg.norm(u); vs=[]
    for i in range(N):
        u=u-T[i]*np.dot(u,T[i]); u/=np.linalg.norm(u)+1e-9; w=np.cross(T[i],u)
        a=np.arange(n)*2*np.pi/n; vs.append(P[i]+R[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    V=np.vstack(vs); F=[]
    for i in range(N if closed else N-1):
        j=(i+1)%N
        for k in range(n): F.append((i*n+k,i*n+(k+1)%n,j*n+(k+1)%n,j*n+k))
    if cap and not closed: F+= [tuple(range(n))[::-1],tuple((N-1)*n+k for k in range(n))]
    return V,F
def lathe(prof,n=96,axis='y'):
    """prof: (radius,offset) closed or open list; revolve about y axis"""
    prof=np.asarray(prof,float); m=len(prof); V=[];F=[]
    for i in range(n):
        a=2*np.pi*i/n
        for r,o in prof: V.append((r*math.cos(a),o,r*math.sin(a)))
    for i in range(n):
        j=(i+1)%n
        for k in range(m-1): F.append((i*m+k,i*m+k+1,j*m+k+1,j*m+k))
    return np.array(V),F
def box(c,s,rot=None,bev=0):
    v=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])*np.array(s)
    if rot is not None: v=v@np.array(Euler(rot).to_matrix()).T
    return v+np.array(c),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def join(parts):
    V=[];F=[];n=0
    for v,f in parts:
        V.append(np.asarray(v,float)); F+=[tuple(int(i)+n for i in q) for q in f]; n+=len(v)
    return np.vstack(V),F
def beam(a,b,w,h=None,up=(0,0,1)):
    a=np.array(a,float);b=np.array(b,float);h=h or w; t=b-a;L=np.linalg.norm(t);t/=L
    s=np.cross(t,up); 
    if np.linalg.norm(s)<1e-3: s=np.cross(t,(0,1,0))
    s/=np.linalg.norm(s);u=np.cross(s,t);V=[]
    for e in(a,b):
        for i,j in((-1,-1),(1,-1),(1,1),(-1,1)): V.append(e+s*i*w/2+u*j*h/2)
    return np.array(V),[(0,1,2,3)[::-1],(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def beams(L,w,h=None): return join([beam(a,b,w,h) for a,b in L])
def bevel(o,w=.003,seg=2,ang=40):
    m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(ang); m.harden_normals=False; return o
def empty(name,loc=(0,0,0),col=None):
    o=bpy.data.objects.new(name,None); o.location=loc; (col or bpy.context.scene.collection).objects.link(o); return o
def parent(c,p): c.parent=p; return c
# ---------------------------------------------------------------- node helpers
class NT:
    def __init__(s,nt): s.nt=nt; s.L=nt.links.new; s.N=nt.nodes
    def n(s,t,**k):
        x=s.N.new(t)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def put(s,i,v):
        if isinstance(v,bpy.types.NodeSocket): s.L(v,i)
        elif v is not None:
            if i.type=='RGBA': v=(*v,1) if hasattr(v,'__len__') and len(v)==3 else ((v,v,v,1) if not hasattr(v,'__len__') else v)
            i.default_value=v
    def m(s,op,a,b=None,c=None,clamp=False):
        x=s.n('ShaderNodeMath',operation=op); x.use_clamp=clamp
        for i,v in enumerate((a,b,c)):
            if v is not None: s.put(x.inputs[i],v)
        return x.outputs[0]
    def v(s,op,a,b=None,sc=None):
        x=s.n('ShaderNodeVectorMath',operation=op); s.put(x.inputs[0],a)
        if b is not None: s.put(x.inputs[1],b)
        if sc is not None: s.put(x.inputs['Scale'],sc)
        return x.outputs['Value'] if op in('LENGTH','DOT_PRODUCT','DISTANCE') else x.outputs[0]
    def sep(s,a): x=s.n('ShaderNodeSeparateXYZ'); s.put(x.inputs[0],a); return x.outputs
    def comb(s,a=0,b=0,c=0):
        x=s.n('ShaderNodeCombineXYZ')
        for i,v in enumerate((a,b,c)): s.put(x.inputs[i],v)
        return x.outputs[0]
    def mix(s,f,a,b,blend='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=blend); s.put(x.inputs[0],f); s.put(x.inputs[6],a); s.put(x.inputs[7],b); return x.outputs[2]
    def noise(s,vec,scale=1,detail=3,rough=.5,dim='3D',w=None,dist=0):
        x=s.n('ShaderNodeTexNoise',noise_dimensions=dim); s.put(x.inputs['Vector'],vec); s.put(x.inputs['Scale'],scale); s.put(x.inputs['Detail'],detail); s.put(x.inputs['Roughness'],rough); s.put(x.inputs['Distortion'],dist)
        if w is not None: s.put(x.inputs['W'],w)
        return x.outputs[0]
    def white(s,vec,w=None):
        x=s.n('ShaderNodeTexWhiteNoise',noise_dimensions='4D' if w is not None else '3D'); s.put(x.inputs['Vector'],vec)
        if w is not None: s.put(x.inputs['W'],w)
        return x.outputs
    def ramp(s,f,stops,interp='LINEAR'):
        x=s.n('ShaderNodeValToRGB'); s.put(x.inputs[0],f); r=x.color_ramp; r.interpolation=interp
        while len(r.elements)<len(stops): r.elements.new(.5)
        for e,(p,c) in zip(r.elements,stops): e.position=p; e.color=(*c,1) if hasattr(c,'__len__') else (c,c,c,1)
        return x.outputs[0]
    def sstep(s,a,b,x):
        k=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.put(k.inputs[0],x); s.put(k.inputs[1],a); s.put(k.inputs[2],b); return k.outputs[0]
    def bump(s,h,strength=.3,dist=.01,normal=None):
        x=s.n('ShaderNodeBump'); s.put(x.inputs['Strength'],strength); s.put(x.inputs['Distance'],dist); s.put(x.inputs['Height'],h)
        if normal is not None: s.put(x.inputs['Normal'],normal)
        return x.outputs[0]
    def img(s,path,vec,cs='sRGB',proj='FLAT',interp='Linear',ext='REPEAT'):
        x=s.n('ShaderNodeTexImage',interpolation=interp,projection=proj,extension=ext); x.image=bpy.data.images.load(path,check_existing=True) if isinstance(path,str) else path
        x.image.colorspace_settings.name=cs
        if proj=='BOX': x.projection_blend=.2
        s.put(x.inputs[0],vec); return x.outputs[0]
FOG=dict(rho=.0021,H=48.,base=.00030,z0=-30.)
SIMPLEFOG=[False]
def fog_simple():
    """cheap fog for near stages (the far city is the baked panorama)"""
    g=bpy.data.node_groups.new('FOG','ShaderNodeTree'); g.interface.new_socket('Shader',in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket('Shader',in_out='OUTPUT',socket_type='NodeSocketShader')
    t=NT(g); i=t.n('NodeGroupInput'); o=t.n('NodeGroupOutput'); cam=t.n('ShaderNodeCameraData'); lp=t.n('ShaderNodeLightPath')
    def val(name,v): x=t.n('ShaderNodeValue'); x.name=x.label=name; x.outputs[0].default_value=v; return x.outputs[0]
    for k,v in dict(rho=FOG['rho'],H=FOG['H'],base=FOG['base'],z0=-30.,zcam=1.,glowrad=1.).items(): val(k,v)
    gc=t.n('ShaderNodeRGB'); gc.name='glowcol'; gp=t.n('ShaderNodeCombineXYZ'); gp.name='glowpos'
    k=val('k',.00115); amt=val('amount',1.); st=val('fogstr',1.); c=t.n('ShaderNodeRGB'); c.name='simplecol'; c.outputs[0].default_value=(.030,.042,.075,1)
    fac=t.m('SUBTRACT',1.,t.m('EXPONENT',t.m('MULTIPLY',t.m('MULTIPLY',cam.outputs['View Distance'],k),t.m('MULTIPLY',amt,-1.)))); fac=t.m('MULTIPLY',fac,lp.outputs['Is Camera Ray'])
    e=t.n('ShaderNodeEmission'); t.L(c.outputs[0],e.inputs[0]); t.L(st,e.inputs[1]); mx=t.n('ShaderNodeMixShader'); t.L(fac,mx.inputs[0]); t.L(i.outputs[0],mx.inputs[1]); t.L(e.outputs[0],mx.inputs[2]); t.L(mx.outputs[0],o.inputs[0]); return g
def fog_group():
    if SIMPLEFOG[0] and not bpy.data.node_groups.get('FOG'): return fog_simple()
    """fog in the shader: every surface fades into blue-violet air. no volume noise."""
    g=bpy.data.node_groups.get('FOG')
    if g: return g
    g=bpy.data.node_groups.new('FOG','ShaderNodeTree')
    g.interface.new_socket('Shader',in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket('Shader',in_out='OUTPUT',socket_type='NodeSocketShader')
    t=NT(g); i=t.n('NodeGroupInput'); o=t.n('NodeGroupOutput')
    geo=t.n('ShaderNodeNewGeometry'); cam=t.n('ShaderNodeCameraData'); lp=t.n('ShaderNodeLightPath')
    P=geo.outputs['Position']; z=t.sep(P)[2]
    def val(name,v): x=t.n('ShaderNodeValue'); x.name=x.label=name; x.outputs[0].default_value=v; return x.outputs[0]
    rho=val('rho',FOG['rho']);H=val('H',FOG['H']);base=val('base',FOG['base']);z0=val('z0',FOG['z0']);zc=val('zcam',5.);amt=val('amount',1.)
    d=t.m('ADD',t.m('MULTIPLY',cam.outputs['View Distance'],lp.outputs['Is Camera Ray']),t.m('MULTIPLY',lp.outputs['Ray Length'],t.m('SUBTRACT',1.,lp.outputs['Is Camera Ray'])))
    d=t.m('MAXIMUM',cam.outputs['View Distance'],lp.outputs['Ray Length'])
    ea=t.m('EXPONENT',t.m('MULTIPLY',t.m('DIVIDE',t.m('SUBTRACT',zc,z0),H),-1.)); 
    zz=t.m('MAXIMUM',z,z0); eb=t.m('EXPONENT',t.m('MULTIPLY',t.m('DIVIDE',t.m('SUBTRACT',zz,z0),H),-1.))
    dz=t.m('DIVIDE',t.m('SUBTRACT',zz,zc),H)
    sg=t.m('MULTIPLY',t.m('MAXIMUM',t.m('ABSOLUTE',dz),.02),t.m('SUBTRACT',t.m('MULTIPLY',t.m('GREATER_THAN',dz,0.),2.),1.))
    integ=t.m('DIVIDE',t.m('SUBTRACT',ea,eb),sg); integ=t.m('ABSOLUTE',integ)
    ns=t.noise(P,.0045,1,.5); ns2=t.m('MULTIPLY',t.sstep(.25,.75,ns),1.7); ns2=t.m('ADD',ns2,.15)
    tau=t.m('MULTIPLY',d,t.m('ADD',t.m('MULTIPLY',t.m('MULTIPLY',rho,integ),ns2),base))
    tau=t.m('MULTIPLY',tau,amt)
    fac=t.m('SUBTRACT',1.,t.m('EXPONENT',t.m('MULTIPLY',tau,-1.)))
    inc=t.v('SCALE',geo.outputs['Incoming'],sc=-1.)
    sk=t.n('ShaderNodeGroup'); sk.node_tree=sky_group(); t.put(sk.inputs[0],inc)
    # fog lower = brighter & bluer, picks up sign colours in low frequency patches
    cn=t.noise(P,.0021,0,.5); 
    c1=t.mix(t.sstep(.38,.62,cn),(.021,.040,.078),(.044,.033,.062))
    cc=t.mix(t.sstep(300.,1400.,d),c1,sk.outputs[0])
    gc=t.n('ShaderNodeRGB'); gc.name='glowcol'; gc.outputs[0].default_value=(0,0,0,1)
    gp=t.n('ShaderNodeCombineXYZ'); gp.name='glowpos'; gr=val('glowrad',300.)
    dd=t.v('DISTANCE',P,gp.outputs[0]); gf=t.m('EXPONENT',t.m('MULTIPLY',t.m('DIVIDE',dd,gr),-1.))
    cc=t.mix(gf,cc,gc.outputs[0],'ADD')
    e=t.n('ShaderNodeEmission'); t.put(e.inputs[0],cc); st=val('fogstr',1.); t.put(e.inputs[1],st)
    mx=t.n('ShaderNodeMixShader'); t.put(mx.inputs[0],fac); t.L(i.outputs[0],mx.inputs[1]); t.L(e.outputs[0],mx.inputs[2]); t.L(mx.outputs[0],o.inputs[0])
    return g
def sky_group():
    g=bpy.data.node_groups.get('SKY')
    if g: return g
    g=bpy.data.node_groups.new('SKY','ShaderNodeTree')
    g.interface.new_socket('Dir',in_out='INPUT',socket_type='NodeSocketVector'); g.interface.new_socket('Color',in_out='OUTPUT',socket_type='NodeSocketColor')
    t=NT(g); i=t.n('NodeGroupInput'); o=t.n('NodeGroupOutput')
    D=t.v('NORMALIZE',i.outputs[0]); x,y,z=t.sep(D)
    el=t.m('MAXIMUM',z,0.)
    q=t.v('SCALE',t.comb(x,y,t.m('MULTIPLY',el,1.0)),sc=1.0)
    p=t.comb(t.m('DIVIDE',x,t.m('ADD',el,.22)),t.m('DIVIDE',y,t.m('ADD',el,.22)),el)
    c=t.noise(p,1.15,4,.58,dist=.4); c2=t.noise(p,.5,1,.5)
    base=t.ramp(el,[(0,(.030,.040,.070)),(.12,(.022,.031,.058)),(.4,(.012,.018,.036)),(1,(.006,.009,.020))])
    lit=t.mix(t.sstep(.45,.62,c2),(.024,.036,.070),(.046,.034,.052))
    cl=t.sstep(.42,.72,c); col=t.mix(t.m('MULTIPLY',cl,t.m('SUBTRACT',.85,t.m('MULTIPLY',el,.45))),base,lit)
    v=t.n('ShaderNodeValue'); v.name='skygain'; v.outputs[0].default_value=1.
    col=t.mix(1.,col,t.comb(v.outputs[0],v.outputs[0],v.outputs[0]),'MULTIPLY')
    t.L(col,o.inputs[0]); return g
def world():
    w=bpy.data.worlds.new('W'); bpy.context.scene.world=w; t=NT(w.node_tree)
    b=[n for n in t.N if n.type=='BACKGROUND'][0]; geo=t.n('ShaderNodeTexCoord')
    sk=t.n('ShaderNodeGroup'); sk.node_tree=sky_group(); t.L(geo.outputs['Generated'],sk.inputs[0]); t.L(sk.outputs[0],b.inputs[0]); return w
def setfog(**k):
    g=fog_group()
    for a,v in k.items():
        if a=='glowpos':
            for i in range(3): g.nodes['glowpos'].inputs[i].default_value=v[i]
        elif a=='glowcol': g.nodes['glowcol'].outputs[0].default_value=(*v,1)
        elif a=='sky' and SIMPLEFOG[0]: pass
        elif a=='sky': sky_group().nodes['skygain'].outputs[0].default_value=v
        else: g.nodes[a].outputs[0].default_value=v
def finish(t,sh,fog=True,fg=0):
    out=[n for n in t.N if n.type=='OUTPUT_MATERIAL']; out=out[0] if out else t.n('ShaderNodeOutputMaterial')
    if fog:
        g=t.n('ShaderNodeGroup'); g.node_tree=fog_group(); t.L(sh,g.inputs[0]); sh=g.outputs[0]
    t.L(sh,out.inputs[0])
    a=t.n('ShaderNodeOutputAOV'); a.aov_name='fg'; a.inputs['Value'].default_value=fg
    a.inputs['Color'].default_value=(fg,fg,fg,1)
def new_mat(name):
    m=bpy.data.materials.new(name); m.node_tree.nodes.clear(); return m,NT(m.node_tree)
def pbr(t,col=(.02,.02,.02),rough=.4,metal=0.,coat=0.,crough=.05,normal=None,spec=.5,emit=None,estr=0.,sheen=0.,sss=0,trans=0,ior=1.5,cnormal=None,aniso=0,alpha=None):
    b=t.n('ShaderNodeBsdfPrincipled'); I=b.inputs
    t.put(I['Base Color'],col);t.put(I['Roughness'],rough);t.put(I['Metallic'],metal);t.put(I['Coat Weight'],coat);t.put(I['Coat Roughness'],crough)
    t.put(I['Specular IOR Level'],spec);t.put(I['IOR'],ior);t.put(I['Transmission Weight'],trans);t.put(I['Anisotropic'],aniso);t.put(I['Sheen Weight'],sheen)
    if normal is not None: t.put(I['Normal'],normal)
    if cnormal is not None: t.put(I['Coat Normal'],cnormal)
    if alpha is not None: t.put(I['Alpha'],alpha)
    if emit is not None: t.put(I['Emission Color'],emit); t.put(I['Emission Strength'],estr)
    if sss: t.put(I['Subsurface Weight'],sss); I['Subsurface Radius'].default_value=(1,.3,.15); I['Subsurface Scale'].default_value=.006
    return b.outputs[0]
def simple(name,col,rough=.4,metal=0.,fog=True,fg=0,**k):
    m,t=new_mat(name); finish(t,pbr(t,col,rough,metal,**k),fog,fg); return m
def emis(name,col,s,fog=True,fg=0,sample=False,camonly=False):
    m,t=new_mat(name); e=t.n('ShaderNodeEmission'); t.put(e.inputs[0],col); t.put(e.inputs[1],s); finish(t,e.outputs[0],fog,fg)
    m.cycles.emission_sampling='AUTO' if sample else 'NONE'; return m
def reset(w=1280,h=536,spp=24,fps=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.fps=fps; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.adaptive_min_samples=4
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'
    c.max_bounces=4; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=4; c.transparent_max_bounces=8; c.sample_clamp_indirect=3; c.sample_clamp_direct=0; c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=.6
    c.use_light_tree=True; s.render.use_persistent_data=True; s.render.film_transparent=False
    s.view_settings.view_transform='Standard'; s.render.threads_mode='AUTO'
    vl=s.view_layers[0]; a=vl.aovs.add(); a.name='fg'; a.type='VALUE'
    world(); return s
def light(kind,loc,col,power,size=1.,rot=None,target=None,size_y=None,spot=None,name='L',par=None,spread=None):
    d=bpy.data.lights.new(name,kind); d.color=col; d.energy=power; o=bpy.data.objects.new(name,d); bpy.context.scene.collection.objects.link(o); o.location=loc
    if kind=='AREA':
        d.size=size
        if size_y: d.shape='RECTANGLE'; d.size_y=size_y
        if spread: d.spread=spread
    else: d.shadow_soft_size=size
    if kind=='SPOT': d.spot_size=spot or 1.; d.spot_blend=.6
    if target is not None: o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    elif rot: o.rotation_euler=rot
    if par: o.parent=par
    return o
def camera(loc,target,lens=35,f=None,focus=None,roll=0,sensor=36.,ratio=1.6,name='CAM'):
    d=bpy.data.cameras.new(name); o=bpy.data.objects.new(name,d); bpy.context.scene.collection.objects.link(o); d.lens=lens; d.sensor_width=sensor; d.clip_end=20000; d.clip_start=.01
    aim(o,loc,target,roll); bpy.context.scene.camera=o
    if f: d.dof.use_dof=True; d.dof.aperture_fstop=f; d.dof.focus_distance=focus or (Vector(target)-Vector(loc)).length; d.dof.aperture_ratio=ratio
    return o
def aim(o,loc,target,roll=0):
    o.rotation_mode='QUATERNION'; o.location=loc; q=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_quaternion=q@Euler((0,0,roll)).to_quaternion()
def render(path,exr=False):
    s=bpy.context.scene; s.render.image_settings.media_type='IMAGE' if hasattr(s.render.image_settings,'media_type') else None
    s.render.image_settings.file_format='PNG'; s.render.filepath=path; bpy.ops.render.render(write_still=True)
