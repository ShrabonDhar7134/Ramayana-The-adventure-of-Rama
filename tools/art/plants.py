import cv2,numpy as np
R=np.random.RandomState
class C:
    def __init__(s,w,h,S=2):s.S=S;s.w,s.h=w,h;s.c=np.zeros((h*S,w*S,3),'f4');s.a=np.zeros((h*S,w*S),'f4')
    def poly(s,P,col,al=1.,shade=None):
        P=np.array(P,'f4')*s.S;x0,y0=np.floor(P.min(0)).astype(int)-2;x1,y1=np.ceil(P.max(0)).astype(int)+3;x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,s.w*s.S),min(y1,s.h*s.S)
        if x1<=x0 or y1<=y0:return
        m=np.zeros((y1-y0,x1-x0),'u1');cv2.fillPoly(m,[np.round((P-[x0,y0])*16).astype('i4')],255,cv2.LINE_AA,4);k=m/255.*al
        co=np.array(col[::-1],'f4')*np.ones((y1-y0,x1-x0,1),'f4')
        if shade is not None:
            yy,xx=np.mgrid[y0:y1,x0:x1];co=co*shade(xx/s.S,yy/s.S)[...,None]
        A=s.a[y0:y1,x0:x1];na=k+A*(1-k);s.c[y0:y1,x0:x1]=np.where(na[...,None]>1e-4,(co*k[...,None]+s.c[y0:y1,x0:x1]*(A*(1-k))[...,None])/np.maximum(na,1e-4)[...,None],0);s.a[y0:y1,x0:x1]=na
    def line(s,P,w,col,al=1.):
        P=np.array(P,'f4');w=np.broadcast_to(np.asarray(w,'f4'),(len(P),));d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6;n=np.stack([-d[:,1],d[:,0]],1);s.poly(np.vstack([P+n*w[:,None]/2,(P-n*w[:,None]/2)[::-1]]),col,al)
    def out(s,f,blur=0):
        im=np.dstack([s.c*s.a[...,None],s.a*255]);im=cv2.resize(im,(s.w,s.h),interpolation=cv2.INTER_AREA)
        if blur:im=cv2.GaussianBlur(im,(0,0),blur)
        a=im[...,3:];im[...,:3]=im[...,:3]/np.maximum(a/255,1e-3)
        # bleed colour outward so edges never show a dark rim
        k=(a[...,0]>20).astype('f4');b=cv2.GaussianBlur(im[...,:3]*k[...,None],(0,0),5)/(cv2.GaussianBlur(k,(0,0),5)[...,None]+1e-4);im[...,:3]=np.where(k[...,None]>0,im[...,:3],b);cv2.imwrite(f,im.clip(0,255).astype('u1'))
def leaf(c,p,ang,L,W,col,r,bend=0,serr=0,lit=1.):
    t=np.linspace(0,1,13);w=W*np.sin(np.pi*t**.78)**.9*(1-.25*t);a=ang+bend*(t-.0);x=np.cumsum(np.cos(a))/13*L;y=np.cumsum(np.sin(a))/13*L;M=np.stack([p[0]+x,p[1]+y],1);n=np.stack([-np.sin(a),np.cos(a)],1);k=1+serr*np.sin(t*40)
    A=M+n*(w*k)[:,None];B=M-n*(w*k)[:,None];up=1 if (-np.cos(ang))<0 else -1
    j=1+r.randn()*.10;col=np.array(col)*j*lit;light=col*np.array([1.30,1.22,1.05]);dark=col*np.array([.70,.76,.80])
    c.poly(np.vstack([M,A[::-1]]),dark if up>0 else light);c.poly(np.vstack([M,B[::-1]]),light if up>0 else dark)
    for q in range(2,11,2):
        for s,X,cc in((1,A,dark),(-1,B,light)):c.line([M[q],M[min(q+1,12)]*.35+X[min(q+1,12)]*.65],.7,cc*(.86 if s*up>0 else 1.10),.6)
    c.line(M,np.linspace(1.8,.6,13),col*1.45,.85)
def curve(p0,p1,sag,r,n=26,j=3):
    t=np.linspace(0,1,n)[:,None];P=np.array(p0)*(1-t)+np.array(p1)*t;P[:,1]+=(4*t*(1-t))[:,0]*sag;P+=np.cumsum(r.randn(n,2),0)*j*np.sin(np.pi*t);return P
