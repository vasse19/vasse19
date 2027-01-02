import { createPop, T, ellipsePts, rectPts } from './engine/pop.js';
import { seg, eo, ei, ss, hash, lerp, TAU } from '/core/lib.js';
await document.fonts.load('100px Anton');
import { createPersos } from './perso.js';
const TL = await (await fetch('timeline.json')).json();
const W = 1080, H = 1920, HW = W / 2, HH = H / 2;
const pop = createPop(document.getElementById('c'), { W, H }); pop.lineK = 1;
window.DUR = TL.dur; const { fan, vass, rema, selena, dprince, fille } = createPersos(pop);
const hop = (t, a, b, h) => { const u = seg(t, a, b); return 4 * h * u * (1 - u); };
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


const leap = t => Math.abs(Math.sin(t * 7)) * 45;
function flagV(x, y, w, cols, o = {}) { const h = w * .64; at(x, y, () => { pop.fill(rectPts(-w / 2 + 12, -h / 2 + 12, w, h), T.blue); pop.fill(rectPts(-w / 2, -h / 2, w, h), T.white); cols.forEach((k, i) => { const r = o.hz ? rectPts(-w / 2, -h / 2 + h * o.hz[i], w, h * (o.hz[i + 1] - o.hz[i])) : rectPts(-w / 2 + i * w / 3, -h / 2, w / 3, h); if (k) pop.spot(r, k); }); if (o.sun) pop.shape(circ(h * .13), T.yellow, 5, { closed: true }); pop.outline(rectPts(-w / 2, -h / 2, w, h), 10, { closed: true }); }, o.rot || 0); }
function confetti(t, t0, n = 46) { if (t < t0) return; const d = t - t0; for (let k = 0; k < n; k++) { const x = (hash(k * 3) - .5) * W + Math.sin(d * 3 + k) * 30, y = -HH - 80 + ((hash(k * 7) * 1700 + d * (520 + hash(k) * 300)) % 1500); if (d < 1.2 && y > d * 1500 - HH) continue; at(x, y, () => pop.fill(rectPts(-13, -8, 26, 16), [T.yellow, T.white, T.red, T.blue][k % 4]), d * 5 + k); } }
function scene(y, k = T.red) { pop.shape(rectPts(-HW - 20, y, W + 40, 1200), k, 14, { closed: true }); for (let i = 0; i < 9; i++) pop.over(rectPts(-HW + i * 130, y + 8, 65, 1200), k === T.red ? { b: .5 } : { r: .4 }); }
function beams(t, k = { y: .35 }) { for (const s of [-1, 1]) for (let i = 0; i < 3; i++) at(s * (170 + i * 150), -HH, () => pop.over([[-20, 0], [20, 0], [160, 1500], [-160, 1500]], k), s * (.1 + i * .07) + Math.sin(t * 1.6 + i + s) * .13); }


