"""MakeHuman (CC0) base mesh access + morphing."""
import numpy as np, json, os, re, functools
D='/home/user/makehumancommunity/makehuman/makehuman/data/'
def load_obj(p):
    V=[];T=[];F=[];FT=[];G=[];g=''
    for l in open(p):
        if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '):T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('g '):g=l.split()[1]
        elif l.startswith('f '):
            a=[x.split('/') for x in l.split()[1:]]
            f=[int(x[0])-1 for x in a];t=[int(x[1])-1 if len(x)>1 and x[1] else -1 for x in a]
            if len(f)==3:f.append(f[2]);t.append(t[2])
            F.append(f);FT.append(t);G.append(g)
    return np.array(V),np.array(T),np.array(F),np.array(FT),np.array(G)
BV,BT,BF,BFT,BG=load_obj(D+'3dobjs/base.obj')
@functools.lru_cache(None)
def target(name):
    d=np.zeros_like(BV)
    for l in open(D+'targets/'+name+'.target'):
        if l[0]=='#' or not l.strip():continue
        a=l.split();d[int(a[0])]=[float(x) for x in a[1:4]]
    return d
def has(name):return os.path.exists(D+'targets/'+name+'.target')
def _tri(v,lo,mid,hi):
    return {lo:max(0,1-2*v),hi:max(0,2*v-1),mid:1-abs(2*v-1)}
def human(gender='male',age=25,muscle=.5,weight=.5,height=.5,prop=.5,race=(0,0,1),cup=.5,firm=.5,detail={}):
    """race=(african,asian,caucasian); age young=25 old=90"""
    V=BV.copy()
    o=np.clip((age-25)/65,0,1);A={'young':1-o,'old':o}
    if age<25:
        c=(25-age)/13.;A={'young':1-c,'child':c}   # child ~ 12
    M=_tri(muscle,'minmuscle','averagemuscle','maxmuscle');W=_tri(weight,'minweight','averageweight','maxweight')
    H=_tri(height,'minheight','_','maxheight');P=_tri(prop,'uncommonproportions','_','idealproportions')
    C=_tri(cup,'mincup','averagecup','maxcup');Fm=_tri(firm,'minfirmness','averagefirmness','maxfirmness')
    def add(n,w):
        nonlocal V
        if w>1e-4 and has(n):V=V+target(n)*w
    for a,aw in A.items():
        for r,rw in zip(('african','asian','caucasian'),race):add(f'macrodetails/{r}-{gender}-{a}',aw*rw)
        for m,mw in M.items():
            for w,ww in W.items():
                k=aw*mw*ww
                add(f'macrodetails/universal-{gender}-{a}-{m}-{w}',k)
                for h,hw in H.items():add(f'macrodetails/height/{gender}-{a}-{m}-{w}-{h}',k*hw)
                for p,pw in P.items():add(f'macrodetails/proportions/{gender}-{a}-{m}-{w}-{p}',k*pw)
                if gender=='female':
                    for c,cw in C.items():
                        for f,fw in Fm.items():add(f'breast/female-{a}-{m}-{w}-{c}-{f}',k*cw*fw)
    for n,w in detail.items():
        d,b=n.split('/')
        names=[n] if has(n) else [f'{d}/l-{b}',f'{d}/r-{b}']
        for q in names:
            if not has(q):raise KeyError(q)
            V=V+target(q)*w
    return V
