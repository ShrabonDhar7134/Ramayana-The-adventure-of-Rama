// Ravana's true form (Aranya 49): ten heads and twenty arms, grown from the same sculpt.
import * as T from 'three';
const HEADPARTS = ['xhead', 'xface', 'eyeL', 'eyeR', 'lfine', 'llong', 'lbeard', 'lcrownplate', 'lcrown', 'lcrowngem', 'helper-l-eyelashes-2', 'helper-r-eyelashes-2'];
const ARM = ['uarm', 'farm', 'ftw', 'hand']; for (let f = 1; f <= 5; f++) for (let k = 1; k <= 3; k++) ARM.push(`f${f}${k}`);
export function tenHeads(c) {
  for (const n of ['xhead', 'xface', 'xarmL', 'xarmR', 'lfine', 'llong', 'lbeard', 'lcrownplate', 'lcrown', 'lcrowngem']) c.meshes[n].visible = false; 
  c.setArmor = v => { for (const n in c.meshes) if (/^(armor|pauldron)/.test(n)) { c.meshes[n].visible = v; c.meshes[n].userData.off = !v; } };
  const grp = [], nk = c.bones.neck, o = c.abs.neck, s = c.abs.head.y / 1.72;
  [1, -1, 2, -2, 3, -3, 4, -4, 5].forEach((k, i) => {
    const g = new T.Group(), a = Math.abs(k); g.position.set(k * .126 * s, (.018 + .008 * a - .0046 * a * a) * s, (-.030 * a - .012) * s); g.rotation.set(0, k * .17, -k * .035); const S = .90 - .02 * a; g.scale.setScalar(S);
    for (const n of HEADPARTS) { const m = c.meshes[n]; if (!m) continue; const q = new T.Mesh(m.geometry, m.material); q.position.copy(o).negate(); q.castShadow = m.castShadow && a < 4; q.receiveShadow = true; g.add(q); }
    nk.add(g); g.userData = { k, i, base: g.rotation.clone(), S }; grp.push(g);
  });
  // extra arms: nine more on each side, each a light copy of the arm rig
  const arms = [], all = c.data.bones.map(b => b[0]);
  for (const S of 'LR') for (let j = 1; j <= 9; j++) {
    const m = S === 'L' ? 1 : -1, bones = {}, rootB = new T.Bone(); c.bones.chest.add(rootB); const sh = c.abs['uarm' + S];
    rootB.position.copy(sh).sub(c.abs.chest).add(new T.Vector3(-m * .02, .012 * j - .05, -.022 * j - .02).multiplyScalar(s));
    ARM.forEach(n => { const b = new T.Bone(), nm = n + S; bones[nm] = b; const p = all[c.data.bones[all.indexOf(nm)][1]]; if (n === 'uarm') rootB.add(b); else { b.position.copy(c.rest[nm]); bones[p].add(b); } });
    // vertices use the full bone list, so unused slots point at the shoulder
    c.root.updateMatrixWorld(true); const inv = [], list = all.map(n => { const b = bones[n] || rootB; const M = new T.Matrix4().makeTranslation(-(bones[n] ? c.abs[n] : sh).x, -(bones[n] ? c.abs[n] : sh).y, -(bones[n] ? c.abs[n] : sh).z); inv.push(M); return b; });
    const mesh = new T.SkinnedMesh(c.meshes['xarm' + S].geometry, c.meshes.body.material); mesh.frustumCulled = false; mesh.castShadow = j % 2 === 1; mesh.receiveShadow = true; c.root.add(mesh); mesh.bind(new T.Skeleton(list, inv), new T.Matrix4()); mesh.bindMode = 'attached';
    arms.push({ S, j, m, rootB, bones, mesh, ph: j * 1.7 + (m > 0 ? 0 : 2.2), gone: 0 });
  }
  const E = new T.Euler(), q = new T.Quaternion(), q2 = new T.Quaternion();
  c.heads = grp; c.xarms = arms; c.trueForm = 1; c.spread = 1; c.armRage = .3; let t = 0;
  c.setTrueForm = v => { c.trueForm = v; };
  c.updateTrueForm = dt => { t += dt; const f = c.trueForm;
    for (const g of grp) { const u = g.userData, w = T.MathUtils.smoothstep(f, u.i / 12, u.i / 12 + .3); g.visible = w > .01; g.scale.setScalar(Math.max(.001, u.S * w)); g.rotation.x = u.base.x + Math.sin(t * .8 + u.i * 1.3) * .05; g.rotation.y = u.base.y * (.6 + .4 * w) + Math.sin(t * .6 + u.i * 2.1) * .10; }
    for (const a of arms) { const w = T.MathUtils.smoothstep(f, a.j / 13, a.j / 13 + .3) * (1 - a.gone); a.mesh.visible = w > .02; if (!a.mesh.visible) continue; a.rootB.scale.setScalar(Math.max(.001, w));
      const R = c.armRage, up = (-.62 + a.j * .17 * c.spread) + Math.sin(t * 1.3 + a.ph) * (.05 + .10 * R); E.set(Math.sin(t * 1.1 + a.ph) * (.05 + .12 * R) - .15 * (a.j % 3 - 1), a.m * (.42 + .16 * (a.j % 2)), a.m * up, 'ZYX'); a.bones['uarm' + a.S].quaternion.setFromEuler(E);
      const el = .55 + .28 * Math.sin(a.j * 2.3) + Math.sin(t * 1.7 + a.ph) * (.08 + .2 * R); E.set(-el, 0, a.m * el * .5, 'XYZ'); a.bones['farm' + a.S].quaternion.setFromEuler(E);
      for (let i = 2; i <= 5; i++) for (let k = 1; k <= 3; k++) a.bones[`f${i}${k}${a.S}`].quaternion.setFromAxisAngle(c.curlAxis[a.S], .35 + .5 * R + .1 * Math.sin(t + a.ph + i)); }
  };
  return c;
}
