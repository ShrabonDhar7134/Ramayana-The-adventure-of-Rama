from wear import *; from skin import paint; import sys,pickle,os
OUT='../web/assets/';who=sys.argv[1]
CFG=dict(
 rama=dict(h=dict(gender='male',age=26,muscle=.80,weight=.46,height=.66,prop=1,race=(.12,.12,.76),detail={'torso/torso-vshape-incr':.45,'torso/torso-muscle-pectoral-incr':.3,'stomach/stomach-tone-incr':.7,'torso/torso-scale-horiz-incr':.15,'head/head-oval':.55,'eyes/eye-scale-incr':.26,'eyes/eye-corner2-up':.2,'mouth/mouth-lowerlip-volume-incr':.25,'mouth/mouth-cupidsbow-incr':.4,'nose/nose-hump-decr':.3,'nose/nose-scale-horiz-decr':.2,'nose/nose-point-width-decr':.25,'chin/chin-jaw-drop-decr':.1,'chin/chin-prominent-incr':.25,'cheek/cheek-bones-incr':.35,'mouth/mouth-angles-up':.2,'neck/neck-scale-horiz-incr':.2}),
   skin=dict(base='#41414f',lip='#74414b',red='#7c4048',dark='#1f2136',sheen='#4a6ea6',brow=1.05,browcol='#0b0a0e',stubble=.12),hair=(.055,.042,.038),seed=3,lower=.30,hide=1),
 lakshmana=dict(h=dict(gender='male',age=24,muscle=.74,weight=.42,height=.61,prop=1,race=(.05,.2,.75),detail={'torso/torso-vshape-incr':.35,'stomach/stomach-tone-incr':.7,'torso/torso-muscle-pectoral-incr':.15,'head/head-rectangular':.4,'head/head-fat-decr':.3,'eyes/eye-scale-incr':.15,'chin/chin-width-incr':.25,'chin/chin-prominent-incr':.3,'chin/chin-bones-incr':.3,'nose/nose-hump-incr':.15,'nose/nose-scale-horiz-decr':.2,'cheek/cheek-bones-incr':.45,'eyebrows/eyebrows-trans-down':.35,'neck/neck-scale-horiz-incr':.15}),
   skin=dict(base='#b27d4c',lip='#955048',red='#a84d33',dark='#553020',brow=1.15,browcol='#17100c',stubble=.22),hair=(.075,.050,.036),seed=8,lower=.27,hide=-1))
c=CFG[who];H=Human(**c['h']);hd=Head(H);wy=H.J[BI['spine2'],1]-.075;kn=H.J[BI['shinL'],1]
C=f'/tmp/{who}_cloth.pkl'
if not os.path.exists(C) or 'cloth' in sys.argv:
    sk=skirt(H,wy,kn-.13,flare=(.235,.205),pleats=7,nu=180,nv=44,amp=.020,frames=30,off=.008,bend=1.2)
    pa=pallu(H,1,width=.25,tail=.55,gather=2.2,amp=.013,off=.018,frames=22,bend=4.,th0=-.75,y0=wy+.02,cols=[(sk[0],sk[1])])
    pickle.dump((sk,pa),open(C,'wb'))
(V,F,uv),(pV,pF,pU,pW,pS)=pickle.load(open(C,'rb'))
uv=np.c_[uv[:,0]*2.2,uv[:,1]*(wy-kn+.13)];hem=kn-.13
parts=[Part('lower','lower',V,F,leg_weights(H,V,F),uv,sway=np.clip(1-(V[:,1]-hem)/.4,0,1)**2*.4,double=True)]
if c['hide']<0:  # mirror the shoulder cloth to the other side
    pV=pV*[-1,1,1];pF=quads2tris(pF)[:,::-1];P=pW.copy()
    for a in('clav','uarm','thigh','shin'):P[:,[BI[a+'L'],BI[a+'R']]]=pW[:,[BI[a+'R'],BI[a+'L']]]
    pW=P
parts.append(Part('ajina','hide',pV,pF,pW,np.c_[pU[:,0],pU[:,1]],sway=pS*.6,double=True))
tors=lambda q:(np.abs(q[:,0])<H.J[BI['uarmL'],0]*1.0)
# waist sash: twisted cloth with two hanging ends
th=np.linspace(0,2*np.pi,90,endpoint=False);L=np.array([torso_surface(H,wy-.012,t)[0] for t in th]);nr=nrmz((L-L.mean(0))*[1,0,1]);it=[]
for k in range(3):it.append(tube(L+nr*(.019+.007*np.cos(th*7+k*2.1))[:,None]+UP*((k-1)*.014+.008*np.sin(th*7+k*2.1))[:,None],.0115,7,True))
kn_=torso_surface(H,wy-.012,.38)[0]+[.008,0,.034];it.append(blob(kn_,.024,2,(1,.8,.7)))
S_=ornament(H,it,'sash','sash',tors);parts.append(S_)
def strip(o,L_,w,dx):
    n,m=22,7;t=np.linspace(0,1,n);u=np.linspace(-.5,.5,m);V=np.zeros((n,m,3));V[...,0]=o[0]+dx*t[:,None]+u*w*(.35+.65*sst(0,.4,t))[:,None];V[...,1]=o[1]-L_*t[:,None];V[...,2]=o[2]+.012+.02*np.sin(t*2)[:,None]+.007*np.sin(u*14+t[:,None]*3);return V.reshape(-1,3),grid(m,n),np.stack([np.repeat(t*L_,m),np.tile((u+.5)*w,n)],1),np.repeat(t,m)
