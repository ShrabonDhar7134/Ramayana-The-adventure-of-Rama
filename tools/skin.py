import numpy as np
from chrlib import *
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as nd
def tmag(*n):
    m=sum(np.linalg.norm(target(x),axis=1) for x in n);return m/m.max()
def rgb(h):h=h.lstrip('#');c=np.array([int(h[i:i+2],16) for i in(0,2,4)])/255;return c   # sRGB space painting
def paint(H,body,out,base='#8a5a3c',lip='#8c4a42',red='#a04a38',dark='#4a2c22',size=2048,male=True,stubble=.0,age=0.,brow=1.,browcol='#17100d',kohl=0.,sheen=None,vein=0.,seed=1,sindoor=0,scars=0,mouthdark=.4,henna=0,scalp=None,browshape=(0,0)):
    vi=body.vi;s=H.scale;V=H.V
    eL,eR=H.J[BI['eyeL']],H.J[BI['eyeR']]
    masks=np.stack([
        tmag('mouth/mouth-upperlip-volume-incr','mouth/mouth-lowerlip-volume-incr'),
        tmag('cheek/l-cheek-volume-incr','cheek/r-cheek-volume-incr'),
        tmag('nose/nose-volume-incr'),
        tmag('eyes/l-eye-bag-incr','eyes/r-eye-bag-incr'),
        WEIGHTS[:,BI['handL']]+WEIGHTS[:,BI['handR']]+sum(WEIGHTS[:,BI[f'f{f}{k}{S_}']] for f in range(1,6) for k in(1,2,3) for S_ in 'LR'),
        sum(WEIGHTS[:,BI[f'f{f}3{S_}']] for f in range(1,6) for S_ in 'LR'),
        WEIGHTS[:,BI['head']]+WEIGHTS[:,BI['jaw']],
        WEIGHTS[:,BI['footL']]+WEIGHTS[:,BI['footR']]+WEIGHTS[:,BI['toeL']]+WEIGHTS[:,BI['toeR']],
        tmag('ears/l-ear-scale-incr','ears/r-ear-scale-incr')],1)
    A=np.c_[V[vi],H.N[vi],masks[vi],body.ao[:,None]]
    im,cov=raster(body.uv,body.F,A,size)
    P=im[...,:3];N=im[...,3:6];lipm,chk,nose,bag,hand,tip,head,foot,ear=[im[...,6+i] for i in range(9)];ao=im[...,15]
    Q=P/s
    n1=fbm(Q,9,4,seed);n2=fbm(Q,45,4,seed+9);n3=fbm(Q,260,3,seed+20);
    B=rgb(base);col=np.ones((size,size,3))*B
    def mix(c,w):
        nonlocal col
        col=col*(1-w[...,None])+np.asarray(c)*w[...,None]
    R=rgb(red);Dk=rgb(dark)
    mix(B*1.13,sst(.45,.75,n1)*.5);mix(B*.84,sst(.55,.3,n1)*.45);mix(R,sst(.5,.8,n2)*.10)
    # red zones
    mix(R,chk*head*.28);mix(R,sst(.25,1,nose)*.22*head);mix(R,ear*.3);mix(R,tip*.28)
    for j in('farmL','farmR','shinL','shinR'):
        d=np.linalg.norm(P-H.J[BI[j]],axis=-1)/s;mix(Dk*.6+B*.4,np.exp(-(d/.055)**2)*.35)
    # palms/soles lighter
    palm=hand*sst(.1,.7,-N[...,1]*.0+(-(N[...,0]*np.sign(P[...,0]))))*1
    mix(B*.7+np.array([.95,.72,.6])*.3,np.clip(palm,0,1)*.6)
    if henna:mix(rgb('#7a2416'),np.clip(tip*1.2,0,1)*.75*henna)
    # eye sockets
    for e in(eL,eR):
        d=np.sqrt(((P[...,0]-e[0])/1.25)**2+((P[...,1]-e[1])/.95)**2+((P[...,2]-e[2])/1.6)**2)/s
        mix(Dk,np.exp(-(d/.021)**2)*.30*head)
    lv=np.unique(BF[np.isin(BG,['helper-%s-eyelashes-%d'%(a,b) for a in 'lr' for b in(1,2)])]);lt=cKDTree(V[lv]);bt=cKDTree(V[np.unique(H.Fb)]);
    dl=np.linalg.norm(P-(eL+eR)/2,axis=-1)<.075*s;q=np.zeros((size,size));dd,_=lt.query(P[dl]);q[dl]=np.exp(-(dd/s/.0021)**2);mix([.045,.028,.026],q*max(kohl,.38)*head)
    mix(Dk,sst(.3,1,bag)*.22*(1+age)*head)
    # lips
    L=rgb(lip);lm=sst(.10,.38,lipm)*head
    fine=.88+.24*noise(Q*np.array([1,.12,.4]),900,5);mix(L,lm*.86);col=np.where((lm>.05)[...,None],col*(1-lm[...,None]*(1-fine[...,None])),col)
    # nails
    # brow underpaint
    bm=np.zeros((size,size))
    for sg,e in((1,eL),(-1,eR)):
        x=(P[...,0]-e[0])*sg/s; y=(P[...,1]-e[1])/s
        t=(x+.0205)/.052; c=.0205+browshape[0]*.001+.0068*np.sin(np.clip(t,0,1)*np.pi*.62+.15)-.004*np.clip(t-.7,0,1)*3.0+browshape[1]*.004*np.clip(.5-t,0,1)
        th=(.0046*(1-np.clip(t,0,1)*.62))*brow*(1.0 if male else .72)
        w=sst(1.25,.35,np.abs(y-c)/th)*sst(-.06,.1,t)*sst(1.04,.8,t)*(N[...,2]>.15)
        st=noise(np.stack([x*1+y*.9,y*.35,x*0],-1),2600,3)
        bm=np.maximum(bm,w*sst(.18,.62,st*.75+w*.35))
    mix(rgb(browcol),np.clip(bm*head,0,1)*.9)
    # hairline scalp darkening + stubble
    hc=(H.J[BI['eyeL']]+H.J[BI['eyeR']])/2;yy=(P[...,1]-hc[1])/s;zz=(P[...,2]-hc[2])/s;xx=np.abs(P[...,0])/s
    if scalp is not None:
        from wear import Head
        hm=Head(H).line(P[...,0]-hc[0],P[...,1]-hc[1],P[...,2]-hc[2],s)+.006*(noise(Q,420,6)-.5)+.004*(noise(Q,150,7)-.5)
        mix(np.array(scalp),sst(-.007,.004,hm)*head*(1-sst(.05,.3,ear))*.94)
    if stubble:
        jaw=head*sst(-.018,-.045,yy)*sst(-.115,-.05,zz)*(1-lm);musta=head*np.exp(-(((yy+.052)/.008)**2+(xx/.026)**4))
        k=np.clip(np.maximum(jaw*sst(.012,.03,xx+np.clip(-yy-.07,0,1)*2),musta),0,1);mix(rgb('#20262b'),k*stubble*(.6+.5*n3))
    if scars:
        for i in range(scars):
            r=rng(100+i);c=H.J[BI['chest']]+np.array([r.uniform(-.17,.17),r.uniform(-.12,.10),0])*s;a=r.uniform(-1,1);dx=(P[...,0]-c[0]);dy=(P[...,1]-c[1])
            u=dx*np.cos(a)+dy*np.sin(a);v=-dx*np.sin(a)+dy*np.cos(a);w=np.exp(-(v/.0035/s)**2-(u/.035/s)**4)*(N[...,2]>0);mix(B*1.5+.05,w*.7)
    if sheen is not None:
        f=sst(-.2,.9,N[...,1])*.35;mix(rgb(sheen),f)
    col*=(.93+.14*n3)[...,None]
    cav=.62+.38*ao;tint=np.stack([cav**.75,cav**1.05,cav**1.1],-1);col=col*tint
    # normal map from height
    h=n3*.0006+fbm(Q,520,2,77)*.00045+lm*noise(Q*np.array([1,.1,.3]),700,5)*.0007-bm*.0002*0
    if age:
        w=noise(Q*np.array([.12,1,.12])+n1[...,None]*.02,330,8);h-=age*.0014*sst(.45,.75,w)*head;h-=age*.0007*sst(.5,.8,fbm(Q,120,3,3))
    if vein:
        q=np.abs(fbm(Q,17,3,41)-.5);h+=vein*.0016*np.exp(-(q/.018)**2)*(1-head)*sst(.0,.4,hand+sst(.25,.5,np.abs(P[...,0])/s))
    px=1.0/size*3.2   # approx metres per texel
    gy,gx=np.gradient(h);k=1/px*2.2
    nrm=np.stack([-gx*k,gy*k,np.ones_like(h)],-1);nrm/=np.linalg.norm(nrm,axis=-1,keepdims=True)
    rough=.56-.16*lm*(0 if male else 1)-.06*lm-.07*sst(.3,1,nose)*head+.10*n3+.05*foot
    Image.fromarray((np.clip(col,0,1)*255).astype('u1')).save(out+'_c.jpg',quality=88)
    n8=(np.clip(nrm*.5+.5,0,1)*255).astype('u1');n8[...,2]=(np.clip(rough,0,1)*255)   # xy normal, b=rough
    Image.fromarray(n8).resize((size,size)).save(out+'_n.jpg',quality=86)
