from dress import *; from skin import paint,split_face,picture; import sys,pickle,os
OUT='../web/assets/'
h=pickle.load(open('face/sita.fit','rb'))[0];h.update(height=.76);D_=h['detail']
for k in list(D_):
    if 'cheek-volume' in k or 'cheek-bones' in k or 'chin-cleft' in k or 'nose-trans-forward' in k or 'nose-scale-depth' in k or 'jaw-drop' in k or 'dimples' in k:D_[k]*=.15
D_.update({'head/head-oval':.45,'head/head-round':.15,'chin/chin-width-decr':.62,'chin/chin-bones-decr':.45,'eyes/l-eye-scale-incr':.42,'eyes/r-eye-scale-incr':.42,'mouth/mouth-lowerlip-volume-incr':.45,'mouth/mouth-upperlip-volume-incr':.35,'nose/nose-scale-horiz-decr':.55,'nose/nose-volume-decr':.45,'nose/nose-point-up':.25,'neck/neck-scale-horiz-decr':.3,'cheek/l-cheek-volume-incr':.18,'cheek/r-cheek-volume-incr':.18});H=Human(**h)
hd=Head(H);wy=H.J[BI['spine2'],1]-.045;ay=H.J[BI['uarmL'],1]-.055;an=H.J[BI['footL'],1];kx=np.array
pic=picture('sita',flat=.8,lift=1.16);pic=(np.clip(pic[0]*[1.,1.05,1.07],0,1),pic[1],pic[2]*np.array([1.,1.05,1.07]));base='#%02x%02x%02x'%tuple(int(x*255) for x in pic[2].clip(0,1))
C='/tmp/sita_cloth.pkl'
if not os.path.exists(C) or 'cloth' in sys.argv:
    V,F,uv=skirt(H,wy,.035,flare=(.30,.27),nu=150,nv=46,frames=34);uv=np.c_[uv[:,0]*2.6,uv[:,1]*(wy)]
    wv,wf,wu=wrap(H,wy-.012,ay,nu=110,nv=26)
    pv=pallu(H,1,width=.27,tail=.78,n=70,m=26,gather=5,amp=.011,cols=[(V,F),(wv,quads2tris(wf))])
    pickle.dump((V,F,uv,wv,wf,wu,pv),open(C,'wb'))
V,F,uv,wv,wf,wu,(pV,pF,pU,pW,pS)=pickle.load(open(C,'rb'));parts=[]
def legw(V,F,it=12):
    W=leg_weights(H,V,F,it);k=.30   # one uncut cloth: each side shares some of the other leg's movement
    for a in('thigh','shin'):l,r_=W[:,BI[a+'L']].copy(),W[:,BI[a+'R']].copy();W[:,BI[a+'L']]=l*(1-k)+r_*k;W[:,BI[a+'R']]=r_*(1-k)+l*k
    return W
Ws=legw(V,F);sw=np.clip((.5-V[:,1])/.5,0,1)**2*.35;parts.append(Part('skirt','sari',V,F,Ws,uv,sway=sw,double=True))
# the free edge of the sari: a gold border that crosses the skirt from the left hip down to the hem
cz=section(H,wy)[2];g=V.reshape(46,150,3);n=40;t=np.linspace(0,1,n);th0=np.interp(t,[0,.35,1],[.80,.25,-.95]);S0=[]
for q in(-.5,-.17,.17,.5):
    i=np.clip(t*45,0,45);a=((th0+q*.34*(.8+.5*t))%(2*np.pi))/(2*np.pi)*150;i0=np.minimum(i.astype(int),44);fi=(i-i0)[:,None];a0=a.astype(int)%150;a1=(a0+1)%150;fa=(a-a.astype(int))[:,None]
    p=(g[i0,a0]*(1-fa)+g[i0,a1]*fa)*(1-fi)+(g[i0+1,a0]*(1-fa)+g[i0+1,a1]*fa)*fi;S0.append(g1(p,1.2,axis=0)+nrmz((p-[0,0,cz])*[1,0,1])*.011)
