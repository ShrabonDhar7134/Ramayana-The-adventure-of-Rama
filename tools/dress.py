"""Clothes, beads and hair shared by the forest dwellers: dhoti, spotted hide, sash, strap, quiver, rudraksha, long waved hair."""
from wear import *
from scipy.ndimage import gaussian_filter1d as g1
RUD=np.array([.165,.052,.026])
def ring(H,y,n,off):
    th,r,cz=section(H,y,n=n);return th,r+off,cz
def dhoti(H,top,bottom,nu=148,nv=44,frames=26,full=1.):
    """cloth wrapped round each leg: one surface, waisted between the legs, with folds that sweep from the hips to the front"""
    th,r0,cz=section(H,top,n=nu);hip=H.J[BI['thighL'],1];_,rh,czh=section(H,hip-.02,n=nu);t=np.linspace(0,1,nv)[:,None];y=top+(bottom-top)*t;s=np.sin(th);co=np.cos(th)
    u=np.clip((hip-.05-y)/(hip-.05-bottom),0,1)
    kx=lambda yy:np.interp(-yy,[-hip,-H.J[BI['shinL'],1],-H.J[BI['footL'],1]],[abs(H.J[BI['thighL'],0]),abs(H.J[BI['shinL'],0]),abs(H.J[BI['footL'],0])])
    dx=kx(y);r=np.interp(u,[0,.25,.6,.88,1],[.150,.160,.142,.118,.112])*full;r=np.maximum(r,dx*1.04)
    pea=dx*np.abs(s)+np.sqrt(np.maximum(r**2-(dx*co)**2,1e-4))*(.86+.14*np.abs(s))
    k=np.clip((top-y)/(top-hip+.02),0,1);hull=(r0+.010)*(1-k)+(rh+.026)*k;f=sst(.0,.35,u);R=hull*(1-f)+pea*f
    leg=np.sign(s);a=np.abs((th+np.pi)%(2*np.pi)-np.pi)   # 0 front, pi back
    ph=a*7.5+u*5.5+leg*.6;amp=.011*np.clip(t*5,0,1)*(1-.35*u);R=R+amp*(np.sin(ph)+.45*np.sin(ph*2.3+1.3+leg))+.004*np.sin(a*31+u*9)*np.clip(t*6,0,1)
    zc=cz+(np.interp(-y,[-hip,-H.J[BI['shinL'],1],-H.J[BI['footL'],1]],[czh,H.J[BI['shinL'],2],H.J[BI['footL'],2]+.01])-cz)*np.clip(k,0,1)
    V=np.stack([s*R,np.broadcast_to(y,R.shape)+.02*np.cos(a)*u*0,co*R+zc],-1).reshape(-1,3);F=grid(nu,nv,True)[:,::-1]
    pin=np.repeat((np.linspace(0,1,nv)<.04).astype(float),nu)
    if frames:V=drape(V,F,pin,[body_col(H)],frames=frames,bend=2.);V=relax(V,F,2,.4)
    return V,F,np.stack([np.tile(th/(2*np.pi)*1.6,nv),np.repeat((1-np.linspace(0,1,nv))*(top-bottom),nu)],1)
def front_z(P,x,y,w=.012):
    """how far forward the cloth P reaches at (x,y)"""
    t=cKDTree(P[P[:,2]>0][:,:2]);Q=P[P[:,2]>0];d,i=t.query(np.c_[x,y],10);return np.where(d<.03,Q[i][...,2],-9).max(1)
def pleat_panel(H,sk,wy,length=.48,n=34,m=41):
    """the gathered end of the cloth, hanging in stepped folds down the front"""
    P=sk[0];t=np.linspace(0,1,n);v=np.linspace(-.5,.5,m);folds=5;ph=(v+.5)*folds
    tri=np.abs((ph%1)-.5)*2;zz=(1-tri);w=.115+.085*t**.7
    X=v[None]*w[:,None]*1.0+.012*np.sin(t*5)[:,None];step=.020*np.floor((v+.5)*folds+.001)  # each fold ends a little lower than the last
    Y=wy-.01-(length-.09+step)[None]*t[:,None];z=front_z(P,np.zeros(n),wy-.01-length*t);z=np.maximum(z,front_z(P,np.full(n,.05),wy-.01-length*t));z=np.maximum(z,front_z(P,np.full(n,-.05),wy-.01-length*t));z=g1(np.maximum.accumulate(z[::-1])[::-1]*0+z,2.5)
    Z=z[:,None]+.012+zz[None]*(.008+.013*t[:,None]**.8)-.10*v[None]**2;V=np.stack([X,Y,Z],-1).reshape(-1,3);F=grid(m,n)
    uv=np.stack([np.tile((v+.5)*.55+2.,n),((length-.09+step)[None]*(1-t[:,None])).ravel()],1)
    return [Part('panel','lower',V,F,leg_weights(H,V,F,4),uv,sway=np.repeat(t,m)**1.5*.55,double=True)]