def bark(c,P,w,r):
    c.line(P,w,(74,54,38));n=len(P)
    for k in range(7):
        o=(k-3)/3.4;d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-6;nn=np.stack([-d[:,1],d[:,0]],1);v=np.array([150,116,80])*(1-.42*(o+1)*.6)*(.9+.2*r.rand());c.line(P-nn*(o*np.asarray(w)*.40)[:,None]*np.sign(nn[:,1:2]+1e-6)*-1+r.randn(n,2)*.35,np.asarray(w)*.09,v,.8)
def petal(c,p,a,L,W,col,k=1.):
    t=np.linspace(0,np.pi,9);x=L*(1-np.cos(t))/2;y=W*np.sin(t)*(.6+.4*(1-np.cos(t))/2);P=np.vstack([np.stack([x,y],1),np.stack([x,-y],1)[::-1]]);ca,sa=np.cos(a),np.sin(a);Q=np.stack([p[0]+P[:,0]*ca-P[:,1]*sa,p[1]+P[:,0]*sa+P[:,1]*ca],1);col=np.array(col)*k;c.poly(Q,col*.80);m=(np.array(p)+Q.mean(0))/2;c.poly(m+(Q-m)*.84+[-.3,-.6],col);c.line([p,Q[8]],.8,col*.72,.6)
def karnikara(c,p,L,r,s=1.):# golden blossoms hanging on a long stalk
    P=curve(p,(p[0]+r.randn()*8,p[1]+L),0,r,14,1.2);c.line(P,1.6*s,(120,130,50));n=int(L/7/s)
    for i in range(n):
        u=i/n;q=P[int(u*13)];side=1 if i%2 else -1;sz=(12.5-7.5*u)*s;cx,cy=q[0]+side*(sz*.9)*(.6+.5*r.rand()),q[1]+r.randn()*2;lit=.82+.3*r.rand()
        if u>.82:c.poly([(cx+np.cos(a)*sz*.5,cy+np.sin(a)*sz*.6) for a in np.linspace(0,6.28,10)],(196,180,40));continue
        c.line([q,(cx,cy)],1.,(120,130,50));o=r.rand()*6
        for k in range(5):petal(c,(cx,cy),o+k*1.257+r.randn()*.12,sz,sz*.42,(255,205,38),lit)
        for k in range(4):a=o+k*1.7;c.line([(cx,cy),(cx+np.cos(a)*sz*.5,cy+np.sin(a)*sz*.5)],.8,(170,110,20))
def ashoka(c,p,Rr,r):# round heads of orange-red blossoms with long threads
    n=int(Rr*1.5)
    for i in np.argsort(r.rand(n)):
        a=r.rand()*6.28;q=Rr*np.sqrt(i/n);x,y=p[0]+np.cos(a)*q,p[1]+np.sin(a)*q*.82;lit=(1.12-.42*(y-p[1]+Rr)/(2*Rr))*(.88+.24*r.rand());col=[(236,92,24),(246,132,34),(214,58,20)][r.randint(3)];sz=6.2+r.rand()*2.4
        for k in range(4):petal(c,(x,y),a+k*1.571+r.randn()*.2,sz,sz*.46,col,lit)
        for k in range(3):b=a+r.randn()*.9;c.line([(x,y),(x+np.cos(b)*sz*1.9,y+np.sin(b)*sz*1.9)],.7,(250,190,120),.9);
def mango(c,p,L,r):# upright cream sprays
    for k in range(17):
        u=k/17;q=(p[0]+r.randn()*1.5,p[1]-u*L);w=(1-u)*L*.42+4;a=-1.57+(1 if k%2 else -1)*(1.05-.5*u)+r.randn()*.12;e=(q[0]+np.cos(a)*w,q[1]+np.sin(a)*w);c.line([q,e],1.2,(176,96,62))
        for j in range(int(w/2.6)+3):
            t=r.rand();x,y=q[0]+(e[0]-q[0])*t+r.randn()*2.6,q[1]+(e[1]-q[1])*t+r.randn()*2.6;col=[(250,236,180),(238,214,140),(246,196,150)][r.randint(3)];lit=.84+.3*r.rand();o=r.rand()*6
            for m in range(4):petal(c,(x,y),o+m*1.57,3.7,1.7,col,lit)
    c.line([p,(p[0],p[1]-L*.9)],1.6,(170,92,60))
