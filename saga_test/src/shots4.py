"""the garage"""
from garage import *
from shots import *
def hoodies():
    a=cloth('ha',(.014,.015,.019)); b=cloth('hb',(.022,.010,.009)); c=cloth('hc',(.012,.015,.014)); d=cloth('hd',(.012,.013,.017)); F=figure
    # A leans on the back of the chair, hood up
    F('A',dict(hip=(.98,-1.05,.90),chest=(.80,-.86,1.28),neck=(.70,-.76,1.46),head=(.62,-.68,1.60),shL=(.58,-.72,1.39),shR=(.95,-.86,1.38),elL=(.44,-.52,1.20),elR=(.92,-.52,1.16),wrL=(.22,-.52,1.24),wrR=(.62,-.34,1.12),face=(-.42,1,-.15)),a,True,2)
    # B stands left, beanie
    F('B',dict(hip=(-1.02,-.86,.95),chest=(-.98,-.80,1.40),neck=(-.95,-.77,1.57),head=(-.92,-.74,1.73),shL=(-1.17,-.76,1.49),shR=(-.77,-.84,1.49),elL=(-1.24,-.56,1.24),elR=(-.70,-.62,1.24),wrL=(-1.00,-.44,1.22),wrR=(-.98,-.42,1.28),face=(.35,1,-.1)),b,False,3)
    # C further back at the right, tall, headphones
    F('C',dict(hip=(1.50,-.30,1.0),chest=(1.44,-.22,1.48),neck=(1.40,-.16,1.65),head=(1.36,-.11,1.81),shL=(1.23,-.14,1.57),shR=(1.63,-.26,1.57),elL=(1.16,.06,1.30),elR=(1.70,-.06,1.30),wrL=(1.36,.18,1.28),wrR=(1.44,.16,1.34),face=(-.5,1,-.1)),c,False,5)
    # D sits on a crate left of the chair, hood up
    F('D',dict(hip=(-.72,-.02,.62),chest=(-.66,.06,1.02),neck=(-.62,.11,1.17),head=(-.58,.16,1.31),shL=(-.84,.10,1.11),shR=(-.46,.02,1.11),elL=(-.84,.30,.90),elR=(-.42,.26,.92),wrL=(-.60,.38,.86),wrR=(-.36,.40,.86),face=(.35,1,.1)),d,True,7)
    be=cloth('bean',(.030,.012,.008),.8)
    for n,h_,yaw in(('B',(-.92,-.74,1.73),math.pi-.34),('C',(1.36,-.11,1.81),math.pi+.46)):
        o=plain((h_[0],h_[1],h_[2]-.045),yaw,.06)
        if n=='B':
            v,f=mc(lambda X,Y,Z:np.maximum((np.sqrt((X/.092)**2+((Y-.012)/.116)**2+((Z-.02)/.128)**2)-1)*.1,-(Z-.030-.35*np.clip(-Y,-.2,1)*.5))+.0010*np.sin(np.arctan2(Y,X)*60),(-.13,.13,-.15,.16,-.05,.19),.004); q=mesh('beanie',v,f,be); q.location=(h_[0],h_[1],h_[2]+.022); q.rotation_euler=(0,0,yaw)
        else:
            t=np.linspace(0,np.pi,30); v,f=tube(np.stack([np.cos(t)*.092,t*0+.012,np.sin(t)*.135+.035],1),.010,10); P=[(v,f)]
            for sx in(-1,1): vv,ff=lathe([(0,-.018),(.040,-.018),(.046,-.008),(.046,.012),(.036,.018),(0,.018)],30); vv=vv[:,[1,0,2]]*np.array([sx,1,1]); P.append((vv+np.array([sx*.092,.012,.052]),ff))
            q=mesh('phones',*join(P),simple('phon',(.02,.02,.022),.3,.3,coat=.5)); q.location=(h_[0],h_[1],h_[2]-.045); q.rotation_euler=(0,0,yaw)
def chair():
    m=simple('chair',(.012,.012,.014),.48,coat=.15); r=simple('chairr',(.12,.010,.008),.45)
    def back(X,Y,Z): w=.235-.06*np.clip((Z-1.05)/.25,0,1)-.03*np.clip((.75-Z)/.2,0,1); y=-.665-.10*(Z-.8)-.06*(X/.24)**2*-1; return np.maximum(np.maximum(np.abs(X)-w,np.abs(Y-y)-.040),np.abs(Z-.90)-.36)-.018+.004*np.cos(X*70)*(np.abs(X)<.12)
    v,f=mc(back,(-.30,.30,-.86,-.52,.48,1.32),.010); mesh('cb',v,f,m); mesh('cs',*join([box((0,-.42,.50),(.52,.50,.09)),box((0,-.42,.25),(.06,.06,.45))]+[beam((0,-.42,.06),(.32*math.cos(a),-.42+.32*math.sin(a),.05),.05,.03) for a in np.arange(5)*1.257]+[box((sx*.30,-.40,.70),(.07,.30,.03)) for sx in(-1,1)]),m,smooth=False); mesh('cst',*join([tube([(sx*.17,-.715-.10*(z-.8),z) for z in np.linspace(.6,1.2,14)],.008,8) for sx in(-1,1)]),r)
