from garb import *
import trimesh
UP=np.array([0,1.,0])
def nrmz(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def frames(P,closed=False,up=None):
    T=nrmz((np.roll(P,-1,0)-np.roll(P,1,0)) if closed else np.gradient(P,axis=0));n=np.zeros_like(P)
    u=np.array([0,0,1.]) if up is None else np.asarray(up,float)
    if abs(T[0]@u)>.95:u=np.array([1.,0,0])
    n[0]=nrmz(u-T[0]*(T[0]@u))
    for i in range(1,len(P)):v=n[i-1]-T[i]*(T[i]@n[i-1]);n[i]=nrmz(v)
    if closed:
        e=n[-1]-T[0]*(T[0]@n[-1]);a=np.arctan2(np.cross(n[0],nrmz(e))@T[0],n[0]@nrmz(e));q=-a*np.arange(len(P))/len(P);b=np.cross(T,n);n=n*np.cos(q)[:,None]+b*np.sin(q)[:,None]
    return T,n,np.cross(T,n)
def tube(P,r,sides=6,closed=False,flat=1.,up=None,cap=True,twist=0):
    P=np.asarray(P,float);n=len(P);r=np.broadcast_to(r,(n,)).astype(float);T,N,B=frames(P,closed,up);a=np.arange(sides)/sides*2*np.pi+np.linspace(0,twist,n)[:,None]
    V=P[:,None]+r[:,None,None]*(np.cos(a)[...,None]*N[:,None]+np.sin(a)[...,None]*B[:,None]*flat)
    F=[]
    i=np.arange(n*sides).reshape(n,sides)
    m=n if closed else n-1
    a0=i[np.arange(m)];b0=i[(np.arange(m)+1)%n];F=np.stack([a0,np.roll(a0,-1,1),np.roll(b0,-1,1),b0],-1).reshape(-1,4)
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];uv=np.stack([np.tile(np.arange(sides)/sides,n),np.repeat(L,sides)],1)
    return V.reshape(-1,3),F,uv
def merge(L):
    V=[];F=[];U=[];o=0
    for v,f,u in L:V.append(v);F.append(quads2tris(f)+o);U.append(u);o+=len(v)
    return np.concatenate(V),np.concatenate(F),np.concatenate(U)
def loop(H,c,ax,off,bones,n=48):
    """body outline around point c in the plane normal to ax"""
    w=WEIGHTS[:,[BI[b] for b in bones]].sum(1);F=clean(quads2tris(H.Fb));F=F[(w[F]>.4).all(1)];m=trimesh.Trimesh(H.V,F,process=False);ax=nrmz(np.asarray(ax,float))
    s=trimesh.intersections.mesh_plane(m,ax,c).reshape(-1,3)
    u=nrmz(np.cross(ax,[0,0,1.]) if abs(ax[2])<.9 else np.cross(ax,[1.,0,0]));v=np.cross(ax,u);p=np.stack([(s-c)@u,(s-c)@v],1);cc=(p.max(0)+p.min(0))/2;p-=cc
    th=np.arange(n)/n*2*np.pi;D=np.stack([np.cos(th),np.sin(th)],1);h=(p@D.T).max(0);k=np.cos(th[:,None]-th[None]);r=np.min(np.where(k>.05,h[None]/np.maximum(k,.05),9),1)+off
    return c+(cc[0]+r[:,None]*D[:,:1])*u+(cc[1]+r[:,None]*D[:,1:])*v
def blob(c,r,sub=1,sq=(1,1,1)):
    m=trimesh.creation.icosphere(sub,1.);return m.vertices*np.asarray(sq)*r+c,m.faces,m.vertices[:,:2]
def ornament(H,items,name='gold',mat='gold',mask=None,k=6,col=None,rigid=None,sway=None):
    V,F,U=merge(items)
    if rigid:W=np.zeros((len(V),len(BN)));W[:,BI[rigid]]=1
    else:W=H.wnear(V,k,mask)
    return Part(name,mat,V,F,W,U,col=col,sway=sway)
