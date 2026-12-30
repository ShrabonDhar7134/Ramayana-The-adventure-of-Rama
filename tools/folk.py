"""The holy man (Ravana's disguise), Maricha, Surpanakha and Akampana, in the same style as the main cast"""
from dress import *; from skin import paint,split_face,picture; import sys,pickle,os
OUT='../web/assets/';who=sys.argv[1];kx=np.array
old={'cheek/l-cheek-volume-decr':.55,'cheek/r-cheek-volume-decr':.55,'cheek/l-cheek-bones-incr':.5,'cheek/r-cheek-bones-incr':.5,'neck/neck-double-decr':.4}
def ear(v,s=.25):return {'ears/l-ear-shape-pointed':v,'ears/r-ear-shape-pointed':v,'ears/l-ear-scale-incr':s,'ears/r-ear-scale-incr':s}
CFG=dict(
 mendicant=dict(fit='ravana',h=dict(height=.80,muscle=.72,weight=.48),scale=1.0,flat=.75,lift=1.06,tint=(1,1,1),hair=(.050,.038,.032),bl=.095,bn=270,add={},skin=dict(lip='#7a463c',red='#8f4634',dark='#33201a',vein=.4,stubble=.0,kohl=.0,pictop=.052)),
 maricha=dict(fit='rk4',h=dict(height=.80,muscle=.62,weight=.32,age=68),scale=1.05,flat=.75,lift=1.0,tint=(.90,1.0,.97),hair=(.30,.27,.235),bl=.17,bn=300,add={**old,**ear(.9,.35)},skin=dict(lip='#5a4038',red='#74503f',dark='#241c17',vein=1.1,stubble=.0,age=.9,pictop=.052)),
 akampana=dict(fit='rk3',h=dict(height=.74,muscle=.86,weight=.62),scale=1.03,flat=.70,lift=1.02,tint=(.93,1.0,1.03),hair=(.040,.030,.028),bl=0,add=ear(.7,.2),skin=dict(lip='#5f3832',red='#7e3f30',dark='#261813',vein=.6,stubble=.0,kohl=.3,pictop=.052)),
 vanara=dict(fit='hanu',h=dict(height=.60,muscle=1.,weight=.60),scale=1.0,flat=.70,lift=1.0,tint=(1,1,1),hair=(.20,.112,.064),bl=.050,bn=270,add={},skin=dict(lip='#8a5443',red='#94482a',dark='#3a2014',stubble=.0,vein=.3,pictop=.056)),
 surpa=dict(fit='sita',h=dict(height=.80,muscle=.62,weight=.60,age=44,cup=.4,firm=.4),scale=1.02,flat=.85,lift=.62,tint=(.98,.93,.90),hair=(.30,.105,.045),bl=0,add={**ear(.9,.3),'cheek/l-cheek-bones-incr':.9,'cheek/r-cheek-bones-incr':.9,'cheek/l-cheek-volume-decr':.6,'cheek/r-cheek-volume-decr':.6,'eyes/l-eye-scale-incr':.55,'eyes/r-eye-scale-incr':.55,'eyebrows/eyebrows-angle-up':.8,'mouth/mouth-scale-horiz-incr':.6,'chin/chin-prominent-incr':.6,'chin/chin-height-incr':.35,'nose/nose-hump-incr':.5,'nose/nose-scale-horiz-incr':.45,'stomach/stomach-tone-decr':.5},skin=dict(lip='#6e2226',red='#8a3527',dark='#2a1511',male=False,kohl=.9,vein=.5,age=.35)))
c=CFG[who];fem=who=='surpa';h=pickle.load(open(f'face/{c["fit"]}.fit','rb'))[0];h.update(c['h']);D=h['detail'];names=set(DETAILS) if 'DETAILS' in globals() else None
for k,v in c['add'].items():
    o=k.replace('-incr','-@').replace('-decr','-incr').replace('-@','-decr') if k.endswith(('incr','decr')) else None
    if o and o in D:D[o]*=.2
    D[k]=v
