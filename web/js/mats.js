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
export const gold = (o = {}) => inject(patch(new T.MeshStandardMaterial({ color: 0xffbe55, metalness: 1, roughness: .28, side: T.DoubleSide, ...o })), 'gold', `diffuseColor.rgb*=.8+.35*vn(vOP*260.);gRough=.14*vn(vOP*420.);`);
export const hair = (o = {}) => inject(patch(new T.MeshPhysicalMaterial({ roughness: .52, side: T.DoubleSide, sheen: .25, sheenRoughness: .4, sheenColor: new T.Color(.5, .4, .32), ...o }), { hair: 1 }), 'hair', `float s=vn(vec3(vU.x*46.,vU.y*22.,floor(vOP.x*90.)));diffuseColor.rgb*=.55+.95*s;gRough=(s-.5)*.25;`,
  `float a=vn(vec3(vU.x*30.,vU.y*18.,1.)),b=vn(vec3(vU.x*30.+.3,vU.y*18.,1.)); normal=normalize(normal+normalize(dFdx(vViewPosition)+1e-6)*(a-b)*.8*(1.-smoothstep(.4,1.4,fwidth(vU.x*30.))));`);
// Hair cards: each ribbon is cut into separate hairs in the shader, thin at the root and frayed at the tip.
export const strand = (o = {}) => inject(patch(new T.MeshPhysicalMaterial({ roughness: .52, side: T.DoubleSide, alphaTest: .5, alphaToCoverage: true, envMapIntensity: .35, specularIntensity: .7, ...o }), { hair: 1 }), 'strand', `float id=floor(vU.x),u=fract(vU.x),t=vU.y;
  float n=vn(vec3(u*17.,t*1.6,id*7.3)),m=vn(vec3(u*48.,t*2.4,id*3.1+5.)); float e=smoothstep(.0,.34,u)*smoothstep(1.,.66,u);
  float k=min(min(e,smoothstep(-.02,id<0.?.17:.05,t)),smoothstep(1.02,.72,t)); diffuseColor.a=k*1.25+(n*.55+m*.45-.5)*1.15*(1.-.55*smoothstep(.5,1.,k)); diffuseColor.rgb*=(.45+1.05*m)*(.75+.5*n); gRough=(m-.5)*.2;hSp=.12+1.5*m*m;`,
  `float u=vU.x,t=vU.y;float a=vn(vec3(fract(u)*30.,t*2.,floor(u)*7.3)),b=vn(vec3(fract(u)*30.+.35,t*2.,floor(u)*7.3)); normal=normalize(normal+normalize(dFdx(vViewPosition)+1e-6)*(a-b)*.45*(1.-smoothstep(.3,1.2,fwidth(u*30.))));`);
export const leather = (c = 0x4a2a16) => inject(patch(new T.MeshStandardMaterial({ color: c, roughness: .7, side: T.DoubleSide })), 'lea', `diffuseColor.rgb*=.6+.7*vn(vOP*140.);`);
export const std = (skin, eye) => ({ skin: skinMat(skin), face: skinMat(skin + 'f'), strand: strand(), eye: eyeMat(eye), lash: lashMat(), plain: patch(new T.MeshStandardMaterial({ roughness: .75, side: T.DoubleSide })), teeth: inject(patch(new T.MeshStandardMaterial({ color: 0xb0a48e, roughness: .4 })), 'teeth', 'diffuseColor.rgb*=vCol.a*vCol.a*.8+.02;'), gold: gold(), hair: hair(), leather: leather() });
export const gem = (c = 0xc01018) => patch(new T.MeshPhysicalMaterial({ color: c, roughness: .08, metalness: 0, clearcoat: 1, emissive: c, emissiveIntensity: .05 }));
export const armor = () => inject(patch(new T.MeshStandardMaterial({ color: 0xd8912e, metalness: 1, roughness: .34, side: T.DoubleSide })), 'armor', `vec2 g=vU*vec2(26.,30.);g.x+=.5*mod(floor(g.y),2.);vec2 h=fract(g)-.5;float d=length(vec2(h.x,h.y*.8-.1));float rim=smoothstep(.40,.47,d);diffuseColor.rgb*=mix(1.05,.28,rim);float t=smoothstep(.4,.445,vU.y)+smoothstep(.03,.0,vU.y);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.,.72,.28),t);gRough=rim*.3;`,
  `vec2 g=vU*vec2(26.,30.);g.x+=.5*mod(floor(g.y),2.);vec2 h=fract(g)-.5;normal=normalize(normal+(normalize(dFdx(vViewPosition)+1e-6)*h.x+normalize(dFdy(vViewPosition)+1e-6)*(h.y-.2))*.9*(1.-smoothstep(.2,.8,fwidth(g.x))));`);