def furedge(V,N,D,L=.028,n=1,col=(.40,.25,.12),seed=0,W=None,w=.016,sway=None,H=None):
    """tufts of fur along an edge: V points, N outward normals, D direction the hairs point"""
    r=rng(seed);it=[];sw=[];Wt=[];t=np.linspace(0,1,4)
    for i in range(len(V)):
        for k in range(n):
            q=r.normal(size=3);d=nrmz(D[i]+.35*q);l=L*(.6+.7*r.random());P=V[i]+d*(l*t)[:,None]+N[i]*(.004*np.sin(t*2.6))[:,None]-UP*(.008*t**2)[:,None]
            it.append(ribbon(P,np.tile(N[i]+.4*q*.3,(4,1)),w*(1-.45*t),len(it)));Wt.append(np.tile(W[i],(12,1)));sw.append(np.full(12,0. if sway is None else sway[i]))
    return cards(H,it,'furedge',col,.35,seed,W=np.concatenate(Wt),sway=np.concatenate(sw))
def boundary(F):
    T=F if F.shape[1]==3 else F;e=np.concatenate([np.stack([T[:,i],T[:,(i+1)%T.shape[1]]],1) for i in range(T.shape[1])]);k=np.sort(e,1);u,ix,ct=np.unique(k,axis=0,return_index=True,return_counts=True);return e[ix[ct==1]]
def subdivide(V,F,W,n=1):
    for _ in range(n):
        T=quads2tris(F);e=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);u,inv=np.unique(e,axis=0,return_inverse=True);inv=inv.ravel();m=len(T);o=len(V);a,b,c=T.T;x,y,z=inv[:m]+o,inv[m:2*m]+o,inv[2*m:]+o
        V=np.concatenate([V,V[u].mean(1)]);W=np.concatenate([W,W[u].mean(1)]);F=np.concatenate([np.stack(q,1) for q in((a,x,z),(x,b,y),(z,y,c),(x,y,z))])
    return V,F,W
def hipwrap(H,sk,wy,fur=1):
    """a second layer over the hips: Rama's hide with a torn slanting edge, or Lakshmana's short cloth"""
    P=sk[0];nu,nv=132,24;L=.44 if fur else .30;th=np.linspace(0,2*np.pi,nu,endpoint=False)+.22;t=np.linspace(0,1,nv)[:,None];V=np.zeros((nv,nu,3))
    a=(th+np.pi)%(2*np.pi)-np.pi;r=rng(4);jag=np.interp(th%(2*np.pi),np.linspace(0,2*np.pi,61),np.r_[q:=r.normal(size=60)*.016,q[0]])+np.interp(th%(2*np.pi),np.linspace(0,2*np.pi,171),np.r_[q:=r.normal(size=170)*.007,q[0]])
    if fur:ln=np.interp(a,[-np.pi,-2.4,-1.4,-.7,-.05,.28,.60,1.2,2.2,np.pi],[.34,.40,.43,.37,.27,.20,.25,.31,.32,.34])+jag
    else:ln=np.interp(a,[-np.pi,-1.6,-.5,.22,.23,.7,1.6,np.pi],[.25,.27,.23,.13,.15,.24,.27,.25])+jag*.12
    T=cKDTree(P[:,[1]]);cz=section(H,wy)[2]
    ys=np.linspace(wy-.028,wy-.49,26);R=np.zeros((26,nu))
    D=np.stack([np.sin(th),np.cos(th)],1)
    for i,y in enumerate(ys):
        q=P[np.abs(P[:,1]-y)<.02];q=q[:,[0,2]]-[0,cz];h=(q@D.T).max(0);k=np.cos(th[:,None]-th[None]);R[i]=np.min(np.where(k>.05,h[None]/np.maximum(k,.05),9),1)
    R=g1(R,1.2,axis=0)
    y=wy-.028-(ln[None]-.03)*t;yi=np.clip((ys[0]-y)/(ys[0]-ys[-1])*25,0,25);from scipy.ndimage import map_coordinates
    Rr=map_coordinates(R,[yi,np.broadcast_to(np.arange(nu),yi.shape)],order=1,mode='nearest')+.004+.018*sst(0,.25,t)+(.006*np.sin(th*9+t*2)+.004*np.sin(th*21+t*5))*np.clip(t*4,0,1)*(1 if fur else 1.6)
    V=np.stack([np.sin(th)*Rr,y,np.cos(th)*Rr+cz],-1).reshape(-1,3);F=grid(nu,nv,True)[:,::-1];W=leg_weights(H,V,F,8);sw=np.repeat(np.linspace(0,1,nv),nu)**2*.25
    uv=np.stack([np.tile(th*.17,nv),(wy+.6-y).ravel() if fur else ((1-t)*ln[None]).ravel()],1);p=Part('hipwrap','fur' if fur else 'wrap',V,F,W,uv,sway=sw,double=True)
    if fur:p.col=np.tile(np.array([1.,1,1]),(len(V),1))
    out=[p]
    if fur:
        e=np.arange((nv-1)*nu,nv*nu);N=nrmz((V[e]-[0,0,cz])*[1,0,1]);out.append(furedge(V[e]+[0,.006,0],N,np.tile([0,-1.,0],(nu,1))+N*.25,L=.040,n=4,w=.017,W=W[e],sway=sw[e],H=H,seed=5))
    return out
