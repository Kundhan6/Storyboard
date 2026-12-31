import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
from kit import *
import bmesh
SRC=ROOT+'/dl/human/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
# rest joints (body faces -Y, metres); L = +x
J=dict(pelvis=(0,.02,.90),spine1=(0,.03,1.00),spine2=(0,.035,1.14),chest=(0,.03,1.27),neck=(0,.02,1.385),head=(0,-.02,1.455),top=(0,-.03,1.64),
 clav=(.025,.0,1.355),sho=(.155,.022,1.315),elb=(.262,.022,1.045),wri=(.345,-.055,.845),hnd=(.385,-.075,.77),
 hip=(.088,.015,.865),knee=(.118,.0,.48),ank=(.125,.045,.085),toe=(.140,-.09,.03))
def armature():
    a=bpy.data.armatures.new('RIG'); o=bpy.data.objects.new('RIG',a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT')
    B={}
    def b(n,h,t,p=None): 
        e=a.edit_bones.new(n); e.head=h; e.tail=t; e.parent=B.get(p); B[n]=e
    b('pelvis',J['pelvis'],J['spine1']); b('spine1',J['spine1'],J['spine2'],'pelvis'); b('spine2',J['spine2'],J['chest'],'spine1'); b('chest',J['chest'],J['neck'],'spine2'); b('neck',J['neck'],J['head'],'chest'); b('head',J['head'],J['top'],'neck')
    for s,k in((1,'L'),(-1,'R')):
        q=lambda n:(J[n][0]*s,J[n][1],J[n][2])
        b('clav'+k,q('clav'),q('sho'),'chest'); b('uarm'+k,q('sho'),q('elb'),'clav'+k); b('farm'+k,q('elb'),q('wri'),'uarm'+k); b('hand'+k,q('wri'),q('hnd'),'farm'+k)
        b('thigh'+k,q('hip'),q('knee'),'pelvis'); b('shin'+k,q('knee'),q('ank'),'thigh'+k); b('foot'+k,q('ank'),q('toe'),'shin'+k)
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def aimbone(rig,name,head,tail,roll=None):
    """place bone in armature space from head toward tail, minimal twist from rest"""
    pb=rig.pose.bones[name]; r=pb.bone.matrix_local; h=Vector(head);t=Vector(tail)
    d0=(pb.bone.tail_local-pb.bone.head_local).normalized(); d1=(t-h).normalized(); q=d0.rotation_difference(d1)
    if roll: q=Matrix.Rotation(roll,3,d1).to_quaternion()@q
    M=(q.to_matrix()@r.to_3x3()).to_4x4(); M.translation=h; pb.matrix=M; bpy.context.view_layer.update()
def mats():
    M={}
    def leather(name,c0,c1,rough,blood=False,kind=''):
        m,t=new_mat(name); co=t.n('ShaderNodeAttribute',attribute_name='rest').outputs['Vector']; x,y,z=t.sep(co); ax=t.m('ABSOLUTE',x); n2=t.noise(co,190,4,.65)
        v=t.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); t.put(v.inputs['Vector'],co); t.put(v.inputs['Scale'],520.); cr=t.sstep(0,.10,v.outputs[0])
        cw=t.noise(t.v('MULTIPLY',co,(1.,1.,2.6)),26,3,.55,dist=.6); h=t.m('ADD',t.m('ADD',t.m('MULTIPLY',cr,.05),t.m('MULTIPLY',n2,.07)),t.m('MULTIPLY',cw,.55))
        seams=[]
        def seam(d): seams.append(t.m('SUBTRACT',1.,t.sstep(.0008,.0030,t.m('ABSOLUTE',d))))
        if kind=='jacket':
            seam(t.m('SUBTRACT',ax,t.m('ADD',.082,t.m('MULTIPLY',t.m('SUBTRACT',z,1.0),.16)))); seam(t.m('SUBTRACT',z,t.m('ADD',1.262,t.m('MULTIPLY',ax,.15)))); seam(t.m('ADD',y,t.m('ADD',-.012,t.m('MULTIPLY',ax,.0)))); seam(x)
            acc=t.m('MULTIPLY',t.m('MULTIPLY',t.sstep(.975,.985,z),t.m('SUBTRACT',1.,t.sstep(1.065,1.075,z))),t.m('GREATER_THAN',y,.02))
        elif kind=='pants':
            seam(t.m('ADD',y,-.02)); seam(t.m('SUBTRACT',z,.62)); seam(t.m('SUBTRACT',z,.40)); acc=t.m('MULTIPLY',t.m('MULTIPLY',t.sstep(.545,.552,z),t.m('SUBTRACT',1.,t.sstep(.60,.607,z))),t.m('LESS_THAN',y,.01))
        else: acc=None
        for q in seams: h=t.m('SUBTRACT',h,t.m('MULTIPLY',q,1.1))
        if acc is not None: h=t.m('ADD',h,t.m('MULTIPLY',acc,t.m('MULTIPLY',t.m('SINE',t.m('MULTIPLY',z,720.)),.42)))
        pf=t.sstep(.35,.65,t.n('ShaderNodeAttribute',attribute_name='padf').outputs['Fac']); h=t.m('MULTIPLY',h,t.m('SUBTRACT',1.,t.m('MULTIPLY',pf,.93))); nm=t.bump(h,.6,.006); wet=t.sstep(.45,.62,t.noise(co,5,4,.6)); col=t.mix(n2,c0,c1); ro=t.m('SUBTRACT',rough,t.m('MULTIPLY',wet,.20)); coat=t.m('MULTIPLY',wet,.45); ro=t.m('SUBTRACT',ro,t.m('MULTIPLY',pf,.20)); coat=t.m('MAXIMUM',coat,t.m('MULTIPLY',pf,.6))
        dv=t.n('ShaderNodeTexVoronoi'); t.put(dv.inputs['Vector'],co); t.put(dv.inputs['Scale'],130.); dr=t.m('SUBTRACT',1.,t.m('MULTIPLY',dv.outputs[0],3.4),clamp=True); nm2=t.bump(t.m('MULTIPLY',dr,t.sep(dv.outputs['Color'])[0]),.45,.004,nm)
        if blood:
            a=t.n('ShaderNodeAttribute',attribute_name='wound').outputs['Fac']; a=t.sstep(.30,.50,t.m('ADD',a,t.m('MULTIPLY',t.m('SUBTRACT',t.noise(co,13,5,.65),.5),.9)))
            col=t.mix(a,col,(.060,.0020,.0015)); ro=t.m('ADD',t.m('MULTIPLY',ro,t.m('SUBTRACT',1.,a)),t.m('MULTIPLY',a,.10)); coat=t.m('MAXIMUM',coat,a)
        finish(t,pbr(t,col,ro,0,coat=coat,crough=.10,normal=nm2,cnormal=nm2,spec=.5),fg=1); return m
    M['jacket']=leather('jacket',(.007,.0075,.009),(.016,.017,.020),.44,True,'jacket'); M['pants']=leather('pants',(.009,.0095,.012),(.018,.019,.022),.50,True,'pants'); M['glove']=leather('glove',(.008,.008,.009),(.018,.018,.018),.48); M['boot']=leather('boot',(.006,.006,.007),(.014,.014,.014),.32)
    M['pad']=simple('pad',(.014,.015,.018),.25,.3,fg=1,coat=.6); M['trim']=simple('trim',(.10,.012,.010),.35,.1,fg=1,coat=.4); M['zip']=simple('zip',(.35,.35,.37),.3,1.,fg=1)
    m,t=new_mat('skin'); co=t.n('ShaderNodeTexCoord').outputs['Object']; n1=t.noise(co,28,5,.65); vo=t.n('ShaderNodeTexVoronoi'); t.put(vo.inputs['Vector'],co); t.put(vo.inputs['Scale'],900.); n2=t.noise(co,420,3,.6)
    col=t.mix(n1,(.30,.150,.098),(.40,.215,.150)); x,y,z=t.sep(co)
    lip=t.n('ShaderNodeAttribute',attribute_name='lips').outputs['Fac']; col=t.mix(lip,col,(.26,.085,.07)); sc_=t.n('ShaderNodeAttribute',attribute_name='scalp').outputs['Fac']; col=t.mix(sc_,col,(.010,.007,.006)); brow=t.n('ShaderNodeAttribute',attribute_name='brow').outputs['Fac']; col=t.mix(t.m('MULTIPLY',brow,.75),col,(.018,.012,.010))
    nm=t.bump(t.m('ADD',t.m('MULTIPLY',vo.outputs[0],.5),t.m('MULTIPLY',n2,.5)),.22,.0012); wet=t.sstep(.45,.62,t.noise(co,18,4,.6))
    finish(t,pbr(t,col,t.m('SUBTRACT',.46,t.m('MULTIPLY',wet,.20)),0,normal=nm,sss=.12,coat=t.m('MULTIPLY',wet,.35),crough=.15),fg=1); M['skin']=m
    m,t=new_mat('eye'); q=t.n('ShaderNodeAttribute',attribute_name='irisd').outputs['Fac']; co=t.n('ShaderNodeTexCoord').outputs['Object']
    c=t.ramp(t.m('DIVIDE',q,.012),[(0,(.001,.001,.001)),(.20,(.001,.001,.001)),(.24,(.09,.045,.018)),(.42,(.035,.018,.008)),(.50,(.012,.007,.005)),(.56,(.36,.31,.29)),(1,(.30,.22,.20))]); finish(t,pbr(t,c,.06,0,coat=1.,crough=.02),fg=1); M['eye']=m
    m,t=new_mat('hair'); h=t.n('ShaderNodeBsdfHairPrincipled'); h.parametrization='COLOR'; h.inputs['Color'].default_value=(.013,.008,.0065,1)
    h.inputs['Roughness'].default_value=.24; h.inputs['Radial Roughness'].default_value=.4; finish(t,h.outputs[0],fg=1); M['hair']=m
    return M
