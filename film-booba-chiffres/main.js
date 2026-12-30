import { createPop, T, ellipsePts, rectPts } from './engine/pop.js';
import { seg, eo, ei, ss, hash, lerp, TAU } from '/core/lib.js';
await document.fonts.load('100px Anton');
import { createPersos } from './perso.js';
const TL = await (await fetch('timeline.json')).json();
const W = 1080, H = 1920, HW = W / 2, HH = H / 2;
const pop = createPop(document.getElementById('c'), { W, H }); pop.lineK = 1;
window.DUR = TL.dur; const { booba, fan, vass } = createPersos(pop);
const hop = (t, a, b, h) => { const u = seg(t, a, b); return 4 * h * u * (1 - u); };
// Les scènes sont écrites sur la première voix ; `warp` relie leurs repères [temps des scènes, temps du film] à la voix actuelle.
const gap = (gs, s) => s + gs.reduce((a, g) => a + (s > g[0] ? g[1] : 0), 0);
const V = s => gap(TL.gaps_scenes, s), VS = s => gap(TL.gaps, s);                      // seconde de voix → temps des scènes / du film
const remap = (x, i, o) => { const w = TL.warp; let k = 1; while (k < w.length - 1 && x > w[k][i]) k++; return w[k - 1][o] + (x - w[k - 1][i]) * (w[k][o] - w[k - 1][o]) / (w[k][i] - w[k - 1][i]); };
const circ = (r, x = 0, y = 0, n = 72) => ellipsePts(x, y, r, r, n);
const ring = (r0, r1) => { const p = new Path2D(); p.arc(0, 0, r1, 0, TAU); p.closePath(); p.moveTo(r0, 0); p.arc(0, 0, r0, 0, TAU, true); p.closePath(); return p; };
const wedge = (r0, r1, a0, a1) => ellipsePts(0, 0, r1, r1, 14, a0, a1).concat(ellipsePts(0, 0, r0, r0, 14, a1, a0));
const PAGE = rectPts(-HW, -HH, W, H);
const at = (x, y, fn, rot = 0, s = 1) => { pop.save(); pop.translate(x, y); if (rot) pop.rotate(rot); if (s !== 1) pop.scale(s); fn(); pop.restore(); };
const fmt = n => String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g, ' ');

function ground(ink, ray, t) {
  pop.fill(PAGE, ink); if (!ray) return;
  for (let k = 0; k < 12; k++) { const a = k * TAU / 12 + t * .06; pop.over([[0, 0], [Math.cos(a) * 1400, Math.sin(a) * 1400], [Math.cos(a + .26) * 1400, Math.sin(a + .26) * 1400]], ray); }
}
// titre imprimé : la couleur arrive décalée, le noir la cale
function big(str, x, y, size, ink, drop, t, t0, o = {}) {
  if (t < t0) return; const w = pop.measure(str, { size }); if (w > 960) size *= 960 / w;
  const p = seg(t, t0, t0 + .24), e = eo(p), dx = 70 * (1 - e), dy = -30 * (1 - e), k = size * .05, c = { size, rot: o.rot || 0 };
  pop.text(str, x + k - dx * .5, y + k - dy * .5, { ...c, outline: size * .05, fill: drop });
  pop.text(str, x + dx, y + dy, { ...c, ...(p > .4 ? { outline: size * .06 } : {}), fill: ink, ...(p >= 1 && o.read !== 0 ? { read: o.id || str } : {}) });
}
// étiquette de papier
function slip(str, x, y, size, t, t0, o = {}) {
  if (t < t0) return; const e = eo(seg(t, t0, t0 + .18)), w = pop.measure(str, { size }) + size * .8, h = size * 1.5;
  at(x, y, () => {
    pop.fill(rectPts(-w / 2 + 12, -h / 2 + 12, w, h), o.drop || T.red); pop.shape(rectPts(-w / 2, -h / 2, w, h), o.bg || T.white, 8, { closed: true });
    pop.text(str, 0, 4, { size, ...(o.ink ? { fill: o.ink } : {}), ...(e >= 1 && o.read !== 0 ? { read: str } : {}) });
  }, o.rot ?? -.03, 1 + .18 * (1 - e));
}
function disc(R, t, o = {}) {                             // disque : vinyle, platine ou diamant
  const kind = o.kind || 'vinyl';
  pop.fill(circ(R, 14, 16), o.drop || T.blue);
  pop.fill(circ(R), kind === 'vinyl' ? T.blue : T.white);
  if (kind === 'vinyl') { pop.black(circ(R)); for (let r = R * .48; r < R * .97; r += R * .057) pop.unblack(ring(r, r + R * .009)); for (const a of [-2.5, .64]) { const w = wedge(R * .45, R * .96, a, a + .42); pop.unblack(w); pop.fill(w, { b: .5 }); } }
  else {
    for (let k = 0; k < 8; k++) pop.over(wedge(R * .42, R * .97, k * TAU / 8 + t * .5, k * TAU / 8 + t * .5 + .38), kind === 'platine' ? { b: k % 2 ? .4 : .18 } : { b: k % 2 ? .7 : .3, r: k % 4 ? 0 : .3 });
    for (let r = R * .5; r < R * .97; r += R * .09) pop.outline(circ(r), 3, { closed: true });
    pop.outline(circ(R), 14, { closed: true });
  }
  pop.save(); pop.rotate(t * (o.spin ?? 2)); pop.shape(circ(R * .42), o.label || T.yellow, 10, { closed: true }); pop.over(wedge(R * .15, R * .4, 0, Math.PI), { r: .4 });
  if (o.txt) { pop.text(o.txt[0], 0, -R * .275, { size: R * .14 }); pop.text(o.txt[1], 0, R * .285, { size: R * .15 }); }
  pop.restore(); pop.shape(circ(R * .1), o.hole || T.red, 8, { closed: true });
}

