import cv2,numpy as np
ss=lambda v,a,c:np.clip((v-a)/(c-a),0,1)**2*(3-2*np.clip((v-a)/(c-a),0,1))
src=cv2.imread('src/group.png').astype('f4');H,W=src.shape[:2]
def poly(P,h,w,f=1.0,ox=0,oy=0):
    m=np.zeros((h,w),'u1');cv2.fillPoly(m,[np.round((np.array(P,'f4')-[ox,oy])*16).astype('i4')],255,cv2.LINE_AA,4);return cv2.GaussianBlur(m/255.,(0,0),f)
def save(n,c,a):cv2.imwrite(n,np.dstack([c,a*255]).clip(0,255).astype('u1'))
# far arm, with the part the sari hides painted on: skin rows run on to the left and up to the shoulder
x0,y0=520,700;h,w=730,170;c=src[y0:y0+h,x0:x0+w].copy();yy,xx=np.mgrid[0:h,0:w].astype('f4');Y=yy+y0;X=xx+x0
ys=[1000,1045,1095,1150,1210,1240];r=[598,604,616,625,637,650];l=[586,595,599,604,606,604]
rr=np.interp(Y,ys,r);ll=np.interp(Y,ys,l)
rr=cv2.GaussianBlur(rr.astype('f4'),(0,0),18);rr=np.where(Y<1000,rr,rr);rr=np.where(Y<0,604-(1045-Y)*.10,rr);src_y=np.clip(np.where(Y<1060,1060+np.abs((1060-Y)%60-30),Y),1060,1429)
rs=np.interp(src_y,ys,r);wid=np.interp(Y,[700,900,1100,1210,1236],[78,72,60,46,44]);t=np.clip((rr-X)/wid,0,1.05)
base=np.median(src[1120:1200,612:620].reshape(-1,3),0);sk=np.repeat(np.repeat(base[None,None],h,0),w,1)*(1.10-.10*np.exp(-t/.08)-.46*ss(t,.38,1.0)+.03*np.sin(Y/37))[...,None]
g=(src[800:830,500:560].mean(2)-cv2.GaussianBlur(src[800:830,500:560].mean(2),(0,0),4));g=np.hstack([g,g[:,::-1]]);g=np.vstack([g,g[::-1]]);sk+=np.tile(g,(h//60+1,w//120+1))[:h,:w,None]
a1=ss(X-(rr-wid),0,3)*ss(rr-X,0,2.5)*ss(1246-Y,0,8)
real=poly([(604,1238),(648,1236),(655,1240),(660,1265),(653,1282),(662,1305),(671,1325),(670,1355),(655,1390),(640,1409),(633,1401),(620,1405),(611,1398),(620,1370),(610,1368),(619,1350),(615,1320),(604,1285),(596,1275),(594,1245)],h,w,.8,x0,y0)
o=real[...,None];save('out/s_far2.png',c*o+sk*(1-o),np.maximum(real,a1))
# arm for carrying: the pointing finger folded away
A=cv2.imread('out/s_arm.png',-1).astype('f4');k=poly([(806,640),(808,676),(826,684),(846,692),(930,700),(930,630)],H,W,1.2);A2=A.copy();A2[...,3]*=1-k
cv2.imwrite('out/s_arm0.png',A[640:920,280:930].astype('u1'));cv2.imwrite('out/s_arm1.png',A2[640:920,280:930].astype('u1'))
# bare foot with its anklet
hn=cv2.imread('src/hanuman.png').astype('f4')[1080:1420,1420:1820];F=[(98,40),(90,130),(72,145),(70,160),(79,180),(62,205),(57,235),(62,255),(75,262),(140,264),(165,278),(200,290),(240,299),(262,300),(275,292),(292,287),(293,272),(270,250),(230,228),(190,205),(176,192),(183,180),(181,165),(170,155),(185,100),(200,40)]
fa=poly(F,340,400,.8);ft=hn.astype('u1')
for _ in range(4):ft=cv2.bilateralFilter(ft,9,22,7)
ft=ft.astype('f4');gold=ss(poly([(66,142),(185,150),(186,186),(176,196),(120,192),(66,165)],340,400,1),.3,.7)[...,None];ft=ft*(1-gold)+hn*gold
skin=np.array([src[800:850,480:600].reshape(-1,3).mean(0)]);cur=ft[200:260,90:220].reshape(-1,3).mean(0);ft=ft*(1-gold)*(skin/cur*1.0)+ft*gold;save('out/s_foot.png',ft,fa)
# eyelids and lips
B=cv2.imread('out/s_body2.png',-1).astype('f4')[...,:3];ex,ey,ew,eh=520,480,140,60;mx,my,mw,mh=545,570,90,90
E=[([541,548,555,563,572,578,583],[514,508,505,504,506,512,521],[541,550,560,568,576,583],[515,521,526,528,526,523]),([616,621,627,633,638,641],[520,515,512,512,515,522],[616,622,630,636,641],[521,526,531,531,526])]
def eyes(c):
    yy,xx=np.mgrid[ey:ey+eh,ex:ex+ew].astype('f4');o=B[ey:ey+eh,ex:ex+ew].copy();msk=np.zeros((eh,ew),'u1')
    for (ax,ay,bx,by) in E:
        up=np.interp(xx,ax,ay);lo=np.interp(xx,bx,by);msk|=((yy>up-5)&(yy<lo+4)&(xx>=ax[0]-5)&(xx<=ax[-1]+3)).astype('u1')
    fill=cv2.GaussianBlur(cv2.inpaint(o.clip(0,255).astype('u1'),msk,9,cv2.INPAINT_TELEA).astype('f4'),(0,0),1.2)
    for (ax,ay,bx,by) in E:
        up=cv2.GaussianBlur(np.interp(xx,ax,ay).astype('f4'),(0,0),1.5);lo=cv2.GaussianBlur(np.interp(xx,bx,by).astype('f4'),(0,0),2);e=ss(xx,ax[0]-4,ax[0]+4)*(1-ss(xx,ax[-1]-2,ax[-1]+2));lid=up+c*(lo-up);k=ss(yy,up-7,up-3)*(1-ss(yy,lid-.6,lid+.6))*e
        dome=1.04-.16*np.clip((yy-up+5)/(lid-up+6),0,1)**2;o=o*(1-k[...,None])+fill*dome[...,None]*k[...,None]
        if c>.9:k=(1-ss(yy,lo+3,lo+8))*ss(yy,lid-.5,lid+.5)*e;o=o*(1-k[...,None])+fill*.93*k[...,None]
        la=np.exp(-((yy-lid)/1.35)**2)*e*.92;o=o*(1-la[...,None])+np.array([18,16,24.])*la[...,None];cr=np.exp(-((yy-up+5)/1.2)**2)*e*.25;o*=(1-cr)[...,None]
    return o
def mouth(c):
    yy,xx=np.mgrid[my:my+mh,mx:mx+mw].astype('f4');up=np.interp(xx,[560,570,585,600,612,617],[586.5,585,588,590,589.5,589]);lo=np.interp(xx,[560,570,580,595,605,613,617],[587,594,600,604,603,598,590]);g=lo-up;ny=up+(1-c)*g
    fade=1-ss(yy-ny,14,48);s=np.where(yy<=up,yy,np.where(yy<ny,up+(yy-up)*1.0,yy+c*g*fade))
    return cv2.remap(B,xx,s.astype('f4'),cv2.INTER_CUBIC)
def feather(h,w,f=8):
    yy,xx=np.mgrid[0:h,0:w];return ss(np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,h-1-yy)),0,f)