export const saffron = () => inject(patch(new T.MeshPhysicalMaterial({ side: T.DoubleSide, roughness: .85, sheen: .3, sheenColor: new T.Color(.8, .3, .05) }), { cloth: 1 }), 'saf', `diffuseColor.rgb*=mix(vec3(.42,.095,.008),vec3(.60,.17,.018),vn(vec3(vU*14.,1.)))*mix(.7,1.,smoothstep(.0,.02,vU.y));`, WEAVE(500, .16));
// Aranya 42: gold hide, silver spots, sapphire antler tips, one lotus-red and one lotus-blue cheek, lapis hooves, rainbow tail.
export const deerCoat = (golden) => inject(patch(new T.MeshPhysicalMaterial({ roughness: golden ? .42 : .8, metalness: golden ? .45 : 0, side: T.DoubleSide, ...(golden ? { clearcoat: .5, clearcoatRoughness: .3 } : {}) }), { cloth: 1 }), 'deer' + golden, `
  vec3 p=vOP; float ax=abs(p.x); float fur=vn(vec3(p.x*160.,p.y*60.,p.z*50.))*.5+vn(p*vec3(60.,24.,20.))*.5; float body=smoothstep(.62,.72,p.y)*smoothstep(.62,.48,p.z)*(1.-smoothstep(.55,.62,-p.z)); float belly=smoothstep(.90,.74,p.y)*body;
  vec3 bk=${golden ? 'vec3(.95,.44,.055)' : 'vec3(.30,.115,.035)'}, lt=${golden ? 'vec3(1.,.66,.22)' : 'vec3(.55,.42,.28)'}, dk=${golden ? 'vec3(.62,.20,.02)' : 'vec3(.10,.045,.02)'};
  vec3 c=mix(bk,lt,belly*.85); c=mix(c,dk,smoothstep(.06,.0,ax)*smoothstep(1.0,1.1,p.y)*(1.-smoothstep(.5,.7,p.z))*.8); c=mix(c,lt,smoothstep(.55,.2,p.y)*.35); c*=.72+.5*fur;
  vec2 g=vec2(p.z*13.+.4*sin(p.y*9.),p.y*13.); g.x+=.5*mod(floor(g.y),2.); vec2 id=floor(g),h=fract(g)-.5; vec2 o=vec2(h13(vec3(id,1.)),h13(vec3(id,2.)))-.5; float r=.17+.09*h13(vec3(id,3.)); float s=smoothstep(r,r-.07,length(h-o*.42))*body*smoothstep(.78,.86,p.y)*smoothstep(.02,.05,ax);
  c=mix(c,${golden ? 'vec3(.92,.95,1.)' : 'vec3(.80,.72,.58)'},s);
  ${golden ? `gMetal=s*.9+(1.-s)*.35; float hd=smoothstep(1.44,1.50,p.y-.0)*smoothstep(.70,.78,p.z); vec3 ck=p.x>0.?vec3(.95,.20,.24):vec3(.10,.24,.85); float cheek=smoothstep(.075,.02,length(vec3(ax-.05,p.y-1.465,p.z-.80))); c=mix(c,ck,cheek*.75);
  c=mix(c,vec3(.05,.12,.55),smoothstep(.79,.76,p.y)*smoothstep(.30,.1,abs(p.z))*body*.7); vec3 rb=.5+.5*cos(6.283*(p.y*7.+vec3(0.,.33,.67))); float tl=smoothstep(-.60,-.66,p.z)*smoothstep(.80,.86,p.y); c=mix(c,rb,tl*.85);` : `c=mix(c,lt,smoothstep(.04,.0,length(vec3(ax-.02,p.y-1.40,p.z-.98)))*.6);`}
  float nose=smoothstep(.045,.028,length(vec3(p.x*.8,p.y-1.395,p.z-1.00))); c=mix(c,vec3(.02,.015,.015),nose); diffuseColor.rgb*=c;`,
  `float a=vn(vec3(vOP.x*160.,vOP.y*60.,vOP.z*50.)),b=vn(vec3(vOP.x*160.,vOP.y*60.+.5,vOP.z*50.)); normal=normalize(normal+normalize(dFdy(vViewPosition)+1e-6)*(a-b)*.35*(1.-smoothstep(.3,1.2,fwidth(vOP.y*60.))));`);
