import cv2,numpy as np
im=np.zeros((52*2,512*2,4),'u1');c=52
cv2.line(im,(90,c),(930,c),(66,104,150,255),9,cv2.LINE_AA);cv2.line(im,(90,c-2),(930,c-2),(104,150,196,255),3,cv2.LINE_AA)
cv2.fillPoly(im,[np.array([(920,c-17),(1016,c),(920,c+17),(938,c)])],(168,172,178,255),cv2.LINE_AA);cv2.line(im,(934,c),(1010,c),(225,228,232,255),3,cv2.LINE_AA)
for q in (-1,1): cv2.fillPoly(im,[np.array([(40,c+q*34),(150,c+q*34),(196,c+q*4),(74,c+q*4)])],(214,226,236,255),cv2.LINE_AA);[cv2.line(im,(60+i*18,c+q*32),(92+i*16,c+q*6),(150,166,184,255),2,cv2.LINE_AA) for i in range(6)]
cv2.imwrite('/home/user/g2/web/art/arrow.webp',cv2.resize(im,(512,52),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,90])
