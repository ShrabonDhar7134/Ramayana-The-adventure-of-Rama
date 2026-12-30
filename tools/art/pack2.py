import cv2,numpy as np,os,json
from plants import *
ss=lambda v,a,c:np.clip((v-a)/(c-a),0,1)**2*(3-2*np.clip((v-a)/(c-a),0,1))
O='/home/user/g2/web/art/';os.makedirs(O,exist_ok=True);r=R(1)
def low(h,w,s,seed):q=cv2.GaussianBlur(R(seed).randn(h,w).astype('f4'),(0,0),s);return q/q.std()
def paint(im,sat=.72,mot=.20,warm=(.92,.98,1.06),blur=.55,dark=1.):
    c=im[...,:3].astype('f4');a=im[...,3:];h,w=a.shape[:2];g=c.mean(2,keepdims=True);c=(g+(c-g)*sat)*np.array(warm)*dark;c*=(1+mot*low(h,w,28,2)+.10*low(h,w,7,3)+.045*low(h,w,1.2,4))[...,None];c=cv2.GaussianBlur(c,(0,0),blur);return np.dstack([c,a]).clip(0,255).astype('u1')
def save(n,im,q=88):cv2.imwrite(O+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])
if __name__=="__main__":
    rd=lambda n:cv2.imread(f'out/{n}.png',-1)
    for k in('karnikara','ashoka','mango'):
        b=paint(rd('b_'+k),.62,.24,(.80,.92,1.05),.6,.92);save('b_'+k,b);save('f_'+k,paint(rd('f_'+k),.95,.06,(1,1,1),.35),92)
    for i in range(4):
        t=paint(rd(f'g_{i}'),.62,.2,(.8,.95,1.05),.6,.95);h=t.shape[0];t[...,3]=(t[...,3]*ss(h-np.arange(h),2,46)[:,None]).astype('u1');save(f'g_{i}',t)
    # ferns from the picture, for the front of the stage
    f=cv2.imread('out/c_fern.png',-1);f[...,3]=(f[...,3]*1.0).astype('u1');ys,xs=np.where(f[...,3]>40);f=f[ys.min():ys.max()+2,xs.min():xs.max()+2];save('fern',f)
    # basket of split cane
    c=C(220,250);cx=110;top=132;bot=226;rx=84;ry=17
    def el(y,rx_,ry_,a):return (cx+np.cos(a)*rx_,y+np.sin(a)*ry_)
    A=np.linspace(0,2*np.pi,60);c.poly([el(top,rx,ry,a) for a in A],(58,36,18))
    rr=lambda v:rx*(1-.30*v**1.6);yv=lambda v:top+(bot-top-10)*v
    for i in range(9):
        for j in range(26):
            a0,a1=np.pi*j/26,np.pi*(j+1)/26;v0,v1=i/9,(i+1)/9;q=[el(yv(v),rr(v),ry*(1-.1*v),a) for v,a in((v0,a0),(v0,a1),(v1,a1),(v1,a0))];up=(i+j)%2;x=(q[0][0]-cx)/rx;l=(.62+.55*np.clip(.55+x*.6,0,1))*(1-.30*v0);base=np.array((206,158,92) if up else (150,104,54));c.poly(q,base*l*(.92+.16*r.rand()));m=np.mean(q,0);c.line([(np.array(q[0])+q[3])/2,(np.array(q[1])+q[2])/2] if up else [(np.array(q[0])+q[1])/2,(np.array(q[2])+q[3])/2],1.6,base*l*1.22,.6)
    for w,col,dy in((11,(120,78,38),2),(7,(196,146,82),0),(2,(236,196,128),-2)):c.line([el(top+dy,rx+1,ry,a) for a in np.linspace(-.08,np.pi+.08,40)],w,col)
    save('basket',paint(np.dstack([cv2.resize(c.c*c.a[...,None],(220,250),interpolation=cv2.INTER_AREA)/np.maximum(cv2.resize(c.a,(220,250),interpolation=cv2.INTER_AREA),1e-3)[...,None],cv2.resize(c.a,(220,250),interpolation=cv2.INTER_AREA)*255]),.85,.05,(1,1,1),.4))
    c=C(220,250)
    for w,col,o in((9,(112,72,34),0),(6,(190,140,78),0),(2,(232,190,120),-1.5)):c.line([(cx+np.cos(a)*(rx-4),top-np.sin(a)*112+o) for a in np.linspace(0,np.pi,50)],w,col)
    c.line([el(top,rx,ry,a) for a in np.linspace(np.pi,2*np.pi,40)],6,(150,104,54))
    save('handle',paint(np.dstack([cv2.resize(c.c*c.a[...,None],(220,250),interpolation=cv2.INTER_AREA)/np.maximum(cv2.resize(c.a,(220,250),interpolation=cv2.INTER_AREA),1e-3)[...,None],cv2.resize(c.a,(220,250),interpolation=cv2.INTER_AREA)*255]),.85,.05,(1,1,1),.4))
    # deer
    S=cv2.imread('src/group.png');m=cv2.imread('src/group_m.png',0);d=np.dstack([S,m])[360:1115,1915:2490].copy();d[...,3][(d[...,3]<20)]=0;n,lab,st,_=cv2.connectedComponentsWithStats((d[...,3]>60).astype('u1'));big=1+np.argmax(st[1:,4]);k=cv2.dilate((lab==big).astype('u1'),np.ones((5,5)));d[...,3]*=k
    def fringe(im,k=7):# pull edge colours in from the inside of the shape
        a=im[...,3]/255.;core=(cv2.erode(a.astype('f4'),np.ones((k,k)))>.95).astype('f4');b=cv2.GaussianBlur(im[...,:3].astype('f4')*core[...,None],(0,0),4)/(cv2.GaussianBlur(core,(0,0),4)[...,None]+1e-4);w=np.clip(cv2.GaussianBlur(core,(0,0),4)*40,0,1)*(1-core);o=im.astype('f4');o[...,:3]=o[...,:3]*(1-w[...,None])+b*w[...,None];o[...,3]=ss(a,.12,.95)*255;return o.clip(0,255).astype('u1')
    save('deer',fringe(d,5),90);print('deer',d.shape,np.where(d[...,3]>100)[0].max())
    # Sita's parts, at 0.6 of the painting's size
    K=.6;P={}
    def part(n,f,ox,oy,box=None,fr=0):
        im=cv2.imread(f,-1)
        if box:x0,y0,x1,y1=box;im=im[y0:y1,x0:x1];ox+=x0;oy+=y0
        if fr:im=fringe(im,fr)
        im=im.astype('f4');al=im[...,3:]/255;p=np.dstack([im[...,:3]*al,im[...,3:]]);p=cv2.resize(p,None,fx=K,fy=K,interpolation=cv2.INTER_AREA);p[...,:3]/=np.maximum(p[...,3:]/255,1e-3);save('s_'+n,p.clip(0,255).astype('u1'),92);P[n]=[ox,oy,im.shape[1],im.shape[0]]
    part('body','out/s_body2.png',0,0,(140,350,700,2200));part('arm0','out/s_arm0.png',280,640);part('arm1','out/s_arm1.png',280,640);part('far','out/s_far2.png',520,700);part('foot','out/s_foot.png',0,0,(40,40,310,310),3)
    part('eye0','out/s_eye0.png',520,480);part('eye1','out/s_eye1.png',520,480);part('mouth0','out/s_mouth0.png',545,570);part('mouth1','out/s_mouth1.png',545,570)
    json.dump(P,open(O+'sita.json','w'));print(P)
    for n in('hut','deer'):cv2.imwrite(O+f'bg_{n}.webp',cv2.imread(f'out/bg_{n}.png'),[cv2.IMWRITE_WEBP_QUALITY,86]);cv2.imwrite(O+f'bg_{n}_d.png',cv2.imread(f'out/bg_{n}_d.png'))