def body():
    with bpy.data.libraries.load(SRC) as (a,b): b.objects=['GEO-body_female_realistic','GEO-body_female_realistic.eye.L','GEO-body_female_realistic.eye.R']
    bo,el,er=b.objects; s=bpy.context.scene
    for o in(bo,el,er): s.collection.objects.link(o)
    bo.location=(0,0,0); bpy.context.view_layer.update(); return bo,el,er
def build(col,pose='tuck'):
    M=mats(); bo,el,er=body(); s=bpy.context.scene
    for m in bo.modifiers: m.levels=2; m.render_levels=2
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(bo.evaluated_get(dg)); body_=bpy.data.objects.new('RBODY',me); s.collection.objects.link(body_)
    V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); print('verts',len(V),V.min(0),V.max(0))
    # eyes merged
    ed=[]
    for e in(el,er): e2=bpy.data.objects.new('REYE',e.data.copy()); s.collection.objects.link(e2); e2.data.transform(e.matrix_world); e2.data.materials.clear(); e2.data.materials.append(M['eye']); q_=np.array([v.co[:] for v in e2.data.vertices]); c_=(q_.max(0)+q_.min(0))/2; g_=np.hypot(q_[:,0]-c_[0]+.0012*np.sign(c_[0]),q_[:,2]-c_[2]-.0006)+np.where(q_[:,1]>c_[1],.02,0); a_=e2.data.attributes.new('irisd','FLOAT','POINT'); a_.data.foreach_set('value',g_.astype(np.float32)); ed.append(e2)
    for o in(bo,el,er): bpy.data.objects.remove(o)
    # regions
    x,y,z=V.T; ax=np.abs(x)
    f_head=(z>1.40)|((z>1.375)&(ax<.075)); armd=ax*.93+.0; 
    d_arm=(ax-.155)*.35+(1.315-z)*.94       # along the arm
    isarm=(ax>.165)&(z>.6)&(ax>(.165+(1.315-z)*.30)); hand=isarm&(d_arm>.500); arm=isarm&~hand
    foot=z<.30; leg=(z<.93)&~isarm&~foot; tors=~(f_head|isarm|foot|leg)
    import scipy.sparse as sp
    F4=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',F4); F4=F4.reshape(-1,4); e=np.vstack([F4[:,[0,1]],F4[:,[1,2]],F4[:,[2,3]],F4[:,[3,0]]]); n_=len(V)
    A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n_,n_)).tocsr(); A.data[:]=1; A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    def lap(P,m,it,k=.6):
        P=P.copy()
        for _ in range(it): Q=A@P; P[m]=P[m]*(1-k)+Q[m]*k
        return P
    def normals(P):
        q=P[F4]; fn=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); N=np.zeros_like(P)
        for i in range(4): np.add.at(N,F4[:,i],fn)
        return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
    S=lap(V,tors|leg,40); S=lap(S,arm,25); S=lap(S,foot&(z<.14),160); S=lap(S,hand,3); nn=normals(S)
    from mathutils import noise as mn
    def fb(p,sc,o=0): return np.array([mn.fractal(Vector((q[0]*sc[0]+o,q[1]*sc[1],q[2]*sc[2])),1.,2.,2) for q in p])
    cl=(tors|leg|arm)&~foot; fold=np.zeros(n_); fold[cl]=1-np.abs(fb(V[cl],(6,6,19)))*2.0; f2=np.zeros(n_); f2[cl]=1-np.abs(fb(V[cl],(12,12,34),9.))*2.
    jb=np.exp(-((d_arm-.285)/.06)**2)*isarm+np.exp(-((z-1.03)/.06)**2)*tors+np.exp(-((z-.46)/.05)**2)*leg*(y>0)+np.exp(-((z-.86)/.05)**2)*(leg|tors)+.22+.5*np.exp(-((d_arm-.42)/.05)**2)*isarm
    off=np.where(tors|arm,.014,0)+np.where(leg,.009,0)+np.where(hand,.0035,0)+np.where(foot,.010,0)
    off+=np.where(cl,(np.clip(fold,0,1)**2*.012+np.clip(f2,0,1)**2*.005)*np.clip(jb,0,1.1),0)
    off=(A@(A@off)); ss=lambda a,b,q: (lambda t:t*t*(3-2*t))(np.clip((q-a)/(b-a),0,1))
    pad=np.zeros(n_)
    def pd(d,h,w=.007): 
        k=ss(w,-w,d); return k*h, k>.5
    P_=[]; 
    P_.append(pd(np.sqrt(((ax-.190)/1.)**2+((y-.02)/1.15)**2+((z-1.325)/1.)**2)-.058,.011))         # shoulder cups
    P_.append(pd(np.where(isarm&(y>.0),np.sqrt(((d_arm-.285)/1.35)**2+((y-.060)/.9)**2)-.040,1.),.013))   # elbow
    P_.append(pd(np.where(leg&(y<-.0),np.sqrt((z-.49)**2/1.7+(ax-.120)**2)-.040,1.),.014))               # knee
    P_.append(pd(np.where(leg&(y<.01),np.maximum(np.abs(z-.37)-.055,np.abs(ax-.125)-.026),1.),.007))       # shin
    P_.append(pd(np.where(isarm&(y>-.02),np.maximum(np.abs(d_arm-.40)-.050,np.abs(y-.012)-.030),1.),.006))   # forearm
    P_.append(pd(np.where(foot&(z>.10),np.maximum(np.abs(z-.19)-.065,np.abs(y+.02)-.045)*1.,1.),.006))
    P_.append(pd(np.where(hand&(d_arm<.60)&(y<.2),np.maximum(np.abs(d_arm-.565)-.020,-(ax-.375)),1.),.006,.004))
    hz=np.clip((z-1.12)/.22,0,1); hump=np.where((y>0)&(ax<.10),np.clip(1-(ax/(.062))**2,0,1)**.7*np.clip(np.sin(np.pi*np.clip((z-1.14)/.25,0,1)),0,1)**.8,0)*.052; P_.append((hump,hump>.012))  # aero hump
    for h,k in P_: off+=h; pad=np.maximum(pad,k)
    V2=S+nn*off[:,None]
    hem=(tors|leg)&(z>.905)&(z<.955); V2[hem]+=nn[hem]*.011*ss(.955,.915,z[hem])[:,None]
    cuf=isarm&(d_arm>.455)&(d_arm<.51); V2[cuf]+=nn[cuf]*.007
    bt=(z>.265)&(z<.33)&(ax<.25); V2[bt]+=nn[bt]*.008
    sole=foot&(z<.028); V2[sole,2]-=.012; hl=foot&(z<.05)&(y>.05); V2[hl,2]-=.012
    col_=(z>1.355)&(z<1.415)&(ax<.10); V2[col_]+=nn[col_]*np.clip((1.420-z[col_])/.03,0,1)[:,None]*.013
    me.vertices.foreach_set('co',V2.astype(np.float32).ravel())
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',V.astype(np.float32).ravel())
    th=1.575-.55*np.clip(y+.105,0,.075)-.62*np.clip(y+.03,0,.12)-.0*ax; scalp=ss(-.004,.006,z-(1.600-1.05*np.clip(y+.118,0,.055)-.60*np.clip(y+.063,0,.14)))*(z>1.44); ear=(ax>.066)&(z<1.575)&(z>1.49)&(y>-.05)&(y<.0); scalp[ear]=0
    a=me.attributes.new('scalp','FLOAT','POINT'); a.data.foreach_set('value',scalp.astype(np.float32))
    # attributes: wound (her left ribs), lips, brow
    w=np.exp(-(((z-1.12)/.13)**2+((x-.15)/.085)**2+((y-.0)/.13)**2)).clip(0,1); w=np.maximum(w,np.exp(-(((z-.90)/.14)**2+((x-.17)/.07)**2+((y+.02)/.10)**2))*.8); 
    a=me.attributes.new('wound','FLOAT','POINT'); a.data.foreach_set('value',w.astype(np.float32))
    lp=((np.abs(z-1.4685)<.0085*(1-(ax/.026)**2).clip(0,1)+.0008)&(y<-.12)&(ax<.026)).astype(np.float32); a=me.attributes.new('lips','FLOAT','POINT'); a.data.foreach_set('value',lp)
    br=np.exp(-(((z-(1.556+.10*(ax-.03)-3.*(ax-.035)**2))/.0032)**2))*((ax>.012)&(ax<.056)&(y<-.085)); a=me.attributes.new('brow','FLOAT','POINT'); a.data.foreach_set('value',br.astype(np.float32))
    # material per face
    pi=F4
    me.materials.clear(); [me.materials.append(M[k]) for k in('skin','jacket','pants','glove','boot','pad')]
    c=V[pi].mean(1); cz=c[:,2]; cax=np.abs(c[:,0]); cd=(cax-.155)*.35+(1.315-cz)*.94; ia=(cax>.165)&(cz>.6)&(cax>(.165+(1.315-cz)*.30))
    mi=np.where(cz>1.395,0,np.where(ia&(cd>.485),3,np.where(ia|(cz>.925),1,np.where(cz>.30,2,4)))); mi=np.where((cz>1.375)&(cz<=1.395)&(cax<.062),0,mi)
    a=me.attributes.new('padf','FLOAT','POINT'); a.data.foreach_set('value',(A@(A@pad.astype(float))).astype(np.float32))
    me.polygons.foreach_set('material_index',mi.astype(np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    return body_,ed,M,V,V2
BONES={}
def rest_bones():
    B={}
    def b(n,h,t): B[n]=(np.array(h,float),np.array(t,float))
    b('pelvis',J['pelvis'],J['spine1']); b('spine1',J['spine1'],J['spine2']); b('spine2',J['spine2'],J['chest']); b('chest',J['chest'],J['neck']); b('neck',J['neck'],J['head']); b('head',J['head'],J['top'])
    for s,k in((1,'L'),(-1,'R')):
        q=lambda n:np.array([J[n][0]*s,J[n][1],J[n][2]])
        b('clav'+k,q('clav'),q('sho'));b('uarm'+k,q('sho'),q('elb'));b('farm'+k,q('elb'),q('wri'));b('hand'+k,q('wri'),q('hnd'));b('thigh'+k,q('hip'),q('knee'));b('shin'+k,q('knee'),q('ank'));b('foot'+k,q('ank'),q('toe'))
    return B
def weights(V,faces,iters=230):
    """hard assign to nearest allowed bone, then diffuse over the skin"""
    import scipy.sparse as sp
    B=rest_bones(); names=list(B); x,y,z=V.T; ax=np.abs(x); n=len(V); D=np.full((n,len(names)),1e3)
    isarm=(ax>.165)&(z>.6)&(ax>(.165+(1.315-z)*.30)); isleg=(z<.88)&~isarm
    for i,k in enumerate(names):
        a,b=B[k]; ab=b-a; t=np.clip(((V-a)@ab)/(ab@ab),0,1); d=np.linalg.norm(V-a-t[:,None]*ab,axis=1)
        side=np.ones(n,bool) if k[-1] not in 'LR' else (x>=0 if k[-1]=='L' else x<0)
        base=k.rstrip('LR'); ok=side
        if base in('uarm','farm','hand'): ok=side&isarm
        elif base in('thigh','shin','foot'): ok=side&isleg
        else: ok=side&~isarm&(~isleg|(z>.82)*(k=='pelvis'))
        if base=='head': ok=ok&(z>1.43)
        if base=='neck': ok=ok&(z>1.36)
        D[ok,i]=d[ok]
    h=D.argmin(1); h[(z>1.455)]=names.index('head'); W=np.zeros((n,len(names)),np.float32); W[np.arange(n),h]=1
    e=np.vstack([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,3]],faces[:,[3,0]]]); A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); A.data[:]=1; A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    lock=z>1.475
    for _ in range(iters):
        W=.35*W+.65*(A@W); W[lock]=0; W[lock,names.index('head')]=1
    return names,W/W.sum(1,keepdims=True)
