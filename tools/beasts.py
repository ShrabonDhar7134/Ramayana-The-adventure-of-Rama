"""Animals sculpted as smooth-blended volumes: deer, chariot mules, Jatayu."""
from wear import *; from skimage.measure import marching_cubes; import sys
from PIL import Image,ImageDraw
OUT='../web/assets/'
def rcone(P,a,b,ra,rb,sq=1.):
    a=np.asarray(a,float);b=np.asarray(b,float);ba=b-a;h=np.clip(((P-a)@ba)/(ba@ba+1e-9),0,1);q=P-a-h[...,None]*ba;q=q*np.array([1/sq,1,1]);return np.linalg.norm(q,axis=-1)-(ra+(rb-ra)*h)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def sculpt(prims,lo,hi,vox,k=.05,rel=7):
    ax=[np.arange(l,h,vox) for l,h in zip(lo,hi)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype(np.float32);d=None
    for p in prims:
        q=rcone(G,p['a'],p['b'],p['ra'],p['rb'],p.get('sq',1.));kk=p.get('k',k)
        if p.get('cut'):d=-smin(-d,q,kk)
        else:d=q if d is None else smin(d,q,kk)
    V,F,N,_=marching_cubes(d,0,spacing=(vox,)*3);V=V+np.array(lo);F=F[:,::-1] if ((np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])*(V[F[:,0]]-V.mean(0))).sum()<0) else F
    return relax(V,F,rel,.5),F
def bweights(V,prims,names,sharp=.035):
    W=np.zeros((len(V),len(names)))
    for p in prims:
        if p.get('cut'):continue
        q=rcone(V,p['a'],p['b'],p['ra'],p['rb'],p.get('sq',1.));w=np.exp(-np.maximum(q,0)/sharp)+1e-9
        b=p['bone'];b2=p.get('bone2');ba=np.asarray(p['b'],float)-p['a'];h=np.clip(((V-p['a'])@ba)/(ba@ba+1e-9),0,1)
        if b2:s=sst(.55,1.05,h);np.maximum.at(W,(slice(None),names.index(b)),w*(1-s));np.maximum.at(W,(slice(None),names.index(b2)),w*s)
        else:W[:,names.index(b)]=np.maximum(W[:,names.index(b)],w)
    W=W**2;return W/W.sum(1,keepdims=True)