def torso_hide(H,wy):
    """hide thrown over the left shoulder and drawn across the chest"""
    sh=H.J[BI['uarmL']];nk=H.J[BI['neck']]
    w=WEIGHTS[:,[BI[b] for b in('hips','spine','spine2','chest','clavL','clavR','neck','uarmL','thighL','thighR')]].sum(1);Fb=H.Fb[(w[H.Fb]>.55).all(1)];u,i=np.unique(Fb,return_inverse=True);V=H.V[u].copy();Fq=i.reshape(-1,4);W=WEIGHTS[u].copy()
    V,F,W=subdivide(V,Fq,W,1);r=rng(9)
    n1=fbm(V,16,3,3)-.5
    # signed distance inside the hide: a slanting edge from the right waist up to the neck, front and back; and an outer edge at the shoulder
    x,y=V[:,0],V[:,1];k=(y-wy)/(nk[1]-wy);edge=np.interp(k,[-.1,.12,.35,.60,.85,1.05],[-.30,-.20,-.080,.0,.042,.056]);d1=(x-edge)+n1*.05
    d2=(sh[0]+.035-x)+n1*.03+sst(sh[1]+.02,sh[1]-.10,y)*-.030;d3=(y-(wy-.02));d=np.minimum(np.minimum(d1,d2),d3)
    ok=(d>0)[F].all(1);u,i=np.unique(F[ok],return_inverse=True);V=V[u];W=W[u];F=i.reshape(-1,3);d1=np.minimum(d1,d2)[u]
    # keep the largest piece
    c=trimesh.graph.connected_component_labels(np.concatenate([F[:,:2],F[:,1:]]),node_count=len(V));big=np.bincount(c).argmax();m=(c==big)[F].all(1);u,i=np.unique(F[m],return_inverse=True);V=V[u];W=W[u];d1=d1[u];F=i.reshape(-1,3)
    N=normals(V,F);V=V+N*.016;V=relax(V,F,14,.5);V=pushout(H,V,.013);V=relax(V,F,2,.5);N=normals(V,F);V=V+N*(.004*np.sin(V[:,1]*46+V[:,0]*38))[:,None]
    uv=np.stack([V[:,0]*.8+np.sign(V[:,2]-H.J[BI['chest'],2])*.7+.13*V[:,1],V[:,1]+V[:,0]*.35],1);p=Part('hide','fur',V,F,W,uv,col=np.array([1.,1,1]),double=True)
    B=boundary(F);mid=V[B].mean(1);keep=mid[:,1]>wy+.03;B=B[keep];mid=mid[keep];Nb=nrmz(N[B].mean(1));tn=nrmz(V[B[:,1]]-V[B[:,0]]);out_=nrmz(np.cross(tn,Nb));cen=V[F].mean(1);t=cKDTree(cen);_,j=t.query(mid);s=np.sign(((mid-cen[j])*out_).sum(1));out_*=s[:,None]
    q=max(1,int(round(520/len(B))));return [p,furedge(mid-out_*.004,Nb,out_+Nb*.35-UP*.25,L=.036,n=q,w=.016,W=W[B].mean(1),H=H,seed=6)]
def smoothedge(V,B,it=10):
    V=V.copy();u=np.unique(B)
    for _ in range(it):
        S_=np.zeros_like(V);c=np.zeros(len(V));np.add.at(S_,B[:,0],V[B[:,1]]);np.add.at(S_,B[:,1],V[B[:,0]]);np.add.at(c,B[:,0],1);np.add.at(c,B[:,1],1);V[u]=.5*V[u]+.5*S_[u]/c[u][:,None]
    return V
