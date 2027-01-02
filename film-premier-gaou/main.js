import { createPop, T, ellipsePts, rectPts } from './engine/pop.js';
import { seg, eo, ei, ss, hash, lerp, TAU } from '/core/lib.js';
await document.fonts.load('100px Anton');
import { createPersos } from './perso.js';
const TL = await (await fetch('timeline.json')).json();
const W = 1080, H = 1920, HW = W / 2, HH = H / 2;
const pop = createPop(document.getElementById('c'), { W, H }); pop.lineK = 1;
window.DUR = TL.dur; const { diva, fan, vass, gars, magic, sinclar, mercier, nitefreak, coiffeuse, tems } = createPersos(pop);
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


const CI = ['#F08A1C', null, '#0F8A4C'], FR = ['#1E4FA0', null, '#E4232B'], NG = ['#0F8A4C', null, '#0F8A4C'], HT = ['#1E3FA0', '#D2143A'], ZW = ['#1F8A3C', '#F3C81E', '#D0222F', '#1B1B1F', '#D0222F', '#F3C81E', '#1F8A3C'];
const flagH = (x, y, w, c, o) => flagV(x, y, w, c, { ...o, hz: c.map((_, k) => k / c.length).concat(1) });
const ONE = (str, x, y, size, ink, drop, t, t0, t1, o) => { if (t < t1) big(str, x, y, size, ink, drop, t, t0, o); };
// cassette 400 x 250 centrée
function cassette(x, y, s, t, rot = 0) { at(x, y, () => { pop.fill(rectPts(-188, -113, 400, 250), T.blue); pop.shape(rectPts(-200, -125, 400, 250), T.red, 12, { closed: true }); pop.shape(rectPts(-172, -100, 344, 130), T.white, 8, { closed: true }); pop.text('PREMIER GAOU', 0, -62, { size: 46 }); pop.black(rectPts(-110, -36, 220, 56));
  for (const q of [-1, 1]) at(q * 66, -8, () => { pop.shape(circ(21), T.white, 5, { closed: true }); for (let k = 0; k < 3; k++) { const a = k * TAU / 3; pop.line([[0, 0], [Math.cos(a) * 19, Math.sin(a) * 19]], 6, { taper: 0 }); } }, t * 4); pop.shape([[-110, 125], [-88, 56], [88, 56], [110, 125]], T.yellow, 8, { closed: true }); for (const q of [-50, 50]) pop.black(circ(9, q, 98)); }, rot, s); }
