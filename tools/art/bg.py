import cv2,numpy as np
from inpaint import lama
ss=lambda v,a,c:np.clip((v-a)/(c-a),0,1)**2*(3-2*np.clip((v-a)/(c-a),0,1))
g=cv2.imread('src/group_bg.png');H,W=g.shape[:2]
m=np.zeros((H,W),'f4');m[900:1110,770:880]=1;m[1040:1120,600:720]=1;g=lama(g,m,.4)
# second clearing: no hut
m=np.zeros((H,W),'u1');cv2.fillPoly(m,[np.array([[2190,560],[2215,380],[2420,350],[2545,370],[2580,560],[2570,820],[2240,820],[2240,600]])],1);cv2.fillPoly(m,[np.array([[2600,370],[2688,360],[2688,560],[2660,600],[2655,820],[2688,820],[2688,380]])],1)
b=lama(g,cv2.dilate(m,np.ones((15,15))).astype('f4'),.35)
def grain(im,src,k):# inpainted parts are too smooth next to the painting: give them back brush detail
    return im
D=np.load('src/group_d.npy')
def fin(im,d,name,flip):
    im=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_AREA);hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype('f4');gr=ss(hsv[...,0],24,34)*(1-ss(hsv[...,0],80,95))*ss(hsv[...,1],50,110);det=cv2.GaussianBlur(np.abs(im.mean(2)-cv2.GaussianBlur(im.mean(2).astype('f4'),(0,0),4)),(0,0),6);sw=cv2.GaussianBlur(gr*ss(det,2,8),(0,0),4)
    dd=cv2.GaussianBlur(cv2.resize(d,(1920,1080)),(0,0),7)
    a=np.dstack([np.zeros_like(sw),sw,dd]);a=cv2.resize(a,(320,180),interpolation=cv2.INTER_AREA)
    if flip:im=im[:,::-1];a=a[:,::-1]
    cv2.imwrite(f'out/bg_{name}.png',im);cv2.imwrite(f'out/bg_{name}_d.png',(a*255).clip(0,255).astype('u1'))
fin(g,D,'hut',True);fin(b,D,'deer',False)
v=np.hstack([cv2.imread('out/bg_hut.png'),cv2.imread('out/bg_deer.png')]);cv2.imwrite('/tmp/a.jpg',cv2.resize(v,None,fx=.52,fy=.52,interpolation=cv2.INTER_AREA))
P=v.copy();h,w=P.shape[:2]
m=np.zeros((h,w),'f4');cv2.ellipse(m,(1900,930),(235,215),0,0,360,1,-1);cv2.rectangle(m,(1700,900),(2120,1080),1,-1);cv2.ellipse(m,(1985,700),(70,170),18,0,360,1,-1)
c=slice(1300,2600);P[:,c]=lama(P[:,c],m[:,c],.45)
m=np.zeros((h,w),'f4');cv2.ellipse(m,(1990,90),(85,110),0,0,360,1,-1);cv2.ellipse(m,(1880,330),(52,150),0,0,360,1,-1);P[:,c]=lama(P[:,c],m[:,c],.6)
# painted grain where the repair is too smooth
hp=v[880:1080,560:760].astype('f4');hp-=cv2.GaussianBlur(hp,(0,0),6)
cv2.imwrite('out/bg_hut.png',P[:,:1920]);cv2.imwrite('out/bg_deer.png',P[:,1920:]);cv2.imwrite('/tmp/a.jpg',P[:,1100:2800])