def waistsash(H,wy,side=1,name='sash',ends=((.56,.105,.012,.02),(.46,.090,-.035,.01)),knot=1.):
    """broad cloth belt with soft folds, a knot at the hip and two hanging ends"""
    n,m=120,15;th=np.linspace(0,2*np.pi,n,endpoint=False);v=np.linspace(0,1,m);ys=wy-.052+.100*v;R=[]
    for y in(wy-.05,wy,wy+.05):
        a,r,cz=section(H,y,n=n);R.append(r)
    cz=section(H,wy)[2];R=np.array(R);Rr=np.stack([R[0]*(1-min(2*q,1))+R[1]*min(2*q,1) if q<.5 else R[1]*(2-2*q)+R[2]*(2*q-1) for q in v])
    f=.006*np.sin(v[:,None]*17+1.3*np.sin(th*2+.5)+th*1.)+.004*np.sin(v[:,None]*31+th*3);Rr=Rr+.036+.010*np.sin(v[:,None]*np.pi)+f
    Y=ys[:,None]+.010*np.sin(th-side*1.0)+.004*np.sin(th*5);V=np.stack([np.sin(th)*Rr,np.broadcast_to(Y,Rr.shape),np.cos(th)*Rr+cz],-1).reshape(-1,3);F=grid(n,m,True)
    W=H.wnear(V,10,lambda q:np.abs(q[:,0])<H.J[BI['uarmL'],0]);uv=np.stack([np.tile(th*.17,m),np.repeat(v*.10+.05,n)],1);out=[Part('sash','sash',V,F,smoothW(V,F,W,6),uv,double=True)]
    a0=side*.95;p=V.reshape(m,n,3)[m//2,int((a0%(2*np.pi))/(2*np.pi)*n)];ou=nrmz((p-[0,p[1],cz])*[1,0,1]);tx=np.cross(UP,ou);K=[]
    a=np.linspace(0,2*np.pi,22,endpoint=False);K.append(tube(p+ou*.020+(np.cos(a)[:,None]*tx*.026+np.sin(a)[:,None]*UP*.030)+ou*(.006*np.sin(2*a))[:,None],.017,8,True));K.append(blob(p+ou*.020,.022,2,(1,1,1)))
    K.append(tube(p+ou*.036+(np.linspace(-1,1,9)[:,None]*(tx*.018+UP*.030))+ou*(.010*np.cos(np.linspace(-1.5,1.5,9)))[:,None],.012*(1.1-.3*np.linspace(-1,1,9)**2),8))
    K=[((v-p)*knot+p,f,u_) for v,f,u_ in K];q=ornament(H,K,'knot','sash',lambda q:np.abs(q[:,0])<.2);q.W[:]=H.wnear(p[None],10,lambda q:np.abs(q[:,0])<.2);q.uv=np.c_[q.V[:,0]*1.,q.V[:,1]*0+.1+q.V[:,2]*.1];out.append(q)
    for L_,w,dx,lean in ends:
        n2,m2=30,13;t=np.linspace(0,1,n2);u=np.linspace(-.5,.5,m2);o=p+ou*.018-UP*.02;wd=w*(.30+.70*sst(0,.35,t))
        V=o+tx*(dx*t[:,None]+u*wd[:,None])[...,None]-UP*(L_*t)[:,None,None]+ou*((.016+lean*2.4*np.sin(t*1.7))[:,None]+.012*np.sin(u*20+t[:,None]*2)*(.4+.6*t[:,None])-.0)[...,None]
        V=V.reshape(-1,3);F=grid(m2,n2);out.append(Part('sashend','sash',V,F,leg_weights(H,V,F,3),np.stack([np.tile((u+.5)*w,n2),np.repeat((1-t)*L_,m2)],1),sway=np.repeat(t,m2)**1.4*.8,double=True))
    return out
def bandloop(H,c,ax,w,off,n=96,bones=('spine','spine2','chest','clavL','clavR','hips','neck'),m=5,th=.004):
    """a flat band round the body in the plane through c with normal ax"""
    L=loop(H,c,ax,off,bones,n);L=g1(L,1.5,axis=0,mode='wrap');cc=L.mean(0);nr=nrmz(L-cc);ax=nrmz(np.asarray(ax,float));v=np.linspace(-.5,.5,m)
    V=np.concatenate([L+ax*(w*q)+nr*th*(1-(2*q)**4) for q in v]);F=grid(n,m,True);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];return V,F,np.stack([np.tile(s,m),np.repeat(v+.5,n)],1),L
def strap(H,wy):
    a=np.array([-H.J[BI['uarmL'],0]*.62,H.J[BI['neck'],1]-.01,H.J[BI['chest'],2]]);b=np.array([.15,wy+.03,H.J[BI['chest'],2]]);d=nrmz(b-a);ax=nrmz(np.cross(d,[0,0,1.]));c=(a+b)/2
    V,F,uv,L=bandloop(H,c,ax,.046,.021);W=smoothW(V,F,H.wnear(V,10,lambda q:np.abs(q[:,0])<H.J[BI['uarmL'],0]),6);p=Part('strap','strap',V,F,W,uv,double=True);return [p]