function coin(x, y, r, t = 0, txt = 'F') { const k = Math.abs(Math.cos(t * 5)) * .75 + .25; at(x, y, () => { pop.scale(k, 1); pop.shape(circ(r), T.yellow, 9, { closed: true }); pop.outline(circ(r * .76), 5, { closed: true }); pop.text(txt, 0, r * (txt.length > 2 ? .07 : .1), { size: r * (txt.length > 2 ? .62 : 1.05) }); }); }
function notes(t, n = 7, x0 = 0) { for (let k = 0; k < n; k++) { const u = (t * .55 + k / n) % 1, x = x0 + (hash(k * 5) - .5) * 860 + Math.sin(t * 3 + k) * 26, y = lerp(160, -560, u); at(x, y, () => { pop.black(ellipsePts(0, 0, 26, 19, 24)); pop.line([[22, 0], [22, -86], [58, -66]], 11, { taper: 0 }); }, .15 * Math.sin(t * 4 + k), .6 + .5 * hash(k)); } }
function platines(y, t, k = T.blue) { pop.shape(rectPts(-470, y, 940, 700), k, 13, { closed: true }); pop.shape(rectPts(-500, y - 26, 1000, 62), T.white, 11, { closed: true }); for (const s of [-1, 1]) at(s * 290, y - 46, () => { pop.scale(1, .32); disc(165, t, { spin: 5, label: s > 0 ? T.yellow : T.red, hole: T.white }); }); for (let i = 0; i < 5; i++) { const q = Math.abs(Math.sin(t * 9 + i * 1.3)) * 110 + 20; pop.shape(rectPts(-95 + i * 40, y + 190 - q, 28, q), T.yellow, 6, { closed: true }); } }
const AF = [[-17, 15], [-10, 32], [10, 37], [20, 32], [32, 31], [43, 12], [51, 11], [40, -5], [40, -16], [32, -28], [20, -35], [14, -22], [12, -5], [8, 4], [-8, 4]];
function afrique(x, y, s, t) { at(x, y, () => { const p = AF.map(([a, b]) => [(a - 15) * 12, -b * 12]); pop.fill(p.map(([a, b]) => [a + 18, b + 18]), T.red); pop.shape(p, T.green, 15, { closed: true }); const r = (t * 1.6) % 1; for (const q of [r, (r + .5) % 1]) pop.outline(circ(30 + q * 300, -246, -64), 12 * (1 - q) + 1, { closed: true }); pop.shape(circ(20, -246, -64), T.red, 7, { closed: true }); }, 0, s); }
function nuit(t) { pop.fill(PAGE, T.purple); pop.over(PAGE, { b: .5 }); for (let k = 0; k < 40; k++) { const x = (hash(k) - .5) * W, y = -900 + hash(k * 3) * 950, r = 4 + hash(k * 7) * 6 * Math.abs(Math.sin(t * 2 + k)); pop.fill(circ(r, x, y, 10), T.white); } pop.shape(circ(78, 400, -520), T.yellow, 9, { closed: true }); for (const [x, y, q] of [[380, -540, 15], [425, -500, 20], [375, -490, 10]]) pop.outline(circ(q, x, y), 5, { closed: true }); }
// 1. accroche
function hook(t) { ground(T.yellow, { r: .3 }, t); big(t < 1.42 ? 'SANS ELLES…' : 'PAS DE TUBE ?', 0, -740, 340, T.red, T.white, t + (t < 1.42 ? .3 : 0), t < 1.42 ? 0 : 1.44, { id: t < 1.42 ? 'a' : 'b' }); const e = back(seg(t, 1.35, 1.7)), q = Math.sin(t * 7) * 12; if (t > 1.35) cassette(0, -290 + q, 2 * e, t, -.05 + .03 * Math.sin(t * 5)); coiffeuse(0, -330, 560, 640, { t, pose: 'up', mouth: 'open', jump: leap(t) * .6 }); coiffeuse(2, 330, 560, 640, { t, pose: 'up', mouth: 'smile', jump: leap(t + .2) * .6 }); coiffeuse(1, 0, 590, 720, { t, pose: 'up', mouth: 'smile', jump: leap(t + .4) * .6 }); if (t < 1.35) slip('COIFFEUSES D’ABIDJAN', 0, -450, 100, t + .2, .1); }
function back(u) { return 1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2; }
// 2. 1999 : quatre gars, pas un franc
function bande(t) { const P = t >= 8.55; ground(P ? T.red : T.blue, P ? { y: .45 } : { r: .4 }, t); if (!P) ONE('1999', 0, -720, 430, T.yellow, T.red, t, 3.76, 5.25); if (!P && t > 5.25) big('MAGIC SYSTEM', 0, -740, 330, T.yellow, T.red, t, 5.28); if (P) big('PAS UN FRANC', 0, -740, 330, T.yellow, T.blue, t, 8.62);
  if (t > 7.4 && !P) { notes(t); slip('UNE CHANSON', 0, -480, 140, t, 7.5); } if (t < 7.4) flagV(0, -310, 330, CI, { rot: -.04 }); if (P) { at(0, -300, () => { pop.shape(rectPts(-330, -100, 660, 200), T.white, 13, { closed: true }); pop.text('STUDIO', -60, 16, { size: 150 }); pop.line([[195, 0], [290, 0]], 20, { taper: 0 }); pop.line([[250, -44], [296, 0], [250, 44]], 20, { taper: 0 }); }, .03); }
  for (let k = 0; k < 4; k++) { const a = 4 + [0, .25, .5, .75][k], e = eo(seg(t, a, a + .28)), X = [-395, -135, 135, 395][k]; magic(k, X, 560 + 1100 * (1 - e), [560, 600, 590, 560][k], { t, pose: P ? 'shrug' : t > 7.4 ? (k ? 'up' : 'mic') : 'idle', mouth: P ? 'sad' : t > 7.4 ? 'open' : 'smile', jump: !P && t > 7.4 ? leap(t + k * .2) * .5 : 0 }); } }