def bough(kind,seed,f,w=560,h=510):# hangs in from the top right corner; its tip is where the hand reaches
    c=C(w,h);r=R(seed);P=curve((w-10,110),(120,275),-46,r,30,2.2);W=np.linspace(20,4,30);tw=[]
    for i in range(5,29,2 if kind!='ashoka' else 3):
        s=1 if (i//2)%2 else -1;L=70+60*r.rand();a=np.pi+s*(.5+.5*r.rand())-.15;e=P[i]+np.array([np.cos(a),np.sin(a)])*L+[0,14];tw.append(curve(P[i],e,8,r,12,1.2))
    tw.append(P[-8:])
    LP={'karnikara':(46,19,(92,132,44)),'ashoka':(70,12,(48,104,46)),'mango':(74,12.5,(60,112,48))}[kind]
    def leaves(q,n,lit):
        for _ in range(n):
            k=r.randint(2,len(q));a=np.arctan2(*(q[-1]-q[0])[::-1])+r.randn()*.75;a=a*.7+.3*1.35+r.randn()*.3;leaf(c,q[min(k,len(q)-1)],a,LP[0]*(.75+.5*r.rand()),LP[1]*(.8+.35*r.rand())/1.5,LP[2],r,bend=.5*r.randn(),serr=.05 if kind=='ashoka' else 0,lit=lit)
    for q in tw:leaves(q,6,.58)
    bark(c,P,W,r)
    for q in tw:c.line(q,np.linspace(5,1.6,len(q)),(92,72,44));
    for q in tw:leaves(q,5,.88)
    for q in tw[1::2]:leaves(q,3,1.12)
    np.random.seed(seed);c.out(f);return P
def bunch(kind,seed,f):
    r=R(seed)
    if kind=='karnikara':
        c=C(150,210)
        for i,(x,L) in enumerate([(52,120),(98,130),(75,170)]):karnikara(c,(75+(x-75)*.25,10),L,r,1.05) if i==2 else karnikara(c,(x,16),L,r,.95)
    elif kind=='ashoka':
        c=C(170,170);leaf(c,(85,40),2.3,70,8,(48,104,46),r);leaf(c,(85,40),.8,72,8,(48,104,46),r);ashoka(c,(62,92),36,r);ashoka(c,(112,84),34,r);ashoka(c,(88,112),40,r)
    else:
        c=C(170,190)
        for a,x in((2.6,60),(.5,110),(1.6,85)):leaf(c,(85,165),a,74,9,(60,112,48),r)
        mango(c,(60,165),110,r);mango(c,(112,166),104,r);mango(c,(86,172),142,r)
    c.out(f)
def tuft(seed,f,w=300,h=170,n=95,col=(84,118,40),dry=.2):
    c=C(w,h);r=R(seed)
    for i in range(n):
        z=i/n;x=w*(.5+.40*r.randn()*.55);L=h*(.45+.5*r.rand())*(1.1-.35*z);a=-1.57+(x-w/2)/w*1.3+r.randn()*.16;b=r.randn()*.5+(x-w/2)/w*1.2;t=np.linspace(0,1,10);an=a+b*t*t;P=np.stack([x+np.cumsum(np.cos(an))*L/10,h-4+np.cumsum(np.sin(an))*L/10],1);co=np.array(col)*(.5+.75*z)*(.85+.3*r.rand())
        if r.rand()<dry:co=co*np.array([1.5,1.12,.9])
        c.line(P,np.linspace(4.2,.6,10)*(.7+.5*r.rand()),co);c.line(P[3:],np.linspace(1.2,.4,7),co*1.35,.6)
    c.out(f)
if __name__=='__main__':
    for k,s in(('karnikara',3),('ashoka',5),('mango',8)):bough(k,s,f'out/b_{k}.png');bunch(k,s,f'out/f_{k}.png')
    for i in range(4):tuft(i,f'out/g_{i}.png',col=[(84,118,40),(70,108,44),(104,124,46),(62,96,40)][i])
