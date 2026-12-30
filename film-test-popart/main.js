import { createPop, T, ellipsePts, rectPts } from './engine/pop.js';
import { clamp, seg, eo, ss, back, hash, lerp, TAU } from '/core/lib.js';
await document.fonts.load('100px Anton');
const W = 1080, H = 1920, B = .5;                       // 120 BPM
const pop = createPop(document.getElementById('c'), { W, H });
pop.lineK = 1;                                           // les traits suivent l'échelle : la plongée reste continue
window.DUR = 21;
const START = [0, 4, 8, 12], WALL = 16, HALF = 1112;
const circ = (r, x = 0, y = 0, n = 72) => ellipsePts(x, y, r, r, n);
const ring = (r0, r1) => { const p = new Path2D(); p.arc(0, 0, r1, 0, TAU); p.closePath(); p.moveTo(r0, 0); p.arc(0, 0, r0, 0, TAU, true); p.closePath(); return p; };
const wedge = (r0, r1, a0, a1) => ellipsePts(0, 0, r1, r1, 14, a0, a1).concat(ellipsePts(0, 0, r0, r0, 14, a1, a0));
const penta = (r, x = 0, y = 0, a = -Math.PI / 2) => Array.from({ length: 6 }, (_, k) => [x + Math.cos(a + k * TAU / 5) * r, y + Math.sin(a + k * TAU / 5) * r]);
const grow = (n, t) => ss(seg(t, START[n], START[n] + .45)); // les trames poussent après l'arrivée
const pulse = t => Math.exp(-((t % B) / B) * 5);

const HOLE = [72, 84, 118 * Math.cos(Math.PI / 5)];       // rayon utile de chaque ouverture
const GROUND = [T.red, T.blue, T.yellow, T.red];
const RAY = [{ y: .42 }, { r: .4 }, { r: .3 }, { y: .42 }];

function ground(n, t, d) {
  pop.fill(rectPts(-W / 2, -H / 2, W, H), GROUND[n]);
  if (d <= 0) return;
  const c = RAY[n], ink = { r: (c.r || 0) * d, y: (c.y || 0) * d, b: 0 };
  pop.save(); pop.clip(rectPts(-W / 2, -H / 2, W, H));
  for (let k = 0; k < 12; k++) { const a = k * TAU / 12 + t * .07; pop.over([[0, 0], [Math.cos(a) * 1300, Math.sin(a) * 1300], [Math.cos(a + .26) * 1300, Math.sin(a + .26) * 1300]], ink); }
  pop.restore();
}
// l'affiche suivante, en miniature dans l'ouverture : c'est elle qu'on rejoint en plongeant
function nested(n, shape, t) {
  const s = HOLE[n] / HALF;
  pop.save(); pop.clip(shape); pop.scale(s); poster(n + 1, t); pop.restore();
}
const near = (n, t) => t > START[n] + 2.9;

function vinyl(t, nest) {
  const R = 455, hit = t < .4 ? 1 + .12 * (1 - eo(seg(t, 0, .3))) : 1 + .015 * pulse(t);
  for (let k = 0; k < 9; k++) {                          // égaliseur
    const i = Math.floor(t / (B / 2)), u = eo((t % (B / 2)) / (B / 2)), a = hash(k * 7.7 + i), b = hash(k * 7.7 + i - 1);
    const h = 90 + 250 * lerp(b, a, u), x = -486 + k * 110;
    pop.fill(rectPts(x + 10, 960 - h + 10, 92, h), T.blue); pop.shape(rectPts(x, 960 - h, 92, h + 20), T.yellow, 8);
  }
  pop.save(); pop.scale(hit);
  pop.fill(circ(R, 16, 18), T.blue);
  pop.fill(circ(R), T.blue); pop.black(circ(R));
  for (let r = 215; r < R - 14; r += 26) pop.unblack(ring(r, r + (r % 3 ? 3 : 5)));
  for (const a of [-2.5, .64]) { const w = wedge(205, R - 16, a, a + .42); pop.unblack(w); pop.fill(w, { b: .5 }); for (let r = 215; r < R - 14; r += 26) pop.line(ellipsePts(0, 0, r + 14, r + 14, 12, a, a + .42), 7, { taper: 0 }); }
  pop.save(); pop.rotate(t * 2.6);
  pop.shape(circ(190), T.yellow, 10); pop.over(wedge(80, 184, 0, Math.PI), { r: .4 });
  pop.text('LE BIG', 0, -128, { size: 62 }); pop.text('VASS', 0, 130, { size: 78 });
  pop.restore();
  pop.shape(circ(HOLE[0]), T.blue, 0);
  if (nest) nested(0, circ(HOLE[0]), t);
  pop.outline(circ(HOLE[0]), 8, { closed: true });
  pop.restore();
}