bV=np.stack(S0,1).reshape(-1,3);bF=grid(4,n)[:,::-1];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S0[1],axis=0),axis=1))]
parts.append(Part('skirtborder','zari',bV,bF,legw(bV,bF,2),np.stack([np.repeat(L,4),np.tile([0,.33,.67,1.],n)],1),sway=np.clip((.5-bV[:,1])/.5,0,1)**2*.35,double=True))
tors=lambda q:(np.abs(q[:,0])<H.J[BI['uarmL'],0]*.93)
W=H.wnear(wv,8,tors);ab=[BI[b+S_] for b in('uarm','farm','ftw','hand','clav') for S_ in 'LR'];W[:,BI['chest']]+=W[:,ab].sum(1);W[:,ab]=0;W=smoothW(wv,wf,W,6)
parts.append(Part('bodice','sari',wv,wf,W,wu+[0,.3],double=True))
parts.append(Part('pallu','sari2',pV,pF,pW,np.c_[pU[:,0],pU[:,1]],sway=pS*.8,double=True))
parts+=waistsash(H,wy-.01,side=1,ends=((.30,.075,.012,.012),(.24,.065,-.030,.008)),knot=.72)
for p in parts:
    if p.name=='sashend':p.V=p.V*1.
# short-sleeved blouse, taken from the body itself
T=lambda sd:(H.J[BI['uarm'+sd]],H.J[BI['farm'+sd]]);w=WEIGHTS[:,[BI[b] for b in('spine2','chest','clavL','clavR','uarmL','uarmR','neck')]].sum(1)
tt=np.full(len(H.V),-1.)
for sd in 'LR':
    a,b=T(sd);q=((H.V-a)@(b-a))/((b-a)@(b-a));k=(H.V[:,0]*(1 if sd=='L' else -1)>abs(a[0])*.95);tt[k]=q[k]
ny=H.J[BI['neck'],1];neckline=ny-.005-np.where(H.V[:,2]>0,.075,.055)*np.exp(-(H.V[:,0]/.085)**4)
ok=(w>.5)&(tt<.50)&(H.V[:,1]>wy+.06)&(H.V[:,1]<neckline);Fb=H.Fb[ok[H.Fb].all(1)];u,i=np.unique(Fb,return_inverse=True);Fq=i.reshape(-1,4);bv=H.V[u]+H.N[u]*.0075;Bd=boundary(Fq);bv=smoothedge(bv,Bd,14);bv=relax(bv,Fq,3,.4)
f_=noise(bv*np.array([1,1,1]),60,3)-.5;bv=pushout(H,bv,.0045)+H.N[u]*(.003*f_)[:,None];parts.append(Part('blouse','blouse',bv,Fq,WEIGHTS[u],np.stack([bv[:,0]+bv[:,2],bv[:,1]],1),double=True))
Z=[]
for sd in 'LR':
    a,b=T(sd);R=[loop(H,lerp(a,b,q),b-a,.0105,['uarm'+sd,'clav'+sd,'farm'+sd],40) for q in(.36,.42,.48,.52)];Vv=np.concatenate(R);s=np.arange(40)/40*.30;Z.append((Vv,grid(40,4,True),np.stack([np.tile(s,4),np.repeat([0,.33,.67,1.],40)],1)))
z=ornament(H,Z,'sleeveborder','zari');z.double=True;parts.append(z)
# jewellery: worn lightly in the forest
GB=kx([.42,.20,.055]);A=[];G=[]
for sd in 'LR':
    a,b,q=H.J[BI['farm'+sd]],H.J[BI['hand'+sd]],H.J[BI['ftw'+sd]];bn=['farm'+sd,'ftw'+sd,'hand'+sd]
    A+=rud(beadrow(loop(H,lerp(q,b,.74),b-q,.0055,bn,40),.0115),.0115,5);G+=rud(beadrow(loop(H,lerp(q,b,.58),b-q,.006,bn,40),.0105),.0105,6);G.append(tube(loop(H,lerp(q,b,.48),b-q,.005,bn,40),.0018,6,True));G.append(tube(loop(H,lerp(q,b,.44),b-q,.005,bn,40),.0018,6,True))
