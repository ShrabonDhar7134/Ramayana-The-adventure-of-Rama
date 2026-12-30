# Scene 12: Jatayu's flying body, wing and legs, Ravana's chariot in pieces, and the empty storm sky. sky12.py [bird] [car] [sky] [hurt]
import sys,cv2,numpy as np
A=sys.argv[1:];sys.argv=['x']
def up(im):
    import torch;from up2 import net
    H,W=im.shape[:2];h,w=H//2*2,W//2*2;im=im[:h,:w]
    with torch.no_grad(): y=net(torch.from_numpy(im[:,:,::-1].copy()).permute(2,0,1)[None].float()/255)[0].clamp(0,1)
    y=y.permute(1,2,0).numpy()[:,:,::-1]*255;z=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4);return (y*.6+z*.4).clip(0,255).astype('u1')
def poly(sh,*P,b=1.0):
    m=np.zeros(sh[:2],'u1')
    for i,p in enumerate(P): cv2.fillPoly(m,[(np.array(p,'f4')*8).round().astype('i4')],0 if i else 255,cv2.LINE_AA,3)
    return cv2.GaussianBlur(m.astype('f4')/255,(0,0),b)
def save(n,im,m,pad=4):
    ys,xs=np.where(m>.02);x0,y0,x1,y1=max(xs.min()-pad,0),max(ys.min()-pad,0),xs.max()+pad,ys.max()+pad
    # colour under the soft edge comes from inside the shape, so no grey or sky fringe
    k=(m>.93).astype('f4');c=im.astype('f4')*k[...,None];w=k.copy();o=im.astype('f4').copy();done=k>0
    for s in(1.5,3,6,12,30):
        a=cv2.GaussianBlur(c,(0,0),s);b=cv2.GaussianBlur(w,(0,0),s);t=(~done)&(b>.02);o[t]=(a/np.maximum(b,1e-4)[...,None])[t];done|=t
    r=np.dstack([o,m*255])[y0:y1,x0:x1].clip(0,255).astype('u1');cv2.imwrite(f'out/{n}.png',r);cv2.imwrite(f'../g2/web/art/{n}.webp',r,[cv2.IMWRITE_WEBP_QUALITY,88]);print(n,[int(x0),int(y0),int(x1-x0),int(y1-y0)],flush=True)
if 'bird' in A:
    from seg import seg
    s=cv2.imread('src/sheets/jatayu_spread.png');im=up(s[100:740,904:1344]);H,W=im.shape[:2]
    wing=[(535,392),(516,345),(498,330),(470,268),(442,232),(432,205),(405,182),(385,178),(366,158),(330,112),(268,62),(214,40),(212,52),(232,86),(262,124),(290,150),(292,160),(240,122),(180,82),(118,50),(108,56),(118,84),(160,124),(210,155),(240,178),(230,180),(180,158),(110,132),(66,126),(60,136),(80,158),(120,184),(180,208),(208,220),(150,217),(80,220),(46,232),(50,246),(90,262),(150,270),(205,272),(160,280),(100,298),(60,318),(66,336),(110,346),(150,344),(110,360),(90,386),(94,398),(125,404),(116,430),(120,450),(148,454),(142,480),(160,496),(166,528),(196,530),(185,556),(200,570),(218,570),(216,606),(224,628),(240,624),(236,650),(262,652),(256,684),(276,690),(296,674),(302,700),(306,738),(330,730),(336,748),(362,746),(384,716),(400,684),(414,650),(424,612),(430,560),(440,500),(455,446)]
    m=poly(im.shape,wing,b=1.2);g=np.median(im[4:40],(0,1))
    # between the feather tips the grey studio wall shows: take it out by colour
    d=np.abs(im.astype('f4')-cv2.GaussianBlur(np.broadcast_to(g,im.shape).astype('f4').copy(),(0,0),1)).max(2);hs=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype('f4');wall=((hs[...,1]<34)&(hs[...,2]>140)).astype('f4');yy,xx=np.mgrid[:H,:W];wall*=((xx<215)|(yy<175))&(yy<500);wall=cv2.morphologyEx(wall,cv2.MORPH_OPEN,np.ones((3,3)));m*=1-cv2.GaussianBlur(wall,(0,0),.8);save('jf_wing',im,m)
    p=np.full((H,W+440,3),g,'f4');keep=im.astype('f4').copy();pre=poly(im.shape,[(0,0),(440,0),(440,210),(505,340),(440,430),(415,560),(395,700),(320,745),(290,850),(150,1100),(120,1280),(0,1280)],b=3)[...,None];keep=keep*(1-pre)+g*pre;p[:,220:220+W]=keep
    M=seg(p.clip(0,255).astype('u1'))[:,220:220+W];M*=1-poly(im.shape,[(0,1186),(W,1186),(W,H),(0,H)],b=.6);M=np.clip((M-.08)/.8,0,1)
    leg=poly(im.shape,[(408,775),(560,742),(640,760),(760,1010),(760,1200),(380,1200),(380,1110),(425,1060),(392,960),(396,860)],b=5);cutb=poly(im.shape,[(300,915),(392,905),(470,940),(560,930),(620,860),(700,850),(780,1000),(780,1230),(330,1230),(396,1100),(396,960)],b=7)
    # tail stays with the body
    tail=poly(im.shape,[(140,1160),(280,820),(392,820),(396,960),(330,1010),(240,1130)],b=2);save('jf_body',im,M*np.maximum(1-cutb,tail));save('jf_legs',im,M*leg*(1-tail*.0))
