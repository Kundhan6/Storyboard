"""the tower and the garage"""
from shots import *
from dragon import *
import wfx as WX
from shots2 import xray,XRay,segs,digits,crt,COLD,SCR
import os,cv2
PANO=np.array([-150.,0.,6.])
_D={}
def drag(L=760.,**k):
    q=(L,tuple(k.items()))
    if q not in _D: _D[q]=Dragon(L=L,**k)
    return _D[q]
def tower_boxes():
    x,y=1250.,60.; w=104.; return [((x-w/2,y-w*.39,-30),(x+w/2,y+w*.39,1050-95)),((x-w/2+3.,y-w*.51,-30),(x+w*.33,y-w*.21,840)),((x-6-w*.46,y+w*.22,-30),(x-6+w*.46,y+w*.50,672))]
def hidden(P,eye):
    """true where the tower stands between the drone and the lens"""
    h=np.zeros(len(P),bool); d=P-eye; d=np.where(np.abs(d)<1e-6,1e-6,d)
    for lo,hi in tower_boxes():
        a=(np.array(lo)-eye)/d; b=(np.array(hi)-eye)/d; n=np.minimum(a,b).max(1); f=np.maximum(a,b).min(1); h|=(n<f)&(f>0)&(n<.999)
    return h
SC=2.3; HR=126.
def helix(t,L=820.,top=865.,v=62.,k=SC):
    """spine around the tower. head high, body in coils below"""
    s=np.arange(0,L*k+10,4.); circ=2*np.pi*HR; pitch=300.; adv=v*t; th0=-1.35; a=th0+adv/math.hypot(HR,pitch/(2*np.pi))-s/math.hypot(HR,pitch/(2*np.pi)); z=top-s*pitch/math.hypot(circ,pitch); r=HR*(1+.07*np.sin(s*.011+1.)); r=r+0*s
    P=np.stack([1250+np.cos(a)*r*1.06,60+np.sin(a)*r,z+16*np.sin(s*.0065+t*.35)],1); 
    # the neck leaves the tower and looks out over the water
    q=np.clip(1-s/210.,0,1)**2; T=(P[0]-np.array([1250,60,P[0,2]])); T/=np.linalg.norm(T); P+=q[:,None]*(T*34+np.array([0,0,26.])); return P
def tower_dragon(t,jaw=.28,L=820.):
    D=drag(L,ds=1.75,na=40,dense_head=.62); C=helix(t,L); P,c,sz,b,sd,ph,nr=D.place(C/SC,t,jaw+.10*math.sin(t*1.7),jit=.5); bl=c[:,2]>c[:,0]; c=c.copy(); c[bl]*=.12; b=b*(.45+1.1*ph**2); return P*SC,c,sz*SC,b,sd,ph,nr
def draw_dragon(im,ca,cb,eye,t,dt,gain,mir=False,mask=None,off=None,fog=None,jaw=.28,minr=.6,szk=1.,L=820.,tint=1.):
    A=tower_dragon(t-dt/2,jaw,L); B=tower_dragon(t+dt/2,jaw,L); P,c,sz,b,sd,ph,nr=A; b=b*shade(P,nr,eye,.05,.22); v=~hidden(P,eye)
    if off is not None: b=b*off(sd,ph)
    if mir: P=WX.mirror(P); B=(WX.mirror(B[0]),)
    return splat(im,P,B[0],c*(b*tint)[:,None],sz*szk,ca,cb,fog=fog,mask=mask,gain=gain,minr=minr,vis=v)
TF=dict(rho=.0009,H=60.,base=.00028)
def dragon_env(path=ROOT+'/bake/dr_env.exr'):
    """the dragon as light: it burns in the wet road and in her tank"""
    if os.path.exists(path): return path
    W,H=2400,2400; R=lookat((0,0,0),(1,0,.25)); cam=Cam(PANO,R,15.,W=W,H=H); im=np.zeros((H,W,3)); draw_dragon(im,cam,cam,PANO,1.2,.02,14.,fog=TF); im=PO.blur(im.astype(np.float32),2.); h,w=1024,2048; el=(.5-(np.arange(h)+.5)/h)*np.pi; az=(.5-(np.arange(w)+.5)/w)*2*np.pi; D=np.stack([np.cos(el)[:,None]*np.cos(az)[None],np.cos(el)[:,None]*np.sin(az)[None],np.repeat(np.sin(el)[:,None],w,1)],-1); q=D@R; d=-q[...,2]; x=np.where(d>.05,W/2+q[...,0]/np.maximum(d,.05)*cam.fp,-9); y=np.where(d>.05,H/2-q[...,1]/np.maximum(d,.05)*cam.fp,-9); o=cv2.remap(im,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderValue=(0,0,0))
    import OpenEXR; OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':np.ascontiguousarray(o.astype(np.float32))}).write(path); return path
