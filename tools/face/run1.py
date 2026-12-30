from fit import *
import runpy
BASE=dict(rama=dict(gender='male',age=25,muscle=.80,weight=.46,height=.66,prop=1,race=(.08,.17,.75),detail={'torso/torso-vshape-incr':.45,'torso/torso-muscle-pectoral-incr':.3,'stomach/stomach-tone-incr':.7,'torso/torso-scale-horiz-incr':.15,'neck/neck-scale-horiz-incr':.15}),
 laksh=dict(gender='male',age=24,muscle=.74,weight=.42,height=.61,prop=1,race=(.05,.2,.75),detail={'torso/torso-vshape-incr':.35,'stomach/stomach-tone-incr':.7,'torso/torso-muscle-pectoral-incr':.15,'neck/neck-scale-horiz-incr':.15}),
 sita=dict(gender='female',age=22,muscle=.45,weight=.46,height=.5,prop=1,race=(.05,.25,.70),cup=.55,firm=.8,detail={}),
 ravana=dict(gender='male',age=38,muscle=.96,weight=.58,height=.86,prop=.9,race=(.12,.13,.75),detail={'torso/torso-vshape-incr':.5,'torso/torso-muscle-pectoral-incr':.5,'neck/neck-scale-horiz-incr':.5,'stomach/stomach-tone-incr':.8}))
PIC=dict(ravana='1c7f7dee')
for i in range(9):BASE[f'rk{i}']=dict(BASE['ravana'],age=(38,38,38,40,42,38,38,38,38)[i]);PIC[f'rk{i}']='1c7f7dee'
BASE['hanu']=dict(gender='male',age=32,muscle=1.,weight=.60,height=.62,prop=.9,race=(.25,.10,.65),detail={'torso/torso-vshape-incr':.6,'torso/torso-muscle-pectoral-incr':.5,'neck/neck-scale-horiz-incr':.4,'stomach/stomach-tone-incr':.8});PIC['hanu']='9a292a70'
EAR=dict(ravana=((1261,358),(1266,412)),rama=((947,375),(958.5,438)),laksh=((1472,487),(1485,541)),sita=((443,524),(467,560)))
EXP=dict(hanu=(),rama=('smile',),laksh=('bd',),sita=('open','smile','bu','pr'),ravana=('open','bd','el'))
for i in range(9):EXP[f'rk{i}']=('open','bd','el')
for who in sys.argv[1:]:
    b=BASE[who];H=Human(**b);L=np.load(F_+who+'.npy');det,p,ex=fit(H,L,b['gender']=='male',EXP[who],ears=EAR.get(who),mouth=3.5 if who=='sita' else 1.);
    b2=dict(b,detail={**b['detail'],**{k:float(v) for k,v in det.items()}});H2=Human(**b2);pickle.dump((b2,p,ex,(H.J[BI['eyeL']]+H.J[BI['eyeR']])/2),open(F_+who+'.fit','wb'))
    # overlay: fitted head next to the picture
    im=np.asarray(Image.open(glob.glob(f'/mnt/user-data/uploads/{PIC.get(who,"3944707a")}*')[0]).convert('RGB'));x0,y0=L[:,:2].min(0)-90;x1,y1=L[:,:2].max(0)+90;x0,y0,x1,y1=map(int,(x0,y0,x1,y1));k=3
    ey=(H.J[BI['eyeL']]+H.J[BI['eyeR']])/2;R=rot(*p[:3]);tex=np.full((8,8,3),(150,140,135),'u1');s=p[3]*k;t=np.array([(p[4]-x0)*k,(-p[5]-y0)*k])-np.array([(R@ey)[0]*s,-(R@ey)[1]*s])
    V=H2.V+sum(target(EXPR+f)*w*S for e,w in ex.items() for f in EX[e]);o,_,tid,_,_=render(V,R,s,t,((x1-x0)*k,(y1-y0)*k),tex);c=np.asarray(Image.fromarray(im[y0:y1,x0:x1]).resize(((x1-x0)*k,(y1-y0)*k),3)).astype(float);o[tid<0]=c[tid<0]
    Image.fromarray(np.concatenate([c,o,(c+o)/2],1).astype('u1')).save(F_+who+'_fit.png')
