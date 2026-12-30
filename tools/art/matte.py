# cuts one sharpened view out of its grey background: matte.py who view
import sys,cv2,numpy as np
from seg import seg
k,v=sys.argv[1:3];im=cv2.imread(f'src/turn/{k}_{v}.png').astype('f4');H,W=im.shape[:2];p=np.full((H+80,max(int(W*1.5),W+80),3),np.median(im[4:40],(0,1)),'f4');x=(p.shape[1]-W)//2;p[40:40+H,x:x+W]=im
m=seg(p.clip(0,255).astype('u1'))[40:40+H,x:x+W];cv2.imwrite(f'src/turn/{k}_{v}_c.png',np.dstack([im,m*255]).clip(0,255).astype('u1'));print('matte',k,v,flush=True)
