"""CMU mocap -> clips on the game skeleton. Rotations are model-space-aligned locals (rest = identity)."""
import numpy as np, json, struct, sys
from scipy.spatial.transform import Rotation as R, Slerp
from mh import *
B='/home/user/una-dinosauria/cmu-mocap/data/'
def bvh(n):
    L=open(f'{B}{int(n.split("_")[0]):03d}/{n}.bvh').read().split('\n');names=[];off=[];par=[];st=[];i=0;ch=0;chs=[]
    cur=None
    while 'MOTION' not in L[i]:
        a=L[i].split()
        if a and a[0] in('ROOT','JOINT'):names.append(a[1]);par.append(st[-1] if st else -1);cur=len(names)-1;off.append(None)
        elif a and a[0]=='End':cur=None
        elif a and a[0]=='{':st.append(cur)
        elif a and a[0]=='}':st.pop()
        elif a and a[0]=='OFFSET' and st[-1] is not None:off[st[-1]]=[float(x) for x in a[1:]]
        elif a and a[0]=='CHANNELS':chs.append((ch,int(a[1])));ch+=int(a[1])
        i+=1
    M=np.array([[float(x) for x in l.split()] for l in L[i+3:] if l.strip()])[::4]  # 30 fps
    G=[];
    for j,(c,k) in enumerate(chs):
        e=M[:,c+k-3:c+k];l=R.from_euler('ZYX',e,degrees=True);G.append(l if par[j]<0 else G[par[j]]*l)
    O=np.array(off);P=np.zeros((len(names),3))
    for j in range(len(names)):P[j]=O[j]+(P[par[j]] if par[j]>=0 else 0)
    return names,par,P,G,M[:,:3]
MAP={'hips':'Hips','spine':'LowerBack','spine2':'Spine','chest':'Spine1','neck':'Neck1','head':'Head'}
for S_,N in(('L','Left'),('R','Right')):MAP.update({'clav'+S_:N+'Shoulder','uarm'+S_:N+'Arm','farm'+S_:N+'ForeArm','hand'+S_:N+'Hand','thigh'+S_:N+'UpLeg','shin'+S_:N+'Leg','foot'+S_:N+'Foot'})
CH={'uarm':'farm','farm':'hand','thigh':'shin','shin':'foot'}
SC={'LeftArm':'LeftForeArm','LeftForeArm':'LeftHand','LeftUpLeg':'LeftLeg','LeftLeg':'LeftFoot'};SC.update({k.replace('Left','Right'):v.replace('Left','Right') for k,v in SC.items()})
HM=human('male',muscle=.75,prop=1)*.1;J=joints(HM);J[0]=(J[BI['thighL']]+J[BI['thighR']])/2+[0,.035,0]
def align(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);s=np.linalg.norm(c);
    return R.identity() if s<1e-8 else R.from_rotvec(c/s*np.arctan2(s,a@b))
KEYS=list(MAP)
def retarget(n,t0=0,t1=None,face=True):
    names,par,P,G,root=bvh(n);t0=int(t0*30);t1=None if t1 is None else int(t1*30);W={}
    for b,s in MAP.items():
        A=R.identity();b0=b[:-1]
        if b0 in CH:
            j=names.index(s);A=align(J[BI[CH[b0]+b[-1]]]-J[BI[b]],P[names.index(SC[s])]-P[j])
        elif b0=='hand':A=W['farm'+b[-1]][1]
        g=G[names.index(s)][t0:t1];W[b]=(g*A,A)
    root=root[t0:t1];leg=abs(P[names.index('LeftFoot'),1]-P[names.index('LeftUpLeg'),1]);k=(J[BI['thighL'],1]-J[BI['footL'],1])/leg
    Wr={b:w[0] for b,w in W.items()};hip=root*k
    return Wr,hip
def yawfix(Wr,hip,yaw=None):
    if yaw is None:
        f=Wr['hips'].apply([0,0,1]).mean(0);yaw=np.arctan2(f[0],f[2])
    Q=R.from_euler('y',-yaw);return {b:Q*w for b,w in Wr.items()},Q.apply(hip)
def local(Wr):
    o={}
    for b in KEYS:
        p=PAR[BI[b]];pn=BN[p] if p>=0 else None
        while pn and pn not in Wr:p=PAR[p];pn=BN[p] if p>=0 else None
        o[b]=(Wr[pn].inv()*Wr[b] if pn else Wr[b]).as_quat()
    return o
def cont(q):
    q=q.copy()
    for i in range(1,len(q)):
        if (q[i]*q[i-1]).sum()<0:q[i]=-q[i]
    return q