for k in list(D):
    try:target(k)
    except Exception as e:print('no target',k);D.pop(k)
H=Human(scale=c['scale'],**h);k_=H.scale
if who=='vanara':   # the muzzle: full rounded upper lip, short flat nose
    e_=(H.J[BI['eyeL']]+H.J[BI['eyeR']])/2;q=(H.V-e_)/k_;fr=sst(.0,.03,q[:,2]);g=lambda c0,s:np.exp(-(((q-kx(c0))/kx(s))**2).sum(1))
    for m in(1,-1):b_=g((m*.016,-.055,.02),(.017,.013,.05))*fr;H.V+=(b_[:,None]*kx([m*.0035,-.001,.0125]))*k_
    H.V[:,2]+=g((0,-.080,.01),(.024,.018,.05))*fr*.006*k_;H.V[:,2]-=g((0,-.036,.045),(.018,.012,.03))*fr*.0085*k_;H.V[:,0]+=np.sign(q[:,0])*g((0,-.040,.03),(.022,.009,.03))*fr*.0030*k_*np.clip(np.abs(q[:,0])/.006,0,1)
    H.N=normals(H.V,clean(quads2tris(H.Fb)))
hd=Head(H);an=H.J[BI['footL'],1];ny=H.J[BI['neck'],1];hc=c['hair']
wy=H.J[BI['spine2'],1]-(.045 if fem else .085)*k_;ay=H.J[BI['uarmL'],1]-.055*k_;hem=.05 if fem else an+dict(mendicant=.06,maricha=.17,akampana=.075,vanara=.40)[who]
pic=picture(c['fit'],flat=c['flat'],lift=c['lift']);l=pic[0].mean(-1,keepdims=True);red=np.clip((pic[0][...,:1]-pic[0][...,2:3])*9-2.2,0,1);pic=(np.clip(pic[0]*(1+(kx(c['tint'])-1)*(1-red)),0,1),pic[1],pic[2]*kx(c['tint']));base='#%02x%02x%02x'%tuple(int(x*255) for x in pic[2].clip(0,1))
C=f'/tmp/{who}_cloth.pkl';tors=lambda q:(np.abs(q[:,0])<H.J[BI['uarmL'],0]*1.0)
if not os.path.exists(C) or 'cloth' in sys.argv:
    if fem:
        V,F,uv=skirt(H,wy,hem,flare=(.31,.28),nu=150,nv=44,frames=30);uv=np.c_[uv[:,0]*2.6,uv[:,1]*wy];wv=wrap(H,wy-.012,ay,nu=110,nv=26);cl=[(V,F),(wv[0],quads2tris(wv[1]))]
    else:V,F,uv=dhoti(H,wy,hem,frames=24,full=dict(maricha=.92,vanara=.80).get(who,1.05));wv=None;cl=[(V,quads2tris(F))]
    pa=pallu(H,1,width=.40 if who=='mendicant' else .26,tail=.62,n=64,m=26,gather=5 if who=='mendicant' else 4,amp=.012,off=.020,frames=24,cols=cl) if who in('mendicant','surpa','akampana') else None
    pickle.dump((V,F,uv,wv,pa),open(C,'wb'))
V,F,uv,wv,pa=pickle.load(open(C,'rb'));W=leg_weights(H,V,F,10)
if fem:
    for a in('thigh','shin'):l,r_=W[:,BI[a+'L']].copy(),W[:,BI[a+'R']].copy();W[:,BI[a+'L']]=l*.7+r_*.3;W[:,BI[a+'R']]=r_*.7+l*.3
