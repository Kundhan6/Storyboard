"""the friend: CC0 head, own metal. plates cut into the right side of the face"""
from kit import *
import rider as RD, glob
CEN=np.array([1.4625,-.0459,.6945])
# plates in side view: (forward, up) in metres, head space
def _cr(P,sh=()): return spline(np.array(P)/1000.,6,sharp=sh)
PL=[_cr([(6,62),(30,66),(52,57),(69,42),(73,28),(58,17),(34,11),(12,13),(3,34)],(0,3,4,7)),
    _cr([(10,5),(34,3),(58,8),(78,-4),(72,-26),(46,-19),(26,-11),(11,-5)],(0,3,4,7)),
    _cr([(6,75),(28,79),(48,72),(62,84),(60,106),(36,117),(8,112),(-6,94)],(0,3,4,7)),
    _cr([(-20,102),(-12,120),(2,136),(-16,152),(-48,148),(-72,124),(-70,94),(-44,82)],(0,3,6))]
GAZE=np.array([.10,-1.,-.10]); GAZE/=np.linalg.norm(GAZE)
def build(col):
    f=glob.glob(ROOT+'/dl/human/**/*.blend',recursive=True)[0]; N=['GEO-head_animation_realistic']+['GEO-head_animation_realistic.%s.%s'%(a,b) for a in('sclera','iris') for b in('L','R')]
    with bpy.data.libraries.load(f) as (a,b): b.objects=list(N)
    O=dict(zip(N,b.objects)); H=O[N[0]]; sc=bpy.context.scene.collection
    for o in O.values(): sc.objects.link(o)
    m=[m for m in H.modifiers if m.type=='MULTIRES'][0]; m.levels=m.total_levels; sm=H.modifiers.new('s','SUBSURF'); sm.levels=2; sm.render_levels=2; print('multires',m.total_levels); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(H.evaluated_get(dg)); W=np.array(H.matrix_world); print('verts',len(me.vertices))
    V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)@W[:3,:3].T+W[:3,3]-CEN; me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.update(); nn=np.empty(len(V)*3); me.vertex_normals.foreach_get('vector',nn); nn=nn.reshape(-1,3)
    fw=-V[:,1]; up=V[:,2]; side=V[:,0]<-.012; D=np.full(len(V),1.); pid=np.zeros(len(V))
    for i,p in enumerate(PL):
        d=sdpoly(p,fw[:,None],up[:,None])[:,0]; d=np.where(side,d,1.); k=d<D; D=np.where(k,d,D); pid=np.where(k,i,pid)
    # keep the ear out of the metal
    ear=np.hypot((fw+.0145)/.0205,(up-.055)/.038); D=np.where(side&(ear<1.),np.maximum(D,.002+.01*(1-ear)),D)
    lift=.0015*np.clip(-D/.0012,0,1)-.0012*np.exp(-(D/.0011)**2); V2=V+nn*lift[:,None]; me.vertices.foreach_set('co',V2.astype(np.float32).ravel()); me.update()
    pl=me.copy(); pl.vertices.foreach_set('co',V.astype(np.float32).ravel()); a=pl.attributes.new('pd','FLOAT','POINT'); a.data.foreach_set('value',np.full(len(V),1.,np.float32)); a=pl.attributes.new('pid','FLOAT','POINT')
    a=me.attributes.new('pd','FLOAT','POINT'); a.data.foreach_set('value',D.astype(np.float32)); a=me.attributes.new('pid','FLOAT','POINT'); a.data.foreach_set('value',pid.astype(np.float32)); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    hl=lambda c:np.where(-c[:,1]>.030,.078+.055*np.clip((-c[:,1]-.030)/.030,0,1),np.where(-c[:,1]>.0,.055+.0*c[:,1],-.012))+.006*np.sin(c[:,0]*70); sv=np.clip((V[:,2]-hl(V))/.014,0,1)*np.clip(1.6-1.6*(np.hypot((V[:,1]-.0145)/.030,(V[:,2]-.055)/.050)<1),0,1); a=me.attributes.new('scalp','FLOAT','POINT'); a.data.foreach_set('value',sv.astype(np.float32))
    xb=(np.abs(V[:,0])-.012)/.040; zc=.0905+.0075*np.sin(np.clip(xb,0,1)*2.1)-.0065*np.clip(xb-.6,0,1)*2; bv=np.clip(1.4-np.abs(V[:,2]-zc)/.0045,0,1)*(xb>0)*(xb<1.05)*(V[:,1]<-.05); a=me.attributes.new('brow','FLOAT','POINT'); a.data.foreach_set('value',bv.astype(np.float32))
    me.materials.clear(); hm=headmat(); me.materials.append(hm); pl.materials.clear(); pl.materials.append(hm); pl.polygons.foreach_set('use_smooth',np.ones(len(pl.polygons),bool)); a=pl.attributes.new('scalp','FLOAT','POINT'); a.data.foreach_set('value',sv.astype(np.float32)); po=bpy.data.objects.new('PLAIN',pl); pc=bpy.data.collections.new('PLAINC'); bpy.context.scene.collection.children.link(pc); pc.objects.link(po); h=bpy.data.objects.new('FHEAD',me); col.objects.link(h); root=empty('FRIEND',col=col); h.parent=root
    for k,o in list(O.items())[1:]:
        q=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); w=np.array(o.matrix_world); v=np.empty(len(q.vertices)*3); q.vertices.foreach_get('co',v); v=v.reshape(-1,3)@w[:3,:3].T+w[:3,3]-CEN; q.vertices.foreach_set('co',v.astype(np.float32).ravel()); at=q.attributes.new('ec','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',(v-(v.max(0)+v.min(0))/2).astype(np.float32).ravel()); q.materials.clear();
        if 'iris' in k: continue
        q.materials.append(eyemat() if 'sclera' in k else irismat()); e=bpy.data.objects.new('FEYE'+k[-10:],q); q.polygons.foreach_set('use_smooth',np.ones(len(q.polygons),bool)); col.objects.link(e); e.parent=root
        if 'sclera' in k: # wet front of the eye
            pass
    for o in O.values(): bpy.data.objects.remove(o)
    # screws: at the corners, a little inside
    from scipy.spatial import cKDTree
    S=[]; T3=cKDTree(np.stack([fw[side],up[side]],1)); Vs=V2[side]; Ns=nn[side]
    for p in PL:
        c=p.mean(0); n=len(p)
        for i in range(0,n,max(n//5,1)):
            q=p[i]+(c-p[i])/np.linalg.norm(c-p[i])*.0048; ds,js=T3.query(q,6); j=js[np.argmin(Vs[js][:,0])]
            if ds[0]>.004: continue
            P0,N0=Vs[j],Ns[j]; R=np.array(Vector(N0.tolist()).to_track_quat('Z','Y').to_matrix()); v,fc=lathe([(0,.0006),(.0010,.0006),(.0015,.0004),(.0017,-.0003),(.0017,-.001)],18); v=v[:,[0,2,1]]; S.append((v@R.T+P0,[t[::-1] for t in fc])); an=i*1.3; bx=box((0,0,.00055),(.0024,.00045,.0003),(0,0,an)); 
    o=mesh('FSCREW',*join(S),scm(),col=col); o.parent=root
    # brows, lashes, buzz cut, stubble as real hair
    r=np.random.default_rng(4); me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); A=V2[T]; ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)/2
    def roots(n,cond):
        cen=A.mean(1); w=ar*cond(cen,nn[T].mean(1),D[T].mean(1)); w/=w.sum(); t=r.choice(len(T),n,p=w); u=r.random((n,2)); k=u.sum(1)>1; u[k]=1-u[k]; return A[t,0]+(A[t,1]-A[t,0])*u[:,:1]+(A[t,2]-A[t,0])*u[:,1:],nn[T[t,0]]
    HA=[]
    def grow(P,Nn,dirs,L,curl=.15,lift=.35,m=5):
        d=dirs-Nn*(dirs*Nn).sum(1)[:,None]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; d=d+Nn*lift+r.normal(0,curl,P.shape); d/=np.linalg.norm(d,axis=1)[:,None]; s=np.linspace(0,1,m)[None,:,None]; return P[:,None]-Nn[:,None]*.0003+d[:,None]*L[:,None,None]*s-Nn[:,None]*(s**2)*L[:,None,None]*lift*.45
    hl=lambda c:np.where(-c[:,1]>.030,.078+.055*np.clip((-c[:,1]-.030)/.030,0,1),np.where(-c[:,1]>.0,.055+.0*c[:,1],-.012))+.006*np.sin(c[:,0]*70); scalp=lambda c,n,d:np.clip((c[:,2]-hl(c))/.012,0,1)*(d>.0015)*(np.hypot((c[:,1]-.0145)/.022,(c[:,2]-.055)/.040)>1)
    P,Nn=roots(42000,scalp); HA.append(grow(P,Nn,np.tile([0,.55,-.8],(len(P),1)),.0055+.003*r.random(len(P)),.22,.8,4))
    def brow(c,n,d):
        x=np.abs(c[:,0]); f=(x-.012)/.040; zc=.0905+.0075*np.sin(np.clip(f,0,1)*2.1)-.0065*np.clip(f-.6,0,1)*2; w=.0048*(1-.55*np.clip(f,0,1)); return (f>0)*(f<1)*(np.abs(c[:,2]-zc)<w)*(c[:,1]<-.05)*(d>.001)
    global BROWZ; P,Nn=roots(1500,brow); HA.append(grow(P,Nn,np.stack([np.sign(P[:,0])*1.,np.zeros(len(P)),.35-np.abs(P[:,0])*9],1),.007+.004*r.random(len(P)),.12,.35,5))
    beard=lambda c,n,d:(c[:,2]<.022)*(c[:,2]>-.066)*(c[:,1]<.0)*(d>.001)*(np.hypot(c[:,0]/.027,(c[:,2]-.0015)/.0085)>1)*np.clip((.022-c[:,2])/.02,0,1)
    P,Nn=roots(9000,beard); HA.append(grow(P,Nn,np.tile([0,.1,-1.],(len(P),1)),.0010+.0012*r.random(len(P)),.3,1.,3))
    for i,(H_,rad) in enumerate(zip(HA,(.000062,.00006,.000036))): o=RD.hair_object(H_,hairm(),col,f'FHAIR{i}',rad=rad); o.parent=root
    return root
