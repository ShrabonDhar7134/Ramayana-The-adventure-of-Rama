"""Shapes the MakeHuman head so that its landmarks fall on those found in a reference picture."""
import sys;sys.path.insert(0,'/home/user/game/tools');import os;os.chdir('/home/user/game/tools')
import numpy as np,pickle,glob
from chrlib import *;from chrlib import _rast;from PIL import Image
F_='/home/user/game/tools/face/'
TRI=quads2tris(BF[group('body')]);TT=quads2tris(BFT[group('body')])
def render(V,R,s,t,size,tex,extra=True):
    """weak perspective: returns image, triangle id/barycentric position buffer"""
    w,h=size;P=V@R.T;xy=np.c_[P[:,0]*s+t[0],-P[:,1]*s+t[1]];z=P[:,2];g=[TRI];gt=[TT]
    if extra:
        for S_ in 'lr':m=group(f'helper-{S_}-eye');g.append(quads2tris(BF[m]));gt.append(quads2tris(BFT[m]))
    F=np.concatenate(g);T=np.concatenate(gt);q=xy[F];lo=q.min((1,2));k=((q.max(1)>0)&(q.min(1)<[w,h])).all(1);F=F[k];T=T[k];iseye=np.arange(len(k))[k]>=len(TRI)
    N=normals(P,np.concatenate(g));zb=np.full((h,w),-1e9);out=np.zeros((h,w,3));tid=np.full((h,w),-1);bar=np.zeros((h,w,3));_z(xy,z,F,zb,tid,bar)
    m=tid>=0;f=tid[m];b=bar[m];uv=(BT[T[f]]*b[...,None]).sum(1);n=(N[F[f]]*b[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True);H_,W_=tex.shape[:2];c=tex[np.clip(((1-uv[:,1])*H_).astype(int),0,H_-1),np.clip((uv[:,0]*W_).astype(int),0,W_-1)].astype(float)
    e=iseye[f];c[e]=240;l=.55+.5*np.clip(n@np.array([.2,.4,.9]),0,1);out[m]=np.clip(c*l[:,None],0,255);return out,F,tid,bar,e
import numba
@numba.njit(cache=True)
def _z(xy,z,F,zb,tid,bar):
    h,w=zb.shape
    for f in range(len(F)):
        a,b,c=xy[F[f,0]],xy[F[f,1]],xy[F[f,2]];d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9:continue
        x0=max(int(min(a[0],b[0],c[0])),0);x1=min(int(max(a[0],b[0],c[0]))+2,w);y0=max(int(min(a[1],b[1],c[1])),0);y1=min(int(max(a[1],b[1],c[1]))+2,h)
        for y in range(y0,y1):
            for x in range(x0,x1):
                px,py=x+.5,y+.5;u=((b[0]-px)*(c[1]-py)-(c[0]-px)*(b[1]-py))/d;v=((c[0]-px)*(a[1]-py)-(a[0]-px)*(c[1]-py))/d;t=1-u-v
                if min(u,v,t)<-1e-6:continue
                q=u*z[F[f,0]]+v*z[F[f,1]]+t*z[F[f,2]]
                if q>zb[y,x]:zb[y,x]=q;tid[y,x]=f;bar[y,x,0]=u;bar[y,x,1]=v;bar[y,x,2]=t
def rot(y,p,r):
    cy,sy,cp,sp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r);return np.array([[cr,-sr,0],[sr,cr,0],[0,0,1.]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
def lm_map(H,male):
    """landmark -> (3 vertices, weights), found by looking at the plain head from the front"""
    from importlib import import_module;sys.path.insert(0,F_);land=import_module('land');tex=np.asarray(Image.open('/home/user/dl/mhd/x/usr/share/makehuman/data/skins/textures/young_lightskinned_%s_diffuse%s.png'%(('male','2') if male else ('female','3'))).convert('RGB'))
    c=(H.J[BI['eyeL']]+H.J[BI['eyeR']])/2;s=2600;acc={}
    for y in(-.35,0,.35):
        R=rot(y,0,0);t=np.array([450,430])-np.array([(R@c)[0]*s,-(R@c)[1]*s]);im,F,tid,bar,e=render(H.V,R,s,t,(900,900),tex);bg=im.copy();bg[tid<0]=(120,130,125);L,_=land.det(bg)
        if y==0:Image.fromarray(bg.astype('u1')).save(F_+'neutral_%s.png'%('m' if male else 'f'))
        if not L:print('no face at',y);continue
        for i,p in enumerate(L[0]):
            x,z=int(p[0]),int(p[1]);
            if not(0<=x<900 and 0<=z<900) or tid[z,x]<0:continue
            f=tid[z,x];n=np.cross(H.V[F[f,1]]-H.V[F[f,0]],H.V[F[f,2]]-H.V[F[f,0]]);n=R@n/np.linalg.norm(n);pt=(H.V[F[f]]*bar[z,x][:,None]).sum(0);acc.setdefault(i,[]).append((n[2],pt))
    from scipy.spatial import cKDTree;vi=np.unique(TRI);vi=vi[H.V[vi][:,2]>c[2]-.14];kt=cKDTree(H.V[vi]);out={}
    for i,l in acc.items():
        if i>=468:continue
        w=np.array([max(a,0)**2+1e-3 for a,_ in l]);p=(np.array([q for _,q in l])*w[:,None]).sum(0)/w.sum();d,j=kt.query(p,4);k=1/(d+1e-4)**2;out[i]=(vi[j],k/k.sum())
    return out
MOUTH=1.
def hard(n):
    if n.startswith(('head/head-scale','ears/ear-scale')):return 3.
    if n.startswith('forehead/forehead-nubian'):return 3.
    return MOUTH if n.startswith(('mouth/','chin/')) else 1.
def pairs():
    """list of (name, [target files]) with left and right tied together"""
    o={}
    for d in('head','forehead','eyebrows','eyes','nose','mouth','chin','cheek','ears'):
        for f in sorted(glob.glob(D+f'targets/{d}/*.target')):
            n=os.path.basename(f)[:-7]
            if d=='head' and('age' in n or 'trans' in n or n.startswith('head-angle')or 'back-scale' in n):continue
            if d=='ears' and not('trans' in n or 'scale' in n):continue
            if d in('mouth','nose') and n.endswith(('trans-in','trans-out')):continue
            b=n[2:] if n[:2] in('l-','r-') else n;o.setdefault(d+'/'+b,[]).append(d+'/'+n)
    return o
EX={'open':['mouth-open'],'smile':['mouth-corner-puller'],'sq':['eye-left-slit','eye-right-slit'],'up':['eye-left-opened-up','eye-right-opened-up'],'bd':['eyebrows-left-down','eyebrows-right-down'],'bu':['eyebrows-left-inner-up','eyebrows-right-inner-up'],'el':['mouth-elevation'],'pr':['mouth-parling']}
def fit(H,L2,male,expr=(),ears=None,mouth=1.,lam=1.1,it=14,skip=(),verbose=True):
    """L2: landmarks in the picture (x right, y down). Returns {target:weight}, pose, expression weights"""
    global MOUTH;MOUTH=mouth;M=lm_map(H,male);ids=np.array([i for i in sorted(M) if i not in skip]);
    if ears is not None:
        e=np.linalg.norm(target('ears/r-ear-scale-incr'),axis=1);q=np.nonzero(e>.25*e.max())[0];q=np.intersect1d(q,np.unique(TRI));y=H.V[q,1];a=q[np.argsort(-y)[:4]];b_=q[np.argsort(y)[:4]];M[900]=(a,np.full(4,.25));M[901]=(b_,np.full(4,.25));ids=np.r_[ids,900,901];L2=np.r_[L2,np.zeros((902-len(L2),3))];L2[900,:2]=ears[0];L2[901,:2]=ears[1]
    Vi=np.array([M[i][0] for i in ids]);Wi=np.array([M[i][1] for i in ids])[...,None];at=lambda X:(X[Vi]*Wi).sum(1)
    P0=at(H.V);T=pairs();nm=[k for k in T];B=np.stack([at(sum(target(f) for f in T[k])*S) for k in nm]);ex=[e for e in expr if all(has(EXPR+x) for x in EX[e])];
    if ex:B=np.concatenate([B,np.stack([at(sum(target(EXPR+f) for f in EX[k])*S) for k in ex])])
    X=L2[ids,:2].copy();X[:,1]*=-1;c=np.zeros(len(B));w=np.ones(len(ids));dep=L2[ids,2];
    from scipy.optimize import least_squares,lsq_linear
    ey=(H.J[BI['eyeL']]+H.J[BI['eyeR']])/2;HD=np.unique(TRI);HD=HD[(H.V[HD][:,1]>ey[1]-.13)&(np.abs(H.V[HD][:,0])<.12)];BH=np.stack([sum(target(f) for f in T[k])[HD]*S for k in nm]+[sum(target(EXPR+f) for f in EX[k])[HD]*S for k in ex]);mv=np.array([np.sqrt((b**2).sum(1)[H.V[HD][:,1]>ey[1]-.11].mean()) for b in BH[:len(nm)]]);mv=np.clip(mv/np.median(mv),.45,3.);mv*=np.array([2.2 if n.startswith(('cheek/cheek-bones','cheek/cheek-inner','forehead/forehead-temple','head/head-diamond','head/head-inv','head/head-tri')) else 1. for n in nm]);mv*=np.array([hard(n) for n in nm]);OV=[284,251,389,356,454,323,361,288,397,365,379,378,400];sz=np.ptp(X[:,1]);p=np.array([.4,0,0,sz/np.ptp(P0[:,1]),0,0]);
    def proj(p,Q):R=rot(*p[:3]);q=(Q-ey)@R.T;return q[:,:2]*p[3]+p[4:6]
    p[4:6]=X.mean(0)-proj(p,P0).mean(0)
    for k in range(it):
        Q=P0+np.tensordot(c,B,1);
        # points that face away from the viewer count for little
        n=nrm_at(H,Vi,Wi)@rot(*p[:3]).T;w=np.clip(n[:,2]*1.6+.15,.06,1);w[ids>=900]=1.2
        s=least_squares(lambda a:((proj(a,Q)-X)*w[:,None]).ravel()/sz*100,p,loss='soft_l1');p=s.x;R=rot(*p[:3]);A=np.stack([(b@R.T)[:,:2]*p[3] for b in B],-1);r=X-proj(p,P0);ww=np.repeat(w,2)
        # the far edge of the face is an outline: pin the outermost points of the head to it
        SI=[];VV=H.V[HD]+np.tensordot(c,BH,1);q=proj(p,VV)
        for i in OV:
            yy=-L2[i,1];m=np.abs(q[:,1]-yy)<sz*.02
            if m.sum()<3:continue
            j=np.nonzero(m)[0][q[m,0].argmax()];SI.append((j,L2[i,0]-q[j,0]))
        if k>2:
            j=np.array([a for a,_ in SI]);d=np.array([b for _,b in SI]);As=((BH[:,j]@R.T)[...,0]*p[3]).T;cur=As@c;A=np.r_[A.reshape(-1,len(B)),np.zeros((0,len(B)))].reshape(-1,2,len(B));As=As*1.6;extra=(As,(d+cur)*1.6)
        else:extra=(np.zeros((0,len(B))),np.zeros(0))
        l=lam*sz/100*np.sqrt(len(ids)/30)*np.r_[mv,np.full(len(ex),.25)];c=lsq_linear(np.r_[A.reshape(-1,len(B))*ww[:,None],extra[0],np.diag(l)],np.r_[r.ravel()*ww,extra[1],np.zeros(len(B))],(0,1.0)).x
    e=np.linalg.norm(X-proj(p,P0+np.tensordot(c,B,1)),axis=1);
    if verbose:print('pose',np.degrees(p[:3]).round(1),'scale',p[3].round(1),'error %% of face height: before n/a, after mean %.2f visible %.2f'%(e.mean()/sz*100,(e*w).sum()/w.sum()/sz*100));print({k:round(v,2) for k,v in zip(nm+list(ex),c) if v>.4})
    det={f:v for k,v in zip(nm,c) if v>.01 for f in T[k]};return det,p,dict(zip(ex,c[len(nm):]))
def nrm_at(H,Vi,Wi):n=(H.N[Vi]*Wi).sum(1);return n/np.linalg.norm(n,axis=1,keepdims=True)