def lerp(a,b,t):return a+(b-a)*t
# ----------- torso wrap and shoulder cloth
def wrap(H,y0,y1,off=.008,nu=150,nv=34,fold=.0035,tilt=.03):
    ys=np.linspace(y0,y1,nv);R=[];C=[]
    for y in ys:th,r,cz=section(H,y,n=nu);R.append(r);C.append(cz)
    R=np.array(R);C=np.array(C)
    from scipy.ndimage import gaussian_filter1d as g
    R=g(R,1.2,axis=0);C=g(C,1.5);yy=ys[:,None]+tilt*np.sin(th)[None]*np.linspace(.0,1,nv)[:,None]
    f=np.sin(yy*230+np.sin(th*2+1)*2.2+th*1.5)*.6+np.sin(yy*410-th*3)*.4
    R=R+off+fold*f;V=np.stack([np.sin(th)*R,yy,np.cos(th)*R+C[:,None]],-1).reshape(-1,3);F=grid(nu,nv,True)
    V=pushout(H,V,off*.6);uv=np.stack([np.tile(th*.15,nv),np.repeat(ys-y0+.2,nu)],1);return V,F,uv
def torso_surface(H,y,th,cache={}):
    k=(id(H),round(float(y),3))
    if k not in cache:cache[k]=section(H,y)
    t,r,cz=cache[k];rr=np.interp(th%(2*np.pi),np.r_[t,2*np.pi],np.r_[r,r[0]]);return np.array([np.sin(th)*rr,y,np.cos(th)*rr+cz]),np.array([np.sin(th),0,np.cos(th)])
def pallu(H,side=1,y0=None,th0=-.55,width=.2,tail=.75,n=70,m=26,gather=5,amp=.010,off=.016,shoulder=.62,frames=26,front_tail=0,**k):
    """band from the waist, across the chest, over the shoulder (side=+1 left) and down the back"""
    s=H.scale;sh=lerp(H.J[BI['neck']],H.J[BI['uarmL']],shoulder).copy();ytop=None
    vi=np.unique(H.Fb);q=H.V[vi];wt=WEIGHTS[vi][:,[BI['clavL'],BI['chest'],BI['uarmL']]].sum(1);near=q[(np.hypot(q[:,0]-sh[0],(q[:,2]-sh[2]))<.03)&(wt>.6)];ytop=near[:,1].max();top=np.array([sh[0],ytop+off*.8,near[near[:,1].argmax(),2]])
    y0=y0 or H.J[BI['spine2'],1]-.03
    P=[];N=[]
    ya=H.J[BI['uarmL'],1]-.035
    for t in np.linspace(0,1,26):
        y=lerp(y0,ya,t);th=lerp(th0,np.arctan2(sh[0],.13),t**.9);p,nn=torso_surface(H,y,th);P.append(p+nn*off);N.append(nn)
    f=P[-1]
    pb,nb=torso_surface(H,ya,np.pi-np.arctan2(sh[0],.12));pb=pb+nb*off
    for t in np.linspace(.12,.88,10):
        a=t*np.pi;P.append(np.array([lerp(f[0],pb[0],t)*(1-np.sin(a))+top[0]*np.sin(a),0,0])+[0,f[1]+(top[1]-f[1])*np.sin(a)**.7,lerp(f[2],pb[2],.5-.5*np.cos(a))]);N.append(nrmz(np.array([0,np.sin(a),np.cos(a)])))
    P.append(pb);N.append(nb);y=pb[1];zb=pb[2]
    while y>ya-tail:
        y-=.022;p=None
        if y>H.J[BI['thighL'],1]-.05:
            q_,_=torso_surface(H,y,np.pi-.62);zb=min(zb,q_[2]-off)
        P.append(np.array([pb[0]*1.0,y,zb]));N.append(np.array([0,0,-1.]))
    P=np.array(P);N=nrmz(np.array(N))
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n=int(L[-1]/.016);x=np.linspace(0,L[-1],n)
    from scipy.ndimage import gaussian_filter1d as g
    P=np.stack([np.interp(x,L,P[:,i]) for i in range(3)],1);N=np.stack([np.interp(x,L,N[:,i]) for i in range(3)],1);P=g(P,1.5,axis=0);N=nrmz(g(N,2.5,axis=0))
    T=nrmz(np.gradient(P,axis=0));B=nrmz(np.cross(N,T));vv=np.linspace(-.5,.5,m)
    sq=np.interp(x,[0,L[25]*.8,L[30],L[36],L[-1]],[.7,1.05,.62,.8,1.15])  # gathered on the shoulder
    ph=vv*gather*2*np.pi;G=np.sin(ph[None]+np.sin(x*3)[:,None]*.6)*amp
    V=P[:,None]+B[:,None]*(vv[None,:,None]*width*sq[:,None,None])+N[:,None]*(G[...,None]+.002)
    V=V.reshape(-1,3);F=grid(m,n);V=pushout(H,V,.009)
    pin=np.zeros((n,m));pin[:3]=1;ish=np.abs(x-(L[30])).argmin();pin[ish-4:ish+5]=.9
    if frames:V=drape(V,F,pin.ravel(),[body_col(H)]+k.pop('cols',[]),frames=frames,**k)
    V=pushout(H,relax(V,F,2,.45),.006)
    tm=lambda q:q[:,1]>-9
    W=H.wnear(V,10,lambda q:(np.abs(q[:,0])<H.J[BI['uarmL'],0]*1.02));  ab=[BI[b+S_] for b in('uarm','farm','ftw','hand') for S_ in 'LR'];W[:,ab]=0;W/=W.sum(1,keepdims=True);W=smoothW(V,F,W,14)
    xl=np.repeat(x,m);sway=np.clip((xl-L[36])/(L[-1]-L[36]),0,1)**1.2*.9
    uv=np.stack([np.repeat(x,m),np.tile((vv+.5)*width,n)],1);return V,F,uv,W,sway
