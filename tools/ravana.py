from dress import *; from skin import paint,split_face,picture; import sys,pickle,os
OUT='../web/assets/';who='ravana'
h=pickle.load(open('face/ravana.fit','rb'))[0];h.update(height=.86);H=Human(scale=1.12,**h);k_=H.scale;hd=Head(H);kx=np.array
wy=H.J[BI['spine2'],1]-.075*k_;an=H.J[BI['footL'],1];hem=an+.05;tors=lambda q:(np.abs(q[:,0])<H.J[BI['uarmL'],0]*1.0)
pic=picture('ravana',flat=.55,lift=.92);base='#%02x%02x%02x'%tuple(int(x*255) for x in pic[2].clip(0,1))
C='/tmp/ravana_cloth.pkl'
if not os.path.exists(C) or 'cloth' in sys.argv:pickle.dump(dhoti(H,wy,hem,frames=26,full=1.10),open(C,'wb'))
V,F,uv=pickle.load(open(C,'rb'));parts=[Part('lower','lower',V,F,leg_weights(H,V,F,10),uv,sway=np.clip(1-(V[:,1]-hem)/.5,0,1)**2*.3,double=True)];parts+=pleat_panel(H,(V,F),wy,length=.62)
def lite(rings,m):
    v=[[0,1.,0]]
    for i in range(rings):
        l=np.pi*(i+1)/(rings+1);v+=[[np.sin(l)*np.cos(t+i*.5),np.cos(l),np.sin(l)*np.sin(t+i*.5)] for t in np.arange(m)/m*2*np.pi]
    v.append([0,-1.,0]);v=np.array(v);o=lambda i,j:1+i*m+j%m;f=[[0,o(0,j+1),o(0,j)] for j in range(m)]+[t for i in range(rings-1) for j in range(m) for t in([o(i,j),o(i,j+1),o(i+1,j)],[o(i,j+1),o(i+1,j+1),o(i+1,j)])]+[[len(v)-1,o(rings-1,j),o(rings-1,j+1)] for j in range(m)];return v,np.array(f)
_lv,_lf=lite(2,6);_blob=blob
def blob(c,r,sub=1,sq=(1,1,1)):   # tiny beads need few triangles
    return _blob(c,r,sub,sq) if sub>1 else (_lv*np.asarray(sq)*r*1.06+c,_lf,_lv[:,:2])
def rud(P,size,seed=0,big=1):return [blob(p,size*.52) for p in P]
G=[];Gem=[];Grn=[];En=[]   # gold, red stones, green stones, engraved plates
def tup(v,f,u):return (v,quads2tris(f),u)
def chains(B):
    nx={a:b for a,b in B};seen=set();o=[]
    for a in list(nx):
        if a in seen:continue
        c=[a];seen.add(a);b=nx[a]
        while b in nx and b not in seen:c.append(b);seen.add(b);b=nx[b]
        if len(c)>8:o.append(kx(c))
    return o
def stone(p,n,r,red=1,sq=1.3):
    n=nrmz(n);u=nrmz(np.cross(UP if abs(n[1])<.9 else [1.,0,0],n));v=np.cross(n,u);a=np.linspace(0,2*np.pi,18,endpoint=False);s,f,q=blob(np.zeros(3),1.,2)
    (Gem if red else Grn).append((p+(s[:,:1]*u*r+s[:,1:2]*v*r*sq+s[:,2:]*n*r*.55),f,q));G.append(tube(p+(np.cos(a)[:,None]*u*r*1.22+np.sin(a)[:,None]*v*r*sq*1.18),r*.24,6,True))
def plate(P,n,w,h_,pts=1.,th=.006):
    """pointed plaque: a leaf shape with its tip up (or down when h_<0), engraved, with a raised rim"""
    n=nrmz(n);u=nrmz(np.cross(UP,n));v=np.cross(n,u);t=np.linspace(0,1,22);x=np.sin(np.pi*t**.62)**.85*w;x[-1]=0;y=t*h_;L=[P+u*a*s+v*b for s,rng_ in((1,range(22)),(-1,range(20,0,-1))) for a,b in((x[i],y[i]) for i in rng_)];L=kx(L);c=L.mean(0)+n*th*1.6
    rings=np.concatenate([L,lerp(L,c,.45)+n*th*.9,lerp(L,c,.8)+n*th*1.5]);m=len(L);En.append((rings,grid(m,3,True),np.c_[(rings-P)@u,(rings-P)@v]));G.append(tube(L,.0032*k_,6,True));return P+v*h_*.42+n*th*1.8