// 3. la quête
function quete(t) { ground(T.yellow, { r: .3 }, t); const n = Math.round(1500 * ss(seg(t, 11.5, 12.7)) / 25) * 25; if (t < 11.6) big('ELLES COTISENT', 0, -740, 320, T.red, T.white, t, 10.5); else if (t < 13.88) { big(fmt(n) + ' FRANCS', 0, -740, 340, T.red, T.white, t, 11.6, { read: 0, max: 900 }); if (t > 13.1) slip('CFA', 330, -520, 130, t, 13.15); } else { big('1 500 FRANCS', 0, -740, 320, T.red, T.white, t, 11.6); big('2 €', 0, -288, 260, T.yellow, T.blue, t, 14.55); if (t > 13.9) slip('À PEINE PLUS DE', 0, -520, 100, t, 13.95); }
  for (let k = 0; k < 18; k++) { const a = 11 + k * .11, u = seg(t, a, a + .55); if (u <= 0 || u >= 1) continue; const s = [-360, 0, 360][k % 3]; coin(lerp(s, 0, u), lerp(60, 330, u) - 380 * Math.sin(Math.PI * u), 46, t + k); }
  [[0, -350, 560], [1, 0, 320], [2, 350, 560]].forEach(([k, x, y]) => coiffeuse(k, x, y, k === 1 ? 470 : 600, { t, pose: t > 13.9 ? 'up' : k === 1 ? 'up' : 'wave', mouth: 'smile', jump: leap(t + k * .3) * .4 }));
  at(0, 560, () => { pop.fill(rectPts(-138, -200, 300, 216), T.blue); pop.shape(rectPts(-150, -210, 300, 210), T.red, 12, { closed: true }); pop.black(rectPts(-70, -196, 140, 20)); pop.text('STUDIO', 0, -90, { size: 84, fill: T.white, outline: 7 }); }, 0, 1 + .06 * (t < 13.2 && t > 11.3 ? Math.abs(Math.sin(t * 18)) : 0)); }
// 4. devant la porte
function porte(t) { const O = t >= 20.62; if (t >= 21.45) return enreg(t); nuit(t); pop.spot(rectPts(-HW - 20, 380, W + 40, 1200), '#3A3F5E'); pop.line([[-HW, 380], [HW, 380]], 13, { taper: 0 }); pop.fill(rectPts(-430, -420, 860, 800), T.orange); pop.outline(rectPts(-430, -420, 860, 800), 13, { closed: true }); for (let r = 0; r < 9; r++) pop.line([[-424, -350 + r * 88], [424, -350 + r * 88]], 3, { taper: 0 });
  pop.shape(rectPts(-250, -395, 500, 130), T.red, 11, { closed: true }); pop.text('STUDIO', 0, -328, { size: 120, fill: T.yellow, outline: 9 }); const w = O ? 1 - .82 * eo(seg(t, 20.62, 20.95)) : 1; pop.shape(rectPts(-130, -230, 260, 610), O ? T.yellow : T.blue, 12, { closed: true }); if (O) pop.spot([[-130, 380], [130, 380], [430, 900], [-430, 900]], '#F4D774'); pop.shape([[-130, -230], [-130 + 260 * w, -230 + 40 * (1 - w)], [-130 + 260 * w, 380 + 50 * (1 - w)], [-130, 380]], T.blue, 12, { closed: true }); if (!O) pop.shape(circ(14, 92, 90), T.yellow, 6, { closed: true });
  const D = t >= 16.75; if (t < 18.1) ONE(D ? 'ILS DORMENT' : 'AU STUDIO…', 0, -740, 320, T.yellow, T.red, t, D ? 16.9 : 15.5, 99, { id: D ? 'd' : 's' }); else if (!O) big(t < 19.2 ? 'LE PRODUCTEUR' : 'IL REVIENT !', 0, -740, 310, T.yellow, T.red, t, t < 19.2 ? 18.3 : 19.26, { id: t < 19.2 ? 'p' : 'r' }); else big('IL OUVRE !', 0, -740, 350, T.yellow, T.red, t, 20.66);
  if (!D) for (let k = 0; k < 4; k++) magic(k, [-395, -135, 135, 395][k], 560, 540, { t, pose: 'idle', mouth: 'flat' });
  else { const up = O ? 1 : 0; for (let k = 0; k < 4; k++) { const X = [-400, -150, 170, 410][k], lean = [-.2, .22, -.18, .2][k]; if (up) magic(k, X, 570, 500, { t, pose: 'up', mouth: 'open', jump: leap(t + k * .2) * .5 }); else at(X, 585, () => magic(k, 0, 0, 500, { t: t * .3, sit: 1, pose: 'sad', dort: true, tilt: lean * 1.6 }), lean * .25); } if (!O) for (let k = 0; k < 5; k++) { const u = (t * .5 + k / 5) % 1; pop.text('Z', -300 + k * 150 + Math.sin(t * 2 + k) * 20, lerp(240, -60, u), { size: 60 + 70 * u, fill: T.white, outline: 7 }); } }
  if (t > 18.1 && !O) { const e = eo(seg(t, 18.1, 18.7)); gars(600 - 360 * e, 420, 610, { t, top: T.red, skin: '#7E4E2E', coupe: 'casquette', chapeau: '#23232B', lunettes: true, barbe: '#1B1310', pose: t > 19.2 ? 'stop' : 'idle', mouth: 'open' }); if (t > 19.35) { const b = back(seg(t, 19.35, 19.6)); at(-110, -130, () => { pop.shape(ellipsePts(0, 0, 230, 105, 50), T.white, 11, { closed: true }); pop.shape([[130, 70], [250, 140], [185, 30]], T.white, 11, {}); pop.fill(ellipsePts(0, 0, 222, 97, 50), T.white); pop.text('MA SOURIS !', 0, 8, { size: 88 }); }, -.03, b); } } }