def P_(a,b,ra,rb,bone,**k):return dict(a=np.array(a,float),b=np.array(b,float),ra=ra,rb=rb,bone=bone,**k)
QB=[('hips',None),('spine','hips'),('chest','spine'),('neck','chest'),('neck2','neck'),('head','neck2'),('jaw','head'),('earL','head'),('earR','head'),('tail','hips'),('tail2','tail')]
for S_ in 'LR':QB+=[('fu'+S_,'chest'),('fl'+S_,'fu'+S_),('fc'+S_,'fl'+S_),('fh'+S_,'fc'+S_),('hu'+S_,'hips'),('hl'+S_,'hu'+S_),('hc'+S_,'hl'+S_),('hh'+S_,'hc'+S_)]
QN=[b for b,_ in QB];QP=[-1 if p is None else QN.index(p) for _,p in QB]
def quad(kind):
    m=kind=='mule';q=1.32 if m else 1.;t=1.35 if m else 1.  # q size, t limb thickness
    J=dict(hips=(0,.96,-.38),spine=(0,.98,-.05),chest=(0,.96,.26),neck=(0,1.04,.44),neck2=(0,1.27,.58),head=(0,1.50,.70),jaw=(0,1.47,.74),tail=(0,1.02,-.60),tail2=(0,.95,-.70))
    if not m:J.update(neck=(0,1.05,.40),neck2=(0,1.27,.52),head=(0,1.475,.62),jaw=(0,1.445,.66))
    if m:J.update(neck2=(0,1.22,.62),head=(0,1.38,.76),jaw=(0,1.35,.80))
    for S_,s in(('L',1),('R',-1)):
        J.update({'ear'+S_:(s*.055,J['head'][1]+.09,J['head'][2]-.03),'fu'+S_:(s*.10,.88,.36),'fl'+S_:(s*.105,.66,.30),'fc'+S_:(s*.095,.37,.345),'fh'+S_:(s*.095,.11,.33),'hu'+S_:(s*.11,.90,-.40),'hl'+S_:(s*(.13 if m else .118),.66 if m else .685,-.26 if m else -.285),'hc'+S_:(s*.105,.44,-.54),'hh'+S_:(s*.105,.12,-.50)})
    J={k:np.array(v)*q for k,v in J.items()};j=lambda n,*o:J[n]+(np.array(o)*q if o else 0);pr=[]
    A=lambda a,b,ra,rb,bone,**k:pr.append(P_(a,b,ra*q,rb*q,bone,**k))
    A(j('hips',0,0,-.10),j('spine',0,-.015,0),.152,.158,'hips',bone2='spine',sq=.86);A(j('spine',0,-.02,0),j('chest',0,-.03,.04),.160,.170,'spine',bone2='chest',sq=.82);A(j('chest',0,-.03,.02),j('neck',0,-.06,0),.160,.098*(1.2 if m else 1),'chest',sq=.80)
    if not m:   # deep chest, tucked belly, rounded rump, crest of the neck
        A(j('spine',0,.020,-.16),j('spine',0,.022,.18),.140,.138,'spine',sq=.86);A(j('chest',0,-.02,.02),j('chest',0,-.10,.02),.140,.120,'chest',sq=.80);A(j('hips',0,.02,-.02),j('hips',0,-.03,-.14),.150,.120,'hips',sq=.92);A(j('chest',0,.06,-.02),j('neck',0,.02,-.03),.110,.090,'chest',bone2='neck',sq=.62)
    A(j('neck',0,-.02,-.02),j('neck2'),.088*(1.4 if m else 1.22),.056*(1.7 if m else 1.28),'neck',bone2='neck2',sq=.80);A(j('neck2'),j('head',0,-.01,-.02),.057*(1.65 if m else 1.25),.052*(1.4 if m else 1.15),'neck2',bone2='head',sq=.85)
    hd=J['head'];L=1.08 if m else .88
    A(hd+np.array([0,.02,.02])*q,hd+np.array([0,-.005,.10])*q,.066*(1.15 if m else 1.04),.050*(1.2 if m else 1.10),'head',sq=.92);A(hd+np.array([0,-.01,.09])*q,hd+np.array([0,-.115,.265*L])*q,.046*(1.2 if m else 1.12),.027*(1.45 if m else 1.16),'head',sq=.88,k=.03*q);A(hd+np.array([0,-.105,.25*L])*q,hd+np.array([0,-.125,.285*L])*q,.028*(1.4 if m else 1),.021*(1.5 if m else 1),'head',k=.02*q)
    A(hd+np.array([0,-.055,.06])*q,hd+np.array([0,-.142,.235*L])*q,.030*(1.2 if m else 1),.014*(1.6 if m else 1),'jaw',sq=.9,k=.02*q)
    for S_,s in(('L',1),('R',-1)):
        A(j('fu'+S_,-s*.02,.06,-.02),j('fl'+S_),.078 if m else .092,.046*t,'fu'+S_,sq=.72,k=.055*q if m else .085);A(j('fl'+S_),j('fc'+S_,0,.02,0),.044*t,.0235*t,'fl'+S_,bone2='fc'+S_,k=.03);A(j('fc'+S_,0,.02,.003),j('fc'+S_,0,-.03,0),.026*t,.022*t,'fc'+S_,k=.02);A(j('fc'+S_),j('fh'+S_),.0185*t,.0165*t,'fc'+S_,bone2='fh'+S_,k=.02);A(j('fh'+S_),j('fh'+S_,0,-.055,.030),.022*t,.019*t,'fh'+S_,k=.018)
        A(j('hu'+S_,-s*.02,.02,-.02),j('hl'+S_,0,.02,0),.135 if m else .150,.070*t,'hu'+S_,sq=.66,k=.055*q if m else .095);A(j('hl'+S_,0,.02,0),j('hc'+S_,0,.02,0),.066*t,.026*t,'hl'+S_,bone2='hc'+S_,k=.03);A(j('hc'+S_,0,.012,-.008),j('hc'+S_,0,-.02,0),.028*t,.022*t,'hc'+S_,k=.02);A(j('hc'+S_),j('hh'+S_),.020*t,.0175*t,'hc'+S_,bone2='hh'+S_,k=.02);A(j('hh'+S_),j('hh'+S_,0,-.06,.030),.022*t,.019*t,'hh'+S_,k=.018)
        A(hd+np.array([s*.041,.018,.078])*q,hd+np.array([s*.040,.012,.095])*q,.021,.016,'head',k=.018*q) # brow over the eye
        A(hd+np.array([s*.062,.012,.080])*q,hd+np.array([s*.066,.010,.084])*q,.0135,.0135,'head',cut=True,k=.010*q)
        A(hd+np.array([s*.018,-.098,.286*L])*q,hd+np.array([s*.022,-.100,.290*L])*q,.006,.006,'head',cut=True,k=.006*q)
    if m:
        for s in(1,-1):A(hd+np.array([s*.03,.055,.07])*q,hd+np.array([s*.055,.075,.12])*q,.022,.012,'head',k=.02)  # scowling brow
    A(j('tail'),j('tail2'),.030,.020*(1.4 if m else 1),'tail',bone2='tail2',k=.03)
    vox=(.0125 if m else .0100)*q;V,F=sculpt(pr,np.array([-.26,.02,-.86])*q,np.array([.26,1.72,1.16])*q,vox,k=.055*q)
    if not m:import fast_simplification as fs;V,F=fs.simplify(V.astype('f4'),F.astype('i4'),target_count=15000);V=V.astype(float);V=relax(V,F,2,.3)
    W=bweights(V,pr,QN,.03*q);W=smoothW(V,F,W,2);body=Part('body','coat',V,F,W,np.c_[V[:,2],V[:,1]]);parts=[body]
    def bone(b):
        w=np.zeros(len(QN));w[QN.index(b)]=1;return w
    def rigid(n,mat,items,b,col=(1,1,1),**k):
        v,f,u=merge(items);return Part(n,mat,v,f,np.tile(bone(b),(len(v),1)),u,col=np.array(col,float),**k)
    for S_,s in(('L',1),('R',-1)):   # leaf-shaped ears, hooves, eyes
        o=J['ear'+S_];n_,mm=12,9;EL=.21 if m else .175;tt=np.linspace(0,1,n_);uu=np.linspace(-1,1,mm);w=(.036 if m else .050)*(np.sin(np.clip(tt*.93+.07,0,1)*np.pi)**.7 if m else np.sin(np.pi*np.clip(tt*.94+.06,0,1)**.80)**1.05)
        D=nrmz(np.array([s*(.35 if m else .92),.94 if m else .42,-.10]));U=nrmz(np.cross(D,[0,0,1.])*s);N=np.cross(D,U)*s;e=o+D*(tt[:,None,None]*EL*q)+U*(uu[None,:,None]*w[:,None,None]*q)+N*((uu[None,:,None]**2*.022-.008)*np.sin(tt*np.pi*.9+.2)[:,None,None]*q)
        parts.append(Part('ear'+S_,'coat',e.reshape(-1,3),grid(mm,n_),np.tile(bone('ear'+S_),(n_*mm,1)),np.stack([np.repeat(tt,mm),np.tile(uu,n_)],1),col=(np.array([1,1,1.]) if m else 1+sst(.86,.55,np.abs(np.tile(uu,n_)))[:,None]*np.array([.10,.62,2.6])),double=True))
        for b in('fh','hh'):
            c=J[b+S_]*[1,0,1]+np.array([0,.0,.030])*q
            for sd in(-1,1):
                ys=np.linspace(0,1,7);it=[tube(c+np.c_[0*ys+sd*.0115*q*t,ys*.055*q,-.022*ys*q],(.0185-.006*ys)*q*t,10,flat=.62,up=[0,0,1])];parts.append(rigid(b+S_+str(sd),'hoof',it,b+S_))
    v=[];E_=[]
    for s in(1,-1):
        c=hd+np.array([s*.0475,.0125,.082])*q;ic=trimesh.creation.uv_sphere((.0175 if m else .0215)*q,[16,16]);th=ic.vertices/np.linalg.norm(ic.vertices,axis=1,keepdims=True);ax=nrmz(np.array([s*.93,.08,.36]));a=np.arccos(np.clip(th@ax,-1,1));u=nrmz(np.cross(ax,UP));vv=np.cross(u,ax);ph=np.arctan2(th@vv,th@u);E_.append((ic.vertices+c,ic.faces,np.stack([.5+a/np.pi*np.cos(ph),.5+a/np.pi*np.sin(ph)],1)))
    parts.append(rigid('eyes','eye',E_,'head'))
    if not m:
        it=[];tips=[]
        for s in(1,-1):
            o=hd+np.array([s*.032,.075,-.005])*q;t=np.linspace(0,1,18);beam=o+np.c_[s*(.015+.20*np.sin(t*2.0)-.03*t**3),.50*t**.95,-.16*np.sin(t*2.4)+.12*t**2.5]*q;r=(.0165*(1-.66*t)*(1+.05*np.sin(t*60)))*q;it.append(tube(beam,r,10));tips.append(beam[-1])
            for ti,d,L_ in((1,(s*.35,.75,.65),.15),(9,(s*.05,.75,.65),.17),(13,(-s*.45,.9,-.1),.12)):
                b=beam[ti];d=nrmz(np.array(d));tt=np.linspace(0,1,9);bb=b+d*(tt*L_)[:,None]*q+UP*(.045*tt**2)[:,None]*q;it.append(tube(bb,.0095*(1-.72*tt)*q,7));tips.append(bb[-1])
            it.append(tube(o+np.c_[np.cos(x:=np.linspace(0,2*np.pi,12,endpoint=False))*.015,0*x+.004,np.sin(x)*.015],.005,5,True))
        an=rigid('antlers','antler',it,'head');d=np.min(np.linalg.norm(an.V[:,None]-np.array(tips)[None],axis=2),1);an.col=np.tile(np.array([1.,1,1]),(len(an.V),1));an.uv=np.c_[d,an.V[:,1]];parts.append(an)
    else:
        r=rng(1);it=[]
        for i in range(260):
            t=r.random();o=lerp(J['neck'],J['head'],t)+np.array([0,(.115-.035*t)*q*1.08,-.065*q*(1-t*.2)-.03*t]);tt=np.linspace(0,1,6);sd=r.choice([-1,1]);it.append(tube(o+np.c_[sd*(.02+.07*tt**1.2+.02*r.random()*tt),.05*np.sin(tt*2)-.13*tt**2,-.05*tt],.0045*(1-.7*tt),4))
        mv,mf,mu=merge(it);parts.append(Part('mane','hair',mv,mf,bweights(mv,pr,QN,.05),mu,col=np.array([.05,.03,.03]),sway=np.full(len(mv),.2)))
        it=[]
        for i in range(120):
            tt=np.linspace(0,1,9);q3=r.random(3)-.5;it.append(tube(J['tail2']+np.c_[q3[0]*.10*tt,-tt*.62,-.05*np.sin(tt*2)+q3[1]*.08*tt],.004*(1-.6*tt),4))
        mv,mf,mu=merge(it);parts.append(Part('tailhair','hair',mv,mf,np.tile(bone('tail2'),(len(mv),1)),mu,col=np.array([.05,.03,.03]),sway=np.clip((J['tail2'][1]-mv[:,1])*1.1,0,.8)))
        # golden chamfron, breastplate and fangs
        fv=[]
        for s in(1,-1):
            for k,(x,z,l) in enumerate(((.020,.30,.05),(.028,.26,.036),(.032,.22,.028))):
                o=hd+np.array([s*x,-.118+ .03*(k*.6),z*L*.98])*q;tt=np.linspace(0,1,6);fv.append(tube(o+np.c_[s*.006*tt,-l*tt*(-1 if k==1 else 1),.010*tt],.0065*(1-.9*tt),6))
        parts.append(rigid('fangs','plain',fv,'head',(.92,.87,.74)))
        bv,bf=V,F
        sel=((bv[:,2]>.30*q)&(bv[:,1]>.80*q)&(bv[:,1]<1.24*q)&(W[:,QN.index('chest')]+W[:,QN.index('neck')]>.5))[bf].all(1);u,i=np.unique(bf[sel],return_inverse=True);parts.append(Part('barding','armor',bv[u]+normals(bv,bf)[u]*.014,i.reshape(-1,3),W[u],np.c_[bv[u][:,0]*.8,bv[u][:,1]*.6-.55],double=True))
        sel=((bv[:,2]>hd[2]+.02)&(bv[:,1]>hd[1]-.10*q-(bv[:,2]-hd[2])*.35)&(bv[:,1]>hd[1]-.09*q)&(np.abs(bv[:,0])<.033*q))[bf].all(1);u,i=np.unique(bf[sel],return_inverse=True);parts.append(Part('chamfron','gold',bv[u]+normals(bv,bf)[u]*.008,i.reshape(-1,3),W[u],bv[u][:,:2],double=True))
    JJ=np.array([J[n] for n in QN]);
    for p in parts:
        if p.W.shape[1]!=len(QN):raise 1
    bake_ao(parts,rays=24);export(OUT+kind+'.bin',parts,JJ,BN=QN,PAR=QP)