const FR = ['#1E4FA0', null, '#E4232B'], NG = ['#0F8A4C', null, '#0F8A4C'];
const flagH = (x, y, w, c, o) => flagV(x, y, w, c, { ...o, hz: c.map((_, k) => k / c.length).concat(1) });
const ONE = (str, x, y, size, ink, drop, t, t0, t1, o) => { if (t < t1) big(str, x, y, size, ink, drop, t, t0, o); };
function notes(t, n = 7, x0 = 0) { for (let k = 0; k < n; k++) { const u = (t * .55 + k / n) % 1, x = x0 + (hash(k * 5) - .5) * 860 + Math.sin(t * 3 + k) * 26, y = lerp(160, -560, u); at(x, y, () => { pop.black(ellipsePts(0, 0, 26, 19, 24)); pop.line([[22, 0], [22, -86], [58, -66]], 11, { taper: 0 }); }, .15 * Math.sin(t * 4 + k), .6 + .5 * hash(k)); } }
function platines(y, t, k = T.blue) { pop.shape(rectPts(-470, y, 940, 700), k, 13, { closed: true }); pop.shape(rectPts(-500, y - 26, 1000, 62), T.white, 11, { closed: true }); for (const s of [-1, 1]) at(s * 290, y - 46, () => { pop.scale(1, .32); disc(165, t, { spin: 5, label: s > 0 ? T.yellow : T.red, hole: T.white }); }); for (let i = 0; i < 5; i++) { const q = Math.abs(Math.sin(t * 9 + i * 1.3)) * 110 + 20; pop.shape(rectPts(-95 + i * 40, y + 190 - q, 28, q), T.yellow, 6, { closed: true }); } }
const AF = [[-17, 15], [-10, 32], [10, 37], [20, 32], [32, 31], [43, 12], [51, 11], [40, -5], [40, -16], [32, -28], [20, -35], [14, -22], [12, -5], [8, 4], [-8, 4]];
function afrique(x, y, s, t) { at(x, y, () => { const p = AF.map(([a, b]) => [(a - 15) * 12, -b * 12]); pop.fill(p.map(([a, b]) => [a + 18, b + 18]), T.red); pop.shape(p, T.green, 15, { closed: true }); const r = (t * 1.6) % 1; for (const q of [r, (r + .5) % 1]) pop.outline(circ(30 + q * 300, -110, -84), 12 * (1 - q) + 1, { closed: true }); pop.shape(circ(20, -110, -84), T.red, 7, { closed: true }); }, 0, s); }
function nuit(t) { pop.fill(PAGE, T.purple); pop.over(PAGE, { b: .5 }); for (let k = 0; k < 40; k++) { const x = (hash(k) - .5) * W, y = -900 + hash(k * 3) * 950, r = 4 + hash(k * 7) * 6 * Math.abs(Math.sin(t * 2 + k)); pop.fill(circ(r, x, y, 10), T.white); } pop.shape(circ(78, 400, -520), T.yellow, 9, { closed: true }); for (const [x, y, q] of [[380, -540, 15], [425, -500, 20], [375, -490, 10]]) pop.outline(circ(q, x, y), 5, { closed: true }); }
function back(u) { return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2; }
const heart = (x, y, r) => { const p = []; for (let k = 0; k < 40; k++) { const a = k / 40 * TAU; p.push([x + r * Math.pow(Math.sin(a), 3), y - r * (13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a)) / 16]); } return p; };
function coeurs(t, t0, x0, n = 12) { for (let k = 0; k < n; k++) { const u = (t - t0) * .8 - k * .09; if (u <= 0 || u >= 1) continue; pop.shape(heart(x0 + (hash(k * 5) - .5) * 260 + Math.sin(u * 9 + k) * 30, lerp(380, -520, u), 30 + 34 * hash(k * 3)), T.red, 8, { closed: true }); } }
// téléphone 440 x 800 centré, contenu dessiné dans l'écran
function phone(x, y, s, t, ink, fn, o = {}) { at(x, y, () => { pop.fill(rectPts(-205, -385, 440, 800), o.drop || T.blue); pop.black(rectPts(-220, -400, 440, 800)); const E = rectPts(-196, -350, 392, 700); pop.unblack(E); pop.fill(E, ink); pop.save(); pop.clip(E); fn(); pop.restore();
  pop.shape(rectPts(-196, -350, 392, 74), T.white, 6, { closed: true }); pop.shape(circ(24, -156, -313), T.yellow, 5, { closed: true }); pop.text(o.nom || '@REMA', -48, -308, { size: 42 }); pop.shape(rectPts(-196, 276, 392, 74), T.white, 6, { closed: true }); pop.shape(heart(-150, 314, 25), o.like ? T.red : T.white, 6, { closed: true }); pop.text(o.vues || 'FREESTYLE', 20, 318, { size: 42 }); pop.outline(E, 8, { closed: true }); }, o.rot || 0, s); }
