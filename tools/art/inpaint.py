import sys,cv2,numpy as np,torch
torch.set_num_threads(4)
_m=None
def lama(im,mask,scale=1.0):
    global _m
    if _m is None:_m=torch.jit.load('models/lama.pt',map_location='cpu').eval()
    H,W=im.shape[:2];h,w=[int(round(v*scale/8))*8 for v in(H,W)]
    a=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)[:,:,::-1].astype('f4')/255;b=(cv2.resize(mask.astype('f4'),(w,h))>.02).astype('f4')
    with torch.no_grad():y=_m(torch.from_numpy(a.transpose(2,0,1)[None].copy()),torch.from_numpy(b[None,None]))[0].numpy().transpose(1,2,0)[:,:,::-1]
    y=cv2.resize(y,(W,H),interpolation=cv2.INTER_CUBIC)*255;k=cv2.GaussianBlur(mask.astype('f4'),(0,0),2)[...,None].clip(0,1);k=np.maximum(k,mask[...,None]);return (im*(1-k)+y*k).clip(0,255).astype('u1')
if __name__=='__main__':
    for k in sys.argv[1:]:
        im=cv2.imread(f'src/{k}.png');m=cv2.imread(f'src/{k}_m.png',0)/255.
        if k=='hanuman':M=np.zeros(im.shape[:2]);M[0:1512,500:1900]=m;m=M
        m=cv2.dilate((m>.05).astype('u1'),np.ones((25,25)));m=m.astype('f4')
        # coarse to fine: a small pass finds the structure, a larger one the detail
        y=lama(im,m,.3);y=lama(y,m,.6) if 0 else y;cv2.imwrite(f'src/{k}_bg.png',y);cv2.imwrite(f'/tmp/bg_{k}.jpg',cv2.resize(y,None,fx=.45,fy=.45))