function reel(t, d, nest) {
  pop.save(); pop.translate(0, 740); pop.rotate(-.07);   // pellicule
  pop.fill(rectPts(-700, -150, 1400, 300), T.white); pop.black(rectPts(-700, -150, 1400, 300));
  const off = (t * 210) % 300;
  for (let k = -3; k < 5; k++) {
    const x = k * 300 - off, c = [T.red, T.yellow, T.white][((k + Math.floor(t * 210 / 300)) % 3 + 3) % 3];
    pop.fill(rectPts(x, -90, 276, 180), c); if (d) pop.over(ellipsePts(x + 138, 0, 62, 62, 30), { b: .5 * d });
    for (let j = 0; j < 5; j++) { pop.fill(rectPts(x + 8 + j * 60, -136, 30, 28), T.white); pop.fill(rectPts(x + 8 + j * 60, 108, 30, 28), T.white); }
  }
  pop.restore();
  const s = 1 + .015 * pulse(t);
  pop.save(); pop.scale(s);
  pop.fill(circ(440, 16, 18), T.red);
  pop.save(); pop.rotate(-t * 1.3);
  pop.shape(circ(440), T.yellow, 14); if (d) pop.over(ring(385, 432), { r: .4 * d }); pop.outline(circ(385), 6, { closed: true });
  for (let k = 0; k < 5; k++) { const a = k * TAU / 5, x = Math.cos(a) * 258, y = Math.sin(a) * 258; pop.shape(circ(100, x, y), T.blue, 12, { closed: true }); }
  pop.shape(circ(130), T.red, 12); for (let k = 0; k < 6; k++) pop.black(circ(9, Math.cos(k * TAU / 6) * 107, Math.sin(k * TAU / 6) * 107));
  pop.restore();
  pop.fill(circ(HOLE[1]), T.yellow);
  if (nest) nested(1, circ(HOLE[1]), t);
  pop.outline(circ(HOLE[1]), 8, { closed: true });
  pop.restore();
}

function ball(t, d, nest) {
  const R = 345, on = t >= 8 && t < 11, u = on ? (t - 8) % B / B : 0, h = on ? 150 * 4 * u * (1 - u) : 0;
  const sq = on ? .1 * Math.max(0, 1 - Math.min(u, 1 - u) / .16) : 0;
  const rot = on ? (Math.floor((t - 8) / B) + ss(u)) * TAU / 5 : 0;
  pop.fill(rectPts(-W / 2, 330, W, H / 2 - 330), { y: 1, b: .55 * d });
  pop.fill([[-540, 520], [540, 520], [540, 548], [-540, 548]], T.white); pop.outline(rectPts(-560, 330, 1120, 700), 10, { closed: true });
  pop.line(ellipsePts(0, 960, 330, 210, 50, Math.PI, TAU), 26, { taper: 0 }); pop.fill(pop.ribbon(ellipsePts(0, 960, 330, 210, 50, Math.PI, TAU), 18, { taper: .001 }), T.white);
  if (d) pop.over(ellipsePts(0, 372, 300 - h * .7, 44 - h * .1), { r: .45 * d, b: .75 * d });
  pop.save(); pop.translate(0, R - h); pop.scale(1 + sq * .7, 1 - sq); pop.translate(0, -R); pop.rotate(rot);
  const c = circ(R);
  pop.fill(c, T.white);
  pop.save(); pop.clip(c);
  if (d) { pop.save(); pop.rotate(-rot); pop.fill(wedge(R * .82, R + 4, -.5, 2.2), { b: .35 * d }); pop.restore(); }
  for (let k = 0; k < 5; k++) {
    const a = -Math.PI / 2 + k * TAU / 5, p = r => [Math.cos(a) * r, Math.sin(a) * r], a2 = a + TAU / 10;
    pop.line([p(118), p(215)], 12, { taper: 0 });
    const L = [Math.cos(a - .32) * 252, Math.sin(a - .32) * 252], M = [Math.cos(a + .32) * 252, Math.sin(a + .32) * 252];
    const patch = [p(215), M, [Math.cos(a + .24) * 370, Math.sin(a + .24) * 370], [Math.cos(a - .24) * 370, Math.sin(a - .24) * 370], L, p(215)];
    pop.shape(patch, T.red, 12, { closed: true });
    const N = [Math.cos(a + TAU / 5 - .32) * 252, Math.sin(a + TAU / 5 - .32) * 252];
    pop.line([M, [Math.cos(a2) * 268, Math.sin(a2) * 268], N], 12, { taper: 0 }); pop.line([[Math.cos(a2) * 268, Math.sin(a2) * 268], [Math.cos(a2) * 350, Math.sin(a2) * 350]], 12, { taper: 0 });
  }
  pop.restore();
  const P = penta(118);
  pop.fill(P, T.red); if (nest) nested(2, P, t); pop.outline(P, 12, { closed: true });
  pop.outline(c, 16, { closed: true });
  pop.restore();
}

