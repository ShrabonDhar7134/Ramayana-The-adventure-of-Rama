"""Character assembly, AO, texture painting and export to the game's .chr.bin container."""
import numpy as np, json, struct
from mh import *
S=.1
def quads2tris(F):return np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]) if F.shape[1]==4 else F
def clean(F):
    ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);return F[ok]
def normals(V,F):
    n=np.zeros_like(V);a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]];fn=np.cross(b-a,c-a)
    for i in range(3):np.add.at(n,F[:,i],fn)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
class Part:
    def __init__(s,name,mat,V,F,W=None,uv=None,col=None,sway=None,N=None,morphs=None,double=False):
        s.name=name;s.mat=mat;s.V=np.asarray(V,float);s.F=clean(quads2tris(np.asarray(F)));n=len(s.V)
        s.W=W;s.uv=np.zeros((n,2)) if uv is None else np.asarray(uv,float)
        s.col=np.ones((n,3)) if col is None else (np.tile(col,(n,1)) if np.ndim(col)==1 else col)
        s.sway=np.zeros(n) if sway is None else sway
        s.N=normals(s.V,s.F) if N is None else N;s.morphs=morphs or {};s.ao=np.ones(n);s.double=double
    def sub(s,keep):
        """keep faces mask"""
        F=s.F[keep];u,inv=np.unique(F,return_inverse=True);s.F=inv.reshape(-1,3)
        for k in('V','W','uv','col','sway','N','ao'):setattr(s,k,getattr(s,k)[u])
        s.morphs={k:d[u] for k,d in s.morphs.items()}
        if hasattr(s,'vi'):s.vi=s.vi[u]
        return s
def rng(s=0):return np.random.default_rng(s)
def hemi(n):
    i=np.arange(n)+.5;p=np.arccos(1-i/n);t=np.pi*(1+5**.5)*i
    return np.stack([np.cos(t)*np.sin(p),np.sin(t)*np.sin(p),np.cos(p)],1)
def bake_ao(parts,extra=None,rays=48,dist=.35,occl=None):
    import trimesh
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    VV=[];FF=[];o=0
    for p in parts:
        if p.mat in('lash','brow'):continue
        VV.append(p.V);FF.append(p.F+o);o+=len(p.V)
    m=trimesh.Trimesh(np.concatenate(VV),np.concatenate(FF),process=False);I=RayMeshIntersector(m)
    H=hemi(rays)
    for p in parts:
        n=p.N;a=np.where(np.abs(n[:,:1])>.8,[[0,1,0]],[[1,0,0]]);t=np.cross(a,n);t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9;b=np.cross(n,t)
        D=(H[None,:,0:1]*t[:,None]+H[None,:,1:2]*b[:,None]+H[None,:,2:3]*n[:,None]).reshape(-1,3)
        O=np.repeat(p.V+n*.0035,rays,0)
        h=I.intersects_first(O,D);hit=h>=0
        d=np.full(len(O),9.)
        if hit.any():
            f=m.triangles[h[hit]];nn=m.face_normals[h[hit]];dd=((f[:,0]-O[hit])*nn).sum(1)/np.where(np.abs((D[hit]*nn).sum(1))<1e-6,1e-6,(D[hit]*nn).sum(1));d[hit]=np.abs(dd)
        w=np.tile(H[:,2],len(p.V));oc=np.clip(1-d/dist,0,1)**.7*w
        p.ao=1-oc.reshape(-1,rays).sum(1)/H[:,2].sum()