parts=[Part('lower','lower',V,F,W,uv,sway=np.clip(1-(V[:,1]-hem)/.5,0,1)**2*.3,double=True)]
if not fem:parts+=pleat_panel(H,(V,F),wy,length=dict(mendicant=.58,maricha=.40,akampana=.55,vanara=.40)[who]*k_)
if who=='maricha':parts+=hipwrap(H,(np.concatenate([V,parts[-1].V]),F),wy,fur=1)+torso_hide(H,wy)
if who=='akampana':parts+=hipwrap(H,(np.concatenate([V,parts[-1].V]),F),wy,fur=0)
parts+=waistsash(H,wy-(.01 if fem else 0),side=1,knot=.72 if fem else 1.,ends=((.30,.075,.012,.012),(.24,.065,-.030,.008)) if fem else ((.50,.10,.012,.02),(.42,.085,-.035,.01)))
if wv:
    q=H.wnear(wv[0],8,tors);ab=[BI[b+S_] for b in('uarm','farm','ftw','hand','clav') for S_ in 'LR'];q[:,BI['chest']]+=q[:,ab].sum(1);q[:,ab]=0;parts.append(Part('bodice','lower',wv[0],wv[1],smoothW(wv[0],wv[1],q,6),wv[2]+[0,.3],double=True))
if pa:pV,pF,pU,pW,pS=pa;parts.append(Part('upper','upper',pV,pF,pW,np.c_[pU[:,0],pU[:,1]],sway=pS*.7,double=True))
# gold, each piece with a rim and a stone
G=[];Gem=[];En=[]
def stone(p,n,r,sq=1.3):
    n=nrmz(n);u=nrmz(np.cross(UP if abs(n[1])<.9 else [1.,0,0],n));v=np.cross(n,u);a=np.linspace(0,2*np.pi,16,endpoint=False);s,f,q=blob(np.zeros(3),1.,2)
    Gem.append((p+(s[:,:1]*u*r+s[:,1:2]*v*r*sq+s[:,2:]*n*r*.55),f,q));G.append(tube(p+(np.cos(a)[:,None]*u*r*1.22+np.sin(a)[:,None]*v*r*sq*1.18),r*.24,6,True))
def plate(P,n,w,h_):
    n=nrmz(n);u=nrmz(np.cross(UP,n));v=np.cross(n,u);t=np.linspace(0,1,18);x=np.sin(np.pi*t**.62)**.85*w;x[-1]=0;y=t*h_;L=kx([P+u*a*s+v*b for s,ix in((1,range(18)),(-1,range(16,0,-1))) for a,b in((x[i],y[i]) for i in ix)]);cc=L.mean(0)+n*.0096
    R=np.concatenate([L,lerp(L,cc,.45)+n*.0054,lerp(L,cc,.8)+n*.009]);m=len(L);En.append((R,grid(m,3,True),np.c_[(R-P)@u,(R-P)@v]));G.append(tube(L,.003*k_,6,True));return P+v*h_*.42+n*.0108
def lite(rings,m):
    v=[[0,1.,0]]
    for i in range(rings):
        l=np.pi*(i+1)/(rings+1);v+=[[np.sin(l)*np.cos(t+i*.5),np.cos(l),np.sin(l)*np.sin(t+i*.5)] for t in np.arange(m)/m*2*np.pi]
    v.append([0,-1.,0]);v=np.array(v);o=lambda i,j:1+i*m+j%m;f=[[0,o(0,j+1),o(0,j)] for j in range(m)]+[t for i in range(rings-1) for j in range(m) for t in([o(i,j),o(i,j+1),o(i+1,j)],[o(i,j+1),o(i+1,j+1),o(i+1,j)])]+[[len(v)-1,o(rings-1,j),o(rings-1,j+1)] for j in range(m)];return v,np.array(f)
