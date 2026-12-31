from city import *
v=sys.argv[1]; s=reset(720,302,16); M=mats(); c=City(M); rg=np.random.default_rng(3); voss(c,rg); skyline(c); c.build(); water(M); lights(c,26,(400,0))
light('POINT',(VT[0]-VW-60,VT[1]-100,500),(1,.05,.02),6e7,60.).visible_glossy=False; setfog(zcam=6.)
# bridge
def leaf(sg,ang):
    P,lamps=truss_leaf(75.); o=mesh('leaf',*join(P),M['struct'],smooth=False); r=roadmesh('lr',0,75,M); r.location.z=.012; e=empty('hinge',(sg*75,0,0)); e.rotation_euler=(0,-math.radians(ang),0) if sg<0 else (0,-math.radians(ang),math.pi); o.parent=e; r.parent=e; 
    l=mesh('lamps',*join([box(q,(.5,.35,.12)) for q in lamps]),M['lamp'],smooth=False); l.parent=e; return e
leaf(-1,22); leaf(1,22)
P=[]; 
for sg in(-1,1):
    for x in(-81,81): P+=pylon(x,sg)
mesh('pyl',*join(P),M['struct'],smooth=False); roadmesh('r0',-1500,-75,M); roadmesh('r1',75,900,M); mesh('rails',*join(rails(-1500,-75)+rails(75,900)+[box((-787,0,-1.2),(1425,27,2.2)),box((487,0,-1.2),(825,27,2.2))]+[box((x,sy*7,-16),(4,3,30)) for x in list(range(-1480,-90,60))+list(range(120,900,60)) for sy in(-1,1)]),M['struct'],smooth=False)
C={'side':((-60,-330,2),(10,60,42),35),'road':((-190,-3,1.1),(0,1,14),28),'ahead':((-160,-150,6),(700,30,170),30)}[v]
setfog(zcam=C[0][2]); camera(*C); s.view_settings.exposure=1.2; t=time.time(); render(ROOT+f'/out/city_{v}.png'); print(v,'T',time.time()-t)
