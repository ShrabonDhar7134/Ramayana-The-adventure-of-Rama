import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
OUT='../web/assets/';C=512;SS=2
r=np.random.default_rng(5)
def leafpoly(L,w,p=.45,wav=0,n=16):
    t=np.linspace(0,1,n);h=w*np.sin(np.clip(t**p,0,1)*np.pi)**.9;s=wav*np.sin(t*18)*w*.18
    return np.concatenate([np.c_[t*L,h+s],np.c_[t[::-1]*L,-(h[::-1])+s[::-1]]])
def leaf(d,o,a,L,w,c,p=.45,wav=0,vein=True,curve=0):
    q=leafpoly(L,w,p,wav);t=q[:,0]/L;ang=a+curve*t;P=np.c_[o[0]+np.cos(ang)*q[:,0]-np.sin(ang)*q[:,1],o[1]+np.sin(ang)*q[:,0]+np.cos(ang)*q[:,1]]
    n=len(P)//2;c=np.array(c,float);mid=np.c_[o[0]+np.cos(a+curve*np.linspace(0,1,n))*np.linspace(0,L,n),o[1]+np.sin(a+curve*np.linspace(0,1,n))*np.linspace(0,L,n)]
    d.polygon([tuple(x) for x in P],fill=tuple((c*.92).astype(int)));lit=np.concatenate([P[:n],mid[::-1]]);d.polygon([tuple(x) for x in lit],fill=tuple(np.clip(c*1.16,0,255).astype(int)))
    if vein:d.line([tuple(x) for x in mid],fill=tuple(np.clip(c*1.45+12,0,255).astype(int)),width=max(1,int(w*.09)))
def cell(fn):
    S=C*SS;im=Image.new('RGB',(S,S),(38,52,18));al=Image.new('L',(S,S),0);d=ImageDraw.Draw(im);da=ImageDraw.Draw(al)
    class D:  # draw on colour and alpha together
        def polygon(s,p,fill):d.polygon(p,fill=fill);da.polygon(p,fill=255)
        def line(s,p,fill,width):d.line(p,fill=fill,width=width);da.line(p,fill=255,width=width)
        def ellipse(s,b,fill):d.ellipse(b,fill=fill);da.ellipse(b,fill=255)
    fn(D(),S);a=np.array(al.resize((C,C),Image.LANCZOS));c=np.array(im.resize((C,C),Image.LANCZOS)).astype(float)
    m=a>128;i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);c=c[i[0],i[1]];return np.dstack([c,a]).astype('u1')
def col(b,v=.18):return np.clip(np.array(b)*(1+r.normal()*v)+r.normal(size=3)*6,0,255)
def sprig(D,S,o,a,L,leaffn,n,twig=(74,54,30)):
    t=np.linspace(0,1,14);P=[(o[0]+np.cos(a+.25*x)*L*x,o[1]+np.sin(a+.25*x)*L*x) for x in t];D.line(P,fill=twig,width=max(3,int(S*.008)))
    for k in range(n):
        x=.1+.9*k/(n-1);i=min(int(x*13),13);leaffn(D,P[i],a+.25*x+(1 if k%2 else -1)*(.95-.45*x)+r.normal()*.12,x)
def cluster(n,lf,k,L=.42,gather=.0):
    def f(D,S):
        for i in range(n):
            a=i*2.399+r.normal()*.2;q=(1-(i/n))**.6;o=(S*.5+np.cos(a)*S*.05,S*.52+np.sin(a)*S*.05);sprig(D,S,o,a,S*L*(.65+.45*q),lambda D_,p,an,x:lf(D_,S,p,an,x,i/n),k)
    return f
def broad(D,S,p,a,x,z):leaf(D,p,a,S*r.uniform(.12,.17),S*.034,col((62,98,30))*(.62+.5*z),.55)
def lance(D,S,p,a,x,z):leaf(D,p,a,S*r.uniform(.17,.25),S*.021,col((66,96,28) if r.random()>.12 else (128,92,40))*(.62+.5*z),.6,1,curve=.25)
def small(D,S,p,a,x,z):leaf(D,p,a,S*r.uniform(.08,.12),S*.026,col((78,112,36))*(.6+.55*z),.6)
def blossoms(D,S,n,c,cc,R,pet=5,spread=.36):
    for i in range(n):
        a=r.random()*6.28;q=r.random()**.6*S*spread;o=(S*.5+np.cos(a)*q,S*.5+np.sin(a)*q);R_=S*R*r.uniform(.7,1.2);f=r.random()*6;b=col(c,.09)
        for k in range(pet):leaf(D,o,f+k*2*np.pi/pet,R_,R_*.34,b*r.uniform(.86,1.05),.9,vein=False)
        D.ellipse([o[0]-R_*.2,o[1]-R_*.2,o[0]+R_*.2,o[1]+R_*.2],tuple(int(x) for x in cc))
