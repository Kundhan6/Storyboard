cd /tmp/claude-0/s/470096366369/scratchpad; L=""; for j in "$@"; do set -- $j; id=$1; shift; for f in $*; do L="$L test/$id/$(printf %04d $f).png"; done; done; venv/bin/python src/stack.py out/a.png $L >/dev/null; venv/bin/python -c "
import cv2; a=cv2.imread('out/a.png'); w=${W:-1100}; cv2.imwrite('out/a.jpg',cv2.resize(a,(w,a.shape[0]*w//a.shape[1]),interpolation=cv2.INTER_AREA),[1,90])"