def quiver(H,s_=-1):
    """one leather quiver behind the right shoulder, arrows fletched white"""
    zb=torso_surface(H,H.J[BI['chest'],1]+.03,np.pi)[0][2]-.078;top=np.array([s_*.205,H.J[BI['neck'],1]+.045,zb+.012]);bot=np.array([s_*-.035,H.J[BI['neck'],1]-.435,zb+.004]);ax=nrmz(top-bot);t=np.linspace(0,1,16);P=lerp(bot,top,t[:,None])
    e1=nrmz(np.cross(ax,[0,0,1.]));e2=np.cross(ax,e1);an=np.linspace(0,2*np.pi,28,endpoint=False);rr=lambda q:.043+.017*q;circ=lambda q,k=1.:lerp(bot,top,q)+(e1*np.cos(an)[:,None]+e2*np.sin(an)[:,None])*rr(q)*k
    out=[];def_=lambda it,n,m,col:ornament(H,it,n,m,rigid='chest',col=np.array(col))
    Q=[tube(P,rr(t),24)];p=def_(Q,'quiver','leather',[1.1,.95,.8]);p.double=True;out.append(p)
    trim=[tube(circ(z),.0050,6,True) for z in(.02,.12,.80,.985)]+[tube(circ(z,1.03),.0030,5,True) for z in(.15,.77,.95)];
    wav=np.linspace(0,2*np.pi,90,endpoint=False);q=.885+.030*np.sin(wav*7);trim.append(tube(np.array([lerp(bot,top,qq)+(e1*np.cos(a)+e2*np.sin(a))*rr(qq)*1.02 for a,qq in zip(wav,q)]),.0032,5,True))
    out.append(def_(trim,'quivertrim','leather',[1.7,1.45,1.1]))
    r=rng(2);Ar=[];Fe=[];Nk=[]
    for k in range(9):
        a=k*2.4;rad=.034*np.sqrt((k+.5)/9);o=top+(e1*np.cos(a)+e2*np.sin(a))*rad-ax*.10;d=nrmz(ax+(e1*np.cos(a)+e2*np.sin(a))*.10*rad/.034+r.normal(size=3)*.02);L=.245+.05*r.random();e=o+d*L;Ar.append(tube(np.array([o,e]),.0034,6));Nk.append(tube(np.array([e-d*.012,e+d*.004]),.0044,6))
        s1=nrmz(np.cross(d,[.3,.2,1.]));s2=np.cross(d,s1)
        for j in(0,2.09,4.18):
            v=s1*np.cos(j+k)+s2*np.sin(j+k);m=9;tt=np.linspace(0,1,m);w=.027*np.sin(np.clip(tt*1.15,0,1)*np.pi*.92+.12)**.6*(1-.25*tt);pa=e-d*(.020+.105*(1-tt))[:,None];V=np.concatenate([pa,pa+v*w[:,None]-d*(.016)*(w/.027)[:,None]]);Fe.append((V,grid(m,2),np.stack([np.tile(tt,2),np.repeat([0,1.],m)],1)))
    out+=[def_(Ar,'shafts','plain',[.34,.19,.085]),def_(Nk,'nocks','plain',[.20,.05,.02])];p=def_(Fe,'fletch','feather',[.86,.84,.80]);p.double=True;out.append(p);return out
def beadrow(L,size,closed=True):
    L_=np.r_[L,L[:1]] if closed else L;s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L_,axis=0),axis=1))];n=int(s[-1]/size);x=np.linspace(0,s[-1],n,endpoint=not closed);return np.stack([np.interp(x,s,L_[:,i]) for i in range(3)],1)
_a=np.arange(8)/8*2*np.pi;_L=(.62,1.57,2.52)
_BV=np.concatenate([[[0,1.,0]],*[np.stack([np.sin(l)*np.cos(_a+i*.39),0*_a+np.cos(l),np.sin(l)*np.sin(_a+i*.39)],1) for i,l in enumerate(_L)],[[0,-1.,0]]])
_BF=np.array([[0,1+(j+1)%8,1+j] for j in range(8)]+[t for i in(0,1) for j in range(8) for t in([1+8*i+j,1+8*i+(j+1)%8,9+8*i+j],[1+8*i+(j+1)%8,9+8*i+(j+1)%8,9+8*i+j])]+[[25,17+j,17+(j+1)%8] for j in range(8)])
def rud(P,size,seed=0,big=1):
    r=rng(seed);return [(_BV*size*.54*(1+.05*r.normal())+p,_BF,_BV[:,:2]) for p in P]