function enreg(t) { ground(T.red, { y: .45 }, t); big('ILS ENREGISTRENT', 0, -740, 320, T.yellow, T.blue, t, 21.5); notes(t, 6); at(0, -470, () => { pop.shape(rectPts(-170, -68, 340, 136), T.white, 12, { closed: true }); if (Math.sin(t * 14) > -.3) pop.shape(circ(30, -95, 0), T.red, 7, { closed: true }); pop.text('REC', 45, 12, { size: 100 }); }); for (let k = 0; k < 4; k++) magic(k, [-395, -135, 135, 395][k], 560, 600, { t, pose: 'mic', mouth: 'open', jump: leap(t + k * .15) * .5 }); }
// 5. l'Afrique
function continent(t) { ground(T.yellow, { r: .3 }, t); const j = Math.abs(Math.sin(t * 7)); afrique(0, -60, 1.08 + .05 * j, t); big('L’AFRIQUE', 0, -760, 330, T.red, T.white, t, 22.4); if (t > 23.2) slip('DEVIENT FOLLE !', 0, -545, 130, t, 23.25, { ink: T.red }); for (let k = 0; k < 5; k++) fan(-430 + k * 215, 590, [480, 540, 500, 540, 480][k], k, { t, pose: 'up', mouth: 'open', jump: leap(t + k * .3) }); confetti(t, 22.6, 36); }
// 6. 2002 : Bob Sinclar
function paris(t) { const G = t >= 27.95; ground(G ? T.red : T.blue, G ? { y: .45 } : { r: .4 }, t); if (!G) beams(t); if (t < 24.75) big('2002', 0, -720, 430, T.yellow, T.red, t, 24.07); else if (t < 26.4) big('BOB SINCLAR', 0, -740, 330, T.yellow, T.red, t, 24.8); else if (!G) big('N° 4 EN FRANCE', 0, -740, 330, T.yellow, T.red, t, 26.47); else big('SINGLE D’OR', 0, -740, 340, T.yellow, T.blue, t, 27.99);
  if (t > 25.8 && t < 26.4) slip('LE REMIX', 0, -500, 150, t, 25.83); if (G) disc(310 * back(seg(t, 27.95, 28.25)) + .1, t, { kind: 'or', label: T.red, hole: T.white, drop: T.blue }); const e = eo(seg(t, 24.3, 24.75)); if (!G) { if (t > 26.4) { flagV(-320, -420, 300, FR, { rot: -.05 }); at(300, -400, () => pop.text('4', 0, 0, { size: 300, fill: T.yellow, outline: 18 }), .06 * Math.sin(t * 6)); } sinclar(0, 420 + 900 * (1 - e), 800, { t, pose: t > 25.6 ? 'up' : 'wave', mouth: 'smile', jump: t > 25.6 ? leap(t) * .5 : 0 }); platines(330, t); } else { sinclar(-330, 560, 560, { t, pose: 'up', mouth: 'smile', jump: leap(t) }); magic(0, 330, 560, 560, { t, pose: 'up', mouth: 'open', jump: leap(t + .3) }); confetti(t, 28); } }