class S06(Shot):
    """cold noodles in the foreground, then the lens finds him: a black shape in front of a dragon of numbers"""
    n=74; fstop=1.7; ratio=1.5; spp=22; shutter=.5
    NB=np.array([-.285,-2.34,1.335])
    def camf(s,f):
        k=ease(-10,86,f); c=np.array([-.10+.10*k,-3.00+.16*k,1.455]); t=np.array([.0+.03*k,.8,1.435]); fo=ease(20,44,f); d1=float(np.linalg.norm(s.NB+np.array([0,.02,.01])-c)); d2=2.52-.12*k; return dict(loc=c,tar=t,lens=36.,roll=.012,focus=math.exp(math.log(d1)*(1-fo)+math.log(d2)*fo))
    def build(s,S):
        SIMPLEFOG[0]=True; room(monitor(ROOT+'/mon/A_0000.exr',0,900.),7.); setfog(amount=16.,fogstr=.50); chair(); hoodies()
        friend((-.015,-.40,1.335),math.pi-.42,.05,0.); figure('F',dict(hip=(0,-.48,.60),chest=(0,-.44,1.03),neck=(0,-.42,1.17),head=(0,-.40,1.33),shL=(-.21,-.42,1.12),shR=(.21,-.42,1.12),elL=(-.32,-.10,.90),elR=(.32,-.10,.90),wrL=(-.12,.22,.83),wrR=(.13,.22,.83),face=(0,1,0)),cloth('hf',(.018,.019,.022)),False,11)
        # the noodles stand on a stack of cases
        x,y,z=s.NB; st=bpy.data.materials['gsteel']; mesh('case',*box((x+.03,y+.06,z-.12),(.46,.36,.14)),st,smooth=False); mesh('case2',*box((x,y+.05,z-.55),(.52,.40,.70)),bpy.data.materials['gplast'],smooth=False); prop('russian_food_cans_01',(x-.15,y+.13,z-.05),.4,1.5)
        m,t=new_mat('bowl'); co=t.n('ShaderNodeTexCoord').outputs['Object']; cz=t.sep(co)[2]; an=t.m('ARCTAN2',t.sep(co)[1],t.sep(co)[0]); pat=t.m('MULTIPLY',t.m('GREATER_THAN',t.m('SINE',t.m('MULTIPLY',an,18.)),.0),t.m('MULTIPLY',t.m('GREATER_THAN',cz,.030),t.m('LESS_THAN',cz,.040))); kit.finish(t,pbr(t,t.mix(pat,(.30,.29,.27),(.22,.018,.012)),.16,0,coat=.8),fog=False)
        v,f=lathe([(.030,-.052),(.034,-.045),(.052,-.038),(.078,-.012),(.094,.020),(.098,.046),(.0945,.047),(.090,.022),(.072,-.008),(.04,-.030),(0,-.032)],64); o=mesh('bowlo',v[:,[0,2,1]],[q[::-1] for q in f],m); o.location=(x,y,z)
        v,f=lathe([(0,0),(.086,0)],48); br=mesh('broth',v[:,[0,2,1]],f,simple('broth',(.050,.020,.007),.06,coat=1.,fog=False)); br.location=(x,y,z+.016)
        nm,t=new_mat('nood'); kit.finish(t,pbr(t,(.62,.40,.17),.26,0,sss=.3,coat=.5,crough=.12),fog=False); mesh('noodles',*join([noodles((x,y,z+.018)),noodles((x,y+.004,z+.036),.078,80,5),noodles((x+.006,y+.006,z+.050),.056,60,6),noodles((x+.004,y+.008,z+.062),.034,34,7)]),nm); mesh('chop',*join([tube([(x-.02+dx,y-.02,z+.050),(x+.125+dx*.4,y+.075,z+.118)],[.0030,.0042],10) for dx in(0,.014)]),simple('chop',(.11,.012,.008),.3,coat=.7,fog=False)); mesh('egg',*(lambda q:(q[0][:,[0,2,1]]*np.array([1,.8,1])+np.array([x+.034,y-.010,z+.033]),[w[::-1] for w in q[1]]))(lathe([(0,.010),(.018,.008),(.026,0),(.018,-.008),(0,-.010)],32)),simple('egg',(.70,.62,.50),.22,sss=.4,coat=.5,fog=False))
        light('AREA',(2.45,.55,1.95),(1.,.07,.03),26.,.35,target=(.7,-.9,1.4)); light('AREA',(-2.45,.45,2.1),(1.,.24,.05),17.,.35,target=(-.9,-.9,1.4)); light('AREA',(0,.55,2.75),(.35,.62,1.),26.,1.2,size_y=.4,target=(0,-.8,1.3)); light('AREA',(-.95,-2.0,1.95),(1.,.52,.22),1.3,.12,target=(x,y,z)); light('AREA',(.5,-1.7,1.7),(.4,.7,1.),1.6,.25,target=(x,y,z))
        s.img=[n for n in bpy.data.materials['MAIN'].node_tree.nodes if n.name=='scr'][0]
    def per(s,S,f): p=monitor(ROOT+f'/mon/A_{f:04d}.exr',f,900.); s.img.image.filepath=p; s.img.image.reload()
    def finishk(s,f): return dict(exp=1.5,bloom=.20,contrast=1.10)