def export(path,parts,J,meta={},BN=BN,PAR=PAR):
    buf=bytearray();hdr={'bones':[[b,PAR[i],*(J[i]*1).round(5).tolist()] for i,b in enumerate(BN)],'meshes':[],'meta':meta}
    def put(a):
        while len(buf)%4:buf.append(0)
        o=len(buf);buf.extend(a.tobytes());return [o,a.size]
    tot=0
    for p in parts:
        n=len(p.V);lo=p.V.min(0);hi=p.V.max(0);sz=np.maximum(hi-lo,1e-6)
        W=p.W;ix=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,ix,1);w/=w.sum(1,keepdims=True)
        wq=np.round(w*255).astype(int);wq[:,0]+=255-wq.sum(1)
        m={'name':p.name,'mat':p.mat,'n':n,'lo':lo.tolist(),'sz':sz.tolist(),'double':p.double}
        m['pos']=put(np.round((p.V-lo)/sz*65535).astype('<u2'))
        m['nor']=put(np.round(np.c_[p.N,np.zeros(n)]*127).astype('i1'))
        ul=p.uv.min(0);us=np.maximum(p.uv.max(0)-ul,1e-6);m['ul']=ul.tolist();m['us']=us.tolist()
        m['uv']=put(np.round((p.uv-ul)/us*65535).astype('<u2'))
        m['col']=put(np.round(np.clip(np.c_[p.col,p.ao],0,1)*255).astype('u1'))
        if p.sway.any():m['sway']=put(np.round(np.clip(p.sway,0,1)*255).astype('u1'))
        m['ji']=put(ix.astype('u1'));m['jw']=put(wq.astype('u1'))
        m['idx']=put(p.F.astype('<u2' if n<65536 else '<u4').ravel());m['i32']=n>=65536
        ms=[]
        for k,d in p.morphs.items():
            q=np.abs(d).max(1)>2e-5
            if not q.any():continue
            i=np.nonzero(q)[0];sc=np.abs(d).max();ms.append({'name':k,'s':float(sc),'i':put(i.astype('<u4')),'d':put(np.round(d[i]/sc*32767).astype('<i2'))})
        m['morphs']=ms;hdr['meshes'].append(m);tot+=len(p.F)
    h=json.dumps(hdr,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
    open(path,'wb').write(struct.pack('<4sI',b'CHR1',len(h))+h+bytes(buf));print(path,'tris',tot,'KB',(len(h)+len(buf))//1024)
# ---------- body from MakeHuman
MORPH={'blink':[('eye-left-closure',1),('eye-right-closure',1)],'smile':[('mouth-corner-puller',1)],'sad':[('mouth-depression',1)],'open':[('mouth-open',1)],
 'browIn':[('eyebrows-left-inner-up',1),('eyebrows-right-inner-up',1)],'browUp':[('eyebrows-left-up',1),('eyebrows-right-up',1)],'browDown':[('eyebrows-left-down',1),('eyebrows-right-down',1)],
 'wide':[('eye-left-opened-up',1),('eye-right-opened-up',1)],'squint':[('eye-left-slit',1),('eye-right-slit',1)],'pucker':[('mouth-protusion',1)],'press':[('mouth-compression',1)],
 'sneer':[('nose-left-elevation',1),('nose-right-elevation',1)],'stretch':[('mouth-retraction',1)]}
def morph_deltas(scale=1):return {k:sum(target(EXPR+n)*w for n,w in l)*S*scale for k,l in MORPH.items()}
def split_uv(Fq,FTq):
    key=np.stack([Fq.ravel(),FTq.ravel()],1);u,inv=np.unique(key,axis=0,return_inverse=True)
    return u[:,0],u[:,1],inv.reshape(-1,4)
class Human:
    def __init__(s,scale=1,**kw):
        s.V=human(**kw)*S*scale;s.scale=scale
        y=s.V[BF[group('body')]].reshape(-1,3)[:,1].min();s.V[:,1]-=y
        s.J=joints(s.V);s.J[0]=(s.J[BI['thighL']]+s.J[BI['thighR']])/2+[0,.035,0]
        s.M=morph_deltas(scale);s.Fb=BF[group('body')];s.N=normals(s.V,clean(quads2tris(s.Fb)))
    def body(s,name='body',mat='skin',faces=None):
        g=group('body') if faces is None else faces
        vi,ti,F=split_uv(BF[g],BFT[g]);p=Part(name,mat,s.V[vi],F,WEIGHTS[vi],BT[ti],N=s.N[vi],morphs={k:d[vi] for k,d in s.M.items()});p.vi=vi;return p
    def helper(s,g,mat,uvbox=True):
        m=np.isin(BG,g);vi,ti,F=split_uv(BF[m],BFT[m]);uv=BT[ti]
        if uvbox:uv=(uv-uv.min(0))/(uv.max(0)-uv.min(0))
        p=Part(g[0] if len(g)==1 else mat,mat,s.V[vi],F,WEIGHTS[vi],uv,morphs={k:d[vi] for k,d in s.M.items()});p.vi=vi;return p
    def eyes(s):
        out=[]
        for S_ in 'lr':
            v=s.V[np.unique(BF[BG==f'helper-{S_}-eye'])];lo,hi=v.min(0),v.max(0);r=(hi[1]-lo[1])/2;c=np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,hi[2]-r*1.06])
            U,Vv=np.meshgrid(np.linspace(0,1,33),np.linspace(0,1,22));th=Vv*np.pi*.62;ph=U*2*np.pi
            bulge=1+.06*np.exp(-(th/.42)**4)
            P=np.stack([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)*1],-1)*(r*bulge)[...,None]
            P=P.reshape(-1,3)+c;i=np.arange(21*33).reshape(21,33)[:,:-1].ravel();F=np.stack([i,i+33,i+34,i+1],1)
            W=np.zeros((len(P),len(BN)));W[:,BI['eye'+S_.upper()]]=1;s.J[BI['eye'+S_.upper()]]=c
            uv=np.stack([.5+np.sin(th)*np.cos(ph)*.5,.5+np.sin(th)*np.sin(ph)*.5],-1).reshape(-1,2)
            uv=np.stack([.5+(th/np.pi)*np.cos(ph),.5+(th/np.pi)*np.sin(ph)],-1).reshape(-1,2)
            out.append(Part('eye'+S_.upper(),'eye',P,F,W,uv))
        return out
    def surf(s,Q,k=1,faces='body',off=0):
        """nearest body vertices to points Q -> idx,dist"""
        from scipy.spatial import cKDTree
        vi=np.unique(BF[group(faces)]);t=cKDTree(s.V[vi]);d,i=t.query(Q,k);return vi[i],d
    def wnear(s,Q,k=8,mask=None):
        from scipy.spatial import cKDTree
        vi=np.unique(BF[group('body')])
        if mask is not None:vi=vi[mask(s.V[vi])]
        t=cKDTree(s.V[vi]);d,i=t.query(Q,k);w=1/(d+1e-3)**2;w/=w.sum(1,keepdims=True)
        return (WEIGHTS[vi[i]]*w[...,None]).sum(1)
    def mnear(s,Q,k=4):
        i,d=s.surf(Q,k);w=1/(d+1e-4)**2;w/=w.sum(1,keepdims=True)
        return {m:(D[i]*w[...,None]).sum(1) for m,D in s.M.items()}
