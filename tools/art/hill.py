# Scene 13: the open valley without the string of flags, and the bundle Sita ties
import cv2,numpy as np
from inpaint import lama
from sky12 import poly
im=cv2.imread('src/hanuman_bg.png');k=2688/1200
m=np.zeros(im.shape[:2],'f4')
P=[(0,345),(40,372),(80,395),(120,420),(160,442),(200,455),(232,458)]
for a,b in zip(P,P[1:]):cv2.line(m,tuple(int(v*k) for v in a),tuple(int(v*k) for v in b),1,14)
for x,y in [(10,362),(24,376),(43,382),(61,388),(97,408),(112,424),(130,434),(150,444),(170,453),(192,457),(210,458)]:cv2.ellipse(m,(int(x*k),int((y+4)*k)),(26,30),0,0,360,1,-1)
c=np.s_[640:1160,0:640];y=im.copy();y[c]=lama(im[c],m[c],.6)
y=cv2.resize(y,(1920,1080),interpolation=cv2.INTER_AREA);cv2.imwrite('../g2/web/art/bg_hill.webp',y,[cv2.IMWRITE_WEBP_QUALITY,88]);cv2.imwrite('/tmp/hill.png',y)
d=cv2.GaussianBlur(cv2.resize(np.load('src/hanuman_d.npy'),(1920,1080)),(0,0),7);a=cv2.resize(np.dstack([d*0,d*0,d]),(320,180),interpolation=cv2.INTER_AREA);cv2.imwrite('../g2/web/art/bg_hill_d.png',(a*255).clip(0,255).astype('u1'))
# the bundle: her own cloth, gathered and tied
s=cv2.imread('src/sheets/sita.png')[395:475,150:240].astype('f4');s=cv2.resize(s,(220,240),interpolation=cv2.INTER_CUBIC);H,W=s.shape[:2];yy,xx=np.mgrid[:H,:W].astype('f4')
bag=[(110,82),(142,92),(176,122),(194,160),(188,200),(158,226),(110,234),(62,226),(32,200),(26,160),(44,122),(78,92)];ear=[(104,84),(76,60),(52,28),(82,22),(104,44),(112,70),(126,40),(152,20),(172,34),(146,64),(118,84)]
mb=poly(s.shape,bag,b=1.2);me=poly(s.shape,ear,b=1.2);cx,cy=110,164;an=np.arctan2(xx-cx,yy-84);fold=.90+.16*np.sin(an*13);sh=1.16-.75*np.clip(np.hypot((xx-88)/110,(yy-138)/104),0,1)**2
o=s*(fold*sh)[...,None];o=o*(1-me[...,None]*(1-mb[...,None]))+s*(.86+.1*np.sin((xx+yy)*.22))[...,None]*me[...,None]*(1-mb[...,None]);kn=poly(s.shape,[(92,76),(128,76),(134,92),(110,100),(86,92)],b=1);o=o*(1-kn[...,None])+s*.62*kn[...,None]
al=np.maximum(np.maximum(mb,me),kn)
# a gold bangle and a string of beads show where the cloth does not close
for a,r in((-.5,30),(.5,26)):
    x0,y0=int(110+a*60),88;cv2.ellipse(o,(x0,y0),(r//2+4,r//2),int(a*40),180,360,(60,170,235),5,cv2.LINE_AA);t=np.zeros((H,W),'f4');cv2.ellipse(t,(x0,y0),(r//2+4,r//2),int(a*40),180,360,1,6,cv2.LINE_AA);al=np.maximum(al,t)
r=np.dstack([o,al*255]).clip(0,255).astype('u1');cv2.imwrite('../g2/web/art/bundle.webp',r,[cv2.IMWRITE_WEBP_QUALITY,90]);a=al[...,None];cv2.imwrite('/tmp/bun.png',o*a+np.array([80,122,90])*(1-a))