// micro imprimé encre par encre : jaune 12, bleu 12,5, trames 13, noir 13,5
function mic(t, all) {
  const y = all || t >= 12, b = all || t >= 12.5, d = all ? 1 : ss(seg(t, 13, 13.3)), k = all || t >= 13.5;
  const slide = t0 => all ? 0 : 46 * (1 - eo(seg(t, t0, t0 + .22)));
  const R = 300, sing = t >= 14 && !all ? 1 + .03 * pulse(t) : 1;
  const body = [[-168, 330], [168, 330], [112, 1000], [-112, 1000], [-168, 330]], band = rectPts(-205, 250, 410, 96);
  if (k && t >= 14) for (let i = 0; i < 3; i++) {        // ondes de voix, une par croche
    const u = ((t - i * .25) % .75) / .75, r = 350 + u * 170; if (all || t >= 14 + i * .25) for (const a of [-.55, Math.PI - .55]) pop.fill(pop.ribbon(ellipsePts(0, 0, r, r, 24, a, a + 1.1), 34 * (1 - u) + 4, { taper: .3 }), T.white);
  }
  pop.save(); pop.rotate(.1); pop.scale(sing);
  pop.fill(body, T.white); pop.fill(circ(R), T.white); pop.fill(band, T.white);
  const sh = (s, dx) => s.map(([x, yy]) => [x + dx, yy]);
  if (b) { pop.fill(sh(body, slide(12.5)), T.blue); if (d) pop.fill([[-168, 346], [-96, 346], [-66, 1000], [-112, 1000]], { b: 1 - .55 * d }); }
  if (y) { pop.fill(sh(circ(R), -slide(12)), T.yellow); pop.fill(sh(band, -slide(12)), T.yellow); }
  if (d) { pop.save(); pop.clip(circ(R)); const p = new Path2D(); p.arc(0, 0, 340, 0, TAU); p.arc(-70, -80, 300, 0, TAU, true); pop.over(p, { r: .5 * d }); pop.restore(); pop.over(rectPts(40, 250, 165, 96), { r: .5 * d }); }
  if (k) {
    pop.save(); pop.clip(circ(R));
    for (let i = -8; i <= 8; i++) for (const s of [1, -1]) { const o = i * 62, q = []; for (let j = -8; j <= 8; j++) { const v = j * 45; q.push([o + v * .7 + Math.sin(j / 8 * 1.5) * 20 * s, s * v]); } pop.line(q, 9, { taper: 0 }); }
    pop.restore();
    pop.outline(circ(R), 18, { closed: true }); pop.outline(body, 16, { closed: true }); pop.shape(rectPts(-34, 470, 68, 120), T.red, 10, { closed: true });
    pop.outline(band, 14, { closed: true });
  }
  pop.restore();
}