def frame(d,side):
    d=d/np.linalg.norm(d); s=side-d*(side@d); s/=np.linalg.norm(s); return np.stack([d,s,np.cross(d,s)],1)
def rotmin(a,b):
    q=Vector(a).rotation_difference(Vector(b)); return np.array(q.to_matrix())
def tuck_pose(yaw=0.,look=0.):
    """returns {bone:(3x3,head)} in bike space. rest faces -Y; bike faces +X"""
    B=rest_bones(); L={k:np.linalg.norm(b-a) for k,(a,b) in B.items()}; Rz=np.array(Matrix.Rotation(math.radians(90),3,'Z')); T={}
    def put(n,h,d,side=None,rside=None):
        a,b=B[n]; d=np.asarray(d,float); d=d/np.linalg.norm(d)
        if side is None: R=rotmin(Rz@((b-a)/L[n]),d)@Rz
        else: R=frame(d,np.asarray(side,float))@frame((b-a)/L[n],np.asarray(rside,float)).T
        T[n]=(R,np.asarray(h,float)); return T[n][1]+d*L[n]
    c=np.array([-.315,0,.945]); E={}
    for n,deg in(('pelvis',45),('spine1',25),('spine2',13),('chest',12),('neck',50),('head',74+look)):
        a=math.radians(deg); lx=np.array([0,1.,0]); c=put(n,c,(math.cos(a),0,math.sin(a)),lx,(1.,0,0)); E[n]=c
    for s,k in((1,'L'),(-1,'R')):
        cl=E['spine2']+np.array([.080,s*.025,.000]); sh=put('clav'+k,cl,(.42,s*.88,-.12)); 
        grip=np.array([.457,s*.317,.833]); ga=np.array([-.10,s*.97,-.05]); ga/=np.linalg.norm(ga); u=np.array([.80,0,-.42]); u-=ga*(u@ga); u/=np.linalg.norm(u); up=np.array([0,0,1.])
        wr=grip-u*.082+np.array([.010,0,.045]); l1,l2=L['uarm'+k],L['farm'+k]; d=wr-sh; D=min(np.linalg.norm(d),(l1+l2)*.992); a=(l1*l1-l2*l2+D*D)/(2*D); h=math.sqrt(max(l1*l1-a*a,0)); w=d/np.linalg.norm(d); pole=np.array([-.15,s*.80,-.62]); pole-=w*(pole@w); pole/=np.linalg.norm(pole); el=sh+w*a+pole*h
        put('uarm'+k,sh,el-sh); we=put('farm'+k,el,sh+w*D-el); put('hand'+k,we,u,-ga,(0,-1.,0))      # index side points inward
        hp=c*0+np.array([-.315,0,.945])+np.array([.035,s*.088,-.03]); an=np.array([-.445,s*.205,.550]); l1,l2=L['thigh'+k],L['shin'+k]; d=an-hp; D=min(np.linalg.norm(d),(l1+l2)*.99); a=(l1*l1-l2*l2+D*D)/(2*D); h=math.sqrt(max(l1*l1-a*a,0)); w=d/np.linalg.norm(d); pole=np.array([1,s*.10,.16]); pole-=w*(pole@w); pole/=np.linalg.norm(pole); kn=hp+w*a+pole*h
        side=np.array([0,1.,0]); put('thigh'+k,hp,kn-hp,side,(1.,0,0)); put('shin'+k,kn,an-kn,side,(1.,0,0)); put('foot'+k,an,(.86,s*.05,-.48),side,(1.,0,0))
    return T,E
