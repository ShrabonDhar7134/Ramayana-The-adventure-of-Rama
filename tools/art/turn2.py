# frees the arms from Sita's four views, repairs the sari under them, takes the feet off, packs everything at half size
import cv2,numpy as np,json
from inpaint import lama
S=3112/1600.;OFF=dict(f=0,l=880,b=1576,r=2448);O='/home/user/g2/web/art/'
A=dict(r=[[(1385,240),(1366,252),(1352,300),(1347,350),(1354,418),(1360,422),(1383,500),(1410,585),(1418,640),(1422,690),(1426,725),(1442,748),(1475,762),(1492,754),(1492,690),(1474,640),(1458,590),(1428,490),(1423,420),(1431,414),(1432,385),(1436,340),(1441,300),(1430,262),(1410,244)]],
 l=[[(640,258),(622,300),(618,350),(626,417),(638,421),(633,490),(606,580),(584,640),(568,700),(568,745),(598,760),(628,738),(636,682),(644,640),(678,560),(702,480),(703,417),(703,410),(702,340),(690,290),(668,264)]],
 f=[[(112,246),(80,270),(50,400),(28,500),(10,640),(10,710),(40,765),(80,762),(75,690),(80,640),(106,540),(110,500),(112,425),(121,400),(116,330)],[(386,268),(394,330),(402,420),(418,520),(440,640),(440,700),(405,765),(374,757),(383,700),(384,640),(368,565),(354,500),(349,425),(344,395),(362,330),(377,275)]],
 b=[[(872,340),(858,420),(835,540),(822,640),(822,710),(860,765),(888,752),(884,690),(882,640),(886,560),(884,420),(880,345)],[(1160,246),(1196,275),(1215,415),(1230,540),(1248,650),(1248,710),(1205,765),(1182,752),(1194,690),(1193,640),(1168,560),(1150,480),(1141,420),(1138,330),(1148,262)]])