SK=json.load(open(D+'rigs/default.mhskel'));WT=json.load(open(D+'rigs/default_weights.mhw'))['weights']
def _map(b):
    s=b[-2:] if b[-2:] in('.L','.R') else '';n=b[:-2] if s else b;S=s[1:] if s else ''
    if n in('root','pelvis'):return 'hips'
    if n in('spine05','spine04'):return 'spine'
    if n=='spine03':return 'spine2'
    if n in('spine02','spine01','breast'):return 'chest'
    if n in('neck01','neck02'):return 'neck'
    if n in('jaw','special04','oris02','oris01','oris06' if s else 'x_','oris07') or n.startswith('tongue'):return 'jaw'
    if n=='eye':return 'eye'+S
    if n in('clavicle','shoulder01'):return 'clav'+S
    if n in('upperarm01','upperarm02'):return 'uarm'+S
    if n=='lowerarm01':return 'farm'+S
    if n=='lowerarm02':return 'ftw'+S
    if n=='wrist' or n.startswith('metacarpal'):return 'hand'+S
    m=re.match(r'finger(\d)-(\d)',n)
    if m:return f'f{m[1]}{m[2]}{S}'
    if n.startswith('upperleg'):return 'thigh'+S
    if n.startswith('lowerleg'):return 'shin'+S
    if n=='foot':return 'foot'+S
    if n.startswith('toe'):return 'toe'+S
    return 'head'
HEADJ={'hips':'spine05','spine':'spine05','spine2':'spine03','chest':'spine02','neck':'neck01','head':'neck03','jaw':'jaw'}
BONES=[('hips',None),('spine','hips'),('spine2','spine'),('chest','spine2'),('neck','chest'),('head','neck'),('jaw','head'),('eyeL','head'),('eyeR','head')]
for S in 'LR':
    BONES+=[('clav'+S,'chest'),('uarm'+S,'clav'+S),('farm'+S,'uarm'+S),('ftw'+S,'farm'+S),('hand'+S,'ftw'+S)]
    for f in range(1,6):
        BONES+=[(f'f{f}1{S}','hand'+S),(f'f{f}2{S}',f'f{f}1{S}'),(f'f{f}3{S}',f'f{f}2{S}')]
    BONES+=[('thigh'+S,'hips'),('shin'+S,'thigh'+S),('foot'+S,'shin'+S),('toe'+S,'foot'+S)]
BN=[b for b,_ in BONES];BI={b:i for i,b in enumerate(BN)};PAR=[-1 if p is None else BI[p] for _,p in BONES]
def _hj(b):
    if b in HEADJ:return HEADJ[b]
    S='.'+b[-1];n=b[:-1]
    m=re.match(r'f(\d)(\d)$',n)
    if m:return f'finger{m[1]}-{m[2]}'+S
    return {'eye':'eye','clav':'clavicle','uarm':'upperarm01','farm':'lowerarm01','ftw':'lowerarm02','hand':'wrist','thigh':'upperleg01','shin':'lowerleg01','foot':'foot','toe':'toe2-1'}[n]+S
def joints(V):
    J=[]
    for b in BN:
        k=SK['bones'][_hj(b)]['head'];J.append(V[SK['joints'][k]].mean(0))
    J=np.array(J)
    J[0]=(J[BI['thighL']]+J[BI['thighR']])/2+[0,.35,0]
    return J
def weights():
    W=np.zeros((len(BV),len(BN)))
    for b,l in WT.items():
        i=BI[_map(b)]
        for v,w in l:W[int(v),i]+=w
    s=W.sum(1);W[s==0,BI['hips']]=1
    return W/W.sum(1,keepdims=True)
WEIGHTS=weights()
def group(*names):return np.isin(BG,names)
EXPR='expression/units/caucasian/'
if __name__=='__main__':
    V=human('male',muscle=.8,prop=1);J=joints(V)
    print(V[BF[group('body')]].reshape(-1,3).min(0),V[BF[group('body')]].reshape(-1,3).max(0))
    for b,j in zip(BN,J):print(b,j.round(2),end=' | ')
    s=(WEIGHTS>0).sum(1);print(np.bincount(s))
    for g in np.unique(BG):
        if 'joint' in g:continue
        f=BF[BG==g];t=BT[BFT[BG==g]].reshape(-1,2);v=V[f].reshape(-1,3);print(g,len(f),v.min(0).round(2),v.max(0).round(2),'uv',t.min(0).round(2),t.max(0).round(2))
