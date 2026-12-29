import { bytes } from './data.js';
// Clip playback, layering, procedural gaze/breath/blink and two-bone IK on the shared skeleton.
import * as T from 'three';
let DB = null;
export async function loadAnims(url = 'assets/anims.bin') {
  if (DB) return DB; const ab = await bytes(url), dv = new DataView(ab), hl = dv.getUint32(4, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(ab, 8, hl))), b0 = 8 + hl;
  for (const c of Object.values(h.clips)) { c.Q = new Int16Array(ab, b0 + c.q, c.n * h.bones.length * 4); c.H = new Int16Array(ab, b0 + c.h, c.n * 3); c.dur = c.n / c.fps; }
  return DB = h;
}
const qa = new T.Quaternion(), qb = new T.Quaternion(), va = new T.Vector3(), vb = new T.Vector3(), vc = new T.Vector3(), vd = new T.Vector3(), ve = new T.Vector3(), qc = new T.Quaternion(), qd = new T.Quaternion();
const UPPER = new Set(['spine2', 'chest', 'neck', 'head', 'clavL', 'clavR', 'uarmL', 'uarmR', 'farmL', 'farmR', 'handL', 'handR']);
const E = new T.Euler();
export class Animator {
  constructor(ch) {
    this.c = ch; this.k = 0; this.layers = []; this.upper = null; this.t = Math.random() * 9; this.leg = (ch.abs.thighL.y - ch.abs.footL.y) / DB.legs; this.hip0 = ch.abs.hips.y;
    this.gaze = null; this.gazeW = 0; this.curl = .32; this.curlR = null; this.curlL = null; this.nextBlink = 2; this.blinkT = 9; this.ik = {}; this.lean = 0; this.breath = 1; this.expr = {}; this.exprNow = {}; this.talk = 0; this.post = null;
    this.legSpread = .0;
  }
  play(name, { fade = .3, speed = 1, loop = true, at = 0, onEnd = null, hold = true } = {}) {
    const top = this.layers.at(-1); if (top && top.name === name && loop) { top.speed = speed; return top; }
    const c = DB.clips[name]; if (!c) throw new Error('clip ' + name);
    const L = { name, c, t: at, speed, loop, w: this.layers.length ? 0 : 1, fade, onEnd, hold }; this.layers.push(L); return L;
  }
  playUpper(name, { fade = .3, speed = 1, loop = false, at = 0, to = null, onEnd = null } = {}) { this.upper = { name, c: DB.clips[name], t: at, speed, loop, w: 0, fade, to, onEnd, out: false }; return this.upper; }
  stopUpper(fade = .3) { if (this.upper) { this.upper.out = true; this.upper.fade = fade; } }
  _sample(L, b, bi, out) {
    const n = L.c.n, f = L.t * L.c.fps; let i = Math.floor(f), j = i + 1; const u = f - i; if (L.loop) { i = ((i % n) + n) % n; j = (i + 1) % n; } else { i = Math.min(i, n - 1); j = Math.min(j, n - 1); }
    const N = DB.bones.length, q = L.c.Q, a = (i * N + bi) * 4, d = (j * N + bi) * 4; out.set(q[a], q[a + 1], q[a + 2], q[a + 3]).normalize(); qb.set(q[d], q[d + 1], q[d + 2], q[d + 3]).normalize(); out.slerp(qb, u); return [i, j, u];
  }
  update(dt) {
    this.t += dt; const B = this.c.bones, bones = DB.bones;
    for (const L of this.layers) { const p = L.t; L.t += dt * L.speed; if (L.w < 1) L.w = Math.min(1, L.w + dt / Math.max(L.fade, .001)); if (!L.loop && L.t >= L.c.dur && p < L.c.dur && L.onEnd) { const f = L.onEnd; L.onEnd = null; f(); } }
    let top = this.layers.length - 1; while (top > 0 && this.layers[top].w < 1) top--; if (top > 0) this.layers.splice(0, top);
    let hx = 0, hy = 0, hz = 0;
    bones.forEach((b, bi) => {
      this.layers.forEach((L, li) => { const [i, j, u] = this._sample(L, b, bi, qa); const w = L.w * L.w * (3 - 2 * L.w);
        if (!li) qc.copy(qa); else qc.slerp(qa, w);
        if (!bi) { const H = L.c.H, g = k => (H[i * 3 + k] * (1 - u) + (L.loop && j < i ? H[i * 3 + k] : H[j * 3 + k]) * u) / 4000; const x = g(0), y = g(1), z = g(2); if (!li) { hx = x; hy = y; hz = z; } else { hx += (x - hx) * w; hy += (y - hy) * w; hz += (z - hz) * w; } } });
      const U = this.upper; if (U && UPPER.has(b)) { this._sample(U, b, bi, qa); const w = U.w * U.w * (3 - 2 * U.w) * (b === 'spine2' ? .5 : 1); qc.slerp(qa, w); }
      B[b].quaternion.copy(qc);
    });
    if (this.upper) { const U = this.upper; U.t += dt * U.speed; if (U.to != null) U.t = Math.min(U.t, U.to); U.w = U.out ? U.w - dt / U.fade : Math.min(1, U.w + dt / U.fade); if (!U.loop && U.to == null && U.t > U.c.dur - U.fade && !U.out) { U.out = true; U.onEnd && U.onEnd(); } if (U.out && U.w <= 0) this.upper = null; }
    const s = this.leg; B.hips.position.set(hx * s, this.hip0 + (hy - DB.hipRest) * s, hz * s);
    // fingers: relaxed curl, or grip
    for (const S of 'LR') { const g = this['curl' + S] ?? this.curl, m = S === 'L' ? 1 : -1; for (let f = 2; f <= 5; f++) for (let k = 1; k <= 3; k++) { const a = g * (.55 + .13 * f) * (k === 1 ? .8 : 1.1); B[`f${f}${k}${S}`].quaternion.setFromAxisAngle(this.c.curlAxis[S], a * 1.25); }
      for (let k = 1; k <= 3; k++) B[`f1${k}${S}`].quaternion.setFromAxisAngle(this.c.thumbAxis[S], g * .5 * (k === 1 ? .5 : 1)); }
    // breathing
    const br = Math.sin(this.t * 1.7) * .012 * this.breath; E.set(-br * 1.4, 0, 0); B.chest.quaternion.multiply(qa.setFromEuler(E)); E.set(br, 0, 0); B.neck.quaternion.multiply(qa.setFromEuler(E));
    if (this.lean) { E.set(this.lean, 0, 0); B.spine.quaternion.multiply(qa.setFromEuler(E)); }
    if (this.post) this.post(B, dt);
    this._gaze(dt); this.c.root.updateMatrixWorld(true);
    for (const k in this.ik) if (this.ik[k]) this._ik(k, this.ik[k]);
    this._face(dt);
  }
  _gaze(dt) {
    this.gazeW += ((this.gaze ? 1 : 0) - this.gazeW) * Math.min(1, dt * 3.5); const B = this.c.bones; if (this.gazeW < .01) { B.eyeL.quaternion.identity(); B.eyeR.quaternion.identity(); return; }
    const g = this.gaze || this._lg; if (!g) return; this._lg = g; const target = g.isVector3 ? g : g.getWorldPosition(vd);
    this.c.root.updateMatrixWorld(true); const h = B.head; h.getWorldPosition(va); va.y += .08; h.parent.getWorldQuaternion(qa); vb.copy(target).sub(va).applyQuaternion(qa.invert()).normalize();
    let yaw = Math.atan2(vb.x, vb.z), pit = -Math.asin(T.MathUtils.clamp(vb.y, -1, 1)); yaw = T.MathUtils.clamp(yaw, -1.05, 1.05); pit = T.MathUtils.clamp(pit, -.55, .6);
    this._y = T.MathUtils.lerp(this._y ?? yaw, yaw, Math.min(1, dt * 5)); this._p = T.MathUtils.lerp(this._p ?? pit, pit, Math.min(1, dt * 5));
    E.set(this._p * .3, this._y * .32, 0, 'YXZ'); B.neck.quaternion.slerp(qb.setFromEuler(E), this.gazeW * .85); E.set(this._p * .55, this._y * .5, 0, 'YXZ'); h.quaternion.slerp(qb.setFromEuler(E), this.gazeW * .9);
    E.set(this._p * .3, this._y * .22 + Math.sin(this.t * .9) * .02, 0, 'YXZ'); B.eyeL.quaternion.setFromEuler(E); B.eyeR.quaternion.setFromEuler(E);
  }
  // o: {pos:Vector3 world, pole:Vector3 dir world, w, rot:Quaternion world hand rotation}
  _ik(k, o) {
    if (o.w <= 0) return; const [a, b, c] = k[0] === 'a' ? ['uarm' + k[1], 'farm' + k[1], 'hand' + k[1]] : ['thigh' + k[1], 'shin' + k[1], 'foot' + k[1]], B = this.c.bones;
    const A = B[a], F = B[b], H = B[c]; A.getWorldPosition(va); F.getWorldPosition(vb); H.getWorldPosition(vc); const l1 = va.distanceTo(vb), l2 = vb.distanceTo(vc);
    const tg = vd.copy(vc).lerp(o.pos, o.w), dir = ve.copy(tg).sub(va); let d = T.MathUtils.clamp(dir.length(), Math.abs(l1 - l2) + .01, l1 + l2 - .002); dir.normalize();
    const cos = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), x = l1 * cos, y = l1 * Math.sqrt(Math.max(0, 1 - cos * cos)); const pole = o.pole.clone().addScaledVector(dir, -o.pole.dot(dir)).normalize();
    const el = va.clone().addScaledVector(dir, x).addScaledVector(pole, y), end = va.clone().addScaledVector(dir, d);
    const rotTo = (bone, from, to) => { qa.setFromUnitVectors(from.normalize(), to.normalize()); bone.getWorldQuaternion(qb); qb.premultiply(qa); bone.parent.getWorldQuaternion(qa); bone.quaternion.copy(qa.invert().multiply(qb)); bone.updateMatrixWorld(true); };
    rotTo(A, vb.clone().sub(va), el.clone().sub(va)); F.getWorldPosition(vb); H.getWorldPosition(vc); rotTo(F, vc.clone().sub(vb), end.clone().sub(vb));
    if (o.rot) { H.parent.getWorldQuaternion(qa); H.quaternion.slerp(qa.invert().multiply(o.rot), o.w); H.updateMatrixWorld(true); }
  }
  _face(dt) {
    this.nextBlink -= dt; if (this.nextBlink < 0) { this.nextBlink = 1.6 + Math.random() * 4; this.blinkT = 0; } this.blinkT += dt; const b = this.blinkT < .07 ? this.blinkT / .07 : Math.max(0, 1 - (this.blinkT - .07) / .12);
    for (const k of ['smile', 'sad', 'browIn', 'browUp', 'browDown', 'wide', 'squint', 'press', 'sneer', 'stretch', 'pucker', 'closed', 'open']) { const v = this.expr[k] || 0, n = this.exprNow[k] ?? 0; if (v !== n) this.exprNow[k] = Math.abs(v - n) < .003 ? v : n + (v - n) * Math.min(1, dt * 5); }
    const x = this.exprNow; for (const k in x) if (k !== 'closed' && k !== 'open') this.c.setFace(k, x[k]); this.c.setFace('blink', Math.max(b, x.closed || 0));
    const tk = this.talk > 0 ? Math.max(0, Math.sin(this.t * 13) * .5 + Math.sin(this.t * 7.3) * .35 + .12) * .34 * this.talk : 0; this.c.setFace('open', (x.open || 0) + tk); if (tk) this.c.setFace('pucker', (x.pucker || 0) + Math.max(0, Math.sin(this.t * 5.1)) * .25 * this.talk);
  }
  twist() { // share hand roll with the forearm so cuffs do not candy-wrap
  }
}
export function prepare(ch) { // finger axes from the rest pose
  ch.curlAxis = {}; ch.thumbAxis = {}; for (const S of 'LR') { const A = ch.abs, d = A['f33' + S].clone().sub(A['f31' + S]).normalize(), across = A['f51' + S].clone().sub(A['f21' + S]).normalize(); const palm = d.clone().cross(across).normalize(); ch.curlAxis[S] = across.clone().addScaledVector(d, -across.dot(d)).normalize().multiplyScalar(S === 'L' ? -1 : -1); ch.thumbAxis[S] = d.clone().multiplyScalar(S === 'L' ? 1 : -1); ch['palm' + S] = palm; }
  ch.anim = new Animator(ch); return ch;
}
export function applyPose(ch, name, t) { if (!ch.anim) prepare(ch); const [a, up] = name.split('+'); ch.anim.play(a, { loop: true, at: t }); if (up) { ch.anim.playUpper(up, { at: t, to: t }); ch.anim.upper.w = 1; } ch.anim.update(.0001); if (ch.updateTrueForm) { ch.setTrueForm(ch.tf ?? 1.4); ch.updateTrueForm(1); } }
