import { createPop, T, ellipsePts, rectPts } from './engine/pop.js';
import { seg, eo, ei, ss, hash, lerp, TAU } from '/core/lib.js';
await document.fonts.load('100px Anton');
import { createPersos } from './perso.js';
const TL = await (await fetch('timeline.json')).json();
const W = 1080, H = 1920, HW = W / 2, HH = H / 2;
const pop = createPop(document.getElementById('c'), { W, H }); pop.lineK = 1;
window.DUR = TL.dur; const { himra, fan, vass, crown } = createPersos(pop);
const hop = (t, a, b, h) => { const u = seg(t, a, b); return 4 * h * u * (1 - u); };
const photo = new Image(); photo.src = 'himra_portrait.jpg'; await photo.decode();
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
  if (t < t0) return; const w = pop.measure(str, { size }); const mx = o.max || 960; if (w > mx) size *= mx / w; y = Math.max(y, -890 + size * .58);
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
  pop.fill(circ(R), kind === 'vinyl' ? T.blue : kind === 'or' ? T.yellow : T.white);
  if (kind === 'vinyl') { pop.black(circ(R)); for (let r = R * .48; r < R * .97; r += R * .057) pop.unblack(ring(r, r + R * .009)); for (const a of [-2.5, .64]) { const w = wedge(R * .45, R * .96, a, a + .42); pop.unblack(w); pop.fill(w, { b: .5 }); } }
  else {
    for (let k = 0; k < 8; k++) pop.over(wedge(R * .42, R * .97, k * TAU / 8 + t * .5, k * TAU / 8 + t * .5 + .38), kind === 'or' ? { r: k % 2 ? .45 : .15 } : { b: k % 2 ? .7 : .3, r: k % 4 ? 0 : .3 });
    for (let r = R * .5; r < R * .97; r += R * .09) pop.outline(circ(r), 3, { closed: true });
    pop.outline(circ(R), 14, { closed: true });
  }
  pop.save(); pop.rotate(t * (o.spin ?? 2)); pop.shape(circ(R * .42), o.label || T.yellow, 10, { closed: true }); pop.over(wedge(R * .15, R * .4, 0, Math.PI), { r: .4 });
  if (o.txt) { pop.text(o.txt[0], 0, -R * .275, { size: R * .14 }); pop.text(o.txt[1], 0, R * .285, { size: R * .15 }); }
  pop.restore(); pop.shape(circ(R * .1), o.hole || T.red, 8, { closed: true });
}

// objets : flamme, trône, stade en petit, pochette
const FL = [[0, -150], [46, -84], [88, -20], [84, 60], [40, 112], [0, 124], [-44, 112], [-86, 58], [-82, -8], [-50, -44], [-36, -4], [-14, -70]];
function flame(x, y, s, t = 0) { at(x, y, () => { const w = FL.map(([a, b]) => [a + Math.sin(t * 8 + b * .03) * 5 * (b < 0 ? 1 : .2), b]); const sm = smooth(w); pop.fill(sm.map(([a, b]) => [a + 9, b + 11]), T.blue); pop.shape(sm, T.yellow, 12, { closed: true }); pop.fill(sm.map(([a, b]) => [a * .5 + 2, b * .5 + 52]), T.red); }, 0, s); }
function smooth(p) { const o = [], n = p.length; for (let i = 0; i < n; i++) { const [a, b, c, d] = [p[(i + n - 1) % n], p[i], p[(i + 1) % n], p[(i + 2) % n]]; for (let k = 0; k < 6; k++) { const u = k / 6, u2 = u * u, u3 = u2 * u; o.push([0, 1].map(j => .5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u2 + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u3))); } } o.push(o[0]); return o; }
function throne(x, y, s) { at(x, y, () => {   // origine au pied, 560 de haut
  const b = (p, k, w = 12) => pop.shape(p, k, w, { closed: true });
  b([[-150, -90], [-160, -500], [-110, -560], [-60, -515], [0, -610], [60, -515], [110, -560], [160, -500], [150, -90], [-150, -90]], T.yellow, 14);
  b([[-105, -100], [-112, -460], [0, -505], [112, -460], [105, -100], [-105, -100]], T.red); for (const [a, c] of [[-55, -400], [55, -400], [0, -330], [-55, -260], [55, -260]]) pop.fill(circ(9, a, c, 14), T.yellow);
  b(rectPts(-165, -110, 330, 60), T.red); b(rectPts(-180, -55, 360, 55), T.yellow);
  for (const q of [-1, 1]) { b(rectPts(q * 165 - 28, -215, 56, 165), T.yellow); b(circ(36, q * 165, -222, 24), T.yellow); }
  }, 0, s); }
