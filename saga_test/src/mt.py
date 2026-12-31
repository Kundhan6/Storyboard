import sys; sys.path.insert(0,'/tmp/claude-0/s/470096366369/scratchpad/src')
import bpy; from garage import *
import OpenEXR
p=monitor(ROOT+'/mon/T_0.exr',10,900.); a=np.array(OpenEXR.File(p).channels()['RGB'].pixels); print(a.shape,a.max(),np.percentile(a,[50,90,99])); cv2.imwrite(ROOT+'/out/m.png',(np.clip(a/(1+a*.5),0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1])