// 7. 2021 : les DJ
function djs(t) { const Z = t >= 33.45; ground(Z ? T.green : T.yellow, Z ? { y: .5 } : { r: .3 }, t); if (t < 29.9) big('2021', 0, -720, 430, T.red, T.white, t, 29.05); else if (t < 32.1) big('FRANCIS MERCIER', 0, -740, 320, T.red, T.white, t, 30.0); else if (!Z) big('AFRO HOUSE', 0, -740, 340, T.red, T.white, t, 32.7); else if (t < 35.15) big('NITEFREAK', 0, -740, 350, T.yellow, T.red, t, 33.6); else big('REMIX DU REMIX', 0, -740, 320, T.yellow, T.red, t, 35.19);
  if (t > 31.1 && !Z) { flagH(-330, -430, 300, HT, { rot: -.05 }); slip('HAÏTI', -330, -240, 100, t, 31.51); } if (Z && t > 34.3) { flagH(345, -470, 270, ZW, { rot: .05 }); slip('ZIMBABWE', -60, -470, 110, t, 34.4); }
  const e = eo(seg(t, 29.5, 29.95)), f = eo(seg(t, 33.4, 33.75)); mercier((Z ? -230 : 0), 420 + 900 * (1 - e), Z ? 640 : 800, { t, pose: t > 32 ? 'up' : 'wave', mouth: 'smile', jump: leap(t) * .5 }); if (Z) nitefreak(230 + 700 * (1 - f), 420, 680, { t, pose: 'up', mouth: 'open', jump: leap(t + .3) * .5 }); platines(330, t, Z ? T.red : T.blue); }
// 8. le SNEP
function snep(t) { const P = t >= 40.3; ground(P ? T.blue : T.red, P ? { r: .4 } : { y: .45 }, t); if (!P) { big(t < 38.4 ? '2023' : t < 39.45 ? 'SINGLE D’OR' : 'ENCORE !', 0, -730, 380, T.yellow, T.blue, t, t < 38.4 ? 36.4 : t < 39.45 ? 38.47 : 39.48, { id: t < 38.4 ? 'x' : t < 39.45 ? 'y' : 'z' });
    if (t > 37.25) { const e = eo(seg(t, 37.25, 37.55)); at(0, -130 - 900 * (1 - e), () => { pop.fill(rectPts(-345, -290, 720, 620), T.blue); pop.shape(rectPts(-360, -305, 720, 620), T.white, 14, { closed: true }); pop.outline(rectPts(-335, -280, 670, 570), 5, { closed: true }); pop.text('SNEP', 0, -190, { size: 130 }); pop.text('« PREMIER GAOU »', 0, -88, { size: 70 }); if (t > 38.4) at(0, 105, () => disc(150, t, { kind: 'or', label: T.red, hole: T.white }), 0, 1 + 1.2 * (1 - eo(seg(t, 38.42, 38.62)))); }, -.03); }
    mercier(-340, 590, 520, { t, pose: t > 38.5 ? 'up' : 'idle', mouth: 'open', jump: t > 38.5 ? leap(t) : 0 }); nitefreak(340, 590, 520, { t, pose: t > 38.5 ? 'up' : 'idle', mouth: 'smile', jump: t > 38.5 ? leap(t + .3) : 0 }); magic(0, 0, 610, 470, { t, pose: t > 38.5 ? 'up' : 'idle', mouth: 'open', jump: t > 38.5 ? leap(t + .6) : 0 }); return; }
  const M = t >= 42.74; if (t < 41.45) big('2026', 0, -720, 430, T.yellow, T.red, t, 40.52); else if (!M) big('PLATINE', 0, -720, 400, T.white, T.red, t, 42.1); else { big(fmt(Math.round(30 * eo(seg(t, 42.74, 43.4))) * 1e6), 0, -740, 340, T.yellow, T.red, t, 42.76, { read: 0 }); if (t > 43.4) slip('ÉQUIVALENTS STREAMS', 0, -510, 110, t, 43.45); }
  if (t > 41.4) disc(330 * back(seg(t, 41.45, 41.8)) + .1, t, { kind: 'platine', label: T.blue, hole: T.yellow, drop: T.red }); [[mercier, -380, 520], [nitefreak, 380, 520]].forEach(([f, x, h], i) => f(x, 590, h, { t, pose: t > 41.4 ? 'up' : 'idle', mouth: 'open', jump: t > 41.4 ? leap(t + i * .3) : 0 })); magic(0, 0, 610, 480, { t, pose: 'up', mouth: 'open', jump: leap(t + .6) * .7 }); if (t > 42) confetti(t, 42.1); }
