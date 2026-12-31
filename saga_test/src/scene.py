"""shared stage: hero bike + rider, motorway, bridge, chase cars. everything is a function of the frame"""
from world import *
import rider as RD, car as CR
from post import Cam,lookat
def refog():
    live=fog_group()
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith('FOG') and n.node_tree!=live: n.node_tree=live
class Stage:
    def __init__(s,w=1280,h=536,spp=20): s.s=reset(w,h,spp); s.anims=[]; s.upd=[]; s.lampstrip=[]
    # ---- hero
    def hero(s,hair=True,rider=True):
        cols=['BIKE','RIDER'] if rider else ['BIKE']
        with bpy.data.libraries.load(ROOT+'/ride0.blend') as (a,b): b.collections=cols
        for c in b.collections: s.s.collection.children.link(c)
        refog()
        s.root=[o for o in bpy.data.objects if o.name.startswith('BIKE') and o.type=='EMPTY'][0]; s.steer=bpy.data.objects['STEER']; s.rw=bpy.data.objects['RW']; s.fw=bpy.data.objects['FW']
        if rider:
            for o in b.collections[1].objects: o.parent=s.root
        fix_dash(); s.hairo=bpy.data.objects.get('HAIR'); z=np.load(ROOT+'/hair.npz'); s.hz=(z['r'],z['nn'],z['rnd']); p=np.load(ROOT+'/rider_pose.npz'); s.htree=RD.head_tree(p['P'],p['V'],z['F']) if rider else None; return s
    def hair(s,t,**k):
        P=RD.hair_shape(*s.hz,t=t,tree=s.htree,**k); s.hairo.data.position_data.foreach_set('vector',P.astype(np.float32).ravel()); s.hairo.data.update_tag()
    def anim(s,o,fn,f0,f1):
        """fn(f)->(loc, quaternion or euler or 3x3)"""
        o.rotation_mode='QUATERNION'; pq=None
        for f in range(f0-2,f1+3):
            l,r=fn(f); q=r if isinstance(r,type(o.rotation_quaternion)) else (Euler(r).to_quaternion() if len(r)==3 and not hasattr(r[0],'__len__') else Matrix([list(x) for x in r]).to_quaternion())
            if pq is not None and pq.dot(q)<0: q=-q
            pq=q; o.location=l; o.rotation_quaternion=q; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
        s.lin(o)
    def spin(s,o,fn,f0,f1,axis=1):
        o.rotation_mode='XYZ'
        for f in range(f0-2,f1+3): o.rotation_euler[axis]=fn(f); o.keyframe_insert('rotation_euler',index=axis,frame=f)
        s.lin(o)
    @staticmethod
    def lin(o):
        ad=o.animation_data
        if not ad or not ad.action: return
        A=ad.action; cs=[]
        try: cs=list(A.fcurves)
        except Exception:
            for l in A.layers:
                for st in l.strips:
                    for cb in st.channelbags: cs+=list(cb.fcurves)
        for c in cs:
            for k in c.keyframe_points: k.interpolation='LINEAR'
    def cam(s,fn,f0,f1,f=None,sensor=36.,ratio=1.6):
        """fn(f)->dict(loc,tar,lens,roll,focus)"""
        s.cfn=fn; s.fstop=f; s.ratio=ratio; d=bpy.data.cameras.new('CAM'); o=bpy.data.objects.new('CAM',d); s.s.collection.objects.link(o); s.s.camera=o; d.sensor_width=sensor; d.clip_start=.01; d.clip_end=30000; s.co=o
        if f: d.dof.use_dof=True; d.dof.aperture_fstop=f; d.dof.aperture_ratio=ratio
        o.rotation_mode='QUATERNION'; pq=None
        for q in range(f0-2,f1+3):
            k=fn(q); R=lookat(k['loc'],k['tar'],k.get('roll',0)); qq=Matrix(R.tolist()).to_quaternion()
            if pq is not None and pq.dot(qq)<0: qq=-qq
            pq=qq; o.location=k['loc']; o.rotation_quaternion=qq; d.lens=k['lens']; o.keyframe_insert('location',frame=q); o.keyframe_insert('rotation_quaternion',frame=q); d.keyframe_insert('lens',frame=q)
            if f: d.dof.focus_distance=k.get('focus',10.); d.dof.keyframe_insert('focus_distance',frame=q)
        s.lin(o); s.lin(d)
    def vis(s,o,fn,f0,f1):
        for f in range(f0-1,f1+2): v=not fn(f); o.hide_render=v; o.keyframe_insert('hide_render',frame=f)
    def power(s,L,fn,f0,f1):
        for f in range(f0-1,f1+2): L.data.energy=fn(f); L.data.keyframe_insert('energy',frame=f)
        s.lin(L.data)
    # ---- set
    def cars(s,n=1):
        with bpy.data.libraries.load(ROOT+'/car.blend') as (a,b): b.collections=['CARC']
        c=b.collections[0]; s.carcol=c; refog(); return c
    def carinst(s,name='ci'):
        o=bpy.data.objects.new(name,None); o.instance_type='COLLECTION'; o.instance_collection=s.carcol; s.s.collection.objects.link(o); return o
    def headlamps(s,par,power=2600.,wide=1.15,size=.10,col=(.86,.93,1.)):
        L=[]
        for sy in(-1,1):
            l=light('SPOT',(2.45,sy*.58,.66),col,power,size,spot=wide,target=(20,sy*.9,.0)); l.parent=par; l.data.spot_blend=.8; L.append(l)
        return L
    def motorway_lights(s,xs,power=420.):
        """the cold lamps above the road are the key light: they pass over her one by one"""
        for x in xs:
            for sg in(-1,1): light('AREA',(x,sg*11.4,9.55),(.70,.84,1.),power,.5,size_y=1.6,rot=(0,0,0))