_lv,_lf=lite(2,6)
def seeds(P,s):return [(_lv*s*.55+p,_lf,_lv[:,:2]) for p in P]
royal=who in('akampana','surpa');vn=who=='vanara'
if royal:
    for m,sd in((1,'L'),(-1,'R')):
        a,b,q,hn=H.J[BI['uarm'+sd]],H.J[BI['farm'+sd]],H.J[BI['ftw'+sd]],H.J[BI['hand'+sd]];d=nrmz(b-a);bn=['uarm'+sd,'clav'+sd]
        for t in(.46,.58):G.append(tube(loop(H,lerp(a,b,t),d,.007,bn,40),.004*k_,6,True))
        R=[loop(H,lerp(a,b,t),d,.0055,bn,40) for t in(.46,.52,.58)];En.append((np.concatenate(R),grid(40,3,True),np.stack([np.tile(np.arange(40)/40*.34,3),np.repeat([0,.03,.06],40)],1)))
        out=nrmz(kx([m*.9,0,.45])-d*(kx([m*.9,0,.45])@d));L=loop(H,lerp(a,b,.52),d,.009,bn,40);p=L[(L@out).argmax()];pp=plate(p-UP*.030*k_,out,.024*k_,.066*k_);stone(pp,out,.0085*k_)
        bn=['farm'+sd,'ftw'+sd,'hand'+sd];t0,t1=(.70,.92);R=[loop(H,lerp(q,hn,t),hn-q,.006,bn,36) for t in np.linspace(t0-.35,t1,5)];ln=np.linalg.norm(hn-q)*(t1-t0+.35);En.append((np.concatenate(R),grid(36,5,True),np.stack([np.tile(np.arange(36)/36*.24,5),np.repeat(np.linspace(0,ln,5),36)],1)))
        for r0 in(R[0],R[-1]):G.append(tube(r0,.0042*k_,6,True))
        f_=nrmz(hn-q);o=nrmz(kx([m*.6,.2,.8])-f_*(kx([m*.6,.2,.8])@f_));L=R[2];stone(L[(L@o).argmax()]+o*.003,o,.008*k_,1.4);G+=seeds(np.concatenate([beadrow(loop(H,lerp(H.J[BI['shin'+sd]],H.J[BI['foot'+sd]],z),H.J[BI['foot'+sd]]-H.J[BI['shin'+sd]],.007,['shin'+sd,'foot'+sd],36),.011*k_) for z in(.90,.935)]),.011*k_)
    # necklaces: a close chain, a chain with a leaf plaque
    G+=seeds(beadrow(hang(H,.05*k_,.078*k_,.014),.0095*k_),.0095*k_)+seeds(beadrow(hang(H,.15*k_,.088*k_,.022),.0115*k_),.0115*k_);P=hang(H,.15*k_,.088*k_,.022);q=P[P[:,1].argmin()];n=kx([0,.15,1.]);pp=plate(q+[0,-.062*k_,.004],n,.026*k_,.080*k_);stone(pp,n,.0098*k_)
    G+=seeds(beadrow(hang(H,.24*k_,.098*k_,.030),.0100*k_),.0100*k_)
    # belt
    a=np.linspace(0,2*np.pi,90,endpoint=False);BL=lambda y,o:kx([torso_surface(H,y,t)[0]+nrmz(kx([np.sin(t),0,np.cos(t)]))*o for t in a]);y0=wy+.052*k_;ys=(-.020,0,.020);R=[g1(BL(y0+y*k_,.016),1.2,axis=0,mode='wrap') for y in ys];En.append((np.concatenate(R),grid(90,3,True),np.stack([np.tile(a*.17,3),np.repeat(kx(ys),90)],1)))
    for r0 in(R[0],R[-1]):G.append(tube(r0,.0048*k_,6,True))
    for j in range(5,90,8):n=nrmz((R[1][j]-R[1].mean(0))*[1,0,1]);stone(R[1][j]+n*.003,n,.0075*k_,1.1)
    f0=R[1][0]+[0,0,.004];pp=plate(f0-UP*.050*k_,[0,0,1],.044*k_,.105*k_);stone(pp,[0,0,1],.014*k_,1.25)
