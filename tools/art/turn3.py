# packs the free views at half size and measures how wide the figure is, row by row, seen from each side
import cv2,numpy as np,json
O='/home/user/g2/web/art/';sv=lambda n,im,q=90:cv2.imwrite(O+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])
def bleed(im): # colour runs a little past the edge so no halo shows when it is made smaller
    c,a=im[...,:3].astype('f4'),im[...,3:].astype('f4')/255;w=(a>.97)*1.;b=cv2.GaussianBlur(c*w,(0,0),5)/(cv2.GaussianBlur(w,(0,0),5)[...,None]+1e-3);k=np.clip((a-.6)/.4,0,1);return np.dstack([c*k+b*(1-k),a*255]).clip(0,255).astype('u1')
half=lambda im:cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
def rows(a,ax,n=56,k=80): # centre and half width around the turning axis
    H,W=a.shape;L=np.full(H,np.nan);R=np.full(H,np.nan)
    for y in range(H):
        x=np.where(a[y]>20)[0]
        if len(x): L[y],R[y]=x[0]-ax,x[-1]-ax
    ok=~np.isnan(L);yi=np.arange(H);L,R=np.interp(yi,yi[ok],L[ok]),np.interp(yi,yi[ok],R[ok])
    L=cv2.erode(L[:,None].astype('f4'),np.ones((k*2+1,1)))[:,0];R=cv2.dilate(R[:,None].astype('f4'),np.ones((k*2+1,1)))[:,0]
    g=lambda v:cv2.GaussianBlur(v[:,None].astype('f4'),(1,0),0,sigmaY=k*.9) if 0 else np.convolve(np.pad(v,(200,200),'edge'),np.hanning(2*k+1)/np.hanning(2*k+1).sum(),'same')[200:-200]
    L,R=g(L)-3,g(R)+3;q=np.linspace(0,H-1,n+1).astype(int);return [[round(float((L[i]+R[i])/2),1),round(float((R[i]-L[i])/2),1)] for i in q]
if __name__=='__main__':
    AX=dict(f=444,l=316,r=376,b=440);M=dict(views={},H=2400);eye=dict(f=[(389,250),(496,250)],r=[(484,250)],l=[(186,250)])
    for v in 'flbr':
        im=cv2.imread(f'out/turn/body_{v}.png',-1);M['views'][v]=dict(ax=AX[v],w=im.shape[1],rows=rows(im[...,3],AX[v]));sv('sv_'+v,half(bleed(im)))
        if v in eye: # closed lids
            t=im[...,:3].copy();m=np.zeros(t.shape[:2],'u1')
            for (x,y) in eye[v]:
                rx=30 if v=='f' else 25;cv2.ellipse(m,(x,y),(rx,17),0,0,360,255,-1)
            t=cv2.inpaint(t,m,9,cv2.INPAINT_TELEA);t=np.where(m[...,None]>0,cv2.GaussianBlur(t,(0,0),4),t)
            for (x,y) in eye[v]:
                rx=27 if v=='f' else 22;cv2.ellipse(t,(x*8,(y-2)*8),(rx*8,11*8),0,15,165,(28,30,44),3,cv2.LINE_AA,3)
            k=cv2.GaussianBlur(cv2.dilate(m,np.ones((7,7))),(0,0),3);xs=[e[0] for e in eye[v]];x0,x1,y0,y1=min(xs)-50,max(xs)+50,212,292;M['views'][v]['lid']=[x0,y0,x1-x0,y1-y0];sv('lid_'+v,np.dstack([t,k])[y0:y1,x0:x1],94)
    for v,P in dict(l=[(398,531),(414,933),(324,1236),(272,1470)],r=[(262,494),(266,927),(352,1236),(404,1470)]).items():
        im=cv2.imread(f'out/turn/arm_{v}.png',-1);y,x=np.where(im[...,3]>8);x0,x1,y0,y1=x.min()-6,x.max()+7,y.min()-6,y.max()+7;sv('sa_'+v,half(bleed(im[y0:y1,x0:x1])));M['arm_'+v]=dict(box=[int(x0),int(y0),int(x1-x0),int(y1-y0)],p=P)
    t=cv2.imread('out/turn/toes.png',-1);t[:22,:,3]=0;t=cv2.GaussianBlur(t,(0,0),.8);sv('toes',half(bleed(t)));M['toes']=[t.shape[1],t.shape[0]]
    d=cv2.imread('/home/user/g2/web/art/deer.webp',-1);print('deer',d.shape);M['foot']=[40, 40, 270, 270];M['deer']=rows(d[...,3],d.shape[1]*.5,40,24)
    json.dump(M,open(O+'turn.json','w'),separators=(',',':'));import os;print({f:os.path.getsize(O+f)//1024 for f in os.listdir(O) if f[:3] in('sv_','sa_','lid','toe','tur')})
