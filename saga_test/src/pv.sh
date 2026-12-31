#!/bin/bash
# pv.sh blend w h view view...   renders views in parallel and stacks them
cd /tmp/claude-0/s/470096366369/scratchpad; b=$1; w=$2; h=$3; shift 3
rm -f out/bk*.png; for v in "$@"; do venv/bin/python src/bikeview.py $v $w $h $b 2>&1 | grep -i ' error\|Error' & done; wait
venv/bin/python -c "
import cv2,numpy as np,sys
cv2.imwrite('out/bk.png',np.vstack([cv2.imread(f'out/bk_{v}.png') for v in sys.argv[1:]]))" "$@"