function bowl(x, y, s) { at(x, y, () => { pop.shape(ellipsePts(0, 0, 100, 74, 40), T.white, 10, { closed: true }); for (let k = 0; k < 26; k++) { const a = k * TAU / 26; pop.fill(circ(6, Math.cos(a) * 78, Math.sin(a) * 57, 8), k % 2 ? T.red : T.blue); } pop.shape(ellipsePts(0, 0, 56, 38, 30), T.green, 8, { closed: true }); }, 0, s); }
function sleeve(s, t) { pop.save(); pop.scale(s); pop.fill(rectPts(-188, -188, 400, 400), T.blue); pop.shape(rectPts(-200, -200, 400, 400), T.red, 14, { closed: true }); pop.over(circ(170, 0, 20), { y: .5 }); pop.save(); pop.clip(rectPts(-193, -193, 386, 386)); himra(0, 330, 470, { t: 0, pose: 'cross' }); pop.restore(); pop.outline(rectPts(-200, -200, 400, 400), 14, { closed: true }); pop.restore(); }
function flag(x, y, w) { const h = w * .62; at(x, y, () => { pop.fill(rectPts(-w / 2, -h / 2, w / 3, h), '#F08A24'); pop.spot(rectPts(-w / 2, -h / 2, w / 3, h), '#F08A24'); pop.fill(rectPts(-w / 6, -h / 2, w / 3, h), T.white); pop.spot(rectPts(w / 6, -h / 2, w / 3, h), '#1E9A5A'); pop.outline(rectPts(-w / 2, -h / 2, w, h), 8, { closed: true }); }, -.06); }
const leap = t => Math.abs(Math.sin(t * 7)) * 45;