def hang(H,drop,wide,off,y0=.0):
    """chain that rests on the shoulders beside the neck and falls down the chest"""
    nk=H.J[BI['neck']];a=np.linspace(0,2*np.pi,120,endpoint=False);cz=nk[2]-.005;f=.5+.5*np.cos(a)
    y=nk[1]+.012+y0-drop*np.clip((np.cos(a)+.45)/1.45,0,1)**.9;x=np.sin(a)*wide*np.where(np.cos(a)>0,(1-.42*np.clip(np.cos(a),0,1)**3),1.);P=np.stack([x,y,np.cos(a)*.14+cz],1)
    m=trimesh.Trimesh(H.V,clean(quads2tris(H.Fb)),process=False);from trimesh.ray.ray_pyembree import RayMeshIntersector
    D=nrmz(np.c_[-P[:,0]*.25,0*a-.35*(np.abs(np.cos(a))<.35),-np.cos(a)]);O=P-D*.35;l,ri,_=RayMeshIntersector(m).intersects_location(O,D,multiple_hits=False);Z=P.copy()
    for q,i in zip(l,ri):Z[i]=q
    Z=g1(Z,2.2,axis=0,mode='wrap');fz=np.cos(a)>.2;Z[fz,2]=np.maximum(Z[fz,2],g1(Z[:,2],7,mode='wrap')[fz]);return g1(pushout(H,Z,off),1.,axis=0,mode='wrap')
def beads(H,short=True,arms=True):
    R=[];tors=lambda q:np.abs(q[:,0])<H.J[BI['uarmL'],0]*.9;s=H.scale
    R+=rud(beadrow(hang(H,.095,.082,.030),.0155),.0155,1);long_=ornament(H,rud(beadrow(hang(H,.330,.100,.034),.0175),.0175,2),'mala','rudra',tors,col=RUD);out=[ornament(H,R,'mala','rudra',tors,col=RUD),long_]
    if arms:
        A=[]
        for sd in 'LR':
            a,b=H.J[BI['uarm'+sd]],H.J[BI['farm'+sd]]
            for k in(0,1):A+=rud(beadrow(loop(H,lerp(a,b,.52)+nrmz(b-a)*(k*.0165),b-a,.007,['uarm'+sd],48),.0165),.0165,3+k)
            a,b=H.J[BI['farm'+sd]],H.J[BI['hand'+sd]];q=H.J[BI['ftw'+sd]]
            for k in(0,1):A+=rud(beadrow(loop(H,lerp(q,b,.80)+nrmz(b-q)*(k*.0145),b-q,.008,['farm'+sd,'ftw'+sd,'hand'+sd],40),.0145),.0145,5+k)
        out.append(ornament(H,A,'armbeads','rudra',col=RUD))
    return out
def thread(H,wy,col=(.62,.50,.36)):
    """the sacred thread: left shoulder to right hip"""
    a=np.array([H.J[BI['uarmL'],0]*.42,H.J[BI['neck'],1]+.01,H.J[BI['chest'],2]]);b=np.array([-.16,wy+.02,H.J[BI['chest'],2]]);d=nrmz(b-a);ax=nrmz(np.cross(d,[0,0,1.]));L=loop(H,(a+b)/2,ax,.032,('spine','spine2','chest','clavL','clavR','hips','neck'),110);L=g1(L,2,axis=0,mode='wrap')
    it=[tube(L+ax*(q*.0045)+UP*0,.0019,5,True) for q in(-1,0,1)];return [ornament(H,it,'thread','plain',lambda q:np.abs(q[:,0])<H.J[BI['uarmL'],0],col=col)]
def lobe(H,sd):
    v=np.linalg.norm(target(f'ears/{"l" if sd>0 else "r"}-ear-lobe-incr'),axis=1);i=v.argmax();return H.V[i]+[sd*.002,-.003,.002]
def ears(H,kind='beads'):
    G=[];R=[]
    for sd in(1,-1):
        c=lobe(H,sd);a=np.arange(16)/16*2*np.pi
        if kind=='beads':
            G.append(tube(c+np.c_[0*a,np.cos(a)*.005-.005,np.sin(a)*.005],.0012,5,True));y=.013
            for r_ in(.0052,.0072,.0084,.0080,.0062):
                y+=r_*.62
                for k in range(6):t=k*np.pi/3+y*90;R.append(blob(c+[np.cos(t)*r_*.62,-y,np.sin(t)*r_*.62],r_*.50,1))
                y+=r_*.42
            G.append(blob(c-[0,y+.002,0],.0035,1,(1,1.6,1)))
        else:
            G.append(blob(c+[sd*.002,0,0],.0062,2,(.5,1,1)));G.append(tube(np.array([c,c-[0,.012,0]]),.0012,5))
            pr=np.array([[.0025,-.010],[.0060,-.013],[.0098,-.019],[.0118,-.026],[.0125,-.029],[.0112,-.030]]);n=24;an=np.arange(n)/n*2*np.pi
            V=np.concatenate([c+np.c_[np.cos(an)*r,0*an+y,np.sin(an)*r] for r,y in pr]);G.append((V,grid(n,len(pr),True),np.stack([np.tile(an,len(pr)),np.repeat(np.arange(len(pr)),n)],1)))
            for k in range(14):t=k/14*2*np.pi;G.append(blob(c+[np.cos(t)*.0118,-.033,np.sin(t)*.0118],.0021,1))
    o=[ornament(H,G,'earrings','gold',rigid='head')]
    if R:o.append(ornament(H,R,'earbeads','rudra',rigid='head',col=RUD))
    return o
