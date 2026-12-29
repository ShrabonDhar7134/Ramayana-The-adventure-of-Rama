from chrlib import *
from drape import drape
from scipy.spatial import cKDTree
def grid(nu,nv,closed=False):
    i=np.arange(nu*nv).reshape(nv,nu);a=i[:-1];b=i[1:]
    if closed:q=[a,np.roll(a,-1,1),np.roll(b,-1,1),b]
    else:q=[a[:,:-1],a[:,1:],b[:,1:],b[:,:-1]]
    return np.stack([x.ravel() for x in q],1)
def section(H,y,cx=0,cz=None,n=128,bones=None,off=.0,torso=True):
    """radius function of the body outline at height y (rays from centre), convex-ish"""
    import trimesh
    F=clean(quads2tris(H.Fb))
    if torso:
        w=WEIGHTS[:,[BI[b] for b in('hips','spine','spine2','chest','thighL','thighR','neck','clavL','clavR')]].sum(1);F=F[(w[F]>.5).all(1)]
    m=trimesh.Trimesh(H.V,F,process=False);seg=trimesh.intersections.mesh_plane(m,[0,1,0],[0,y,0]).reshape(-1,3)
    if cz is None:cz=(seg[:,2].min()+seg[:,2].max())/2
    th=np.arange(n)/n*2*np.pi;D=np.stack([np.sin(th),np.cos(th)],1)
    P=np.stack([seg[:,0]-cx,seg[:,2]-cz],1);r=(P@D.T).max(0)   # support function -> convex hull
    # hull radius along direction
    rr=np.min(r[None,:]/np.maximum(np.cos(th[:,None]-th[None,:]),1e-3)+(np.cos(th[:,None]-th[None,:])<.05)*9,1)
    return th,rr+off,cz
def smoothW(V,F,W,it=8):
    import scipy.sparse as sp
    F=clean(quads2tris(F));n=len(V);e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();A.data[:]=1
    D=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))
    for _ in range(it):W=.4*W+.6*(D@(A@W))
    return W/W.sum(1,keepdims=True)
def relax(V,F,it=3,lam=.5):
    import scipy.sparse as sp
    F=clean(quads2tris(F));n=len(V);e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();A.data[:]=1;D=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))
    for _ in range(it):V=V+lam*(D@(A@V)-V)
    return V
def pushout(H,V,off=.004,mask=None):
    """move points that are inside the body to its surface"""
    vi=np.unique(H.Fb)
    if mask is not None:vi=vi[mask[vi]]
    t=cKDTree(H.V[vi]);d,i=t.query(V,4);w=1/(d+1e-4)**2;w/=w.sum(1,keepdims=True)
    P=(H.V[vi[i]]*w[...,None]).sum(1);N=(H.N[vi[i]]*w[...,None]).sum(1);N/=np.linalg.norm(N,axis=1,keepdims=True)
    s=((V-P)*N).sum(1);k=(s<off)&(d[:,0]<.09);V=V.copy();V[k]+=N[k]*(off-s[k])[:,None];return V
def body_col(H):
    return (H.V,clean(quads2tris(H.Fb)))
def skirt(H,top,bottom,flare=(.27,.24),pleats=9,nu=220,nv=70,amp=.022,frames=40,off=.006,**k):
    th,r0,cz=section(H,top,n=nu);t=np.linspace(0,1,nv)[:,None]
    y=top+(bottom-top)*t**1.0;hipy=H.J[BI['thighL'],1];_,rh,czh=section(H,hipy-.02,n=nu)
    ell=1/np.sqrt((np.sin(th)/flare[0])**2+(np.cos(th)/flare[1])**2)
    s=np.clip((top-y)/(top-hipy+.02),0,1);R=(r0+off)*(1-s)+(rh+off+.012)*s
    u=np.clip((hipy-.02-y)/(hipy-.02-bottom),0,1);R=R*(1-u**.8)+np.maximum(ell,rh*.9)*u**.8
    # front pleats: a stack of knife folds, plus softer gathers all round
    fr=np.exp(-(((th+np.pi)%(2*np.pi)-np.pi)/.42)**4);saw=((th*nu/(2*np.pi))%(nu/(2*np.pi/ (.85/ pleats))))
    ph=((th+np.pi)%(2*np.pi)-np.pi)/(.84/pleats);saw=np.abs((ph%1)-.5)*2
    R=R+amp*fr*(saw-.3)*np.clip(t*5,0,1)*(.5+t)+.012*np.sin(th*17+np.sin(th*3)*2)*(1-fr)*u+.006*np.sin(th*41)*(1-fr)*u
    V=np.stack([np.sin(th)*R,np.broadcast_to(y,R.shape),np.cos(th)*R+cz],-1).reshape(-1,3);F=grid(nu,nv,True)[:,::-1]
    pin=np.repeat((np.linspace(0,1,nv)<.035).astype(float),nu);pin=np.maximum(pin,np.repeat((np.linspace(0,1,nv)<.09)*.3,nu))
    if frames:V=drape(V,F,pin,[body_col(H)],frames=frames,**k)
    uv=np.stack([np.tile(th/(2*np.pi),nv),np.repeat(1-np.linspace(0,1,nv),nu)],1);return V,F,uv
def leg_weights(H,V,F,it=20):
    """skirt weights: hips near the waist, blending to each leg by side; front/back share so the cloth stays whole"""
    hip=H.J[BI['thighL'],1];kn=H.J[BI['shinL'],1];an=H.J[BI['footL'],1];W=np.zeros((len(V),len(BN)));x=V[:,0]/(.13*H.scale)
    l=np.clip(.5+.5*np.tanh(x*1.3),0,1);y=V[:,1];up=sst(hip-.02,hip-.30*H.scale,y);lo=sst(kn+.10,kn-.12,y)*.8
    W[:,BI['hips']]=1-up*.92
    for s_,q in(('L',l),('R',1-l)):W[:,BI['thigh'+s_]]=up*.92*q*(1-lo);W[:,BI['shin'+s_]]=up*.92*q*lo
    sp=sst(H.J[BI['spine2'],1]-.09,H.J[BI['spine2'],1]+.03,y);W[:,BI['spine']]=sp*W[:,BI['hips']];W[:,BI['hips']]*=1-sp
    return smoothW(V,F,W,it)