function poster(n, t, all) {
  const d = all ? 1 : grow(n, t), nest = !all && near(n, t);
  ground(n, t, n === 3 && !all ? ss(seg(t, 13, 13.3)) : d);
  if (n === 0) vinyl(t, nest); if (n === 1) reel(t, d, nest); if (n === 2) ball(all ? 0 : t, d, nest); if (n === 3) mic(t, all);
}
function title(str, y, size, ink, drop, t, t0, id = str) {
  const p = seg(t, t0, t0 + .3); if (t < t0) return;
  const e = eo(p), dx = 90 * (1 - e), dy = -40 * (1 - e), o = { size, lh: 1.12 };
  pop.text(str, 14 - dx * .6, y + 14 - dy * .6, { ...o, outline: size * .05 }); pop.text(str, 14 - dx * .6, y + 14 - dy * .6, { ...o, fill: drop });
  pop.text(str, dx, y + dy, { ...o, ...(p > .45 ? { outline: size * .06 } : {}), fill: ink, ...(p >= 1 ? { read: id } : {}) });
}
const TITLES = [['MUSIQUE', -690, 278, T.yellow, T.blue, -.3], ['CULTURE', -690, 300, T.white, T.red, 4], ['SPORT', -700, 330, T.red, T.white, 8], ['UNE SEULE\nVOIX', -610, 236, T.white, T.blue, 13]];

window.render = t => {
  const n = t < 4 ? 0 : t < 8 ? 1 : t < 12 ? 2 : 3;
  let off = null;
  if (t < WALL) {
    let z = 1 + .035 * eo(seg(t, START[n], START[n] + 1.2));
    if (n < 3) { const u = seg(t, START[n] + 3, START[n] + 4); z *= Math.exp(Math.log(HALF / HOLE[n] / 1.035) * Math.pow(u, 1.9)); }
    pop.begin({ x: 0, y: 0, zoom: z });
    poster(n, t);
    title(...TITLES[n].slice(0, 5), t, TITLES[n][5]);
    const q = 1 - eo(seg(t, START[n], START[n] + .35)); if (n === 0) off = [[-22 * q, 8 * q], [1.2 + 20 * q, -.8], [-1, 1 - 18 * q]];
  } else {
    const u = ss(seg(t, WALL, WALL + 2.4)), z = Math.exp(lerp(Math.log(1.035), Math.log(.315), u)) * (1 - .03 * seg(t, 18.4, 21));
    const sx = W + 60, sy = H + 60;
    pop.begin({ x: 0, y: lerp(0, 330, u), zoom: z }, { desk: null });
    pop.fill(rectPts(-6000, -6000, 12000, 12000), T.white);
    for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) {
      if (Math.abs(i * sx) - W / 2 > W / 2 / z || Math.abs(j * sy - lerp(0, 330, u)) - H / 2 > H / 2 / z) continue;
      const k = i || j ? ((i + 2 * j) % 3 + 3) % 3 : 3;
      pop.save(); pop.translate(i * sx, j * sy); pop.clip(rectPts(-W / 2, -H / 2, W, H)); poster(k, t, true);
      const Q = TITLES[k]; if (i || j) title(...Q.slice(0, 5), 99, 0, 'mur'); else title(...Q.slice(0, 5), 99, 0, 'v');
      pop.restore();
    }
    pop.reads = [];
    // carton final, tamponné sur le mur
    if (t >= 16.5) {
      const p = seg(t, 16.5, 16.72), s = 1 + .16 * (1 - eo(p));
      pop.save();[pop.P, pop.L, pop.S].forEach(c => c.setTransform(1, 0, 0, 1, 0, 0));
      pop.translate(W / 2, 1420); pop.rotate(-.035); pop.scale(s);
      pop.fill(rectPts(-462, -212, 960, 460), T.red); pop.shape(rectPts(-480, -230, 960, 460), T.white, 12, { closed: true });
      pop.text('LE BIG VASS', 10, -52, { size: 200, fill: T.blue }); pop.text('LE BIG VASS', 0, -62, { size: 200, outline: 14, fill: T.yellow, ...(p >= 1 ? { read: 'fin1' } : {}) });
      if (t >= 17) pop.text('POUR VOUS SERVIR', 0, 144 + 20 * (1 - eo(seg(t, 17, 17.2))), { size: 100, ...(t > 17.2 ? { read: 'fin2' } : {}) });
      pop.restore();
    }
  }
  pop.present({ cell: 13, offMax: t < .4 ? 26 : 4, ...(off ? { off } : {}) });
};
window.TEXTS = () => pop.reads.slice();
window.READY = true;