// 1. l'accroche, puis le mur de chiffres
const A1 = 5.55, WALLN = [['61 000', T.blue, T.yellow, T.red], ['39 000', T.yellow, T.red, T.white], ['15 000', T.red, T.white, T.blue], ['80 000', T.blue, T.white, T.red]];
function hook(t) {
  ground(T.red, { y: .42 }, t);
  const s = 1 + .14 * (1 - eo(seg(t, 0, .25))) + .02 * seg(t, 0, 5);
  pop.save(); pop.scale(s);
  big('7 786', 0, -190, 440, T.yellow, T.blue, t + 1, 0, { id: 'h' });
  if (t < A1) big('VENTES', 0, 120, 190, T.white, T.blue, t, 1.72);
  if (t < A1) booba(235, -385, 400, { t, pose: t < 2.5 ? 'idle' : t < 4.9 ? 'cross' : 'sad', mouth: t < 4.9 ? 'flat' : 'sad', jump: hop(t, 2.5, 2.85, 60) });
  pop.restore();
  if (t < A1) slip('BOOBA', -190, -560, 130, t, 2.62, { drop: T.blue });
  if (t > 3.3 && t < A1) for (let k = 0; k < 5; k++) fan(-430 + k * 215, 1190 + 420 * (1 - eo(seg(t, 3.36 + k * .09, 3.75 + k * .09))), 420, k, { t, pose: k % 2 ? 'shout' : 'up', mouth: 'open' });
  if (t >= 4.9 && t < A1 + .3) at(0, 330, () => { const w = pop.measure("C'EST FINI", { size: 170 }) + 90; pop.shape(rectPts(-w / 2, -130, w, 260), T.white, 16, { closed: true }); pop.outline(rectPts(-w / 2 + 22, -108, w - 44, 216), 6, { closed: true }); pop.text("C'EST FINI", 0, 4, { size: 170, fill: T.red, inline: 0 }); }, -.12, 1 + .3 * (1 - eo(seg(t, 4.9, 5.05))));
}
function wall(t) {
  const u = ss(seg(t, A1, A1 + 2.6)), z = Math.exp(lerp(0, Math.log(.3), u)), sx = W + 50, sy = 1130;
  pop.fill(PAGE, T.white);
  pop.save(); pop.scale(z); pop.translate(-seg(t, A1, 9.8) * 160, 0);
  for (let j = -3; j <= 3; j++) for (let i = -2; i <= 2; i++) at(i * sx + (j % 2) * 200, j * sy, () => {
    if (!i && !j) { pop.clip(rectPts(-HW, -540, W, 1080)); hook(Math.max(t, A1 + .3)); return; }
    const d = WALLN[(((i + j * 2) % 4) + 4) % 4], r = rectPts(-HW, -540, W, 1080); pop.fill(r, d[1]); pop.over(circ(430), d[1] === T.yellow ? { r: .35 } : d[1] === T.red ? { y: .45 } : { r: .4 });
    pop.text(d[0], 14, 14, { size: 340, fill: d[3], outline: 16 }); pop.text(d[0], 0, 0, { size: 340, outline: 18, fill: d[2] });
  });
  pop.restore();
  // une loupe passe sur les chiffres
  const m = eo(seg(t, 6.6, 7.3)); if (m > 0) at(lerp(1100, 250 - 190 * ss(seg(t, 7.3, 9.4)), m), -60 + 60 * Math.sin(t * 1.6), () => {
    vass(-440, 640, 520, { t, pose: 'loupe' }); pop.shape([[-170, 215], [-215, 170], [-318, 372], [-262, 408]], T.yellow, 14, { closed: true });
    const g = circ(250); pop.fill(g, T.white); pop.save(); pop.clip(g); pop.over(circ(250, 90, 100), { b: .28 }); pop.restore();
    pop.outline(g, 34, { closed: true }); pop.text('?', 0, 0, { size: 330, outline: 14, fill: T.red });
  });
}

