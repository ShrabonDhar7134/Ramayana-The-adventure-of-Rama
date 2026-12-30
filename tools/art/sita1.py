import cv2,numpy as np
from inpaint import lama
im=cv2.imread('src/group.png').astype('f4');al=cv2.imread('src/group_m.png',0)/255.
H,W=al.shape
def poly(P,f=1.0):
    m=np.zeros((H,W),'u1');cv2.fillPoly(m,[np.round(np.array(P,'f4')*16).astype('i4')],255,cv2.LINE_AA,4);return cv2.GaussianBlur(m/255.,(0,0),f) if f else m/255.
ARM=[(296,745),(302,700),(335,667),(370,667),(408,694),(452,756),(497,796),(545,788),(600,769),(650,748),(661,742),(666,730),(676,722),(692,721),(700,712),(716,713),(745,701),(770,686),(800,675),(850,658),(903,644),(911,652),(906,660),(852,681),(846,690),(868,704),(876,714),(890,719),(890,733),(875,739),(873,757),(862,762),(845,756),(839,770),(822,774),(803,763),(770,769),(736,776),(731,790),(716,799),(703,796),(694,808),(676,806),(657,821),(612,848),(596,860),(560,875),(520,888),(490,890),(440,877),(402,860),(372,858),(350,842),(312,800)]
arm=poly(ARM,.8)
# --- body without the arm
bm=(cv2.dilate((poly(ARM,0)>.02).astype('u1'),np.ones((21,21)))).astype('f4');bm[:660]=0;bm[660:700,:330]=0
sm=np.zeros((H,W),'f4');sm[:,:672]=al[:,:672].astype('f4')
right=poly([(0,0),(700,0),(700,560),(640,640),(622,690),(633,738),(645,775),(648,830),(641,900),(628,960),(608,1030),(612,1100),(614,1180),(607,1250),(607,1300),(618,1400),(628,1511),(0,1511)],1.2)
body_a=np.maximum(sm,(poly([(300,680),(600,690),(633,738),(645,775),(648,835),(600,900),(300,900)],1.2)))*right
# neutralise what is not Sita before inpainting, so nothing of Rama leaks in
x=im.copy();k=(body_a[...,None]).clip(0,1);bgc=cv2.GaussianBlur(im*k,(0,0),25)/(cv2.GaussianBlur(k[...,0],(0,0),25)[...,None]+1e-3)
x=x*k+bgc*(1-k);x=x.clip(0,255)
crop=(slice(330,1512),slice(150,950));y=lama(x[crop].astype('u1'),bm[crop],.75)
b=x.copy();b[crop]=y
# far arm out of the body
FAR=[(600,985),(612,1000),(622,1060),(640,1160),(652,1238),(658,1262),(662,1290),(671,1330),(668,1375),(650,1410),(636,1408),(625,1402),(612,1398),(606,1380),(607,1330),(598,1280),(592,1240),(596,1190),(588,1150),(600,1115),(601,1060)]
far=poly(FAR,.7)
ss=lambda v,a,c:np.clip((v-a)/(c-a),0,1)**2*(3-2*np.clip((v-a)/(c-a),0,1))
B,Gc,R=[cv2.GaussianBlur(im[...,i],(0,0),1.0) for i in range(3)];lum=(R+Gc+B)/3
arm*=ss(R-B,8,30);hairzone=poly([(280,640),(345,640),(330,690),(306,720),(300,800),(280,800)],3);arm*=1-hairzone*ss(70-lum,-10,15)
far*=ss(R-B,6,24)*np.where(np.arange(H)[:,None]<1330,ss(1.86-R/(Gc+1),0,.10),1)
# leaf green behind hair and neck: take it out of the matte and out of the edge colour
bl=[cv2.GaussianBlur(b[...,i],(0,0),.8) for i in range(3)];gr=ss(bl[1]-bl[2],1,12);fl=poly([(370,430),(440,430),(445,480),(430,580),(370,580)],6);gr*=1-fl
body_a*=1-gr*ss((bl[0]+bl[1]+bl[2])/3,30,60);g=gr[...,None];dk=np.array([22,26,32.]);b=b*(1-g)+(b.mean(2,keepdims=True)*.5+dk*.5)*g
e=(1-ss(cv2.erode(body_a.astype('f4'),np.ones((7,7))),.3,.95))[...,None]*(np.arange(W)[None,:,None]<480);b=b*(1-e)+np.minimum(b,b.mean(2,keepdims=True)*np.array([.72,.82,1.0]))*e
cv2.imwrite('out/s_body.png',np.dstack([b,(body_a*(1-far)*255)]).clip(0,255).astype('u1'));cv2.imwrite('out/s_arm.png',np.dstack([im,arm*255]).clip(0,255).astype('u1'));cv2.imwrite('out/s_far.png',np.dstack([im,far*al*255]).clip(0,255).astype('u1'))
def show(n):
    q=cv2.imread(n,-1)[330:1512,150:950].astype('f4');k=q[...,3:]/255;return (q[...,:3]*k+170*(1-k)).astype('u1')
cv2.imwrite('/tmp/a.png',np.hstack([show('out/s_body.png'),show('out/s_arm.png'),show('out/s_far.png')]))
