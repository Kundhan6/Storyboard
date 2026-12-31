from city import *
def full_city(dragon_glow=0.,maxl=30,near=(300,0),n=1.):
    M=mats(); c=City(M); rg=np.random.default_rng(3); voss(c,rg); skyline(c,n=n); c.build(); lights(c,maxl,near)
    if dragon_glow:
        for z,a in((160,-1),(360,1),(560,-1),(760,1)): l=light('POINT',(VT[0]-VW*.95,VT[1]+a*VW*.55,z),(1,.045,.02),dragon_glow,30.); l.visible_glossy=False
    np.save(ROOT+'/beacons.npy',np.array(c.beacons)); return M,c
def bridge(M,ang=0.,full=True):
    R={}; 
    for sg in(-1,1):
        P,lamps=truss_leaf(75.); e=empty(f'hinge{sg}',(sg*75,0,0)); e.rotation_euler=(0,-math.radians(ang),0 if sg<0 else math.pi)
        o=mesh('leaf',*join(P),M['struct'],smooth=False); r=roadmesh('lr',0,75,M); r.location.z=.012; l=mesh('lamps',*join([box(q,(.5,.35,.12)) for q in lamps]),M['lamp'],smooth=False)
        for q in(o,r,l): q.parent=e
        R[sg]=e; R['lamps%d'%sg]=np.array(lamps)
    P=[]
    for sg in(-1,1):
        for x in(-82,82): P+=pylon(x,sg)
    P+= [box((sx*76.5,0,-.2),(2.6,26.6,.35)) for sx in(-1,1)]
    mesh('pyl',*join(P),M['struct'],smooth=False)
    if full:
        roadmesh('r0',-1500,-75.2,M); roadmesh('r1',75.2,1000,M); mesh('rails',*join(rails(-1500,-75.5)+rails(75.5,1000)+[box((-787,0,-1.2),(1425,27,2.2)),box((537,0,-1.2),(925,27,2.2))]+[box((x,sy*7,-16),(4,3,30)) for x in list(range(-1480,-90,60))+list(range(120,1000,60)) for sy in(-1,1)]),M['struct'],smooth=False)
        # tall motorway lamps with cold heads
        L=[];H=[]
        for x in list(range(-1480,-110,42))+list(range(118,1000,42)):
            for sg in(-1,1): L+= [beam((x,sg*13.9,0),(x,sg*13.9,9.2),.20),beam((x,sg*13.9,9.2),(x,sg*11.,9.8),.14)]; H.append(box((x,sg*11.4,9.66),(.42,1.5,.10)))
        mesh('poles',*join(L),M['struct'],smooth=False); mesh('heads',*join(H),M['lamp'],smooth=False)
    return R
def pano_world(gain=1.,rot=0.):
    s=bpy.context.scene; w=bpy.data.worlds.new('P'); s.world=w; t=NT(w.node_tree); b=[n for n in t.N if n.type=='BACKGROUND'][0]; co=t.n('ShaderNodeTexCoord').outputs['Generated']
    if rot: mp=t.n('ShaderNodeMapping'); mp.name='rot'; mp.inputs['Rotation'].default_value=(0,0,rot); t.L(co,mp.inputs[0]); co=mp.outputs[0]
    e=t.n('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(ROOT+'/bake/pano.exr'); e.image.colorspace_settings.name='Linear Rec.709'; t.L(co,e.inputs[0]); t.L(e.outputs[0],b.inputs[0]); b.inputs[1].default_value=gain; w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=1024; return w
