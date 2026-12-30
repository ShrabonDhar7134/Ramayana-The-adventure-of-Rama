// Fabric, metal, hair and hide materials. All patterns are computed in the shader, so there are no texture downloads.
import * as T from 'three';
import { patch, skinMat, eyeMat, lashMat } from './character.js';
const inject = (m, key, color, normal = '') => {
  const prev = m.onBeforeCompile;
  m.onBeforeCompile = (s) => { prev(s);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vU;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvU=uv;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vU;').replace('#include <color_fragment>', `#include <color_fragment>\nfloat gMetal=0.,gRough=0.;{${color}}`)
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor=mix(metalnessFactor,1.,gMetal);roughnessFactor=mix(roughnessFactor,.34,gMetal)+gRough;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n{${normal}}`);
  };
  const k = m.customProgramCacheKey(); m.customProgramCacheKey = () => k + key; return m;
};
const WEAVE = (f, a) => `vec2 w=vU*${f.toFixed(1)}; float fw=1.-smoothstep(.25,.9,length(fwidth(w))); vec3 dp=normalize(dFdx(vViewPosition)+1e-6),dq=normalize(dFdy(vViewPosition)+1e-6);
  normal=normalize(normal+fw*${a.toFixed(3)}*(dp*sin(w.x*6.283)*step(0.,sin(w.y*3.1416))+dq*sin(w.y*6.283)));`;
export function silk({ base = [.74, .30, .035], deep = [.50, .16, .015], border = [.42, .03, .02], gold = [1., .68, .28], w = .07, rough = .48, axis = 'y', motif = 1 } = {}) {
  const v = a => `vec3(${a.map(x => x.toFixed(3)).join(',')})`;
  return inject(patch(new T.MeshPhysicalMaterial({ side: T.DoubleSide, roughness: rough, sheen: .6, sheenRoughness: .45, sheenColor: new T.Color(...base).multiplyScalar(.8) }), { cloth: 1 }), 'silk' + base + border + w + axis + motif, `
    float e=vU.${axis}, u=vU.${axis === 'y' ? 'x' : 'y'}; vec3 c=mix(${v(deep)},${v(base)},.55+.45*vn(vec3(vU*30.,1.)));
    float bd=smoothstep(${w.toFixed(3)}+.002,${w.toFixed(3)}-.002,e); vec3 bc=${v(border)};
    float ln=smoothstep(.0035,.002,abs(e-${w.toFixed(3)}))+smoothstep(.003,.0015,abs(e-${(w * .82).toFixed(3)}))+smoothstep(.004,.002,abs(e-.006));
    vec2 q=vec2(fract(u*22.)-.5,(e/${w.toFixed(3)}-.44)*1.2); float d=abs(q.x)+abs(q.y); float mo=smoothstep(.40,.36,d)*smoothstep(.20,.24,d)+smoothstep(.10,.07,length(q));
    vec2 g=vec2(u*9.,e*9.); g.x+=.5*mod(floor(g.y),2.); vec2 h=fract(g)-.5; float bt=smoothstep(.085,.06,abs(h.x)+abs(h.y)*.7)*(1.-bd)*${motif.toFixed(1)};
    c=mix(c,bc,bd); float gl=clamp(ln+mo*bd+bt,0.,1.); c=mix(c,${v(gold)}*.85,gl); gMetal=gl*.85; diffuseColor.rgb*=c;`, WEAVE(700, .10));
}
export function bark({ base = [.20, .095, .036], deep = [.095, .042, .017], edge = [.27, .14, .055] } = {}) {
  const v = a => `vec3(${a.map(x => x.toFixed(3)).join(',')})`;
  return inject(patch(new T.MeshStandardMaterial({ side: T.DoubleSide, roughness: .92 }), { cloth: 1 }), 'bark' + base, `
    float f=vn(vec3(vU.x*90.,vU.y*9.,1.))*.5+vn(vec3(vU.x*260.,vU.y*22.,4.))*.35+vn(vec3(vU*14.,2.))*.4; vec3 c=mix(${v(deep)},${v(base)},smoothstep(.1,1.15,f));
    float lat=smoothstep(.62,.8,vn(vec3(vU.x*60.+vU.y*25.,vU.y*60.,6.))); c=mix(c,${v(edge)},lat*.2); c*=mix(.62,1.,smoothstep(.0,.03,vU.y)); diffuseColor.rgb*=c;`,
    `float a=vn(vec3(vU.x*160.,vU.y*14.,1.)),b=vn(vec3(vU.x*160.+.25,vU.y*14.,1.)); normal=normalize(normal+normalize(dFdx(vViewPosition)+1e-6)*(a-b)*1.1*(1.-smoothstep(.3,1.2,fwidth(vU.x*160.))));`);
}
export function hide({ base = [.24, .085, .026], dark = [.07, .027, .012], spot = [.62, .45, .27], spots = 1 } = {}) {
  const v = a => `vec3(${a.map(x => x.toFixed(3)).join(',')})`;
  return inject(patch(new T.MeshStandardMaterial({ side: T.DoubleSide, roughness: .85 }), { cloth: 1 }), 'hide' + base + spots, `
    float f=vn(vec3(vU.x*70.,vU.y*420.,1.))*.55+vn(vec3(vU.x*30.,vU.y*190.,3.))*.45; vec3 c=mix(${v(dark)},${v(base)},.35+.65*f); float m=abs(vU.y-.12)/.12; c=mix(${v(dark)},c,smoothstep(.0,.35,m)); c=mix(c,${v(spot)},smoothstep(.72,1.05,m)*.55);
    vec2 g=vU*17.; vec2 i=floor(g),h=fract(g)-.5; vec2 o=vec2(h13(vec3(i,1.)),h13(vec3(i,2.)))-.5; float s=smoothstep(.24,.13,length(h-o*.4))*step(.35,h13(vec3(i,3.)))*smoothstep(.12,.3,m)*${spots.toFixed(1)}; c=mix(c,${v(spot)},s*.8); diffuseColor.rgb*=c;`,
    `float a=vn(vec3(vU.x*70.,vU.y*420.,1.)),b=vn(vec3(vU.x*70.,vU.y*420.+.4,1.)); normal=normalize(normal+normalize(dFdy(vViewPosition)+1e-6)*(a-b)*.9*(1.-smoothstep(.3,1.2,fwidth(vU.y*420.))));`);
}
// Plain woven cotton: soft folds of colour, a faint slub, and two thin woven lines above the hem.
export function cotton({ base = [.47, .150, .014], deep = [.25, .060, .006], line = [.28, .06, .010], hem = .035 } = {}) {
  const v = a => `vec3(${a.map(x => x.toFixed(3)).join(',')})`;
  return inject(patch(new T.MeshPhysicalMaterial({ side: T.DoubleSide, roughness: .86, sheen: .35, sheenRoughness: .6, sheenColor: new T.Color(...base).multiplyScalar(.6) }), { cloth: 1 }), 'cot' + base + hem, `
    float f=vn(vec3(vU.x*7.,vU.y*5.,1.))*.6+vn(vec3(vU.x*31.,vU.y*12.,2.))*.4, slub=vn(vec3(vU.x*420.,vU.y*26.,3.))*.5+vn(vec3(vU.x*24.,vU.y*420.,4.))*.5;
    vec3 c=mix(${v(deep)},${v(base)},smoothstep(-.05,.85,f))*(.86+.28*slub); float y=vU.y; float h=${hem.toFixed(3)};
    float l=smoothstep(.0030,.0018,abs(y-h))+smoothstep(.0030,.0018,abs(y-h*.55)); float dots=smoothstep(.0045,.0025,length(vec2((fract(vU.x*70.)-.5)/70.,y-h*.78))); c=mix(c,${v(line)},clamp(l+dots,0.,1.)*.75); diffuseColor.rgb*=c;`, WEAVE(420, .16));
}
// Spotted deer or cat hide: short fur in the shader, dark rosettes along the back, pale at the torn edge.
export function fur({ base = [.36, .155, .040], pale = [.56, .37, .20], spot = [.050, .022, .010] } = {}) {
  const v = a => `vec3(${a.map(x => x.toFixed(3)).join(',')})`;
  return inject(patch(new T.MeshStandardMaterial({ side: T.DoubleSide, roughness: .9 }), { cloth: 1 }), 'fur' + base, `
    vec2 p=vU; float hr=vn(vec3(p.x*430.,p.y*62.,1.))*.6+vn(vec3(p.x*190.,p.y*30.,2.))*.4, big=vn(vec3(p*5.,3.)); vec3 c=mix(${v(base)},${v(pale)},smoothstep(.45,.95,big)*.6)*(.62+.72*hr);
    vec2 g=(p+.010*(vec2(vn(vec3(p*22.,7.)),vn(vec3(p*22.,8.)))-.5))*vec2(47.,33.); g.x+=.5*mod(floor(g.y),2.); vec2 i=floor(g),h=fract(g)-.5; vec2 o=vec2(h13(vec3(i,1.)),h13(vec3(i,2.)))-.5; float r=.22+.16*h13(vec3(i,3.)); vec2 q=(h-o*.36)*vec2(1.25,.85); float s=smoothstep(r,r-.10,length(q)+.16*(hr-.5)+.26*(vn(vec3(p*70.,5.))-.5))*step(.16,h13(vec3(i,6.)));
    c=mix(c,${v(spot)}*(.6+.9*hr),s*.86); diffuseColor.rgb*=c;`,
    `float a=vn(vec3(vU.x*430.,vU.y*62.,1.)),b=vn(vec3(vU.x*430.+.5,vU.y*62.,1.)); normal=normalize(normal+normalize(dFdx(vViewPosition)+1e-6)*(a-b)*1.1*(1.-smoothstep(.3,1.2,fwidth(vU.x*430.))));`);
}
// Woven gold border: scrolling flowers between two bright lines; vU.x runs along it in metres, vU.y across it.
export const zari = ({ base = [.30, .060, .012], gold = [.80, .47, .13] } = {}) => { const v = a => `vec3(${a.map(x => x.toFixed(3)).join(',')})`; return inject(patch(new T.MeshStandardMaterial({ roughness: .55, side: T.DoubleSide }), { cloth: 1 }), 'zari' + base, `
  float y=vU.y,x=vU.x*26.; float ln=smoothstep(.035,.02,abs(y-.07))+smoothstep(.035,.02,abs(y-.93))+smoothstep(.02,.01,abs(y-.17))+smoothstep(.02,.01,abs(y-.83)); vec2 q=vec2(fract(x)-.5,(y-.5)*1.3); float r=length(q),a=atan(q.y,q.x);
  float fl=smoothstep(.05,.0,abs(r-(.21+.07*cos(a*6.)))-.025)+smoothstep(.09,.06,r); vec2 e=vec2(fract(x+.5)-.5,(y-.5)*1.3); fl+=smoothstep(.13,.10,abs(e.x)*1.5+abs(e.y)*.6)*smoothstep(.04,.07,abs(e.x)*1.5+abs(e.y)*.6); float g=clamp(ln+fl,0.,1.)*.8+.2;
  g*=.75+.35*vn(vec3(vU.x*900.,y*50.,1.)); diffuseColor.rgb*=mix(${v(base)},${v(gold)},g); gMetal=g*.55;`); };
export const petal = () => inject(patch(new T.MeshStandardMaterial({ roughness: .7, side: T.DoubleSide })), 'pet', `diffuseColor.rgb*=mix(vec3(.72,.80,.55),vec3(1.),smoothstep(.0,.6,vU.x));`);
// Rudraksha seeds: furrowed brown berries with a soft polish.
export const rudra = () => inject(patch(new T.MeshStandardMaterial({ roughness: .5 })), 'rud', `float a=vn(vOP*520.),b=vn(vOP*1300.);diffuseColor.rgb*=.45+.75*a+.35*b;gRough=.25*(1.-a);`);
export const leaf = () => patch(new T.MeshStandardMaterial({ color: 0x3f7d1c, roughness: .55, side: T.DoubleSide }));
export const vane = () => inject(patch(new T.MeshStandardMaterial({ roughness: .8, side: T.DoubleSide })), 'fea', `float b=vn(vec3((vU.x*1.-vU.y*.22)*46.,vU.y*2.,1.));diffuseColor.rgb*=mix(.62,1.05,b)*(vU.y<.05?.6:1.);`);
export const wood = () => inject(patch(new T.MeshStandardMaterial({ roughness: .6 })), 'wood', `float r=vn(vec3(vU.x*9.,vU.y*7.,1.))*.5+vn(vec3(vU.x*30.,vU.y*22.,2.))*.5;diffuseColor.rgb*=.55+.8*r;`);
export const gold = (o = {}) => inject(patch(new T.MeshStandardMaterial({ color: 0xffbe55, metalness: 1, roughness: .28, side: T.DoubleSide, ...o })), 'gold', `diffuseColor.rgb*=.8+.35*vn(vOP*260.);gRough=.14*vn(vOP*420.);`);
export const hair = (o = {}) => inject(patch(new T.MeshPhysicalMaterial({ roughness: .52, side: T.DoubleSide, sheen: .25, sheenRoughness: .4, sheenColor: new T.Color(.5, .4, .32), ...o }), { hair: 1 }), 'hair', `float s=vn(vec3(vU.x*46.,vU.y*22.,floor(vOP.x*90.)));diffuseColor.rgb*=.55+.95*s;gRough=(s-.5)*.25;`,
  `float a=vn(vec3(vU.x*30.,vU.y*18.,1.)),b=vn(vec3(vU.x*30.+.3,vU.y*18.,1.)); normal=normalize(normal+normalize(dFdx(vViewPosition)+1e-6)*(a-b)*.8*(1.-smoothstep(.4,1.4,fwidth(vU.x*30.))));`);
// Hair cards: each ribbon is cut into separate hairs in the shader, thin at the root and frayed at the tip.
export const strand = (o = {}) => inject(patch(new T.MeshPhysicalMaterial({ roughness: .52, side: T.DoubleSide, alphaTest: .5, alphaToCoverage: true, envMapIntensity: .35, specularIntensity: .7, ...o }), { hair: 1 }), 'strand', `float id=floor(vU.x),u=fract(vU.x),t=vU.y;
  float n=vn(vec3(u*17.,t*1.6,id*7.3)),m=vn(vec3(u*48.,t*2.4,id*3.1+5.)); float e=smoothstep(.0,.34,u)*smoothstep(1.,.66,u);
  float k=min(min(e,smoothstep(-.02,id<0.?.17:.05,t)),smoothstep(1.02,.72,t)); diffuseColor.a=k*1.25+(n*.55+m*.45-.5)*1.15*(1.-.55*smoothstep(.5,1.,k)); diffuseColor.rgb*=(.45+1.05*m)*(.75+.5*n); gRough=(m-.5)*.2;hSp=.12+1.5*m*m;`,
  `float u=vU.x,t=vU.y;float a=vn(vec3(fract(u)*30.,t*2.,floor(u)*7.3)),b=vn(vec3(fract(u)*30.+.35,t*2.,floor(u)*7.3)); normal=normalize(normal+normalize(dFdx(vViewPosition)+1e-6)*(a-b)*.45*(1.-smoothstep(.3,1.2,fwidth(u*30.))));`);
export const leather = (c = 0x4a2a16) => inject(patch(new T.MeshStandardMaterial({ color: c, roughness: .7, side: T.DoubleSide })), 'lea', `diffuseColor.rgb*=.6+.7*vn(vOP*140.);`);
export const std = (skin, eye) => ({ skin: skinMat(skin), face: skinMat(skin + 'f'), strand: strand(), eye: eyeMat(eye), lash: lashMat(), plain: patch(new T.MeshStandardMaterial({ roughness: .75, side: T.DoubleSide })), teeth: inject(patch(new T.MeshStandardMaterial({ color: 0xb0a48e, roughness: .4 })), 'teeth', 'diffuseColor.rgb*=vCol.a*vCol.a*.8+.02;'), gold: gold(), green: gem(0x0a6b3a), gem: gem(), armor: armor(), rudra: rudra(), petal: petal(), zari: zari(), feather: vane(), leaf: leaf(), hair: hair(), leather: leather() });
export const gem = (c = 0xc01018) => patch(new T.MeshPhysicalMaterial({ color: c, roughness: .08, metalness: 0, clearcoat: 1, emissive: c, emissiveIntensity: .05 }));
// Beaten gold with raised scrollwork; vU is in metres.
export const armor = () => inject(patch(new T.MeshStandardMaterial({ color: 0xe0a13c, metalness: 1, roughness: .36, side: T.DoubleSide })), 'engr', `vec2 g=vU*34.;g.x+=.5*mod(floor(g.y),2.);vec2 id=floor(g),h=fract(g)-.5;float r=length(h),sg=mod(id.x+id.y,2.)<.5?1.:-1.,a=atan(h.y,h.x)*sg;float sp=smoothstep(-.35,.45,sin(a+r*19.))*smoothstep(.50,.40,r)+smoothstep(.10,.06,r);float lf=smoothstep(.2,.6,vn(vec3(vU*150.,2.)))*smoothstep(.38,.5,r);float hgt=mix(.62,max(sp,lf*.8),1.-smoothstep(.07,.30,fwidth(vU.x*34.)+fwidth(vU.y*34.)));
  diffuseColor.rgb*=mix(vec3(.30,.24,.18),vec3(1.10,1.02,.92),hgt)*(.86+.28*vn(vOP*90.));gRough=.16*(1.-hgt)+.08*vn(vOP*300.);`,
  `vec2 g=vU*34.;g.x+=.5*mod(floor(g.y),2.);vec2 id=floor(g),h=fract(g)-.5;float r=length(h),sg=mod(id.x+id.y,2.)<.5?1.:-1.,a=atan(h.y,h.x)*sg;float hg=smoothstep(-.35,.45,sin(a+r*19.))*smoothstep(.50,.40,r)+smoothstep(.10,.06,r);vec2 dh=vec2(dFdx(hg),dFdy(hg));vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition),R1=cross(sy,normal),R2=cross(normal,sx);float dt=dot(sx,R1);float fd=1.-smoothstep(.05,.22,fwidth(g.x)+fwidth(g.y));vec3 gr=sign(dt)*(dh.x*R1+dh.y*R2)*.0016*fd;normal=normalize(abs(dt)*normal-gr);`);
export const saffron = () => inject(patch(new T.MeshPhysicalMaterial({ side: T.DoubleSide, roughness: .85, sheen: .3, sheenColor: new T.Color(.8, .3, .05) }), { cloth: 1 }), 'saf', `diffuseColor.rgb*=mix(vec3(.42,.095,.008),vec3(.60,.17,.018),vn(vec3(vU*14.,1.)))*mix(.7,1.,smoothstep(.0,.02,vU.y));`, WEAVE(500, .16));
// Aranya 42: a hide of gold with silver spots. The coat is drawn as skin plus thin shells of hair.
export const deerCoat = (golden, sh = 0, len = .010) => { const g = golden, m = inject(patch(new T.MeshPhysicalMaterial({ roughness: g ? .58 : .85, metalness: g ? .12 : 0, side: sh ? T.FrontSide : T.DoubleSide, sheen: .5, sheenRoughness: .5, sheenColor: g ? new T.Color(1., .62, .22) : new T.Color(.5, .4, .3) }), { cloth: 1 }), 'deer' + g + sh, `
  vec3 p=vOP; float ax=abs(p.x); ${sh ? `float hh=vn(p*vec3(900.,560.,430.))*.62+vn(p*vec3(380.,240.,200.))*.38; float hl=${sh.toFixed(3)}; if(hh<.30+hl*.36||p.y<.10) discard;` : ''}
  float fur=vn(vec3(p.x*260.,p.y*90.,p.z*70.))*.5+vn(p*vec3(80.,34.,28.))*.5, mot=vn(p*vec3(9.,7.,7.)); float trunk=smoothstep(.60,.70,p.y)*smoothstep(.66,.46,p.z)*smoothstep(-.70,-.60,p.z);
  vec3 bk=${g ? 'vec3(.60,.205,.026)' : 'vec3(.30,.115,.035)'}, lt=${g ? 'vec3(.80,.42,.11)' : 'vec3(.46,.28,.13)'}, dk=${g ? 'vec3(.30,.085,.012)' : 'vec3(.10,.045,.02)'}, wh=${g ? 'vec3(.96,.88,.70)' : 'vec3(.74,.66,.54)'};
  float side=smoothstep(1.06,.80,p.y); vec3 c=mix(bk,lt,.15+.45*side*mot+.25*(1.-trunk)); c=mix(c,dk,smoothstep(.075,.0,ax)*smoothstep(1.0,1.09,p.y)*smoothstep(.60,.40,p.z)*.75);
  float bel=smoothstep(.845,.775,p.y)*trunk; c=mix(c,wh,bel*.9); float leg=smoothstep(.70,.55,p.y); c=mix(c,wh,leg*smoothstep(.100,.070,ax)*.55*smoothstep(.2,.5,p.y)); c=mix(c,mix(lt,bk,.3),leg*.4);
  float hd=smoothstep(1.36,1.40,p.y+(p.z-.62)*.38); vec3 q=p-vec3(0.,1.475,.62);
  float thr=smoothstep(.045,.02,ax)*step(.40,p.z)*smoothstep(.02,.06,(p.z-.52)+(1.30-p.y)*.45)*smoothstep(1.12,1.20,p.y)*smoothstep(1.44,1.38,p.y); c=mix(c,wh,thr*.92);
  c=mix(c,wh,hd*smoothstep(-.052,-.088,q.y+q.z*.42)*.95); c=mix(c,wh,smoothstep(.034,.022,length(vec3(ax-.060,q.y-.012,q.z-.084)*vec3(.55,1.05,.68)))*.75); c=mix(c,dk*.6,smoothstep(.026,.016,length(vec3(ax-.058,q.y-.012,q.z-.086)*vec3(.35,1.0,.64)))*.9);
  c=mix(c,dk,smoothstep(.022,.0,ax)*hd*smoothstep(-.02,.01,q.y+q.z*.42)*.45);
  vec2 gg=vec2(p.z*15.+.5*sin(p.y*8.)+.25*mod(floor(p.y*17.),2.),p.y*17.); gg.x+=.5*mod(floor(gg.y),2.); vec2 id=floor(gg),h=fract(gg)-.5; vec2 o=vec2(h13(vec3(id,1.)),h13(vec3(id,2.)))-.5; float r=.19+.13*h13(vec3(id,3.)); float s=smoothstep(r,r-.09,length((h-o*.46)*vec2(1.,1.12))+.05*(fur-.5))*step(.14,h13(vec3(id,4.)))*trunk*smoothstep(.83,.89,p.y)*smoothstep(.018,.045,ax);
  c=mix(c,${g ? 'vec3(1.,.97,.90)' : 'vec3(.80,.72,.58)'},s*.93); c*=.70+.58*fur; ${g ? 'gMetal=s*.25;' : ''} ${sh ? 'c*=.80+.42*hl;' : 'c*=.86;'}
  float rump=smoothstep(-.60,-.66,p.z)*smoothstep(.72,.80,p.y); c=mix(c,wh,rump*smoothstep(.05,.02,ax)*.8);
  float nose=smoothstep(.034,.022,length(vec3(p.x*.85,p.y-1.383,p.z-.862))); c=mix(c,vec3(.022,.016,.014),nose); diffuseColor.rgb*=c;`,
  `float a=vn(vec3(vOP.x*260.,vOP.y*90.,vOP.z*70.)),b=vn(vec3(vOP.x*260.,vOP.y*90.+.5,vOP.z*70.)); normal=normalize(normal+normalize(dFdy(vViewPosition)+1e-6)*(a-b)*.5*(1.-smoothstep(.3,1.2,fwidth(vOP.y*90.))));`);
  if (sh) { const f = m.onBeforeCompile; m.onBeforeCompile = s => { f(s); s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\ntransformed+=(normal+vec3(0.,-.55*${sh.toFixed(3)},-.75*${sh.toFixed(3)}))*${(sh * len).toFixed(5)}*smoothstep(.08,.5,position.y)*(1.-.62*smoothstep(1.32,1.42,position.y));`); }; }
  return m; };