function gem(x, y, s, t) { at(x, y, () => { const P = [[-150, -60], [-85, -140], [85, -140], [150, -60], [0, 140]]; pop.fill(P.map(([a, b]) => [a + 14, b + 14]), T.red); pop.shape(P, T.white, 14, { closed: true }); pop.over([[-150, -60], [-60, -60], [0, 140]], { b: .55 }); pop.over([[60, -60], [150, -60], [0, 140]], { b: .3 }); pop.over([[-85, -140], [0, -140], [-60, -60]], { b: .25 }); pop.over([[0, -140], [85, -140], [60, -60]], { b: .55 }); pop.line([[-150, -60], [150, -60]], 9, { taper: 0 }); for (const p of [[[-85, -140], [-60, -60], [0, 140]], [[85, -140], [60, -60], [0, 140]], [[-60, -60], [0, -140], [60, -60]]]) pop.line(p, 7, { taper: 0 }); }, Math.sin(t * 3) * .05, s); for (let k = 0; k < 4; k++) { const q = Math.abs(Math.sin(t * 5 + k * 1.6)) * 46 * s, a = [-.6, -2.5, .5, 2.7][k], X = x + Math.cos(a) * 220 * s, Y = y + Math.sin(a) * 190 * s; pop.shape([[X, Y - q], [X + q * .22, Y - q * .22], [X + q, Y], [X + q * .22, Y + q * .22], [X, Y + q], [X - q * .22, Y + q * .22], [X - q, Y], [X - q * .22, Y - q * .22]], T.yellow, 5, { closed: true }); } }
const rect = (x, y, w, h, k, l = 10) => pop.shape(rectPts(x, y, w, h), k, l, { closed: true });
// 1. accroche
function hook(t) { const M = t >= 2.95; ground(M ? T.blue : T.yellow, { r: M ? .4 : .3 }, t);
  if (!M) { big(t < 1.85 ? 'UN FREESTYLE' : '5 ANS APRÈS…', 0, -740, 340, T.red, T.white, t + (t < 1.85 ? .3 : 0), t < 1.85 ? 0 : 1.93, { id: t < 1.85 ? 'a' : 'b' }); phone(0, 40, 1.28, t, T.red, () => { pop.over(rectPts(-196, -350, 392, 700), { y: .45 }); rema(0, 280, 520, { t, jeune: 1, pose: 'mic', mouth: 'open' }); }, { rot: .03 * Math.sin(t * 5), like: t > .9, vues: 'FREESTYLE' }); if (t > .5) coeurs(t, .5, 300, 14); return; }
  big(fmt(1e6 * Math.round(1000 * eo(seg(t, 2.95, 3.7)))), 0, -740, 340, T.yellow, T.red, t, 2.97, { read: 0 }); if (t > 3.5) slip('D’ÉCOUTES', 0, -530, 140, t, 3.55); rema(0, 590, 960, { t, pose: 'up', mouth: 'smile', jump: leap(t) * .5 }); confetti(t, 3.0, 40); }
// 2. 2018, Benin City
function benin(t) { ground(T.green, { y: .5 }, t); ONE('2018', 0, -720, 430, T.yellow, T.red, t, 4.45, 5.45); if (t >= 5.45) big('BENIN CITY', 0, -740, 340, T.yellow, T.red, t, 5.5); if (t > 7.0) slip('NIGERIA', 0, -520, 130, t, 7.04);
  for (let k = 0; k < 6; k++) { const x = -450 + k * 180, h = [230, 310, 200, 200, 300, 240][k], e = eo(seg(t, 4.3 + k * .05, 4.6 + k * .05)), y = 470 - h * e; rect(x - 78, y, 156, 800, k % 2 ? T.orange : T.yellow, 11); pop.shape([[x - 100, y + 4], [x, y - 66], [x + 100, y + 4]], T.red, 11, { closed: true }); for (const q of [-36, 36]) rect(x + q - 18, y + 46, 36, 50, T.blue, 7); }
  pop.shape(rectPts(-HW - 20, 440, W + 40, 900), T.red, 13, { closed: true }); pop.over(rectPts(-HW - 20, 448, W + 40, 900), { y: .6 }); flagV(330, -290, 290, NG, { rot: .05 }); const e = eo(seg(t, 4.9, 5.3)); rema(-120, 590 + 1100 * (1 - e), 760, { t, jeune: 1, pose: t > 6 ? 'wave' : 'idle', mouth: 'smile' }); }