class S07(Shot):
    """extreme close. the light of the screen slides over the metal. then it turns red"""
    n=70; fstop=2.8; ratio=1.5; spp=22
    def camf(s,f): k=f/70.; a=math.radians(-47+9*k); r=.56-.05*k; t=np.array([-.034+.008*k,-.062,.050]); c=t+np.array([math.sin(a)*r,-math.cos(a)*r,.012+.018*k]); e=np.array([-.0325,-.101,.0725]); return dict(loc=c,tar=t,lens=88.,roll=-.035,focus=float(np.linalg.norm(np.array([-.045,-.088,.062])-c)))
    def fr(s,f): return 400-470*ease(24,66,f)
    def build(s,S):
        SIMPLEFOG[0]=True; kit.world(); w=bpy.context.scene.world; b=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; [w.node_tree.links.remove(l) for l in list(b.inputs[0].links)]; b.inputs[0].default_value=(.003,.005,.010,1); setfog(amount=30.,fogstr=.45)
        r=friend((0,0,0),0.); S.anim(r,lambda f:((0,0,0),(.012*math.sin(f*.05),0,.02*math.sin(f*.035+1.))),0,s.n)
        s.sm=scrmat('MAIN',monitor(ROOT+'/mon/B_0000.exr',0,900.),.62,glo=9.); o=panel('main',(.02,-.62,.09),1.05,.4375,math.pi,0,s.sm); [setattr(q,'visible_camera',False) for q in bpy.data.objects if q.name.startswith('main')]; s.pan=o
        S.anim(o,lambda f:((-.10+.20*f/70.,0,0),(0,0,0)),0,s.n); o2=panel('refl',(-.56,.22,.05),1.0,.42,1.10,0,s.sm); [(setattr(q,'visible_camera',False),setattr(q,'visible_diffuse',False),setattr(q,'visible_shadow',False)) for q in bpy.data.objects if q.name.startswith('refl')]; S.anim(o2,lambda f:((.10-.22*f/70.,.05-.10*f/70.,-.10+.16*f/70.),(0,0,0)),0,s.n)
        gp=bpy.data.materials['gplast']; figure('A',dict(hip=(.30,.75,-.55),chest=(.26,.62,-.15),neck=(.23,.55,.0),head=(.20,.48,.13),shL=(.44,.58,-.06),shR=(.06,.58,-.06),elL=(.52,.40,-.28),elR=(-.02,.4,-.28),wrL=(.4,.25,-.3),wrR=(.1,.25,-.3),face=(-.1,-1,-.1)),cloth('ha',(.05,.052,.065)),True,2,h=.016)
        figure('B',dict(hip=(.85,.95,-.55),chest=(.80,.85,-.05),neck=(.78,.82,.12),head=(.76,.78,.27),shL=(1.0,.82,.05),shR=(.6,.82,.05),elL=(1.05,.7,-.2),elR=(.55,.7,-.2),wrL=(.85,.6,-.2),wrR=(.7,.6,-.2),face=(-.3,-1,-.1)),cloth('hb',(.10,.03,.028)),True,3,h=.016)
        figure('F',dict(hip=(0,.10,-.72),chest=(0,.06,-.34),neck=(0,.03,-.205),head=(0,0,0),shL=(.20,.05,-.26),shR=(-.20,.05,-.26),elL=(.3,-.2,-.45),elR=(-.3,-.2,-.45),wrL=(.1,-.45,-.45),wrR=(-.1,-.45,-.45),face=(0,-1,0)),cloth('hf',(.03,.032,.038)),False,11,h=.012)
        g=RNG(5); 
        for c,k in(((1.,.05,.02),22),((.12,.8,1.),26),((1.,.40,.06),12)): mesh('bk',*join([box((g.uniform(-.6,3.0),g.uniform(1.4,2.6),g.uniform(-.6,1.0)),(.012,.012,.012)) for _ in range(k)]),emis('bk%d'%k,c,14.,fog=False),smooth=False)
        light('AREA',(.75,.55,.42),(1.,.10,.03),2.6,.22,target=(0,0,.03)); light('AREA',(-.62,.52,.35),(.35,.62,1.),1.4,.22,target=(-.02,0,.05)); light('AREA',(.6,1.6,1.),(.4,.6,1.),10.,.5,target=(.4,.7,0)); s.img=[n for n in s.sm.node_tree.nodes if n.name=='scr'][0]
    def per(s,S,f): p=monitor(ROOT+f'/mon/B_{f:04d}.exr',f*2.2,s.fr(f)); s.img.image.filepath=p; s.img.image.reload()
    def finishk(s,f): return dict(exp=1.45,bloom=.16,contrast=1.12)
REG={k[1:]:v for k,v in list(globals().items()) if k[0]=='S' and k[1:3].isdigit() and isinstance(v,type) and v.__module__==__name__}
