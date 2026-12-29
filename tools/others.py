from wear import *; from skin import paint; import sys,pickle,os
OUT='../web/assets/';who=sys.argv[1]
RV={'torso/torso-vshape-incr':.5,'torso/torso-muscle-pectoral-incr':.5,'head/head-square':.35,'eyes/eye-scale-incr':.2,'eyebrows/eyebrows-angle-up':.5,'eyebrows/eyebrows-trans-down':.55,'nose/nose-hump-incr':.45,'nose/nose-scale-vert-incr':.2,'chin/chin-bones-incr':.6,'chin/chin-prominent-incr':.5,'chin/chin-width-incr':.35,'cheek/cheek-bones-incr':.6,'mouth/mouth-scale-horiz-incr':.3,'neck/neck-scale-horiz-incr':.5,'mouth/mouth-angles-down':.15,'eyes/eye-corner2-up':.6}
CFG=dict(
 ravana=dict(h=dict(gender='male',age=38,muscle=.96,weight=.58,height=.86,prop=.9,race=(.2,.1,.7),detail=RV),scale=1.12,skin=dict(base='#4b3b3d',lip='#5f2f30',red='#7c3027',dark='#1c1113',sheen='#6a5a70',brow=1.6,browcol='#070505',stubble=.35,age=.35,vein=.35,scars=5,kohl=.8,browshape=(0,-1)),hair=(.035,.028,.028),seed=21),
 mendicant=dict(h=dict(gender='male',age=44,muscle=.62,weight=.5,height=.66,prop=.8,race=(.2,.1,.7),detail=RV),scale=1.,skin=dict(base='#8a5c41',lip='#7a433b',red='#95452f',dark='#3a2018',brow=1.45,browcol='#120c0a',stubble=.4,age=.5,vein=.6,browshape=(0,-.6)),hair=(.055,.04,.035),seed=22),
 maricha=dict(h=dict(gender='male',age=66,muscle=.62,weight=.30,height=.74,prop=.55,race=(.3,.1,.6),detail={'head/head-triangular':.4,'cheek/cheek-volume-decr':.7,'cheek/cheek-bones-incr':.8,'eyes/eye-push1-in':.4,'eyes/eye-scale-incr':.25,'nose/nose-hump-incr':.6,'nose/nose-scale-vert-incr':.3,'ears/ear-shape-pointed':.9,'ears/ear-scale-incr':.3,'eyebrows/eyebrows-trans-down':.3,'chin/chin-prominent-incr':.3,'stomach/stomach-tone-incr':.8}),scale=1.05,skin=dict(base='#66604f',lip='#5d463f',red='#7a5340',dark='#29251e',sheen='#8a927a',brow=1.7,browcol='#6f6a60',age=1.1,vein=1.2),hair=(.36,.33,.29),seed=23),
 surpa=dict(h=dict(gender='female',age=48,muscle=.62,weight=.52,height=.72,prop=.35,race=(.4,.1,.5),cup=.4,firm=.4,detail={'head/head-triangular':.3,'cheek/cheek-bones-incr':.8,'cheek/cheek-volume-decr':.5,'eyes/eye-scale-incr':.45,'eyes/eye-corner2-up':.8,'eyebrows/eyebrows-angle-up':.7,'mouth/mouth-scale-horiz-incr':.6,'chin/chin-prominent-incr':.5,'ears/ear-shape-pointed':.7,'nose/nose-scale-vert-decr':.5,'nose/nose-scale-depth-decr':.8}),scale=1.02,skin=dict(base='#6d4f40',lip='#6a2a28',red='#8a3527',dark='#2a1813',male=False,brow=1.5,browcol='#120a08',age=.6,kohl=.8,vein=.4),hair=(.24,.085,.04),seed=24),
 akampana=dict(h=dict(gender='male',age=40,muscle=.8,weight=.62,height=.7,prop=.5,race=(.35,.15,.5),detail={'head/head-round':.4,'nose/nose-scale-horiz-incr':.6,'chin/chin-width-incr':.5,'eyebrows/eyebrows-trans-down':.5,'ears/ear-shape-pointed':.8,'mouth/mouth-scale-horiz-incr':.4,'eyes/eye-scale-incr':.2}),scale=1.03,skin=dict(base='#5c5348',lip='#5a3a34',red='#7a4634',dark='#241f1a',brow=1.6,browcol='#0e0b09',stubble=.5,age=.5,vein=.8),hair=(.05,.036,.03),seed=25),
 vanara=dict(h=dict(gender='male',age=32,muscle=.9,weight=.55,height=.55,prop=.5,race=(.6,.1,.3),detail={'nose/nose-scale-horiz-incr':.9,'nose/nose-scale-depth-decr':.7,'mouth/mouth-scale-horiz-incr':.8,'mouth/mouth-trans-forward':1.,'eyebrows/eyebrows-trans-down':.6,'ears/ear-scale-incr':.6,'chin/chin-prominent-decr':.5}),scale=.98,skin=dict(base='#7d5230',lip='#6a3a2a',red='#94482a',dark='#2f1c10',brow=2.2,browcol='#4a2a12',stubble=.9,age=.3),hair=(.30,.16,.06),seed=26))