CG=[];CR=[];CE=[]
if royal:
    g0,r0_,e0_=G[:],Gem[:],En[:];G.clear();Gem.clear();En.clear();n=nrmz(kx([0,1.,-.16 if who=='akampana' else -.30]));u=kx([1.,0,0]);v=np.cross(u,n);v=v if v[2]>0 else -v;b=hd.c+n*(.034 if who=='akampana' else .036)*k_;a=np.linspace(0,2*np.pi,60,endpoint=False);B_=[]
    for q in a:d=nrmz(u*np.sin(q)+v*np.cos(q));R0=hd.R(d[None])[0];z=(b-hd.c)@n;B_.append(R0*np.sqrt(max(1-(z/R0)**2,.3))+.012)
    B_=g1(kx(B_),1.5,mode='wrap');ring=lambda y,k=1.:b+n*y*k_+(np.sin(a)[:,None]*u+np.cos(a)[:,None]*v)*(B_*k)[:,None];hb=.026
    CEb=[ring(0,1.01),ring(hb*.5,1.03),ring(hb,1.01)];En.append((np.concatenate(CEb),grid(60,3,True),np.stack([np.tile(a*.10,3),np.repeat([0,.013,.026],60)],1)))
    for y in(0,hb):G.append(tube(ring(y,1.02),.0036*k_,6,True))
    for j,q in enumerate(beadrow(ring(hb*.5,1.06),.016*k_)):(Gem if j%2 else G).append(blob(q,.0044*k_,1))
    for q0,w_,h_ in((0,.027,.105),(.55,.018,.062),(-.55,.018,.062),(1.12,.015,.048),(-1.12,.015,.048)):
        i=int((q0%(2*np.pi))/(2*np.pi)*60);p=ring(hb*.4,1.06)[i];nn=nrmz((p-b)-n*((p-b)@n));pp=plate(p,nrmz(nn-n*.05),w_*k_,h_*k_);stone(pp,nn,w_*.33*k_,1.6)
    CG,CR,CE=G[:],Gem[:],En[:];G[:]=g0;Gem[:]=r0_;En[:]=e0_
if vn:
    G+=seeds(beadrow(hang(H,.06*k_,.080*k_,.016),.0125*k_),.0125*k_)
    for m,sd in((1,'L'),(-1,'R')):
        q,hn=H.J[BI['ftw'+sd]],H.J[BI['hand'+sd]];bn=['farm'+sd,'ftw'+sd,'hand'+sd];R=[loop(H,lerp(q,hn,t),hn-q,.010,bn,36) for t in np.linspace(.35,.90,5)];En.append((np.concatenate(R),grid(36,5,True),np.stack([np.tile(np.arange(36)/36*.24,5),np.repeat(np.linspace(0,.07,5),36)],1)));G+=[tube(R[0],.0045*k_,6,True),tube(R[-1],.0045*k_,6,True)]
        f_=nrmz(hn-q);o=nrmz(kx([m*.6,.2,.8])-f_*(kx([m*.6,.2,.8])@f_));stone(R[2][(R[2]@o).argmax()]+o*.003,o,.008*k_,1.4)
    q=section(H,wy)[2];plate(torso_surface(H,wy+.03,0)[0]-UP*.05*k_+[0,0,.052],[0,0,1],.036*k_,.09*k_)
if G:
    parts+=[ornament(H,G,'gold','gold',lambda q:np.ones(len(q),bool)),ornament(H,Gem,'gems','gem'),ornament(H,En,'engraved','armor')];parts[-1].double=True
    for p in parts[-3:]:m=(p.V[:,1]<wy+.10)&(np.abs(p.V[:,0])<.26)&(p.V[:,1]>wy-.12);p.W[m]=H.wnear(np.c_[p.V[m][:,0]*.7,p.V[m][:,1],p.V[m][:,2]*.7],8,tors)
    if CG:parts+=[ornament(H,CG,'crown','gold',rigid='head'),ornament(H,CR,'crowngem','gem',rigid='head'),ornament(H,CE,'crownplate','armor',rigid='head')];parts[-1].double=True