if 'car' in A:
    im=up(cv2.imread('src/ravana.png')[410:890,2070:2510]);S=.8;q=lambda P:[(x*S,y*S) for x,y in P];f=im.astype('f4')/255
    # take off the evening haze and deepen the gold
    f=np.clip((f-.10)/.86,0,1)**1.28;l=f.mean(2,keepdims=True);f=np.clip(l+(f-l)*1.12,0,1);im=(f*255).astype('u1')
    canopy=[(616,82),(626,82),(628,108),(655,122),(690,140),(708,172),(748,182),(755,192),(785,206),(760,206),(735,196),(705,201),(680,186),(655,172),(627,172),(630,200),(642,232),(640,250),(668,272),(700,292),(700,300),(745,325),(780,355),(804,392),(804,408),(838,428),(836,398),(850,380),(866,400),(866,440),(905,480),(924,464),(932,478),(918,500),(890,504),(866,508),(852,520),(850,580),(842,612),(838,690),(842,738),(803,734),(803,610),(796,580),(770,530),(735,518),(702,545),(692,600),(686,650),(690,798),(655,800),(570,798),(572,765),(578,740),(576,600),(560,540),(515,512),(470,525),(452,570),(458,605),(450,640),(455,735),(462,800),(408,800),(414,720),(414,610),(400,575),(400,530),(386,512),(350,508),(318,496),(310,472),(318,466),(345,486),(380,450),(374,430),(384,408),(393,380),(410,408),(408,432),(448,402),(450,372),(470,360),(495,325),(546,298),(552,284),(605,250),(604,232),(616,196)]
    hull=[(75,803),(112,812),(160,805),(205,801),(222,812),(222,803),(300,806),(292,775),(322,778),(318,806),(340,832),(365,862),(372,842),(368,820),(392,782),(410,790),(458,765),(560,765),(578,795),(690,795),(690,715),(750,658),(803,692),(808,735),(845,735),(868,716),(874,684),(890,684),(912,672),(914,705),(905,770),(905,815),(945,810),(980,777),(987,800),(968,890),(935,920),(900,922),(850,962),(715,964),(585,966),(430,972),(390,990),(345,988),(328,970),(215,954),(182,984),(165,993),(148,985),(145,938),(158,934),(165,950),(192,946),(165,905),(160,855),(112,848)]
    hh=[(236,850),(250,834),(285,833),(303,852),(302,878),(262,879)]
    save('car_top',im,poly(im.shape,q(canopy),b=1));m=poly(im.shape,q(hull),q(hh),b=1)
    from inpaint import lama
    wm=np.zeros(im.shape[:2],'f4');cv2.ellipse(wm,(int(812*S),int(895*S)),(int(103*S),int(128*S)),0,0,360,1,-1);body=im.astype('f4')*m[...,None]+np.array([30,78,120.])*(1-m[...,None]);y0,y1,x0,x1=500,820,430,820;w=body.clip(0,255).astype('u1');w[y0:y1,x0:x1]=lama(w[y0:y1,x0:x1],wm[y0:y1,x0:x1],1.0);save('car_hull',w,m)
    cx,cy,rx,ry=812*S,895*S,97*S,121*S;y,x=np.mgrid[:im.shape[0],:im.shape[1]].astype('f4');fl=cv2.remap(im,2*cx-x,2*cy-y,cv2.INTER_CUBIC);t=np.clip((y-cy)/14+.5,0,1)[...,None];wh=im*(1-t)+fl*t;r=np.hypot((x-cx)/rx,(y-cy)/ry);m=np.clip((1-r)*70,0,1)
    v=cv2.cvtColor(wh.clip(0,255).astype('u1'),cv2.COLOR_BGR2HSV).astype('f4');save('car_wheel',wh,m)
if 'sky' in A:
    from inpaint import lama
    im=cv2.imread('src/ravana_bg.png');m=np.zeros(im.shape[:2],'f4');cv2.rectangle(m,(2085,425),(2480,830),1,-1);y=im.copy();c=np.s_[250:1050,1700:2688];y[c]=lama(im[c],m[c],.5);y=cv2.resize(y,(1920,1080),interpolation=cv2.INTER_AREA);cv2.imwrite('../g2/web/art/bg_storm.webp',y,[cv2.IMWRITE_WEBP_QUALITY,88]);cv2.imwrite('/tmp/sky.png',y)
    d=cv2.GaussianBlur(cv2.resize(np.load('src/ravana_d.npy'),(1920,1080)),(0,0),7);a=cv2.resize(np.dstack([d*0,d*0,d]),(320,180),interpolation=cv2.INTER_AREA);cv2.imwrite('../g2/web/art/bg_storm_d.png',(a*255).clip(0,255).astype('u1'))
if 'hurt' in A:
    from seg import seg
    im=cv2.imread('src/sheets/jatayu_hurt.png');f=im.astype('f4');red=np.clip((f[...,2]-np.maximum(f[...,1],f[...,0]*1.05)*1.62)/40,0,1);red[:,:]*=1;yy,xx=np.mgrid[:im.shape[0],:im.shape[1]];red*=(xx>330);red=cv2.GaussianBlur(cv2.dilate(red,np.ones((5,5))),(0,0),2)[...,None]
    # the wounds are quieted to dark feathers: nothing gory is shown
    br=f.mean(2,keepdims=True)*np.array([.62,.80,1.14]);bed=((yy>300)&(xx>300)&(xx<485)&(yy>430));red[bed]=0;f=f*(1-red)+br*red;im=f.clip(0,255).astype('u1')
    m=seg(im);save('jf_hurt',im,np.clip((m-.1)/.8,0,1))