c=CFG[who];H=Human(scale=c['scale'],**c['h']);hd=Head(H);k_=H.scale;fem=c['h']['gender']=='female'
wy=H.J[BI['spine2'],1]-(.035 if fem else .07);kn=H.J[BI['shinL'],1];ay=H.J[BI['uarmL'],1]-.055
C=f'/tmp/{who}_cloth.pkl';hemy={'ravana':.05,'mendicant':.10,'maricha':kn-.02,'surpa':.05,'akampana':kn-.20,'vanara':kn+.06}[who]
if not os.path.exists(C) or 'cloth' in sys.argv:
    fl=(.27,.24) if hemy<.2 else (.25,.22)
    sk=skirt(H,wy,hemy,flare=(fl[0]*k_,fl[1]*k_),pleats=9,nu=180,nv=54 if hemy<.2 else 40,amp=.022,frames=28,off=.008,bend=.6)
    wv=wrap(H,wy-.012,ay) if fem else None
    pa=pallu(H,1,width={'mendicant':.42}.get(who,.24),tail={'ravana':.95,'mendicant':.62,'surpa':.7}.get(who,.5),gather=3 if who=='mendicant' else 4,amp=.012,off=.02,frames=22,bend=.6,th0=-.7,y0=wy+.02,cols=[(sk[0],sk[1])]+([(wv[0],quads2tris(wv[1]))] if fem else []))
    pickle.dump((sk,wv,pa),open(C,'wb'))
(V,F,uv),wv,(pV,pF,pU,pW,pS)=pickle.load(open(C,'rb'))
tors=lambda q:(np.abs(q[:,0])<H.J[BI['uarmL'],0]*1.0);parts=[]
parts.append(Part('lower','lower',V,F,leg_weights(H,V,F),np.c_[uv[:,0]*2.4,uv[:,1]*(wy-hemy)],sway=np.clip(1-(V[:,1]-hemy)/.45,0,1)**2*.4,double=True))
if fem:
    W=H.wnear(wv[0],8,tors);ab=[BI[b+S_] for b in('uarm','farm','ftw','hand','clav') for S_ in 'LR'];W[:,BI['chest']]+=W[:,ab].sum(1);W[:,ab]=0;parts.append(Part('bodice','lower',wv[0],wv[1],smoothW(wv[0],wv[1],W,6),wv[2]+[0,.3],double=True))
parts.append(Part('upper','upper',pV,pF,pW,np.c_[pU[:,0],pU[:,1]],sway=pS*.7,double=True))
def beltpts(n,off,dy=0):
    L=np.array([torso_surface(H,wy-.006,t)[0] for t in np.linspace(0,2*np.pi,n,endpoint=False)]);nr=nrmz((L-L.mean(0))*[1,0,1]);return L+nr*off+[0,dy,0]
G=[];Gem=[];Gh=[];Gemh=[]
def royal(level):
    for S_ in 'LR':
        A=['uarm'+S_,'farm'+S_,'ftw'+S_,'hand'+S_]
        G.extend(bangle(H,'ftw'+S_,'hand'+S_,.30,.004,.0045,A,4,.013,16));G.extend(bangle(H,'uarm'+S_,'farm'+S_,.42,.003,.006,A+['clav'+S_],3,.016,16))
        G.extend(bangle(H,'shin'+S_,'foot'+S_,.92,.005,.005,['shin'+S_,'foot'+S_],2,.012,16))
    G.extend(necklace(H,.05*k_,.085*k_,.005,.013))
    if level>1:
        for d,w,b,p in((.11,.095,.012,0),(.19,.10,.015,.026)):G.extend(necklace(H,d*k_,w*k_,.004,b,p))
        for d in(.075,):
            for it in necklace(H,d*k_,.09*k_,.003,.03)[1:]:Gem.append(it)
    for dy in(-.022,.0,.022):G.append(tube(beltpts(80,.014,dy),.0065,6,True))
    for i,q in enumerate(beltpts(36,.020)):(Gem if i%2 else G).append(blob(q,.0095,1,(1,1.2,.8)))