// 9. Tems
function sample(t) { ground(T.purple, { y: .4 }, t); beams(t); if (t < 47.1) big('TEMS', 0, -710, 430, T.yellow, T.red, t, 45.33); else big('SAMPLE', 0, -720, 400, T.yellow, T.red, t, 47.16); if (t > 46.2 && t < 47.1) { flagV(330, -380, 290, NG, { rot: .05 }); } if (t > 47.75) slip('« WICKEDEST »', 0, -470, 150, t, 47.8);
  tems(-190, 560, 800, { t, pose: 'mic', mouth: 'open', jump: leap(t) * .35 }); const e = back(seg(t, 46.9, 47.3)); if (t > 46.9) cassette(265, 110 + Math.sin(t * 6) * 10, 1.02 * e, t, .09); if (t > 47) for (let k = 0; k < 9; k++) { const q = Math.abs(Math.sin(t * 8 + k * .9)) * 130 + 24; pop.shape(rectPts(75 + k * 42, 430 - q / 2, 27, q), T.yellow, 7, { closed: true }); } }
// 10. bilan
function bilan(t) { const B2 = t >= 50.45; ground(B2 ? T.yellow : T.red, B2 ? { r: .3 } : { y: .45 }, t); if (!B2) { big(t < 49.5 ? '2 FOIS L’OR' : '1 FOIS LE PLATINE', 0, -740, 340, T.yellow, T.blue, t, t < 49.5 ? 48.6 : 49.56, { id: t < 49.5 ? 'o' : 'p' }); const d = (x, y, r, t0, k) => { if (t > t0) disc(r * back(seg(t, t0, t0 + .28)) + .1, t, { kind: k, label: k === 'or' ? T.red : T.blue, hole: T.white }); at(0, 0, () => {}); }; const D = (x, y, r, t0, k) => at(x, y, () => d(0, 0, r, t0, k)); D(-310, -110, 190, 48.6, 'or'); D(310, -110, 190, 48.84, 'or'); D(0, -330, 245, 49.56, 'platine'); for (let k = 0; k < 4; k++) magic(k, [-400, -140, 140, 400][k], 600, 400, { t, pose: 'up', mouth: 'open', jump: leap(t + k * .2) }); return; }
  big(t < 51.55 ? 'AU DÉPART…' : '1 500 FRANCS', 0, -740, 340, T.red, T.white, t, t < 51.55 ? 50.6 : 51.6, { id: t < 51.55 ? 'q' : 'r' }); coin(0, -260, 250 * back(seg(t, 50.5, 50.9)) + .1, t * .35, '1500'); if (t > 51.6) confetti(t, 51.6, 30); [[0, -340], [2, 340], [1, 0]].forEach(([k, x]) => coiffeuse(k, x, 590, 560, { t, pose: 'up', mouth: 'smile', jump: t > 51.5 ? leap(t + k * .3) : 0 })); }
