import cv2,numpy as np
from inpaint import lama
rs=np.random.RandomState(3)
ss=lambda v,a,c:np.clip((v-a)/(c-a),0,1)**2*(3-2*np.clip((v-a)/(c-a),0,1))
S=cv2.imread('out/s_body.png',-1).astype('f4');src=cv2.imread('src/group.png').astype('f4')
H2,W2=2300,1000;b=np.zeros((H2,W2,4),'f4');b[:1512]=S[:,:W2]
# ---- the lower half of the sari: the drape and its gold edge run on to the left, the pleats fall to the ankles
Y0=1500;yy,xx=np.mgrid[0:H2,0:W2].astype('f4');t=np.clip((yy-Y0)/660,0,1)
aa=b[1500,:,3]>128;x0=float(np.argmax(aa));x1=float(W2-1-np.argmax(aa[::-1]));x1=min(x1,634);print(x0,x1)
L=np.interp(yy,[1500,1650,1850,2000,2160],[x0,x0+4,x0+26,x0+46,x0+56]);R=np.interp(yy,[1500,1600,1700,1900,2160],[x1,x1+2,x1+1,x1-6,x1-10])
L=cv2.GaussianBlur(L,(0,0),12);R=cv2.GaussianBlur(R,(0,0),12)
wob=5*np.sin(yy/83+xx/60)*t+3*np.sin(yy/47+xx/31)*t
d=np.clip(yy-Y0,0,None);Xs=368-d*1.02+d*d*.0006;Xs=np.minimum(Xs,368)
rowb=cv2.GaussianBlur(b[1470:1512,:,:3],(0,0),sigmaX=.8,sigmaY=6)
def row(mx,my):return cv2.remap(rowb,mx.astype('f4'),my.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
u=np.clip((xx-np.maximum(Xs,L))/(R-np.maximum(Xs,L)),0,1);u2=u+ .012*np.sin(u*19+t*2.4)*t
pl=row(372+u2*(622-372)+wob*.5,np.full_like(xx,30))
# more pleats lower down, where the cloth fans out
f=0
for k,(n,p,a) in enumerate([(5.3,.4,.5),(9.1,1.7,.35),(15.7,.9,.2)]):
    q=np.sin((u+.03*np.sin(t*3+k))*n*2*np.pi/1.6+p+t*.8*(k-1));f=f+a*np.sign(q)*np.abs(q)**.8
pl=pl*(1+.20*f[...,None]*ss(t,.04,.45)[...,None])
dr=row(np.clip(xx+(368-Xs),190,368),np.full_like(xx,30))
w=ss(xx-Xs,-1.5,1.5)[...,None];ext=dr*(1-w)+pl*w
# shadow under the drape's edge, darker toward the back and the ground, a soft light on the front
ext*=(1-.38*np.exp(-np.clip(xx-Xs,0,None)/16)*(xx>Xs)*ss(d,0,40))[...,None]
v=np.clip((xx-L)/(R-L),0,1);ext*=(1-.16*ss(t,.3,1)-.20*ss(1-v,.72,1)*ss(t,0,.2)+.10*np.exp(-((v-.70)/.16)**2)*ss(t,.1,.5))[...,None]
# woven thread from the same cloth
tx=src[1408:1492,493:553].mean(2);tx=(tx-cv2.GaussianBlur(tx,(0,0),2.5))/90;tx=np.hstack([tx,tx[:,::-1]]);tx=np.vstack([tx,tx[::-1]]);ext*=(1+np.tile(tx,(H2//tx.shape[0]+1,W2//tx.shape[1]+1))[:H2,:W2])[...,None]
# hem: a gold band that follows the folds
hem=2135+17*np.sin(np.pi*v)+7*f*ss(v,.03,.15)*ss(1-v,.03,.15)
P0,P1=np.array([395.,1412.]),np.array([543.,1205.]) # the drape's own edge, straightened, gives the pattern
dv=(P1-P0)/np.linalg.norm(P1-P0);nv=np.array([dv[1],-dv[0]]);n=int(np.linalg.norm(P1-P0));sg,wg=np.meshgrid(np.arange(n),np.linspace(-27,27,54));band=cv2.remap(src,(P0[0]+dv[0]*sg+nv[0]*wg).astype('f4'),(P0[1]+dv[1]*sg+nv[1]*wg).astype('f4'),cv2.INTER_CUBIC);cv2.imwrite('/tmp/band.png',band)
bt=np.hstack([band,band[:,::-1]]);bw=46;bx=np.mod((v*(1.25)*(R-L)+6*f),bt.shape[1]);by=(yy-(hem-bw))/bw*53;bc=cv2.remap(bt,bx.astype('f4'),by.astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*(1+.22*f-.22*ss(1-v,.6,1))[...,None]
m=(ss(by,-1,1.5)*ss(54-by,0,1.5))[...,None];ext=ext*(1-m)+bc*m;ext*=(1-.35*np.exp(-np.abs(by)/3)*(by<0))[...,None]
a=ss(xx-L,0,2.4)*ss(R-xx,0,2.4)*ss(hem-yy,0,2)
k=ss(yy,1492,1509)[...,None];a0=b[...,3]/255
b[...,:3]=b[...,:3]*(1-k)+ext*k;b[...,3]=255*(a0*(1-k[...,0])+a*k[...,0])
cv2.imwrite('out/s_body2.png',b.clip(0,255).astype('u1'))
q=b[330:2250,100:760];al=q[...,3:]/255;cv2.imwrite('/tmp/a.png',cv2.resize((q[...,:3]*al+170*(1-al)).clip(0,255).astype('u1'),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA))
