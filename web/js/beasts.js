// Procedural motion for the deer, the chariot mules and Jatayu.
import * as T from 'three';
import * as C from './character.js'; import * as M from './mats.js';
const E = new T.Euler(), Q = new T.Quaternion(), S = Math.sin, L = T.MathUtils.lerp, cl = T.MathUtils.clamp;
const eyeB = { iris: '1.05', redAmt: '.1', c1: '.05,.025,.012', c2: '.02,.012,.008' };
export async function deer(golden = true) {
  const c = new C.Character(await C.loadChr('assets/deer.bin'), { coat: M.deerCoat(golden), hoof: M.lapis(golden), antler: M.antler(golden), earL: M.deerEar(golden), earR: M.deerEar(golden), eye: C.eyeMat(eyeB) });
  if (!golden) c.meshes.antlers.visible = false;
  // hair: thin see-through copies of the skin, each a little further out
  if (golden && !C.lowDetail.value) { const b = c.meshes.body, n = 7; for (let i = 1; i <= n; i++) { const s = new T.SkinnedMesh(b.geometry, M.deerCoat(true, i / n, .0085)); s.frustumCulled = false; s.receiveShadow = true; s.name = 'hair' + i; c.root.add(s); s.bind(c.skeleton, c.root.matrixWorld); } }
  return quad(c, 1);
}
export async function mule() { return quad(new C.Character(await C.loadChr('assets/mule.bin'), { coat: M.muleCoat(), hoof: M.horn(), hair: M.hair(), gold: M.gold(), armor: M.armor(), plain: M.std('rama', {}).plain, eye: C.eyeMat({ iris: '.75', red: '1.,.12,.02', redAmt: '1.4', c1: '1.6,.35,.03', c2: '.9,.05,.01' }) }), 1.32); }
function quad(c, q) {
  const B = c.bones, base = c.rest; c.gait = 'idle'; c.speed = 0; c.ph = Math.random() * 6; c.t = Math.random() * 10; c.neckDown = 0; c.nd = 0; c.look = 0; c.leap = 0; c.die = 0; c.w = { walk: 0, run: 0 };
  const R = (b, x, y = 0, z = 0) => { E.set(x, y, z); B[b].quaternion.setFromEuler(E); };
  c.update = (dt) => {
    c.t += dt; const v = c.speed / q, run = cl((v - 2.2) / 2.5, 0, 1), wk = cl(v / 1.0, 0, 1) * (1 - run); c.w.walk += (wk - c.w.walk) * Math.min(1, dt * 6); c.w.run += (run - c.w.run) * Math.min(1, dt * 6); const w = c.w.walk, r = c.w.run;
    c.ph += dt * (w * (3.2 + v * 2.6) + r * (7.5 + v * .55)); const p = c.ph, t = c.t; c.nd += (c.neckDown - c.nd) * Math.min(1, dt * 2.2); const nd = c.nd * (1 - r);
    // gallop: gathered and extended phases; walk: four-beat
    const leg = (P, front) => { const s = S(P), k = Math.max(0, S(P + 1.3)); return front ? [-.30 * w * s - .85 * r * s, .55 * w * k + 1.35 * r * k, .5 * w * k + .9 * r * k] : [-.28 * w * s - .80 * r * s, -.35 * w * k - .75 * r * k, .45 * w * k + 1.0 * r * k]; };
    const o = { L: 0, R: 1 }; for (const s of 'LR') { const f = leg(L(p + o[s] * Math.PI, p + o[s] * .5, r > .5 ? 1 : 0), true), h = leg(L(p + o[s] * Math.PI + 1.6, p + o[s] * .4 + 2.7, r > .5 ? 1 : 0), false), lp = c.leap;
      R('fu' + s, f[0] - lp * .9); R('fl' + s, f[1] * .9 + lp * 1.5); R('fc' + s, f[1] * .3 + lp * .3); R('fh' + s, f[2] * .8 - .1 * w); R('hu' + s, h[0] + lp * .75); R('hl' + s, -h[1] * .8 - lp * .2); R('hc' + s, h[1] * 1.0 + lp * .1); R('hh' + s, h[2] * .8); }
    const g = S(p * 1) * r; B.hips.position.copy(base.hips); B.hips.position.y += (Math.abs(S(p)) * .03 * w + (S(p + .8) * .10 + .02) * r) * q - c.die * .72 * q; R('hips', g * .16 + c.leap * -.12, 0, c.die * 1.35); R('spine', -g * .20 + S(t * 1.6) * .008); R('chest', -g * .14);
    R('neck', .10 * r + g * .20 + nd * 1.15 + S(t * .7) * .02 - .06 * S(p * 2) * w, c.look * .35); R('neck2', -.15 * r + nd * .75, c.look * .35); R('head', -g * .15 - .05 * r - nd * .35 + S(t * .9) * .03, c.look * .35, S(t * .5) * .04); R('jaw', nd > .7 ? Math.max(0, S(t * 7)) * .12 : 0);
    const e1 = Math.max(0, S(t * 1.9)) ** 8 * .6; R('earL', 0, -.3 * r - e1, -.3 * r); R('earR', 0, .3 * r + Math.max(0, S(t * 1.3 + 2)) ** 8 * .6, .3 * r); R('tail', -.4 * r + S(t * 2.6) * .05, S(t * 5) * .2 * (1 - r)); R('tail2', -.3 * r, S(t * 5 + 1) * .25);
    c.root.updateMatrixWorld(true);
  }; c.update(0); return c;
}
export async function jatayu() {
  const f = C.tex('assets/feather.png'); const c = new C.Character(await C.loadChr('assets/jatayu.bin'), { feathered: M.downy(), feather: M.feather(f), gold: M.gold(), armor: M.armor(), gem: M.gem(), rudra: M.rudra(), beak: M.beak(), brow: M.std('rama', {}).plain, scale: M.scaly(), horn: M.horn(), eye: C.eyeMat({ iris: '.95', c1: '.95,.42,.03', c2: '.45,.12,.01', redAmt: '.3' }) });
  const B = c.bones, R = (b, x, y = 0, z = 0) => { E.set(x, y, z, 'YXZ'); B[b].quaternion.setFromEuler(E); };
  // state: flap 0..1 power, fold 0..1 (dive or perched), strike 0..1 talons forward, hurt 0..1
  Object.assign(c, { t: 0, ph: 0, flap: .5, fold: 0, strike: 0, hurt: 0, cry: 0, headYaw: 0, perch: 0, _f: .5, _d: 0, _s: 0, _p: 0 });
  c.update = dt => { c.t += dt; const k = Math.min(1, dt * 5); c._f += (c.flap - c._f) * k; c._d += (c.fold - c._d) * k; c._s += (c.strike - c._s) * Math.min(1, dt * 9); c._p += (c.perch - c._p) * Math.min(1, dt * 3); const a = c._f * (1 - c._p), d = Math.max(c._d, 0), P = c._p; c.ph += dt * (2.2 + 4.2 * a); const p = c.ph;
    const up = S(p), lag = S(p - .7), lg2 = S(p - 1.35), am = .16 + .62 * a; for (const s of 'LR') { const m = s === 'L' ? 1 : -1, sh = up * am + .12 - .25 * d;
      R('w1' + s, -.12 * a * Math.cos(p), m * (d * .75 + P * 1.05), m * (sh * (1 - P) + P * -.35)); R('w2' + s, .10 * a * Math.cos(p), m * (-.10 * a * Math.max(0, up) - d * 1.0 - P * 2.15), m * (lag * am * .55 - .05)); R('w3' + s, 0, m * (.25 * Math.max(0, lag) * a + d * .85 + P * 1.9), m * (lg2 * am * .50 - .04)); R('w4' + s, 0, m * d * .2, m * lg2 * am * .35);
      const st = c._s; R('leg' + s, L(L(.95, 0, P), -.9, st), 0, m * .10); R('shank' + s, L(L(.75, 0, P), -.75, st)); R('foot' + s, L(L(.6, 0, P), .4, st)); }
    B.hips.position.y = c.rest.hips.y - up * am * .16 * (1 - P); R('hips', -P * .75); R('chest', -.04 * lag * a); R('neck', .10 - P * .10 + .05 * lag * a, c.headYaw * .3); R('neck2', .10 + P * .55, c.headYaw * .3); R('head', .10 - .05 * lag * a + P * .30, c.headYaw * .4 + S(c.t * .8) * .05); R('jaw', .10 + c.cry * .5); R('tail', .05 * lag * a + d * .1 + P * .35 - c._s * .35, 0, S(c.t * .9) * .06);
    c.root.updateMatrixWorld(true); }; c.update(0); return c;
}