# ---------------- Jatayu
JB=[('hips',None),('chest','hips'),('neck','chest'),('neck2','neck'),('head','neck2'),('jaw','head'),('tail','hips')]
for S_ in 'LR':JB+=[('w1'+S_,'chest'),('w2'+S_,'w1'+S_),('w3'+S_,'w2'+S_),('w4'+S_,'w3'+S_),('leg'+S_,'hips'),('shank'+S_,'leg'+S_),('foot'+S_,'shank'+S_)]
JN=[b for b,_ in JB];JP=[-1 if p is None else JN.index(p) for _,p in JB]
def beadrow_(L,size):
    L_=np.r_[L,L[:1]];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L_,axis=0),axis=1))];x=np.linspace(0,s[-1],int(s[-1]/size),endpoint=False);return np.stack([np.interp(x,s,L_[:,i]) for i in range(3)],1)
def jatayu():
    J=dict(hips=(0,0,-.35),chest=(0,.05,.25),neck=(0,.16,.78),neck2=(0,.34,1.08),head=(0,.50,1.36),jaw=(0,.46,1.44),tail=(0,.02,-.95))
    for S_,s in(('L',1),('R',-1)):J.update({'w1'+S_:(s*.30,.16,.42),'w2'+S_:(s*1.25,.24,.10),'w3'+S_:(s*2.35,.26,.42),'w4'+S_:(s*3.05,.24,.34),'leg'+S_:(s*.20,-.22,-.30),'shank'+S_:(s*.22,-.52,-.18),'foot'+S_:(s*.22,-.82,-.34)})
    J={k:np.array(v,float) for k,v in J.items()};pr=[];A=lambda a,b,ra,rb,bone,**k:pr.append(P_(a,b,ra,rb,bone,**k))
    A(J['hips']+[0,.0,-.35],J['chest'],.20,.40,'hips',bone2='chest');A(J['chest']+[0,-.06,.05],J['neck'],.40,.24,'chest',bone2='neck');A(J['neck'],J['neck2'],.22,.135,'neck',bone2='neck2');A(J['neck2'],J['head'],.13,.125,'neck2',bone2='head')
    A(J['head'],J['head']+[0,.0,.14],.140,.105,'head',sq=.88);h=J['head']
    for s in(1,-1):A(h+[s*.085,.075,.0],h+[s*.070,.040,.185],.046,.030,'head',k=.03);A(h+[s*.095,.012,.115],h+[s*.105,.010,.130],.030,.030,'head',cut=True,k=.02)
    for S_,s in(('L',1),('R',-1)):
        A(J['w1'+S_]*[.6,1,1],J['w2'+S_],.17,.095,'w1'+S_,bone2='w2'+S_,k=.12);A(J['w2'+S_],J['w3'+S_],.09,.06,'w2'+S_,bone2='w3'+S_);A(J['w3'+S_],J['w4'+S_]+[s*.3,0,-.05],.055,.02,'w3'+S_,bone2='w4'+S_)
        A(J['leg'+S_]+[0,.1,0],J['shank'+S_],.20,.085,'leg'+S_,k=.10);A(J['shank'+S_],J['foot'+S_],.052,.040,'shank'+S_,k=.04)
    V,F=sculpt(pr,(-3.6,-1.0,-1.1),(3.6,.80,1.75),.030,k=.12);W=smoothW(V,F,bweights(V,pr,JN,.07),3);parts=[Part('body','feathered',V,F,W,np.c_[V[:,2],V[:,0]])]
    def rigid(n,mat,items,b,col=(1,1,1)):
        v,f,u=merge(items);w=np.zeros(len(JN));w[JN.index(b)]=1;return Part(n,mat,v,f,np.tile(w,(len(v),1)),u,col=np.array(col,float),double=True)
    # beak: hooked upper and lower mandible
    t=np.linspace(0,1,16);up=h+np.c_[0*t,.012+.050*np.sin(t*2.3)-.185*t**3.2,.150+.235*np.sin(t*1.62)];parts.append(rigid('beak','beak',[tube(up,.086*(1-t**2.0*.94),12,flat=.72,up=UP)],'head'))
    lo=h+np.c_[0*t,-.058+.006*t,.13+.150*t];parts.append(rigid('beakLow','beak',[tube(lo,.055*(1-t**2*.9),10,flat=.8,up=UP)],'jaw'))
    E_=[]
    for s in(1,-1):
        ic=trimesh.creation.uv_sphere(.034,[18,18]);th=ic.vertices/.034;ax=nrmz(np.array([s*.80,.05,.60]));a=np.arccos(np.clip(th@ax,-1,1));u=nrmz(np.cross(ax,UP));vv=np.cross(u,ax);ph=np.arctan2(th@vv,th@u);E_.append((ic.vertices+h+[s*.084,.016,.120],ic.faces,np.stack([.5+a/np.pi*np.cos(ph),.5+a/np.pi*np.sin(ph)],1)))
    parts.append(rigid('eyes','eye',E_,'head'))
    for S_,s in(('L',1),('R',-1)):
        it=[];cl=[];f=J['foot'+S_]
        for an,L in((0,.30),(.55,.27),(-.55,.27),(np.pi,.20)):
            tt=np.linspace(0,1,10);d=np.array([np.sin(an),0,np.cos(an)]);p=f+d*(L*tt)[:,None]+UP*(.05*np.sin(tt*np.pi)-.03*tt)[:,None];it.append(tube(p,.036*(1-.35*tt)*(1+.12*np.sin(tt*16)),8))
            tt=np.linspace(0,1,9);c=p[-1]+d*(.12*np.sin(tt*1.9))[:,None]-UP*(.15*tt**1.6)[:,None];cl.append(tube(c,.024*(1-.93*tt),7))
        it.append(blob(f,.055,2));parts.append(rigid('toes'+S_,'scale',it,'foot'+S_,(.62,.50,.26)));parts.append(rigid('claws'+S_,'horn',cl,'foot'+S_,(.05,.045,.04)))
    BW=[]
    for s in(1,-1):
        t=np.linspace(0,1,12);P=h+np.c_[s*(.112-.030*t-.010*(1-t)**2),.052-.030*t+.012*np.sin(t*3),.035+.155*t];BW.append(tube(P,.020*np.sin(np.pi*(t*.86+.10))**.8+.003,9,flat=1.5,up=[s,0,0]))
    parts.append(rigid('brow','plain',BW,'head',(.13,.065,.030)))
    # gold: crown, ear drops, collar with its breast plate, two strings of beads, wing bands
    GO=[];EN=[];GM=[];RD={'neck':[],'chest':[]};a_=np.linspace(0,2*np.pi,48,endpoint=False)
    n_=nrmz(np.array([0,.90,-.48]));u_=np.array([1.,0,0]);v_=np.cross(u_,n_);v_=v_ if v_[2]>0 else -v_;cb=h+np.array([0,.028,-.030]);R0=.148;rg=lambda y,k=1.:cb+n_*y+(np.sin(a_)[:,None]*u_*.92+np.cos(a_)[:,None]*v_*1.12)*R0*k
    EN.append((np.concatenate([rg(0,1.),rg(.028,1.03),rg(.056,1.02)]),grid(48,3,True),np.stack([np.tile(a_*.16,3),np.repeat([0,.03,.06],48)],1)))
    for y in(0,.056):GO.append(tube(rg(y,1.03),.0065,6,True))
    def leafplate(P,n,w,H_,b):
        n=nrmz(n);up=nrmz(n_-n*(n_@n));sd=np.cross(up,n);t=np.linspace(0,1,14);x=np.sin(np.pi*t**.62)**.85*w;x[-1]=0;L=np.array([P+sd*a*s+up*y for s,rr in((1,range(14)),(-1,range(12,0,-1))) for a,y in((x[i],t[i]*H_) for i in rr)]);c=L.mean(0)+n*.014;V_=np.concatenate([L,lerp(L,c,.5)+n*.006,lerp(L,c,.9)]);m=len(L);b.append((V_,grid(m,3,True),np.c_[(V_-P)@sd,(V_-P)@up]));GO.append(tube(L,.0045,6,True));return P+up*H_*.40+n*.012
    for k,(q,hh,w) in enumerate(((0,.185,.048),(.62,.140,.040),(-.62,.140,.040),(1.25,.105,.034),(-1.25,.105,.034),(1.9,.075,.028),(-1.9,.075,.028))):
        p=cb+n_*.045+(np.sin(q)*u_*.92+np.cos(q)*v_*1.12)*R0*1.04;nn=np.sin(q)*u_+np.cos(q)*v_;c=leafplate(p,nn+n_*-.05,w,hh,EN);GM.append(blob(c,.0150 if k==0 else .010,2,(1,1.35,1)))
    ED=[]
    for s in(1,-1):
        c=h+np.array([s*.150,-.03,-.02]);GO.append(tube(np.array([c+[0,.05,0],c]),.006,6));ED+=[c]
        for j,rr in enumerate((.020,.028,.018)):GO.append(blob(c-[0,.030*j+.012,0],rr,2,(1,.8,1)))
        for j in range(3):GO.append(blob(c-[0,.100+.022*j,0],.010-.002*j,1))
    parts+=[rigid('crown','gold',GO,'head'),rigid('crownplate','armor',EN,'head'),rigid('crowngem','gem',GM,'head')]
    ax=nrmz(J['neck2']-J['neck']);fr=nrmz(np.array([0,-1.,0])-ax*(-ax[1]));sd_=np.array([1.,0,0]);cn=lerp(J['neck'],J['neck2'],.10);RG=lambda s,rad,drop=0:cn+ax*s+(np.sin(a_)[:,None]*sd_+np.cos(a_)[:,None]*fr)*rad[:,None]-ax*(drop*np.clip(np.cos(a_),0,1)**2.2)[:,None]+fr*(drop*.35*np.clip(np.cos(a_),0,1)**2.2)[:,None]
    o_=np.ones(48);inner=RG(.05,.275*o_);outer=RG(-.03,.330*o_,.30);md=lerp(inner,outer,.5)+fr*.015*np.clip(np.cos(a_),0,1)[:,None]
    CP=(np.concatenate([inner,md,outer]),grid(48,3,True),np.stack([np.tile(a_*.30,3),np.repeat([0,.10,.20],48)],1));parts.append(rigid('collar','armor',[CP],'neck'));tip=outer[0]
    parts.append(rigid('collargold','gold',[tube(inner,.010,6,True),tube(outer,.012,6,True)]+[blob(q,.011,1) for q in beadrow_(md,.045)],'neck'));parts.append(rigid('collargem','gem',[blob(lerp(inner[0],outer[0],.52)+fr*.03,.036,2,(1,1,1.3))]+[blob(md[i]+fr*.01,.018,2) for i in(4,8,40,44)],'neck'))
    for k,(dr,rad,sz) in enumerate(((.40,.360,.036),(.58,.380,.040))):parts.append(rigid('mala%d'%k,'rudra',[blob(q,sz*.52,1) for q in beadrow_(RG(-.05-.03*k,rad*o_,dr),sz)],'neck',(.17,.052,.026) if k==0 else (.32,.17,.07)))
    q=RG(-.08,.380*o_,.58)[0];parts.append(rigid('pendant','gold',[blob(q+fr*.02-ax*.03,.040,2,(1,1,1)),*[blob(q+fr*.02-ax*.03+(sd_*np.cos(t)+ax*np.sin(t))*.055,.016,1) for t in np.arange(8)/8*2*np.pi]],'neck'))
    for S_,s in(('L',1),('R',-1)):
        c=lerp(J['w1'+S_],J['w2'+S_],.34);d=nrmz(J['w2'+S_]-J['w1'+S_]);e1=nrmz(np.cross(d,UP));e2=np.cross(d,e1);rr=.205;R=[c+d*y+(np.cos(a_)[:,None]*e1+np.sin(a_)[:,None]*e2)*rr*k for y,k in((-.045,1.),(0,1.04),(.045,1.))];parts.append(rigid('band'+S_,'armor',[(np.concatenate(R),grid(48,3,True),np.stack([np.tile(a_*.2,3),np.repeat([0,.045,.09],48)],1))],'w1'+S_));parts.append(rigid('bandgold'+S_,'gold',[tube(R[0],.010,6,True),tube(R[2],.010,6,True)],'w1'+S_))
    # feathers
    fe=[]
    def feather(o,d,n,L,w,wt,shade,bend=.10,nn=7,kind=0,cup=.12):
        d=nrmz(np.asarray(d,float));n=np.asarray(n,float);n=nrmz(n-d*(n@d));u=np.cross(d,n);t=np.linspace(0,1,nn);x=np.array([-1,0,1.])
        V=o+d*(t*L)[:,None,None]-n*((bend*L*t**2)[:,None,None]+(cup*w*np.abs(x)[None,:,None]))+u*(x[None,:,None]*w*.5);uv=np.stack([np.tile((x+1)/2,nn)*.5+.5*kind,np.repeat(t,3)],1)
        fe.append((V.reshape(-1,3),grid(3,nn),uv,np.tile(wt,(nn*3,1)),np.tile(np.array(shade,float)*(1.),(nn*3,1)),np.tile(n,(nn*3,1)),np.repeat(t**2*.35,3)))
    one=lambda b,b2=None,k=0:np.eye(len(JN))[JN.index(b)]*(1-k)+(np.eye(len(JN))[JN.index(b2)]*k if b2 else 0);r=rng(4);DK=np.array([.25,.150,.085]);MD=np.array([.345,.195,.10]);LT=np.array([.66,.44,.24])
    for S_,s in(('L',1),('R',-1)):
        w1,w2,w3,w4=[J[f'w{i}'+S_] for i in(1,2,3,4)]
        for i in range(11):   # primaries fan from the hand
            t=i/10;o=lerp(w3,w4+[s*.32,0,-.05],t);a=lerp(.12,1.30,t**.85);d=np.array([s*np.sin(a),-.02,-np.cos(a)]);feather(o,d,[0,1,0],lerp(1.55,1.75,np.sin(t*np.pi))*(1-.12*t),.30-.06*t,one('w3'+S_,'w4'+S_,min(1,t*1.5)),DK*(1+r.normal()*.07),.10,10)
        for i in range(15):
            t=i/14;o=lerp(w2,w3,t);feather(o,[s*(.03+.10*t),-.02,-1],[0,1,0],lerp(1.12,1.45,t),.27,one('w2'+S_,'w3'+S_,sst(.7,1,t)*.5),DK*(1.05+r.normal()*.07),.10,8)
        for i in range(9):
            t=i/8;o=lerp(w1*[1,1,1]+[0,0,-.1],w2,t);feather(o,[s*.04,-.04,-1],[0,1,0],lerp(.85,1.1,t),.27,one('w1'+S_,'w2'+S_,sst(.6,1,t)*.6),MD*(.9+r.normal()*.07),.12,7)
        chain=[w1+[0,0,.05],w2+[0,0,.03],w3+[0,0,.03],w4+[s*.25,0,0]];cl=np.r_[0,np.cumsum([np.linalg.norm(chain[i+1]-chain[i]) for i in range(3)])]
        for row,(L,w,off,sh,n_) in enumerate(((.80,.20,-.06,MD*.82,34),(.52,.17,.0,MD,38),(.34,.15,.045,MD*1.18,42),(.22,.13,.08,LT*.82,46))):
            for sd in(1,-1):
                for i in range(n_):
                    x=(i+.5+r.random()*.3)/n_*cl[-1];k=min(np.searchsorted(cl,x)-1,2);k=max(k,0);t=(x-cl[k])/(cl[k+1]-cl[k]);o=lerp(chain[k],chain[k+1],t)+np.array([0,sd*(.075-.012*k*2+.012*row),off]);a=sst(.62,1.,x/cl[-1])*.95
                    B=['w1','w2','w3','w4'];feather(o,[s*np.sin(a),-.05*sd,-np.cos(a)],[0,sd,0],L*(1-.25*a),w,one(B[k]+S_,B[min(k+1,3)]+S_,sst(.55,1,t)*.7),sh*(1+r.normal()*.09)*(1 if sd>0 else .8),.10,5)
        for i in range(34):   # small feathers wrap the front of the arm
            x=(i+.5)/34*cl[-1];k=max(min(np.searchsorted(cl,x)-1,2),0);t=(x-cl[k])/(cl[k+1]-cl[k]);c0=lerp(chain[k],chain[k+1],t)-[0,0,.03];rr=np.interp(x/cl[-1],[0,.35,.7,1],[.165,.100,.066,.040])
            for an in(-1.25,-.62,0,.62,1.25):
                an=an+r.normal()*.08;nn=np.array([0,np.sin(an),np.cos(an)]);B=['w1','w2','w3','w4'];feather(c0+nn*rr*.92+[0,0,.02],[s*.30,np.sin(an)*.55,-.42 if abs(an)>.3 else -.05],nn,.20-.05*x/cl[-1],.135,one(B[k]+S_,B[min(k+1,3)]+S_,sst(.55,1,t)*.7),MD*(1.12+r.normal()*.12),.25,4,kind=1)
    for i in range(13):
        a=(i-6)/6*.62;feather(J['tail']+[np.sin(a)*.12,.02-abs(a)*.03,.12],[np.sin(a),-.03,-np.cos(a)],[a*.15,1,0],1.25-.18*abs(a),.30,one('tail'),DK*(1.1+r.normal()*.07),.06,8)
    N=normals(V,F);cand=np.nonzero(np.abs(V[:,0])<.62)[0];tr=cKDTree(V)
    pts=[];pc=cand[r.permutation(len(cand))]
    kd=None;keep=[]
    G={}
    for i in pc:
        p=V[i];rad=.045 if p[2]>1.22 else .075 if p[2]>.72 else .105
        c=tuple((p//rad).astype(int));
        if any((np.linalg.norm(q-p)<rad*.72) for dx in(-1,0,1) for dy in(-1,0,1) for dz in(-1,0,1) for q in G.get((c[0]+dx,c[1]+dy,c[2]+dz),[])):continue
        G.setdefault(c,[]).append(p);keep.append(i)
    for i in keep:
        p,n=V[i],N[i]
        he=h+np.array([0,0,.125]);hz=sst(1.22,1.34,p[2])
        if p[2]>1.50 or (p[1]<-.62) or (p[2]>1.42 and (abs(p[0])>.050 and -.02<p[1]-h[1]<.055)):continue
        d=np.array([0,-.10,-1.]);
        if p[2]>.75:d=np.array([0,-.75,-.75])
        if p[1]<-.30 and p[2]<0:d=np.array([0,-1,-.25])
        d=nrmz(d-n*(d@n)*.92);z=p[2];ruff=np.exp(-((z-.80)/.12)**2);c=lerp(MD,LT,sst(.55,.95,z)) if z>.5 else lerp(DK*1.25,MD,sst(-.8,.4,z));c=c*(1.12 if p[1]<-.05 else 1.);th=sst(-.05,-.35,n[1])*sst(.70,1.0,z);c=lerp(c,np.array([.88,.76,.58]),max(ruff*.35,th*.75)*(.6+.4*r.random()))
        L=(.24+.16*ruff-.10*sst(1.0,1.3,z))*(1-.52*hz);c=lerp(c,np.array([.50,.30,.155])*(1+.5*(p[1]<h[1]-.03)),hz);
        if hz>.5:d=np.array([np.sign(p[0])*.15*(abs(p[0])>.03),-.12,-1.]);d=nrmz(d-n*(d@n)*.95)
        feather(p-n*(.012-.010*hz),d+n*(.30+.2*ruff+.12*hz),n,L,(.155+.03*ruff-.05*sst(1.,1.3,z))*(1-.42*hz),W[i],c*(1+r.normal()*.08),.12,4,kind=1)
    o=0;VV=[];FF=[];U=[];Ws=[];C=[];Nn=[];Sw=[]
    for v,f,u,w,c,n,sw in fe:VV.append(v);FF.append(quads2tris(f)+o);U.append(u);Ws.append(w);C.append(c);Nn.append(n);Sw.append(sw);o+=len(v)
    p=Part('plumage','feather',np.concatenate(VV),np.concatenate(FF),np.concatenate(Ws),np.concatenate(U),col=np.concatenate(C),sway=np.concatenate(Sw)*.6,N=nrmz(np.concatenate(Nn)),double=True);parts.append(p);print('feathers',len(fe))
    bake_ao(parts[:-1]+[p],rays=16,dist=.5);p.ao=.62+.38*p.ao
    for q_ in parts:
        if q_.mat in('gold','armor','gem','rudra'):q_.ao=.6+.4*q_.ao
    export(OUT+'jatayu.bin',parts,np.array([J[n] for n in JN]),BN=JN,PAR=JP)
def feather_tex():
    S=512;im=np.zeros((S,2*S,4));y,x=np.mgrid[0:S,0:S];t=1-(y+.5)/S;u=((x+.5)/S-.5)*2;r=rng(2);n=np.random.default_rng(1).random((64,S))
    for k in(0,1):
        w=np.where(t<.12,.25+t*4.5,np.where(t>.80,np.sqrt(np.clip(1-((t-.80)/.20)**2,0,1)),1))*.80 if k==0 else np.sin(np.clip(t*.86+.14,0,1)*np.pi)**.55*.95
        slant=t-np.abs(u)*(.16 if k==0 else .22);strand=np.sin(slant*S*.42+np.sin(np.abs(u)*9+k)*1.2)*.5+.5;notch=noise(np.stack([slant*34,np.sign(u)*3.,0*t],-1),1.,3);edge=np.abs(u)<w*(1-.22*sst(.62,.72,notch)*(k==0))*(1-.05*strand)
        if k==1:edge=np.abs(u)<w*(1-.25*noise(np.stack([slant*50,np.sign(u)*3.,0*t],-1),1.,5)*sst(.3,1,t))
        lum=.62+.30*strand*.6+.12*notch;lum*=np.where(np.abs(u)<.022*(1.15-t),1.75,1);bar=1-.32*sst(.55,.75,np.sin(t*26+np.abs(u)*2)*.5+.5)*(k==0)*sst(1,.5,t);tip=1-.35*sst(.72,1,t)*(k==0)+.25*sst(.6,1,t)*(k==1);lum=lum*bar*tip
        im[:,k*S:(k+1)*S,:3]=np.clip(lum,0,1)[...,None];im[:,k*S:(k+1)*S,3]=edge
    Image.fromarray((im*255).astype('u1')).resize((512,256),Image.LANCZOS).save(OUT+'feather.png')
if __name__=='__main__':
    for a in sys.argv[1:]:
        if a in('deer','mule'):quad(a)
        elif a=='jatayu':jatayu();feather_tex()
