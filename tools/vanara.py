"""A seated Vanara: golden-furred monkey of the forest people, used on the peak in sarga 54."""
import sys;sys.argv=['x'];exec(open('beasts.py').read().split("\nif __name__")[0] if "\nif __name__" in open('beasts.py').read() else open('beasts.py').read())
N_=['hips','head'];pr=[];A=lambda a,b,ra,rb,bone='hips',**k:pr.append(P_(a,b,ra,rb,bone,**k))
A((0,.20,-.06),(0,.42,-.03),.165,.16);A((0,.42,-.03),(0,.66,.01),.16,.145,k=.08);A((0,.66,.0),(0,.80,.03),.10,.075)
for s in(1,-1):
    A((s*.10,.17,-.02),(s*.21,.47,.25),.095,.066);A((s*.21,.47,.25),(s*.17,.10,.27),.060,.040);A((s*.17,.055,.24),(s*.19,.035,.42),.040,.028,k=.03)
    for i in range(4):A((s*(.165+i*.018),.035,.40),(s*(.158+i*.024),.028,.465),.013,.011,k=.012)
    A((s*.14,.70,.0),(s*.25,.47,.09),.070,.048);A((s*.25,.47,.09),(s*.20,.53,.32),.045,.030);A((s*.20,.52,.32),(s*.185,.455,.385),.032,.022,k=.02)
A((0,.90,.03),(0,.94,.05),.115,.112,'head',k=.05);A((0,.86,.11),(0,.85,.175),.062,.050,'head',k=.03);A((-.045,.955,.125),(.045,.955,.125),.026,.026,'head',k=.025)
for s in(1,-1):A((s*.115,.91,.03),(s*.142,.925,.015),.030,.024,'head',k=.012);A((s*.042,.922,.150),(s*.044,.920,.158),.017,.017,'head',cut=True,k=.012);A((s*.095,.86,.06),(s*.10,.80,.05),.048,.03,'head',k=.04)
A((0,.845,.232),(0,.843,.24),.004,.004,'head',k=.01)
V,F=sculpt(pr,np.array([-.42,-.04,-.36]),np.array([.42,1.10,.56]),.011,k=.05,rel=3);W=bweights(V,pr,N_,.03)
rn=np.random.default_rng(1);n=normals(V,F);fur=np.array([.60,.40,.17]);pale=np.array([.80,.64,.38]);sk=np.array([.66,.40,.30])
from chrlib import *
q=.5+.5*np.sin(V[:,1]*160+np.sin(V[:,0]*90)*2+np.sin(V[:,2]*70));C=fur*(.84+.17*q)[:,None]
def mix(C,c,m):return C*(1-m[:,None])+np.array(c)*m[:,None]
S=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
C=mix(C,pale,S(.02,.13,V[:,2])*(V[:,1]>.3)*(V[:,1]<.72)*(np.abs(V[:,0])<.14)*.8);face=S(.098,.125,V[:,2]-np.abs(V[:,0])*.35)*S(.79,.82,V[:,1])*S(.985,.965,V[:,1]);C=mix(C,sk*(.9+.15*q.mean()),face);C=mix(C,pale*1.05,S(.79,.84,V[:,1])*(1-face)*S(.075,.115,np.abs(V[:,0]))*S(-.02,.05,V[:,2])*.8)
C=mix(C,sk*.8,((V[:,1]<.09)&(V[:,2]>.36)|(V[:,2]>.355)&(V[:,1]>.4)&(V[:,1]<.6)).astype(float)*.8);V=V+n*((rn.random(len(V))-.4)*.006*(1-face))[:,None]
parts=[Part('fur','plain',V,F,W,col=np.clip(C,0,1))]
def rig(nm,m,items,b,col=(1,1,1)):
    v,f,u=merge(items);w=np.zeros((len(v),2));w[:,b]=1;return Part(nm,m,v,f,w,u,col=np.array(col,float))
t=np.linspace(0,1,40);tl=np.c_[.10*np.sin(t*6)*t+.30*t,.14-.10*np.sin(t*3.1)+.55*np.clip(t-.45,0,1)**1.2,-.20-.55*np.sin(t*2.3)];parts.append(rig('tail','plain',[tube(tl,.022+.004*np.sin(t*70),8)],0,fur*.85))
parts.append(rig('eyes','eyeb',[(lambda ic:(ic.vertices*.0135+np.array([s*.042,.920,.146]),ic.faces,np.zeros((len(ic.vertices),2))))(trimesh.creation.icosphere(2)) for s in(1,-1)],1,(.05,.025,.01)))
a=np.linspace(0,2*np.pi,40,endpoint=False);g=[tube(np.c_[np.sin(a)*.121,.985+.012*np.cos(a*8)+0*a-.02*np.cos(a),.045+np.cos(a)*.113],.010,7,True)]
parts.append(rig('crown','gold',g,1));g=[tube(np.c_[np.sin(a)*.115,.76-.045*np.cos(a),.04+np.cos(a)*.115],.009,7,True)]
for s in(1,-1):g.append(tube(np.array([s*.198,.585,.045])+np.c_[np.cos(a)*.064,np.cos(a)*.030*s*1.,np.sin(a)*.064],.009,6,True))
parts.append(rig('gold','gold',g,0));bake_ao(parts,rays=32);J=np.array([[0,.2,0],[0,.82,.03],[0,.2,0],[0,.2,0]])
for p in parts:p.W=np.c_[p.W,np.zeros((len(p.W),2))]

export(OUT+'vanara.bin',parts,J,BN=N_+['d1','d2'],PAR=[-1,0,0,0])
