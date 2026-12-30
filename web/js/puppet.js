// Jointed figures cut from the paintings. Each part is a fine mesh that bends; cloth and hair follow a moment later.
import { clamp, lerp, sst, damp } from './gl.js';
const rot = (x, y, px, py, a) => { const c = Math.cos(a), s = Math.sin(a), dx = x - px, dy = y - py; return [px + dx * c - dy * s, py + dx * s + dy * c]; }, D = Math.PI / 180;
class Part { // a grid over one picture, in the coordinates of the painting it was cut from
  constructor(tex, [x, y, w, h], nx, ny) { Object.assign(this, { tex, x, y, w, h, nx, ny }); this.v = new Float32Array((nx + 1) * (ny + 1) * 8); const ix = []; for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i; ix.push(a, a + 1, a + nx + 1, a + 1, a + nx + 2, a + nx + 1); } this.ix = new Uint16Array(ix); }
  draw(gl, f, F, col) { const { v, nx, ny } = this; let k = 0; for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const [a, b] = f(this.x + this.w * i / nx, this.y + this.h * j / ny); F(a, b, v, k); v[k + 2] = i / nx; v[k + 3] = j / ny; const l = col(a, b); v[k + 4] = l[0]; v[k + 5] = l[1]; v[k + 6] = l[2]; v[k + 7] = l[3]; k += 8; } gl.mesh(this.tex, v, this.ix); }
}
class Spring { constructor(k = 60, d = 9) { this.x = 0; this.v = 0; this.k = k; this.d = d; } to(t, dt) { for (let n = Math.ceil(dt / .012), i = 0, h = dt / n; i < n; i++) { this.v += ((t - this.x) * this.k - this.v * this.d) * h; this.x += this.v * h; } return this.x; } }
const GROUND = 2180, CYCLE = 850; // of the painting's own pixels
export class Sita {
  constructor(P, scale = .285) {
    this.s = scale; this.x = 0; this.y = 0; this.dir = 1; this.face = 1; this.v = 0; this.ph = 0; this.t = Math.random() * 9; this.P = { body: new Part('s_body', P.body, 22, 56), arm0: new Part('s_arm0', P.arm0, 20, 6), arm1: new Part('s_arm1', P.arm1, 20, 6), far: new Part('s_far', P.far, 3, 14), foot: new Part('s_foot', P.foot, 3, 3) };
    for (const k of ['eye0', 'eye1', 'mouth0', 'mouth1']) this.P[k] = new Part('s_' + k, P[k], 8, 5);
    this.hair = new Spring(26, 5); this.braid = new Spring(34, 5); this.fx = new Spring(150, 20); this.bx = new Spring(150, 20); this.kn = new Spring(120, 16); this.bask = new Spring(40, 4.5); this.pose = { lean: -7, head: 0, up: 58, fore: -30, far: 0, reach: 0 }; this.now = { ...this.pose }; this.blink = 2; this.mood = 1; this.talk = 0; this.mo = 1; this.load = []; this.basket = true; this.px = 0; this.acc = 0;
  }
  want(o) { Object.assign(this.pose, o); }
  foot(p) { // one foot over a whole stride: where it is, how high, and how it is tilted
    const a = CYCLE * .30, st = .60; if (p < st) { const k = p / st, r = k < .12 ? lerp(-10, 0, k / .12) : k > .68 ? sst(k, .68, 1) * 30 : 0; return { x: a - 2 * a * k, y: 0, r }; } const k = (p - st) / (1 - st), e = k * k * (3 - 2 * k); return { x: -a + 2 * a * e, y: Math.sin(Math.PI * k) * 40, r: k < .45 ? lerp(30, 12, k / .45) : lerp(12, -10, (k - .45) / .55) }; }
  update(dt) {
    this.t += dt; const v = Math.abs(this.v) / this.s; this.ph = (this.ph + v * dt / CYCLE) % 1; const w = this.w = lerp(this.w || 0, clamp(v / 420, 0, 1), damp(9, dt)); this.dir += (this.face - this.dir) * damp(11, dt); if (Math.abs(this.face - this.dir) < .02) this.dir = this.face;
    for (const k in this.pose) this.now[k] += (this.pose[k] - this.now[k]) * damp(k === 'head' ? 5 : 8, dt); const N = this.foot(this.ph), F = this.foot((this.ph + .5) % 1), s2 = Math.sin(this.ph * 4 * Math.PI), s1 = Math.sin(this.ph * 2 * Math.PI);
    // standing: weight rests on one leg and shifts slowly
    const idle = 1 - w, sh = Math.sin(this.t * .55) * 7 * idle; this.F = { n: { x: N.x * w - 34 * idle, y: N.y * w, r: N.r * w }, f: { x: F.x * w + 40 * idle, y: F.y * w, r: F.r * w } }; const mx = Math.max(this.F.n.x, this.F.f.x), mn = Math.min(this.F.n.x, this.F.f.x), sw = this.F.n.y > this.F.f.y ? this.F.n : this.F.f;
    this.fx.to(mx - 44, dt); this.bx.to(mn + 38, dt); this.kn.to(sw.y / 40 * 66 * w, dt); this.hy = (-Math.cos(this.ph * 4 * Math.PI) * 11 + 5) * w; this.hx = sh + s1 * 4 * w; this.br = Math.sin(this.t * 1.55); const a = (this.v - this.pv || 0) / Math.max(dt, .001); this.pv = this.v; this.acc = lerp(this.acc, clamp(a / 900, -1, 1) * this.face, damp(8, dt));
    this.hair.to(-w * 26 * Math.sign(this.v * this.face || 1) - this.acc * 30 + Math.sin(this.t * 1.1) * 5 + s2 * 4 * w, dt); this.braid.to(-this.acc * 26 + s1 * 9 * w + Math.sin(this.t * .9) * 2, dt); this.bask.to(s1 * 3.2 * w - this.acc * 9 + (this.jolt || 0), dt); this.jolt = (this.jolt || 0) * Math.exp(-dt * 8); this.leanN = this.now.lean + s2 * .5 * w + 2.2 * w + this.acc * 3 + sh * .06; this.sw = s1;
    this.blink -= dt; if (this.blink < -.16) this.blink = 1.6 + Math.random() * 3.6; const mt = this.talk ? .5 + .5 * Math.sin(this.t * 17) * Math.sin(this.t * 7.3 + 1) : 1 - this.mood; this.mo = lerp(this.mo, mt, damp(this.talk ? 22 : 6, dt));
  }
  // where a point of the painted body goes in this pose
  body(x, y) {
    const n = this.now, X0 = x, Y0 = y; let wu = 1 - sst(y, 1060, 1250);
    { const h = sst(Y0, 640, 1140) * (1 - sst(X0, 285, 345)); x += this.hair.x * h * h * 1.3; y -= Math.abs(this.hair.x) * h * h * .16; const b = sst(Y0, 760, 1190) * Math.exp(-(((X0 - 437) / 44) ** 2)) * (1 - sst(Y0, 1190, 1260)); x += this.braid.x * b; }
    if (Y0 < 1100) y -= this.br * 2.6 * (1 - Math.abs(Y0 - 860) / 420) * (Y0 > 440 ? 1 : 0); const wh = X0 < 385 ? 1 - sst(Y0, 500, 690) : 1 - sst(Y0, 640, 745); if (wh > 0) [x, y] = rot(x, y, 462, 690, n.head * D * wh);
    if (wu > 0) [x, y] = rot(x, y, 405, 1165, this.leanN * D * wu);
    if (Y0 > 1150) { const v = clamp((Y0 - 1150) / 985, 0, 1.05), L = 196 + v * 55, R = 618, u = clamp((X0 - L) / (R - L), 0, 1), e = Math.pow(v, 1.35), us = u * u * (3 - 2 * u); x += e * lerp(this.bx.x, this.fx.x, us) + this.kn.x * Math.sin(Math.PI * Math.min(v, 1)) * us * .8; x += Math.sin(this.t * 2.1 + v * 4 + u * 5) * v * (2.2 + 4 * this.w); y += this.hy * (1 - v) - (Math.abs(this.fx.x) * u + Math.abs(this.bx.x) * (1 - u)) * .05 * v; x += this.hx * (1 - v); } else { y += this.hy; x += this.hx; }
    return [x, y];
  }
  arm(x, y) { const n = this.now, w = sst(x, 440, 540); if (w > 0) [x, y] = rot(x, y, 485, 838, (n.fore + this.sw * 2.5 * this.w) * D * w); [x, y] = rot(x, y, 338, 752, (n.up + this.sw * 3 * this.w) * D); return this._sh(x, y); }
  _sh(x, y) { [x, y] = rot(x, y, 405, 1165, this.leanN * D); return [x + this.hx, y + this.hy]; } // carried by the shoulders
  at(p) { const X = this.x + (p[0] - 430) * this.s * this.dir, Y = this.y + (p[1] - GROUND) * this.s; return [X, Y]; } hand() { return this.at(this.arm(806, 716)); } head() { return this.at(this.body(540, 520)); }
  draw(gl, light = 1) {
    const s = this.s, z = gl.cam.z, bx = gl.sx(this.x), by = gl.sy(this.y), k = s * z, dir = this.dir, F = (a, b, v, i) => { v[i] = bx + (a - 430) * k * dir; v[i + 1] = by + (b - GROUND) * k; }, L = light, c1 = (a, b) => { const g = L * (1.06 - .22 * sst(b, 1300, 2180)); return [g, g * .985, g * .94, 1]; }, c2 = () => [L * .62, L * .62, L * .64, 1];
    gl.sprite('glow', this.x + 6 * dir, this.y + 3, { w: 250 * (1 + .1 * this.w), h: 46, ax: .5, ay: .5, col: [.02, .035, .01, .62] }); for (const f of [this.F.f, this.F.n]) gl.sprite('glow', this.x + (f.x + 26) * s * dir, this.y + (f === this.F.n ? 0 : -5), { w: 92, h: 18, ay: .5, col: [.01, .02, .01, .55 * (1 - f.y / 45)] });
    const foot = (f, dy, col) => { const q = .80; this.P.foot.draw(gl, (x, y) => { let X = (x - 125) * q, Y = (y - 268) * q; [X, Y] = rot(X, Y, -40, 0, -8 * D); [X, Y] = f.r >= 0 ? rot(X, Y, 92, 0, f.r * D) : rot(X, Y, -45, 0, f.r * D); return [430 + X + f.x, GROUND + Y - f.y + dy]; }, F, col); }; foot(this.F.f, -16, c2); foot(this.F.n, 0, c1);
    const fa = (n => { const a = (n.far - this.sw * 11 * this.w + Math.sin(this.t * .8) * .8) * D; return (x, y) => { [x, y] = rot(x, y, 566, 765, a * (y > 1000 ? 1 + sst(y, 1000, 1240) * .35 : 1)); return this._sh(x, y); }; })(this.now); this.P.far.draw(gl, fa, F, (a, b) => { const g = L * .86; return [g, g, g, 1]; }); const B = (x, y) => this.body(x, y); this.P.body.draw(gl, B, F, c1);
    if (this.blink < 0) this.P[this.blink < -.03 && this.blink > -.12 ? 'eye1' : 'eye0'].draw(gl, B, F, c1); if (this.mo > .3) { const m = this.mo > .72 ? 'mouth1' : 'mouth0'; this.P[m].draw(gl, B, F, c1); }
    // the basket hangs from the hand and swings a little
    const A = (x, y) => this.arm(x, y); if (this.basket) { const h = this.at(this.arm(800, 728)), w = 330 * s, a = this.bask.x * D * dir; const o = { w, ax: .5, ay: .085, rot: a, col: [L, L * .98, L * .94, 1] }; gl.sprite('handle', h[0], h[1], o); this._bk = { h, w, a }; gl.sprite('basket', h[0], h[1], o); const n = this.load.length; this.load.forEach((q, i) => { const c = Math.cos(a), S = Math.sin(a), ux = q.x * w, uy = w * (.50 + q.y); gl.sprite(q.t, h[0] + ux * c - uy * S, h[1] + ux * S + uy * c, { w: w * q.w, ax: .5, ay: .62, rot: q.r + a, col: [L, L, L, 1] }); }); }
    this.P[this.now.reach > .45 ? 'arm0' : 'arm1'].draw(gl, A, F, c1);
  }
}
// ---------------------------------------------------------------- the golden deer
export class Deer {
  constructor(scale = .62) { this.s = scale; this.x = 0; this.y = 0; this.dir = this.face = 1; this.t = 0; this.ph = 0; this.v = 0; this.air = 0; this.h = 0; this.neck = 0; this.nk = new Spring(40, 10); this.tail = new Spring(50, 7); this.p = new Part('deer', [0, 0, 575, 755], 26, 34); this.a = 1; this.ear = 0; }
  update(dt) { this.t += dt; this.dir += (this.face - this.dir) * damp(12, dt); if (Math.abs(this.face - this.dir) < .02) this.dir = this.face; this.w = lerp(this.w || 0, clamp(Math.abs(this.v) / 130, 0, 1), damp(8, dt)); this.ph = (this.ph + Math.abs(this.v) * dt / 210) % 1; this.nk.to(this.neck, dt); this.tail.to(Math.sin(this.t * 7) * (Math.sin(this.t * .9) > .6 ? 12 : 1), dt); }
  draw(gl, light = 1, glow = 1) {
    const s = this.s, z = gl.cam.z, bx = gl.sx(this.x), by = gl.sy(this.y - this.h), k = s * z, d = -this.dir, T = this.t, A = this.air, pit = (A ? Math.cos(Math.PI * A) * -15 : 0) * D, nk = this.nk.x, sn = f => Math.sin((this.ph + f) * 2 * Math.PI); // the painting faces left
    const leg = (i, y0) => { if (A) { const e = Math.sin(Math.PI * A); return i < 2 ? [lerp(-20, 48, e) + i * 6, lerp(6, -62, Math.sin(Math.PI * Math.min(1, A * 1.15))) * (A < .8 ? 1 : .3)] : [lerp(18, -38, Math.sin(Math.PI * Math.min(1, A * 1.1))) - (i - 2) * 6, lerp(0, 34, e)]; } const f = [0, .5, .52, .02][i], q = sn(f); return [q * 17 * this.w, Math.max(0, Math.cos((this.ph + f) * 2 * Math.PI)) * (i < 2 ? -34 : 26) * this.w]; }, Lg = [0, 1, 2, 3].map(i => leg(i));
    const f = (x, y) => { const X = x, Y = y; let i = -1; if (Y > 470) i = X < 330 ? (X < 238 ? 0 : 1) : X < (Y < 590 ? lerp(455, 500, (Y - 470) / 120) : lerp(500, 482, (Y - 590) / 160)) ? 2 : 3;
      if (i >= 0) { const [a, b] = Lg[i], px = [205, 262, 425, 505][i], kx = [208, 262, 468, 540][i], w1 = sst(Y, i > 1 ? 455 : 490, 575), w2 = sst(Y, 590, 632); if (w2) [x, y] = rot(x, y, kx, 610, b * D * w2 * -1); if (w1) [x, y] = rot(x, y, px, 490, a * D * w1); }
      const wn = (1 - sst(Y, 300, 455)) * (Y < 325 ? 1 : 1 - sst(X, 205, 330)); if (wn) { const wh = 1 - sst(Y, 235, 330); if (wh) [x, y] = rot(x, y, 150, 285, -nk * .35 * D * wh); [x, y] = rot(x, y, 215, 400, nk * D * wn); } const wt = sst(X, 520, 560) * sst(Y, 345, 480) * (1 - sst(Y, 500, 520)); x += this.tail.x * wt; if (Y < 480) y -= Math.sin(T * 1.8) * 1.6 * (1 - Math.abs(Y - 400) / 300); y += Math.abs(sn(0)) * -5 * this.w * (Y < 500 ? 1 : 0); return rot(x, y, 330, 430, pit); };
    const al = this.a, G = light * 1.05, sh = clamp(1 - this.h / 260, .25, 1); gl.sprite('glow', this.x, this.y + 2, { w: 330 * sh, h: 46 * sh, ay: .5, col: [.02, .03, .01, .6 * al * sh] }); if (glow) { gl.sprite('glow', this.x, this.y - this.h - 190, { w: 760, h: 640, ay: .5, col: [.60, .38, .10, .30 * glow * al], add: 1 }); }
    this.p.draw(gl, f, (a, b, v, i) => { v[i] = bx + (a - 330) * k * d; v[i + 1] = by + (b - 748) * k; }, (a, b) => { const q = Math.max(0, Math.sin(a * .012 + b * .006 - T * 1.6)) ** 14 * .5 * glow, g = G * (1.1 - .22 * sst(b, 480, 750)) + q; return [g * al, g * .985 * al, (g * .90) * al, al]; });
    const p = f(150, 200); this.top = [this.x + (p[0] - 330) * s * d, this.y - this.h + (p[1] - 748) * s];
  }
}
