import numpy as np
from chrlib import *
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as nd
def tmag(*n):
    m=sum(np.linalg.norm(target(x),axis=1) for x in n);return m/m.max()
def rgb(h):h=h.lstrip('#');c=np.array([int(h[i:i+2],16) for i in(0,2,4)])/255;return c   # sRGB space painting
MHD='/home/user/dl/mhd/x/usr/share/makehuman/data/skins/textures/'   # MakeHuman's photo-based skins, marked CC0 / public domain on the images themselves
WIN=(.755,.255,1.,.705)   # the part of the body UV that holds the face and ears gets its own texture (u0,v0,u1,v1)
def split_face(b,name='face'):
    """cut the face out of a body part and give it UVs over its own texture"""
    import copy
    lo=np.array(WIN[:2]);hi=np.array(WIN[2:]);ok=((b.uv>lo+.002)&(b.uv<hi+.0005)).all(1)[b.F].all(1);f=copy.copy(b);f.morphs=dict(b.morphs);f.sub(ok);b.sub(~ok);f.name=name;f.mat='face';f.uv=np.clip((f.uv-lo)/(hi-lo),0,1);return f
_ph={}
def photo(name):
    """skin photo as log ratio to its own mean tone: (detail, broad shading), so any base tone can wear it"""
    if name not in _ph:
        a=np.asarray(Image.open(MHD+name+'.png').convert('RGB'),float)/255;l=np.log(np.maximum(a,.02));m=np.median(l[int(2048*.42):int(2048*.62),int(2048*.80):int(2048*.94)].reshape(-1,3),0)
        l=l-m;lo=np.stack([nd.gaussian_filter(l[...,k],14) for k in range(3)],-1);_ph[name]=(l-lo,lo)
    return _ph[name]
def samp(img,uv):
    y=(1-uv[...,1])*2048-.5;x=uv[...,0]*2048-.5;return np.stack([nd.map_coordinates(img[...,k],[y,x],order=1,mode='nearest') for k in range(img.shape[2])],-1)
def picture(who,flat=.6,lift=1.):
    """face colours taken from a picture (tools/face): evened out so that the game's own light can do the shading. Returns (rgb, confidence, skin tone)"""
    a=np.asarray(Image.open(f'face/{who}_face.png'),float)/255;c,w=a[...,:3],a[...,3];l=np.log(np.maximum(c,.012));L=l.mean(-1);n=c.shape[0]
    core=(w>.8);med=np.median(l[core&(L>np.percentile(L[core],35))],0);sk=core&(np.abs(l-med).max(-1)<.75);sk=nd.binary_opening(sk,iterations=2);g=lambda x,s:nd.gaussian_filter(x,s*n/1280)
    k=g(sk.astype(float),70)+1e-3;low=np.stack([g(np.where(sk,l[...,j]-med[j],0),70)/k for j in range(3)],-1);low*=np.clip(k*3,0,1)[...,None]
    l=l-flat*low;return np.clip(np.exp(l)*lift,0,1),w,np.exp(np.median(l[sk],0))*lift
