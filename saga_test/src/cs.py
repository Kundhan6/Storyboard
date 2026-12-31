"""cs.py ID [step] [cols]: contact sheet of finished frames, to judge motion"""
import cv2,sys,glob,numpy as np
i=sys.argv[1]; st=int(sys.argv[2]); c=int(sys.argv[3]) if len(sys.argv)>3 else 3; F=sorted(glob.glob(f'frames/{i}/*.png'))[::st]; a=[cv2.resize(cv2.imread(f),(640,268),interpolation=cv2.INTER_AREA) for f in F]
while len(a)%c: a.append(a[0]*0)
cv2.imwrite('out/a.jpg',np.vstack([np.hstack(a[k:k+c]) for k in range(0,len(a),c)]),[1,88])
