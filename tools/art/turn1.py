# matte of one sharpened view: turn1.py who view x0 y0 x1 y1
import sys,cv2,numpy as np
from seg import seg
k,v=sys.argv[1:3];im=cv2.imread(f'src/turn/{k}_{v}.png').astype('f4');H,W=im.shape[:2]
o=cv2.imread(f'src/sheets/{k}.png');a,b,c,d=map(int,sys.argv[3:7]);lz=cv2.resize(o[b:d,a:c],(W,H),interpolation=cv2.INTER_LANCZOS4).astype('f4')
im=im*.5+lz*.5 # keep the painting's own eyes: the sharpener alone makes them stare
pad=np.full((H+160,int(W*1.8),3),im[8:60,8:60].mean((0,1)),'f4');x=(pad.shape[1]-W)//2;pad[80:80+H,x:x+W]=im
m=seg(pad.clip(0,255).astype('u1'))[80:80+H,x:x+W]
cv2.imwrite(f'src/turn/{k}_{v}_c.png',np.dstack([im,m*255]).clip(0,255).astype('u1'))
