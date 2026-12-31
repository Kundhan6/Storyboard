import sys,time; sys.path.insert(0,'src')
from dragon import *; from post import *
D=Dragon(); print('drones',len(D.body)+len(D.head)+sum(q['n'] for q in D.str))
out=[]
def shot(C,loc,tar,lens,jaw,gain,f=None,focus=50,up=(0,0,1.),fog=dict(rho=.0011),bg=.015,t=1.):
    im=np.zeros((FH,FW,3),np.float32)+np.array([.4,.6,1.])*bg; im=im.astype(np.float64); cam=Cam(loc,lookat(loc,tar),lens,f,focus); P,c,sz,b,sd,ph,nr=D.place(C,t,jaw,up); b=b*shade(P,nr,np.array(loc)); t0=time.time(); splat(im,P,P+np.array([.3,0,0]),c*b[:,None],sz,cam,cam,fog=fog,gain=gain); print('splat',time.time()-t0); out.append(finish(im,1,'01'))
# 3/4 view of the head
C=path([(0,0,0),(-40,8,6),(-90,30,30),(-150,20,60),(-230,-40,50),(-330,-60,20),(-430,0,40),(-560,60,60),(-760,40,40)])
shot(C,(75,-52,10),(-8,4,4),35,.30,1.1)
shot(C,(95,3,-3),(0,0,0),40,.62,1.1)
shot(C,(-150,-420,90),(-250,0,30),40,.35,1.3)
cv2.imwrite('out/dr.png',cv2.resize(np.vstack(out),(1100,int(1100*FH*3/FW)),interpolation=cv2.INTER_AREA))