# ---------- UV raster
import numba
@numba.njit(cache=True)
def _rast(P,T,A,out,cov):
    h,w,_=out.shape
    for f in range(len(T)):
        a,b,c=P[T[f,0]],P[T[f,1]],P[T[f,2]]
        d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-12:continue
        x0=max(int(min(a[0],b[0],c[0])-1.5),0);x1=min(int(max(a[0],b[0],c[0])+2.5),w)
        y0=max(int(min(a[1],b[1],c[1])-1.5),0);y1=min(int(max(a[1],b[1],c[1])+2.5),h)
        for y in range(y0,y1):
            for x in range(x0,x1):
                px,py=x+.5,y+.5
                u=((b[0]-px)*(c[1]-py)-(c[0]-px)*(b[1]-py))/d;v=((c[0]-px)*(a[1]-py)-(a[0]-px)*(c[1]-py))/d;t=1-u-v
                m=min(u,v,t)
                e=1 if m>=-1e-4 else (0 if m<-.6 else .5)
                if e==0 or cov[y,x]>=e:continue
                cov[y,x]=e;out[y,x]=A[T[f,0]]*u+A[T[f,1]]*v+A[T[f,2]]*t
def raster(uv,F,A,size):
    """uv v-up; returns image with row0=top"""
    P=np.stack([uv[:,0]*size,(1-uv[:,1])*size],1);o=np.zeros((size,size,A.shape[1]));c=np.zeros((size,size));_rast(P,F.astype(np.int64),A.astype(float),o,c)
    from scipy import ndimage as nd
    if (c==0).any():
        i=nd.distance_transform_edt(c==0,return_distances=False,return_indices=True);o=o[i[0],i[1]]
    return o,c
# ---------- noise
def _h(i,s):
    i=i.astype(np.int64);n=(i[...,0]*374761393+i[...,1]*668265263+i[...,2]*2147483647+s*1274126177)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff;return ((n^(n>>16))&0xffff)/65535.
def noise(P,f,s=0):
    q=P*f;i=np.floor(q);t=q-i;t=t*t*(3-2*t);r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                w=(t[...,0] if a else 1-t[...,0])*(t[...,1] if b else 1-t[...,1])*(t[...,2] if c else 1-t[...,2]);r=r+w*_h(i+np.array([a,b,c]),s)
    return r
def fbm(P,f,o=4,s=0):return sum(noise(P,f*2**k,s+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