// 1. l'escalier : cinq marches, cinq trophées
const ST = [.05, 1.04, 2.4, 3.44, 4.4], SX = k => -432 + 216 * k, SY = k => 370 - 160 * k, SW = ['UN ZÉNITH', "UN SINGLE D'OR", 'UNE FLAMME', 'UN ALBUM', 'UN STADE'];
const ICON = [t => at(0, 72, () => throne(0, 0, .3)), t => { pop.shape(circ(78), T.yellow, 11, { closed: true }); pop.outline(circ(58), 5, { closed: true }); pop.shape(circ(32), T.red, 8, { closed: true }); pop.fill(circ(7), T.white); const a = t * 3; pop.fill(wedge(40, 70, a, a + .4), T.white); }, t => flame(0, 4, .64, t), t => sleeve(.37, t), t => bowl(0, 0, .92)];
function stairs(t, on, c = [T.blue, T.red, T.blue, T.red, T.blue]) {
  for (let k = 0; k < 5; k++) { const y = SY(k); pop.shape(rectPts(SX(k) - 108, y, 216, 1400), c[k], 12, { closed: true }); pop.over(rectPts(SX(k) - 102, y + 230, 204, 1200), c[k] === T.red ? { y: .4 } : { r: .4 });
    if (on(k) > 0) at(SX(k), y + 118, () => ICON[k](t), 0, on(k)); else pop.text(String(k + 1), SX(k), y + 125, { size: 130, fill: T.white, outline: 10 }); }
}
function hook(t) {
  ground(T.yellow, { r: .25 }, t);
  stairs(t, k => { const u = seg(t, ST[k], ST[k] + .22); return k === 0 ? 1 : u > 0 ? .3 + .7 * eo(u) + .25 * Math.sin(u * Math.PI) : 0; });
  let q = 0; while (q < 4 && t >= ST[q + 1] - .3) q++; const u = q ? ss(seg(t, ST[q] - .3, ST[q] + .08)) : 1;
  const bx = q ? lerp(SX(q - 1), SX(q), u) : SX(0), by = q ? lerp(SY(q - 1), SY(q), u) : SY(0);
  himra(bx, by, 330, { t, pose: u < 1 || t > 5.5 ? 'up' : 'idle', mouth: 'smile', jump: q ? 110 * 4 * u * (1 - u) + (t > 5.5 ? leap(t) : 0) : 0 });
  if (t < 5.45) { let w = 0; while (w < 4 && t >= ST[w + 1]) w++; big(SW[w], 0, -790, 235, T.red, T.white, t + (w ? 0 : 1), ST[w], { id: 's' + w }); }
  else big('EN 11 MOIS', 0, -790, 235, T.red, T.white, t, 5.5);
}
// 2. la vraie photo dans une case, le personnage devant
function lui(t) {
  pop.fill(PAGE, T.red); for (let k = 0; k < 14; k++) { const a = k * TAU / 14; pop.over([[0, -150], [Math.cos(a) * 1500, -150 + Math.sin(a) * 1500], [Math.cos(a + .22) * 1500, -150 + Math.sin(a + .22) * 1500]], { y: .5 }); }
  at(-130, -290, () => { const w = 640, h = 952, r = rectPts(-w / 2, -h / 2, w, h); pop.fill(rectPts(-w / 2 + 2, -h / 2 + 4, w + 36, h + 36), T.blue); pop.shape(rectPts(-w / 2 - 22, -h / 2 - 22, w + 44, h + 44), T.white, 12, { closed: true }); pop.unblack(r); pop.S.drawImage(photo, -w / 2, -h / 2, w, h); pop.outline(r, 8, { closed: true }); }, -.04, 1 + .16 * (1 - eo(seg(t, 6.95, 7.2))));
  big('HIMRA', 0, 420, 400, T.yellow, T.blue, t, 7.8);
  const e = 700 * (1 - eo(seg(t, 7.3, 7.6))); himra(320 + e, 330, 600, { t, pose: 'cross', mouth: 'smile' });
}
// 3. le Zénith : le trône descend, la couronne tombe
function zenith(t) {
  ground(T.blue, { r: .4 }, t);
  for (const s of [-1, 1]) for (let k = 0; k < 3; k++) { const a = Math.sin(t * 1.4 + k + s) * .12; at(s * (180 + k * 150), -HH, () => pop.over([[-20, 0], [20, 0], [160, 1500], [-160, 1500]], { y: .35 }), s * (.1 + k * .07) + a); }
  const d = eo(seg(t, 12.55, 13.35)), y = lerp(-1150, 330, d), sh = t > 13.35 ? 8 * Math.exp(-(t - 13.35) * 9) * Math.sin(t * 90) : 0;
  pop.shape(rectPts(-HW - 20, 330, W + 40, 900), T.red, 14, { closed: true }); for (let k = 0; k < 9; k++) pop.over(rectPts(-HW + k * 130, 338, 65, 900), { b: .5 });
  if (d > 0) { throne(0, y + sh, 1.4); const c = seg(t, 14.3, 14.55); himra(0, y - 70 + sh, 560, { t, sit: true, pose: 'throne', mouth: t > 15.5 ? 'smile' : 'flat', crown: t >= 14.3, crownY: 520 * (1 - ei(c)) }); }
  if (t < 12.6) { big('28 JANVIER', 0, -640, 260, T.yellow, T.red, t, 8.7); slip('ZÉNITH DE PARIS', 0, -330, 130, t, 10.36); big('7 000 PLACES', 0, -60, 230, T.white, T.red, t, 11.64); }
  else if (t > 15.5) { big('NOUVEAU BOSS', 0, -780, 230, T.yellow, T.red, t, 15.56); }
  for (let k = 0; k < 5; k++) fan(-430 + k * 215, 1160 + 500 * (1 - eo(seg(t, 11.5 + k * .08, 11.9 + k * .08))), 400, k, { t, pose: 'up', mouth: 'open', jump: t > 13.3 ? Math.abs(Math.sin(t * 8 + k)) * 40 : 0 });
}
// 4. le single d'or
function or(t) {
  ground(T.red, { y: .45 }, t); const g = t >= 19.6, f = seg(t, 19.45, 19.8), k = Math.cos(f * Math.PI);
  if (t < 21) big(g ? "SINGLE D'OR" : t < 17.9 ? 'FÉVRIER' : 'NUMBER ONE', 0, -720, 270, g ? T.yellow : T.white, T.blue, t, g ? 19.65 : t < 17.9 ? 17.08 : 17.96);
  else { big(fmt(15e6 * eo(seg(t, 21.05, 22.4))), 0, -740, 260, T.yellow, T.blue, t + 1, 21, { read: t > 22.4 ? 1 : 0, id: 'mil' }); slip("D'ÉQUIVALENTS STREAMS EN FRANCE", 0, -545, 64, t, 21.56, { drop: T.blue }); }
  at(80, -90, () => { pop.scale(Math.max(.03, Math.abs(k)), 1); disc(375, t, { kind: f > .5 ? 'or' : 'vinyl', label: f > .5 ? T.white : T.yellow, hole: T.red }); });
  himra(-330, 480, 540, { t, pose: g ? 'up' : 'wave', mouth: g ? 'smile' : 'flat', jump: g ? leap(t) : 0 });
  if (t < 21) slip('FEAT. MINZ', 210, 420, 110, t, 18.68, { drop: T.blue });
  if (t > 23.4) { slip('1ER RAPPEUR IVOIRIEN', 130, 430, 88, t, 23.56, { drop: T.blue }); if (t > 23.7) flag(390, -330, 210); }
}
// 5. la Flamme
const NM = [['ASAKE', 28.95], ['TIAKOLA', 29.7], ['FALLY IPUPA', 30.44]];
function flamme(t) {
  pop.fill(PAGE, T.orange); for (let k = 0; k < 10; k++) pop.over(rectPts(-HW + k * 110 + Math.sin(t + k) * 6, -HH, 50, H), { r: 1 });
  pop.shape(rectPts(-HW - 20, 440, W + 40, 700), T.blue, 14, { closed: true });
  const win = t >= 31.45, m = t < 26.2 ? ['AVRIL', 25.55] : t < 28.15 ? ['UNE FLAMME', 27.07] : win ? ['HIMRA !', 31.79] : ['EN FACE', 28.2];
  big(m[0], 0, -750, win ? 330 : 280, T.yellow, T.blue, t, m[1], { id: m[0] });
  if (t < 28.15) { const s = 1.5 * (.4 + .6 * eo(seg(t, 26.9, 27.3))) + .06 * Math.sin(t * 6); if (t > 26.2) flame(150, -230, s * 1.25, t); himra(-290, 480, 520, { t, pose: t > 27 ? 'shrug' : 'idle', mouth: t > 27 ? 'open' : 'flat' }); return; }
  NM.forEach(([n, a], k) => { const o = eo(seg(t, a, a + .2)), dn = 1300 * ei(seg(t, 31.4 + k * .06, 31.9 + k * .06)); if (o <= 0) return;
    at(0, -470 + k * 215 + dn, () => { slip(n, k % 2 ? 60 : -60, 0, 150, t, a, { drop: [T.blue, T.red, T.blue][k], rot: k % 2 ? .04 : -.04 }); }); });
  if (!win) himra(0, 480 + 620 * (1 - eo(seg(t, 28.2, 28.5))), 330, { t, pose: 'cross' });
  else { const j = leap(t), x = 0; himra(x, 480, 640, { t, pose: 'trophy', mouth: 'smile', jump: j }); flame(x + 205, -215 - j, .95 + .04 * Math.sin(t * 9), t); for (const k of [1, 3]) fan(k === 1 ? -390 : 400, 480, 330, k, { t, pose: 'up', mouth: 'open', jump: Math.abs(Math.sin(t * 8 + k)) * 40 }); }
}
// 6. l'album
const GU = [['GAZO', 36.96, -300, 70], ['LETO', 37.53, 280, 100], ['LA FOUINE', 38.09, -220, 285], ['ELGRANDE TOTO', 38.72, 110, 485]];
function album(t) {
  ground(T.yellow, { r: .3 }, t); if (t < 34.2) big('29 MAI', 0, -750, 320, T.red, T.white, t, 33.28); else big("SORRY I'M BAD", 0, -750, 280, T.red, T.white, t, 34.88);
  const o = eo(seg(t, 34.25, 34.6)), v = eo(seg(t, 35.0, 35.7)), up = ss(seg(t, 36.7, 37.0));
  if (o > 0) at(-90 * v, lerp(-120, -260, up) + 900 * (1 - o), () => { at(240 * v, 0, () => disc(280, t, { label: T.red, hole: T.yellow })); sleeve(1.5, t); }, -.05, lerp(1, .86, up));
  if (t < 34.25) himra(0, 480, 700, { t, pose: 'stop', mouth: 'open' });
  if (t > 36) slip('17 TITRES', 235, lerp(330, -540, up), 120, t, 36.0, { drop: T.blue, ink: T.red, rot: .06 });
  GU.forEach(([n, a, x, y]) => slip(n, x, y, 118, t, a, { drop: T.blue, rot: x < 0 ? -.05 : .04 }));
}
function desole(t) {
  const no = t >= 41.95; ground(no ? T.red : T.blue, no ? { y: .45 } : { r: .4 }, t);
  if (!no) { big('DÉSOLÉ ?', 0, -700, 330, T.white, T.red, t, 39.92); himra(0, 560, 1000, { t, pose: 'shrug', mouth: 'flat' }); }
  else { big('DE RIEN', 0, -740, 340, T.yellow, T.blue, t, 42.0); himra(0, 560, 1000, { t, pose: 'cross', mouth: 'smile' }); if (t > 43) slip('DU TOUT', 230, 420, 150, t, 43.05, { drop: T.blue, ink: T.red, rot: -.1 }); }
}
// 7. la dernière marche : nouveau look
function montee(t) {
  const z = lerp(1, 1.75, ss(seg(t, 44.9, 45.5)));
  ground(T.yellow, { r: .25 }, t); pop.save(); pop.translate(-SX(4) * (z - 1) * .9, 150 * (z - 1)); pop.scale(z);
  stairs(t, k => k < 4 ? 1 : .8 + .25 * Math.abs(Math.sin(t * 6)));
  const u = ss(seg(t, 44.35, 44.95)); himra(lerp(SX(3), SX(4), u), lerp(SY(3), SY(4), u), 330, { t, look: u > .5 ? 2 : 1, pose: u > 0 ? 'up' : 'idle', mouth: 'smile', jump: 190 * 4 * u * (1 - u) }); pop.restore();
  if (t < 45.0) big('26 DÉCEMBRE', 0, -800, 270, T.red, T.white, t, 44.48);
}
// 8. Ébimpé : 600 points, 1 point = 100 places
const CROWD = (() => { const o = [], R = 13; const len = []; let tot = 0; for (let r = 0; r < R; r++) { const a = 285 + r * 17, b = 215 + r * 17; const l = TAU * Math.sqrt((a * a + b * b) / 2); len.push(l); tot += l; } let left = 600; for (let r = 0; r < R; r++) { const n = r === R - 1 ? left : Math.round(600 * len[r] / tot); left -= n; const a = 285 + r * 17, b = 215 + r * 17; for (let k = 0; k < n; k++) { const q = (k + (r % 2) / 2) / n * TAU; o.push([Math.cos(q) * a, Math.sin(q) * b, r + hash(r * 100 + k) * 3]); } } return o; })();