// 3. l'église
function eglise(t) { ground(T.blue, { r: .4 }, t); big(t < 8.62 ? 'À L’ÉGLISE' : 'IL FAIT RAPPER LES JEUNES', 0, -740, 330, T.yellow, T.red, t, t < 8.62 ? 7.95 : 8.68, { id: t < 8.62 ? 'e' : 'r' });
  rect(-330, -160, 660, 800, T.white, 13); pop.shape([[-380, -150], [0, -420], [380, -150]], T.red, 13, { closed: true }); pop.line([[0, -420], [0, -560]], 24, { taper: 0 }); pop.line([[-48, -512], [48, -512]], 24, { taper: 0 }); for (const s of [-1, 1]) { const x = s * 215; pop.shape([...ellipsePts(x, 0, 56, 70, 20, Math.PI, TAU), [x + 56, 130], [x - 56, 130]], T.yellow, 10, { closed: true }); pop.line([[x, -66], [x, 130]], 7, { taper: 0 }); pop.line([[x - 54, 30], [x + 54, 30]], 7, { taper: 0 }); } pop.shape(circ(58, 0, -240), T.blue, 10, { closed: true }); rect(-HW - 20, 520, W + 40, 900, T.green, 13);
  notes(t, 5); rema(0, 540, 720, { t, jeune: 1, pose: 'mic', mouth: 'open', jump: leap(t) * .3 }); [-400, -235, 235, 400].forEach((x, k) => fan(x, 600, [380, 340, 350, 385][k], k + (k > 1 ? 1 : 0), { t, pose: t > 8.7 ? 'up' : 'idle', mouth: t > 8.7 ? 'open' : 'smile', jump: t > 8.7 ? leap(t + k * .2) * .6 : 0 })); }
// 4. il poste
function poste(t) { const P = t >= 12.4; ground(P ? T.red : T.yellow, P ? { y: .45 } : { r: .3 }, t); if (t < 10.7) big('UN JOUR…', 0, -740, 340, T.red, T.white, t, 10.08); else if (!P) big('UN SON DE D’PRINCE', 0, -740, 330, T.red, T.white, t, 10.78); else big('POSTÉ !', 0, -730, 420, T.yellow, T.blue, t, 12.48);
  phone(0, 60, 1.3 + (P ? .08 * (1 - eo(seg(t, 12.44, 12.7))) : 0), t, P ? T.yellow : T.blue, () => { pop.over(rectPts(-196, -350, 392, 700), { r: P ? .3 : .4 }); if (!P) for (let k = 0; k < 3; k++) { const u = (t * .7 + k / 3) % 1, x = -120 + k * 120; pop.black(ellipsePts(x, lerp(150, -260, u), 18, 13, 20)); pop.line([[x + 15, lerp(150, -260, u)], [x + 15, lerp(150, -260, u) - 62]], 8, { taper: 0 }); } rema(0, 285, 560, { t, jeune: 1, pose: 'mic', mouth: 'open' }); if (!P && t > 10.7) { pop.shape(circ(20, 150, -240), T.red, 6, { closed: true }); } }, { rot: P ? .05 * Math.sin(t * 6) : -.02, like: P, vues: P ? fmt(Math.round(3 + 900 * seg(t, 12.5, 13.5))) : 'REC' }); if (P) { coeurs(t, 12.5, -330, 10); coeurs(t, 12.5, 330, 10); } }
