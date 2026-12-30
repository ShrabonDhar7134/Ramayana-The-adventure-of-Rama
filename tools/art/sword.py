# cuts Ravana's sword clean of the cloth and hand around it
import cv2,numpy as np
from sky12 import poly,save
im=cv2.imread('src/turn/ravana_sword_raw.webp',-1);H,W=im.shape[:2];q=lambda P:[(x/4.5,y/4.5) for x,y in P]
blade=q([(700,390),(730,400),(765,428),(830,492),(880,515),(990,605)])+[(240,150),(270,172),(300,195),(345,222),(362,227),(382,246),(430,275),(480,288),(440,301),(400,302),(350,291),(300,266),(250,228)]+q([(990,845),(860,742),(790,692),(705,670),(692,626),(600,566),(640,500)])
guard=q([(640,372),(655,312),(700,264),(755,240),(800,252),(812,300),(775,308),(740,282),(712,330),(700,385),(722,440),(750,502),(830,545),(882,632),(850,640),(790,620),(700,550),(640,515),(600,520),(562,580),(545,640),(580,685),(530,705),(490,680),(487,615),(520,562),(560,505),(625,470),(655,430)])
grip=q([(68,84),(110,84),(240,160),(660,410),(620,490),(190,235),(130,180)])
m=np.zeros((H,W),'f4')
f=im[...,:3].astype('f4');g=poly(im.shape,grip,b=.6);l=cv2.GaussianBlur(f.mean(2),(0,0),1.2);yy,xx=np.mgrid[:H,:W];band=.82+.30*np.sin((xx*.86+yy*.5)*.85);leather=np.dstack([band*30,band*52,band*96])*(.75+l[...,None]/190);k=g*(xx>48);f=f*(1-k[...,None])+leather*k[...,None]
for p in(blade,guard,grip):m=np.maximum(m,poly(im.shape,p,b=.6))
h=cv2.cvtColor(im[...,:3],cv2.COLOR_BGR2HSV);red=((h[...,1]>62)&((h[...,0]<9)|(h[...,0]>160)|(xx>205))&(xx>158)).astype('f4');red=cv2.morphologyEx(red,cv2.MORPH_OPEN,np.ones((2,2)));red*=1-poly(im.shape,guard,b=.6)*(xx<200);red=cv2.dilate(red,np.ones((3,3)));m*=1-cv2.GaussianBlur(red,(0,0),.6)
o=np.dstack([f,m*im[...,3]]).clip(0,255).astype('u1');cv2.imwrite('/home/user/g2/web/art/ravana_prop.webp',o,[cv2.IMWRITE_WEBP_QUALITY,92]);b=o[...,3:]/255.;cv2.imwrite('/tmp/rp.png',cv2.resize((o[...,:3]*b+np.array([80,122,90])*(1-b)).astype('u1'),None,fx=2,fy=2))
