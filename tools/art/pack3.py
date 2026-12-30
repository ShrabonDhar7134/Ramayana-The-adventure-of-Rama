import cv2,numpy as np
from plants import *
from pack2 import paint,save,low,ss
O='/home/user/g2/web/art/'
g=cv2.imread('src/group.png');cv2.imwrite(O+'scene7.webp',cv2.resize(g,(1920,1080),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,84])
cv2.imwrite(O+'p_sita.webp',cv2.resize(g[350:830,270:750],(360,360),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,88]);cv2.imwrite(O+'p_deer.webp',cv2.resize(g[350:850,1900:2400],(360,360),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,88])
# slender trunks in the banyan's own bark
b=cv2.imread('src/group_bg.png').astype('f4');t=b[330:800,330:400];t=np.vstack([t,t[::-1]]);t=cv2.resize(t,(200,1500))
for i,(seed,W) in enumerate([(2,64),(7,56),(11,60)]):
    r=R(seed);h,w=1080,300;yy,xx=np.mgrid[0:h,0:w].astype('f4');f=yy/h;c=150+34*np.sin(f*2.6+seed)*(1-f)+10*np.sin(f*9+seed);hw=W*(.34+.20*f+.42*np.clip((f-.86)/.14,0,1)**2.2);u=(xx-c)/hw
    a=ss(1-np.abs(u),0,.07);n=np.arcsin(np.clip(u,-1,1))/np.pi+.5;im=cv2.remap(t,(n*198).astype('f4'),(yy*1.2+seed*37).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);g_=im.mean(2,keepdims=True);im=g_+(im-g_)*.8
    im*=(1.02-.60*np.clip(u*.75+.15,0,1)**1.4-.28*np.clip(-u-.55,0,1))[...,None]*(1+.10*low(h,w,14,seed))[...,None];a*=ss(h-yy+ 10*np.sin(xx/9),4,34);save(f'trunk{i}',np.dstack([im,a*255]).clip(0,255).astype('u1'))
# a painterly butterfly wing and one petal
c=C(60,70)
for (a,L,W,col) in((-.9,52,17,(236,150,40)),(.55,38,14,(214,110,30))):petal(c,(6,38),a,L,W,(60,34,16));petal(c,(8,38),a,L*.86,W*.80,col)
c.out('out/wing.png');save('wing',cv2.imread('out/wing.png',-1));c=C(40,24);petal(c,(3,12),0,33,9,(255,255,255));c.out('out/petal.png');save('petal',cv2.imread('out/petal.png',-1))
