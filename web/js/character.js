import { bytes } from './data.js';
// Loads .chr containers (see tools/chrlib.py) and builds skinned meshes with the game's materials.
import * as THREE from 'three';
const tl = new THREE.TextureLoader();
const cache = new Map();
export function tex(url, srgb = true, rep = false) {
  if (cache.has(url)) return cache.get(url);
  const t = tl.load(url); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.anisotropy = 8; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; cache.set(url, t); return t;
}
export const lowDetail = { value: false };
export const wind = { value: 0 }, windAmp = { value: 1 };
// Shared shader edits: vertex-colour alpha is baked ambient occlusion, `sway` moves loose cloth and hair.
export function patch(m, { skin = 0, eye = null, cloth = 0, hair = 0, rim = 0.0 } = {}) {
  m.onBeforeCompile = (s) => {
    s.uniforms.uTime = wind; s.uniforms.uAmp = windAmp; const lg = m.userData.lag ||= { lag: { value: new THREE.Vector3() }, spin: { value: 0 } }; s.uniforms.uLag = lg.lag; s.uniforms.uSpin = lg.spin;
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute float sway; attribute vec4 vcol; varying vec4 vCol; varying vec3 vOP; uniform float uTime,uAmp,uSpin; uniform vec3 uLag;`)
      .replace('#include <skinning_vertex>', `#include <skinning_vertex>
      vCol=vcol; vOP=position;
      if(sway>0.0){ vec3 w=(modelMatrix*vec4(transformed,1.)).xyz; float a=sway*sway*uAmp;
        transformed+=a*vec3(sin(uTime*2.1+w.y*5.+w.x*2.)*.035,sin(uTime*3.1+w.x*7.)*.012,sin(uTime*1.7+w.y*6.+w.z*3.)*.045+.02); a=sway*sway; transformed+=a*(uLag+uSpin*vec3(-transformed.z,0.,transformed.x));}`);
    let f = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec4 vCol; varying vec3 vOP; uniform float uTime; float hSp=1.;
      float h13(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
      float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
       return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),
                  mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z);}`);
    if (!eye) f = f.replace('#include <color_fragment>', `#include <color_fragment>
      diffuseColor.rgb*=vCol.rgb;`);
    if (skin) f = f.replace('#include <normal_fragment_maps>', `
      vec4 nr=texture2D(normalMap,vNormalMapUv); vec3 mapN=vec3(nr.xy*2.-1.,0.); mapN.xy*=normalScale; mapN.z=sqrt(max(0.,1.-dot(mapN.xy,mapN.xy)));
      normal=normalize(tbn*mapN);`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor=roughness*texture2D(normalMap,vNormalMapUv).b;`);
    // ambient occlusion on indirect light, plus a soft share on direct so cavities stay grounded
    f = f.replace('#include <aomap_fragment>', `
      float aoB=vCol.a; reflectedLight.indirectDiffuse*=aoB; reflectedLight.indirectSpecular*=aoB*aoB;
      reflectedLight.directDiffuse*=mix(1.,aoB,.35); reflectedLight.directSpecular*=aoB;${hair ? 'reflectedLight.directSpecular=min(reflectedLight.directSpecular,vec3(.12))*hSp;reflectedLight.indirectSpecular=min(reflectedLight.indirectSpecular,vec3(.03))*hSp;' : 'reflectedLight.directSpecular=min(reflectedLight.directSpecular,vec3(6.));'}
      ${skin ? `{ // cheap subsurface: warm light bleeding past the terminator and through thin edges
        #if NUM_DIR_LIGHTS>0
        vec3 L=directionalLights[0].direction; float nl=dot(normal,L);
        float wrap=smoothstep(-.45,.35,nl)*(1.-smoothstep(.0,.55,nl));
        reflectedLight.directDiffuse+=directionalLights[0].color*diffuseColor.rgb*vec3(.50,.20,.11)*wrap*.07*aoB;
        #endif
      }` : ''}
      { float fr=pow(1.-saturate(dot(normal,normalize(vViewPosition))),3.5);
        reflectedLight.indirectDiffuse*=1.+fr*${(skin ? .9 : .5).toFixed(2)}; }`);
    if (cloth) f = f.replace('#include <roughnessmap_fragment>', `float roughnessFactor=roughness;`)
      .replace('#include <opaque_fragment>', `{float fz=pow(1.-saturate(dot(normal,normalize(vViewPosition))),2.);outgoingLight+=diffuseColor.rgb*fz*.18*reflectedLight.indirectDiffuse;}
      #include <opaque_fragment>`);
    if (eye) f = f.replace('#include <map_fragment>', `
      vec2 q=(vMapUv-.5)*2.; float r=length(q)*3.14159*.5*2./2.; float a=atan(q.y,q.x);
      float R=${eye.iris || '.50'}; vec3 scl=vec3(.80,.755,.71); 
      float vein=smoothstep(.62,.0,abs(sin(a*9.+vn(vec3(q*9.,1.))*6.))*2.)*vn(vec3(a*6.,r*8.,2.));
      scl=mix(scl,vec3(${eye.red || '.55,.16,.12'}),clamp((r-.5)*.9,0.,1.)*${eye.redAmt || '.35'}+vein*.18*smoothstep(.5,.9,r));
      float fib=vn(vec3(a*22.,r*9.,3.))*.6+vn(vec3(a*60.,r*4.,7.))*.4; float t=r/R;
      vec3 ir=mix(vec3(${eye.c1 || '.20,.085,.03'}),vec3(${eye.c2 || '.085,.035,.018'}),smoothstep(.35,1.,t))*(.55+fib*.95);
      ir=mix(ir,vec3(.012,.008,.007),smoothstep(.80,1.02,t)); ir*=smoothstep(.36,.44,t);
      diffuseColor.rgb=mix(ir,scl,smoothstep(.94,1.07,t));
      diffuseColor.rgb*=.62+.38*smoothstep(1.05,.1,abs(q.y)*3.1)+0.;
      `);
    if (eye) f = f.replace('#include <aomap_fragment>', '');
    f = f.replace('#include <opaque_fragment>', `if(any(isnan(outgoingLight))||any(isinf(outgoingLight)))outgoingLight=diffuseColor.rgb*.1;
      #include <opaque_fragment>`);
    s.fragmentShader = f;
  };
  m.customProgramCacheKey = () => JSON.stringify([skin, eye, cloth, hair, rim]);
  return m;
}
export function lashTexture() {
  if (cache.has('lash')) return cache.get('lash');
  const c = document.createElement('canvas'); c.width = 256; c.height = 64; const g = c.getContext('2d');
  g.clearRect(0, 0, 256, 64); g.lineCap = 'round';
  for (let i = 0; i < 62; i++) { const x = 6 + i * 3.95 + (Math.random() - .5) * 3, l = (26 + Math.random() * 14) * (.55 + .45 * Math.sin(Math.PI * Math.min(1, x / 256 * .8 + .2))), k = (x - 128) * .10 + (Math.random() - .5) * 5;
    g.fillStyle = '#0c0807'; g.beginPath(); g.moveTo(x - 1.5, 64); g.quadraticCurveTo(x - .9 + k * .2, 64 - l * .5, x + k, 64 - l); g.quadraticCurveTo(x + 1.1 + k * .2, 64 - l * .5, x + 1.5, 64); g.fill(); }
  g.fillStyle = '#0c0807'; g.fillRect(0, 62, 256, 2);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; cache.set('lash', t); return t;
}
const files = new Map();
export async function loadChr(url) {
  if (!files.has(url)) files.set(url, bytes(url).then(parse));
  return files.get(url);
}
function parse(ab) {
  const dv = new DataView(ab), hl = dv.getUint32(4, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(ab, 8, hl))), b0 = 8 + hl;
  const A = (T, p) => new T(ab, b0 + p[0], p[1]);
  const geos = h.meshes.map(m => {
    const g = new THREE.BufferGeometry(), n = m.n, q = A(Uint16Array, m.pos), P = new Float32Array(n * 3);
    for (let i = 0; i < n * 3; i++) P[i] = m.lo[i % 3] + q[i] / 65535 * m.sz[i % 3];
    g.setAttribute('position', new THREE.BufferAttribute(P, 3));
    const N = A(Int8Array, m.nor), Nf = new Int8Array(n * 3); for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) Nf[i * 3 + k] = N[i * 4 + k];
    g.setAttribute('normal', new THREE.BufferAttribute(Nf, 3, true));
    const u = A(Uint16Array, m.uv), U = new Float32Array(n * 2); for (let i = 0; i < n * 2; i++) U[i] = m.ul[i & 1] + u[i] / 65535 * m.us[i & 1];
    g.setAttribute('uv', new THREE.BufferAttribute(U, 2));
    // vertex colours are authored in sRGB
    const c = A(Uint8Array, m.col), C = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) { const v = c[i] / 255; C[i] = (i & 3) === 3 ? v : (v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); }
    g.setAttribute('vcol', new THREE.BufferAttribute(C, 4));
    g.setAttribute('sway', m.sway ? new THREE.BufferAttribute(A(Uint8Array, m.sway), 1, true) : new THREE.BufferAttribute(new Uint8Array(n), 1, true));
    g.setAttribute('skinIndex', new THREE.BufferAttribute(A(Uint8Array, m.ji), 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(A(Uint8Array, m.jw), 4, true));
    g.setIndex(new THREE.BufferAttribute(A(m.i32 ? Uint32Array : Uint16Array, m.idx), 1));
    if (m.morphs.length) {
      g.morphTargetsRelative = true; g.morphAttributes.position = m.morphs.map(o => {
        const D = new Float32Array(n * 3), I = A(Uint32Array, o.i), d = A(Int16Array, o.d);
        for (let i = 0; i < I.length; i++) for (let k = 0; k < 3; k++) D[I[i] * 3 + k] = d[i * 3 + k] / 32767 * o.s;
        const a = new THREE.BufferAttribute(D, 3); a.name = o.name; return a;
      });
    }
    g.computeBoundingSphere(); g.userData = { name: m.name, mat: m.mat, double: m.double, morphs: m.morphs.map(o => o.name) }; return g;
  });
  return { bones: h.bones, geos, meta: h.meta };
}
export class Character {
  constructor(data, mats, scale = 1) {
    this.root = new THREE.Group(); this.root.scale.setScalar(scale); this.bones = {}; this.rest = {}; const list = [], abs = data.bones.map(b => new THREE.Vector3(b[2], b[3], b[4]));
    data.bones.forEach(([n, p], i) => { const b = new THREE.Bone(); b.name = n; b.position.copy(abs[i]); if (p >= 0) { b.position.sub(abs[p]); list[p].add(b); } else this.root.add(b); list.push(b); this.bones[n] = b; this.rest[n] = b.position.clone(); });
    this.abs = Object.fromEntries(data.bones.map((b, i) => [b[0], abs[i]]));
    this.root.updateMatrixWorld(true); this.skeleton = new THREE.Skeleton(list); this.meshes = {}; this.morphMeshes = []; this.data = data;
    for (const g of data.geos) {
      const u = g.userData, m = typeof mats[u.name] === 'object' ? mats[u.name] : mats[u.mat]; if (!m) { console.warn('no material', u.name, u.mat); continue; }
      const s = new THREE.SkinnedMesh(g, m); s.frustumCulled = false; s.castShadow = u.mat !== 'lash' && u.mat !== 'eye' && u.mat !== 'teeth'; s.receiveShadow = true; let nm = u.name; for (let i = 2; this.meshes[nm]; i++) nm = u.name + '_' + i; s.name = nm;
      this.root.add(s); s.bind(this.skeleton, this.root.matrixWorld); this.meshes[nm] = s; if (u.morphs.length) { s.updateMorphTargets(); this.morphMeshes.push(s); }
    }
    this.face = {}; this.lid = .16; this.setFace('blink', 0);
  }
  // cloth and hair lag behind the body, swing past it on a stop, and settle
  inertia(dt) {
    if (dt <= 0) return; const p = this.root.position, y = this.root.rotation.y, I = this._in ||= { p: p.clone(), y, v: new THREE.Vector3(), l: new THREE.Vector3(), d: new THREE.Vector3(), s: 0, sd: 0, m: [...new Set(Object.values(this.meshes).map(m => m.material))].filter(m => m.userData.lag !== 0) };
    let dy = y - I.y; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); const v = I.v.subVectors(p, I.p).divideScalar(dt); I.p.copy(p); I.y = y; if (v.length() > 12 || Math.abs(dy) > .8) { v.set(0, 0, 0); dy = 0; } const yr = dy / dt; v.multiplyScalar(-.032); const c = Math.cos(y), s = Math.sin(y), x = v.x * c - v.z * s, z = v.x * s + v.z * c; v.set(x, Math.min(.03, Math.hypot(x, z) * .18) + v.y * .5, z);
    for (let n = Math.ceil(dt / .012), i = 0, h = dt / n; i < n; i++) { I.d.x += ((v.x - I.l.x) * 75 - I.d.x * 6.5) * h; I.d.y += ((v.y - I.l.y) * 75 - I.d.y * 9) * h; I.d.z += ((v.z - I.l.z) * 75 - I.d.z * 6.5) * h; I.l.addScaledVector(I.d, h); const T = Math.max(-.45, Math.min(.45, yr * .075)); I.sd += ((T - I.s) * 75 - I.sd * 6.5) * h; I.s += I.sd * h; }
    for (const m of I.m) if (m.userData.lag) { m.userData.lag.lag.value.copy(I.l); m.userData.lag.spin.value = I.s; }
  }
  setFace(n, v) { this.face[n] = v; if (n === 'blink') v = Math.min(1, this.lid + v * (1 - this.lid)); for (const m of this.morphMeshes) { const i = m.morphTargetDictionary[n]; if (i !== undefined) m.morphTargetInfluences[i] = v; } }
}
export function skinMat(name, o = {}) {
  const n = tex(`assets/${name}_n.jpg`, false);
  return patch(new THREE.MeshPhysicalMaterial({ map: tex(`assets/${name}_c.jpg`), normalMap: n, normalScale: new THREE.Vector2(.8, .8), roughness: o.rough ?? 1.0, specularIntensity: .8, ...(o.mat || {}) }), { skin: 1 });
}
export const eyeMat = (e = {}) => patch(new THREE.MeshPhysicalMaterial({ map: lashTexture(), roughness: .12, clearcoat: 1, clearcoatRoughness: .03 }), { eye: e });
export const lashMat = () => patch(new THREE.MeshStandardMaterial({ map: lashTexture(), alphaTest: .35, side: THREE.DoubleSide, roughness: .8, color: 0x222222 }));