parts+=[ornament(H,A,'jewelbeads','rudra',col=RUD*1.5),ornament(H,G,'jewelgold','gold')]
parts+=[ornament(H,rud(beadrow(hang(H,.085,.070,.012),.0095),.0095,1),'jewelneck','rudra',tors,col=GB),ornament(H,rud(beadrow(hang(H,.27,.082,.030),.0125),.0125,2),'jewelmala','rudra',tors,col=RUD*1.6)]
an_=[]
for sd in 'LR':an_+=bangle(H,'shin'+sd,'foot'+sd,.93,.004,.0028,['shin'+sd,'foot'+sd],1,0,18)
parts.append(ornament(H,an_,'jewelfoot','gold'))
e=ears(H,'jhumka')[0];e.name='jewelears';parts.append(e)
nv_=np.linalg.norm(target('nose/nose-flaring-incr'),axis=1);k=np.nonzero((nv_>.6*nv_.max())&(H.V[:,0]<0))[0];k=k[(H.V[k,0]).argmin()];c=H.V[k]+H.N[k]*.0005;a=np.arange(20)/20*2*np.pi;ou=nrmz(H.N[k]*[1,0,1]);nr=[tube(c+ou*(.0042*(1-np.cos(a)))[:,None]*1.1-ou*.003+UP*(np.sin(a)*.0052-.0012)[:,None],.00062,5,True),blob(c+ou*.0062-[0,.0015,0],.0013,1)]
parts.append(ornament(H,nr,'jewelnose','gold',rigid='head'))
# hair: parted in the middle, over the ears to the nape, long and loose down the back
col=(.050,.034,.030);r=rng(4);ec=hd.c;nape=ec+np.array([0,-.040,-.100])*H.scale;it=[]
def via(p):
    s_=1 if p[0]>=0 else -1;return np.array([s_*.95,.26+.35*(p[1]-ec[1])/.1,-.15]) if p[1]>ec[1]-.02 else None
for p in hd.roots(430,1,.0015):
    q=r.random(3);P=swept(hd,p,nape,via(p),n=13,lift=.005+.007*q[0]*np.clip((p[1]-ec[1])/.08,0,1),end=.18);t=np.linspace(0,1,13);P=P-nrmz(P-hd.c)*(.0022*(1-sst(0,.2,t)))[:,None]
    it.append(ribbon(P,nrmz(P-hd.c),(.014+.006*q[1])*(1-.45*sst(.6,1,t)),len(it)))
parts+=[cards(H,it,'locks',col,.14),finehair(H,hd,nape,330,col=kx(col)*.95,via=via)]
it=[];ti=[];ro=hd.roots(900,9,-.002,.12);rel=(ro-ec)/H.scale;ro=ro[(rel[:,2]<-.02)&(rel[:,1]<.05)];ro=ro[r.permutation(len(ro))[:92]]
for p in ro:
    q=r.random(3);Q,rad,t=fallpath(H,hd,p,.50*(.75+.4*r.random()),q,.006+.020*r.random(),n=24,wave=.8)
    for j in range(1+(q[0]>.55)):
        a=q[2]*6+j*2.6;tn=np.cross(UP,rad);oo=rad*np.cos(a)+tn*np.sin(a);it.append(ribbon(Q+oo*(.0045*np.minimum(t*4,1))[:,None],nrmz(rad+oo*.45),(.028+.008*q[1])*np.minimum(.75+t,1.)*(1-.5*t**3),len(it)));ti.append(np.repeat(t,3))
Vv=np.concatenate([x[0] for x in it]);tt_=np.concatenate(ti);arm=[BI[b+S_] for b in('uarm','farm','ftw','hand') for S_ in 'LR']
def hairW(V,k,mx=.85):
    W=H.wnear(V,8);W[:,arm]=0;W=W/np.maximum(W.sum(1,keepdims=True),1e-6);hW=np.zeros_like(W);hW[:,BI['head']]=1;f=k[:,None]*mx;W=hW*(1-f)+W*f;return W/W.sum(1,keepdims=True)
parts.append(cards(H,it,'long',col,.18,5,W=hairW(Vv,sst(.30,.9,tt_)),sway=tt_**1.6*.45))
# braid: from behind the right ear, over the shoulder, down the front
s0=ec+np.array([-.052,-.088,-.052])*H.scale;sx=-H.J[BI['uarmL'],0]*.60;ctl=[s0,s0+[-.010,-.030,.006]];vb=np.unique(H.Fb);sh=H.V[vb[WEIGHTS[vb][:,[BI['chest'],BI['clavR'],BI['clavL'],BI['uarmR']]].sum(1)>.7]];sh=sh[(np.abs(sh[:,0]-sx)<.012)&(sh[:,1]>ny-.12)&(sh[:,2]<.06)];top=sh[sh[:,1].argmax()];ctl.append(top+[0,.030,.015])
bl=.36
for y in np.linspace(top[1]-.05,top[1]-bl,7):ctl.append(torso_surface(H,y,-.62+.10*(top[1]-y)/bl)[0]*[1,1,1]+[0,0,.030])
ctl=kx(ctl);n=130;t=np.linspace(0,1,n);cs=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ctl,axis=0),axis=1))];cen=np.stack([np.interp(t*cs[-1],cs,ctl[:,i]) for i in range(3)],1);cen=g1(cen,6,axis=0,mode='nearest');print(ctl.round(3).tolist());cen[30:]=pushout(H,cen[30:],.024);cen=g1(cen,3,axis=0,mode='nearest');T_,N_,B_=frames(cen,up=[0,0,1.]);s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cen,axis=0),axis=1))];R=.0185*(1-.30*t);w_=s_/.034;it=[]
for k in range(3):
    a=w_*np.pi+k*2*np.pi/3;P=cen+B_*(np.sin(a)*R*1.05)[:,None]+N_*(np.sin(2*a)*R*.5)[:,None];it.append(tube(P,R*.80,7,flat=.85,up=[0,0,1]))