// 2. quatre piles de disques à l'échelle : 1 disque = 1 000 ventes
const COL = [{ x: -390, y: '2017', n: 61000, a: 'TRÔNE', t0: 9.73, tn: 11.3 }, { x: -130, y: '2021', n: 39000, a: 'ULTRA', t0: 13.4, tn: 15.05 }, { x: 130, y: '2024', n: 15000, a: 'AD VITAM ÆTERNAM', t0: 16.04, tn: 18.2 }, { x: 390, y: '2026', n: 7786, a: 'BLANCO NEMESIS', t0: 19.08, tn: 21.2 }];
const BASE = 400, DH = 11.6;
function bars(t) {
  ground(T.yellow, { r: .22 }, t);
  pop.fill(rectPts(-HW, BASE + 10, W, HH), T.red); pop.fill(rectPts(-HW, BASE + 4, W, 14), T.white); pop.outline(rectPts(-HW - 20, BASE + 4, W + 40, 900), 10, { closed: true });
  COL.forEach((c, i) => {
    if (t < c.t0) return;
    const dur = .35 + c.n / 61000 * .9, k = eo(seg(t, c.tn, c.tn + dur)) * c.n / 1000, N = Math.ceil(k - 1e-6);
    for (let d = 0; d < N; d++) {
      const y = BASE - 14 - d * DH, f = Math.min(1, k - d), top = d === N - 1, w = 112, jx = (hash(d * 3.1 + i * 17) - .5) * 8;
      pop.black(ellipsePts(c.x + jx, y, w, 24, 32)); if (!top) continue;
      pop.fill(ellipsePts(c.x + jx, y - 4, w - 6, 20, 32), T.blue); pop.black(ellipsePts(c.x + jx, y - 4, w - 12, 17, 32)); pop.fill(ellipsePts(c.x + jx, y - 5, 42, 8, 24), [T.yellow, T.red, T.white, T.red][i]);
    }
    for (let d = 3; d < N - 2; d += 4) pop.fill(rectPts(c.x - 70 + (hash(d + i * 9) - .5) * 40, BASE - 6 - d * DH, 60, 3), T.white);
    if (t >= c.tn) { const y = BASE - 62; pop.text(fmt(k * 1000), c.x + 5, y + 5, { size: 88, outline: 9, fill: T.blue }); pop.text(fmt(k * 1000), c.x, y, { size: 88, outline: 9, fill: i === 3 ? T.yellow : T.white, ...(t > c.tn + dur ? { read: 'n' + i } : {}) }); }
    pop.text(c.y, c.x, BASE + 72, { size: 84, fill: T.white, outline: 9, ...(t > c.t0 + .1 ? { read: 'y' + i } : {}) });
  });
  const top = i => { const c = COL[i], k = eo(seg(t, c.tn, c.tn + .35 + c.n / 61000 * .9)) * c.n / 1000; return BASE - 8 - Math.ceil(k - 1e-6) * DH; };
  let q = 0; while (q < 3 && t >= COL[q + 1].t0 + .5) q++;
  const j0 = COL[q].t0 + .5, u = q ? ss(seg(t, j0, j0 + .55)) : 1, bx = q ? lerp(COL[q - 1].x, COL[q].x, u) : COL[0].x, by = q ? lerp(top(q - 1), top(q), u) : top(0);
  booba(bx, by, 235, { t, pose: u < 1 ? 'up' : t > 23 ? 'sad' : q ? 'shrug' : t > 11.3 ? 'up' : 'idle', mouth: u < 1 ? 'open' : q ? 'sad' : 'smile', jump: q ? 150 * 4 * u * (1 - u) : 0 });
  const c = [...COL].reverse().find(c => t >= c.t0);
  if (t < 23.0 && c) { big(c.a, 0, -720, 230, T.red, T.white, t, c.t0 + .55, { id: c.a }); if (t < c.tn + 9) slip('1ÈRE SEMAINE', 60, -520, 64, t, 12.4, { drop: T.blue, rot: -.02 }); }
  if (t >= 23.0) {
    if (t < 27.9) { big('PRESQUE', 0, -760, 120, T.white, T.blue, t, 23.95); big('8 FOIS MOINS', 0, -590, 215, T.red, T.white, t, 24.4); }
    const p = eo(seg(t, 23.1, 24.3)), A = [-330, -400], B = [270, -10], E = [lerp(A[0], B[0], p), lerp(A[1], B[1], p)];
    if (p > .02 && t < 27.9) { const an = Math.atan2(B[1] - A[1], B[0] - A[0]); pop.line([[A[0] + 70, A[1] + 0], [(A[0] + E[0]) / 2 + 60, (A[1] + E[1]) / 2], E], 40, { taper: 0 }); pop.fill(pop.ribbon([[A[0] + 70, A[1]], [(A[0] + E[0]) / 2 + 60, (A[1] + E[1]) / 2], E], 24, { taper: .001 }), T.red); at(E[0], E[1], () => pop.shape([[64, 0], [-26, -58], [-26, 58]], T.red, 10, { closed: true }), an); }
    if (t >= 26.1 && t < 27.9) slip('SANS CD', 130, 140, 72, t, 26.1, { rot: -.12, ink: T.red, drop: T.blue });
  }
  if (t < 27.9) pop.text('1 DISQUE = 1 000 VENTES · SOURCES : PRESSE ET SNEP', 0, BASE + 160, { size: 36, fill: T.white });
}
// la trame noie l'affiche
function drown(t) {
  bars(t); const d = ss(seg(t, 27.95, 29.7));
  for (let k = 0; k < 24; k++) { const y0 = HH - (k + 1) * 80, v = Math.min(.93, Math.max(0, d * 1.9 - k * .035)); if (v > .03) pop.over(rectPts(-HW, y0, W, 81), { r: v, b: v }); }
  if (d > .3) pop.unblack(PAGE), pop.black(rectPts(0, 0, 0, 0));
  big('TERMINÉ ?', 0, -200, 270, T.white, T.red, t, 28.85, { read: 0 });
}
function wait(t) { ground(T.red, null, t); const s = 1 + .1 * (1 - eo(seg(t, 30.68, 30.85))); pop.save(); pop.scale(s); big('ATTENDS.', 0, -80, 320, T.yellow, T.blue, t + 1, 30.6, { read: 0 }); pop.restore(); booba(0, 720, 540, { t, pose: 'stop', mouth: 'open' }); }

