from wear import *; from skin import paint; import sys,pickle,os
OUT='../web/assets/'
H=Human(gender='female',age=25,muscle=.42,weight=.44,height=.6,prop=.9,race=(.1,.12,.78),cup=.45,firm=.8,detail={
 'head/head-oval':.6,'eyes/eye-scale-incr':.42,'eyes/eye-height2-incr':.25,'eyes/eye-corner2-up':.35,'mouth/mouth-lowerlip-volume-incr':.35,'mouth/mouth-upperlip-volume-incr':.25,'mouth/mouth-cupidsbow-incr':.4,
 'nose/nose-scale-horiz-decr':.35,'nose/nose-point-width-decr':.4,'nose/nose-flaring-decr':.3,'chin/chin-width-decr':.4,'chin/chin-prominent-incr':.15,'cheek/cheek-bones-incr':.3,'neck/neck-scale-horiz-decr':.25,'head/head-fat-decr':.15,'mouth/mouth-angles-up':.25,'forehead/forehead-scale-vert-decr':.2})
hd=Head(H);wy=H.J[BI['spine2'],1]-.035;ay=H.J[BI['uarmL'],1]-.055
C='/tmp/sita_cloth.pkl'
if not os.path.exists(C) or 'cloth' in sys.argv:
    V,F,uv=skirt(H,wy,.022,nu=190,nv=60,frames=36);uv=np.c_[uv[:,0]*2.6,uv[:,1]*(wy)]
    wv,wf,wu=wrap(H,wy-.012,ay)
    pv=pallu(H,1,width=.27,tail=.78,gather=5,amp=.011,cols=[(V,F),(wv,quads2tris(wf))])
    pickle.dump((V,F,uv,wv,wf,wu,pv),open(C,'wb'))
V,F,uv,wv,wf,wu,(pV,pF,pU,pW,pS)=pickle.load(open(C,'rb'))
Ws=leg_weights(H,V,F);sw=np.clip((.5-V[:,1])/.5,0,1)**2*.35
SARI=[.80,.47,.10];parts=[]
parts.append(Part('skirt','sari',V,F,Ws,uv,col=[1,1,1],sway=sw,double=True))
tors=lambda q:(np.abs(q[:,0])<H.J[BI['uarmL'],0]*.93)
W=H.wnear(wv,8,tors);ab=[BI[b+S_] for b in('uarm','farm','ftw','hand','clav') for S_ in 'LR'];W[:,BI['chest']]+=W[:,ab].sum(1);W[:,ab]=0;W=smoothW(wv,wf,W,6)
parts.append(Part('bodice','sari',wv,wf,W,wu+[0,.3],double=True))
parts.append(Part('pallu','sari2',pV,pF,pW,np.c_[pU[:,1]*0+pU[:,0],pU[:,1]][:, ::1],sway=pS*.8,double=True))
arm=['uarmL','farmL','ftwL'];armR=['uarmR','farmR','ftwR'];it=[]
for S_ in 'LR':
    A=['uarm'+S_,'farm'+S_,'ftw'+S_,'hand'+S_]
    it+=bangle(H,'ftw'+S_,'hand'+S_,.42,.003,.0021,A,5,.0062);it+=bangle(H,'uarm'+S_,'farm'+S_,.40,.002,.0032,A+['clav'+S_],2,.009,14)
    it+=bangle(H,'shin'+S_,'foot'+S_,.93,.004,.0032,['shin'+S_,'foot'+S_],1,0,18)
ar=ornament(H,it);n1=ornament(H,necklace(H,.055,.075,.0022,.0085,.0)+necklace(H,.135,.088,.0024,.0,.014),'neck',mask=tors)
hdL=[]
for s_ in(1,-1):hdL+=earring(H,s_,.0115)
part=hd.c+nrmz(np.array([0,.55,1.]))*0;
# hair ornament resting on the parting
fz=hd.e+np.array([0,.063,.012])
eo=ornament(H,hdL,'ears',rigid='head')
belt=[];L=np.array([torso_surface(H,wy-.004,t)[0] for t in np.linspace(0,2*np.pi,72,endpoint=False)]);nr=nrmz((L-L.mean(0))*[1,0,1])
belt+=[tube(L+nr*.012+[0,dy,0],.003,6,True) for dy in(-.009,.009)]+[blob(q,.0052,1,(1,1.2,.7)) for q in (L+nr*.013)[::2]]
be=ornament(H,belt,'belt',mask=tors);parts+=[ar,n1,eo,be]
# hair: centre parting, combed back to a nape knot, long braid
r=rng(4);nape=hd.c+np.array([0,-.045,-.100])*H.scale;it=[]
for p in hd.roots(520,1,.0015):
    q=r.random(3);s_=1 if p[0]>=0 else -1;f=np.clip((p[2]-hd.c[2])/.09,0,1)
    via=np.array([s_*(.95),.25+.35*(p[1]-hd.c[1])/.1,-.15]) if p[1]>hd.c[1]-.02 else None
    P=swept(hd,p,nape,via if f>.02 or abs(p[0])<.05 else None,n=18,lift=.006+.006*q[0]*np.clip((p[1]-hd.c[1])/.08,0,1),end=.18);t=np.linspace(0,1,18)
    it.append(tube(P,.0042*(.75+.5*q[1])*(.18+.82*np.sin(np.clip(t*3.2,0,1)*np.pi/2)),5,flat=.5))
