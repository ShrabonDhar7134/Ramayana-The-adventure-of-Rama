// Terrain, trees with three levels of detail, grass, undergrowth, rocks, water and drifting particles.
import * as T from 'three';
import { tex, wind, windAmp } from './character.js';
import { FX, NOISE, fogUniforms } from './engine.js';
for (const n of ['litter', 'path', 'grass']) { tex(`assets/g_${n}_c.jpg`, true, true); tex(`assets/g_${n}_n.jpg`, false, true); }
export const rng = s => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const hsh = (x, y) => { let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263); h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
export const noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (hsh(i, j) * (1 - u) + hsh(i + 1, j) * u) * (1 - v) + (hsh(i, j + 1) * (1 - u) + hsh(i + 1, j + 1) * u) * v; };
export const fbm = (x, y, o = 4) => { let a = .5, s = 0; for (let i = 0; i < o; i++) { s += a * noise(x, y); x = x * 2.03 + 11.3; y = y * 2.03 + 5.7; a *= .5; } return s; };
export const ss = (a, b, x) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const lerp = (a, b, t) => a + (b - a) * t;
export function segDist(pts, x, z) { let m = 1e9, at = 0, acc = 0; for (let i = 0; i < pts.length - 1; i++) { const [ax, az] = pts[i], [bx, bz] = pts[i + 1], dx = bx - ax, dz = bz - az, l2 = dx * dx + dz * dz, t = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / l2)), d = Math.hypot(x - ax - dx * t, z - az - dz * t), L = Math.sqrt(l2); if (d < m) { m = d; at = acc + t * L; } acc += L; } return [m, at]; }
export function smoothPath(p, n = 8) { const c = new T.CatmullRomCurve3(p.map(q => new T.Vector3(q[0], 0, q[1])), false, 'centripetal'); return c.getPoints(p.length * n).map(v => [v.x, v.z]); }
// ------------------------------------------------------------ mesh builder
export class Geo {
  constructor() { this.p = []; this.n = []; this.u = []; this.c = []; this.f = []; this.i = []; }
  v(p, n, u, v, c = [1, 1, 1], f = 0) { this.p.push(p.x, p.y, p.z); this.n.push(n.x, n.y, n.z); this.u.push(u, v); this.c.push(...c); this.f.push(f); return this.p.length / 3 - 1; }
  tube(pts, rad, seg, { vs = 1, col = () => [1, 1, 1], flex = () => 0, us = 1, cap = false } = {}) {
    let N = new T.Vector3(1, 0, 0), prev = null, len = 0; const rows = [];
    pts.forEach((p, i) => { const t = (pts[i + 1] || p).clone().sub(pts[i - 1] || p).normalize(); N.addScaledVector(t, -N.dot(t)); if (N.lengthSq() < 1e-4) N.set(0, 0, 1).addScaledVector(t, -t.z); N.normalize(); const B = t.clone().cross(N); if (i) len += p.distanceTo(prev); prev = p; const row = [];
      for (let k = 0; k <= seg; k++) { const a = k / seg * Math.PI * 2, n = N.clone().multiplyScalar(Math.cos(a)).addScaledVector(B, Math.sin(a)), r = typeof rad === 'function' ? rad(i / (pts.length - 1), a) : rad[i]; row.push(this.v(p.clone().addScaledVector(n, r), n, k / seg * us, len * vs, col(i / (pts.length - 1), p), flex(i / (pts.length - 1), p))); } rows.push(row); });
    for (let i = 0; i < rows.length - 1; i++) for (let k = 0; k < seg; k++) { const a = rows[i][k], b = rows[i][k + 1], c = rows[i + 1][k], d = rows[i + 1][k + 1]; this.i.push(a, b, c, b, d, c); }
    if (cap) for (const [r, p, s] of [[rows[0], pts[0], -1], [rows.at(-1), pts.at(-1), 1]]) { const t = pts.at(-1).clone().sub(pts[0]).normalize().multiplyScalar(s), q = this.v(p, t, .5, .5, col(s > 0 ? 1 : 0, p)), e = r.map(j => this.v(new T.Vector3(this.p[j * 3], this.p[j * 3 + 1], this.p[j * 3 + 2]), t, .5, .5, col(s > 0 ? 1 : 0, p))); for (let k = 0; k < seg; k++) s > 0 ? this.i.push(q, e[k], e[k + 1]) : this.i.push(q, e[k + 1], e[k]); }
    return this;
  }
  quad(c, ax, ay, n, cell, col, flex, bend = 0) { // atlas cell card, optionally bent down its middle
    const cx = cell % 4, cy = Math.floor(cell / 4), u0 = cx / 4 + .003, u1 = (cx + 1) / 4 - .003, v1 = 1 - cy / 2 - .004, v0 = 1 - (cy + 1) / 2 + .004, z = ax.clone().cross(ay).normalize(); const cols = bend ? 2 : 1, id = [];
    for (let i = 0; i <= cols; i++) for (let j = 0; j < 2; j++) { const s = i / cols * 2 - 1, p = c.clone().addScaledVector(ax, s).addScaledVector(ay, j * 2 - 1).addScaledVector(z, -bend * s * s); id.push(this.v(p, typeof n === 'function' ? n(p) : n, lerp(u0, u1, i / cols), j ? v1 : v0, typeof col === 'function' ? col(p) : col, typeof flex === 'function' ? flex(p) : flex)); }
    for (let i = 0; i < cols; i++) { const a = id[i * 2], b = id[i * 2 + 2], d = id[i * 2 + 1], e = id[i * 2 + 3]; this.i.push(a, b, d, b, e, d); } return this;
  }
  add(g, m = null) { const b = this.p.length / 3, g2 = m ? g.clone().applyMatrix4(m) : g, P = g2.attributes.position, N = g2.attributes.normal, U = g2.attributes.uv, C = g2.attributes.color; for (let i = 0; i < P.count; i++) { this.p.push(P.getX(i), P.getY(i), P.getZ(i)); this.n.push(N.getX(i), N.getY(i), N.getZ(i)); this.u.push(U ? U.getX(i) : 0, U ? U.getY(i) : 0); C ? this.c.push(C.getX(i), C.getY(i), C.getZ(i)) : this.c.push(...(this.tint || [1, 1, 1])); this.f.push(0); } if (g2.index) for (let i = 0; i < g2.index.count; i++) this.i.push(b + g2.index.getX(i)); else for (let i = 0; i < P.count; i++) this.i.push(b + i); return this; }
  get tris() { return this.i.length / 3; }
  build() { const g = new T.BufferGeometry(); const F = (a, n) => new T.BufferAttribute(new Float32Array(a), n); g.setAttribute('position', F(this.p, 3)); g.setAttribute('normal', F(this.n, 3)); g.setAttribute('uv', F(this.u, 2)); g.setAttribute('color', F(this.c, 3)); g.setAttribute('flex', F(this.f, 1)); g.setIndex(this.p.length / 3 > 65535 ? new T.BufferAttribute(new Uint32Array(this.i), 1) : new T.BufferAttribute(new Uint16Array(this.i), 1)); g.computeBoundingSphere(); return g; }
}
// ------------------------------------------------------------ materials
const WIND = `
 #ifdef USE_INSTANCING
 vec3 wp=(instanceMatrix*vec4(transformed,1.)).xyz;
 #else
 vec3 wp=transformed;
 #endif
 {float g=sin(uTime*.55+wp.x*.045+wp.z*.06)*.5+.5;float a=flex*uAmp*(.35+.9*g);transformed+=a*vec3(sin(uTime*1.25+wp.x*.4+wp.y*.3)*.16+sin(uTime*4.1+wp.x*2.3+wp.y*3.1)*.03,sin(uTime*2.3+wp.z*1.7+wp.x)*.045,cos(uTime*1.05+wp.z*.45+wp.y*.35)*.15+sin(uTime*3.7+wp.z*2.7)*.03);}`;
