# sharpens a crop of a sheet four times over: up4.py sheet x0 y0 x1 y1 out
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
        super().__init__(); c=lambda a,b:nn.Conv2d(a,b,3,1,1); s.conv_first=c(3,64); s.body=nn.Sequential(*[R() for _ in range(23)]); s.conv_body=c(64,64); s.conv_up1=c(64,64); s.conv_up2=c(64,64); s.conv_hr=c(64,64); s.conv_last=c(64,3)
    def forward(s,x):
        f=s.conv_first(x); f=f+s.conv_body(s.body(f)); l=lambda y:F.leaky_relu(y,.2); f=l(s.conv_up1(F.interpolate(f,scale_factor=2))); f=l(s.conv_up2(F.interpolate(f,scale_factor=2))); return s.conv_last(l(s.conv_hr(f)))
net=N(); net.load_state_dict(torch.load('models/esrgan.pth',map_location='cpu',weights_only=True)['params_ema']); net.eval()
k,a,b,c,d,o=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]; im=cv2.imread(f'src/sheets/{k}.png')[b:d,a:c]
with torch.no_grad(): y=net(torch.from_numpy(im[:,:,::-1].copy()).permute(2,0,1)[None].float()/255)[0].clamp(0,1)
cv2.imwrite(o,(y.permute(1,2,0).numpy()[:,:,::-1]*255).astype('u1')); print(o,y.shape)