hair=hairpart(H,it,col=(.052,.036,.032),rnd=.3)
# braid down the back
bl=.74;n=150;t=np.linspace(0,1,n);y=nape[1]-.012-t*bl;zb=[]
for q in y:
    if q>H.J[BI['neck'],1]:zb.append(nape[2]-.012)
    else:
        qq=max(q,H.J[BI['thighL'],1]-.02);zb.append(torso_surface(H,min(qq,H.J[BI['neck'],1]-.01),np.pi)[0][2]-.030)
from scipy.ndimage import gaussian_filter1d as g
zb=g(np.array(zb),9,mode='nearest');zb=np.minimum(zb,nape[2]-.004);cen=np.c_[0*t,y,zb];R=.0165*(1-.45*t);w=t*bl/.030;it=[]
for k in range(3):
    a=w*np.pi+k*2*np.pi/3;P=cen+np.c_[np.sin(a)*R*1.05,0*t,np.sin(2*a)*R*.55];it.append(tube(P,R*.78,8,flat=.9,up=[0,0,1]))
bb=np.array([0,y[-1],zb[-1]])
for k in range(26):
    q=r.random(3)-.5;tt=np.linspace(0,1,7);it.append(tube(bb+np.c_[q[0]*.03*np.sin(tt*2.6),-tt*.10*(.8+.4*r.random()),q[1]*.024*np.sin(tt*2.6)],.0026*(1-.8*tt),4))
for k in range(5):
    a=np.linspace(0,2*np.pi,24);it.append(tube(nape+np.c_[np.cos(a)*(.030-.003*k),np.sin(a)*(.026-.003*k)-.002*k,np.sin(a*2)*.004-.004*k],.0095,7))
it.append(blob(nape,.024,2))
bv=merge(it)[0];tt=np.clip((nape[1]-bv[:,1])/bl,0,1);Wb=H.wnear(np.c_[bv[:,0]*.3,bv[:,1],np.minimum(bv[:,2]+.03,0)],8,tors);hw=np.zeros_like(Wb);hw[:,BI['head']]=1;k=sst(.04,.22,tt)[:,None];Wb=hw*(1-k)+Wb*k
br=hairpart(H,it,'braid',(.052,.036,.032),.12,W=Wb,sway=tt*.5)
ties=[tube(cen[i]+np.c_[np.cos(np.linspace(0,2*np.pi,20,endpoint=False))*R[i]*1.8,0*np.zeros(20),np.sin(np.linspace(0,2*np.pi,20,endpoint=False))*R[i]*1.35],.0028,6,True) for i in(int(n*.93),int(n*.95),4,8)]
tp=ornament(H,ties,'braidgold',mask=tors);k=sst(.04,.22,np.clip((nape[1]-tp.V[:,1])/bl,0,1))[:,None];hw=np.zeros_like(tp.W);hw[:,BI['head']]=1;tp.W=hw*(1-k)+tp.W*k;parts.append(tp)
parts+=[hair,br,finehair(H,hd,nape,520,col=(.05,.034,.03),via=lambda p:np.array([(1 if p[0]>=0 else -1)*.95,.25+.35*(p[1]-hd.c[1])/.1,-.15]) if p[1]>hd.c[1]-.02 else None),brows(H,hd,80,.0030,r0=.0005)]
def hide(q):return (q[:,1]<ay-.022)&(q[:,1]>.10)&(np.abs(q[:,0])<np.where(q[:,1]>wy,H.J[BI['uarmL'],0]*.80,.30))&~(np.abs(q[:,0])>.255)
full=H.body();b=cut(H.body(),H,hide)
lash=[H.helper(['helper-%s-eyelashes-%d'%(s,k)],'lash') for s in 'lr' for k in(1,2)];teeth=H.helper(['helper-upper-teeth','helper-lower-teeth'],'teeth')
parts=[b,*H.eyes(),*lash,teeth]+parts;bake_ao(parts,rays=32)
if 'nopaint' not in sys.argv:
    full.ao=np.ones(len(full.V));m={v:i for i,v in enumerate(map(tuple,np.round(b.uv,6)))}
    paint(H,b,OUT+'sita',base='#bd8257',lip='#9c4646',red='#b8503a',dark='#5e3324',male=False,kohl=.75,brow=.9,browcol='#1c110d',size=1536,scalp=(.05,.034,.03))
export(OUT+'sita.bin',parts,H.J)
