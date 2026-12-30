import cv2,numpy as np,onnxruntime as o
s=o.InferenceSession('models/midas.onnx');n=s.get_inputs()[0];print(n.name,n.shape)
for k in ['group','ravana','hanuman']:
    im=cv2.imread(f'src/{k}_bg.png');x=cv2.resize(im,(384,384),interpolation=cv2.INTER_AREA)[:,:,::-1].astype('f4')/255;x=(x-[.485,.456,.406])/[.229,.224,.225]
    y=s.run(None,{n.name:x.transpose(2,0,1)[None].astype('f4')})[0].squeeze();y=(y-y.min())/(y.max()-y.min());np.save(f'src/{k}_d.npy',y);cv2.imwrite(f'/tmp/d_{k}.png',cv2.resize((y*255).astype('u1'),(800,450)))