# breastplate, taken from the chest itself so that it follows the muscle
T=lambda sd:(H.J[BI['uarm'+sd]],H.J[BI['farm'+sd]]);w=WEIGHTS[:,[BI[b] for b in('spine2','chest','clavL','clavR','uarmL','uarmR','neck','spine')]].sum(1);tt=np.full(len(H.V),-1.)
for sd in 'LR':a,b=T(sd);q=((H.V-a)@(b-a))/((b-a)@(b-a));m=(H.V[:,0]*(1 if sd=='L' else -1)>abs(a[0])*.80);tt[m]=q[m]
ny=H.J[BI['neck'],1];chy=H.J[BI['chest'],1];neckline=ny+.012-np.where(H.V[:,2]>0,.02,.0)
bot=lerp(wy,ny,.40)-.035*k_*np.cos(H.V[:,0]/.17*np.pi)*(H.V[:,2]>0);ok=(w>.5)&(tt<.06)&(H.V[:,1]>bot)&(H.V[:,1]<neckline)
u,i=np.unique(H.Fb[ok[H.Fb].all(1)],return_inverse=True);Fq=i.reshape(-1,4);bv=H.V[u].copy();W=WEIGHTS[u].copy();cc=trimesh.graph.connected_component_labels(np.concatenate([Fq[:,:2],Fq[:,1:3],Fq[:,2:]]),node_count=len(bv));big=np.bincount(cc).argmax();u2,i=np.unique(Fq[(cc==big)[Fq].all(1)],return_inverse=True);bv=bv[u2];W=W[u2];Fq=i.reshape(-1,4)
B=boundary(Fq);N=normals(bv,quads2tris(Fq));bv=bv+N*.013;bv=smoothedge(bv,B,18);bv=relax(bv,Fq,5,.4);bv=pushout(H,bv,.010);N=normals(bv,quads2tris(Fq))
armor=Part('armor','armor',bv,Fq,W,np.stack([np.arctan2(bv[:,0],bv[:,2]+.02)*.20,bv[:,1]],1),double=True);Tr=[]
def on(p,o=.0):
    d=np.linalg.norm(bv-p,axis=1);j=d.argmin();return bv[j]+N[j]*o,N[j]
for c in chains(B):
    P=g1(bv[c],2,axis=0,mode='wrap');nn=nrmz(g1(N[c],2,axis=0,mode='wrap'));Tr.append(tube(P+nn*.003,.0062*k_,6,True));Tr+=[blob(q,.0042*k_,1) for q in beadrow(P+nn*.010,.014*k_)]
# ornaments fixed to the breastplate go with it when it is struck off
sv=(G[:],Gem[:],Grn[:],En[:]);G.clear();Gem.clear();Grn.clear();En.clear()
fr=lambda x,y:torso_surface(H,y,np.arctan2(x,.16))[0]
c0,_=on(kx([0,lerp(chy,ny,.42),.30]));plate(c0+[0,-.075*k_,.006],[0,.08,1],.050*k_,.150*k_);stone(c0+[0,-.012,.022],[0,.08,1],.0155*k_,1,1.4);stone(c0+[0,.052*k_,.018],[0,.1,1],.0075*k_,0,1.5)
for s_ in(1,-1):
    for j,(x,y) in enumerate(((.052,.055),(.092,.070),(.060,-.030))):q,n=on(kx([s_*x*k_,c0[1]+y*k_,.3]));stone(q+n*.004,n,.0070*k_,j%2,1.1)
for d,wd in((.085,.135),(.125,.120)):
    t=np.linspace(-1,1,40);L=kx([on(kx([x*wd*k_,c0[1]-.012-d*(1-x*x)*k_,.35]),.010)[0] for x in t]);Tr+=rud(beadrow(g1(L,1.5,axis=0),.0115*k_,False),.0115*k_)