def comb2(hd,p,bun,i,w,q,lift,n=12,wob=.035,end=.25):
    """a lock that leaves the skin flat at its root, swells over the brow and closes at the knot"""
    t=np.linspace(0,1,n);d0=nrmz(p-hd.c);d1=nrmz(bun-hd.c);D=slerp(np.tile(d0,(n,1)),np.tile(d1,(n,1)),t);D=nrmz(D+wob*np.stack([np.sin(t*9+q[0]*9),np.sin(t*7+q[1]*9),np.sin(t*8+q[2]*9)],1)*np.sin(t*np.pi)[:,None])
    P=hd.c+D*(hd.R(D)-.0012+(.0022+lift)*np.sin(np.clip(t*2.1,0,1)*np.pi/2)**1.3)[:,None];P=lerp(P,bun,sst(1-end,1,t)[:,None]);return ribbon(P,nrmz(P-hd.c),w*(.7+.5*np.sin(np.clip(t*2,0,1)*np.pi/2))*(1-.45*sst(.6,1,t)),i)
def fallpath(H,hd,p,L,q,out,n=20,wave=1.,front=None,cr=.5):
    """a lock that lies back over the skull, then falls in waves and rests on shoulders and back"""
    k=H.scale;d0=nrmz(p-hd.c);sx=np.sign(p[0]) if abs(p[0])>.004 else (1 if q[0]>.5 else -1)
    if front is None:ex=np.array([d0[0]*.75+sx*.10*q[1],-.52,-.62-.2*q[2]])
    else:ex=np.array([sx*.92,-.45,-.34])
    D=slerp(np.tile(d0,(n,1)),np.tile(nrmz(ex),(n,1)),np.linspace(0,1,n));P=hd.c+D*(hd.R(D)+out*sst(0,.8,np.linspace(0,1,n))-.001)[:,None];P=P[P[:,1]>hd.c[1]-.085*k] if (P[:,1]>hd.c[1]-.085*k).sum()>3 else P[:4]
    e=P[-1];v=nrmz(nrmz(P[-1]-P[-2])*[.25,1,.5]-UP*1.);step=.012;Q=list(P);y0=e[1]
    while (y0-Q[-1][1])<L and len(Q)<90:
        v=nrmz(v*.72+np.array([0,-1.,0])*.28+np.array([np.sign(e[0])*.010,0,0 if front is None else .10*(Q[-1][2]<front*.1+.02)]));Q.append(Q[-1]+v*step)
    Q=np.array(Q);Q[4:]=pushout(H,Q[4:],.010+out);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];x=np.linspace(0,s[-1],n+8);Q=np.stack([np.interp(x,s,Q[:,i]) for i in range(3)],1);Q[2:]=g1(Q,1.4,axis=0)[2:]
    f=sst(.10,.30,x)*wave;ph=q[1]*6.3+ (x*2*np.pi/ (.105+.03*q[2]));rad=nrmz((Q-hd.c)*[1,0,1]);tn=np.cross(UP,rad)
    Q=Q+tn*(np.sin(ph)*.0125*f)[:,None]+rad*(np.cos(ph)*.0085*f)[:,None];return Q,rad,x/x[-1]
