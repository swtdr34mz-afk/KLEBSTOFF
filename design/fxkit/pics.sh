# pics.sh out.png slug...: easy and PRO of each, side by side
o=$1; shift; cd /tmp; l=""; for s in "$@"; do for p in 0 1; do echo -n "$s $p: "; xvfb-run -a /tmp/fs/$s/FxShot s_${s}_$p.png 1 1 $p | grep -v first | tr '\n' ' '; echo; done; done
python3 - $o "$@" <<'P'
import cv2,numpy as np,sys
r=[np.hstack([cv2.resize(cv2.imread(f'/tmp/s_{s}_{p}.png'),(880,481),interpolation=cv2.INTER_AREA) for p in (0,1)]) for s in sys.argv[2:]]
cv2.imwrite(sys.argv[1],np.vstack(r))
P