def curl(V):
    V=V.copy(); B=rest_bones()
    for s,k in((1,'L'),(-1,'R')):
        a,b=B['hand'+k]; u=np.array([.075*s,-.048,-.140]); u/=np.linalg.norm(u); ac=np.array([0,-1.,0]); ac-=u*(ac@u); ac/=np.linalg.norm(ac); n=np.cross(u,ac); n*=-np.sign(n[0]*s)
        q=V-a; S=q@u; A=q@ac; Nn=q@n; m=(np.abs(V[:,0])>.3)&(V[:,0]*s>0)&(V[:,2]<.90)&(V[:,2]>.6)&(S>0)
        thumb=m&(A>.030)&(S<.115)&(A-.030>(S-.055)*.35); fing=m&~thumb&(S>.070); r=.026; t=(S[fing]-.070)/r; t=np.clip(t,0,3.6); ex=np.maximum(S[fing]-.070-3.6*r,0); rr=r-Nn[fing]
        S2=.070+rr*np.sin(t)+ex*np.cos(3.6); N2=r-rr*np.cos(t)+ex*np.sin(3.6); V[fing]=a+S2[:,None]*u+A[fing][:,None]*ac*.97+N2[:,None]*n
        th=thumb&(S>.035); f=np.clip((S[th]-.035)/.05,0,1); V[th]+=n*(f*.030)[:,None]-ac*(f*.018)[:,None]
    return V