bA=cv2.imread('out/s_body2.png',-1)[...,3]/255.
fe=feather(eh,ew)*bA[ey:ey+eh,ex:ex+ew];fm=feather(mh,mw)*bA[my:my+mh,mx:mx+mw]
for i,c in enumerate([.55,1.0]):save(f'out/s_eye{i}.png',eyes(c),fe)
for i,c in enumerate([.5,1.0]):save(f'out/s_mouth{i}.png',mouth(c),fm)
# contact sheet
def comp(p):
    q=cv2.imread(p,-1).astype('f4');k=q[...,3:]/255;return (q[...,:3]*k+170*(1-k)).astype('u1')
fc=[]
for e,m in [(None,None),(0,0),(1,1),(None,1)]:
    q=B.copy()
    for n,o,(x,y,w_,h_) in [('eye',e,(ex,ey,ew,eh)),('mouth',m,(mx,my,mw,mh))]:
        if o is not None:
            p=cv2.imread(f'out/s_{n}{o}.png',-1).astype('f4');k=p[...,3:]/255;q[y:y+h_,x:x+w_]=q[y:y+h_,x:x+w_]*(1-k)+p[...,:3]*k
    fc.append(cv2.resize(q[420:680,440:680].clip(0,255).astype('u1'),None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC))
row=np.hstack(fc);r2=[comp('out/s_far2.png'),comp('out/s_foot.png'),comp('out/s_arm1.png')];hh=max(x.shape[0] for x in r2);r2=np.hstack([cv2.copyMakeBorder(x,0,hh-x.shape[0],0,0,cv2.BORDER_CONSTANT,value=(170,170,170)) for x in r2])
w=max(row.shape[1],r2.shape[1]);cv2.imwrite('/tmp/a.png',np.vstack([cv2.copyMakeBorder(x,0,0,0,w-x.shape[1],cv2.BORDER_CONSTANT) for x in(row,r2)]))