// 5. D'Prince, Lagos, contrat
function bus(x, y, s, t, fn) { at(x, y + Math.abs(Math.sin(t * 13)) * 9, () => { rect(-400, -330, 800, 330, T.yellow, 14); for (const q of [0, 1]) rect(-400, -130 + q * 42, 800, 16, T.white, 0.01), pop.black(rectPts(-396, -130 + q * 42, 792, 16)); for (let k = 0; k < 3; k++) rect(-355 + k * 195, -290, 165, 130, k === 1 ? T.white : T.blue, 10); pop.shape([[235, -290], [355, -290], [378, -160], [235, -160]], T.blue, 10, { closed: true }); fn?.(); pop.shape(circ(20, 375, -60), T.white, 8, { closed: true }); for (const q of [-240, 240]) at(q, 0, () => { pop.black(circ(74)); pop.shape(circ(38), T.white, 8, { closed: true }); for (let k = 0; k < 4; k++) pop.line([[0, 0], [Math.cos(k * TAU / 4) * 34, Math.sin(k * TAU / 4) * 34]], 7, { taper: 0 }); }, t * 9); }, 0, s); }
function dprinceS(t) { if (t < 15.0) { ground(T.purple, { y: .4 }, t); big('IL TOMBE DESSUS', 0, -740, 330, T.yellow, T.red, t, 13.8); dprince(-230, 590, 800, { t, pose: 'stop', mouth: t > 14.3 ? 'open' : 'flat', jump: t > 14.3 ? leap(t) * .3 : 0 }); phone(270, 60, .92, t, T.yellow, () => { pop.over(rectPts(-196, -350, 392, 700), { r: .3 }); rema(0, 285, 540, { t, jeune: 1, pose: 'mic', mouth: 'open' }); }, { rot: .06 * Math.sin(t * 7), like: true, vues: 'FREESTYLE', drop: T.red }); if (t > 14.3) slip('C’EST QUI, LUI ?!', -60, -520, 120, t, 14.33); return; }
  if (t < 16.35) { ground(T.blue, { r: .4 }, t); for (let k = 0; k < 9; k++) { const x = ((k * 170 - (t - 15) * 230) % 1530 + 1530) % 1530 - 765, h = 300 + hash(k * 9) * 420; rect(x - 75, 330 - h, 150, 1000, k % 3 ? T.white : T.orange, 11); for (let r = 0; r < Math.floor(h / 80) - 1; r++) for (const q of [-36, 20]) pop.black(rectPts(x + q - 6, 370 - h + r * 80, 28, 40)); } pop.fill(rectPts(-HW, 330, W, 900), T.purple); pop.line([[-HW, 330], [HW, 330]], 13, { taper: 0 }); for (let k = 0; k < 6; k++) pop.fill(rectPts(((k * 260 - (t - 15) * 1300) % 1560 + 1560) % 1560 - 780, 540, 150, 20), T.white); big('LAGOS', 0, -720, 430, T.yellow, T.red, t, 15.7); if (t < 15.7) big('IL LE FAIT VENIR', 0, -740, 330, T.yellow, T.red, t, 15.14); const e = eo(seg(t, 15.05, 15.5)); bus(-1000 * (1 - e), 470, 1.12, t, () => { pop.save(); pop.clip(rectPts(-155, -285, 155, 120)); rema(-77, 10, 330, { t, jeune: 1, pose: 'idle', mouth: 'smile' }); pop.restore(); pop.outline(rectPts(-160, -290, 165, 130), 10, { closed: true }); }); return; }
  ground(T.red, { y: .45 }, t); big('CONTRAT !', 0, -730, 400, T.yellow, T.blue, t, 16.49); const e = back(seg(t, 16.4, 16.65)); at(0, -250, () => { pop.fill(rectPts(-205, -235, 440, 500), T.blue); rect(-220, -250, 440, 500, T.white, 13); pop.text('CONTRAT', 0, -165, { size: 92 }); for (let k = 0; k < 4; k++) pop.line([[-160, -80 + k * 48], [k === 3 ? 20 : 160, -80 + k * 48]], 9, { taper: 0 }); const u = seg(t, 16.55, 16.9); pop.ribbon && pop.line(Array.from({ length: 14 }, (_, k) => [-130 + k * 20 * u, 165 + Math.sin(k * 1.7) * 24]), 10, { taper: 0 }); pop.shape(circ(48, 140, 165), T.red, 8, { closed: true }); pop.text('OK', 140, 170, { size: 48, fill: T.white, outline: 5 }); }, -.04, e + .01); rema(-270, 590, 700, { t, jeune: 1, pose: 'up', mouth: 'open', jump: leap(t) }); dprince(270, 590, 720, { t, pose: 'up', mouth: 'smile', jump: leap(t + .3) }); confetti(t, 16.5, 34); }