def pose_vec(L,i):return np.concatenate([L[b][i]*np.sign(L[b][i][3]+1e-9) for b in('thighL','thighR','shinL','shinR','uarmL','uarmR','farmL','farmR','spine')])
def loopify(L,hip,lo,hi,blend,minv=0):
    n=len(hip);X=np.array([pose_vec(L,i) for i in range(n)]);V=np.gradient(X,axis=0)*4;X=np.c_[X,V];best=(9e9,)
    for a in range(0,max(1,n-lo-blend-1)):
        for b in range(a+lo,min(a+hi,n-blend-1)):
            d=((X[a]-X[b])**2).sum()
            if minv:
                if np.hypot(*(hip[b]-hip[a])[[0,2]])/(b-a)*30<minv:continue
                yd=(R.from_quat(L['hips'][a]).inv()*R.from_quat(L['hips'][b])).magnitude();d+=yd**2*4
            if d<best[0]:best=(d,a,b)
    _,a,b=best;m=b-a;out={}
    w=np.linspace(0,1,blend+2)[1:-1]
    for k,q in L.items():
        q=cont(q);s=q[a:b].copy()
        for i in range(blend):   # fade from continuation past the end into the start
            c=q[b+i];c=c if (c*s[i]).sum()>0 else -c;s[i]=c*(1-w[i])+s[i]*w[i]
        out[k]=s/np.linalg.norm(s,axis=1,keepdims=True)
    vel=(hip[b]-hip[a])/m;t=np.arange(m)[:,None];h=hip[a:b]-hip[a]-vel*t
    for i in range(blend):h[i]=(hip[b+i]-hip[a]-vel*(m+i))*(1-w[i])+h[i]*w[i]
    h[:,1]+=hip[a,1];return out,h,vel*30,best[0]
CL={}
def add(name,src,t0=0,t1=None,loop=None,blend=8,inplace=True):
    Wr,hip=retarget(src,t0,t1)
    if loop:  # travel direction for locomotion, facing for idles
        d=hip[-1]-hip[0];yaw=np.arctan2(d[0],d[2]) if loop=='move' else None;Wr,hip=yawfix(Wr,hip,yaw)
        lo,hi={'move':(16,60),'run':(12,40)}.get(loop,(loop if isinstance(loop,tuple) else (16,60)))
        L,h,v,e=loopify(local(Wr),hip,lo,hi,blend,.45 if loop=='move' else 2.2 if loop[0]<30 else 0)
        if loop=='move' or loop[0]<30:
            Q=R.from_euler('y',-np.arctan2(v[0],v[2]));L['hips']=cont((Q*R.from_quat(L['hips'])).as_quat());h=Q.apply(h);v=Q.apply(v)
        else:
            hq=R.from_quat(L['hips']);f=(hq*R.from_quat(L['spine'])*R.from_quat(L['spine2'])*R.from_quat(L['chest'])).apply([0,0,1]).mean(0);Q=R.from_euler('y',-np.arctan2(f[0],f[2]));L['hips']=cont((Q*hq).as_quat());h=Q.apply(h-h.mean(0)*[1,0,1])
    else:
        f=Wr['chest'].apply([0,0,1]).mean(0);Wr,hip=yawfix(Wr,hip,np.arctan2(f[0],f[2]));L=local(Wr);L={k:cont(q) for k,q in L.items()};h=hip-hip[0]*[1,0,1];v=np.zeros(3);e=0
    CL[name]=(L,h,v);print(f'{name:12s} {src:8s} n={len(h):4d} {len(h)/30:.1f}s v={np.round(v,2)} hipy={h[:,1].mean():.2f} err={e:.3f}')
IDLE=(110,240)
add('sitaIdle','137_23',8,30,IDLE,14);add('sitaWalk','137_24',.5,None,'move');add('sitaPick','137_22',1.5,9)
add('strongIdle','137_41',8,34,IDLE,14);add('strongWalk','137_42',.5,None,'move')
add('oldIdle','137_32',8,32,IDLE,14);add('oldWalk','137_33',3,14,'move')
add('idle','137_28',7,28,IDLE,14);add('walk','07_01',0,None,'move');add('run','09_01',0,None,(16,30),4)
add('run2','143_42',1,4,(16,34),5);add('jog','16_35',0,None,(16,34),5)
add('sneak','139_29',2,14,'move');add('rushed','142_14',2,12,'move');add('sadWalk','142_15',4,30,'move');add('scaredWalk','142_17',4,30,'move')
add('explain','18_08',1,17);add('explainB','19_08',1,17);add('quarrel','18_10',1,14);add('quarrelB','19_10',1,14);add('look','139_01',.5,9)
add('cry','79_72',1,7);add('scared','79_73',1,7);add('bowdown','111_02',.3,3.4);add('bow','79_86',.3,5.4);add('offer','80_27',.5,8);add('upset','79_74',.5,7.4);add('weep','80_45',1,12);add('direct','139_25',.3,5.3)
# ---- write
buf=bytearray();H={'fps':30,'bones':KEYS,'legs':float(J[BI['thighL'],1]-J[BI['footL'],1]),'hipRest':float(J[0,1]-HM[BF[group('body')]].reshape(-1,3)[:,1].min()),'clips':{}}
J0=J.copy()
for n,(L,h,v) in CL.items():
    if n not in('run','bow','run2','jog','walk','sitaWalk','strongWalk','oldWalk','rushed','sneak') :  # 15 fps is enough for slow acting
        st=2
    else:st=1
    L={k:q[::st] for k,q in L.items()};h=h[::st]
    q=np.stack([L[b] for b in KEYS],1);o=len(buf);buf+=np.round(q*32767).astype('<i2').tobytes();o2=len(buf);buf+=np.round(h*4000).astype('<i2').tobytes()
    while len(buf)%4:buf.append(0)
    H['clips'][n]={'n':len(h),'fps':30/st,'q':o,'h':o2,'v':[round(float(x),3) for x in v]}
hd=json.dumps(H,separators=(',',':')).encode();hd+=b' '*(-len(hd)%4);open('../web/assets/anims.bin','wb').write(struct.pack('<4sI',b'ANM1',len(hd))+hd+bytes(buf));print(len(buf)//1024,'KB')