AG=[Part('armorgold','gold',*(lambda V_,F_,U_:(V_,F_,H.wnear(V_,6,tors),U_))(*merge(Tr+G)))];AG[0].W=H.wnear(AG[0].V,6,tors)
AE=ornament(H,En[:],'armorplate','armor',tors);AR=ornament(H,Gem[:],'armorgem','gem',tors);AN=ornament(H,Grn[:],'armorgreen','green',tors)
G.clear();Gem.clear();Grn.clear();En.clear()
# shoulder plates, two layers with turned-up rims
SP=[];SG=[];SR=[]
for m,sd in((1,'L'),(-1,'R')):
    s=H.J[BI['uarm'+sd]]
    for lay,(o0,o1,up,ln) in enumerate(((-.095,.070,.104,.122),(-.02,.128,.080,.108))):
        nu,nv=15,12;U=np.linspace(-1,1,nu);v=np.linspace(0,1,nv);P=np.zeros((nv,nu,3))
        for j,t in enumerate(v):
            x=lerp(o0,o1,t);y=up-.085*t**1.7+.022*sst(.8,1,t)-(.060+.02*t)*U**2;z=U*ln*(1-.10*(1-t))-.012;P[j]=np.c_[np.full(nu,m*x)-m*.030*np.abs(U)**3*t,y,z]*k_+s
        f=grid(nu,nv);SP.append((P.reshape(-1,3),f,np.stack([np.tile(U*ln,nv),np.repeat(v*.13,nu)],1)));rim=np.concatenate([P[0],P[1:,-1],P[-1][::-1][1:],P[::-1][1:-1,0]]);SG.append(tube(rim,.0052*k_,6,True))
        if lay:stone_=P[5,nu//2];SR.append((blob(stone_+[0,.004,0],.011*k_,2,(1,.6,1.2))));SG.append(blob(P[2,nu//2]+[0,.012*k_,0],.009*k_,1,(1,1.8,1)))
def shW(p):
    L=(p.V[:,0]>0);p.W=np.zeros((len(p.V),len(BN)));
    for sd,mk in(('L',L),('R',~L)):p.W[mk,BI['clav'+sd]]=.55;p.W[mk,BI['uarm'+sd]]=.45
    return p
shp=[shW(ornament(H,SP,'pauldron','armor',rigid='chest')),shW(ornament(H,SG,'pauldrongold','gold',rigid='chest')),shW(ornament(H,SR,'pauldrongem','gem',rigid='chest'))];shp[0].double=True
# arms: armlets with a stone, tall engraved bracers
Br=[]
for m,sd in((1,'L'),(-1,'R')):
    a,b,q,hn=H.J[BI['uarm'+sd]],H.J[BI['farm'+sd]],H.J[BI['ftw'+sd]],H.J[BI['hand'+sd]];bn=['uarm'+sd,'clav'+sd];d=nrmz(b-a)
    for t,r_ in((.44,.0045),(.60,.0045)):G.append(tube(loop(H,lerp(a,b,t),d,.008,bn,44),r_*k_,6,True))
    R=[loop(H,lerp(a,b,t),d,.0065,bn,44) for t in(.44,.52,.60)];En.append((np.concatenate(R),grid(44,3,True),np.stack([np.tile(np.arange(44)/44*.36,3),np.repeat([0,.04,.08],44)],1)))
    out=nrmz(kx([m*.9,0,.45])-d*(kx([m*.9,0,.45])@d));L=loop(H,lerp(a,b,.52),d,.010,bn,44);p=L[(L@out).argmax()];pp=plate(p-UP*.038*k_,out,.030*k_,.085*k_);stone(pp+out*.004,out,.011*k_,1)
    bn=['farm'+sd,'ftw'+sd,'hand'+sd];ts=np.linspace(0,1,9);e=lerp(b,hn,.36);R=[loop(H,lerp(e,hn,t*.96),hn-b,.008+.009*sst(.35,0,t),bn,40) for t in ts];ln=np.linalg.norm(hn-e);Br.append((np.concatenate(R),grid(40,9,True),np.stack([np.tile(np.arange(40)/40*.28,9),np.repeat(ts*ln,40)],1)))
    for j,rr in((0,.0055),(2,.0035),(6,.0035),(8,.0055)):G.append(tube(R[j],rr*k_,6,True))
    f_=nrmz(hn-b);o=nrmz(kx([m*.6,.2,.8])-f_*(kx([m*.6,.2,.8])@f_))
    for t,red in((.26,1),(.70,0)):L=R[int(round(t*8))];stone(L[(L@o).argmax()]+o*.003,o,.0095*k_,red,1.5)
    G+=bangle(H,'shin'+sd,'foot'+sd,.92,.005,.005,['shin'+sd,'foot'+sd],2,.012,16)
# belt: broad band, great buckle, hanging plate and swags of beads
a=np.linspace(0,2*np.pi,96,endpoint=False);BL=lambda y,o:kx([torso_surface(H,y,t)[0]+nrmz(kx([np.sin(t),0,np.cos(t)]))*o for t in a]);ys=(-.040,-.013,.013,.040);R=[BL(wy+y*k_,.030) for y in ys];En.append((np.concatenate(R),grid(96,4,True),np.stack([np.tile(a*.17,4),np.repeat(kx(ys),96)],1)))
for y in(-.040,.040):G.append(tube(BL(wy+y*k_,.031),.0062*k_,6,True));Tb=beadrow(BL(wy+y*.72*k_,.034),.012*k_);G+=rud(Tb,.010*k_)
L=BL(wy,.034)
for j in range(6,91,7):n=nrmz((L[j]-L.mean(0))*[1,0,1]);stone(L[j],n,.0095*k_,(j//7)%2,1.1)
f0=L[0]+[0,0,.010];plate(f0-UP*.070*k_,[0,0,1],.066*k_,.150*k_);stone(f0+[0,.0,.016],[0,0,1],.021*k_,1,1.25)
for j in range(10):t=j/10*2*np.pi;G.append(blob(f0+kx([np.cos(t)*.040,np.sin(t)*.046,.012])*k_,.0052*k_,1))
z_=lambda y:front_z(np.concatenate([V,parts[1].V]),kx([0.]),kx([y]))[0]+.012
q=kx([0,wy-.10*k_,max(z_(wy-.10*k_),f0[2]-.004)]);plate(q+[0,.045*k_,0],[0,0,1],.046*k_,-.165*k_);stone(q+[0,-.010*k_,.014],[0,0,1],.0095*k_,1,1.5)
HP=np.concatenate([V,parts[1].V])
for s_ in(1,-1):
    for d,x1 in((.055,.62),(.090,.68)):
        t=np.linspace(0,1,34);th=s_*lerp(.22,x1*1.9,t);y=wy-.044*k_-d*k_*np.sin(np.pi*t)**.9;P=[]
        for tq,yq in zip(th,y):
            dr=kx([np.sin(tq),np.cos(tq)]);near=HP[np.abs(HP[:,1]-yq)<.02];cz=near[:,2].mean();pr=((near[:,[0,2]]-[0,cz])*1.);ang=np.abs((np.arctan2(pr[:,0],pr[:,1])-tq+np.pi)%(2*np.pi)-np.pi)<.12;r_=np.linalg.norm(pr[ang],axis=1).max();P.append([dr[0]*(r_+.012),yq,dr[1]*(r_+.012)+cz])
        G+=rud(beadrow(g1(kx(P),1.5,axis=0),.0100*k_,False),.0100*k_)
# chains round the neck
red=ornament(H,rud(beadrow(hang(H,.30*k_,.105*k_,.040),.0170*k_),.0170*k_,2),'beads','rudra',tors,col=kx([.30,.022,.012]));G+=rud(beadrow(hang(H,.24*k_,.090*k_,.038),.0125*k_),.0125*k_);G+=rud(beadrow(hang(H,.05*k_,.078*k_,.016),.0095*k_),.0095*k_)
P=hang(H,.30*k_,.105*k_,.040);pq=P[np.argmin(P[:,1])];stone(pq+[0,-.016,.006],[0,.1,1],.0125*k_,1,1.4)
parts+=[ornament(H,G,'gold','gold',lambda q:np.ones(len(q),bool)),ornament(H,Gem,'gems','gem'),ornament(H,Grn,'greens','green'),ornament(H,En,'engraved','armor'),ornament(H,Br,'bracers','armor'),red];parts[-3].double=parts[-2].double=True
# belt pieces should follow the hips only, bracers the arm only
for p in parts[1:]:
    if p.name in('gold','gems','greens','engraved'):
        m=(p.V[:,1]<wy+.07)&(np.abs(p.V[:,0])<.24)&(p.V[:,1]>wy-.30);p.W[m]=H.wnear(np.c_[p.V[m][:,0]*.7,np.full(m.sum(),wy),p.V[m][:,2]*.7],8,tors)
# crown: melon dome, tiers, spire, front plaques, side leaves and a sunburst ring behind the middle head
n=nrmz(kx([0,1.,-.10]));u=kx([1.,0,0]);v=np.cross(u,n);b=hd.c+n*.030*k_;a=np.linspace(0,2*np.pi,64,endpoint=False);base_=[]
for q in a:
    d=nrmz(u*np.sin(q)+v*np.cos(q)*1.);R=hd.R(d[None])[0];base_.append(R*np.sqrt(max(1-(.030*k_/R)**2,.3))+.010)
base_=g1(kx(base_),1.5,mode='wrap');v=v if v[2]>0 else -v;KG=[];KR=[];KN=[];KE=[];hh=.205*k_
pr_y=[0,.05,.16,.22,.40,.56,.62,.66,.72,.78,.83,.88,.93,1.];pr_r=[1.0,1.03,1.03,1.06,1.05,.80,.62,.66,.46,.30,.36,.17,.11,.012]
yy=np.linspace(0,1,46);pf=np.interp(yy,pr_y,pr_r);P=kx([b+n*(y*hh)+(u*np.sin(q)+v*np.cos(q))*base_[i]*p_*(1+.035*np.abs(np.sin(q*9))*(.24<y<.58)) for y,p_ in zip(yy,pf) for i,q in enumerate(a)]);KE.append((P,grid(64,46,True),np.stack([np.tile(a*.10,46),np.repeat(yy*.22,64)],1)))
ringat=lambda y,k=1.:b+n*(y*hh)+(np.sin(a)[:,None]*u+np.cos(a)[:,None]*v)*(base_*np.interp(y,pr_y,pr_r)*k)[:,None]
for y,s in((.0,.0050),(.18,.0045),(.60,.0045),(.64,.004),(.81,.004)):KG.append(tube(ringat(y,1.03),s*k_,6,True))
for j,q in enumerate(beadrow(ringat(.09,1.035),.0125*k_)):KR.append(blob(q,.0048*k_,1)) if j%2 else KG.append(blob(q,.0042*k_,1))
for q in beadrow(ringat(.22,1.05),.012*k_):KG.append(blob(q,.0045*k_,1))
_g,_r,_n,_e=G[:],Gem[:],Grn[:],En[:];G.clear();Gem.clear();Grn.clear();En.clear()
f=ringat(0,1.06)[0];pp=plate(f-n*.012*k_,nrmz(v+n*.05),.036*k_,.150*k_);stone(pp+v*.006+n*.004,v,.0125*k_,1,1.6);stone(f+n*.018*k_+v*.012,v,.0070*k_,0,1.2);stone(f+n*.112*k_+v*.004,v,.0055*k_,0,1.4)
for s_ in(1,-1):
    for q0,h_,w_ in((.62*np.pi/2,.082,.018),(np.pi/2*1.02,.125,.024)):
        i=int(((s_*q0)%(2*np.pi))/(2*np.pi)*64);p=ringat(0,1.06)[i];nn=nrmz((p-b)-n*((p-b)@n));pp=plate(p-n*.030*k_*(q0>1.2),nn,w_*k_,h_*k_);stone(pp+nn*.004,nn,.0060*k_,q0>1.2,1.8)
def earhoop(sd):
    c=lobe(H,sd);t=np.linspace(0,2*np.pi,30,endpoint=False);G.append(tube(c+np.c_[0*t+sd*.004,np.cos(t)*.0225*k_-.0205*k_,np.sin(t)*.0185*k_],(.0030+.0030*(1-np.cos(t))*.5)*k_,8,True));G.append(blob(c-[0,.046*k_,0],.0045*k_,1))
earhoop(1);earhoop(-1);cb_,cn_,cu_,cv_=b.copy(),n.copy(),u.copy(),v.copy();LG=G[:2];LR=Gem[:1];KE_=En[:1];G_ear=G[-4:];KG+=G;KR+=Gem;KN+=Grn;KE+=En;G.clear();Gem.clear();Grn.clear();En.clear()
crown=[ornament(H,KG,'crown','gold',rigid='head'),ornament(H,KR,'crowngem','gem',rigid='head'),ornament(H,KN,'crowngreen','green',rigid='head'),ornament(H,KE,'crownplate','armor',rigid='head')];crown[3].double=True
hc0=b+n*(.52*hh)-v*.035*k_;t=np.linspace(-2.45,2.45,70);r0=.128*k_;HG=[];HR=[];pt=lambda q,r:hc0+u*np.sin(q)*r+n*np.cos(q)*r
HG+=[tube(kx([pt(q,r0*z) for q in t]),.0050*k_,6) for z in(1.,1.17)];HE=[(np.concatenate([kx([pt(q,r0*z)+v*.001 for q in t]) for z in(1.,1.17)]),grid(70,2),np.stack([np.tile(t*.13,2),np.repeat([0,.02],70)],1))]
for q in np.linspace(-2.4,2.4,23):
    p0,p1=pt(q-.070,r0*1.18),pt(q+.070,r0*1.18);tip=pt(q,r0*1.40);md=pt(q,r0*1.25);HG.append((kx([p0,p1,tip,md+v*.008*k_,md-v*.004*k_]),kx([[0,3,2],[3,1,2],[0,1,3],[0,2,4],[4,2,1],[0,4,1]]),np.zeros((5,2))));HR.append(blob(md+v*.008*k_,.0052*k_,1,(1,1,1)))
halo=[ornament(H,HG,'halo','gold',rigid='head'),ornament(H,HE,'haloplate','armor',rigid='head'),ornament(H,HR,'halogem','gem',rigid='head')];halo[1].double=True
# hair and the great moustache
col=(.040,.030,.028);r=rng(21);it=[];ti=[];ec=hd.c;ro=hd.roots(900,9,-.002,.12);rel=(ro-ec)/k_;ro=ro[(rel[:,2]<.004)&(rel[:,1]<.030)];ro=ro[r.permutation(len(ro))[:92]]
for p in ro:
    q=r.random(3);Q,rad,t=fallpath(H,hd,p,.24*k_*(.75+.45*r.random()),q,.008+.020*r.random(),n=20,wave=1.25,front=(-.2+.9*r.random()) if (p-ec)[2]/k_>-.05 else None);aa=q[2]*6;tn=np.cross(UP,rad);oo=rad*np.cos(aa)+tn*np.sin(aa)
    it.append(ribbon(Q+oo*(.0045*np.minimum(t*4,1))[:,None],nrmz(rad+oo*.45),(.032+.010*q[1])*np.minimum(.75+t,1.)*(1-.5*t**3),len(it)));ti.append(np.repeat(t,3))
it_l=it[::3];Vv=np.concatenate([x[0] for x in it]);tt_=np.concatenate(ti);arm=[BI[b_+S_] for b_ in('uarm','farm','ftw','hand') for S_ in 'LR'];W=H.wnear(Vv,8);W[:,arm]=0;W=W/np.maximum(W.sum(1,keepdims=True),1e-6);hW=np.zeros_like(W);hW[:,BI['head']]=1;f=sst(.35,.95,tt_)[:,None]*.85;W=hW*(1-f)+W*f;hair=[cards(H,it,'long',col,.2,5,W=W/W.sum(1,keepdims=True),sway=tt_**1.6*.45)]
hair.append(finehair(H,hd,hd.c+kx([0,-.06,-.115])*k_,360,21,col,.0022,.05,via=backward(hd)))
e=hd.e;ml=(H.V[H.J.shape[0]*0:]);it=[];base_p=[]
mid=H.V[np.unique(H.Fb)];mm=mid[(np.abs(mid[:,0])<.006*k_)&(mid[:,1]<e[1]-.058*k_)&(mid[:,1]>e[1]-.074*k_)];z0=mm[:,2].max()
for s_ in(1,-1):
    for j in range(64):
        q=r.random(4);t=np.linspace(0,1,15);x0=.002+.016*q[0];y0=-.0665-.0045*(q[1]-.5)*2
        # out over the lip, down past the corner of the mouth, then up into a curl
        x=np.interp(t,[0,.25,.5,.72,.88,1.],[x0,.020,.040,.060,.070,.066]);y=np.interp(t,[0,.25,.5,.72,.88,1.],[y0,-.0690,-.0770,-.0800,-.0700,-.0620]);x=g1(x,1.1,mode='nearest');y=g1(y,1.1,mode='nearest')
        spread=np.interp(t,[0,.3,.6,1],[.0050,.0068,.0042,.0004]);y=y+(q[2]-.5)*2*spread;pr=(q[3])*np.interp(t,[0,.3,.7,1],[.0060,.0085,.0050,.0008])
        P=np.c_[s_*x,y,0*x]*k_+[0,e[1],0];d,i=cKDTree(mid[mid[:,2]>e[2]-.06*k_][:,:2]).query(P[:,:2],4);zz=mid[mid[:,2]>e[2]-.06*k_][i][...,2].mean(1);zz=np.maximum(zz,z0-.030*k_*np.clip((np.abs(P[:,0])/k_-.02)/.05,0,1)**1.4);P[:,2]=g1(zz,1.4,mode='nearest')+.0035*k_+pr*k_
        it.append(ribbon(P,np.tile(nrmz(kx([s_*.25,.35,1.])),(15,1)),.0062*k_*np.interp(t,[0,.2,.7,1],[.7,1.,.8,.25]),len(it)))
it_m=[ (x[0],x[1],x[2],x[3]) for x in it];mo=cards(H,it,'beard',(.030,.022,.020),.2,3);mo.W=H.wnear(np.tile(kx([[0,e[1]-.060*k_,z0]]),(len(mo.V),1)),6);hair.append(mo)
# cape
n_,m_=46,33;t=np.linspace(0,1,n_);uu=np.linspace(-1,1,m_);top=H.J[BI['neck'],1]+.030*k_;zb=torso_surface(H,H.J[BI['chest'],1],np.pi)[0][2];wd=np.interp(t,[0,.12,1],[.150,.215,.43])*k_;L_=top-.10
X=uu[None]*wd[:,None];Y=top-L_*t[:,None]-.030*k_*np.abs(uu)[None]**2*(1-t[:,None])**6;fold=np.cos(uu*np.pi*4.2)[None]*(.010+.050*t[:,None]);Z=zb-.045*k_-.13*t[:,None]**1.3+fold+.075*k_*np.abs(uu)[None]**2.2*np.exp(-t[:,None]*7)+.05*np.abs(uu)[None]**2*t[:,None]
CV=np.stack([X,Y,Z],-1).reshape(-1,3);CF=grid(m_,n_);CW=np.zeros((len(CV),len(BN)));tq=np.repeat(t,m_);k=sst(.05,.75,tq);CW[:,BI['chest']]=1-k*.75;CW[:,BI['hips']]=k*.75
ed_=np.minimum((1-np.abs(np.tile(uu,n_)))*np.repeat(wd,m_),(1-tq)*L_);cape=Part('cape','cape',CV,CF,CW,np.stack([np.tile(uu*.4,n_)+tq*1.3,ed_],1),sway=tq**1.3*.85,double=True)
parts+=crown+halo+hair+[cape]+shp+AG+[AE,AR,AN]
top_=wy-.05;b=cut(H.body(),H,lambda q:(q[:,1]<top_)&(q[:,1]>hem+.02)&(np.abs(q[:,0])<.30*k_))
lash=[H.helper(['helper-%s-eyelashes-%d'%(s,k)],'lash') for s in 'lr' for k in(2,)];teeth=H.helper(['helper-upper-teeth','helper-lower-teeth'],'teeth')
parts=[b,*H.eyes(),*lash,teeth]+parts+[armor];bake_ao(parts,rays=24)
for p in parts:
    if p.mat in('gold','armor','gem','green','rudra'):p.ao=.55+.45*p.ao
m=(b.V[:,1]>wy+.02)&(b.V[:,1]<H.J[BI['neck'],1]+.02);b.ao[m]=np.maximum(b.ao[m],.80)   # his chest is seen bare in his own court and after the armour is broken
x=cut(H.body('xhead'),H,lambda q:np.zeros(len(q),bool));hw=x.W[:,[BI['head'],BI['jaw'],BI['neck'],BI['eyeL'],BI['eyeR']]].sum(1);x.sub((hw[x.F]>.22).all(1));n_=H.J[BI['neck'],1];f_=sst(n_+.055*k_,n_-.03*k_,x.V[:,1])[:,None] if False else np.clip((n_+.055*k_-x.V[:,1])/(.085*k_),0,1)[:,None];x.V=x.V*[1,1,1]-f_*(x.V*[.38,0,0]+kx([0,.085,.045])*k_);x.ao=np.minimum(1,.35+.65*sst(H.J[BI['neck'],1]-.01,H.J[BI['neck'],1]+.10,x.V[:,1]));x.morphs={}
for S_ in 'LR':
    y=H.body('xarm'+S_);aw=y.W[:,[BI[b_+S_] for b_ in('uarm','farm','ftw','hand')]+[BI[f'f{f}{k}{S_}'] for f in range(1,6) for k in(1,2,3)]].sum(1);y.sub((aw[y.F]>.45).all(1));y.morphs={};y.ao[:]=.9;parts.append(y)
parts+=[x,split_face(x,'xface')]
# lighter crown, moustache and hair for the nine other heads
P=kx([cb_+cn_*(y*hh)+(cu_*np.sin(q)+cv_*np.cos(q))*np.interp(q,np.linspace(0,2*np.pi,64,endpoint=False),base_)*np.interp(y,pr_y,pr_r)*(1+.035*np.abs(np.sin(q*9))*(.24<y<.58)) for y in np.r_[0,.05,.16,.22,.32,.42,.50,.56,.62,.66,.72,.78,.83,.88,.95,1.] for q in np.arange(36)/36*2*np.pi*.9999]);LC=[ornament(H,[(P,grid(36,16,True),np.stack([np.tile(np.arange(36)/36*.63,16),np.repeat(np.linspace(0,.22,16),36)],1))]+KE_[:1],'lcrownplate','armor',rigid='head'),ornament(H,LG+KG[:2]+G_ear,'lcrown','gold',rigid='head'),ornament(H,LR,'lcrowngem','gem',rigid='head')];LC[0].double=True;[p.ao.__setitem__(slice(None),.9) if getattr(p,'ao',None) is not None else setattr(p,'ao',np.full(len(p.V),.9)) for p in LC]
lm=cards(H,[(v_,f_,u_,q_) for v_,f_,u_,q_ in it_m[::3]],'lbeard',(.030,.022,.020),.2,3,W=None);lm.ao=np.full(len(lm.V),.9);lf_=finehair(H,hd,hd.c+kx([0,-.06,-.115])*k_,95,21,col,.0022,.05,via=backward(hd));lf_.name='lfine';lf_.V=lf_.V;lf_.ao=np.full(len(lf_.V),.85);ll=cards(H,[(v_+(v_-kx([0,0,hd.c[2]]))*[-.10,0,0],f_,u_,q_) for v_,f_,u_,q_ in it_l],'llong',col,.2,5,W=None);ll.ao=np.full(len(ll.V),.8);parts+=LC+[lm,lf_,ll]
if 'nopaint' not in sys.argv:paint(H,b,OUT+who,size=1024,male=True,scalp=(.05,.04,.036),base=base,pic=pic,lip='#6a3a34',red='#8a3d2c',dark='#2a1812',vein=.6,kohl=.7,stubble=.0,scars=5,pictop=.052)
parts.append(split_face(b));print({p.name:len(quads2tris(p.F)) for p in parts})
export(OUT+who+'.bin',parts,H.J)