parts+=ears(H,'jhumka' if royal else 'beads')
if who not in('surpa','akampana'):parts+=beads(H)
if who=='mendicant':parts+=thread(H,wy)
# hair
if vn:
    parts+=longhair(H,hd,hc,seed=36,L=.26);t=np.linspace(0,1,60);hp=H.J[0]+[0,-.01,-.09*k_]   # the tail: out from the hips, down, and up into a curl
    P=hp+np.c_[.05*np.sin(t*4),np.interp(t,[0,.15,.45,.7,.9,1],[0,-.05,-.36,-.10,.22,.30]),-np.interp(t,[0,.15,.45,.7,.9,1],[0,.10,.40,.58,.50,.38])]*k_;P=g1(P,4,axis=0,mode='nearest');tl=tube(P,(.023*(1-.35*t)+.012*sst(.82,.93,t))*np.sqrt(np.clip((1-t)*14,0.02,1))*k_,14);TW=np.zeros((len(tl[0]),len(BN)));TW[:,BI['hips']]=1;parts.append(Part('tail','tail',tl[0],tl[1],TW,tl[2]))
elif who=='mendicant':parts+=longhair(H,hd,hc,seed=31,L=.24)
elif who=='maricha':
    parts+=longhair(H,hd,hc,seed=32,L=.40)
elif who=='akampana':
    lh=longhair(H,hd,hc,seed=33,L=.22);parts+=[p for p in lh if p.name not in('topknot','knotcore','knotbeads','leaf')]
else:
    lh=longhair(H,hd,hc,seed=34,L=.56);parts+=[p for p in lh if p.name not in('topknot','knotcore','knotbeads','leaf')]
    r=rng(7);it=[];ti=[];ro=hd.roots(900,41,-.002,.12);rel=(ro-hd.c)/k_;ro=ro[(rel[:,2]<.0)&(rel[:,1]<.075)];ro=ro[r.permutation(len(ro))[:70]]
    for p in ro:   # wild outer locks
        q=r.random(3);Q,rad,t=fallpath(H,hd,p,.50*(.6+.6*r.random()),q,.022+.040*r.random(),n=22,wave=2.0);aa=q[2]*6;tn=np.cross(UP,rad);oo=rad*np.cos(aa)+tn*np.sin(aa);it.append(ribbon(Q+oo*(.0045*np.minimum(t*4,1))[:,None],nrmz(rad+oo*.45),(.024+.008*q[1])*np.minimum(.75+t,1.)*(1-.6*t**3),len(it)));ti.append(np.repeat(t,3))
    VV=np.concatenate([x[0] for x in it]);tt=np.concatenate(ti);w0=lh[[p.name for p in lh].index('long')];i=cKDTree(w0.V).query(VV)[1];parts.append(cards(H,it,'long2',hc,.28,6,W=w0.W[i],sway=tt**1.6*.55))
if c['bl']:   # full beard: short on the cheeks, drawn together towards the tip, in loose waves
    p=beard(H,hd,c['bn'],c['bl'],3,hc,.0034,False,.8,1.5);X=p.V.reshape(-1,9,3,3) if len(p.V)%81==0 and p.F[:, :].max()+1==len(p.V) else None
    n=len(p.V)//27;X=p.V.reshape(n,27,3);U0=X[0];ro=rng(5);idx=np.repeat(np.arange(9),3) if np.linalg.norm(U0[0]-U0[1])<np.linalg.norm(U0[0]-U0[3])*.9+1e-9 or True else None
    t=np.linspace(0,1,9)[idx]
    for j in range(n):
        o=X[j][:3].mean(0);rl=(o-hd.e)/k_;ck=sst(-.085,-.045,rl[1])*sst(.028,.05,abs(rl[0]));f=1-.78*ck;d=X[j]-o;d*=lerp(1.,f,sst(0,.3,t))[:,None];Y=o+d;q=ro.random(3)
        dn=np.maximum(o[1]-Y[:,1],0)/k_;Y[:,0]=Y[:,0]-(Y[:,0]-H.J[0][0])*np.clip(dn/.16,0,1)*.62;Y[:,0]+=.0085*k_*np.sin(dn*70+q[0]*2+(rl[0]*40).round())*np.clip(dn/.05,0,1);Y[:,2]+=.006*k_*np.sin(dn*55+q[1]*3)*np.clip(dn/.05,0,1);X[j]=Y
    p.V=X.reshape(-1,3);parts.append(p)