// 3. platine
function platine(t) {
  ground(T.blue, { r: .4 }, t); const f0 = V(34.2), f = seg(t, f0, f0 + .36), k = Math.cos(f * Math.PI), done = f > .5;
  big(done ? 'PLATINE' : 'AD VITAM', 0, -680, 270, done ? T.yellow : T.white, T.red, t, done ? V(34.7) : V(30.72));
  at(0, -40, () => { pop.scale(Math.max(.03, Math.abs(k)), 1); disc(390, t, { kind: done ? 'platine' : 'vinyl', drop: T.red, label: done ? T.white : T.yellow, hole: T.blue }); });
  booba(-415, 600, 400, { t, pose: done ? 'up' : 'cross', mouth: done ? 'smile' : 'flat', jump: done ? Math.abs(Math.sin((t - f0) * 7)) * 45 : 0 });
  if (done) for (const k of [1, 3]) fan(330 + k * 38, 600 + 500 * (1 - eo(seg(t, f0 + .2, f0 + .5))), 300, k, { t, pose: 'up', mouth: 'open', jump: Math.abs(Math.sin(t * 8 + k)) * 40 });
  if (!done && t >= V(32.2)) slip('15 000', 0, 470, 120, t, V(32.25), { ink: T.red });
  if (t >= V(33.0) && done) slip('11 MOIS APRÈS', 0, 470, 105, t, V(33), {});
  if (t >= V(33.0) && !done) { slip('11 MOIS APRÈS', 0, 470, 105, t, V(33), {}); }
}
// 4. diamant
function diamant(t) {
  ground(T.yellow, { r: .35 }, t); const on = V(36.85), s = 1 + .12 * (t >= on ? 1 - eo(seg(t, on, on + .3)) : 0);
  big(t < on ? 'TRÔNE' : 'DIAMANT', 0, -680, 280, T.red, T.white, t, t < on ? V(35.55) : on);
  at(0, -40, () => {
    disc(400, t, { kind: t < V(36.3) ? 'vinyl' : 'diamant', label: T.red, hole: T.yellow });
    const p = eo(seg(t, on, on + .25)); if (p <= 0) return;
    pop.scale(p); const g = [[-190, -90], [-110, -190], [110, -190], [190, -90], [0, 190]];
    pop.fill(g.map(([x, y]) => [x + 12, y + 14]), T.red); pop.shape(g, T.white, 16, { closed: true });
    pop.over([[-190, -90], [-70, -90], [0, 190]], { b: .5 }); pop.over([[70, -90], [190, -90], [0, 190]], { b: .8 }); pop.over([[-110, -190], [0, -190], [-70, -90]], { b: .25 }); pop.over([[110, -190], [190, -90], [70, -90]], { b: .45 });
    for (const l of [[[-190, -90], [190, -90]], [[-110, -190], [-70, -90], [0, 190]], [[110, -190], [70, -90], [0, 190]], [[-70, -90], [0, -190], [70, -90]]]) pop.line(l, 10, { taper: 0 });
  }, 0, s);
  for (let k = 0; k < 5; k++) { const u = ((t - on) * 1.1 + k * .37) % 1; if (t < on) break; const r = 46 * Math.sin(u * Math.PI), a = k * 1.9 + 1, x = Math.cos(a) * 450, y = -40 + Math.sin(a) * 470; const st = []; for (let j = 0; j <= 8; j++) { const q = j * TAU / 8, m = j % 2 ? r * .25 : r; st.push([x + Math.cos(q) * m, y + Math.sin(q) * m]); } if (r > 4) pop.shape(st, T.white, 6, { closed: true }); }
  booba(-390, 425, 370, { t, pose: t < on ? 'idle' : 'up', mouth: 'smile', jump: t < on ? 0 : Math.abs(Math.sin((t - on) * 7)) * 45 });
  if (t >= on) fan(410, 425, 300, 4, { t, pose: 'up', mouth: 'open', jump: Math.abs(Math.sin(t * 8)) * 40 });
  slip('LE PREMIER DE SA CARRIÈRE', 0, 480, 78, t, V(37.6), { drop: T.blue });
}
// 5. le stade : 800 points, 1 point = 100 personnes
const CROWD = (() => { const o = [], R = 13; const len = []; let tot = 0; for (let r = 0; r < R; r++) { const a = 285 + r * 17, b = 215 + r * 17; const l = TAU * Math.sqrt((a * a + b * b) / 2); len.push(l); tot += l; } let left = 800; for (let r = 0; r < R; r++) { const n = r === R - 1 ? left : Math.round(800 * len[r] / tot); left -= n; const a = 285 + r * 17, b = 215 + r * 17; for (let k = 0; k < n; k++) { const q = (k + (r % 2) / 2) / n * TAU; o.push([Math.cos(q) * a, Math.sin(q) * b, r + hash(r * 100 + k) * 3]); } } return o; })();
function stade(t) {
  ground(T.blue, { r: .4 }, t); const t0 = V(39.4), t1 = V(42.4);
  const z = lerp(1.35, 1, ss(seg(t, V(39.2), V(41.9))));
  at(0, -20, () => {
    pop.fill(ellipsePts(14, 18, 520, 450, 80), T.red); pop.shape(ellipsePts(0, 0, 520, 450, 80), T.white, 16, { closed: true });
    pop.shape(ellipsePts(0, 0, 268, 198, 60), { y: 1, b: .55 }, 10, { closed: true });
    pop.shape(rectPts(-60, -150, 120, 70), T.red, 8, { closed: true }); for (const s of [-1, 1]) if (t > V(41)) pop.over([[s * 50, -115], [s * 210, 60], [s * 60, 110]], { r: .3 });
    const n = lerp(0, 17, seg(t, t0, t1)); CROWD.forEach(([x, y, o], i) => { if (o > n) return; const j = Math.max(0, Math.sin(t * 9 + i * 2.4)) * 5, p = circ(7.6, x, y - j, 10); if (i % 3 === 0) pop.fill(p, T.red); else if (i % 3 === 1) pop.fill(p, T.blue); else pop.black(p); });
    booba(0, -88, 175, { t, pose: 'mic', mouth: 'open' });
  }, 0, z);
  if (t < V(41.9)) big('2022', 0, -690, 300, T.yellow, T.red, t, V(39.45)); else big('80 000', 0, -690, 340, T.yellow, T.red, t, V(41.95));
  slip('STADE DE FRANCE', 0, 480, 100, t, V(41), {});
  if (t > V(41)) pop.text('1 POINT = 100 PERSONNES', 0, 592, { size: 36, fill: T.white });
}
// 6. le bruit / la carrière
function bruit(t) {
  pop.fill(PAGE, T.yellow); const loud = t < V(45.8) ? 1 : .12, i = Math.floor(t * 12);
  at(0, -330, () => { const b = []; for (let k = 0; k <= 48; k++) { const a = k * TAU / 48, r = k % 2 ? 330 : 400 + loud * 230 * hash((k % 48) * 3.7 + i); b.push([Math.cos(a) * r, Math.sin(a) * r]); } pop.save(); pop.clip(PAGE.map(([x, y]) => [x, y + 330])); pop.fill(b.map(([x, y]) => [x + 16, y + 18]), T.blue); pop.shape(b, T.red, 14, { closed: true }); pop.over(circ(330), { y: .4 }); pop.restore(); });
  for (let k = 0; k < 4; k++) fan(-390 + k * 260, 600 + 700 * (1 - eo(seg(t, V(43.5) + k * .08, V(43.85) + k * .08))), 400, k, { t, pose: 'shout', mouth: 'open', jump: Math.abs(Math.sin(t * 10 + k * 1.7)) * 26 });
  slip('1ÈRE SEMAINE', 0, -760, 100, t, V(43.7), { drop: T.blue });
  const sh = loud * (hash(i) - .5) * 14; big('LE BRUIT', sh, -330 + sh, 300, T.white, T.blue, t, V(45.0));
  const e = eo(seg(t, V(45.85), V(46.05))); if (e > 0) at(0, (1 - e) * 1300, () => { pop.shape(rectPts(-HW - 20, 150, W + 40, 900), T.blue, 16, { closed: true }); for (let k = 0; k < 6; k++) pop.over(rectPts(-HW + k * 190, 158, 95, 900), { r: .4 }); booba(270, 156, 330, { t, pose: 'cross', mouth: 'smile' }); big('LA CARRIÈRE', 0, 420, 250, T.white, T.red, t, V(45.85)); slip('PAS', -330, 215, 130, t, V(45.85), { ink: T.red, rot: -.08, drop: T.yellow }); });
}
// 7. la question
function question(t) {
  pop.fill(PAGE, T.white);
  pop.fill([[-HW, -HH], [HW, -HH], [HW, -140], [-HW, 40]], T.red); pop.fill([[-HW, 40], [HW, -140], [HW, HH], [-HW, HH]], T.blue);
  for (let k = 0; k < 9; k++) { pop.over([[-HW + k * 130, -HH], [-HW + k * 130 + 60, -HH], [-HW + k * 130 + 60, -HH + 330], [-HW + k * 130, -HH + 330]], { y: .4 }); }
  pop.line([[-HW - 20, 43], [HW + 20, -143]], 18, { taper: 0 });
  slip('BLANCO NEMESIS', 0, -790, 100, t, V(46.95), { drop: T.blue });
  const w = t > V(48.3) ? 1 + .03 * Math.sin(t * 7) : 1;
  big('FLOP', 0, -500, 340 * w, T.yellow, T.blue, t, V(48.3)); big('PLATINE ?', 0, 330, 290 * (2 - w), T.white, T.red, t, V(49.0));
  const f = Math.cos(t * 5); booba(-215, 180, 430, { t, pose: t > V(48.3) ? 'shrug' : 'cross' }); at(215, -70, () => { pop.scale(Math.max(.04, Math.abs(f)), 1); disc(200, t, { kind: f > 0 ? 'vinyl' : 'platine', drop: T.yellow, label: f > 0 ? T.red : T.white, hole: T.yellow }); }, -.17);
  slip(t < V(51.55) ? 'DIS-MOI EN COMMENTAIRE' : 'ABONNE-TOI', 0, 520, 92, t, t < V(51.55) ? V(50.3) : V(51.55), { ink: t < V(51.55) ? null : T.red });
}
// 8. signature
function fin(t) {
  ground(T.red, { y: .42 }, t); const s = V(52.95), z = Math.exp(lerp(Math.log(2.1), 0, eo(seg(t, s, s + 1.1))));
  at(0, -170, () => disc(440, t, { txt: ['BIG', 'VASS'], hole: T.red, spin: 1.6 }), 0, z);
  { const e = 700 * (1 - eo(seg(t, V(53.2), V(53.6)))); vass(-385 - e, 225, 380, { t, pose: 'wave' }); booba(385 + e, 225, 380, { t, pose: 'cross', mouth: 'smile' }); }
  big('LE BIG VASS', 0, 330, 250, T.yellow, T.blue, t, V(53.35)); slip('POUR VOUS SERVIR', 0, 540, 100, t, V(54.2), { drop: T.blue });
}
const SC = [[0, hook], [A1, wall], [9.65, bars], [27.9, drown], [30.68, wait], [V(30.62), platine], [V(35.35), diamant], [V(39.15), stade], [V(43.44), bruit], [V(46.7), question], [V(52.95), fin]];
const CUT = new Set([1, 3, 4]);                          // continuité ou coupe franche ; ailleurs, une nouvelle feuille glisse
window.SCENES = SC.map(s => remap(s[0], 0, 1));
function subtitle(t) {
  const c = TL.subs.filter(s => t >= VS(s[0]) - .04 && t < VS(s[1]) + .04).pop(); if (!c) return;
  let size = 60; const w0 = pop.measure(c[2], { size }); if (w0 > 920) size *= 920 / w0; const w = Math.min(w0, 920) + 60, y = 668;
  pop.fill(rectPts(-w / 2 + 9, y - 50 + 9, w, 100), T.red); pop.shape(rectPts(-w / 2, y - 50, w, 100), T.white, 6, { closed: true }); pop.text(c[2], 0, y + 3, { size });
}
window.render = tf => {
  const t = remap(tf, 1, 0);
  let n = 0; while (n + 1 < SC.length && t >= SC[n + 1][0]) n++;
  pop.begin({ x: 0, y: 0, zoom: 1 });
  const u = seg(t, SC[n][0], SC[n][0] + .2);
  if (n && !CUT.has(n) && u < 1) { SC[n - 1][1](t); pop.reads = []; pop.save(); pop.translate((n % 2 ? 1 : -1) * (1 - eo(u)) * (W + 40), 0); pop.clip(PAGE); SC[n][1](t); pop.restore(); pop.reads = []; }
  else SC[n][1](t);
  if (t < V(52.95)) subtitle(tf);
  const q = 1 - eo(seg(t, 0, .3)); pop.present({ cell: 13, offMax: t < .3 ? 26 : 4, ...(q > 0 ? { off: [[-22 * q, 8 * q], [1.2 + 20 * q, -.8], [-1, 1 - 18 * q]] } : {}) });
};
window.TEXTS = () => pop.reads.slice();
window.READY = true;