# ----------- hair
class Head:
    def __init__(s,H):
        s.H=H;e=(H.J[BI['eyeL']]+H.J[BI['eyeR']])/2;s.e=e;k=H.scale;s.c=e+np.array([0,.022,-.085])*k
        vi=np.unique(H.Fb);w=WEIGHTS[vi][:,[BI['head'],BI['jaw'],BI['neck']]].sum(1);vi=vi[w>.6];q=H.V[vi]-s.c;ear=(tm(vi)>.05);s.ear=cKDTree(H.V[vi[tm(vi)>.12]])
        vi=vi[~ear];q=H.V[vi]-s.c;s.r=np.linalg.norm(q,axis=1);s.t=cKDTree(q/s.r[:,None]);s.vi=vi
    def R(s,d):
        dd,i=s.t.query(nrmz(d),6);w=1/(dd+.01)**2;w/=w.sum(-1,keepdims=True);return (s.r[i]*w).sum(-1)
    def line(s,x,y,z,k=1):
        """signed height above the hairline (positive = hair)"""
        z=z/k;y=y/k;x=np.abs(x)/k
        h=np.interp(z,[-.16,-.12,-.095,-.075,-.05,-.03,.0,.03],[-.085,-.075,-.05,-.022,.008,.036,.060,.066]);return y-h
    def mask(s,V):p=V-s.e;return s.line(p[:,0],p[:,1],p[:,2],s.H.scale)
    def roots(s,n,seed=0,lo=.0,hi=1.):
        r=rng(seed);out=[]
        while len(out)<n:
            d=nrmz(r.normal(size=(4000,3)));p=s.c+d*s.R(d)[:,None];m=s.mask(p);de,_=s.ear.query(p);out+=list(p[(m>lo)&(m<hi)&(de>.007*s.H.scale)])
        P=np.array(out);  # thin to an even spread
        keep=[P[0]];D=np.linalg.norm(P-P[0],axis=1)
        for _ in range(min(n,len(P))-1):i=D.argmax();keep.append(P[i]);D=np.minimum(D,np.linalg.norm(P-P[i],axis=1))
        return np.array(keep)
def tm(vi):
    a=np.linalg.norm(target('ears/l-ear-scale-incr'),axis=1)+np.linalg.norm(target('ears/r-ear-scale-incr'),axis=1);return (a/a.max())[vi]
def slerp(a,b,t):
    a=nrmz(a);b=nrmz(b);o=np.arccos(np.clip((a*b).sum(-1),-1,1));o=np.maximum(o,1e-3);return (np.sin((1-t)*o)[...,None]*a+np.sin(t*o)[...,None]*b)/np.sin(o)[...,None]