def longhair(H,hd,col,seed=0,leaf=0,L=.30,top=True):
    r=rng(seed);k=H.scale;ec=hd.c;bd=nrmz(np.array([0,1.,-.50]));bun=ec+bd*(hd.R(bd[None])[0]+.016);it=[]
    # swept back from the brow with body
    ro=hd.roots(400,seed,.002)
    for i,p in enumerate(ro):
        rel=(p-ec)/k;q=r.random(3)
        if rel[1]<-.004 and rel[2]<.02:continue
        if rel[2]<-.055 and rel[1]<.035:continue
        fr=sst(-.02,.07,rel[2]);it.append(comb2(hd,p,bun,len(it),(.016+.008*q[1])*k,q,.004+.015*fr+.006*q[0]))
    out=[cards(H,it,'locks',col,.16,seed)];fh=finehair(H,hd,bun,n=330,col=np.array(col)*.9,seed=seed+2,lift=.003);out.append(fh)
    # topknot: smooth wound coil, ringed with beads
    u=nrmz(np.cross(bd,[1.,0,0]));u=nrmz(np.array([1.,0,0])-bd*bd[0]);v=np.cross(bd,u);it=[]
    for i in range(34):
        a=i*2.399;t=np.linspace(0,1,12);tw=1.5;R=np.interp(t,[0,.12,.45,.8,1],[.027,.026,.036,.022,.003]);z=np.interp(t,[0,.12,.45,.8,1],[-.010,.004,.030,.054,.058]);an=a+t*tw;q=r.random(3)
        P=bun+bd*z[:,None]+(u*np.cos(an)[:,None]+v*np.sin(an)[:,None])*(R*(1+.06*q[0]))[:,None];it.append(ribbon(P,nrmz(P-(bun+bd*.024)),.019*(1-.35*t),i))
    core=[blob(bun+bd*.026,.030,2,(1,1,1))];out+=[cards(H,it,'topknot',col,.16,seed+4),hairpart(H,core,'knotcore',np.array(col)*.6,.05)]
    a=np.linspace(0,2*np.pi,60,endpoint=False);RB=[]
    for j,(R,z) in enumerate(((.0335,.004),(.0325,.0155))):RB+=rud(beadrow(bun+bd*z+(u*np.cos(a)[:,None]+v*np.sin(a)[:,None])*R,.0125),.0125,7+j)
    out.append(ornament(H,RB,'knotbeads','rudra',rigid='head',col=RUD))
    if leaf:
        o=bun-u*.036+bd*.008;Lf=[]
        for d,l in(((-.9,.75,.1),.062),((-1,.15,.35),.058),((-.6,-.75,.3),.056),((-.7,.35,-.6),.05)):
            d=nrmz(np.array(d));s=nrmz(np.cross(d,[0,0,1.]));n=np.cross(s,d);t=np.linspace(0,1,9);w=.0145*np.sin(np.pi*np.clip(t,0,1)**.75)**.9;c_=o+d*(l*t)[:,None]+n*(.012*np.sin(t*2.6))[:,None];V=np.concatenate([c_-s*w[:,None]+n*(w*.35)[:,None],c_,c_+s*w[:,None]+n*(w*.35)[:,None]]);Lf.append((V,grid(9,3),np.stack([np.tile(t,3),np.repeat([0,.5,1],9)],1)))
        p=ornament(H,Lf,'leaf','leaf',rigid='head');p.double=True;out.append(p)
    # the long hair: back of the skull and behind the ears, in waved locks
    it=[];ti=[];ro=hd.roots(900,seed+5,-.002,.12);rel=(ro-ec)/k;ro=ro[(rel[:,2]<-.012)&(rel[:,1]<.075)];ro=ro[r.permutation(len(ro))[:74]]
    def lock(p,LL,o,front=None,w=.026):
        q=r.random(3);Q,rad,t=fallpath(H,hd,p,LL,q,o,front=front)
        for j in range(1+(q[0]>.45)):
            a=q[2]*6+j*2.6;tn=np.cross(UP,rad);oo=rad*np.cos(a)+tn*np.sin(a);it.append(ribbon(Q+oo*(.0045*np.minimum(t*4,1))[:,None],nrmz(rad+oo*.45),(w+.008*q[1])*(np.minimum(.75+t,1.))*(1-.55*t**3),len(it)));ti.append(np.repeat(t,3))
    for p in ro:lock(p,L*(.75+.45*r.random()),.004+.018*r.random())
    s0=hd.roots(500,seed+6,-.004,.03);rel=(s0-ec)/k;s0=s0[(rel[:,2]<.012)&(rel[:,2]>-.045)&(rel[:,1]<.05)]
    for sd in(1,-1):
        c=s0[np.sign(s0[:,0])==sd];c=c[r.permutation(len(c))[:9]]
        for p in c:lock(p,L*(.55+.4*r.random()),.006+.012*r.random(),front=-.2+.8*r.random(),w=.021)
    V=np.concatenate([x[0] for x in it]);tt=np.concatenate(ti);W=H.wnear(V,8);arm=[BI[b+S_] for b in('uarm','farm','ftw','hand') for S_ in 'LR'];W[:,arm]=0;W=W/np.maximum(W.sum(1,keepdims=True),1e-6);hW=np.zeros_like(W);hW[:,BI['head']]=1;f=sst(.35,.95,tt)[:,None]*.85;W=hW*(1-f)+W*f;W/=W.sum(1,keepdims=True)
    out.append(cards(H,it,'long',col,.22,seed+1,W=W,sway=tt**1.6*.45));return out