def env_add(path,gain):
    """add a light-only layer to the world (the lens does not see it, the wet things do)"""
    w=bpy.context.scene.world; t=NT(w.node_tree); b=[n for n in t.N if n.type=='BACKGROUND'][0]; c0=b.inputs[0].links[0].from_socket; e=t.n('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(path); e.image.colorspace_settings.name='Linear Rec.709'; lp=t.n('ShaderNodeLightPath'); k=t.n('ShaderNodeValue'); k.name='envgain'; k.outputs[0].default_value=gain; q=t.v('SCALE',e.outputs[0],sc=t.m('MULTIPLY',k.outputs[0],t.m('SUBTRACT',1.,lp.outputs['Is Camera Ray']))); t.L(t.mix(1.,c0,q,'ADD'),b.inputs[0])
def all_fg(v=1.):
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type=='OUTPUT_AOV': 
                    for l in list(n.inputs['Value'].links): m.node_tree.links.remove(l)
                    n.inputs['Value'].default_value=v
def tower_mask(cam,q=4):
    H,W=cam.H//q,cam.W//q; x,y=np.meshgrid((np.arange(W)*q+q/2-cam.W/2)/cam.fp,-(np.arange(H)*q+q/2-cam.H/2)/cam.fp); D=np.stack([x,y,-np.ones_like(x)],-1).reshape(-1,3)@cam.rot.T; return cv2.GaussianBlur(cv2.resize(hidden(cam.loc+D*6000.,cam.loc).reshape(H,W).astype(np.float32),(cam.W,cam.H),interpolation=cv2.INTER_LINEAR),(0,0),1.2)
def dragon_layer(cam,ca,cb,eye,t,dt,gain,k=.16,**kw):
    """drones + their light on the black glass"""
    d=np.zeros((cam.H,cam.W,3)); draw_dragon(d,ca,cb,eye,t,dt,gain,**kw); m=kw.get('mask'); f=d.astype(np.float32); g=PO.blur(f,cam.fp*18./1400)*.6+PO.blur(f,cam.fp*55./1400)*.9; tm=tower_mask(cam)[...,None]; y=np.arange(cam.H)[:,None,None]; g=g*tm*k*np.array([1.,.55,.5]); air=PO.blur(f,cam.fp*70./1400)*.10*np.array([1.,.6,.7]); g=g+air
    return d+(g*m[...,None] if m is not None else g)
def traffic(im,cam,f,n=70,seed=6,mask=None,gain=1.):
    """flying traffic: thin threads of light between the towers"""
    r=RNG(seed); q=r.random((n,6)); lane=(q[:,0]*7).astype(int); y0=np.array([-420,-260,-130,150,330,520,-600])[lane]; z=np.array([120,210,170,240,140,330,280])[lane]+q[:,1]*9; x=520+((q[:,2]*1700+f*(1.6+.8*q[:,3])*np.where(lane%2,1,-1))%1700); P=np.stack([x,y0+20*np.sin(x*.004+lane),z],1); c=np.where((lane%2)[:,None],np.array([1.,.05,.02]),np.array([.8,.9,1.]))*(.5+q[:,4])[:,None]; return splat(im,P,P+np.array([.5,0,0]),c*(~hidden(P,cam.loc))[:,None],1.3,cam,cam,fog=TF,mask=mask,gain=7.*gain,minr=.6)
class S05(Road):
    """crane up from her tail lamp: the tower, and the thing that lives on it"""
    n=112; fstop=None; v=2.4; x0=-690.; hlp=1500.
    def camf(s,f):
        k=ease(8,92,f); c=np.array([s.bx(f)-5.6-3.9*k,.95-.75*k+.02*nz(f,1,.3),.60+.14*k+.01*nz(f,1,.8)]); p=math.radians(3.5+12.7*k); return dict(loc=c,tar=c+np.array([math.cos(p),.018-.004*k,math.sin(p)]),lens=20.5,roll=.03*(1-k),focus=8.)
    def build(s,S): Road.build(s,S,cars=6); env_add(dragon_env(),1.0)
    def extra(s,S): bridge(s.M,0.,False); roadmesh('r9',75.2,900,s.M); all_fg()
    def fx(s,im,fg,f,ca,cb):
        m=1-np.clip(fg,0,1); vc=lambda k:Cam(PANO,k.rot,k.lens); a,b=vc(ca),vc(cb); traffic(im,vc(s.cm),f,mask=m,gain=.7); t=1.2+f/24.; im+=dragon_layer(vc(s.cm),a,b,PANO,t,s.shutter/24.,2.2,mask=m,fog=TF,minr=.58)
        P,v,al,q=s.spray(f,3200); d=s.shutter/2; cp=np.array(s.camf(f)['loc']); dc=np.linalg.norm(P-cp,axis=1); al=al*np.clip((dc-2.6)/2.,0,1); splat(im,P-v*.5*d,P+v*.5*d,np.where((q<.5)[:,None],TAIL*.30,HEAD*.16)*(al**2.2)[:,None],.0030,ca,cb,minr=.5,gain=.62)
        return glow(im,s.cm,s.B(f,(-1.03,0,1.03)),TAIL,.12,.30)
    def finishk(s,f): return dict(exp=1.66,bloom=.19,contrast=1.17)
class S30(Shot):
    """close on the tower. eye to eye with the formation, real scale"""
    n=66; fstop=None; res=(1920,804); spp=26; static=True
    def camf(s,f): return dict(loc=np.array([905.,-172.,300.]),tar=np.array([1212.,34.,800.]),lens=26.*(1+.05*f/66),roll=-.06)
    def build(s,S):
        from world import full_city; M,c=full_city(maxl=30,near=(900,0)); water(M); setfog(zcam=300.); s.M=M
        for th,z in((-2.4,700),(2.5,560),(-2.3,420),(3.0,820)): l=light('POINT',(1250+math.cos(th)*150,60+math.sin(th)*150,z),(1.,.028,.012),2.6e6,24.); l.visible_glossy=False; l.data.cycles.max_bounces=0 if hasattr(l.data.cycles,'max_bounces') else 0
    def fx(s,im,fg,f,ca,cb):
        L=s.camf(f)['loc']; traffic(im,s.cm,f+40,gain=.5); t=-2.75+f/24.; return im+dragon_layer(s.cm,ca,cb,L,t,s.shutter/24.,4.4,k=.07,fog=TF,minr=.6,szk=1.15,jaw=.42)
    def finishk(s,f): return dict(exp=1.66,bloom=.19,contrast=1.17)
class S10(Shot):
    """he turns it off. from the tail up, the dragon stops existing. only the black tower is left"""
    n=92; fstop=None; res=(1920,804); spp=26; static=True
    def camf(s,f): return dict(loc=np.array([-300.,74.,-13.]),tar=np.array([1250.,50.,362.]),lens=21.*(1+.045*f/92),roll=0.)
    def build(s,S):
        from world import full_city; M,c=full_city(maxl=40,near=(500,-200)); w=water(M); bridge(M,0.,True); setfog(zcam=-13.,amount=.62); s.M=M
        n=[n for n in M['water'].node_tree.nodes if n.type=='OUTPUT_AOV'][0]; n.inputs['Value'].default_value=1.
    def off(s,f): fr=2000-2400*ease(14,74,f); return lambda sd,ph:np.where(sd*SC+(ph-.5)*110>fr,0.,1.)*np.where(np.abs(sd*SC+(ph-.5)*110-fr)<16,2.6,1.)
    def fx(s,im,fg,f,ca,cb):
        L=s.camf(f)['loc']; im=WX.citywater(im,s.cm,fg*0,f/24.,k=1.7,slope=.15,mask=fg); traffic(im,s.cm,f+140,gain=.6); t=3.6+f/24.*.8; im=im+dragon_layer(s.cm,ca,cb,L,t,s.shutter/24.,2.6,k=.10,fog=TF,minr=.6,off=s.off(f),mask=1-fg); r=np.zeros((im.shape[0]*3,im.shape[1],3)); draw_dragon(r,ca.tall(3),cb.tall(3),L,t,s.shutter/24.,3.4,mir=True,fog=TF,minr=.8,off=s.off(f)); im=im+WX.reflect(r,s.cm,f/24.,fg,slope=.13,k=2.6,n=15); return WX.lowfog(im,s.cm,fg*0,f/24.,up=34.,dn=30.,k=.62)
    def finishk(s,f): return dict(exp=1.66,bloom=.19,contrast=1.17)
REG={k[1:]:v for k,v in list(globals().items()) if k[0]=='S' and k[1:3].isdigit() and isinstance(v,type) and v.__module__==__name__}
if __name__=='__main__': dragon_env(); print('env ok')