def skin(V,names,W,T):
    B=rest_bones(); out=np.zeros_like(V,float)
    for i,n in enumerate(names):
        R,h=T[n]; a=B[n][0]; out+=W[:,i:i+1]*((V-a)@R.T+h)
    return out
def make(col,look=0.):
    b,ed,M,V,V2=build(col); me=b.data; F=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',F); F=F.reshape(-1,4); names,W=weights(V,F); T,E=tuck_pose(look=look)
    P=skin(curl(V2),names,W,T); me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.update(); col.objects.link(b); bpy.context.scene.collection.objects.unlink(b); out=[b]
    for e in ed:
        v=np.array([q.co[:] for q in e.data.vertices]); R,h=T['head']; a=rest_bones()['head'][0]; e.data.vertices.foreach_set('co',((v-a)@R.T+h).astype(np.float32).ravel()); e.data.update(); e.data.polygons.foreach_set('use_smooth',np.ones(len(e.data.polygons),bool)); col.objects.link(e); bpy.context.scene.collection.objects.unlink(e); out.append(e)
    np.savez(ROOT+'/rider_pose.npz',headR=T['head'][0],headh=T['head'][1],rest=rest_bones()['head'][0],P=P,V=V)
    return out,M,T,E
def hair_roots(P,V,F,n=9000,seed=3):
    rng=np.random.default_rng(seed); ax=np.abs(V[:,0]); y,z=V[:,1],V[:,2]
    c=V[F].mean(1); cx,cy,cz=np.abs(c[:,0]),c[:,1],c[:,2]; ok=(cz>(1.606-1.05*np.clip(cy+.118,0,.055)-.60*np.clip(cy+.063,0,.14)))&(cz>1.47)&~((cx>.066)&(cz<1.575)&(cy>-.05)&(cy<.0))
    f=F[ok]; q=P[f]; ar=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,3]-q[:,0]),axis=1); k=rng.choice(len(f),n,p=ar/ar.sum()); u,v=rng.random((2,n,1)); q=q[k]
    r=(q[:,0]*(1-u)+q[:,1]*u)*(1-v)+(q[:,3]*(1-u)+q[:,2]*u)*v; nn=np.cross(q[:,1]-q[:,0],q[:,3]-q[:,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]; return r,nn,rng.random((n,4))
def head_tree(P,V,F):
    from scipy.spatial import cKDTree
    k=V[:,2]>1.40; q=P[F]; fn=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); N=np.zeros_like(P)
    for i in range(4): np.add.at(N,F[:,i],fn)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; k&=~((np.abs(V[:,0])>.070)&(V[:,2]<1.57)&(V[:,1]>-.05)&(V[:,1]<.0)); return cKDTree(P[k]),P[k],N[k]