export function foliageMat(o = {}) {
  const m = new T.MeshStandardMaterial({ map: o.map || tex('assets/leaves.webp'), alphaTest: .42, side: T.DoubleSide, roughness: .92, vertexColors: true, alphaToCoverage: true, envMapIntensity: .8, ...(o.mat || {}) });
  m.onBeforeCompile = s => { s.uniforms.uTime = wind; s.uniforms.uAmp = windAmp;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float flex;uniform float uTime,uAmp;').replace('#include <begin_vertex>', '#include <begin_vertex>\n' + WIND);
    s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;')
      .replace('#include <map_fragment>', `vec2 sz=vec2(textureSize(map,0));vec4 sampledDiffuseColor=texture2D(map,vMapUv);vec2 dx=dFdx(vMapUv*sz),dy=dFdy(vMapUv*sz);float mip=max(0.,.5*log2(max(dot(dx,dx),dot(dy,dy))));sampledDiffuseColor.a*=1.+mip*.28;diffuseColor*=sampledDiffuseColor;`)
      .replace('#include <aomap_fragment>', `{float occ=vColor.g;reflectedLight.indirectDiffuse*=.35+.75*occ;
        #if NUM_DIR_LIGHTS>0
        vec3 L=directionalLights[0].direction;vec3 Vv=normalize(vViewPosition);float th=pow(saturate(dot(-Vv,L)*.6+.4),2.)*.9+.25*saturate(-dot(normal,L));
        float sh=1.;
        #if defined(USE_SHADOWMAP)&&NUM_DIR_LIGHT_SHADOWS>0
        sh=receiveShadow?getShadow(directionalShadowMap[0],directionalLightShadows[0].shadowMapSize,directionalLightShadows[0].shadowIntensity,directionalLightShadows[0].shadowBias,directionalLightShadows[0].shadowRadius,vDirectionalShadowCoord[0]):1.;
        #endif
        reflectedLight.directDiffuse+=directionalLights[0].color*diffuseColor.rgb*vec3(1.25,1.15,.45)*th*(.25+.75*sh)*occ*.62;
        #endif
      }`); };
  m.customProgramCacheKey = () => 'fol'; return m;
}
export function barkMat(o = {}) {
  const m = new T.MeshStandardMaterial({ map: tex('assets/bark_c.jpg', true, true), normalMap: tex('assets/bark_n.jpg', false, true), roughness: .95, vertexColors: true, ...o });
  m.onBeforeCompile = s => { s.uniforms.uTime = wind; s.uniforms.uAmp = windAmp; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float flex;uniform float uTime,uAmp;').replace('#include <begin_vertex>', '#include <begin_vertex>\n' + WIND); }; m.customProgramCacheKey = () => 'brk'; return m;
}
// ------------------------------------------------------------ species
const SP = {
  palm: { palm: 1, h: 13, tr: .2, crown: [3.4, 2], cy: 11, clr: .6, shade: 3 },
  banyan: { h: 13, tr: .85, fork: 4.0, crown: [8.2, 3.6], cy: 9.8, cl: 22, cards: 30, size: 1.55, cell: 0, clr: 2.3, tint: [.80, .86, .72], roots: 15, shade: 9 },
  mango: { h: 10, tr: .42, fork: 2.6, crown: [4.6, 3.4], cy: 6.9, cl: 15, cards: 30, size: 1.25, cell: 1, clr: 1.7, tint: [.90, .92, .74], shade: 5 },
  ashoka: { h: 8, tr: .24, fork: 1.9, crown: [2.8, 2.8], cy: 5.2, cl: 11, cards: 26, size: 1.05, cell: 2, clr: 1.25, tint: [.95, .95, .9], shade: 3 },
  karnikara: { h: 7, tr: .20, fork: 1.8, crown: [2.7, 2.3], cy: 4.8, cl: 11, cards: 24, size: 1.0, cell: 3, clr: 1.2, tint: [1.0, .97, .85], shade: 3 },
  sal: { h: 21, tr: .46, fork: 9.5, crown: [4.0, 5.2], cy: 15.5, cl: 17, cards: 26, size: 1.45, cell: 7, clr: 1.7, tint: [.86, .92, .70], shade: 4 },
  teak: { h: 16, tr: .36, fork: 6.0, crown: [3.6, 4.2], cy: 11.5, cl: 14, cards: 26, size: 1.45, cell: 0, clr: 1.6, tint: [1.02, 1.0, .72], shade: 4 },
};
function palm(s, seed) { const r = rng(seed * 991), W = new Geo(), W1 = new Geo(), F = new Geo(), F1 = new Geo(), v3 = (x, y, z) => new T.Vector3(x, y, z), P = [], lx = (r() - .5) * 3, lz = (r() - .5) * 3; for (let i = 0; i <= 12; i++) { const t = i / 12; P.push(v3(lx * t * t, -.4 + t * (s.cy + .4), lz * t * t)); } const f = (t, a) => s.tr * (1 - .35 * t) * (1 + Math.exp(-t * 14) * .7) * (1 + .05 * Math.sin(t * 150)); W.tube(P, f, 12, { vs: .8, us: 1, col: () => [.85, .82, .76] }); W1.tube([P[0], P[4], P[8], P[12]], f, 5, { vs: .8, col: () => [.85, .82, .76] }); const top = P[12];
  for (const [G, n, m, w] of [[F, 30, 7, .62], [F1, 15, 4, .85]]) for (let i = 0; i < n; i++) { const a = i * 2.39996, e = 1.15 - i / n * 1.75, L = 3.1 + r() * .8, d = v3(Math.cos(a), 0, Math.sin(a)), sd = v3(-d.z, 0, d.x), id = []; let p = top.clone().add(v3(0, .15 + .3 * (1 - i / n), 0)), an = e; for (let j = 0; j <= m; j++) { const t = j / m, ww = w * (.35 + .65 * Math.sin(Math.min(1, t * 1.1 + .15) * Math.PI) ** .5), n2 = v3(-d.x * Math.sin(an), Math.cos(an), -d.z * Math.sin(an)).add(v3(0, .4, 0)).normalize(), c = (.45 + .6 * t) * (.8 + .3 * r()); for (const q of [-1, 0, 1]) id.push(G.v(p.clone().addScaledVector(sd, q * ww).addScaledVector(n2, -Math.abs(q) * ww * .45), n2, .125 + q * .029, .012 + t * .46, [c * .95, c, c * .75], .2 + t * .9)); p = p.clone().addScaledVector(d, Math.cos(an) * L / m).add(v3(0, Math.sin(an) * L / m, 0)); an -= 1.55 / m; } for (let j = 0; j < m; j++) for (let q = 0; q < 2; q++) { const b = j * 3 + q; G.i.push(id[b], id[b + 1], id[b + 3], id[b + 1], id[b + 4], id[b + 3]); } }
  return { bark: W.build(), bark1: W1.build(), leaf: F.build(), leaf1: F1.build(), tris: [W.tris + F.tris, W1.tris + F1.tris], r: 4.6, h: s.cy + 2.6 }; }
function growTree(k, seed) {
  if (SP[k].palm) return palm(SP[k], seed);
  const s = SP[k], r = rng(seed * 7919 + k.length * 31 + k.charCodeAt(0)), W = new Geo(), W1 = new Geo(), F = new Geo(), F1 = new Geo(), v3 = (x, y, z) => new T.Vector3(x, y, z);
  const lean = v3((r() - .5) * .9, 0, (r() - .5) * .9), trunk = []; for (let i = 0; i <= 7; i++) { const t = i / 7; trunk.push(v3(lean.x * t * t * 1.6 + Math.sin(t * 5 + seed) * .12 * s.h / 10, t * s.fork * 1.25 - .5 * (1 - t), lean.z * t * t * 1.6 + Math.cos(t * 4 + seed) * .12 * s.h / 10)); }
  const flare = (t, a) => s.tr * (1 - .42 * t) * (1 + Math.exp(-t * 9) * (.9 + .55 * Math.max(0, Math.sin(a * 5 + seed)) ** 1.5) + (k === 'banyan' ? .20 * Math.sin(a * 7 + t * 3) : .05 * Math.sin(a * 4 + t * 6))); const wc = (t, p) => { const q = .55 + .45 * ss(0, 1.6, p.y); return [q, q, q]; };
  const US = Math.max(1, Math.round(s.tr * 5)); W.tube(trunk, flare, 14, { vs: .35, us: US, col: wc }); W1.tube([trunk[0], trunk[1], trunk[3], trunk[7]], flare, 6, { vs: .35, us: US, col: wc });
  const top = trunk[7], cc = v3(top.x, s.cy, top.z), clus = [];
  for (let i = 0; i < s.cl; i++) { const y = 1 - (i + .5) / s.cl * 1.55, a = i * 2.39996 + r() * .5, q = Math.sqrt(Math.max(.04, 1 - y * y)) * (.72 + r() * .3); clus.push(v3(cc.x + Math.cos(a) * q * s.crown[0], cc.y + y * s.crown[1] * (.85 + .3 * r()), cc.z + Math.sin(a) * q * s.crown[0])); }
  // limbs reach for the leaf clusters, sharing the first stretch of wood
  clus.forEach((c, i) => { const base = trunk[4 + (i % 4)], mid = base.clone().lerp(c, .48); mid.y -= (c.y - base.y) * .10 - .25; mid.x += (r() - .5) * .8; mid.z += (r() - .5) * .8; const cv = new T.QuadraticBezierCurve3(base, mid, c), P = cv.getPoints(6), rr = s.tr * (.30 + .12 * r()); W.tube(P, t => rr * (1 - .82 * t) + .012, 6, { vs: .5, us: 2, col: () => [.62, .62, .62], flex: t => t * .35 }); if (i % 2 === 0) W1.tube([P[0], P[3], P[6]], t => rr * (1 - .8 * t) + .02, 4, { vs: .5, us: 2, col: () => [.6, .6, .6], flex: t => t * .35 });
    for (let j = 0; j < 4; j++) { const o = P[4], e = c.clone().add(v3(r() - .5, r() - .35, r() - .5).multiplyScalar(s.clr * 1.7)); W.tube([o, o.clone().lerp(e, .5).add(v3(0, .15, 0)), e], [rr * .28, rr * .16, .008], 4, { vs: .6, col: () => [.5, .5, .5], flex: t => .3 + t * .4 }); } });
  if (s.roots) for (let i = 0; i < s.roots; i++) { const a = r() * 6.28, q = (.22 + r() * .62) * s.crown[0], x = cc.x + Math.cos(a) * q, z = cc.z + Math.sin(a) * q, y1 = s.cy - 1.0 - r(), end = r() < .72 ? -.4 : 1.2 + r() * 2.5, P = []; for (let j = 0; j <= 6; j++) P.push(v3(x + Math.sin(j * 1.3 + i) * .10, lerp(y1, end, j / 6), z + Math.cos(j * 1.1 + i) * .10)); const R = end < 0 ? .05 + r() * .13 : .022; const f = t => R * (1 + (end < 0 ? .9 * ss(.8, 1, t) : -.5 * t)); W.tube(P, f, 6, { vs: .5, us: 1, col: () => [.7, .68, .62], flex: t => end < 0 ? 0 : t * .5 }); if (R > .09) W1.tube([P[0], P[6]], f, 4, { vs: .5, col: () => [.65, .63, .58] }); }
  const tint = s.tint, lo = s.cy - s.crown[1] * 1.1, card = (G, c, i, size, lod) => { const d = v3(r() * 2 - 1, r() * 2 - .8, r() * 2 - 1).normalize(), p = c.clone().addScaledVector(d, s.clr * (.35 + .75 * Math.cbrt(r()))); p.y -= Math.abs(d.x * d.z) * .3; const out = p.clone().sub(cc).normalize(), n = d.clone().multiplyScalar(.75).add(out).add(v3(r() - .5, r() * .5, r() - .5)).normalize(), ax = v3(0, 1, 0).cross(n).normalize(); if (ax.lengthSq() < .1) ax.set(1, 0, 0); const ay = n.clone().cross(ax), a = r() * 6.28, A = ax.clone().multiplyScalar(Math.cos(a)).addScaledVector(ay, Math.sin(a)), B = ax.clone().multiplyScalar(-Math.sin(a)).addScaledVector(ay, Math.cos(a)), z = size * (.75 + r() * .5);
    const vr = .82 + r() * .32, hue = r() * .14 - .05; G.quad(p, A.multiplyScalar(z), B.multiplyScalar(z), q => q.clone().sub(c).normalize().multiplyScalar(.9).add(q.clone().sub(cc).normalize()).add(v3(0, .25, 0)).normalize(), s.cell, q => { const e = Math.min(1, Math.hypot((q.x - cc.x) / s.crown[0], (q.y - cc.y) / s.crown[1], (q.z - cc.z) / s.crown[0])), l = Math.min(1, q.distanceTo(c) / (s.clr * 1.15)), o = (.26 + .74 * ss(.35, 1.05, e)) * (.50 + .5 * l) * (.72 + .28 * ss(lo, s.cy + s.crown[1] * .6, q.y)) * vr; return [tint[0] * o * (1 + hue), tint[1] * o, tint[2] * o * (1 - hue)]; }, .55 + r() * .45, lod ? 0 : size * .22); };
  clus.forEach(c => { for (let i = 0; i < s.cards; i++) card(F, c, i, s.size * .62, 0); for (let i = 0; i < Math.ceil(s.cards * .3); i++) card(F1, c, i, s.size * 1.02, 1); });
  return { bark: W.build(), bark1: W1.build(), leaf: F.build(), leaf1: F1.build(), tris: [W.tris + F.tris, W1.tris + F1.tris], r: Math.max(s.crown[0], s.crown[1]) + s.clr, h: s.cy + s.crown[1] + s.clr };
}
let TREES = null;
export async function makeTrees(renderer, prog = () => { }) {
  if (TREES) return TREES; const list = []; for (const k in SP) for (let v = 0; v < (k === 'banyan' ? 1 : 2); v++) { list.push({ k, ...growTree(k, v + 1), spec: SP[k] }); prog(); await 0; }
  await new Promise(e => { const t = tex('assets/leaves.webp'); const f = () => t.image && t.image.width ? e() : setTimeout(f, 30); f(); });
  // far trees are pictures of the near ones, taken once at start-up
  const N = list.length, C = 256, rt = new T.WebGLRenderTarget(C * N, C, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, colorSpace: T.NoColorSpace }); rt.texture.anisotropy = 4; const sc = new T.Scene(), cam = new T.OrthographicCamera(-1, 1, 1, -1, .1, 200), old = renderer.getClearColor(new T.Color()), oa = renderer.getClearAlpha();
  const lm = new T.MeshBasicMaterial({ map: tex('assets/leaves.webp'), alphaTest: .4, side: 2, vertexColors: true }), bm = new T.MeshBasicMaterial({ map: tex('assets/bark_c.jpg', true, true), vertexColors: true }); renderer.setClearColor(0x1a2208, 0); renderer.setRenderTarget(rt); renderer.clear();
  list.forEach((t, i) => { const g = new T.Group(); g.add(new T.Mesh(t.leaf, lm), new T.Mesh(t.bark, bm)); sc.add(g); const R = Math.max(t.r * 1.06, t.h / 2); t.iw = R; cam.left = -R; cam.right = R; cam.bottom = -R; cam.top = R; cam.position.set(0, t.h - R, 80); cam.updateProjectionMatrix(); t.ib = t.h - R * 2; rt.viewport.set(i * C, 0, C, C); rt.scissor.set(i * C, 0, C, C); rt.scissorTest = true; renderer.autoClear = false; renderer.setRenderTarget(rt); renderer.render(sc, cam); sc.remove(g); }); renderer.autoClear = true; renderer.setRenderTarget(null); renderer.setClearColor(old, oa);
  const mat = new T.MeshStandardMaterial({ map: rt.texture, alphaTest: .3, roughness: .9, side: T.DoubleSide, alphaToCoverage: true });
  mat.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 imp;varying vec2 vQ;').replace('#include <uv_vertex>', `#include <uv_vertex>\nvMapUv=vec2((uv.x+imp.x)/${N.toFixed(1)},uv.y);vQ=uv;`)
    .replace('#include <beginnormal_vertex>', 'vec3 iw=vec3(instanceMatrix[3]);vec3 fw=cameraPosition-iw;float dw=length(fw.xz);vec2 f2=fw.xz/max(dw,.01);vec3 rx=vec3(f2.y,0.,-f2.x);float pit=clamp(fw.y/length(fw),0.,.95);vec3 objectNormal=normalize(rx*(uv.x-.5)*1.5+vec3(0.,1.,0.)*(uv.y-.25)*1.2+vec3(f2.x,0.,f2.y)*.75);')
    .replace('#include <defaultnormal_vertex>', 'vec3 transformedNormal=normalize((viewMatrix*vec4(objectNormal,0.)).xyz);')
    .replace('#include <project_vertex>', 'float sc=length(vec3(instanceMatrix[1]));vec3 upv=normalize(mix(vec3(0.,1.,0.),vec3(-f2.x,.25,-f2.y),pit*pit));vec3 wq=iw+rx*(uv.x-.5)*2.*imp.y*sc*(imp.w>.5?-1.:1.)+vec3(0.,imp.z*sc,0.)+vec3(0.,imp.y*sc*pit*pit*.9,0.)+upv*uv.y*2.*imp.y*sc;vec4 mvPosition=viewMatrix*vec4(wq,1.);gl_Position=projectionMatrix*mvPosition;')
    .replace('#include <worldpos_vertex>', '').replace('#include <shadowmap_vertex>', '');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vQ;').replace('#include <map_fragment>', 'vec4 q=texture2D(map,vMapUv);q.rgb/=max(q.a,.2);diffuseColor*=q;').replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;').replace('#include <aomap_fragment>', `
      #if NUM_DIR_LIGHTS>0
      {vec3 L=directionalLights[0].direction;vec3 Vv=normalize(vViewPosition);reflectedLight.directDiffuse+=directionalLights[0].color*diffuseColor.rgb*vec3(1.2,1.1,.45)*pow(saturate(dot(-Vv,L)*.6+.4),2.)*.16;}
      #endif`); }; mat.customProgramCacheKey = () => 'imp' + N;
  return TREES = { list, mat, leaf: foliageMat(), bark: barkMat(), rt };
}
const M4 = new T.Matrix4(), Q4 = new T.Quaternion(), Y = new T.Vector3(0, 1, 0), P3 = new T.Vector3(), S3 = new T.Vector3();
export class Forest {
  constructor(trees, spots, lod = 1) { // spots: {x,y,z,k,s}
    this.T = trees; this.g = new T.Group(); this.lod = lod; this.last = new T.Vector3(1e9, 0, 0); this.ld = new T.Vector3(); const by = trees.list.map(() => []); const vari = {}; trees.list.forEach((t, i) => (vari[t.k] ||= []).push(i)); this.spots = spots;
    for (const s of spots) { const v = vari[s.k], i = v[Math.floor((s.v ?? Math.random()) * v.length) % v.length]; s.ry ??= Math.random() * 6.28; s.s ??= .8 + Math.random() * .45; s.t = i; s.m = new T.Matrix4().compose(P3.set(s.x, s.y, s.z), Q4.setFromAxisAngle(Y, s.ry), S3.set(s.s, s.s * (s.sy || 1), s.s)); s.rad = trees.list[i].spec.tr * s.s * 1.5; by[i].push(s); }
    this.by = by; this.sets = trees.list.map((t, i) => { const n = Math.max(1, by[i].length), a = Math.min(n, 40), b = Math.min(n, 260), mk = (g, m, c, sh) => { const x = new T.InstancedMesh(g, m, c); x.frustumCulled = false; x.castShadow = sh; x.receiveShadow = true; x.count = 0; this.g.add(x); return x; }; const im = new T.PlaneGeometry(1, 1); const at = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4); im.setAttribute('imp', at); const I = mk(im, trees.mat, n, false); I.receiveShadow = false; return { n, a, b, L0: [mk(t.bark, trees.bark, a, true), mk(t.leaf, trees.leaf, a, true)], L1: [mk(t.bark1, trees.bark, b, true), mk(t.leaf1, trees.leaf, b, true)], I, at }; });
  }
  update(cam, force) {
    const p = cam.position, d = cam.getWorldDirection(new T.Vector3()); if (!force && p.distanceToSquared(this.last) < 6 && d.dot(this.ld) > .985) return; this.last.copy(p); this.ld.copy(d); const r0 = 27 * this.lod, r1 = 82 * this.lod, hf = Math.min(1.45, cam.fov * cam.aspect * .5 * Math.PI / 180 + .42), cosf = Math.cos(hf), dl = Math.hypot(d.x, d.z) || 1, dx = d.x / dl, dz = d.z / dl, steep = Math.abs(d.y) > .8;
    this.sets.forEach((S, i) => { let a = 0, b = 0, c = 0; const t = this.T.list[i]; for (const s of this.by[i]) { const x = s.x - p.x, z = s.z - p.z, D = Math.hypot(x, z), H = Math.hypot(D, p.y - s.y - 6); const vis = steep || D < 34 || (x * dx + z * dz) / D > cosf; if (!vis) continue;
      if (H < r0 && a < S.a) { S.L0[0].setMatrixAt(a, s.m); S.L0[1].setMatrixAt(a++, s.m); } else if (H < r1 && b < S.b) { S.L1[0].setMatrixAt(b, s.m); S.L1[1].setMatrixAt(b++, s.m); } else { S.I.setMatrixAt(c, s.m); S.at.setXYZW(c++, i, t.iw, t.ib, s.ry > 3.14 ? 1 : 0); } }
      for (const m of S.L0) { m.count = a; m.instanceMatrix.needsUpdate = true; m.visible = a > 0; } for (const m of S.L1) { m.count = b; m.instanceMatrix.needsUpdate = true; m.visible = b > 0; } S.I.count = c; S.I.visible = c > 0; S.I.instanceMatrix.needsUpdate = true; S.at.needsUpdate = true; });
  }
}
// ------------------------------------------------------------ land
export class Land {
  // cfg: {h(x,z), mask(x,z)->{path,grass,shade}, box:[x0,z0,x1,z1], step, sand}
  constructor(cfg, q) {
    this.cfg = cfg; this.g = new T.Group(); const [x0, z0, x1, z1] = cfg.box, W = x1 - x0, D = z1 - z0, R = 512, px = new Uint16Array(R * R * 4), H = T.DataUtils.toHalfFloat; this.H = new Float32Array(R * R); this.R = R;
    for (let j = 0; j < R; j++) for (let i = 0; i < R; i++) { const x = x0 + i / (R - 1) * W, z = z0 + j / (R - 1) * D, h = cfg.h(x, z), m = cfg.mask(x, z, h), k = (j * R + i) * 4; this.H[j * R + i] = h; px[k] = H(h); px[k + 1] = H(m.path || 0); px[k + 2] = H(m.grass || 0); px[k + 3] = H(m.shade || 0); }
    this.map = new T.DataTexture(px, R, R, T.RGBAFormat, T.HalfFloatType); this.map.minFilter = this.map.magFilter = T.LinearFilter; this.map.needsUpdate = true; this.U = { hT: { value: this.map }, box: { value: new T.Vector4(x0, z0, W, D) } };
    const n = cfg.chunks || 6, st = cfg.step || 1.4, mat = this.mat = this._mat(cfg);
    for (let a = 0; a < n; a++) for (let b = 0; b < n; b++) { const cx = W / n, cz = D / n, sx = Math.round(cx / st), sz = Math.round(cz / st), g = new T.PlaneGeometry(cx, cz, sx, sz).rotateX(-Math.PI / 2), P = g.attributes.position, N = g.attributes.normal, ox = x0 + (a + .5) * cx, oz = z0 + (b + .5) * cz; for (let i = 0; i < P.count; i++) { const x = P.getX(i) + ox, z = P.getZ(i) + oz, h = cfg.h(x, z), e = .5; P.setXYZ(i, x, h, z); const nx = cfg.h(x - e, z) - cfg.h(x + e, z), nz = cfg.h(x, z - e) - cfg.h(x, z + e), l = Math.hypot(nx, 2 * e, nz); N.setXYZ(i, nx / l, 2 * e / l, nz / l); } g.computeBoundingSphere(); const m = new T.Mesh(g, mat); m.receiveShadow = true; m.castShadow = false; this.g.add(m); }
  }
  height(x, z) { const [x0, z0, x1, z1] = this.cfg.box, R = this.R, u = Math.min(R - 1.001, Math.max(0, (x - x0) / (x1 - x0) * (R - 1))), v = Math.min(R - 1.001, Math.max(0, (z - z0) / (z1 - z0) * (R - 1))), i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, H = this.H; return lerp(lerp(H[j * R + i], H[j * R + i + 1], a), lerp(H[(j + 1) * R + i], H[(j + 1) * R + i + 1], a), b); }
  _mat(cfg) {
    const t = n => ({ value: tex(`assets/g_${n}.jpg`, n.endsWith('_c'), true) }), m = new T.MeshStandardMaterial({ roughness: 1 });
    m.onBeforeCompile = s => { Object.assign(s.uniforms, { hT: this.U.hT, box: this.U.box, lc: t('litter_c'), ln: t('litter_n'), pc: t('path_c'), pn: t('path_n'), gc: t('grass_c'), gn: t('grass_n'), wet: { value: cfg.waterY ?? -99 }, sand: { value: cfg.sand || 0 } });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${NOISE}varying vec3 vW;uniform sampler2D hT,lc,ln,pc,pn,gc,gn;uniform vec4 box;uniform float wet,sand;vec3 gN;float gR;
        vec4 two(sampler2D a,vec2 p,float k){vec4 x=texture2D(a,p*.42),y=texture2D(a,(mat2(.8,.6,-.6,.8)*p)*.17+.37);return mix(x,y,k);}`)
        .replace('#include <map_fragment>', `vec2 p=vW.xz;vec4 mk=texture2D(hT,(p-box.xy)/box.zw);float dd=length(vViewPosition);float k2=smoothstep(.35,.65,ns(p*.21))*.85;k2=mix(k2,.75,smoothstep(12.,45.,dd));float br=fb(p*.9)*.5;
        vec4 L=two(lc,p,k2),Ln=two(ln,p,k2),Pp=two(pc,p,k2),Pn=two(pn,p,k2),G=two(gc,p,k2),Gn=two(gn,p,k2);
        float wp=clamp(mk.g*1.5+br*1.2-.55,0.,1.),wg=clamp(mk.b*1.6+fb(p*.33+9.)*1.0-.72,0.,1.);
        float hl=Ln.b+.35,hg=Gn.b*.9+wg*1.6-.35,hp=Pn.b*.7+wp*2.-.35;float mx=max(hl,max(hg,hp))-.22;vec3 w=max(vec3(hl,hg,hp)-mx,0.);w/=w.x+w.y+w.z;
        vec3 c=L.rgb*w.x+G.rgb*w.y+Pp.rgb*w.z;vec4 nn=Ln*w.x+Gn*w.y+Pn*w.z;c*=.78+.45*fb(p*.07+3.);
        if(sand>.5){vec3 sn=mix(vec3(.50,.36,.22),vec3(.66,.52,.35),fb(p*.6));sn*=.88+.24*ns(p*vec2(3.,14.)+fb(p)*3.);float sw=smoothstep(3.4,1.5,vW.y+br*2.);c=mix(c,sn,sw);nn=mix(nn,vec4(.5,.5,.5,1.),sw*.8);}
        float wt=smoothstep(.75,.0,vW.y-wet);c*=mix(vec3(1.),vec3(.42,.38,.33),wt);c*=1.-mk.a*.40*smoothstep(8.,50.,dd);
        gN=vec3(nn.xy*2.-1.,0.);gR=mix(1.,.35,wt)*mix(.82,1.,1.-nn.b);diffuseColor.rgb*=c*1.12;`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gR;')
        .replace('#include <normal_fragment_maps>', `{vec3 wn=inverseTransformDirection(normal,viewMatrix);wn=normalize(wn+vec3(gN.x,0.,-gN.y)*1.0*(1.-smoothstep(15.,60.,dd)*.7));normal=normalize((viewMatrix*vec4(wn,0.)).xyz);}`); };
    m.customProgramCacheKey = () => 'land'; return m;
  }
}
// Camera-following grass: one instanced patch wraps around the viewer and reads height and density from the land map.
export class Grass {
  constructor(land, q = 1, o = {}) {
    const G = o.span || 44, n = Math.floor((o.n || 15000) * q), g = new Geo(), r = rng(5), up = new T.Vector3(0, 1, 0);
    for (let b = 0; b < 7; b++) { const a = r() * 6.28, d = r() * .24, w = .011 + r() * .008, h = .22 + r() * .30, x = Math.cos(a * 3) * d, z = Math.sin(a * 3) * d, tx = Math.cos(a), tz = Math.sin(a), bx = -tz * .5, bz = tx * .5, id = []; for (let i = 0; i <= 3; i++) { const t = i / 3, ww = w * (1 - t * .92), c = .25 + .75 * t; for (const s of [-1, 1]) id.push(g.v(new T.Vector3(x + tx * ww * s + bx * h * t * t, h * t * (1 - .18 * t), z + tz * ww * s + bz * h * t * t), up, s * .5 + .5, t, [c, c, c], t)); } for (let i = 0; i < 3; i++) { const k = i * 2; g.i.push(id[k], id[k + 1], id[k + 2], id[k + 1], id[k + 3], id[k + 2]); } }
    const geo = new T.InstancedBufferGeometry().copy(g.build()); geo.instanceCount = n; const O = new Float32Array(n * 4); for (let i = 0; i < n; i++) { O[i * 4] = r() * G; O[i * 4 + 1] = r() * G; O[i * 4 + 2] = r() * 6.28; O[i * 4 + 3] = r(); } geo.setAttribute('off', new T.InstancedBufferAttribute(O, 4));
    this.u = { hT: land.U.hT, box: land.U.box, cen: { value: new T.Vector3() }, push: { value: Array.from({ length: 4 }, () => new T.Vector3(0, -99, 0)) } }; const m = new T.MeshStandardMaterial({ side: T.DoubleSide, roughness: .7, color: 0xffffff });
    m.onBeforeCompile = s => { Object.assign(s.uniforms, this.u, { uTime: wind, uAmp: windAmp }); s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${NOISE}attribute vec4 off;attribute float flex;varying vec3 vG;uniform sampler2D hT;uniform vec4 box;uniform vec3 cen,push[4];uniform float uTime,uAmp;`)
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal=vec3(0.,1.,0.);').replace('#include <begin_vertex>', `vec3 transformed=position;vec2 bp=off.xy;bp+=floor((cen.xz-bp)/${G.toFixed(1)}+.5)*${G.toFixed(1)};vec4 mk=texture2D(hT,(bp-box.xy)/box.zw);float dc=distance(bp,cen.xz);float den=mk.b*1.25+ (ns(bp*.33+9.)-.62)*1.1-mk.g*1.6;float keep=smoothstep(off.w-.05,off.w+.12,den)*(1.-smoothstep(${(G * .36).toFixed(1)},${(G * .5).toFixed(1)},dc));
       float cs=cos(off.z),sn=sin(off.z);transformed.xz=mat2(cs,sn,-sn,cs)*transformed.xz;float hh=(.6+.8*ns(bp*.6))*keep;transformed*=vec3(max(hh,.0)*1.1,hh,max(hh,.0)*1.1);float gu=sin(uTime*1.4+bp.x*.35+bp.y*.25)*.5+.5;float f=flex*flex*uAmp;transformed.xz+=f*vec2(.10*gu+sin(uTime*3.+off.z*3.)*.03,.06*gu+cos(uTime*2.6+off.z*5.)*.03);
       for(int i=0;i<4;i++){vec2 d=bp-push[i].xz;float l=length(d);float k=smoothstep(.75,.15,l)*flex;transformed.xz+=d/max(l,.05)*k*.3;transformed.y*=1.-k*.75;}
       transformed+=vec3(bp.x,mk.r-.015,bp.y);float v=ns(bp*.5+3.);vG=mix(mix(vec3(.105,.155,.028),vec3(.20,.22,.055),v),vec3(.36,.29,.11),smoothstep(.86,.97,off.w)*.9)*mix(.30,1.15,flex);`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vG;').replace('#include <color_fragment>', 'diffuseColor.rgb*=vG;').replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;').replace('#include <aomap_fragment>', `
      #if NUM_DIR_LIGHTS>0
      {vec3 L=directionalLights[0].direction;vec3 Vv=normalize(vViewPosition);float sh=1.;
      #if defined(USE_SHADOWMAP)&&NUM_DIR_LIGHT_SHADOWS>0
      sh=receiveShadow?getShadow(directionalShadowMap[0],directionalLightShadows[0].shadowMapSize,directionalLightShadows[0].shadowIntensity,directionalLightShadows[0].shadowBias,directionalLightShadows[0].shadowRadius,vDirectionalShadowCoord[0]):1.;
      #endif
      reflectedLight.directDiffuse+=directionalLights[0].color*diffuseColor.rgb*vec3(1.3,1.2,.5)*pow(saturate(dot(-Vv,L)*.6+.4),2.)*.35*sh;}
      #endif`); }; m.customProgramCacheKey = () => 'grass' + G;
    this.mesh = new T.Mesh(geo, m); this.mesh.frustumCulled = false; this.mesh.receiveShadow = true;
  }
  update(p) { this.u.cen.value.copy(p); }
}
// Static scatter (ferns, shrubs, tufts, rocks) redrawn from a grid around the camera.
export function rockGeo(seed) { const g = new T.IcosahedronGeometry(1, 3), P = g.attributes.position, c = []; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i); let d = .72 + .55 * fbm(x * 1.3 + seed * 9, z * 1.3 + y * 1.7 + seed, 4); const q = Math.round(d * 6) / 6; d = d * .6 + q * .4; P.setXYZ(i, x * d, y * d * .68, z * d); } g.computeVertexNormals(); const N = g.attributes.normal; for (let i = 0; i < P.count; i++) { const m = ss(.35, .9, N.getY(i)) * fbm(P.getX(i) * 3 + 5, P.getZ(i) * 3) * 1.7, k = .6 + .4 * ss(-.4, .3, P.getY(i)), n = .8 + .5 * noise(P.getX(i) * 7, P.getZ(i) * 7 + P.getY(i) * 5); c.push(lerp(.30, .15, Math.min(1, m)) * k * n, lerp(.27, .19, Math.min(1, m)) * k * n, lerp(.235, .06, Math.min(1, m)) * k * n); } g.setAttribute('color', new T.Float32BufferAttribute(c, 3)); return g; }
export const PROPS = () => { const mk = (cell, n, w, h, tint) => { const G = new Geo(); for (let i = 0; i < n; i++) { const a = i / n * Math.PI + .2, ax = new T.Vector3(Math.cos(a) * w, 0, Math.sin(a) * w), out = new T.Vector3(-Math.sin(a), 0, Math.cos(a)); G.quad(new T.Vector3(out.x * .06, h * .94, out.z * .06), ax, new T.Vector3(0, h, 0), p => new T.Vector3(p.x * .8, .9, p.z * .8).normalize(), cell, p => { const k = .32 + .75 * ss(0, h * 1.5, p.y); return tint.map(t => t * k); }, p => ss(0, h * 2, p.y) * .22); } return G.build(); }; return { fern: mk(4, 3, .62, .42, [.95, 1, .8]), shrub: mk(6, 3, .85, .72, [.95, .95, .85]), tuft: mk(5, 3, .5, .42, [1, 1, .9]) }; };
export class Scatter {
  constructor(items, kinds, R = 46) { this.g = new T.Group(); this.items = items; this.R = R; this.last = new T.Vector3(1e9, 0, 0); this.sets = {}; for (const k in kinds) { const { geo, mat, shadow, r } = kinds[k], L = items.filter(i => i.k === k), n = Math.max(1, Math.min(L.length, 1600)), m = new T.InstancedMesh(geo, mat, n); m.frustumCulled = false; m.count = 0; m.castShadow = !!shadow; m.receiveShadow = true; this.g.add(m); L.forEach(s => s.m = new T.Matrix4().compose(P3.set(s.x, s.y, s.z), Q4.setFromAxisAngle(Y, s.ry), S3.set(s.s, s.s * (s.sy || 1), s.s))); this.sets[k] = { m, L, n, r: r || R }; } }
  update(cam, force) { const p = cam.position; if (!force && p.distanceToSquared(this.last) < 9) return; this.last.copy(p); for (const S of Object.values(this.sets)) { let n = 0; const r2 = S.r * S.r; for (const s of S.L) { const x = s.x - p.x, z = s.z - p.z; if (x * x + z * z < r2 && n < S.n) S.m.setMatrixAt(n++, s.m); } S.m.count = n; S.m.visible = n > 0; S.m.instanceMatrix.needsUpdate = true; } }
}
export function water(land, o = {}) {
  const [x0, z0, x1, z1] = o.box || land.cfg.box, g = new T.PlaneGeometry(x1 - x0, z1 - z0, o.seg || 1, o.seg || 1).rotateX(-Math.PI / 2).translate((x0 + x1) / 2, 0, (z0 + z1) / 2);
  const u = { ...fogUniforms(), hT: land.U.hT, box: land.U.box, uT: wind, calm: { value: o.calm ?? 1 }, sea: { value: o.sea ? 1 : 0 }, deep: { value: new T.Color(...(o.deep || [.012, .045, .040])) }, shal: { value: new T.Color(...(o.shallow || [.10, .16, .09])) }, zen: { value: new T.Vector3() }, hor: { value: new T.Vector3() }, sunC: { value: new T.Vector3() }, flow: { value: new T.Vector2(...(o.flow || [1, 0])) }, trees: { value: o.trees ?? .8 } };
  const m = new T.ShaderMaterial({ transparent: true, fog: true, uniforms: u, vertexShader: `varying vec3 vW;uniform float uT,sea;${T.ShaderChunk.fog_pars_vertex}\nvoid main(){vec4 w=modelMatrix*vec4(position,1.);if(sea>.5){w.y+=sin(w.x*.10+uT*.7)*.16+sin(w.z*.16+w.x*.05+uT*.95)*.20+sin(w.z*.42+uT*1.6+w.x*.2)*.06;}vW=w.xyz;vec4 mvPosition=viewMatrix*w;gl_Position=projectionMatrix*mvPosition;${T.ShaderChunk.fog_vertex}\n}`,
    fragmentShader: `${NOISE}varying vec3 vW;uniform sampler2D hT;uniform vec4 box;uniform float uT,calm,sea,trees;uniform vec3 deep,shal,zen,hor,sunC;uniform vec2 flow;${T.ShaderChunk.fog_pars_fragment}
     float wh(vec2 p){float t=uT;vec2 f=flow*t;return fb(p*.55-f*.35)*.55+ns(p*1.9-f*.9+t*.2)*.22+ns(p*4.6-f*1.4-t*.3)*.09;}
     void main(){vec2 q=(vW.xz-box.xy)/box.zw;float inb=step(0.,q.x)*step(q.x,1.)*step(0.,q.y)*step(q.y,1.);float bed=mix(-8.,texture2D(hT,clamp(q,0.,1.)).r,inb);float dep=vW.y-bed;if(dep<.0)discard;vec3 V=normalize(cameraPosition-vW);float dist=length(cameraPosition-vW);float e=.06+dist*.004;float a=wh(vW.xz),b=wh(vW.xz+vec2(e,0.)),c=wh(vW.xz+vec2(0.,e));float amp=(sea>.5?.55:.16)*calm/(1.+dist*.02);vec3 N=normalize(vec3((a-b)/e*amp,1.,(a-c)/e*amp));
     float fr=.02+.98*pow(1.-max(dot(N,V),0.),5.);vec3 R=reflect(-V,N);R.y=abs(R.y);vec3 sky=mix(hor,zen,pow(smoothstep(0.,.75,R.y),.55));float tl=smoothstep(.10+.16*fb(vec2(atan(R.x,R.z)*7.,2.)),.0,R.y-.10)*trees;sky=mix(sky,fogColor*.55+vec3(.01,.02,.005),tl);
     vec3 body=mix(shal,deep,1.-exp(-dep*(sea>.5?.35:1.3)));body*=.35+.65*dot(sunC,vec3(.33))*.35;vec3 S=normalize(uSunDir);float sp=pow(max(dot(R,S),0.),sea>.5?220.:420.)*(sea>.5?7.:10.)*(1.-tl);vec3 col=mix(body,sky,fr)+sunC*sp;
     float fo=smoothstep(.22,.0,dep-.10*fb(vW.xz*2.4+uT*.3))*.35;if(sea>.5){float w=sin(dep*3.4-uT*1.1+fb(vW.xz*.3)*4.)*.5+.5;fo=smoothstep(1.3,.0,dep)*smoothstep(.72,.98,w+.25*ns(vW.xz*3.))*.9+smoothstep(.18,.0,dep)*.8;}col=mix(col,vec3(.75)*(.25+.35*sunC),clamp(fo*ns(vW.xz*7.+uT*.4)*1.5,0.,.85));
     float al=smoothstep(0.,sea>.5?.35:.55,dep)*.55+.45*smoothstep(.2,1.4,dep);gl_FragColor=vec4(col,clamp(al+fr*.5+fo,0.,1.));${T.ShaderChunk.fog_fragment}\n}` });
  const w = new T.Mesh(g, m); w.position.y = o.y ?? 0; w.renderOrder = 2; w.sync = E => { const L = E.L; u.zen.value.set(...L.zen); u.hor.value.set(...L.hor); u.sunC.value.set(...L.sun).multiplyScalar(L.si * .3); }; w.u = u; return w;
}
// Drifting motes and falling leaves or petals that wrap around the viewer.
export class Motes {
  constructor(n = 260, { col = [1, .85, .55], size = .018, span = 16, rise = .06, glow = 1 } = {}) { const g = new T.BufferGeometry(), P = new Float32Array(n * 3), S = new Float32Array(n); for (let i = 0; i < n; i++) { P[i * 3] = Math.random() * span; P[i * 3 + 1] = Math.random() * span; P[i * 3 + 2] = Math.random() * span; S[i] = Math.random(); } g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('s', new T.BufferAttribute(S, 1)); this.u = { uT: wind, col: { value: new T.Color(...col) }, a: { value: glow }, ph: { value: innerHeight } };
    this.mesh = new T.Points(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: this.u, vertexShader: `attribute float s;uniform float uT,ph;varying float f;void main(){float G=${span.toFixed(1)};vec3 p=position+vec3(sin(uT*.3+s*40.)*.6,uT*${rise.toFixed(3)}*(.5+s),cos(uT*.24+s*70.)*.6);p+=floor((cameraPosition-p)/G+.5)*G;vec4 v=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;f=(1.-smoothstep(G*.3,G*.5,-v.z))*smoothstep(.8,3.,-v.z)*(.35+.65*sin(uT*1.3+s*90.)*sin(uT*1.3+s*90.));gl_PointSize=clamp(${size.toFixed(4)}*ph*projectionMatrix[1][1]*(.5+s)/-v.z,1.,7.);}`, fragmentShader: 'uniform vec3 col;uniform float a;varying float f;void main(){float d=length(gl_PointCoord-.5);gl_FragColor=vec4(col*smoothstep(.5,.0,d)*f*a,1.);}' })); this.mesh.frustumCulled = false; }
}
export class Falling {
  constructor(n = 90, { cols = [[.55, .30, .08], [.62, .42, .10], [.30, .34, .08]], size = .045, span = 24, speed = .7 } = {}) { const g = new T.InstancedBufferGeometry(), q = new T.CircleGeometry(1, 6).scale(.5, 1, 1); g.index = q.index; g.setAttribute('position', q.attributes.position); g.setAttribute('normal', q.attributes.normal); g.setAttribute('uv', q.attributes.uv); const O = new Float32Array(n * 4), C = new Float32Array(n * 3); for (let i = 0; i < n; i++) { O.set([Math.random() * span, Math.random() * span, Math.random() * span, Math.random()], i * 4); C.set(cols[i % cols.length], i * 3); } g.setAttribute('off', new T.InstancedBufferAttribute(O, 4)); g.setAttribute('cc', new T.InstancedBufferAttribute(C, 3)); g.instanceCount = n; this.n = n; this.sp = { value: speed };
    const m = new T.MeshStandardMaterial({ side: T.DoubleSide, roughness: .7 }); m.onBeforeCompile = s => { s.uniforms.uT = wind; s.uniforms.sp = this.sp; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 off;attribute vec3 cc;varying vec3 vC;uniform float uT,sp;').replace('#include <begin_vertex>', `float G=${span.toFixed(1)},t=uT*sp*(.7+off.w*.6);vec3 b=off.xyz+vec3(sin(t*1.3+off.w*30.)*.9+uT*.25,-t,cos(t*1.1+off.w*50.)*.8);b+=floor((cameraPosition-b)/G+.5)*G;float a=t*2.3+off.w*20.,c2=t*1.7+off.w*9.;vec3 transformed=position*${size.toFixed(4)}*(.6+off.w);transformed.yz=mat2(cos(a),sin(a),-sin(a),cos(a))*transformed.yz;transformed.xz=mat2(cos(c2),sin(c2),-sin(c2),cos(c2))*transformed.xz;transformed+=b;vC=cc;`); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vC;').replace('#include <color_fragment>', 'diffuseColor.rgb*=vC;'); }; m.customProgramCacheKey = () => 'fall' + span + size; this.mesh = new T.Mesh(g, m); this.mesh.frustumCulled = false; }
}
