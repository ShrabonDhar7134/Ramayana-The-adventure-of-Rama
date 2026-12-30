// Walking that has weight: idle, walk and run share one stride phase, feet stay where they are put down,
// legs adapt to the slope, the body leans into starts, stops and turns, and turning on the spot takes real steps.
import * as T from 'three';
const v = () => new T.Vector3(), clamp = T.MathUtils.clamp, damp = (k, dt) => 1 - Math.exp(-k * dt), Y = new T.Vector3(0, 1, 0), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const q0 = new T.Quaternion(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), a0 = v(), a1 = v(), a2 = v();
// For every clip: how firmly each foot is down on each frame, and for gaits the frame where the left foot lands.
export function analyse(DB, abs) {
  const N = DB.bones.length, ix = Object.fromEntries(DB.bones.map((b, i) => [b, i])), off = (a, b) => abs[a].clone().sub(abs[b]);
  const O = {}; for (const S of 'LR') O[S] = [off('thigh' + S, 'hips'), off('shin' + S, 'thigh' + S), off('foot' + S, 'shin' + S)]; const leg = (abs.thighL.y - abs.footL.y) / DB.legs;
  for (const [name, c] of Object.entries(DB.clips)) {
    const n = c.n, P = { L: [], R: [] }, get = (i, b, o) => { const k = (i * N + ix[b]) * 4, q = c.Q; return o.set(q[k], q[k + 1], q[k + 2], q[k + 3]).normalize(); };
    for (let i = 0; i < n; i++) for (const S of 'LR') { const h = new T.Vector3(c.H[i * 3], c.H[i * 3 + 1], c.H[i * 3 + 2]).multiplyScalar(leg / 4000); h.y += abs.hips.y - DB.hipRest * leg; get(i, 'hips', q0); h.add(a0.copy(O[S][0]).applyQuaternion(q0)); q0.multiply(get(i, 'thigh' + S, q1)); h.add(a0.copy(O[S][1]).applyQuaternion(q0)); q0.multiply(get(i, 'shin' + S, q1)); h.add(a0.copy(O[S][2]).applyQuaternion(q0)); P[S].push(h); }
    const all = [...P.L, ...P.R].map(q => q.y).sort((a, b) => a - b); c.dy = (abs.footL.y - all[Math.floor(all.length * .06)]) / leg; // recordings differ in floor height: put every clip on the ground
    c.con = {}; const sp = Math.hypot(c.v?.[0] || 0, c.v?.[2] || 0), gait = sp > .3; c.speed = sp;
    for (const S of 'LR') { const p = P[S], lo = [...p].map(q => q.y).sort((a, b) => a - b)[Math.floor(n * .08)]; c.con[S] = Float32Array.from(p, (q, i) => { const j = gait ? (i + 1) % n : Math.min(n - 1, i + 1), k = gait ? (i + n - 1) % n : Math.max(0, i - 1), vz = (p[j].z - p[k].z) * c.fps / 2, vx = (p[j].x - p[k].x) * c.fps / 2; const low = 1 - T.MathUtils.smoothstep(q.y - lo, .035, .075); return gait ? low * (vz < -sp * .35 ? 1 : 0) : low * (1 - T.MathUtils.smoothstep(Math.hypot(vx, vz), .25, .55)); }); }
    if (gait) { const L = P.L, R = P.R; let best = 0, m = -9; for (let i = 0; i < n; i++) { const d = L[i].z - R[i].z; if (d > m) { m = d; best = i; } } let cross = 0; for (let i = 0; i < n; i++) { const a = L[i].z - R[i].z, b = L[(i + 1) % n].z - R[(i + 1) % n].z; if (a <= 0 && b > 0) cross++; } c.cyc = Math.max(1, cross); c.ph0 = best / n; c.stride = sp * c.dur / c.cyc; }
  }
}
export class Loco {
  constructor(an, DB) { this.an = an; this.DB = DB; this.v = 0; this.ph = Math.random(); this.set = { idle: 'strongIdle', walk: 'walk', run: 'run' }; this.it = Math.random() * 5; this.parts = []; this.f = { L: this._foot(), R: this._foot() }; this.on = true; this.pel = 0; this.lx = 0; this.lz = 0; this.lvx = 0; this.lvz = 0; this.pv = 0; this.py = null; this.last = null; this.ground = null; this.k = 0; this.alt = 1; this.yr = 0; }
  _foot() { return { lock: false, p: v(), o: v(), yaw: 0, oy: 0, st: null, out: v() }; }
  // which clips play now, and how much of each
  advance(dt) {
    const C = this.DB.clips, s = this.set, w = C[s.walk], r = C[s.run], sc = this.an.leg * this.DB.legs / this.DB.legs, V = this.v / Math.max(.3, this.an.c.root.scale.y * this.an.leg * .98); const nw = w.speed, nr = Math.max(r.speed, nw + .5);
    const run = T.MathUtils.smoothstep(V, nw + (nr - nw) * .28, nw + (nr - nw) * .72), mv = T.MathUtils.smoothstep(V, .02, Math.min(.55, nw * .55)); this.mv = mv; this.runW = run;
    const st = T.MathUtils.lerp(w.stride, r.stride, run) * T.MathUtils.lerp(clamp(.62 + .38 * V / nw, .62, 1.12), clamp(.75 + .25 * V / nr, .8, 1.15), run); this.ph = (this.ph + dt * Math.min(V / st, 2.4)) % 1; this.it += dt;
    const at = c => ((this.ph / c.cyc + (this._cyc || 0) / c.cyc + c.ph0) % 1) * c.dur; this.parts = []; if (mv < 1) this.parts.push([C[s.idle], this.it, 1]); if (mv > 0) { this.parts.push([w, at(w), mv]); if (run > 0) this.parts.push([r, at(r), run * mv < .999 ? run : 1]); }
  }
  contact(S) { let k = 1, first = true; for (const [c, t, w] of this.parts) { const i = Math.floor(t * c.fps) % c.n, x = c.speed > .3 ? c.con[S][i] : 1; k = first ? x : k + (x - k) * w; first = false; } return k; }
  reset() { for (const S of 'LR') Object.assign(this.f[S], { lock: false, st: null, oy: 0 }), this.f[S].o.set(0, 0, 0); this.last = null; this.pel = 0; this.lx = this.lz = this.lvx = this.lvz = 0; this.k = 0; }
  // after the pose is set and before the arms are solved
  plant(dt) {
    const an = this.an, ch = an.c, B = ch.bones, root = ch.root, G = this.ground, s = root.scale.y; if (!this.on || !G || dt <= 0) { if (!this.on) this.reset(); return; }
    const yaw = root.rotation.y, p = root.position; if (this.last && (this.last.distanceTo(p) > 1.2 || Math.abs(wrap(yaw - this.py)) > 1.2)) this.reset(); const fresh = !this.last; if (fresh) { this.last = p.clone(); this.py = yaw; this.pv = this.v; }
    // body lean: springs driven by how the speed and heading change
    const yr = wrap(yaw - this.py) / Math.max(dt, .001), ac = (this.v - this.pv) / Math.max(dt, .001); this.yr += (yr - this.yr) * damp(8, dt); this.last.copy(p); this.py = yaw; this.pv = this.v;
    const wx = clamp(ac * .028, -.13, .13) + this.mv * .012 + this.runW * this.mv * .035, wz = clamp(-this.yr * this.v * .034, -.20, .20); for (let n = Math.ceil(dt / .02), i = 0, h = dt / n; i < n; i++) { this.lvx += ((wx - this.lx) * 70 - this.lvx * 13) * h; this.lx += this.lvx * h; this.lvz += ((wz - this.lz) * 70 - this.lvz * 13) * h; this.lz += this.lvz * h; }
    root.updateMatrixWorld(true); const moving = this.v > .12, idleW = 1 - this.mv, F = {};
    const hit = (x, z) => G(x, z); let low = 0;
    for (const S of 'LR') {
      const f = this.f[S], bone = B['foot' + S], w = bone.getWorldPosition(v()), base = w.y - p.y; if (this.stance) { const k = this.stance.w, e = this.stance.d, m = S === 'L' ? .25 : -.21; w.x += (p.x + e.x * m * s - w.x) * k; w.z += (p.z + e.z * m * s - w.z) * k; } const sy = f.sy = this.stance ? this.stance.w * (S === 'L' ? .75 : -.12) : 0, fy = yaw + sy; const other = this.f[S === 'L' ? 'R' : 'L'];
      let down = an.layers.at(-1)?.loco ? this.contact(S) > .5 : this._clipContact(S); if (f.st) {
        f.st.t += dt / f.st.T; const k = Math.min(1, f.st.t), e = k * k * (3 - 2 * k); f.out.set(f.st.a.x + (w.x - f.st.a.x) * e, 0, f.st.a.z + (w.z - f.st.a.z) * e); f.lift = Math.sin(Math.PI * k) * .055 * s; f.oy = f.st.oy * (1 - e) + 0; if (k >= 1 || moving) { f.st = null; f.lock = k >= 1; f.p.copy(f.out); f.yaw = fy; f.lift = 0; }
      } else if (down) {
        if (!f.lock) { f.lock = true; f.p.set(w.x + f.o.x, 0, w.z + f.o.z); f.yaw = fy + f.oy; } f.out.copy(f.p); f.oy = wrap(f.yaw - fy); const d = Math.hypot(f.p.x - w.x, f.p.z - w.z) / s;
        if (moving) { if (d > .30 || Math.abs(f.oy) > .8) f.lock = false; } else if ((d > .085 || Math.abs(f.oy) > .42) && !other.st) { f.st = { t: 0, T: clamp(.34 - Math.abs(this.yr) * .03, .2, .34), a: f.p.clone(), oy: f.oy, y0: fy }; f.lock = false; }
      } else f.lock = false;
      if (!f.lock && !f.st) { const k = Math.exp(-dt * (moving ? 13 : 9)); f.o.multiplyScalar(k); f.oy *= k; f.out.set(w.x + f.o.x, 0, w.z + f.o.z); f.lift = 0; } f.o.set(f.out.x - w.x, 0, f.out.z - w.z);
      const g2 = hit(f.out.x, f.out.z), dy = clamp(g2 - p.y, -.45 * s, .45 * s); f.y = p.y + dy + base + (f.lift || 0); f.dy = dy; low = Math.min(low, dy); const e = .13; a0.set(hit(f.out.x - e, f.out.z) - hit(f.out.x + e, f.out.z), 2 * e, hit(f.out.x, f.out.z - e) - hit(f.out.x, f.out.z + e)).normalize(); if (a0.y < .75) a0.copy(Y); f.n = (f.n || v().copy(Y)).lerp(a0, damp(14, dt)).normalize(); F[S] = f;
    }
    this.pel += (low * .92 - this.pel) * damp(fresh ? 1e3 : 9, dt); const hips = B.hips; // lean about the ground, so the hips travel with it
    hips.position.y += this.pel / s; const hy = hips.position.y; hips.position.x += -Math.sin(this.lz) * hy; hips.position.z += Math.sin(this.lx) * hy * .55; q0.setFromEuler(new T.Euler(this.lx, 0, this.lz)); hips.quaternion.premultiply(q0); q0.setFromEuler(new T.Euler(-this.lx * .35, 0, -this.lz * .45)); B.chest.quaternion.multiply(q0); root.updateMatrixWorld(true);
    this.k = Math.min(1, this.k + dt * 6);
    // never let a leg go further than it can reach
    let need = 0; for (const S of 'LR') { const h = B['thigh' + S].getWorldPosition(v()), L = (ch.abs['thigh' + S].distanceTo(ch.abs['shin' + S]) + ch.abs['shin' + S].distanceTo(ch.abs['foot' + S])) * s * .992, f = F[S], dx = f.out.x - h.x, dz = f.out.z - h.z, H = Math.sqrt(Math.max(.01, L * L - dx * dx - dz * dz)); need = Math.max(need, h.y - f.y - H); } if (need > 0) { hips.position.y -= Math.min(need, .16) / s; root.updateMatrixWorld(true); }
    for (const S of 'LR') { const f = F[S], h = B['thigh' + S].getWorldPosition(v()), k = B['shin' + S].getWorldPosition(v()), a = B['foot' + S].getWorldPosition(v()); const pole = k.clone().sub(h.clone().add(a).multiplyScalar(.5)).multiplyScalar(6).add(a1.set(Math.sin(yaw + (f.oy + f.sy) * .6), 0, Math.cos(yaw + (f.oy + f.sy) * .6)).multiplyScalar(.12)); const R = B['foot' + S].getWorldQuaternion(new T.Quaternion()); q1.setFromAxisAngle(Y, f.oy + f.sy); q2.setFromUnitVectors(Y, f.n); const fl = clamp(1 - (f.y - f.dy - p.y - (ch.abs['foot' + S].y * s)) / (.10 * s), 0, 1); q0.identity().slerp(q2, fl); R.premultiply(q1).premultiply(q0); a2.set(f.out.x, f.y, f.out.z); an._ik('l' + S, { pos: a2.clone(), pole, w: this.k, rot: R }); }
  }
  _clipContact(S) { const L = this.an.layers.at(-1); if (!L) return true; const c = L.c, i = L.loop ? Math.floor(L.t * c.fps) % c.n : Math.min(c.n - 1, Math.floor(L.t * c.fps)); return c.con[S][i] > .4; }
}