def browhairs(H,P,N,size,brow,male,shape,seed,thick=1.):
    """draw every eyebrow hair into the texture: (x,y) on the face -> texel through the painted positions"""
    from PIL import ImageDraw
    SS=3;im=Image.new('L',(size*SS,size*SS),0);d=ImageDraw.Draw(im);r=rng(seed+70);s=H.scale;yy,xx=np.mgrid[0:size,0:size]
    for sg,e in((1,H.J[BI['eyeL']]),(-1,H.J[BI['eyeR']])):
        x=(P[...,0]-e[0])*sg/s;y=(P[...,1]-e[1])/s;m=(x>-.032)&(x<.045)&(y>.004)&(y<.05)&(N[...,2]>.05)&(P[...,2]>e[2]-.02*s);t=cKDTree(np.c_[x[m],y[m]]);px=np.c_[xx[m],yy[m]]+.5
        cen=lambda u:.0195+shape[0]*.001+.0062*np.sin(np.clip(u,0,1)*np.pi*.62+.15)-.0115*max(u-.70,0)+shape[1]*.004*max(.5-u,0)
        n=int((560 if male else 440)*brow)
        for i in range(n):
            u=r.random()**.95;h=(.0044 if male else .0031)*brow**.6*(np.interp(u,[0,.12,.45,1],[.75,1,.86,.16]));v=np.clip(r.normal()*.5,-1,1);x0=u*.050-.0195;y0=cen(u)+v*h
            a=np.interp(u,[0,.10,.35,.7,1],[1.25,.85,.32,-.10,-.42])-v*.38+r.normal()*.10;L=np.interp(u,[0,.2,.8,1],[.0058,.0078,.0066,.0045])*(.7+.5*r.random());k=np.linspace(0,1,5)
            a2=a-k*.45;q=np.c_[x0+np.cumsum(np.cos(a2))*L/5,y0+np.cumsum(np.sin(a2))*L/5];dd,ii=t.query(q,4);w=1/(dd+1e-5);w/=w.sum(1,keepdims=True)
            if dd.max()>.0015:continue
            z=(px[ii]*w[...,None]).sum(1)*SS;o=int(255*(.62+.38*r.random())*np.interp(u,[0,.05,.22],[.25,.55,1]))
            for j in range(4):d.line([tuple(z[j]),tuple(z[j+1])],fill=int(o*(1-.18*j)),width=max(1,int(round((3.9-.7*j)*thick*size/1280))))
    a=np.asarray(im.resize((size,size),Image.LANCZOS),float)/255;soft=nd.gaussian_filter(a,2.2);return np.clip(a*1.3+soft*.45,0,1)
def paint(H,body,out,base='#8a5a3c',lip='#8c4a42',red='#a04a38',dark='#4a2c22',size=2048,male=True,stubble=.0,age=0.,brow=1.,browcol='#17100d',kohl=0.,sheen=None,vein=0.,seed=1,sindoor=0,scars=0,mouthdark=.4,henna=0,scalp=None,browshape=(0,0),skin=None,facesize=1280,browthick=1.,pic=None,pictop=9.):
    for win,sz,suf in((None,size,''),(WIN,facesize,'f')):_paint(H,body,out+suf,win,base,lip,red,dark,sz,male,stubble,age,brow,browcol,kohl,sheen,vein,seed,sindoor,scars,mouthdark,henna,scalp,browshape,skin or ('old' if age>.8 else 'middleage' if age>.3 else 'young')+('_lightskinned_male_diffuse' if male else '_lightskinned_female_diffuse')+('' if age>.3 else '2' if male else '3'),browthick,pic,pictop)