def hair_shape(r,nn,rnd,t=0.,wind=(-1,0,.02),L=.52,m=18,calm=1.,up=0.,speed=1.,tree=None,clump=.72,K=110):
    """pressed on the skull first, torn loose behind it, gathered into locks"""
    from scipy.spatial import cKDTree
    n=len(r); wind=np.asarray(wind,float); wind/=np.linalg.norm(wind); rg=np.random.default_rng(5); gi=rg.choice(n,K,replace=False); lk=cKDTree(r[gi]).query(r)[1]
    ph=lk*2.399; lock=np.stack([np.sin(lk*12.9898),np.sin(lk*78.233),np.sin(lk*37.719)],1); ln=L*(.62+.30*rnd[:,0]+.22*np.abs(lock[:,0])); st=ln/(m-1); out=np.zeros((n,m,3)); p=r+nn*.0012; out[:,0]=r
    d=wind-nn*np.clip(nn@wind,None,0)[:,None]+nn*.10; d/=np.linalg.norm(d,axis=1)[:,None]
    for i in range(1,m):
        s=i/(m-1); a=9.*t*speed-s*6.5+ph; b=15.*t*speed-s*10.+ph*1.7; free=np.clip((s-.18)/.6,0,1)
        turb=np.stack([.10*np.sin(b*.7),.40*np.sin(a)+.20*np.sin(b),.34*np.sin(a*.83+1.3)+.20*np.sin(b*1.1+.4)],1)*calm*free
        tgt=wind+turb+lock*np.array([.05,.22,.20])*free+(rnd[:,2:3]-.5)*np.array([[.05,.10,.12]])*free+np.array([0,0,up-.10*(1-s)])
        k=.30+.4*s; d=d*(1-k)+tgt*k; d/=np.linalg.norm(d,axis=1)[:,None]; q=p+d*st[:,None]
        if tree is not None and s<.85:
            T_,HP,HN=tree; dd,j=T_.query(q); h=((q-HP[j])*HN[j]).sum(1); gap=.0030+.010*rnd[:,3]*np.minimum(1,s*4); near=dd<.06; push=np.where(near,np.maximum(gap-h,0),0); q=q+HN[j]*push[:,None]; d=q-p; d/=np.linalg.norm(d,axis=1)[:,None]
        p=p+d*st[:,None]; out[:,i]=p
    g=out[gi][lk]; S=np.linspace(0,1,m)[None,:,None]; w=clump*np.clip((S-.12)/.6,0,1)*(.55+.45*rnd[:,1][:,None,None]); off=(r-r[gi][lk])[:,None,:]*(1-S*.75); return out*(1-w)+(g+off)*w
