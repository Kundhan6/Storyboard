import cv2,numpy as np,sys,os
f=[a for a in sys.argv[2:] if os.path.exists(a)]; ims=[cv2.imread(a) for a in f]; w=min(i.shape[1] for i in ims); cv2.imwrite(sys.argv[1],np.vstack([cv2.resize(i,(w,int(i.shape[0]*w/i.shape[1])),interpolation=cv2.INTER_AREA) for i in ims])); print(f)