def swept(hd,root,bun,via=None,n=16,lift=.004,end=0.,wob=.0,r=None):
    d0=root-hd.c;d1=bun-hd.c;t=np.linspace(0,1,n)
    D=slerp(np.tile(nrmz(d0),(n,1)),np.tile(nrmz(d1),(n,1)),t)
    if via is not None:
        A=slerp(np.tile(nrmz(d0),(n,1)),np.tile(nrmz(via),(n,1)),t);D=nrmz(A*(1-t[:,None])+slerp(np.tile(nrmz(via),(n,1)),np.tile(nrmz(d1),(n,1)),t)*t[:,None])
    if wob:D=nrmz(D+wob*np.stack([np.sin(t*9+r[0]*9),np.sin(t*7+r[1]*9),np.sin(t*8+r[2]*9)],1)*np.sin(t*np.pi)[:,None])
    R=hd.R(D)+.0012+lift*(.25+.75*np.sin(np.clip(t*3,0,1)*np.pi/2));P=hd.c+D*R[:,None]
    if end:P=lerp(P,bun,(sst(1-end,1,t))[:,None])
    return P
def ribbon(P,N,w,i,n=None):
    """one card of hair along path P: three vertices across, rounded normals; uv.x holds the card number, uv.y runs root to tip"""
    m=len(P);t=np.linspace(0,1,m);T=nrmz(np.gradient(P,axis=0));N=nrmz(N-T*(N*T).sum(1,keepdims=True));B=np.cross(T,N);w=np.broadcast_to(w,m)[:,None];V=[];Q=[]
    for u in(-1,0,1):V.append(P+B*w*.5*u+N*w*.05*(1-abs(u)));Q.append(nrmz(N+B*u*.16))
    V=np.stack(V,1).reshape(-1,3);Q=np.stack(Q,1).reshape(-1,3);uv=np.stack([np.tile(i+np.array([.02,.5,.98]),m),np.repeat(t,3)],1)
    a=np.arange(m-1)[:,None]*3+np.array([[0,1]]);a=a.ravel();return V,np.stack([a,a+1,a+4,a+3],1),uv,Q
def cards(H,items,name,col,rnd=.25,seed=0,W=None,sway=None):
    r=rng(seed);V=np.concatenate([x[0] for x in items]);o=np.cumsum([0]+[len(x[0]) for x in items[:-1]]);F=np.concatenate([x[1]+k for x,k in zip(items,o)]);U=np.concatenate([x[2] for x in items]);N=np.concatenate([x[3] for x in items])
    C=np.concatenate([np.tile(np.array(col)*(1+rnd*(r.random()*2-1)),(len(x[0]),1)) for x in items])
    if W is None:W=np.zeros((len(V),len(BN)));W[:,BI['head']]=1
    return Part(name,'strand',V,F,W,U,col=C,sway=sway,N=N,double=True)
def comb(hd,p,bun,i,w,q,via=None,lift=.003,n=12,wob=.03,end=.2):
    P=swept(hd,p,bun,via,n=n,lift=lift,end=end,wob=wob,r=q);t=np.linspace(0,1,n);return ribbon(P,nrmz(P-hd.c),w*(1-.45*sst(.6,1,t)),i)
def backward(hd):
    """comb over the crown instead of across the face"""
    return lambda p:np.array([(p-hd.c)[0]*7,.95,-.15]) if p[2]>hd.c[2]-.01 and p[1]>hd.c[1] else (np.array([np.sign(p[0])*.95,.05,-.25]) if p[2]>hd.c[2]-.01 else None)
def finehair(H,hd,bun,n=420,seed=11,col=(.06,.04,.035),r0=.0011,band=.016,via=None,lift=.0018):
    """the hairline: many narrow cards with soft roots"""
    r=rng(seed);it=[];k=H.scale
    for i,p in enumerate(hd.roots(int(n*.8),seed,-.0045,band)):
        q=r.random(3);it.append(comb(hd,p,bun,-i-1,(.0085+.004*q[1])*k,q,via(p) if via else None,lift+.0025*q[0]))
    return cards(H,it,'fine',col,.10,seed)