def crown(tiers=3,r0=1.05,h=.2):
    n=nrmz(np.array([0,1.,-.18]));u=np.array([1.,0,0]);v=np.cross(n,u);b=hd.c+n*.040*k_;ys=np.linspace(0,1,34);a=np.linspace(0,2*np.pi,48,endpoint=False)
    base=[]
    for q in a:
        d=nrmz(u*np.sin(q)-v*np.cos(q)*-1*1.0);P=hd.c+n*.045*k_;R=hd.R(d[None])[0];base.append(max(R*np.sqrt(max(1-(.045*k_/R)**2,.2)),.07)+.008)
    base=np.array(base);prof=np.interp(ys,[0,.06,.10,.30,.34,.38,.56,.60,.64,.80,.84,.95,1.],[1.04,1.10,1.0,.97,1.05,.90,.80,.88,.72,.55,.62,.20,.02])
    P=np.array([b+n*(y*h*k_)+(u*np.sin(q)+v*-np.cos(q)*-1)*base[i]*pr for y,pr in zip(ys,prof) for i,q in enumerate(a)]);f=grid(48,34,True);Gh.append((P,f,np.stack([np.tile(a,34),np.repeat(ys,48)],1)))
    for y,pr,m,s in((.03,1.12,24,.0075),(.34,1.06,20,.007),(.60,.89,16,.006)):
        for j in range(m):
            q=j/m*2*np.pi;rr=np.interp(q,np.r_[a,2*np.pi],np.r_[base,base[0]])*pr;(Gemh if j%2 else Gh).append(blob(b+n*(y*h*k_)+(u*np.sin(q)+v*np.cos(q))*rr,s*k_,1))
    # front plume plate
    for s_,y in((.020,.17),(.014,.45)):
        q=0;rr=base[0]*np.interp(y,ys,prof);Gemh.append(blob(b+n*(y*h*k_)+v*rr,s_*k_,2,(1,1.3,.6)));Gh.append(tube(b+n*(y*h*k_)+v*(rr+.004)+np.c_[np.cos(a)*s_*1.25*k_,np.sin(a)*s_*1.6*k_,0*a],.0035,5,True))
    Gh.append(blob(b+n*(h*1.0*k_),.012*k_,2));Gemh.append(blob(b+n*(h*1.09*k_),.008*k_,1))
bun=hd.c+nrmz(np.array([0,1.,-.42]))*(hd.R(np.array([[0,1.,-.42]]))[0]+.012);hc=np.array(c['hair'])
if who=='ravana':
    royal(2);crown(h=.21)
    for s_ in(1,-1):Gh+=earring(H,s_,.021)
    parts+=[finehair(H,hd,hd.c+np.array([0,-.06,-.115])*k_,700,21,hc,.0022,.05),beard(H,hd,260,.035,3,hc,.0022,True,.3,1.2)]
    # shoulder-length hair behind the neck
    L=matted(H,hd,bun,n=20,seed=5,col=hc,loose=42,looselen=.26,r0=.007);parts.append(L[1])
    # breastplate for the battle
    ys=np.linspace(wy+.03,ay+.035,26);Rr=[]
    for y in ys:t_,r_,cz=section(H,y,n=96);Rr.append(np.stack([np.sin(t_)*(r_+.016),0*t_+y,np.cos(t_)*(r_+.016)+cz],1))
    P=np.concatenate(Rr);th=np.tile(t_,26);yy=np.repeat(np.linspace(0,1,26),96);P[:,1]-=np.where(yy>.6,(yy-.6)*.20*np.exp(-((np.abs((th+np.pi)%(2*np.pi)-np.pi)-1.57)/.5)**2),0)
    W=H.wnear(P,10,tors);ar=[BI[b+S_] for b in('uarm','clav') for S_ in 'LR'];W[:,BI['chest']]+=W[:,ar].sum(1);W[:,ar]=0
    armor=Part('armor','armor',P,grid(96,26,True),W,np.stack([th*.16,yy*.45],1),double=True)
elif who=='mendicant':
    parts+=matted(H,hd,bun,n=200,seed=9,col=hc,loose=0,bunr=.024,coils=1,r0=.0042);parts+=[finehair(H,hd,bun,400,3,hc),beard(H,hd,210,.05,3,hc,.0022,True,.3,1.4)]
elif who=='maricha':
    parts+=matted(H,hd,bun,n=170,seed=23,col=hc,loose=30,looselen=.42,bunr=.042,coils=3,r0=.0075);parts+=[finehair(H,hd,bun,300,3,hc),beard(H,hd,420,.17,3,hc,.0024,True,1.,1.8)]