def ashoka(D,S):
    cluster(9,lambda D,S,p,a,x,z:leaf(D,p,a,S*r.uniform(.18,.27),S*.026,col((50,88,34))*(.6+.5*z),.6,1.4,curve=.2),7)(D,S)
    for j in range(4):
        cx,cy=S*r.uniform(.3,.7),S*r.uniform(.3,.7)
        for i in range(46):
            a=r.random()*6.28;q=S*.085*r.random()**.5;o=(cx+np.cos(a)*q,cy+np.sin(a)*q);b=col([(236,120,28),(222,70,22),(244,164,48)][r.integers(3)],.06)
            for k in range(4):leaf(D,o,a+k*1.57,S*.021,S*.008,b,.9,vein=False)
def karni(D,S):cluster(8,broad,6)(D,S);blossoms(D,S,34,(250,204,38),(214,120,20),.052)
def mango(D,S):
    cluster(9,lance,8)(D,S)
    for j in range(5):
        cx,cy=S*r.uniform(.25,.75),S*r.uniform(.25,.75);a0=r.random()*6
        for i in range(70):x=r.random();o=(cx+np.cos(a0)*x*S*.14+r.normal()*S*.018*(1-x),cy+np.sin(a0)*x*S*.14+r.normal()*S*.018*(1-x));R_=S*.004;D.ellipse([o[0]-R_,o[1]-R_,o[0]+R_,o[1]+R_],tuple(int(v) for v in col((226,204,120),.08)))
def fern(D,S):
    for i in range(9):
        a=-np.pi/2+(i-4)*.32+r.normal()*.05;L=S*r.uniform(.62,.86);t=np.linspace(0,1,26);cv=(i-4)*.10;P=[(S*.5+np.cos(a+cv*x)*L*x*(.62 if abs(i-4)>2 else .8),S*.98+np.sin(a+cv*x)*L*x) for x in t];b=col((70,112,34))
        D.line(P,fill=tuple(int(v*.7) for v in b),width=int(S*.006))
        for k in range(2,26):
            for s in(-1,1):leaf(D,P[k],a+cv*t[k]+s*1.15,S*.115*np.sin(np.clip(t[k]*.95+.08,0,1)*np.pi)**.8,S*.011,b*r.uniform(.85,1.12),.6,vein=False)
def tuft(D,S):
    for i in range(80):
        x=S*(.5+r.normal()*.12);a=-np.pi/2+r.normal()*.36;leaf(D,(x,S),a,S*r.uniform(.45,.95),S*.010,col((104,122,44) if r.random()>.2 else (150,138,70)),.35,vein=False,curve=r.normal()*.5)
def shrub(D,S):
    for i in range(16):sprig(D,S,(S*.5+r.normal()*S*.04,S*.99),-np.pi/2+r.normal()*.62,S*r.uniform(.45,.85),lambda D_,p,an,x:small(D_,S,p,an,x,r.random()),11)
    for i in range(26):
        o=(S*r.uniform(.15,.85),S*r.uniform(.12,.65));b=col((240,236,226),.03)
        for k in range(5):leaf(D,o,k*1.257+i,S*.022,S*.008,b,.9,vein=False)