// 6. la soirée
function boule(t) { pop.line([[0, -HH], [0, -500]], 9, { taper: 0 }); at(0, -380, () => { pop.shape(circ(125), T.white, 13, { closed: true }); for (let r = 0; r < 7; r++) for (let k = 0; k < 8; k++) { const y = -105 + r * 32, w = Math.sqrt(Math.max(0, 120 * 120 - (y + 14) ** 2)); if (hash(r * 9 + k + Math.floor(t * 6)) > .5) pop.over(rectPts(-w + k * w / 4, y, w / 4 - 3, 28), hash(k + r) > .5 ? { b: .7 } : { r: .5 }); } for (const q of [-.6, 0, .6]) pop.outline(ellipsePts(0, 0, Math.abs(q) * 120 + 4, 124, 40), 4, { closed: true }); for (const y of [-60, 0, 60]) pop.line([[-Math.sqrt(15600 - y * y), y], [Math.sqrt(15600 - y * y), y]], 4, { taper: 0 }); }); }
function soiree(t) { const C = t >= 20.08; ground(C ? T.red : T.purple, C ? { y: .45 } : { y: .4 }, t); if (!C) { beams(t, { y: .5 }); boule(t); for (let k = 0; k < 14; k++) { const a = k * 2.4 + t * .6, r = 300 + hash(k) * 420; pop.over(ellipsePts(Math.cos(a) * r, -100 + Math.sin(a) * r, 26, 20, 16), { y: .8 }); } }
  if (t < 18.15) big('2022', 0, -730, 400, T.yellow, T.red, t, 17.26); else if (!C) big('UNE RENCONTRE', 0, -740, 330, T.yellow, T.red, t, 18.3); else if (t < 21.25) big('UNE CHANSON', 0, -740, 340, T.yellow, T.blue, t, 20.2); else big('CALM DOWN', 0, -730, 400, T.yellow, T.blue, t, 21.34);
  if (!C) { const e = eo(seg(t, 18.9, 19.3)); [-430, 430].forEach((x, k) => fan(x, 430, 420, k * 3 + 1, { t, pose: 'up', mouth: 'smile', jump: leap(t + k * .4) * .6 })); rect(-HW - 20, 440, W + 40, 900, T.blue, 13); for (let k = 0; k < 8; k++) pop.over(rectPts(-HW + k * 140, 448, 70, 900), { r: .5 }); rema(-210 + 200 * (1 - e), 590, 780, { t, pose: t > 19 ? 'wave' : 'idle', mouth: 'smile' }); fille(230 + 620 * (1 - e), 590, 740, { t, pose: 'idle', mouth: 'smile', jump: leap(t) * .25 }); if (t > 19.4) { const q = back(seg(t, 19.4, 19.65)); pop.shape(heart(10, -60, 80 * q * (1 + .1 * Math.sin(t * 14)) + 1), T.red, 11, { closed: true }); } return; }
  notes(t, 8); if (t > 21.25) { const q = back(seg(t, 21.3, 21.6)); at(0, -230, () => disc(300, t, { label: T.yellow, txt: ['CALM', 'DOWN'], hole: T.red, spin: 2 }), 0, q + .01); } rema(0, 590, t > 21.25 ? 620 : 900, { t, pose: 'mic', mouth: 'open', jump: leap(t) * .4 }); }
// 7. la France
function france(t) { const D = t >= 23.97; ground(D ? T.blue : T.yellow, { r: D ? .4 : .3 }, t); if (!D) { big(t < 22.9 ? 'SEPTEMBRE' : 'LA FRANCE CRAQUE', 0, -740, 340, T.red, T.white, t, t < 22.9 ? 22.2 : 22.97, { id: t < 22.9 ? 's' : 'f' }); const e = back(seg(t, 22.25, 22.6)); at(0, -270, () => flagV(0, 0, 560, FR, { rot: .04 * Math.sin(t * 5) }), 0, e + .01); for (let k = 0; k < 5; k++) fan(-430 + k * 215, 590, [520, 590, 550, 590, 520][k], k, { t, pose: t > 22.9 ? 'up' : 'idle', mouth: 'open', jump: t > 22.9 ? leap(t + k * .3) : 0 }); return; }
  big(t < 24.75 ? 'SINGLE DE…' : 'DIAMANT !', 0, -730, 400, T.yellow, T.red, t, t < 24.75 ? 24.03 : 24.8, { id: t < 24.75 ? 'q' : 'd' }); disc(360 * back(seg(t, 23.97, 24.3)) + .1, t, { kind: 'platine', label: T.blue, hole: T.yellow, drop: T.red }); if (t > 24.75) gem(0, -60, 1.35 * back(seg(t, 24.76, 25.05)) + .01, t); rema(-330, 600, 560, { t, pose: 'up', mouth: 'open', jump: leap(t) }); fan(330, 600, 520, 3, { t, pose: 'up', mouth: 'open', jump: leap(t + .3) }); if (t > 24.8) confetti(t, 24.8, 34); }
