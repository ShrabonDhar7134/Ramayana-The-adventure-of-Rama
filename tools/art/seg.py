import sys,cv2,numpy as np,onnxruntime as o
s=o.InferenceSession('models/birefnet.onnx',providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name
def seg(im):
    x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype('f4')/255;x=(x-[.485,.456,.406])/[.229,.224,.225]
    y=s.run(None,{n:x.transpose(2,0,1)[None].astype('f4')})[0].squeeze();y=1/(1+np.exp(-y));return cv2.resize(y,(im.shape[1],im.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1)
J={'group':(0,0,2688,1512),'sita':(200,300,1150,1512),'deer':(1850,150,2688,1050),'rama':(620,60,1420,1512),'lak':(1250,200,1950,1512),'ravana':(0,0,2688,1512),'jatayu':(0,0,2688,1512),'hanuman':(500,0,1900,1512)}
import time
for k in (sys.argv[1:] if __name__=="__main__" else []):
    t=time.time();a,b,c,d=J[k];im=cv2.imread('src/%s.png'%('group' if k in('group','sita','deer','rama','lak') else k))[b:d,a:c];m=seg(im);cv2.imwrite(f'src/{k}_m.png',(m*255).astype('u1'));bg=np.full_like(im,(200,60,200));cv2.imwrite(f'/tmp/s_{k}.jpg',cv2.resize((im*m[...,None]+bg*(1-m[...,None])).astype('u1'),None,fx=.4,fy=.4));print(k,time.time()-t)