elif who=='surpa':
    royal(1);L=matted(H,hd,hd.c+np.array([0,-.03,-.12])*k_,n=190,seed=24,col=hc,loose=90,looselen=.42,r0=.0065,coils=1,bunr=.02);parts+=L+[finehair(H,hd,hd.c+np.array([0,-.03,-.12])*k_,400,3,hc)]
    for s_ in(1,-1):Gh+=earring(H,s_,.024)
elif who=='akampana':
    royal(1);parts+=[finehair(H,hd,hd.c+np.array([0,-.06,-.115])*k_,600,21,hc,.0022,.05),beard(H,hd,260,.05,3,hc,.0024)];L=matted(H,hd,bun,n=20,seed=5,col=hc,loose=30,looselen=.2,r0=.007);parts.append(L[1]);crown(h=.10)
    for s_ in(1,-1):Gh+=earring(H,s_,.018)
if who=='vanara':
    parts+=[finehair(H,hd,hd.c+np.array([0,-.06,-.115])*k_,260,21,hc,.0046,.09),beard(H,hd,200,.05,3,hc,.0045)]
    t=np.linspace(0,1,46);hp=H.J[0];P=hp+np.c_[np.sin(t*5)*.10*t,-.02+.10*np.sin(t*2.2)-t*.55+np.clip(t-.6,0,1)**1.3*1.6,-.09-.62*np.sin(t*2.4)];tl=tube(P,.026*(1-.45*t)+.004*np.sin(t*90)**2,9);p=Part('tail','plain',tl[0],tl[1],np.eye(len(BN))[[0]*len(tl[0])],col=np.array(hc)*1.15);parts.append(p)
if who in('mendicant','maricha'):
    L=beltpts(90,.016);th=np.linspace(0,2*np.pi,90,endpoint=False);parts.append(ornament(H,[tube(L+UP*(.012*(q-1))+np.c_[0*th,.006*np.sin(th*8+q*2),0*th],.010,7,True) for q in range(3)],'sash','upper' if who=='mendicant' else 'lower',tors))
    pr=necklace(H,.13,.085,.002,.013);parts.append(ornament(H,pr,'beads','plain',tors,col=np.array([.30,.13,.06])))
if G:parts.append(ornament(H,G,'gold'));
if Gem:parts.append(ornament(H,Gem,'gems','gem'))
if Gh:parts.append(ornament(H,Gh,'crown',rigid='head'))
if Gemh:parts.append(ornament(H,Gemh,'crowngem','gem',rigid='head'))
parts.append(brows(H,hd,120 if not fem else 90,.0062,col=np.array(hc)*1.0,r0=.0008,shape=c['skin'].get('browshape',(0,0))))
top_=wy-.05;full=H.body()
if fem:hf=lambda q:(q[:,1]<ay-.022)&(q[:,1]>hemy+.08)&(np.abs(q[:,0])<np.where(q[:,1]>wy,H.J[BI['uarmL'],0]*.80,.32*k_))&~(np.abs(q[:,0])>.27*k_)
else:hf=lambda q:(q[:,1]<top_)&(q[:,1]>hemy+.10)&(np.abs(q[:,0])<.31*k_)&~(np.abs(q[:,0])>.29*k_)
b=cut(H.body(),H,hf);lash=[H.helper(['helper-%s-eyelashes-%d'%(s,k)],'lash') for s in 'lr' for k in(1,2)];teeth=H.helper(['helper-upper-teeth','helper-lower-teeth'],'teeth')
parts=[b,*H.eyes(),*lash,teeth]+parts;bake_ao(parts,rays=24)
if who=='ravana':
    x=cut(H.body('xhead'),H,lambda q:np.zeros(len(q),bool));hw=x.W[:,[BI['head'],BI['jaw'],BI['neck'],BI['eyeL'],BI['eyeR']]].sum(1);keep=(hw[x.F]>.75).all(1);x.sub(keep);x.ao=np.minimum(1,.35+.65*sst(H.J[BI['neck'],1]-.01,H.J[BI['neck'],1]+.10,x.V[:,1]));x.morphs={}
    for S_ in 'LR':
        y=H.body('xarm'+S_);aw=y.W[:,[BI[b_+S_] for b_ in('uarm','farm','ftw','hand')]+[BI[f'f{f}{k}{S_}'] for f in range(1,6) for k in(1,2,3)]].sum(1);y.sub((aw[y.F]>.45).all(1));y.morphs={};y.ao[:]=.9;parts.append(y)
    armor.ao[:]=.9;parts+=[x,armor]
if 'nopaint' not in sys.argv:paint(H,b,OUT+who,size=1536 if who in('ravana','mendicant','maricha') else 1024,scalp=hc*.8,**c['skin'])
export(OUT+who+'.bin',parts,H.J)