def quat(R): return Matrix(np.asarray(R).tolist()).to_quaternion()
def hero_rot(pitch=0.,lean=0.,yaw=0.):
    """pitch up +, lean right +"""
    return np.array((Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(-pitch,3,'Y')@Matrix.Rotation(lean,3,'X')))
def nz(f,a=1.,sc=1.,k=0.): return a*(math.sin(f*sc*.9+k)+.6*math.sin(f*sc*1.73+k*2.1)+.4*math.sin(f*sc*2.9+k*3.7))/2.
def ease(a,b,x): t=min(max((x-a)/(b-a),0),1); return t*t*(3-2*t)
def set_exr():
    s=bpy.context.scene; i=s.render.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; i.exr_codec='DWAA'

def trim_body(drop):
    """wild set: take away the part of the body the camera has to stand in. drop(P)->bool per vertex (bike space)"""
    import bmesh
    o=bpy.data.objects['RBODY']; bm=bmesh.new(); bm.from_mesh(o.data); P=np.array([v.co for v in bm.verts]); k=drop(P); vs=[v for v,q in zip(bm.verts,k) if q]; bmesh.ops.delete(bm,geom=vs,context='VERTS'); bm.to_mesh(o.data); bm.free()

DN=np.array([-math.cos(.95),0,math.sin(.95)]); DC=np.array([.452,0,1.012])
def fix_dash():
    """the display looks at her eyes"""
    R=np.array(Euler((0,.95,0)).to_matrix()); o=bpy.data.objects['display']; dv=np.array([(0,-.082,-.047),(0,.082,-.047),(0,.082,.047),(0,-.082,.047)])*1.12; dv=(dv+np.array([-.0070,0,0]))@R.T+DC; o.data.vertices.foreach_set('co',dv.astype(np.float32).ravel()); o.data.update()
    d=bpy.data.objects['dash']; v,_=box((0,0,0),(.012,.200,.122)); d.data.vertices.foreach_set('co',(np.asarray(v)@R.T+DC).astype(np.float32).ravel()); d.data.update()