def moustache(col,droop=0.,n=60,r=rng(21)):
    e=hd.e;mid=H.V[np.unique(H.Fb)];mm=mid[(np.abs(mid[:,0])<.006*k_)&(mid[:,1]<e[1]-.058*k_)&(mid[:,1]>e[1]-.074*k_)];z0=mm[:,2].max();it=[];fr=mid[mid[:,2]>e[2]-.06*k_];tr=cKDTree(fr[:,:2])
    for s_ in(1,-1):
        for j in range(n):
            q=r.random(4);t=np.linspace(0,1,15);x0=.002+.016*q[0];y0=-.0665-.0045*(q[1]-.5)*2
            x=np.interp(t,[0,.25,.5,.72,.88,1.],[x0,.020,.036,.052,.060,.057] if not droop else [x0,.018,.030,.037,.040,.042]);y=np.interp(t,[0,.25,.5,.72,.88,1.],[y0,-.0690,-.0770,-.0800,-.0710,-.0640] if not droop else [y0,-.0690,-.0790,-.0920,-.106,-.118]);x=g1(x,1.1,mode='nearest');y=g1(y,1.1,mode='nearest')
            y=y+(q[2]-.5)*2*np.interp(t,[0,.3,.6,1],[.0050,.0068,.0042,.0004]);pr=q[3]*np.interp(t,[0,.3,.7,1],[.0060,.0085,.0050,.0008]);P=np.c_[s_*x,y,0*x]*k_+[0,e[1],0]
            zz=fr[tr.query(P[:,:2],4)[1]][...,2].mean(1);zz=np.maximum(zz,z0-.030*k_*np.clip((np.abs(P[:,0])/k_-.02)/.05,0,1)**1.4-(.02 if droop else 0));P[:,2]=g1(zz,1.4,mode='nearest')+.0035*k_+pr*k_
            it.append(ribbon(P,np.tile(nrmz(kx([s_*.25,.35,1.])),(15,1)),.0062*k_*np.interp(t,[0,.2,.7,1],[.7,1.,.8,.25]),len(it)))
    mo=cards(H,it,'moustache',col,.25,3);mo.W=H.wnear(np.tile(kx([[0,e[1]-.060*k_,z0]]),(len(mo.V),1)),6);return mo
if not fem and not vn:parts.append(moustache(kx(hc)*.85,droop=who!='akampana'))
if fem:hf=lambda q:(q[:,1]<ay-.03)&(q[:,1]>.12)&(np.abs(q[:,0])<np.where(q[:,1]>wy,H.J[BI['uarmL'],0]*.80,.26))
else:hf=lambda q:(q[:,1]<wy-.05)&(q[:,1]>hem+.02)&(np.abs(q[:,0])<.29*k_)
b=cut(H.body(),H,hf);lash=[H.helper(['helper-%s-eyelashes-%d'%(s,k)],'lash') for s in 'lr' for k in(2,)];teeth=H.helper(['helper-upper-teeth','helper-lower-teeth'],'teeth')
parts=[b,*H.eyes(),*lash,teeth]+parts;bake_ao(parts,rays=24)
for p in parts:
    if p.name=='furedge':p.col=kx([.085,.065,.050])*(.6+.6*p.col[:,:1]/p.col[:,:1].max())
    if p.mat in('gold','armor','gem','rudra'):p.ao=.55+.45*p.ao
if 'nopaint' not in sys.argv:paint(H,b,OUT+who,size=1024,scalp=kx(hc)**.6*.45,base=base,pic=pic,**{'male':True,**c['skin']})
parts.append(split_face(b));print(who,{p.name:len(quads2tris(p.F)) for p in parts},sum(len(quads2tris(p.F)) for p in parts));export(OUT+who+'.bin',parts,H.J)