// 8. Selena
const US = ['#C8202F', null, '#C8202F', null, '#C8202F', null, '#C8202F'];
function usa(x, y, w, rot) { flagH(x, y, w, US, { rot }); const h = w * .64; at(x, y, () => { pop.spot(rectPts(-w / 2, -h / 2, w * .45, h * 4 / 7), '#1E3A7A'); for (let r = 0; r < 3; r++) for (let k = 0; k < 4; k++) pop.fill(circ(w * .016, -w * .44 + k * w * .11, -h * .42 + r * h * .18, 10), T.white); pop.outline(rectPts(-w / 2, -h / 2, w, h), 10, { closed: true }); }, rot); }
function remix(t) { const N3 = t >= 27.9; ground(N3 ? T.red : T.green, { y: N3 ? .45 : .5 }, t); beams(t); if (!N3) { if (t < 25.95) big('ENTRE-TEMPS…', 0, -740, 330, T.yellow, T.red, t, 25.58); else big('SELENA GOMEZ', 0, -740, 330, T.yellow, T.red, t, 26.0); if (t > 27.3) slip('LE REMIX', 0, -500, 140, t, 27.37); } else { big('N° 3', 0, -735, 380, T.yellow, T.blue, t, 28.0); if (t > 28.6) { usa(0, -415, 400, .03 * Math.sin(t * 5)); } confetti(t, 28, 34); }
  const e = eo(seg(t, 25.95, 26.4)); rema(-230, 590, N3 ? 740 : 840, { t, pose: N3 ? 'up' : 'idle', mouth: N3 ? 'open' : 'smile', jump: N3 ? leap(t) * .6 : 0 }); selena(235 + 700 * (1 - e), 590, N3 ? 700 : 790, { t, pose: N3 ? 'up' : t > 27 ? 'mic' : 'wave', mouth: t > 27 ? 'open' : 'smile', jump: N3 ? leap(t + .3) * .6 : 0 }); }
// 9. le milliard
function milliard(t) { const A = t >= 33.3; if (A) { ground(T.yellow, { r: .3 }, t); const j = Math.abs(Math.sin(t * 7)); big(t < 34.75 ? 'LE PREMIER !' : 'ARTISTE AFRICAIN', 0, -740, 360, T.red, T.white, t, t < 34.75 ? 33.48 : 34.84, { id: t < 34.75 ? '1' : 'a' }); afrique(0, -90, 1.12 + .05 * j, t); rema(0, 600, 720, { t, pose: 'up', mouth: 'smile', jump: leap(t) * .6 }); [-420, -255, 255, 420].forEach((x, k) => fan(x, 610, [430, 390, 390, 430][k], k, { t, pose: 'up', mouth: 'open', jump: leap(t + k * .3) })); confetti(t, 33.5, 30); return; }
  ground(T.blue, { r: .4 }, t); if (t < 31.25) big('SEPT. 2023', 0, -740, 370, T.yellow, T.red, t, 29.75); const n = 1e9 * Math.pow(seg(t, 29.8, 31.9), 2.2), full = t >= 31.9; if (t > 31.25) big('1 MILLIARD', 0, -740, 380, T.yellow, T.red, t, 31.5); at(0, -470, () => { pop.fill(rectPts(-468, -88, 960, 200), T.red); rect(-480, -100, 960, 200, T.white, 14); pop.text(fmt(full ? 1e9 : n), 0, 15, { size: 168, ...(full ? { fill: T.red } : {}) }); }, 0, 1 + (full ? .07 * (1 - eo(seg(t, 31.9, 32.2))) : .012 * Math.sin(t * 40)));
  if (t > 32.5) slip('D’ÉCOUTES SUR SPOTIFY', 0, -295, 92, t, 32.55); const lv = seg(t, 29.8, 31.9); for (let k = 0; k < 9; k++) { const h = (80 + k * 62) * ss(Math.min(1, Math.max(0, lv * 1.6 - k * .07))) + 22 * Math.abs(Math.sin(t * 8 + k)); rect(-500 + k * 113, 590 - h, 92, h + 10, [T.yellow, T.red, T.white][k % 3], 11); } rema(-60, 600, 640, { t, pose: full ? 'up' : 'idle', mouth: full ? 'open' : 'smile', jump: full ? leap(t) : 0 }); if (full) confetti(t, 31.9, 44); }
