import sys,cv2,numpy as np,onnxruntime as o
s=o.InferenceSession('models/birefnet.onnx');n=s.get_inputs()[0].name
def seg(im):
    x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype('f4')/255;x=(x-[.485,.456,.406])/[.229,.224,.225]
    y=s.run(None,{n:x.transpose(2,0,1)[None].astype('f4')})[0].squeeze();y=1/(1+np.exp(-y));return cv2.resize(y,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1)
J={'banyan':('group',0,0,1700,950),'fern':('group',2200,1050,2688,1512),'rtree':('group',1900,0,2688,900),'rock':('group',1650,980,2688,1512)}
for k in sys.argv[1:]:
    p,a,b,c,d=J[k];im=cv2.imread(f'src/{p}_bg.png')[b:d,a:c];m=seg(im);cv2.imwrite(f'out/c_{k}.png',np.dstack([im,m*255]).astype('u1'));q=(im*m[...,None]+170*(1-m[...,None])).astype('u1');cv2.imwrite(f'/tmp/c_{k}.png',cv2.resize(q,None,fx=.5,fy=.5))