for L_,w,dx in((.40,.085,.02),(.31,.075,-.045)):
    v,f,u_,t=strip(kn_,L_,w,dx);W=leg_weights(H,v,f,4);parts.append(Part('sashend','sash',v,f,W,u_[:, ::-1],sway=t**1.3*.8,double=True))
# leather arm guards and finger guards
def guard(sd):
    a,b=H.J[BI['ftw'+sd]],H.J[BI['hand'+sd]];e=H.J[BI['farm'+sd]];bn=['farm'+sd,'ftw'+sd,'hand'+sd];R=[]
    for t in np.linspace(.35,1.0,6):R.append(loop(H,lerp(e,a,t),a-e,.0045,bn,36))
    for t in np.linspace(.15,.80,6):R.append(loop(H,lerp(a,b,t),b-a,.0045,bn,36))
    V=np.concatenate(R);return V,grid(36,12,True),np.stack([np.tile(np.arange(36)/36,12),np.repeat(np.arange(12)/12.,36)],1),R
gl=[];gg=[]
for sd in 'LR':
    v,f,u,R=guard(sd);gl.append((v,f,u))
    for r_ in(R[0],R[5],R[-1]):gg.append(tube(r_,.0035,6,True))
parts+=[ornament(H,gl,'guards','leather',col=[1,1,1]),ornament(H,gg,'guardtrim','leather',col=[.45,.35,.3])]
# two quivers across the back, with strap
bk=H.J[BI['chest']]+np.array([0,.0,0]);zb=torso_surface(H,H.J[BI['chest'],1]+.03,np.pi)[0][2]-.075;Q=[];Qg=[];Ar=[];Fe=[]
for q,s_ in enumerate((1,-1)):
    top=np.array([s_*.115,H.J[BI['neck'],1]+.045,zb]);bot=np.array([s_*.055,H.J[BI['spine'],1]+.07,zb+.018]);t=np.linspace(0,1,14)
    P=lerp(bot,top,t[:,None]);rad=.040+.013*t+.002*np.sin(t*40);Q.append(tube(P,rad,18));Qg+=[tube(lerp(bot,top,z)+0*0+np.c_[np.cos(a_:=np.linspace(0,2*np.pi,24,endpoint=False))*(.041+.013*z),0*a_,np.sin(a_)*(.041+.013*z)],.0042,6,True) for z in(.03,.5,.97)]
    r=rng(q);ax=nrmz(top-bot)
    for k in range(11):
        o=top+np.array([r.normal()*.017,0,r.normal()*.017])-ax*.08;e=o+ax*(.20+.03*r.random());Ar.append(tube(np.array([o,e]),.0032,5))
        for a in(0,2.09,4.18):
            d=np.array([np.cos(a+k),0,np.sin(a+k)]);v=np.array([e-ax*.012,e-ax*.085,e-ax*.095+d*.013,e-ax*.022+d*.015]);Fe.append((v,np.array([[0,1,2,3]]),np.array([[0,0],[1,0],[1,1],[0,1.]])))
def rig(items,n,m,col):
    p=ornament(H,items,n,m,rigid='chest',col=np.array(col));p.double=True;return p
parts+=[rig(Q,'quiver','leather',[.85,.7,.6]),rig(Qg,'quivergold','gold',[1,1,1]),rig(Ar,'shafts','plain',[.62,.45,.25]),rig(Fe,'fletch','plain',[.86,.82,.74])]
a=np.linspace(0,1,40);P=[]
for t in np.linspace(0,1,24):P.append(torso_surface(H,lerp(H.J[BI['uarmL'],1]-.03,wy+.05,t),lerp(-.72,.95,t))[0])
P=np.array(P);n_=nrmz((P-P.mean(0))*[1,0,1]);b_=nrmz(np.cross(np.gradient(P,axis=0),n_));sv=np.concatenate([P+n_*.012-b_*.014,P+n_*.012+b_*.014]);
# hair
bun=hd.c+nrmz(np.array([0,1.,-.42]))*(hd.R(np.array([[0,1.,-.42]]))[0]+.012)
parts+=matted(H,hd,bun,n=270,seed=c['seed'],col=c['hair'],loose=18,looselen=.24)
parts+=[finehair(H,hd,bun,col=np.array(c['hair'])*.9),brows(H,hd,95,.0046,col=(.045,.035,.035) if who=='rama' else (.07,.045,.035),r0=.0006)]
full=H.body();top_=wy-.05
b=cut(H.body(),H,lambda q:(q[:,1]<top_)&(q[:,1]>hem+.10)&(np.abs(q[:,0])<.30)&~((np.abs(q[:,0])>.27)))
lash=[H.helper(['helper-%s-eyelashes-%d'%(s,k)],'lash') for s in 'lr' for k in(1,2)];teeth=H.helper(['helper-upper-teeth','helper-lower-teeth'],'teeth')
parts=[b,*H.eyes(),*lash,teeth]+parts;bake_ao(parts,rays=32)
if 'nopaint' not in sys.argv:paint(H,b,OUT+who,size=1536,male=True,vein=.5,scalp=np.array(c['hair'])*.9,**c['skin'])
export(OUT+who+'.bin',parts,H.J)