// 11. question
function question(t) { const Q = [[-270, -300, T.yellow, 'L’ORIGINAL', (x, y) => magic(0, x, y, 300, { t, pose: 'up', mouth: 'open', jump: leap(t) * .3 })], [270, -300, T.red, 'SINCLAR', (x, y) => sinclar(x, y, 300, { t, pose: 'up', mouth: 'smile', jump: leap(t + .2) * .3 })], [-270, 200, T.blue, 'AFRO HOUSE', (x, y) => { mercier(x - 105, y, 285, { t, pose: 'up', mouth: 'smile', jump: leap(t + .4) * .3 }); nitefreak(x + 105, y, 285, { t, pose: 'up', mouth: 'open', jump: leap(t + .6) * .3 }); }], [270, 200, T.purple, 'TEMS', (x, y) => tems(x, y, 300, { t, pose: 'mic', mouth: 'open', jump: leap(t + .5) * .3 })]];
  pop.fill(PAGE, T.white); pop.over(PAGE, { y: .35 }); big('TA VERSION ?', 0, -760, 320, T.red, T.white, t, 53.0); Q.forEach(([x, y, c, s, f], i) => { const e = back(seg(t, 52.65 + i * .1, 52.95 + i * .1)), on = t > 53.6 && t < 54.9 && Math.floor((t - 53.6) * 6) % 4 === i; if (t < 52.65 + i * .1) return; at(x, y, () => { pop.fill(rectPts(-228, -208, 480, 460), T.red); pop.shape(rectPts(-245, -225, 490, 460), c, on ? 24 : 12, { closed: true }); f(0, 130); pop.shape(rectPts(-245, 145, 490, 90), T.white, 10, { closed: true }); pop.text(s, 0, 197, { size: 64 }); }, 0, e * (on ? 1.05 : 1)); });
  if (t > 54.96) slip(t < 56.1 ? 'DIS-MOI EN COMMENTAIRE' : 'ABONNE-TOI', 0, 535, 92, t, t < 56.1 ? 54.98 : 56.16, { ink: t < 56.1 ? null : T.red }); }
// 12. signature
function fin(t) { ground(T.red, { y: .42 }, t); const s = 57.3, z = Math.exp(lerp(Math.log(2.1), 0, eo(seg(t, s, s + .9)))); at(0, -170, () => disc(440, t, { txt: ['BIG', 'VASS'], hole: T.red, spin: 1.6 }), 0, z); const e = 700 * (1 - eo(seg(t, 57.5, 57.9))); vass(-385 - e, 225, 380, { t, pose: 'wave' }); magic(0, 385 + e, 225, 380, { t, pose: 'up', mouth: 'smile' }); big('LE BIG VASS', 0, 330, 250, T.yellow, T.blue, t, 57.76); slip('POUR VOUS SERVIR', 0, 540, 100, t, 58.56, { drop: T.blue }); }
const SC = [[0, hook], [3.6, bande], [10.05, quete], [15.3, porte], [22.2, continent], [23.95, paris], [28.95, djs], [36.3, snep], [44.68, sample], [48.5, bilan], [52.6, question], [57.3, fin]];
const CUT = new Set([]);
window.SCENES = SC.map(s => s[0]);
function subtitle(t) {
  const c = TL.subs.filter(s => t >= s[0] - .04 && t < s[1] + .04).pop(); if (!c) return;
  let size = 60; const w0 = pop.measure(c[2], { size }); if (w0 > 920) size *= 920 / w0; const w = Math.min(w0, 920) + 60, y = 668;
  pop.fill(rectPts(-w / 2 + 9, y - 50 + 9, w, 100), T.red); pop.shape(rectPts(-w / 2, y - 50, w, 100), T.white, 6, { closed: true }); pop.text(c[2], 0, y + 3, { size });
}
// passages retirés (l'or de 2002 n'est pas confirmé) : le temps du film saute ces trois blocs
const CUTS = [[27.9, 28.95], [39.3, 40.28], [48.48, 50.47]];
window.render = t => {
  for (const [a, b] of CUTS) if (t >= a) t += b - a;
  let n = 0; while (n + 1 < SC.length && t >= SC[n + 1][0]) n++;
  pop.begin({ x: 0, y: 0, zoom: 1 });
  const u = seg(t, SC[n][0], SC[n][0] + .2);
  if (n && !CUT.has(n) && u < 1) { SC[n - 1][1](t); pop.reads = []; pop.save(); pop.translate((n % 2 ? 1 : -1) * (1 - eo(u)) * (W + 40), 0); pop.clip(PAGE); SC[n][1](t); pop.restore(); pop.reads = []; }
  else SC[n][1](t);
  if (t < 57.3) subtitle(t);
  const q = 1 - eo(seg(t, 0, .3)); pop.present({ cell: 13, offMax: t < .3 ? 26 : 4, ...(q > 0 ? { off: [[-22 * q, 8 * q], [1.2 + 20 * q, -.8], [-1, 1 - 18 * q]] } : {}) });
};
window.TEXTS = () => pop.reads.slice();
window.READY = true;