def hair_object(P,mat,col,name='HAIR',rad=.000085):
    n,m,_=P.shape; h=bpy.data.hair_curves.new(name); h.add_curves([m]*n); h.position_data.foreach_set('vector',P.astype(np.float32).ravel())
    a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); r=np.tile(np.linspace(1,.35,m)**.8*rad*2.0,n); a.data.foreach_set('value',r.astype(np.float32)); h.materials.append(mat); o=bpy.data.objects.new(name,h); col.objects.link(o); return o
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=ROOT+'/bike.blend'); s=bpy.context.scene; col=bpy.data.collections.new('RIDER'); s.collection.children.link(col)
    out,M,T,E=make(col); print({k:v.round(3).tolist() for k,v in E.items()}); print('knee',T['shinL'][1].round(3),'elb',T['farmL'][1].round(3),'wr',T['handL'][1].round(3))
    me=out[0].data; F=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',F); z_=np.load(ROOT+'/rider_pose.npz'); r,nn,rnd=hair_roots(z_['P'],z_['V'],F.reshape(-1,4),16000); np.savez(ROOT+'/hair.npz',r=r,nn=nn,rnd=rnd,F=F.reshape(-1,4))
    hair_object(hair_shape(r,nn,rnd,.3,tree=head_tree(z_['P'],z_['V'],F.reshape(-1,4))),M['hair'],col)
    bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/ride0.blend')