e0=cen[-1]
V3=merge(it)[0];kk=np.clip((s0[1]-V3[:,1])/.30,0,1);parts.append(hairpart(H,it,'braid',kx(col)*1.25,.10,W=hairW(V3,sst(.15,.55,kk),1.),sway=kk*.25))
it=[];ti=[]
for k in range(16):
    q=r.random(3)-.5;t2=np.linspace(0,1,9);P=e0+np.c_[q[0]*.040*np.sin(t2*2.7),-t2*.13*(.8+.4*r.random()),.004+q[1]*.024*np.sin(t2*2.7)+.004*np.sin(t2*9)];it.append(ribbon(P,np.tile(nrmz(np.array([q[0]*2,.0,1.])),(9,1)),.017*(1-.6*t2**2),k));ti.append(np.repeat(t2,3))
V4=np.concatenate([x[0] for x in it]);W4=np.tile(hairW(e0[None],np.ones(1),1.),(len(V4),1));parts.append(cards(H,it,'tassel',col,.15,7,W=W4,sway=.25+np.concatenate(ti)*.4))
# white flowers: a spray behind the ear and one at the end of the braid
def flower(c,nr,sz,k):
    nr=nrmz(nr);u=nrmz(np.cross(nr,[.3,1,.2]));v=np.cross(nr,u);o=[]
    for j in range(5):
        a=j*2*np.pi/5+k;d=u*np.cos(a)+v*np.sin(a);sd=np.cross(nr,d);o.append((kx([c,c+d*sz*.55+sd*sz*.30+nr*sz*.25,c+d*sz+nr*sz*.32,c+d*sz*.55-sd*sz*.30+nr*sz*.25]),kx([[0,1,2,3]]),kx([[0,.0],[.5,1],[1,.5],[.5,0]])))
    return o
Fl=[];Cn=[];side=ec+np.array([-.078,.012,-.055])*H.scale
for k in range(17):
    q=r.normal(size=3);c=side+kx([-.006,q[1]*.020,q[2]*.014]);d=nrmz(c-ec);c=ec+d*(hd.R(d[None])[0]+.016+.006*r.random());nr_=nrmz(d+.5*q*.6);Fl+=flower(c,nr_,.0125,k);Cn.append(blob(c+nr_*.0015,.0019,1))
p=ornament(H,Fl,'flowers','petal',rigid='head',col=kx([.86,.85,.74]));p.double=True;q_=ornament(H,Cn,'flowercentres','plain',rigid='head',col=kx([.75,.52,.10]));parts+=[p,q_]
Fl=[];nf=nrmz(kx([-.3,.1,1.]))
for k in range(5):Fl+=flower(e0+nf*.020+kx([np.cos(k*1.26),np.sin(k*1.26),0])*.009*(k>0),nf+kx([np.cos(k*1.26),np.sin(k*1.26),0])*.5,.0125,k)
p=ornament(H,Fl,'braidflower','petal',col=kx([.86,.85,.74]));p.double=True;p.W=np.tile(hairW(e0[None],np.ones(1),1.),(len(p.V),1));p.sway=np.full(len(p.V),.25);parts.append(p)
def hide(q):return (q[:,1]<ay-.03)&(q[:,1]>.12)&(np.abs(q[:,0])<np.where(q[:,1]>wy,H.J[BI['uarmL'],0]*.80,.24))
b=cut(H.body(),H,hide)
lash=[H.helper(['helper-%s-eyelashes-%d'%(s,k)],'lash') for s in 'lr' for k in(2,)];teeth=H.helper(['helper-upper-teeth','helper-lower-teeth'],'teeth')
parts=[b,*H.eyes(),*lash,teeth]+parts;bake_ao(parts,rays=32)
if 'nopaint' not in sys.argv:paint(H,b,OUT+'sita',base=base,lip='#a5504c',red='#b8503a',dark='#5e3324',male=False,kohl=.45,size=1024,scalp=(.05,.036,.032),pic=pic)
parts.append(split_face(b));print({p.name:len(quads2tris(p.F)) for p in parts})
export(OUT+'sita.bin',parts,H.J)