HEM=dict(f=[(80,1166),(100,1160),(140,1172),(200,1186),(262,1188),(300,1178),(352,1164),(370,1164)],l=[(460,1172),(480,1168),(520,1176),(600,1184),(660,1182),(724,1168),(740,1168)],b=[(900,1166),(920,1172),(990,1180),(1080,1180),(1172,1164),(1190,1164)],r=[(1320,1166),(1345,1170),(1420,1178),(1500,1180),(1590,1162),(1600,1162)])
def poly(P,v,H,W): m=np.zeros((H,W),'u1');cv2.fillPoly(m,[np.round((np.array(P,'f4')*S-[OFF[v],0])*16).astype('i4')],255,cv2.LINE_AA,4);return m/255.
meta={}
for v in 'flbr':
    im=cv2.imread(f'src/turn/sita_{v}_c.png',-1).astype('f4');H,W=im.shape[:2];c,a=im[...,:3].copy(),im[...,3]/255
    ms=[poly(P,v,H,W) for P in A[v]];m=np.maximum.reduce(ms)
    if v in 'lr': # the near arm lies on the sari: find its edge by colour
        k=np.full((H,W),cv2.GC_BGD,'u1');big=cv2.dilate(m,np.ones((13,13)))>.5;small=cv2.erode(m,np.ones((17,17)))>.5;k[big]=cv2.GC_PR_BGD;k[m>.5]=cv2.GC_PR_FGD;k[small]=cv2.GC_FGD
        cv2.grabCut(c.astype('u1'),k,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);g=((k==1)|(k==3)).astype('u1');yy=np.arange(H)[:,None]
        g=np.where(yy<430*S,(m>.5),g).astype('u1') # the sleeve is the same cloth: keep the drawn line there
        q=cv2.GaussianBlur(c,(0,0),2.5);skin=(q[...,2]/(q[...,1]+1)<1.66)&(q.mean(2)>52);low=(yy>424*S)&((yy<628*S)|(yy>668*S));wide=cv2.dilate(m,np.ones((9,9)))>.5;g=np.where(low,wide&skin,g).astype('u1');g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((9,9)))
        rt=q[...,2]/(q[...,1]+1);hd=(yy>668*S);g=np.where(hd,(m>.5)&(rt<1.76),g).astype('u1');h2=cv2.morphologyEx(g,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)));g=np.where(hd,h2,g).astype('u1')
        ya,yb=int(622*S),int(676*S);ea,eb=[(np.where(g[y]>0)[0].min(),np.where(g[y]>0)[0].max()) for y in (ya,yb)]
        for y in range(ya,yb+1):
            t=(y-ya)/(yb-ya);b_=9*np.sin(np.pi*np.clip(t*1.15,0,1));g[y]=0;g[y,int(ea[0]*(1-t)+eb[0]*t-b_):int(ea[1]*(1-t)+eb[1]*t+b_)]=1
        g=cv2.morphologyEx(g,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)));g3=cv2.morphologyEx(g,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)));g=np.where((yy>415*S)&(yy<600*S),g3,g).astype("u1");sl=(cv2.GaussianBlur((m>.5).astype('f4'),(0,0),14)>.56);g=np.where(yy<405*S,sl,g).astype('u1')
        n,lb,st,_=cv2.connectedComponentsWithStats(g);g=(lb==1+np.argmax(st[1:,4])).astype('f4');g=cv2.GaussianBlur(cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((5,5))),(0,0),2.2);g=np.clip((g-.42)/.36,0,1)
        cv2.imwrite(f'out/turn/arm_{v}.png',np.dstack([c,g*a*255]).clip(0,255).astype('u1'))
        hole=(cv2.dilate(np.maximum(m,g),np.ones((23,23)))>.05);hole|=(cv2.dilate(np.maximum(m,g),np.ones((61,75)))>.05)&(yy>424*S);near=cv2.dilate(m,np.ones((15,140)))>.5;hole|=cv2.dilate((near&skin&(yy>(470 if v=='l' else 424)*S)&(a>.5)&(q.mean(2)>80)).astype('u1'),np.ones((19,19)))>0;hole=hole.astype('f4');bg=cv2.GaussianBlur(c*a[...,None],(0,0),30)/(cv2.GaussianBlur(a,(0,0),30)[...,None]+1e-3);x=c*a[...,None]+bg*(1-a[...,None]);c=lama(x.clip(0,255).astype('u1'),hole*(a>.5),.5).astype('f4')
        far=cv2.dilate(hole,np.ones((41,41)));out=((far<.5)&(a>.9)&(yy>1100)).astype('f4');G=lambda z:cv2.resize(cv2.GaussianBlur(cv2.resize(z.astype('f4'),None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),11),(W,H));ok=(a>.9).astype('f4');tl=G(c*out[...,None])/(G(out)[...,None]+1e-3);lo=cv2.GaussianBlur(c*ok[...,None],(0,0),26)/(cv2.GaussianBlur(ok,(0,0),26)[...,None]+1e-3);k=cv2.GaussianBlur(hole,(0,0),16)*np.clip((yy-1130)/90,0,1);c=c*(1+(np.clip(tl/(lo+1),.7,1.7)-1)*(k*.85)[...,None])
    else: a=a*(1-cv2.GaussianBlur((m>.5).astype('f4'),(0,0),1.6))
    if v=='f': y0,x0=int(1166*S),int(118*S);cv2.imwrite('out/turn/toes.png',im[y0:,x0:int(206*S)].clip(0,255).astype('u1'))
    h=HEM[v];h=poly([(h[0][0]-40,-10)]+[(h[-1][0]+40,-10),(h[-1][0]+40,h[-1][1])]+h[::-1],v,H,W);a=a*cv2.GaussianBlur(h.astype('f4'),(0,0),1.2)
    cv2.imwrite(f'out/turn/body_{v}.png',np.dstack([c,a*255]).clip(0,255).astype('u1'))