fs=[cluster(9,broad,7),mango,ashoka,karni,fern,tuft,shrub,cluster(11,small,9)]
A=np.zeros((2*C,4*C,4),'u1')
for i,f in enumerate(fs):A[(i//4)*C:(i//4+1)*C,(i%4)*C:(i%4+1)*C]=cell(f)
Image.fromarray(A).save(OUT+'leaves.webp',quality=82,alpha_quality=90,method=6)
# ---------- tiling ground: litter, grassy soil, path, with height in alpha->normal
S=1024
def tnoise(f,s,o=5):
    q=np.zeros((S,S))
    for k in range(o):
        n=f*2**k
        if n>S//2:break
        g=np.random.default_rng(s+k).random((n,n));q+=nd.zoom(np.pad(g,3,mode='wrap'),S/n,order=3,mode='grid-wrap',grid_mode=True)[int(3*S/n):int(3*S/n)+S,int(3*S/n):int(3*S/n)+S]*.5**k
    return (q-q.min())/(q.max()-q.min())
def ground(kind):
    n1,n2,n3=tnoise(4,1),tnoise(16,9),tnoise(96,17,3);h=n2*.35+n3*.35
    if kind=='litter':c=np.array([60,40,24.])*(.65+.6*n2)[...,None]+np.array([22,20,8.])*n1[...,None]
    elif kind=='path':c=np.array([134,100,66.])*(.72+.3*n2+.18*n3)[...,None]
    else:c=np.array([58,62,24.])*(.6+.55*n2)[...,None]+np.array([26,14,6.])*(n1>.55)[...,None]
    im=Image.fromarray(np.clip(c,0,255).astype('u1'));H=Image.fromarray((h*110).astype('u1'));d=ImageDraw.Draw(im);dh=ImageDraw.Draw(H)
    def put(P,c,hv,sh=True):
        for dx in(-S,0,S):
            for dy in(-S,0,S):
                q=[(x+dx,y+dy) for x,y in P]
                if max(x for x,_ in q)<-9 or min(x for x,_ in q)>S+9 or max(y for _,y in q)<-9 or min(y for _,y in q)>S+9:continue
                if sh:d.polygon([(x+3,y+4) for x,y in q],fill=tuple(int(v*.30) for v in(60,44,28)))
                d.polygon(q,fill=tuple(int(v) for v in np.clip(c,0,255)));dh.polygon(q,fill=int(hv))
    N={'litter':1500,'path':110,'grass':240}[kind];pal=[(142,88,40),(112,68,34),(168,122,58),(90,58,34),(150,72,34),(118,104,50),(186,146,74)]
    for i in range(N):
        L=r.uniform(20,52);p=leafpoly(L,L*r.uniform(.16,.27),.5,n=9);a=r.random()*6.28;o=r.random(2)*S;P=np.c_[o[0]+np.cos(a)*p[:,0]-np.sin(a)*p[:,1],o[1]+np.sin(a)*p[:,0]+np.cos(a)*p[:,1]];b=np.array(pal[r.integers(7)])*r.uniform(.5,1.05);hv=110+100*i/N;put(P.tolist(),b,hv);k=len(P)//2
        put(np.concatenate([P[:k],P[k-1:k],P[:1]]).tolist(),b*1.17,min(hv+16,255),False)
    if kind=='grass':
        for i in range(5200):
            o=r.random(2)*S;a=r.random()*6.28;L=r.uniform(16,42);x=np.array([np.cos(a),np.sin(a)]);y=np.array([-x[1],x[0]])*1.5;b=np.array([(86,104,34),(108,120,44),(62,84,28),(140,128,62)][r.integers(4)])*r.uniform(.7,1.1);put([tuple(o-y),tuple(o+x*L),tuple(o+y)],b,120+r.random()*120,False)
    for i in range({'litter':40,'path':420,'grass':60}[kind]):
        o=r.random(2)*S;R=r.uniform(2,9) if kind=='path' else r.uniform(3,10);t=np.arange(9)/9*6.28;q=o+np.c_[np.cos(t),np.sin(t)*.8]*R*r.uniform(.8,1.15,(9,1));b=np.array((138,122,104))*r.uniform(.5,1.05);put(q.tolist(),b,200);put((o-R*.2+(q-o)*.6).tolist(),b*1.18,235,False)
    H=np.array(H.filter(ImageFilter.GaussianBlur(1.1))).astype(float)/255;gx=(np.roll(H,-1,1)-np.roll(H,1,1))*2.6;gy=(np.roll(H,-1,0)-np.roll(H,1,0))*2.6;n=np.dstack([-gx,gy,np.ones_like(H)]);n/=np.linalg.norm(n,axis=2,keepdims=True)
    c=np.array(im).astype(float);occ=np.clip(1-(nd.gaussian_filter(H,7,mode='wrap')-H)*2.2,.45,1.1);c*=occ[...,None]
    Image.fromarray(np.clip(c,0,255).astype('u1')).save(OUT+f'g_{kind}_c.jpg',quality=80)
    nn=(n*.5+.5)*255;nn[...,2]=H*255;Image.fromarray(nn.astype('u1')).save(OUT+f'g_{kind}_n.jpg',quality=78)
for k in('litter','path','grass'):ground(k)
# bark
n=tnoise(8,40);yy,xx=np.mgrid[0:S,0:S]/S;w=np.abs(((xx*14+n*2.4+np.sin(yy*6.283*2)*.3)%1)-.5)*2;H=np.clip(w*1.3,0,1)**.6*.65+tnoise(24,50)*.35;H*=.75+.25*tnoise(5,60)
c=np.array([112,84,60.])*(.28+.85*H)[...,None];moss=np.clip((tnoise(4,70)-.55)*4,0,1)[...,None];c=c*(1-moss*.55)+np.array([74,86,38.])*(.4+.7*H[...,None])*moss*.55
gx=(np.roll(H,-1,1)-np.roll(H,1,1))*4;gy=(np.roll(H,-1,0)-np.roll(H,1,0))*4;q=np.dstack([-gx,gy,np.ones_like(H)]);q/=np.linalg.norm(q,axis=2,keepdims=True)
Image.fromarray(np.clip(c,0,255).astype('u1')).resize((512,512),1).save(OUT+'bark_c.jpg',quality=80);Image.fromarray(((q*.5+.5)*255).astype('u1')).resize((512,512),1).save(OUT+'bark_n.jpg',quality=80)