def _paint(H,body,out,win,base,lip,red,dark,size,male,stubble,age,brow,browcol,kohl,sheen,vein,seed,sindoor,scars,mouthdark,henna,scalp,browshape,skin,browthick,pic=None,pictop=9.):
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
    A=np.c_[V[vi],H.N[vi],masks[vi],body.ao[:,None],body.uv]
    uv=body.uv if win is None else (body.uv-win[:2])/(np.array(win[2:])-win[:2])
    im,cov=raster(uv,body.F,A,size);UV=im[...,16:18]
    P=im[...,:3];N=im[...,3:6];lipm,chk,nose,bag,hand,tip,head,foot,ear=[im[...,6+i] for i in range(9)];ao=im[...,15]
    Q=P/s
    n1=fbm(Q,9,4,seed);n2=fbm(Q,45,4,seed+9);n3=fbm(Q,260,3,seed+20);
    B=rgb(base);col=np.ones((size,size,3))*B
    def mix(c,w):
        nonlocal col
        col=col*(1-w[...,None])+np.asarray(c)*w[...,None]
    R=rgb(red);Dk=rgb(dark)
    mix(B*1.06,sst(.45,.75,n1)*.25);mix(B*.94,sst(.55,.3,n1)*.25)
    pd,pb=photo(skin);pd=samp(pd,UV);pb=samp(pb,UV);lum=pd.mean(-1)
    hairy=0*n1
    if scalp is not None:
        from wear import Head
        ec=(eL+eR)/2;hairy=sst(-.014,.0,Head(H).line(P[...,0]-ec[0],P[...,1]-ec[1],P[...,2]-ec[2],s))*head
    g=(1-hairy)[...,None];col=col*np.exp(np.clip(pd,-.8,.5)*1.05*g+np.clip(pb,-.45,.28)*np.array([.55,.62,.62])*g)
    # red zones
    mix(R,chk*head*.12);mix(R,sst(.25,1,nose)*.10*head);mix(R,ear*.16);mix(R,tip*.2)
    for j in('farmL','farmR','shinL','shinR'):
        d=np.linalg.norm(P-H.J[BI[j]],axis=-1)/s;mix(Dk*.6+B*.4,np.exp(-(d/.055)**2)*.35)
    # palms/soles lighter
    palm=hand*sst(.1,.7,-N[...,1]*.0+(-(N[...,0]*np.sign(P[...,0]))))*1
    mix(B*.7+np.array([.95,.72,.6])*.3,np.clip(palm,0,1)*.6)
    if henna:mix(rgb('#7a2416'),np.clip(tip*1.2,0,1)*.75*henna)
    # eye sockets
    for e in(eL,eR):
        d=np.sqrt(((P[...,0]-e[0])/1.25)**2+((P[...,1]-e[1])/.95)**2+((P[...,2]-e[2])/1.6)**2)/s
        mix(Dk,np.exp(-(d/.021)**2)*.07*head)
    lv=np.unique(BF[np.isin(BG,['helper-%s-eyelashes-%d'%(a,b) for a in 'lr' for b in(1,2)])]);lt=cKDTree(V[lv]);bt=cKDTree(V[np.unique(H.Fb)]);
    dl=np.linalg.norm(P-(eL+eR)/2,axis=-1)<.075*s;q=np.zeros((size,size));dd,_=lt.query(P[dl]);q[dl]=np.exp(-(dd/s/(.0011+.0010*max(kohl,0)))**2);mix([.045,.028,.026],q*max(kohl,.22)*head)
    mix(Dk,sst(.3,1,bag)*.22*(1+age)*head)
    # lips
    L=rgb(lip);lm=sst(.10,.38,lipm)*head
    fine=.88+.24*noise(Q*np.array([1,.12,.4]),900,5);mix(L,lm*.62);col=np.where((lm>.05)[...,None],col*(1-lm[...,None]*(1-fine[...,None])),col)
    # nails
    # brow underpaint
    bm=np.zeros((size,size))
    if win is not None and pic is None:bm=browhairs(H,P,N,size,brow,male,browshape,seed,browthick);mix(rgb(browcol),np.clip(bm,0,1)*.93)
    # hairline scalp darkening + stubble
    hc=(H.J[BI['eyeL']]+H.J[BI['eyeR']])/2;yy=(P[...,1]-hc[1])/s;zz=(P[...,2]-hc[2])/s;xx=np.abs(P[...,0])/s
    if scalp is not None:
        from wear import Head
        hm=Head(H).line(P[...,0]-hc[0],P[...,1]-hc[1],P[...,2]-hc[2],s)+.006*(noise(Q,420,6)-.5)+.004*(noise(Q,150,7)-.5)
        ed=np.full((size,size),1.);near=(head>.3)&(ear>-.01)&(np.abs(P[...,0])>.045*s);ed[near]=Head(H).ear.query(P[near])[0]/s
        mix(np.array(scalp),sst(-.010,.012,hm)*head*sst(.004,.010,ed)*.94)
    if stubble:
        jaw=head*sst(-.044,-.072,yy-.6*np.clip(-zz-.025,0,.05))*sst(-.115,-.05,zz)*(1-lm);musta=head*np.exp(-(((yy+.052)/.008)**2+(xx/.026)**4))
        k=np.clip(np.maximum(jaw*sst(.012,.03,xx+np.clip(-yy-.07,0,1)*2),musta),0,1);mix(rgb('#20262b'),np.clip(k*stubble*(.7+.6*n3),0,.9))
    if scars:
        for i in range(scars):
            r=rng(100+i);c=H.J[BI['chest']]+np.array([r.uniform(-.17,.17),r.uniform(-.12,.10),0])*s;a=r.uniform(-1,1);dx=(P[...,0]-c[0]);dy=(P[...,1]-c[1])
            u=dx*np.cos(a)+dy*np.sin(a);v=-dx*np.sin(a)+dy*np.cos(a);w=np.exp(-(v/.0035/s)**2-(u/.035/s)**4)*(N[...,2]>0);mix(B*1.5+.05,w*.7)
    if sheen is not None:
        f=sst(-.2,.9,N[...,1])*.35;mix(rgb(sheen),f)
    col*=(.93+.14*n3)[...,None]
    cav=.72+.28*ao;tint=np.stack([cav**.9,cav**1.02,cav**1.05],-1);col=col*tint
    if win is not None and pic is not None:
        pc,pw,_=pic;ev=np.nonzero(tmag('ears/l-ear-scale-incr','ears/r-ear-scale-incr')>.12)[0];de=np.full((size,size),1.);nr=(head>.2)&(np.abs(P[...,0])>.04*s);de[nr]=cKDTree(V[ev]).query(P[nr])[0]/s
        jy=(P[...,1]-(eL+eR)[1]/2)/s;low=sst(-.03,-.05,jy);w=pw*sst(pictop+.004,pictop-.004,jy)*sst(.3,.9,head)*sst(.004,.016,de)*sst(-.125,-.095,jy);w=nd.gaussian_filter(w,3)*np.clip(pw*3,0,1);w=np.where(cov>0,w,0);col=col*(1-w[...,None])+pc*w[...,None]
        dk=sst(-.75,-1.25,np.log(pc.mean(-1)+.01)-np.log(pic[2].mean()))*sst(.050,.060,np.abs(P[...,0])/s)*sst(-.02,.005,jy+.0);dk=np.clip(nd.gaussian_filter(dk,9)*1.2,0,1)*head;tex_=(.8+.4*noise(Q*np.array([.25,1,.25]),700,3))[...,None];col=col*(1-.9*dk[...,None])+np.array(scalp if scalp is not None else [.05,.04,.03])*tex_*.9*dk[...,None]
        col=col*(1-(q*max(kohl,.22)*head)[...,None]*.8)
    # normal map from height
    h=n3*.00022+fbm(Q,520,2,77)*.00022+np.clip(lum,-.35,.25)*(.0011+.0008*age)*(1-hairy)-sst(.60,.80,noise(Q,1150,31))*.00010*head+lm*noise(Q*np.array([1,.1,.3]),700,5)*.0007-bm*.0002*0
    if age:
        w=noise(Q*np.array([.12,1,.12])+n1[...,None]*.02,330,8);h-=age*.00022*sst(.45,.75,w)*head;h-=age*.00025*sst(.5,.8,fbm(Q,120,3,3))
    if vein:
        q=np.abs(fbm(Q,17,3,41)-.5);h+=vein*.0016*np.exp(-(q/.018)**2)*(1-head)*sst(.0,.4,hand+sst(.25,.5,np.abs(P[...,0])/s))
    wx,wy=(1,1) if win is None else (win[2]-win[0],win[3]-win[1]);px=1.0/size*3.2   # approx metres per texel
    gy,gx=np.gradient(h);k=1/px*2.2
    nrm=np.stack([-gx*k/wx,gy*k/wy,np.ones_like(h)],-1);nrm/=np.linalg.norm(nrm,axis=-1,keepdims=True)
    rough=.56-.16*lm*(0 if male else 1)-.06*lm-.07*sst(.3,1,nose)*head+.10*n3+.05*foot
    Image.fromarray((np.clip(col,0,1)*255).astype('u1')).save(out+'_c.jpg',quality=88,subsampling=0)
    n8=(np.clip(nrm*.5+.5,0,1)*255).astype('u1');n8[...,2]=(np.clip(rough,0,1)*255)   # xy normal, b=rough
    Image.fromarray(n8).save(out+'_n.jpg',quality=86)