def hairm():
    m=bpy.data.materials.get('fhair')
    if m: return m
    m,t=new_mat('fhair'); b=t.n('ShaderNodeBsdfHairPrincipled'); b.parametrization='COLOR'; b.inputs['Color'].default_value=(.022,.016,.014,1); b.inputs['Roughness'].default_value=.35; finish(t,b.outputs[0],fog=False,fg=1); return m
def scm():
    m,t=new_mat('fscrew'); finish(t,pbr(t,(.42,.40,.38),.28,1.),fog=False,fg=1); return m
def eyemat():
    m=bpy.data.materials.get('fscl')
    if m: return m
    m,t=new_mat('fscl'); e=t.n('ShaderNodeAttribute',attribute_name='ec').outputs['Vector']; g=tuple(GAZE); dp=t.v('DOT_PRODUCT',e,g); q=t.v('SUBTRACT',e,t.v('SCALE',g,sc=dp)); r=t.m('DIVIDE',t.v('LENGTH',q),.0062); x,y,z=t.sep(q); an=t.m('ARCTAN2',z,x); rays=t.noise(t.comb(t.m('MULTIPLY',an,8.),t.m('MULTIPLY',r,1.3),0),1.,4,.7); v=t.sstep(.5,.85,t.noise(e,460.,4,.7))
    ir=t.mix(rays,(.022,.013,.008),(.15,.090,.045)); ir=t.mix(t.sstep(.38,.43,r),(.0008,.0008,.0008),ir); ir=t.mix(t.sstep(.78,1.,r),ir,(.006,.005,.005)); sc=t.mix(v,(.50,.45,.42),(.36,.17,.14)); fr=t.m('GREATER_THAN',dp,0.); c=t.mix(t.m('MULTIPLY',t.m('SUBTRACT',1.,t.sstep(.96,1.06,r)),fr),sc,ir); finish(t,pbr(t,c,.14,coat=1.,crough=.008),fog=False,fg=1); return m
