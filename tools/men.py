from wear import *; from skin import paint,split_face,picture; import sys,pickle,os
from dress import *
OUT='../web/assets/';who=sys.argv[1]
CFG=dict(
 rama=dict(fit='rama',lift=1.25,skin=dict(lip='#7a5560',red='#7d6470',dark='#2c2e40',stubble=.0,vein=.5),tint=(.90,1.0,1.15),hair=(.105,.064,.046),seed=3,hide=1,ear='beads',leaf=1),
 lakshmana=dict(fit='laksh',lift=1.18,skin=dict(lip='#955048',red='#a84d33',dark='#553020',stubble=.10,vein=.5),tint=(1.02,1.09,1.08),hair=(.115,.066,.042),seed=8,hide=0,ear='jhumka',leaf=0))
def tone(p,t):
    s=p.max(-1,keepdims=True)-p.min(-1,keepdims=True);redd=np.clip((p[...,:1]-p[...,2:3])*9,0,1);return 1+(np.array(t)-1)*(1-redd)   # leave the red mark alone
c=CFG[who];h=pickle.load(open(f'face/{c["fit"]}.fit','rb'))[0];H=Human(**h);hd=Head(H);wy=H.J[BI['spine2'],1]-.085;an=H.J[BI['footL'],1]
pic=picture(c['fit'],lift=c['lift']);pic=(np.clip(pic[0]*tone(pic[0],c['tint']),0,1),pic[1],pic[2]*np.array(c['tint']));base='#%02x%02x%02x'%tuple(int(x*255) for x in pic[2].clip(0,1))
C=f'/tmp/{who}_cloth.pkl'
if not os.path.exists(C) or 'cloth' in sys.argv:pickle.dump(dhoti(H,wy,an+.075,frames=26),open(C,'wb'))
V,F,uv=pickle.load(open(C,'rb'));tors=lambda q:(np.abs(q[:,0])<H.J[BI['uarmL'],0]*1.0);hem=an+.075
parts=[Part('lower','lower',V,F,leg_weights(H,V,F,10),uv,sway=np.clip(1-(V[:,1]-hem)/.5,0,1)**2*.3,double=True)]
parts+=pleat_panel(H,(V,F),wy,length=.46 if c['hide'] else .50)
parts+=hipwrap(H,(np.concatenate([V,parts[-1].V]),F),wy,fur=c['hide'])
parts+=waistsash(H,wy,side=1)
if c['hide']:parts+=torso_hide(H,wy)
parts+=strap(H,wy)+quiver(H,1 if False else -1)
bd=beads(H);parts+=bd
parts+=thread(H,wy)
parts+=ears(H,c['ear'])
parts+=longhair(H,hd,c['hair'],seed=c['seed'],leaf=c['leaf'])
top_=wy-.05;b=cut(H.body(),H,lambda q:(q[:,1]<top_)&(q[:,1]>hem+.015)&(np.abs(q[:,0])<.27))
lash=[H.helper(['helper-%s-eyelashes-%d'%(s,k)],'lash') for s in 'lr' for k in(2,)];teeth=H.helper(['helper-upper-teeth','helper-lower-teeth'],'teeth')
parts=[b,*H.eyes(),*lash,teeth]+parts;bake_ao(parts,rays=32)
if c['hide']:m=b.V[:,1]>wy+.02;b.ao[m]=np.maximum(b.ao[m],.80-.35*sst(H.J[BI['neck'],1]-.01,H.J[BI['neck'],1]+.06,b.V[m,1]))   # the skin is bare in the scene where he is a boy, without the hide
if 'nopaint' not in sys.argv:paint(H,b,OUT+who,size=1024,male=True,scalp=np.array(c['hair'])**.6*.45,base=base,pic=pic,**c['skin'])
parts.append(split_face(b))
print('triangles',{p.name:len(quads2tris(p.F)) for p in parts},sum(len(quads2tris(p.F)) for p in parts))
export(OUT+who+'.bin',parts,H.J)