export const deerEar = (g) => inject(patch(new T.MeshStandardMaterial({ roughness: .8, side: T.DoubleSide }), { cloth: 1 }), 'ear' + g, `float u=abs(vU.y),h=vn(vec3(vU.y*60.,vU.x*8.,1.));vec3 o=${g ? 'vec3(.60,.225,.035)' : 'vec3(.30,.12,.04)'},i=vec3(.86,.62,.48);diffuseColor.rgb=mix(i,o,smoothstep(.62,.88,u+.12*(h-.5)))*(.62+.6*h)*mix(.75,1.,smoothstep(.0,.3,vU.x));`);
export const lapis = (golden) => inject(patch(new T.MeshPhysicalMaterial({ roughness: golden ? .22 : .45, clearcoat: golden ? .8 : .2 })), 'lap' + golden, golden ? `float n=vn(vOP*vec3(60.,160.,60.));diffuseColor.rgb*=mix(vec3(.010,.020,.075),vec3(.022,.060,.23),n);` : `diffuseColor.rgb*=vec3(.03,.024,.02);`);
export const antler = (golden) => inject(patch(new T.MeshPhysicalMaterial({ roughness: golden ? .34 : .7, clearcoat: golden ? .5 : 0 })), 'ant' + golden, golden ? `float t=smoothstep(.075,.0,vU.x),n=vn(vOP*vec3(150.,34.,150.));gMetal=.55*(1.-t);diffuseColor.rgb*=mix(vec3(.88,.58,.22),vec3(.80,.90,1.),t)*(.62+.6*n);` : `diffuseColor.rgb*=mix(vec3(.18,.11,.06),vec3(.55,.45,.33),smoothstep(.12,.0,vU.x))*(.6+.6*vn(vOP*vec3(120.,30.,120.)));`);
export const muleCoat = () => inject(patch(new T.MeshStandardMaterial({ roughness: .75, side: T.DoubleSide }), { cloth: 1 }), 'mule', `vec3 p=vOP;float f=vn(p*vec3(110.,40.,34.));vec3 c=mix(vec3(.035,.028,.030),vec3(.095,.070,.066),f);c=mix(c,vec3(.20,.14,.12),smoothstep(1.62,1.52,p.y)*smoothstep(1.28,1.36,p.z)*.8);c=mix(c,vec3(.02,.016,.018),smoothstep(.7,.3,p.y));diffuseColor.rgb*=c;`);
export function feather(tex) {
  const m = patch(new T.MeshStandardMaterial({ map: tex, alphaTest: .45, side: T.DoubleSide, roughness: .72 }), { cloth: 1 });
  const prev = m.onBeforeCompile; m.onBeforeCompile = (s) => { prev(s); // both faces share one shading normal so the plumage reads as a soft mass
    s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;').replace('float faceDirection', 'float faceDirectionU'); };
  const k = m.customProgramCacheKey(); m.customProgramCacheKey = () => k + 'fth'; return m;
}
export const furry = () => inject(patch(new T.MeshPhysicalMaterial({ roughness: .9, sheen: .5, sheenRoughness: .5, sheenColor: new T.Color(.5, .3, .15) })), 'furry', `vec3 p=vOP;float f=vn(p*vec3(220.,34.,220.))*.55+vn(p*vec3(480.,70.,480.))*.45;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.4,.5,.1)))*vec3(1.35,.95,.62),.35)*(.45+1.0*f);`, `vec3 p2=vOP;float h0=vn(p2*vec3(300.,46.,300.));vec3 gx=dFdx(-vViewPosition),gy=dFdy(-vViewPosition);normal=normalize(normal-.0016*(dFdx(h0)*cross(gy,normal)+dFdy(h0)*cross(normal,gx))/max(1e-7,abs(dot(gx,cross(gy,normal)))));`);
export const downy = () => inject(patch(new T.MeshStandardMaterial({ roughness: .9 })), 'down', `vec3 p=vOP;float f=vn(p*vec3(60.,60.,18.))*.6+vn(p*vec3(140.,140.,40.))*.4;vec3 c=mix(vec3(.055,.030,.016),vec3(.135,.075,.038),f);float hd=smoothstep(.95,1.25,p.z);c=mix(c,mix(vec3(.15,.080,.036),vec3(.34,.19,.09),f),hd);c=mix(c,vec3(.62,.50,.24),smoothstep(-.42,-.55,p.y)*step(p.z,.3));diffuseColor.rgb*=c;`);
export const beak = () => inject(patch(new T.MeshPhysicalMaterial({ roughness: .3, clearcoat: .5 })), 'beak', `float t=smoothstep(1.535,1.60,vOP.z+(.5-vOP.y)*.10);diffuseColor.rgb*=mix(vec3(.66,.38,.05),mix(vec3(.16,.13,.105),vec3(.025,.022,.022),smoothstep(1.60,1.74,vOP.z)),t)*(.75+.4*vn(vOP*vec3(60.,60.,14.)));`);
export const horn = () => patch(new T.MeshPhysicalMaterial({ roughness: .25, clearcoat: .6 }));
export const scaly = () => inject(patch(new T.MeshStandardMaterial({ roughness: .55 })), 'scaly', `vec2 g=vec2(vU.x*8.,vU.y*46.);g.x+=.5*mod(floor(g.y),2.);vec2 h=fract(g)-.5;diffuseColor.rgb*=1.-.55*smoothstep(.3,.5,max(abs(h.x),abs(h.y)));`);

// Short fur over muscle: bare on palms, soles, chest and neck front, longer on arms, legs and back
export const pelt = (sh = 0, len = .009, tint = [1, 1, 1], base = null) => { const m = inject(base || patch(new T.MeshPhysicalMaterial({ roughness: .85, sheen: .5, sheenRoughness: .5, sheenColor: new T.Color(.55, .30, .14) }), { cloth: 1 }), 'pelt' + sh + len + tint, `
  vec3 p=vOP; float hh=vn(p*vec3(620.,150.,620.))*.6+vn(p*vec3(300.,80.,300.))*.4, f=vn(p*vec3(420.,70.,420.))*.55+vn(p*vec3(900.,120.,900.))*.45;
  float front=smoothstep(.02,.07,p.z)*smoothstep(.17,.11,abs(p.x))*smoothstep(.86,.92,p.y)*smoothstep(1.60,1.50,p.y), bare=max(front*.75,max(smoothstep(.70,.735,abs(p.x)),smoothstep(.055,.03,p.y)));
  ${sh ? `if(hh<.34+${(sh * .34).toFixed(3)}+bare*.5) discard;` : ''}
  vec3 c=mix(vec3(.150,.050,.018),vec3(.33,.130,.050),f)*vec3(${tint.map(v => v.toFixed(3)).join(',')}); ${base ? 'diffuseColor.rgb=mix(diffuseColor.rgb*vec3(1.12,1.,.9),c*.8,.62*(1.-bare));' : `diffuseColor.rgb*=c*${(.62 + .5 * sh).toFixed(2)};`}`);
  if (sh) { const g = m.onBeforeCompile; m.onBeforeCompile = s => { g(s); s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\ntransformed+=(normal+vec3(0.,-${(.7 * sh).toFixed(3)},0.))*${(sh * len).toFixed(5)};`); }; }
  return m; };