def irismat():
    m=bpy.data.materials.get('firis')
    if m: return m
    m,t=new_mat('firis'); co=t.n('ShaderNodeTexCoord').outputs['Generated']; x,y,z=t.sep(t.v('SUBTRACT',co,(.5,.5,.5))); r=t.m('MULTIPLY',t.m('SQRT',t.m('ADD',t.m('MULTIPLY',x,x),t.m('MULTIPLY',z,z))),2.); an=t.m('ARCTAN2',z,x); rays=t.noise(t.comb(t.m('MULTIPLY',an,7.),t.m('MULTIPLY',r,1.2),0),1.,4,.7); c=t.mix(rays,(.020,.012,.008),(.12,.075,.040)); c=t.mix(t.sstep(.30,.36,r),(.001,.001,.001),c); c=t.mix(t.sstep(.80,1.,r),c,(.006,.005,.005)); finish(t,pbr(t,c,.25,coat=1.,crough=.01),fog=False,fg=1); return m
def headmat():
    m,t=new_mat('fhead'); co=t.n('ShaderNodeTexCoord').outputs['Object']; pd=t.n('ShaderNodeAttribute',attribute_name='pd').outputs['Fac']; pid=t.n('ShaderNodeAttribute',attribute_name='pid').outputs['Fac']; x,y,z=t.sep(co)
    # skin
    n1=t.noise(co,34.,4,.6); n2=t.noise(co,210.,3,.6); v=t.n('ShaderNodeTexVoronoi'); t.put(v.inputs['Vector'],co); t.put(v.inputs['Scale'],900.); por=v.outputs['Distance']; c=t.mix(n1,(.235,.130,.092),(.36,.215,.160)); n3=t.noise(co,9.,3,.6); c=t.mix(t.m('MULTIPLY',t.sstep(.45,.7,n3),.4),c,(.30,.125,.085)); lips=t.m('MULTIPLY',t.m('SUBTRACT',1.,t.sstep(.75,1.15,t.m('SQRT',t.m('ADD',t.m('POWER',t.m('DIVIDE',x,.024),2.),t.m('POWER',t.m('DIVIDE',t.m('SUBTRACT',z,.0015),.0085),2.))))),t.sstep(.075,.09,t.m('MULTIPLY',y,-1.))); c=t.mix(lips,c,(.27,.095,.075)); c=t.mix(t.m('MULTIPLY',t.sstep(.55,.8,n2),.35),c,(.20,.085,.055))
    at=lambda n:t.n('ShaderNodeAttribute',attribute_name=n).outputs['Fac']; c=t.mix(t.m('MULTIPLY',at('scalp'),t.m('ADD',.55,t.m('MULTIPLY',n2,.5))),c,(.018,.013,.012)); c=t.mix(t.m('MULTIPLY',at('brow'),.72),c,(.020,.014,.012)); scar=t.m('SUBTRACT',1.,t.sstep(.0,.0060,pd)); c=t.mix(t.m('MULTIPLY',scar,.65),c,(.26,.055,.045)); n4=t.noise(co,620.,3,.65); bn=t.bump(t.m('ADD',t.m('ADD',t.m('MULTIPLY',por,.9),t.m('MULTIPLY',n2,.8)),t.m('MULTIPLY',n4,.7)),.38,.0010); sk=pbr(t,c,t.m('ADD',.43,t.m('MULTIPLY',n2,.18)),0,normal=bn,sss=.16,spec=.42,coat=.08,crough=.25)
    # metal: brushed titanium, dark seams, scratches, one machined groove
    s1=t.noise(t.v('MULTIPLY',co,(400.,1800.,60.)),1.,3,.6); s2=t.noise(t.v('MULTIPLY',co,(500.,90.,2200.)),1.,2,.5); sc=t.sstep(.70,.74,t.noise(t.v('MULTIPLY',co,(60.,420.,38.)),1.,4,.6,dist=.6)); gr=t.m('SUBTRACT',1.,t.sstep(.0002,.0006,t.m('ABSOLUTE',t.m('ADD',pd,.0068)))); gr2=t.m('SUBTRACT',1.,t.sstep(.0002,.0005,t.m('ABSOLUTE',t.m('SUBTRACT',t.m('FRACT',t.m('MULTIPLY',t.m('ADD',y,t.m('MULTIPLY',z,.35)),62.)),.5)))); grime=t.sstep(.42,.70,t.noise(co,60.,5,.65)); edge=t.m('SUBTRACT',1.,t.sstep(.0004,.0022,t.m('ABSOLUTE',pd)))
    vent=t.m('MULTIPLY',t.m('LESS_THAN',t.m('ABSOLUTE',t.m('SUBTRACT',t.m('FRACT',t.m('MULTIPLY',t.m('ADD',z,t.m('MULTIPLY',y,.6)),230.)),.5)),.24),t.m('MULTIPLY',t.m('LESS_THAN',pd,-.012),t.m('GREATER_THAN',pid,2.5)))
    mc_=t.mix(pid,(.34,.33,.32),(.34,.33,.32)); mc_=t.mix(t.m('MULTIPLY',grime,.6),(.40,.385,.37),(.13,.12,.115)); mc_=t.mix(edge,mc_,(.55,.53,.50)); mc_=t.mix(gr,mc_,(.02,.02,.02)); mc_=t.mix(vent,mc_,(.004,.004,.005))
    h=t.m('SUBTRACT',t.m('SUBTRACT',t.m('MULTIPLY',s1,.12),t.m('MULTIPLY',sc,.35)),t.m('ADD',t.m('MULTIPLY',gr,1.),t.m('MULTIPLY',vent,1.4))); mb=t.bump(h,.7,.0005); me=pbr(t,mc_,t.m('ADD',.09,t.m('ADD',t.m('MULTIPLY',grime,.20),t.m('MULTIPLY',s2,.08))),1.,normal=mb)
    mx=t.n('ShaderNodeMixShader'); t.L(t.m('LESS_THAN',pd,-.0003),mx.inputs[0]); t.L(sk,mx.inputs[1]); t.L(me,mx.inputs[2]); dk=pbr(t,(.004,.003,.003),.6); mx2=t.n('ShaderNodeMixShader'); t.L(t.m('LESS_THAN',t.m('ABSOLUTE',t.m('ADD',pd,.0001)),.00055),mx2.inputs[0]); t.L(mx.outputs[0],mx2.inputs[1]); t.L(dk,mx2.inputs[2]); finish(t,mx2.outputs[0],fog=False,fg=1); return m
if __name__=='__main__':
    s=reset(640,640,20); col=bpy.data.collections.new('FRIENDC'); s.collection.children.link(col); build(col); bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/friend.blend'); print('saved')
