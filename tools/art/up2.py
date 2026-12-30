# sharpens every view on a sheet twice over: up2.py sheet x0 y0 x1 y1 out
import sys,cv2,numpy as np,torch,torch.nn as nn,torch.nn.functional as F
class D(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__()
        for i in range(5): setattr(s,f'conv{i+1}',nn.Conv2d(n+i*g,g if i<4 else n,3,1,1))
    def forward(s,x):
        a=[x]
        for i in range(4): a.append(F.leaky_relu(getattr(s,f'conv{i+1}')(torch.cat(a,1)),.2))
        return s.conv5(torch.cat(a,1))*.2+x
class R(nn.Module):
    def __init__(s): super().__init__(); s.rdb1,s.rdb2,s.rdb3=D(),D(),D()
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class N(nn.Module):
    def __init__(s):
        super().__init__(); c=lambda a,b:nn.Conv2d(a,b,3,1,1); s.conv_first=c(12,64); s.body=nn.Sequential(*[R() for _ in range(23)]); s.conv_body=c(64,64); s.conv_up1=c(64,64); s.conv_up2=c(64,64); s.conv_hr=c(64,64); s.conv_last=c(64,3)
    def forward(s,x):
        f=s.conv_first(F.pixel_unshuffle(x,2)); f=f+s.conv_body(s.body(f)); l=lambda y:F.leaky_relu(y,.2); f=l(s.conv_up1(F.interpolate(f,scale_factor=2))); f=l(s.conv_up2(F.interpolate(f,scale_factor=2))); return s.conv_last(l(s.conv_hr(f)))
net=N(); net.load_state_dict(torch.load('models/esrgan2.pth',map_location='cpu',weights_only=True)['params_ema']); net.eval()
V=dict(rama=dict(f=(84,330),l=(398,622),b=(706,952),r=(1044,1270)),lak=dict(f=(74,328),l=(368,656),b=(702,956),r=(1028,1298)),hanuman=dict(f=(56,384),l=(398,690),b=(664,988),r=(996,1288)),ravana=dict(f=(46,394),l=(346,664),b=(674,1020),r=(1028,1330)),jatayu=dict(f=(62,342),l=(374,702),b=(702,978),r=(970,1300)))
if __name__=='__main__':
    k=sys.argv[1]
    for v,(a,c) in V[k].items():
        im=cv2.imread(f'src/sheets/{k}.png')[100:708,a:c]
        with torch.no_grad(): y=net(torch.from_numpy(im[:,:,::-1].copy()).permute(2,0,1)[None].float()/255)[0].clamp(0,1)
        y=y.permute(1,2,0).numpy()[:,:,::-1]*255;z=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4);cv2.imwrite(f'src/turn/{k}_{v}.png',(y*.55+z*.45).clip(0,255).astype('u1'));print(k,v,flush=True)