function stade(t) {
  ground(T.blue, { r: .4 }, t); const z = lerp(1.5, 1, eo(seg(t, 45.5, 46.6)));
  at(0, -20, () => {
    pop.fill(ellipsePts(14, 18, 520, 450, 80), T.red); pop.shape(ellipsePts(0, 0, 520, 450, 80), T.white, 16, { closed: true });
    pop.shape(ellipsePts(0, 0, 268, 198, 60), { y: 1, b: .55 }, 10, { closed: true }); pop.shape(rectPts(-90, 40, 180, 70), T.red, 8, { closed: true });
    const n = lerp(1, 17, seg(t, 45.6, 48.6)); CROWD.forEach(([x, y, o], i) => { if (o > n) return; const j = Math.max(0, Math.sin(t * 9 + i * 2.4)) * 5, p = circ(8.6, x, y - j, 10); if (i % 3 === 0) pop.fill(p, T.red); else if (i % 3 === 1) pop.fill(p, T.blue); else pop.black(p); });
    himra(0, 62, 300, { t, look: 2, pose: 'mic', mouth: 'open', jump: leap(t) * .3 });
  }, 0, z);
  if (t < 48.3) big('ÉBIMPÉ', 0, -690, 300, T.yellow, T.red, t + .1, 45.55); else big('60 000 PLACES', 0, -720, 300, T.yellow, T.red, t, 48.35);
  if (t < 48.3) { slip("CÔTE D'IVOIRE", -80, 490, 100, t, 47.3); if (t > 47.33) flag(330, 480, 170); } else pop.text('1 POINT = 100 PLACES', 0, 510, { size: 44, fill: T.white });
}
// 9. les portes
function portes(t) {
  ground(T.yellow, { r: .3 }, t); const c = ei(seg(t, 49.85, 50.6)), sh = t > 50.6 ? 14 * Math.exp(-(t - 50.6) * 9) * Math.sin(t * 90) : 0;
  pop.shape(rectPts(-470, -560, 940, 1010), T.red, 16, { closed: true }); pop.save(); pop.clip(rectPts(-400, -400, 800, 850));
  pop.fill(rectPts(-400, -400, 800, 850), T.blue); CROWD.slice(0, 340).forEach(([x, y], i) => pop.fill(circ(15, x * 1.0, y * 1.05 + 30 - Math.max(0, Math.sin(t * 9 + i)) * 8, 10), i % 3 ? (i % 3 === 1 ? T.yellow : T.white) : T.red)); himra(0, 330, 420, { t, look: 2, pose: 'up', mouth: 'open' });
  for (const s of [-1, 1]) { const x = s * lerp(610, 201, c) + sh; pop.shape(rectPts(x - 201, -404, 402, 860), T.white, 14, { closed: true }); for (let k = 0; k < 5; k++) pop.black(rectPts(x - 160 + k * 76, -380, 16, 810)); pop.black(circ(26, x - s * 150, 40)); }
  pop.restore(); pop.outline(rectPts(-400, -400, 800, 850), 14, { closed: true });
  pop.text("STADE D'ÉBIMPÉ", 0, -478, { size: 100, fill: T.white, outline: 9 });
  if (t < 51.55) big('17H30', 0, -770, 330, T.red, T.white, t, 50.5); else { big("C'EST PLEIN", 0, -770, 320, T.red, T.white, t, 51.58); }
  if (t > 51.75) at(0, -20, () => { const w = pop.measure('COMPLET', { size: 210 }) + 80; pop.shape(rectPts(-w / 2, -150, w, 300), T.white, 16, { closed: true }); pop.text('COMPLET', 0, 4, { size: 210, fill: T.red, read: 'cpl' }); }, -.1, 1 + .3 * (1 - eo(seg(t, 51.75, 51.9))));
  for (let k = 0; k < 5; k++) fan(-430 + k * 215, 1090 + 600 * (1 - eo(seg(t, 52.2 + k * .07, 52.6 + k * .07))), 390, k, { t, pose: k % 2 ? 'shout' : 'up', mouth: k % 2 ? 'open' : 'sad' });
}
// 10. le trône / le royaume
function royaume(t) {
  pop.fill(PAGE, T.blue); for (let k = 0; k < 12; k++) pop.over(rectPts(-HW + k * 95, -HH, 45, HH), { r: .4 });
  pop.save(); pop.clip(rectPts(-HW, -HH, W, HH - 60)); throne(270, -80, .95); himra(270, -130, 475, { t, sit: true, pose: 'throne', crown: true }); pop.restore();
  big('JANVIER', -250, -640, 190, T.white, T.red, t, 53.99, { max: 460 }); big('UN TRÔNE', -250, -400, 210, T.yellow, T.red, t, 54.9, { max: 460 }); slip('PARIS', -250, -200, 100, t, 55.1);
  const e = eo(seg(t, 55.55, 55.8)); if (e <= 0) { pop.shape(rectPts(-HW - 20, -60, W + 40, 1100), T.yellow, 14, { closed: true }); pop.over(rectPts(-HW, -50, W, 1100), { r: .3 }); for (let k = 0; k < 4; k++) fan(-390 + k * 260, 575, 400, k, { t, pose: 'shout', mouth: 'open' }); return; }
  at(0, (1 - e) * 1100, () => {
    pop.shape(rectPts(-HW - 20, -60, W + 40, 1100), T.red, 16, { closed: true }); for (let k = 0; k < 10; k++) { const a = Math.PI + k * Math.PI / 9; pop.over([[-250, 560], [-250 + Math.cos(a) * 900, 560 + Math.sin(a) * 610], [-250 + Math.cos(a + .16) * 900, 560 + Math.sin(a + .16) * 610]], { y: .5 }); }
    at(-250, 470, () => { pop.shape(ellipsePts(0, 0, 270, 110, 60), T.white, 12, { closed: true }); for (let r = 0; r < 3; r++) for (let k = 0; k < 44; k++) { const a = k * TAU / 44 + r * .07; pop.fill(circ(8, Math.cos(a) * (245 - r * 28), Math.sin(a) * (95 - r * 14) - Math.max(0, Math.sin(t * 9 + k * 2)) * 6, 8), k % 2 ? T.red : T.blue); } pop.shape(ellipsePts(0, 0, 160, 52, 40), T.green, 8, { closed: true }); });
    himra(-250, 485, 460, { t, look: 2, crown: true, pose: 'up', mouth: 'smile', jump: leap(t) * .5 });
    big('DÉCEMBRE', 280, 60, 170, T.white, T.blue, t, 55.7, { max: 440 }); big('LE ROYAUME', 280, 250, 190, T.yellow, T.blue, t, 56.6, { max: 440 }); slip('ABIDJAN', 280, 430, 110, t, 56.85, { drop: T.blue });
  });
}
// 11. la question
function question(t) {
  pop.fill(PAGE, T.white); pop.fill([[-HW, -HH], [HW, -HH], [HW, -140], [-HW, 40]], T.red); pop.fill([[-HW, 40], [HW, -140], [HW, HH], [-HW, HH]], T.blue);
  for (let k = 0; k < 9; k++) pop.over([[-HW + k * 130, -HH], [-HW + k * 130 + 60, -HH], [-HW + k * 130 + 60, -HH + 330], [-HW + k * 130, -HH + 330]], { y: .4 });
  pop.line([[-HW - 20, 43], [HW + 20, -143]], 18, { taper: 0 });
  slip('ET EN 2027 ?', 0, -800, 130, t, 57.83, { drop: T.blue });
  big('ACCOR ARENA', 0, -520, 270 * (1 + .02 * Math.sin(t * 7)), T.yellow, T.blue, t, 58.64);
  himra(0, 215, 560, { t, look: 2, pose: t > 58.6 ? 'shrug' : 'idle', mouth: 'smile' });
  if (t > 59.7) { slip('OU', 340, -20, 120, t, 59.75, { rot: .08 }); big('STADE DE FRANCE', 0, 325, 270 * (1 - .02 * Math.sin(t * 7)), T.white, T.red, t, 59.99); }
  if (t > 60.8) slip(t < 62 ? 'DIS-MOI EN COMMENTAIRE' : 'ABONNE-TOI', 0, 510, 88, t, t < 62 ? 60.87 : 62.07, { ink: t < 62 ? null : T.red });
}

