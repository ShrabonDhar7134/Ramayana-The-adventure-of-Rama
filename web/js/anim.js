import { bytes } from './data.js';
// Clip playback, layering, procedural gaze/breath/blink and two-bone IK on the shared skeleton.
import * as T from 'three'; import { Loco, analyse } from './loco.js';
let DB = null;
export async function loadAnims(url = 'assets/anims.bin') {
  if (DB) return DB; const ab = await bytes(url), dv = new DataView(ab), hl = dv.getUint32(4, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(ab, 8, hl))), b0 = 8 + hl;
  for (const c of Object.values(h.clips)) { c.Q = new Int16Array(ab, b0 + c.q, c.n * h.bones.length * 4); c.H = new Int16Array(ab, b0 + c.h, c.n * 3); c.dur = c.n / c.fps; }
  return DB = h;
}
const qa = new T.Quaternion(), qb = new T.Quaternion(), va = new T.Vector3(), vb = new T.Vector3(), vc = new T.Vector3(), vd = new T.Vector3(), ve = new T.Vector3(), qc = new T.Quaternion(), qd = new T.Quaternion();
const UPPER = new Set(['spine2', 'chest', 'neck', 'head', 'clavL', 'clavR', 'uarmL', 'uarmR', 'farmL', 'farmR', 'handL', 'handR']);
const E = new T.Euler(), qe = new T.Quaternion(), LOCO = [0, 0, 0], TMP = { loop: true };
export class Animator {
  constructor(ch) {
    this.c = ch; this.k = 0; this.layers = []; this.upper = null; this.t = Math.random() * 9; this.leg = (ch.abs.thighL.y - ch.abs.footL.y) / DB.legs; this.hip0 = ch.abs.hips.y;
    this.gaze = null; this.gazeW = 0; this.curl = .32; this.curlR = null; this.curlL = null; this.nextBlink = 2; this.blinkT = 9; this.ik = {}; this.lean = 0; this.breath = 1; this.expr = {}; this.exprNow = {}; this.talk = 0; this.post = null; this.sp = null; this.nod = 0; this.sac = [0, 0]; this.nextSac = 1; this.seed = Math.random() * 90; this.mouth = { open: 0, pucker: 0, stretch: 0, press: 0 };
    if (!DB.done) { analyse(DB, ch.abs); DB.done = 1; } this.loco = new Loco(this, DB);
  }
  play(name, { fade = .3, speed = 1, loop = true, at = 0, onEnd = null, hold = true } = {}) {
    const top = this.layers.at(-1); if (top && top.name === name && loop) { top.speed = speed; return top; }
    const c = DB.clips[name]; if (!c) throw new Error('clip ' + name);
    const L = { name, c, t: at, speed, loop, w: this.layers.length ? 0 : 1, fade, onEnd, hold }; this.layers.push(L); return L;
  }
  // standing, walking and running, all in one layer
  gait({ fade = .35 } = {}) { const top = this.layers.at(-1); if (top && top.loco) return top; const L = { name: '_loco', loco: true, c: DB.clips[this.loco.set.idle], t: 0, speed: 0, loop: true, w: this.layers.length ? 0 : 1, fade }; this.layers.push(L); return L; }
  playUpper(name, { fade = .3, speed = 1, loop = false, at = 0, to = null, onEnd = null } = {}) { this.upper = { name, c: DB.clips[name], t: at, speed, loop, w: 0, fade, to, onEnd, out: false }; return this.upper; }
  stopUpper(fade = .3) { if (this.upper) { this.upper.out = true; this.upper.fade = fade; } }
  _sample(L, b, bi, out) {
    if (L.loco) { const H = L.H ||= [0, 0, 0]; let first = true; for (const [c, t, w] of this.loco.parts) { TMP.c = c; TMP.t = t; const [i, j, u] = this._sample(TMP, b, bi, first ? out : qe); if (!first) out.slerp(qe, w); if (!bi) for (let k = 0; k < 3; k++) { const h = (c.H[i * 3 + k] * (1 - u) + c.H[j * 3 + k] * u) / 4000 + (k === 1 ? c.dy : 0); H[k] = first ? h : H[k] + (h - H[k]) * w; } first = false; } return LOCO; }
    const n = L.c.n, f = L.t * L.c.fps; let i = Math.floor(f), j = i + 1; const u = f - i; if (L.loop) { i = ((i % n) + n) % n; j = (i + 1) % n; } else { i = Math.min(i, n - 1); j = Math.min(j, n - 1); }
    const N = DB.bones.length, q = L.c.Q, a = (i * N + bi) * 4, d = (j * N + bi) * 4; out.set(q[a], q[a + 1], q[a + 2], q[a + 3]).normalize(); qb.set(q[d], q[d + 1], q[d + 2], q[d + 3]).normalize(); out.slerp(qb, u); return [i, j, u];
  }
  update(dt) {
    this.t += dt; const B = this.c.bones, bones = DB.bones; this.loco.advance(dt);
    for (const L of this.layers) { const p = L.t; L.t += dt * L.speed; if (L.w < 1) L.w = Math.min(1, L.w + dt / Math.max(L.fade, .001)); if (!L.loop && L.t >= L.c.dur && p < L.c.dur && L.onEnd) { const f = L.onEnd; L.onEnd = null; f(); } }
    let top = this.layers.length - 1; while (top > 0 && this.layers[top].w < 1) top--; if (top > 0) this.layers.splice(0, top);
    let hx = 0, hy = 0, hz = 0;
    bones.forEach((b, bi) => {
      this.layers.forEach((L, li) => { const [i, j, u] = this._sample(L, b, bi, qa); const w = L.w * L.w * (3 - 2 * L.w);
        if (!li) qc.copy(qa); else qc.slerp(qa, w);
        if (!bi) { const H = L.c.H, g = k => L.loco ? L.H[k] : (H[i * 3 + k] * (1 - u) + (L.loop && j < i ? H[i * 3 + k] : H[j * 3 + k]) * u) / 4000 + (k === 1 ? L.c.dy : 0); const x = g(0), y = g(1), z = g(2); if (!li) { hx = x; hy = y; hz = z; } else { hx += (x - hx) * w; hy += (y - hy) * w; hz += (z - hz) * w; } } });
      const U = this.upper; if (U && UPPER.has(b)) { this._sample(U, b, bi, qa); const w = U.w * U.w * (3 - 2 * U.w) * (b === 'spine2' ? .5 : 1); qc.slerp(qa, w); }
      B[b].quaternion.copy(qc);
    });
    if (this.upper) { const U = this.upper; U.t += dt * U.speed; if (U.to != null) U.t = Math.min(U.t, U.to); U.w = U.out ? U.w - dt / U.fade : Math.min(1, U.w + dt / U.fade); if (!U.loop && U.to == null && U.t > U.c.dur - U.fade && !U.out) { U.out = true; U.onEnd && U.onEnd(); } if (U.out && U.w <= 0) this.upper = null; }
    const s = this.leg; B.hips.position.set(hx * s, this.hip0 + (hy - DB.hipRest) * s, hz * s);
    // fingers: relaxed curl, or grip
    for (const S of 'LR') { const g = this['curl' + S] ?? this.curl, F = this.c.fing[S], live = this['curl' + S] == null && g < .6, sd = this.seed + (S === 'L' ? 0 : 31), tk = live ? this.talk : 0;
      const ease = live ? Math.sin(this.t * .37 + sd) * .05 - tk * (.10 + .10 * Math.sin(this.t * 1.9 + sd)) : 0;
      for (let f = 2; f <= 5; f++) { const u = g + ease + (live ? Math.sin(this.t * (.5 + .13 * f) + sd + f * 1.7) * .035 : 0), fan = .60 + .13 * f; qd.setFromAxisAngle(F.n, F.add[f] * T.MathUtils.clamp(.72 + g * .4 - tk * .25, 0, 1));
        for (let k = 1; k <= 3; k++) { const hk = this['hook' + S] || 0, a = u * fan * (k === 1 ? .85 - hk * .62 : k === 2 ? 1.45 + hk * .1 : .85) * 1.15, q = B[`f${f}${k}${S}`].quaternion; q.setFromAxisAngle(F.axis, a); if (k === 1) q.multiply(qd); } }
      const th = T.MathUtils.clamp(.62 + g * .3 - tk * .2, 0, 1); B['f11' + S].quaternion.setFromAxisAngle(this.c.thumbAxis[S], .12 + g * .45).multiply(qd.setFromAxisAngle(F.n, F.add[1] * th)); for (let k = 2; k <= 3; k++) B[`f1${k}${S}`].quaternion.setFromAxisAngle(F.thumbFlex, .10 + g * .45); }
    // breathing
    const br = Math.sin(this.t * 1.7) * .012 * this.breath; E.set(-br * 1.4, 0, 0); B.chest.quaternion.multiply(qa.setFromEuler(E)); E.set(br, 0, 0); B.neck.quaternion.multiply(qa.setFromEuler(E));
    if (this.lean) { E.set(this.lean, 0, 0); B.spine.quaternion.multiply(qa.setFromEuler(E)); }
    if (this.post) this.post(B, dt);
    // the head is never quite still: slow drift, and small beats on stressed syllables
    { const t = this.t, d = this.seed; this.nod += ((this.sp ? this.sp.beat : 0) - this.nod) * Math.min(1, dt * 9); this.hx = Math.sin(t * .61 + d) * .010 + Math.sin(t * 1.37 + d * 2) * .006 + this.nod * .055; this.hy = Math.sin(t * .43 + d * 3) * .018 + (this.talk ? Math.sin(t * 1.15 + d) * .035 * this.talk : 0); this.hz = Math.sin(t * .35 + d * 5) * .014 + (this.talk ? Math.sin(t * .8 + d * 2) * .025 * this.talk : 0); }
    this.loco.plant(dt); this._gaze(dt); this.c.root.updateMatrixWorld(true);
    for (const k in this.ik) if (this.ik[k]) this._ik(k, this.ik[k]);
    this._face(dt);
  }
  _gaze(dt) {
    this.gazeW += ((this.gaze ? 1 : 0) - this.gazeW) * Math.min(1, dt * 3.5); const B = this.c.bones; this.nextSac -= dt; if (this.nextSac < 0) { const w = this.gaze ? .035 : .10; this.nextSac = .35 + Math.random() * (this.gaze ? 1.6 : 2.4); this.sac = Math.random() < .45 ? [0, 0] : [(Math.random() - .5) * 2 * w, (Math.random() - .5) * w]; }
    this._sx = T.MathUtils.lerp(this._sx || 0, this.sac[0], Math.min(1, dt * 22)); this._sy = T.MathUtils.lerp(this._sy || 0, this.sac[1], Math.min(1, dt * 22)); const live = () => { E.set(this.hx || 0, this.hy || 0, this.hz || 0, 'YXZ'); B.head.quaternion.multiply(qa.setFromEuler(E)); };
    if (this.gazeW < .01) { E.set(this._sy, this._sx, 0, 'YXZ'); B.eyeL.quaternion.setFromEuler(E); B.eyeR.quaternion.setFromEuler(E); this.eyeP = this._sy; live(); return; }
    const g = this.gaze || this._lg; if (!g) { live(); return; } this._lg = g; const target = g.isVector3 ? g : g.getWorldPosition(vd);
    this.c.root.updateMatrixWorld(true); const h = B.head; h.getWorldPosition(va); va.y += .08; h.parent.getWorldQuaternion(qa); vb.copy(target).sub(va).applyQuaternion(qa.invert()).normalize();
    let yaw = Math.atan2(vb.x, vb.z), pit = -Math.asin(T.MathUtils.clamp(vb.y, -1, 1)); yaw = T.MathUtils.clamp(yaw, -1.05, 1.05); pit = T.MathUtils.clamp(pit, -.55, .6);
    this._y = T.MathUtils.lerp(this._y ?? yaw, yaw, Math.min(1, dt * 5)); this._p = T.MathUtils.lerp(this._p ?? pit, pit, Math.min(1, dt * 5));
    E.set(this._p * .3, this._y * .32, 0, 'YXZ'); B.neck.quaternion.slerp(qb.setFromEuler(E), this.gazeW * .85); E.set(this._p * .55, this._y * .5, 0, 'YXZ'); h.quaternion.slerp(qb.setFromEuler(E), this.gazeW * .9);
    this.eyeP = this._p * .3 * this.gazeW + this._sy; E.set(this.eyeP, this._y * .22 * this.gazeW + this._sx, 0, 'YXZ'); B.eyeL.quaternion.setFromEuler(E); B.eyeR.quaternion.setFromEuler(E); live();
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
    if (o.rot && k[0] === 'a') { // the forearm carries most of the hand's roll, as the two bones of a real one do
      const ax = vc.copy(H.position).normalize(); H.parent.getWorldQuaternion(qa); qa.invert().multiply(o.rot); const p = qa.x * ax.x + qa.y * ax.y + qa.z * ax.z; let tw = 2 * Math.atan2(p, qa.w); tw = Math.atan2(Math.sin(tw), Math.cos(tw)); F.quaternion.multiply(qb.setFromAxisAngle(ax, tw * .62 * o.w)); F.updateMatrixWorld(true); }
    if (o.rot) { H.parent.getWorldQuaternion(qa); H.quaternion.slerp(qa.invert().multiply(o.rot), o.w); H.updateMatrixWorld(true); }
  }
  // the world rotation that points hand S's fingers along f with the palm facing n
  handRot(S, f, n) { const fr = (d, m) => { const z = d.clone().normalize(), y = m.clone().addScaledVector(z, -m.dot(z)).normalize(); return new T.Matrix4().makeBasis(y.clone().cross(z), y, z); }, ch = this.c, d = ch.fdir[S], r = fr(d, ch.curlAxis[S].clone().cross(d)), w = fr(f, n); return new T.Quaternion().setFromRotationMatrix(w.multiply(r.transpose())); }
  _face(dt) {
    this.nextBlink -= dt; if (this.nextBlink < 0) { this.nextBlink = 1.6 + Math.random() * 4; this.blinkT = 0; } this.blinkT += dt; const b = this.blinkT < .07 ? this.blinkT / .07 : Math.max(0, 1 - (this.blinkT - .07) / .12);
    for (const k of ['smile', 'sad', 'browIn', 'browUp', 'browDown', 'wide', 'squint', 'press', 'sneer', 'stretch', 'pucker', 'closed', 'open']) { const v = this.expr[k] || 0, n = this.exprNow[k] ?? 0; if (v !== n) this.exprNow[k] = Math.abs(v - n) < .003 ? v : n + (v - n) * Math.min(1, dt * 5); }
    const x = this.exprNow, m = this.mouth, want = this._viseme(dt), r = Math.min(1, dt * 16), mg = this.mouthGain || 1; for (const k in m) m[k] += (want[k] * mg - m[k]) * r;
    const n = i => Math.sin(this.t * (.31 + i * .17) + this.seed * (i + 1)) * Math.sin(this.t * (.13 + i * .07) + i), acc = this.nod, F = (k, v) => this.c.setFace(k, T.MathUtils.clamp(v, 0, 1.2));
    F('smile', (x.smile || 0) + Math.max(0, n(1)) * .05); F('sad', x.sad || 0); F('browIn', (x.browIn || 0) + Math.max(0, n(2)) * .12 + (x.browIn > .3 ? acc * .25 : 0)); F('browUp', (x.browUp || 0) + Math.max(0, n(3)) * .10 + (x.browDown > .3 ? 0 : acc * .45)); F('browDown', (x.browDown || 0) + (x.browDown > .3 ? acc * .3 : 0));
    F('wide', (x.wide || 0) + acc * .12); F('squint', (x.squint || 0) + Math.max(0, n(4)) * .12 + (x.smile || 0) * .25); F('sneer', x.sneer || 0); F('press', (x.press || 0) * (1 - m.open * 2) + m.press + Math.max(0, n(5)) * .06); F('stretch', (x.stretch || 0) + m.stretch); F('pucker', (x.pucker || 0) + m.pucker); F('open', (x.open || 0) + m.open);
    this.c.lid = .16 + T.MathUtils.clamp((this.eyeP || 0) * .9, -.12, .35); this.c.setFace('blink', Math.max(b, x.closed || 0));
  }
  // Lines are spoken as mouth shapes read from their own spelling, spread over the time the subtitle is up.
  speak(text, dur) { const L = []; for (const w of text.toLowerCase().split(/\s+/)) { let first = true; const big = w.length > 4; for (const g of w.match(/[aeiouy]+|[mbp]|[fvw]|[^aeiouymbpfvw]+/g) || []) { const v = /^[aeiouy]/.test(g); L.push(v ? { k: /[ou]/.test(g) ? 'o' : /[ei y]/.test(g) ? 'e' : 'a', d: 1.25, beat: first && big ? 1 : 0 } : { k: /[mbp]/.test(g) ? 'm' : /[fvw]/.test(g) ? 'f' : 'c', d: .7, beat: 0 }); if (v) first = false; } L.push({ k: /[,.;:?!]$/.test(w) ? '_' : 'c', d: /[.?!]$/.test(w) ? 3.2 : /[,;:]$/.test(w) ? 1.8 : .35, beat: 0 }); }
    const sum = L.reduce((a, x) => a + x.d, 0) || 1; let t = 0; for (const x of L) { x.t = t; t += x.d / sum * dur; } this.sp = { L, t: 0, i: 0, dur, beat: 0 }; }
  _viseme(dt) { const V = Animator.VIS, S = this.sp; if (this.talk <= 0) { this.sp = null; return V._; } if (!S || S.t > S.dur) { if (S) { S.beat = 0; return V._; } const q = Math.sin(this.t * 9 + this.seed) + Math.sin(this.t * 5.7); return q > .9 ? V.a : q > .2 ? V.e : q > -.6 ? V.c : V.m; }
    S.t += dt; while (S.i < S.L.length - 1 && S.L[S.i + 1].t <= S.t) S.i++; const x = S.L[S.i]; S.beat = x.beat; return V[x.k]; }
  twist() { // share hand roll with the forearm so cuffs do not candy-wrap
  }
}
Animator.VIS = { _: { open: 0, pucker: 0, stretch: 0, press: 0 }, a: { open: .34, pucker: 0, stretch: .06, press: 0 }, e: { open: .17, pucker: 0, stretch: .30, press: 0 }, o: { open: .21, pucker: .55, stretch: 0, press: 0 }, m: { open: 0, pucker: .08, stretch: 0, press: .45 }, f: { open: .05, pucker: .15, stretch: 0, press: .15 }, c: { open: .09, pucker: .05, stretch: .10, press: 0 } };
export function prepare(ch) { // finger axes from the rest pose
  ch.curlAxis = {}; ch.thumbAxis = {}; for (const S of 'LR') { const A = ch.abs, d = A['f33' + S].clone().sub(A['f31' + S]).normalize(), across = A['f51' + S].clone().sub(A['f21' + S]).normalize(); const palm = d.clone().cross(across).normalize(); ch.curlAxis[S] = across.clone().addScaledVector(d, -across.dot(d)).normalize().multiplyScalar(S === 'L' ? -1 : -1); ch.thumbAxis[S] = d.clone().multiplyScalar(S === 'L' ? 1 : -1); ch['palm' + S] = palm; (ch.fdir ||= {})[S] = d;
    // resting hands: fingers lie together and the thumb comes in, instead of the flat splay of the sculpt
    const n = ch.curlAxis[S].clone().cross(d).normalize(), dir = (f, a = 1, b = 3) => { const v = A[`f${f}${b}${S}`].clone().sub(A[`f${f}${a}${S}`]); return v.addScaledVector(n, -v.dot(n)).normalize(); }, d3 = dir(3), sg = v => Math.atan2(v.clone().cross(d3).dot(n), v.dot(d3)), add = { 1: sg(dir(1)) };
    for (let f = 2; f <= 5; f++) add[f] = sg(dir(f)); (ch.fing ||= {})[S] = { n, add, axis: ch.curlAxis[S], thumbFlex: n.clone().multiplyScalar(Math.sign(add[1])).addScaledVector(ch.curlAxis[S], .6).normalize() }; }
  ch.anim = new Animator(ch); return ch;
}
export function applyPose(ch, name, t) { if (!ch.anim) prepare(ch); const [a, up] = name.split('+'); ch.anim.play(a, { loop: true, at: t }); if (up) { ch.anim.playUpper(up, { at: t, to: t }); ch.anim.upper.w = 1; } ch.anim.update(.0001); if (ch.updateTrueForm) { ch.setTrueForm(ch.tf ?? 1.4); ch.updateTrueForm(1); } }
