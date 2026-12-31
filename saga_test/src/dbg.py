import sys; sys.path.insert(0,'src'); import numpy as np,post as PO,wfx as WX,glob
from allshots import *
import allshots; sh=allshots.REG['12']() if hasattr(allshots,'REG') else None
im,fg=PO.load('plates/12/0050.exr'); print(im.shape,fg.shape,'fg water',np.percentile(fg[720:800],[5,50,95]),'fg city',np.percentile(fg[560:690],[5,50,95]))
for n,(y,x) in dict(purple=(620,640),red=(620,1135),blue=(500,925),green=(260,1225),water=(740,925),orange=(480,1832)).items(): print(n,im[y-4:y+4,x-4:x+4].mean((0,1)).round(4))
sh.cm=sh.camstate(50); fgg=fg if fg.ndim==2 else fg[...,0]; o=WX.citywater(im,sh.cm,fg,2.)-im; print('horizon',WX.horizon(sh.cm),'added max',o.max(),'mean in water',o[720:800].mean((0,1)))