// 8. signature
function fin(t) {
  ground(T.red, { y: .42 }, t); const s = 63.3, z = Math.exp(lerp(Math.log(2.1), 0, eo(seg(t, s, s + .9))));
  at(0, -170, () => disc(440, t, { txt: ['BIG', 'VASS'], hole: T.red, spin: 1.6 }), 0, z);
  { const e = 700 * (1 - eo(seg(t, 63.5, 63.9))); vass(-385 - e, 225, 380, { t, pose: 'wave' }); himra(385 + e, 225, 380, { t, look: 2, crown: true, pose: 'cross', mouth: 'smile' }); }
  big('LE BIG VASS', 0, 330, 250, T.yellow, T.blue, t, 63.75); slip('POUR VOUS SERVIR', 0, 540, 100, t, 64.56, { drop: T.blue });
}
const SC = [[0, hook], [6.95, lui], [8.55, zenith], [16.95, or], [25.4, flamme], [33.15, album], [39.75, desole], [43.5, montee], [45.5, stade], [49.55, portes], [53.65, royaume], [57.42, question], [63.3, fin]];
const CUT = new Set([1, 8]);
window.SCENES = SC.map(s => s[0]);
function subtitle(t) {
  const c = TL.subs.filter(s => t >= s[0] - .04 && t < s[1] + .04).pop(); if (!c) return;
  let size = 60; const w0 = pop.measure(c[2], { size }); if (w0 > 920) size *= 920 / w0; const w = Math.min(w0, 920) + 60, y = 668;
  pop.fill(rectPts(-w / 2 + 9, y - 50 + 9, w, 100), T.red); pop.shape(rectPts(-w / 2, y - 50, w, 100), T.white, 6, { closed: true }); pop.text(c[2], 0, y + 3, { size });
}
window.render = t => {
  let n = 0; while (n + 1 < SC.length && t >= SC[n + 1][0]) n++;
  pop.begin({ x: 0, y: 0, zoom: 1 });
  const u = seg(t, SC[n][0], SC[n][0] + .2);
  if (n && !CUT.has(n) && u < 1) { SC[n - 1][1](t); pop.reads = []; pop.save(); pop.translate((n % 2 ? 1 : -1) * (1 - eo(u)) * (W + 40), 0); pop.clip(PAGE); SC[n][1](t); pop.restore(); pop.reads = []; }
  else SC[n][1](t);
  if (t < 63.3) subtitle(t);
  const q = 1 - eo(seg(t, 0, .3)); pop.present({ cell: 13, offMax: t < .3 ? 26 : 4, ...(q > 0 ? { off: [[-22 * q, 8 * q], [1.2 + 20 * q, -.8], [-1, 1 - 18 * q]] } : {}) });
};
window.TEXTS = () => pop.reads.slice();
window.READY = true;
