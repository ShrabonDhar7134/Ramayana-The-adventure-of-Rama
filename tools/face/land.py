import sys,numpy as np,mediapipe as mp
from mediapipe.tasks import python as P
from mediapipe.tasks.python import vision as V
from PIL import Image,ImageDraw
D=V.FaceLandmarker.create_from_options(V.FaceLandmarkerOptions(base_options=P.BaseOptions(model_asset_path='/tmp/face.task'),num_faces=6,min_face_detection_confidence=.2,min_face_presence_confidence=.2,output_facial_transformation_matrixes=True))
def det(im):
    im=np.ascontiguousarray(im[...,:3].astype('u1'));r=D.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=im));h,w=im.shape[:2];return [np.array([[p.x*w,p.y*h,p.z*w] for p in f]) for f in r.face_landmarks],r.facial_transformation_matrixes
if __name__=='__main__':
    A={'rama':('3944707a',(900,220,1200,560)),'laksh':('3944707a',(1420,350,1680,660)),'sita':('3944707a',(420,380,680,760)),'ravana':('1c7f7dee',(1223,250,1492,542)),'han':('9a292a70',None)}
    import glob
    for k,(f,b) in A.items():
        im=Image.open(glob.glob(f'/mnt/user-data/uploads/{f}*')[0]).convert('RGB');print(k,im.size)
        L,M=det(np.asarray(im.crop(b).resize(((b[2]-b[0])*3,(b[3]-b[1])*3),3)) if b else np.asarray(im))
        for i,l in enumerate(L):
            m=M[i];y=np.degrees(np.arctan2(m[0,2],m[2,2]));print('  face',i,l[:,:2].min(0).round(),l[:,:2].max(0).round(),'yaw',y.round(1),'pitch',np.degrees(np.arcsin(-m[1,2])).round(1))
            if b:
                q=l/3;q[:,:2]+=b[:2];np.save(k+'.npy',q);c=im.crop(b).resize(((b[2]-b[0])*3,(b[3]-b[1])*3),3);d=ImageDraw.Draw(c)
                for p in l:d.ellipse([p[0]-1.5,p[1]-1.5,p[0]+1.5,p[1]+1.5],fill=(255,255,0))
                c.save(k+'_l.png')
