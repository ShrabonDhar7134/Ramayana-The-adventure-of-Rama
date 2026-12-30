"""Paints the fitted face with the picture: every texel looks itself up in the picture, the hidden half borrows from the seen half."""
from fit import *;from fit import _z
from skin import WIN,rgb
from scipy import ndimage as nd
from scipy.spatial import cKDTree
def sstep(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def project(who,H,p,ex,ey0,size=1280,hair_lum=None,picture='3944707a',delight=.65,skinfn=None):
    im=np.asarray(Image.open(glob.glob(f'/mnt/user-data/uploads/{picture}*')[0]).convert('RGB')).astype(float)/255;R=rot(*p[:3]);V=H.V+sum(target(EXPR+f)*w*S for e,w in ex.items() for f in EX[e]) if ex else H.V
    b=H.body();uv=(b.uv-WIN[:2])/(np.array(WIN[2:])-WIN[:2]);N0=H.N[b.vi];Vp=V[b.vi];Np=normals(V,clean(quads2tris(H.Fb)))[b.vi]
    A,cov=raster(uv,b.F,np.c_[H.V[b.vi],N0,Vp,Np],size);P0=A[...,:3];Q=(A[...,6:9]-ey0)@R.T;n=A[...,9:12];n=n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9);nz=(n@R.T)[...,2];xy=np.stack([Q[...,0]*p[3]+p[4],-(Q[...,1]*p[3]+p[5])],-1)
    # visibility against the posed mesh
    x0,y0=(xy[cov>0].min(0)-10);x1,y1=(xy[cov>0].max(0)+10);k=2;t=np.array([(p[4]-x0)*k,(-p[5]-y0)*k])-np.array([(R@ey0)[0],-(R@ey0)[1]])*p[3]*k;w,h=int((x1-x0)*k),int((y1-y0)*k)
    PV=V@R.T;g=[TRI]+[quads2tris(BF[group(f'helper-{s}-eye')]) for s in 'lr'];q2=np.c_[PV[:,0]*p[3]*k+t[0],-PV[:,1]*p[3]*k+t[1]];zb=np.full((h,w),-1e9);tid=np.full((h,w),-1);bar=np.zeros((h,w,3));F=np.concatenate(g);qq=q2[F];F=F[((qq.max(1)>0)&(qq.min(1)<[w,h])).all(1)];_z(q2,PV[:,2],F,zb,tid,bar)
    zz=A[...,6:9]@R.T;px=np.clip(((xy-[x0,y0])*k).astype(int),0,[w-1,h-1]);vis=zb[px[...,1],px[...,0]]-zz[...,2]<.0035
    C=np.stack([nd.map_coordinates(im[...,c],[xy[...,1]-.5,xy[...,0]-.5],order=1,mode='nearest') for c in range(3)],-1);ok=(cov>0)&vis&(nz>.12)
    if skinfn is not None:ok&=skinfn(C,xy)
    ok=nd.binary_erosion(nd.binary_opening(ok,iterations=2),iterations=3)|False
    W=sstep(.12,.75,nz)*nd.gaussian_filter(ok.astype(float),4)*ok
    # mirror partner of each texel on the resting face
    m=cov>0;yy,xx=np.nonzero(m);kt=cKDTree(P0[m]);d,j=kt.query(P0[m]*[-1,1,1]);mj=np.where(d<.004,j,-1);CM=np.zeros_like(C);WM=np.zeros_like(W);ii=mj>=0;CM[yy[ii],xx[ii]]=C[yy[mj[ii]],xx[mj[ii]]];WM[yy[ii],xx[ii]]=W[yy[mj[ii]],xx[mj[ii]]]
    a=W**2.5+1e-6;bm=WM**2.5;fr=(a/(a+bm))[...,None];out=C*fr+CM*(1-fr);conf=np.clip(np.maximum(W,WM)*1.6,0,1)
    return out,conf,P0,cov,dict(xy=xy,nz=nz,W=W)
if __name__=='__main__':
    for who in sys.argv[1:]:
        b2,p,ex,ey=pickle.load(open(F_+who+'.fit','rb'));H=Human(**b2);o,c,P,cov,_=project(who,H,p,ex,ey,picture='9a292a70' if who=='hanu' else '1c7f7dee' if who=='ravana' or who[:2]=='rk' else '3944707a');Image.fromarray((np.dstack([o,c])*255).clip(0,255).astype('u1')).save(F_+who+'_face.png')