export const lapis = (golden) => inject(patch(new T.MeshPhysicalMaterial({ roughness: golden ? .12 : .45, clearcoat: golden ? 1 : .2 })), 'lap' + golden, golden ? `float n=vn(vOP*90.);diffuseColor.rgb*=mix(vec3(.012,.05,.42),vec3(.03,.16,.75),n);float py=smoothstep(.83,.88,vn(vOP*240.));gMetal=py;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.,.75,.3),py);` : `diffuseColor.rgb*=vec3(.03,.024,.02);`);
export const antler = (golden) => inject(patch(new T.MeshPhysicalMaterial({ roughness: golden ? .25 : .7, clearcoat: golden ? .8 : 0 })), 'ant' + golden, golden ? `float t=smoothstep(.13,.02,vU.x);gMetal=(1.-t)*.9;diffuseColor.rgb*=mix(vec3(1.,.62,.18),vec3(.02,.10,.95),t);diffuseColor.rgb*=.75+.4*vn(vOP*vec3(120.,40.,120.));` : `diffuseColor.rgb*=mix(vec3(.18,.11,.06),vec3(.55,.45,.33),smoothstep(.12,.0,vU.x))*(.6+.6*vn(vOP*vec3(120.,30.,120.)));`);
export const muleCoat = () => inject(patch(new T.MeshStandardMaterial({ roughness: .75, side: T.DoubleSide }), { cloth: 1 }), 'mule', `vec3 p=vOP;float f=vn(p*vec3(110.,40.,34.));vec3 c=mix(vec3(.035,.028,.030),vec3(.095,.070,.066),f);c=mix(c,vec3(.20,.14,.12),smoothstep(1.62,1.52,p.y)*smoothstep(1.28,1.36,p.z)*.8);c=mix(c,vec3(.02,.016,.018),smoothstep(.7,.3,p.y));diffuseColor.rgb*=c;`);
export function feather(tex) {
  const m = patch(new T.MeshStandardMaterial({ map: tex, alphaTest: .45, side: T.DoubleSide, roughness: .72 }), { cloth: 1 });
  const prev = m.onBeforeCompile; m.onBeforeCompile = (s) => { prev(s); // both faces share one shading normal so the plumage reads as a soft mass
    s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;').replace('float faceDirection', 'float faceDirectionU'); };
  const k = m.customProgramCacheKey(); m.customProgramCacheKey = () => k + 'fth'; return m;
}
export const furry = () => inject(patch(new T.MeshPhysicalMaterial({ roughness: .9, sheen: .5, sheenRoughness: .5, sheenColor: new T.Color(.5, .3, .15) })), 'furry', `vec3 p=vOP;float f=vn(p*vec3(220.,34.,220.))*.55+vn(p*vec3(480.,70.,480.))*.45;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.4,.5,.1)))*vec3(1.35,.95,.62),.35)*(.45+1.0*f);`, `vec3 p2=vOP;float h0=vn(p2*vec3(300.,46.,300.));vec3 gx=dFdx(-vViewPosition),gy=dFdy(-vViewPosition);normal=normalize(normal-.0016*(dFdx(h0)*cross(gy,normal)+dFdy(h0)*cross(normal,gx))/max(1e-7,abs(dot(gx,cross(gy,normal)))));`);
export const downy = () => inject(patch(new T.MeshStandardMaterial({ roughness: .9 })), 'down', `vec3 p=vOP;float f=vn(p*vec3(60.,60.,18.))*.6+vn(p*vec3(140.,140.,40.))*.4;vec3 c=mix(vec3(.10,.065,.04),vec3(.22,.16,.10),f);float hd=smoothstep(.95,1.25,p.z);c=mix(c,mix(vec3(.42,.25,.17),vec3(.62,.44,.32),f),hd);c=mix(c,vec3(.62,.50,.24),smoothstep(-.42,-.55,p.y)*step(p.z,.3));diffuseColor.rgb*=c;`);
export const beak = () => inject(patch(new T.MeshPhysicalMaterial({ roughness: .3, clearcoat: .5 })), 'beak', `float t=smoothstep(1.62,1.86,vOP.z);diffuseColor.rgb*=mix(vec3(.62,.34,.06),vec3(.06,.045,.035),t)*(.75+.4*vn(vOP*vec3(60.,60.,14.)));`);
export const horn = () => patch(new T.MeshPhysicalMaterial({ roughness: .25, clearcoat: .6 }));
export const scaly = () => inject(patch(new T.MeshStandardMaterial({ roughness: .55 })), 'scaly', `vec2 g=vec2(vU.x*8.,vU.y*46.);g.x+=.5*mod(floor(g.y),2.);vec2 h=fract(g)-.5;diffuseColor.rgb*=1.-.55*smoothstep(.3,.5,max(abs(h.x),abs(h.y)));`);