// 10. retour au freestyle
function retour(t) { ground(T.yellow, { r: .3 }, t); big(t < 37.0 ? 'TOUT ÇA…' : 'UN FREESTYLE', 0, -740, 340, T.red, T.white, t, t < 37 ? 36.46 : 37.12, { id: t < 37 ? 't' : 'u' }); phone(-215, 20, 1.02, t, T.red, () => { pop.over(rectPts(-196, -350, 392, 700), { y: .45 }); rema(0, 285, 540, { t, jeune: 1, pose: 'mic', mouth: 'open' }); }, { rot: -.05, like: true, vues: '2018' }); rema(275, 590, 820, { t, pose: 'idle', mouth: 'smile' }); if (t > 37.2) slip('5 ANS PLUS TARD', 200, -400, 92, t, 37.5, { rot: .04 }); }
// 11. question
function question(t) { pop.fill(PAGE, T.white); pop.over(PAGE, { y: .35 }); big(t < 39.58 ? 'ALORS ?' : 'CALM DOWN', 0, -750, 350, T.red, T.white, t, t < 39.58 ? 39.06 : 39.64, { id: t < 39.58 ? 'z' : 'c' });
  [[-265, T.red, 'AVEC', 40.34], [265, T.blue, 'SANS', 40.9]].forEach(([x, c, s, a], i) => { const e = back(seg(t, 38.95 + i * .1, 39.25 + i * .1)), on = t > a && t < a + .6; if (t < 38.95 + i * .1) return; at(x, -60, () => { pop.fill(rectPts(-228, -428, 480, 950), i ? T.red : T.blue); rect(-245, -445, 490, 950, c, on ? 26 : 13); pop.over(rectPts(-238, -438, 476, 936), i ? { r: .4 } : { y: .45 }); if (i) rema(0, 320, 530, { t, pose: 'mic', mouth: 'open', jump: leap(t) * .3 }); else { rema(-105, 320, 520, { t, pose: 'up', mouth: 'smile', jump: leap(t) * .3 }); selena(110, 320, 490, { t, pose: 'mic', mouth: 'open', jump: leap(t + .3) * .3 }); } if (t > a) at(0, -330, () => pop.text(s, 0, 20, { size: 190, fill: T.yellow, outline: 14 }), 0, back(seg(t, a, a + .2)) + .01); rect(-245, 350, 490, 155, T.white, 12); pop.text('SELENA', 0, 442, { size: 110 }); }, 0, e * (on ? 1.04 : 1)); });
  if (t > 41.95) slip(t < 42.97 ? 'DIS-MOI EN COMMENTAIRE' : 'ABONNE-TOI', 0, 528, 84, t, t < 42.97 ? 41.97 : 43.0, { ink: t < 42.97 ? null : T.red }); }
// 12. signature
function fin(t) { ground(T.red, { y: .42 }, t); const s = 44.2, z = Math.exp(lerp(Math.log(2.1), 0, eo(seg(t, s, s + .8)))); at(0, -170, () => disc(440, t, { txt: ['BIG', 'VASS'], hole: T.red, spin: 1.6 }), 0, z); const e = 700 * (1 - eo(seg(t, 44.35, 44.75))); vass(-385 - e, 225, 380, { t, pose: 'wave' }); rema(385 + e, 225, 390, { t, pose: 'up', mouth: 'smile' }); big('LE BIG VASS', 0, 330, 250, T.yellow, T.blue, t, 44.6); slip('POUR VOUS SERVIR', 0, 540, 100, t, 45.46, { drop: T.blue }); }
const SC = [[0, hook], [4.25, benin], [7.75, eglise], [9.92, poste], [13.55, dprinceS], [17.08, soiree], [22.0, france], [25.4, remix], [29.5, milliard], [36.25, retour], [38.85, question], [44.2, fin]];
const CUT = new Set([]);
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
  if (t < 44.2) subtitle(t);
  const q = 1 - eo(seg(t, 0, .3)); pop.present({ cell: 13, offMax: t < .3 ? 26 : 4, ...(q > 0 ? { off: [[-22 * q, 8 * q], [1.2 + 20 * q, -.8], [-1, 1 - 18 * q]] } : {}) });
};
window.TEXTS = () => pop.reads.slice();
window.READY = true;