def scalpcap(H,hd,off=.0012,col=(.05,.035,.03)):
    Fb=H.Fb;m=hd.mask(H.V)+.004*np.sin(H.V[:,0]*400);e=tm(np.arange(len(H.V)))
    w=WEIGHTS[:,BI['head']]+WEIGHTS[:,BI['neck']];ok=((m>.007)&(w>.5)&(e<.2))[Fb].all(1);u,i=np.unique(Fb[ok],return_inverse=True)
    V=H.V[u]+H.N[u]*off;return Part('cap','hair',V,i.reshape(-1,4),WEIGHTS[u],col=np.array(col))
def hairpart(H,items,name='hair',col=(.10,.07,.055),rnd=.25,seed=0,rigid='head',W=None,sway=None):
    r=rng(seed);C=np.concatenate([np.tile(np.array(col)*(1+rnd*(r.random()*2-1)),(len(v),1)) for v,_,_ in items]);V,F,U=merge(items)
    if W is None:
        if rigid:W=np.zeros((len(V),len(BN)));W[:,BI[rigid]]=1
        else:W=H.wnear(V,8)
    return Part(name,'hair',V,F,W,U,col=C,sway=sway)
def matted(H,hd,bun,n=150,r0=.0055,seed=0,col=(.10,.068,.05),loose=16,looselen=.26,bunr=.036,coils=3,beard=False):
    """ascetic's matted locks: ropes swept up into a coiled topknot"""
    r=rng(seed);it=[];k_=H.scale
    for i,p in enumerate(hd.roots(int(n*1.15),seed,.004)):
        q=r.random(3);it.append(comb(hd,p,bun,i,(.014+.006*q[1])*k_,q,None,.0035+.0055*q[0],13,.045,.28))
    locks=cards(H,it,'locks',col,.14,seed);it=[]
    ax=nrmz(bun-hd.c);u=nrmz(np.cross(ax,[1.,0,0]));v=np.cross(ax,u)
    for c in range(coils*3):
        k=c%3;h=(c//3);n_=46;a=np.linspace(0,2*np.pi*1.25,n_)+k*2.1+h;R=bunr*(1-.24*h)+.006*np.sin(a*3+k);z=.004+h*.017+.005*k+.004*np.sin(a*2+c)
        P=bun+ax*np.asarray(z)[:,None]+u*(np.cos(a)*R)[:,None]+v*(np.sin(a)*R)[:,None];it.append(tube(P,.0105*(1+.12*np.sin(a*7)),7,flat=.85))
    it.append(blob(bun+ax*.018,bunr*.95,2,(1,.9,1)))
    main=hairpart(H,it,col=col,seed=seed);out=[locks]+([main] if coils else [])
    if loose:
        it=[];ro=hd.roots(500,seed+5,.0,.03);ro=ro[ro[:,2]<hd.e[2]-.085*H.scale];ro=ro[r.permutation(len(ro))[:loose]];nk=H.J[BI['neck']];sw=[]
        i=0
        for p in ro:
            q=r.random(3);L=looselen*(.6+.6*q[0]);t=np.linspace(0,1,15);d=nrmz((p-hd.c)*[1,0,1]);P=p+d*(.012*np.sin(t*np.pi*.5)+.012*q[1]*t)[:,None]-UP*(t*L)[:,None]+np.c_[np.sin(t*7+q[2]*9)*.006,0*t,np.cos(t*6+q[1]*9)*.004]
            P=pushout(H,P,.010)
            for k in range(3):
                a=k*2.1+q[2]*6;sd=np.cross(d,UP);o=(d*np.cos(a)+sd*np.sin(a));it.append(ribbon(P+o*(.0035*(1-.4*t))[:,None]+sd*(.004*np.sin(t*5+a)*t)[:,None],np.tile(nrmz(o+d*.8),(15,1)),(.013+.006*q[1])*(1-.55*t**2),i));i+=1;sw+=list(np.repeat(t**1.5*.45,3))
        V=np.concatenate([x[0] for x in it]);W=H.wnear(V,8);tt=np.tile(np.repeat(np.linspace(0,1,15),3),len(it));hW=np.zeros_like(W);hW[:,BI['head']]=1;f=sst(.1,.8,tt)[:,None];W=hW*(1-f)+W*f;out.append(cards(H,it,'loose',col,.25,seed+1,W=W,sway=np.array(sw)))
    return out
def beard(H,hd,n=170,length=.07,seed=3,col=(.10,.07,.05),r0=.0024,musta=True,wild=.3,chin=1.6):
    """beard and moustache strands rooted on the jaw"""
    r=rng(seed);vi=np.unique(H.Fb);p=H.V[vi]-hd.e;k=H.scale;x,y,z=np.abs(p[:,0])/k,p[:,1]/k,p[:,2]/k
    lip=np.linalg.norm(target('mouth/mouth-upperlip-volume-incr'),axis=1)+np.linalg.norm(target('mouth/mouth-lowerlip-volume-incr'),axis=1);lip=(lip/lip.max())[vi]
    w=WEIGHTS[vi][:,[BI['head'],BI['jaw'],BI['neck']]].sum(1)
    jaw=(y<-.052-.0*z)&(y>-.118)&(z>-.085)&(w>.9)&(lip<.06)&((y<-.078)|(x>.034))&(y<-.035-.35*np.clip(.02-z,0,.05)*0)
    side=(x>.052)&(y<-.0)&(y>-.09)&(z>-.075)&(z<-.02)&(w>.9)&(tm(vi)<.02)
    m=np.nonzero(jaw|side)[0];m=m[r.integers(0,len(m),int(n*2.4))];it=[];base=[]
    def strand(o,N,L,out,rad):
        t=np.linspace(0,1,9);q=r.random(3)-.5;P=o+N*(out*np.sin(t*1.6))[:,None]*1.-UP*(t**1.25*L)[:,None]+np.c_[np.sin(t*5+q[0]*9)*.006*wild*t,0*t,(.02*t*L/.07+np.cos(t*4+q[1]*9)*.006*wild*t)]
        it.append(ribbon(P,np.tile(nrmz(N+[0,.15,.25]),(9,1)),rad*2.6*(1-.8*t**1.5),len(it)));base.append(o)
    jit=lambda:r.normal(size=3)*.0025
    for i in m:
        o=H.V[vi[i]]+jit()*[1,1,0];c=np.exp(-(x[i]/.03)**2);strand(o-H.N[vi[i]]*.002,H.N[vi[i]],length*(.35+.4*r.random()+chin*.5*c*(y[i]<-.07)),.009,r0*(.7+.6*r.random()))
    if musta:
        mm=np.nonzero((np.abs(y+.0505)<.006)&(x<.030)&(z>-.0)&(lip<.12))[0];mm=mm[r.integers(0,len(mm),int(n*.6))]
        for i in mm:
            o=H.V[vi[i]]+jit()*[1,.6,0];s_=np.sign(o[0]) or 1;t=np.linspace(0,1,8);L=.034*(.6+.7*r.random())
            P=o+np.c_[s_*L*t,-.010*t-.018*t**2*(abs(o[0])/.02),.006*np.sin(t*2.2)-.012*t*t];P=pushout(H,P,.0035);it.append(ribbon(P,np.tile(nrmz(np.array([s_*.2,.2,1.])),(8,1)),r0*2.6*(1-.8*t),len(it)));base.append(o)
    cnt=[len(x[0]) for x in it];B=np.repeat(np.array(base),cnt,0);W=H.wnear(B,4);M=H.mnear(B);p_=cards(H,it,'beard',col,.3,seed,W=W);p_.morphs=M;return p_
def brows(H,hd,n=70,th=.0045,seed=2,col=(.07,.05,.04),r0=.00055,shape=(0,0)):
    from scipy.interpolate import griddata
    r=rng(seed);it=[];base=[]
    for sg,e in((1,H.J[BI['eyeL']]),(-1,H.J[BI['eyeR']])):
        for i in range(n):
            t=r.random()**1.05;x=t*.052-.0205;c=.0205+shape[0]*.001+.0068*np.sin(np.clip(t,0,1)*np.pi*.62+.15)-.012*max(t-.7,0)+shape[1]*.004*max(.5-t,0);y=c+(r.random()*2-1)*th*(1-t*.6)*.8
            q=np.array([[e[0]+sg*x*H.scale,e[1]+y*H.scale,e[2]+.012]]);vi,d=H.surf(q+np.array([[0,0,.002]]),4);w=1/(d+1e-4)**2;w/=w.sum();o=(H.V[vi[0]]*w[0][:,None]).sum(0);N=nrmz((H.N[vi[0]]*w[0][:,None]).sum(0));o=np.array([q[0,0],q[0,1],o[2]-((q[0,0]-o[0])*N[0]+(q[0,1]-o[1])*N[1])/max(N[2],.3)])
            D=nrmz(np.array([sg*(.55+.5*t),.75*(1-t)**1.6-.10+(r.random()-.5)*.25,0]));D=nrmz(D-N*(D@N));L=.0085*(.7+.5*r.random());tt=np.linspace(0,1,4)
            P=o+D*(L*tt)[:,None]+N*(.0006+.0011*np.sin(tt*2.5))[:,None];it.append(tube(P,r0*(1-.75*tt),3));base.append(o)
    cnt=[len(v) for v,_,_ in it];B=np.repeat(np.array(base),cnt,0);p=hairpart(H,it,'brows',col,.2,seed,W=H.wnear(B,4));p.morphs=H.mnear(B);return p
def earring(H,sd,r=.013,kind='hoop',**k):
    v=np.linalg.norm(target(f'ears/{"l" if sd>0 else "r"}-ear-lobe-incr'),axis=1);i=v.argmax();c=H.V[i]+[sd*.001,-.004,.0]
    a=np.arange(28)/28*2*np.pi;it=[tube(c+np.c_[0*a,np.cos(a)*r-r,np.sin(a)*r],.0022,6,True)]
    b=c-UP*2*r;it.append(blob(b-[0,.004,0],.0055,1));it.append(blob(b-[0,.013,0],.0035,1,(1,1.5,1)));
    for q in range(5):t=(q/4-.5)*1.9;it.append(blob(c+[0,-r-np.cos(t)*(r+.004),np.sin(t)*(r+.004)],.0021,1))
    return it
def bangle(H,b0,b1,t,off,rad,bones,n=1,gap=.006,beads=0):
    a,b=H.J[BI[b0]],H.J[BI[b1]];it=[]
    for i in range(n):
        c=lerp(a,b,t)+nrmz(b-a)*i*gap;L=loop(H,c,b-a,off,bones,40);it.append(tube(L,rad,6,True))
        if beads:
            for q in L[::max(1,40//beads)]:it.append(blob(q,rad*1.9,1))
    return it
def necklace(H,drop,wide,rad,beads=0,pend=0,off=.006,back=.0):
    """hangs from the neck base; drop = how low the front falls"""
    nk=H.J[BI['neck']];a=np.linspace(0,2*np.pi,72,endpoint=False);P=[]
    y0=nk[1]+.012
    for q in a:
        f=(.5+.5*np.cos(q));y=y0-drop*f**1.6-.0;x=np.sin(q)*wide*(1-.25*f);P.append([x,y,np.cos(q)*.13+nk[2]])
    P=np.array(P);mk=clean(quads2tris(H.Fb));m=trimesh.Trimesh(H.V,mk,process=False);O=np.c_[P[:,0],P[:,1],np.sign(P[:,2]-nk[2])*.6];D=np.c_[0*a,0*a,-np.sign(P[:,2]-nk[2])];from trimesh.ray.ray_pyembree import RayMeshIntersector
    l,ri,_=RayMeshIntersector(m).intersects_location(O,D,multiple_hits=False);Z=np.full(len(a),np.nan);Z[ri]=l[:,2]+np.sign(O[ri,2])*off;ok=np.isfinite(Z);Z=np.interp(np.arange(72),np.nonzero(ok)[0],Z[ok]);P[:,2]=Z
    from scipy.ndimage import gaussian_filter1d as g
    P=g(P,1.6,axis=0,mode='wrap');P=pushout(H,P,off*.8);it=[tube(P,rad,6,True)]
    if beads:
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[P,P[:1]],axis=0),axis=1))];x=np.arange(0,L[-1],beads);Q=np.stack([np.interp(x,L,np.r_[P[:,i],P[:1,i]]) for i in range(3)],1);it+=[blob(q,beads*.46,1) for q in Q]
    if pend:it.append(blob(P[0]-[0,pend*1.1,-.002],pend,2,(1,1.2,.45)));it.append(blob(P[0]-[0,pend*2.5,-.002],pend*.35,1))
    return it
def cut(b,H,hide):b.sub(~hide(H.V[b.vi])[b.F].all(1));return b
