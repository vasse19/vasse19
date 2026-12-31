import { createPop, T, ellipsePts, rectPts } from './engine/pop.js';
import { seg, eo, ei, ss, hash, lerp, TAU } from '/core/lib.js';
await document.fonts.load('100px Anton');
import { createPersos } from './perso.js';
const TL = await (await fetch('timeline.json')).json();
const W = 1080, H = 1920, HW = W / 2, HH = H / 2;
const pop = createPop(document.getElementById('c'), { W, H }); pop.lineK = 1;
window.DUR = TL.dur; const { burna, diva, fan, vass } = createPersos(pop);
const hop = (t, a, b, h) => { const u = seg(t, a, b); return 4 * h * u * (1 - u); };
const FILM = await Promise.all([...Array(93)].map(async (_, i) => { const m = new Image(); m.src = `clip/${String(i + 1).padStart(3, '0')}.jpg`; await m.decode(); return m; }));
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
const shaki = (x, y, h, o) => diva(x, y, h, { hair: '#E2B04A', skin: '#E3AE85', top: T.red, bas: T.blue, ...o });
const tyla = (x, y, h, o) => diva(x, y, h, { hair: '#1E1512', skin: '#A56B43', top: T.white, bas: T.white, ...o });
// objets
function gramo(x, y, s, rot = 0) { at(x, y, () => {           // trophée gramophone, origine au pied, 300 de haut
  const b = (p, k, w = 10) => pop.shape(p, k, w, { closed: true });
  b(rectPts(-85, -62, 170, 62), '#3A2A22'); b(rectPts(-60, -96, 120, 36), T.yellow); b(rectPts(-13, -168, 26, 74), T.yellow); pop.spot(rectPts(-85, -62, 170, 62), '#4B352B'); pop.outline(rectPts(-85, -62, 170, 62), 10, { closed: true }); pop.fill(rectPts(-40, -42, 80, 22), T.yellow);
  b([[-14, -150], [18, -166], [62, -210], [92, -300], [-104, -262], [-44, -192]], T.yellow, 11); b(ellipsePts(-6, -281, 101, 30, 40).map(([a, c]) => [-6 + (a + 6) * Math.cos(-.19) - (c + 281) * Math.sin(-.19), -281 + (a + 6) * Math.sin(-.19) + (c + 281) * Math.cos(-.19)]), T.orange, 10);
  }, rot, s); }
function ball(x, y, R, t) { at(x, y, () => { pop.fill(circ(R, 9, 11), T.blue); pop.shape(circ(R), T.white, 11, { closed: true }); pop.save(); pop.clip(circ(R - 5)); pop.rotate(t * 2.5); const pent = (px, py, r) => pop.black(ellipsePts(px, py, r, r, 5)); pent(0, 0, R * .34); for (let k = 0; k < 5; k++) { const a = k * TAU / 5; pent(Math.cos(a) * R * .92, Math.sin(a) * R * .92, R * .34); pop.line([[Math.cos(a) * R * .34, Math.sin(a) * R * .34], [Math.cos(a) * R * .6, Math.sin(a) * R * .6]], 7, { taper: 0 }); } pop.restore(); }); }
function flagV(x, y, w, cols, o = {}) { const h = w * .64; at(x, y, () => { pop.fill(rectPts(-w / 2 + 12, -h / 2 + 12, w, h), T.blue); pop.fill(rectPts(-w / 2, -h / 2, w, h), T.white); cols.forEach((k, i) => { const r = o.hz ? rectPts(-w / 2, -h / 2 + h * o.hz[i], w, h * (o.hz[i + 1] - o.hz[i])) : rectPts(-w / 2 + i * w / 3, -h / 2, w / 3, h); if (k) pop.spot(r, k); }); if (o.sun) pop.shape(circ(h * .13), T.yellow, 5, { closed: true }); pop.outline(rectPts(-w / 2, -h / 2, w, h), 10, { closed: true }); }, o.rot || 0); }
const FR = ['#1E4FA0', null, '#E4232B'], MX = ['#0F7A4C', null, '#D0222F'], ES = ['#C8202B', '#F3BE1E', '#C8202B'], AR = ['#74B4E4', null, '#74B4E4'];
function env(x, y, s, rot = 0) { at(x, y, () => { pop.fill(rectPts(-90, -52, 200, 130), T.blue); pop.shape(rectPts(-100, -65, 200, 130), T.white, 10, { closed: true }); pop.line([[-98, -62], [0, 18], [98, -62]], 8, { taper: 0 }); pop.shape(circ(20, 0, 16), T.red, 6, { closed: true }); }, rot, s); }
const DOTS = (() => { const o = []; for (let r = 0; r < 8; r++) { const a = 330 + r * 24, b = 215 + r * 22, n = 44 + r * 4; for (let k = 0; k < n; k++) { const q = (k + (r % 2) / 2) / n * TAU; o.push([Math.cos(q) * a, Math.sin(q) * b]); } } return o; })();
function bowl(x, y, s, t, field = T.green) { at(x, y, () => { pop.fill(ellipsePts(12, 16, 530, 400, 80), T.red); pop.shape(ellipsePts(0, 0, 530, 400, 80), T.white, 15, { closed: true }); DOTS.forEach(([a, b], i) => { const p = circ(9, a, b - Math.max(0, Math.sin(t * 9 + i * 2.4)) * 6, 9); i % 3 ? pop.fill(p, i % 3 === 1 ? T.blue : T.red) : pop.black(p); }); pop.shape(ellipsePts(0, 0, 300, 188, 60), field, 10, { closed: true }); pop.line([[0, -186], [0, 186]], 6, { taper: 0 }); pop.outline(ellipsePts(0, 0, 70, 48, 40), 6, { closed: true }); }, 0, s); }
function globe(x, y, R, t) { at(x, y, () => { pop.fill(circ(R, 16, 18), T.red); pop.shape(circ(R), T.sky, 14, { closed: true }); pop.save(); pop.clip(circ(R - 6)); const L = [[[-.12, -.62], [.2, -.6], [.34, -.32], [.52, -.2], [.34, .1], [.28, .42], [.1, .68], [-.04, .4], [-.02, .05], [-.34, -.02], [-.42, -.3], [-.3, -.5]], [[-1.5, -.5], [-1.1, -.7], [-.9, -.3], [-1.02, 0], [-.8, .3], [-1.05, .75], [-1.25, .2], [-1.4, -.1]], [[.7, -.7], [1.3, -.8], [1.6, -.4], [1.2, 0], [.95, -.1], [.75, -.4]]]; const dx = Math.sin(t * 2.2) * .22; for (const l of L) { const p = l.map(([a, b]) => [(a + dx) * R, b * R]); pop.fill(p, T.green); pop.outline(p, 8, { closed: true }); } pop.restore(); pop.outline(circ(R), 14, { closed: true }); }); }
function confetti(t, t0, n = 46) { if (t < t0) return; const d = t - t0; for (let k = 0; k < n; k++) { const x = (hash(k * 3) - .5) * W + Math.sin(d * 3 + k) * 30, y = -HH - 80 + ((hash(k * 7) * 1700 + d * (520 + hash(k) * 300)) % 1500); if (d < 1.2 && y > d * 1500 - HH) continue; at(x, y, () => pop.fill(rectPts(-13, -8, 26, 16), [T.yellow, T.white, T.red, T.blue][k % 4]), d * 5 + k); } }
function scene(y, k = T.red) { pop.shape(rectPts(-HW - 20, y, W + 40, 1200), k, 14, { closed: true }); for (let i = 0; i < 9; i++) pop.over(rectPts(-HW + i * 130, y + 8, 65, 1200), k === T.red ? { b: .5 } : { r: .4 }); }
function beams(t, k = { y: .35 }) { for (const s of [-1, 1]) for (let i = 0; i < 3; i++) at(s * (170 + i * 150), -HH, () => pop.over([[-20, 0], [20, 0], [160, 1500], [-160, 1500]], k), s * (.1 + i * .07) + Math.sin(t * 1.6 + i + s) * .13); }

// 1. accroche : le trophée s'échappe, le stade, la planète
function hook(t) {
  if (t < 1.58) { ground(T.blue, { r: .4 }, t); big('IL PERD', 0, -720, 400, T.yellow, T.red, t + 1, 0); const u = ei(seg(t, .25, 1.5)); gramo(210 + 620 * u, 250 - 380 * u, 1.5, .5 * u + .1 * Math.sin(t * 20)); burna(-190, 540, 850, { t, pose: t < .5 ? 'trophy' : 'shout', mouth: 'open' }); }
  else if (t < 3.34) { ground(T.red, { y: .45 }, t); bowl(0, 50, 1 + .5 * (1 - eo(seg(t, 1.58, 1.95))), t); burna(0, 200, 520, { t, pose: 'up', mouth: 'smile', jump: leap(t) }); big('STADE DE FRANCE', 0, -700, 260, T.yellow, T.blue, t, 1.75); flagV(330, 520, 230, FR, { rot: .08 }); }
  else { ground(T.yellow, { r: .28 }, t); const j = Math.abs(Math.sin(t * 7.3)) * 34; globe(0, 330 - j, 400, t); burna(0, -40 - j, 560, { t, pose: Math.sin(t * 7.3) > 0 ? 'up' : 'shout', mouth: 'smile', jump: j }); [[-400, 1, 330], [400, 3, 330]].forEach(([x, k, h]) => fan(x, 560, h, k, { t, pose: 'up', mouth: 'open', jump: leap(t + k) })); if (t > 4.24) big('LA PLANÈTE DANSE', 0, -780, 260, T.red, T.white, t, 4.26); }
}
// 2. février : la défaite
function fevrier(t) {
  const L = t >= 9.64; ground(L ? T.red : T.blue, L ? { y: .45 } : { r: .4 }, t); if (!L) beams(t);
  const m = t < 7.95 ? ['1ER FÉVRIER', 6.08] : t < 9.6 ? ['NOMMÉ', 8.8] : t < 10.25 ? ['PERDU', 9.68] : ['TYLA', 10.32];
  big(m[0], 0, -730, 330, T.yellow, L ? T.blue : T.red, t, m[1], { id: m[0] });
  scene(470, L ? T.blue : T.red);
  if (t < 7.95) { if (t > 7.1) { const e = eo(seg(t, 7.1, 7.4)); gramo(0, 470, 2.3 * (.3 + .7 * e)); slip('LES GRAMMY', 0, -430, 150, t, 7.28); } return; }
  const go = ss(seg(t, 9.64, 10.3)); gramo(lerp(210, 240, go), lerp(470, 215, go) - (L ? 0 : 0), L ? lerp(1.4, 1.05, go) : 1.4, L ? Math.sin(go * Math.PI) * .5 : 0);
  if (t > 9.95) { const e = eo(seg(t, 9.95, 10.3)); tyla(250 + 700 * (1 - e), 540, 700, { t, pose: 'up', mouth: 'smile', jump: t > 10.4 ? leap(t) * .5 : 0 }); }
  if (t < 9.6 && t > 8.3) env(180, -180 + Math.sin(t * 6) * 10, 1.5, .1);
  burna(-240, 540, 720, { t, pose: L ? 'sad' : 'idle', mouth: L ? 'sad' : 'smile' });
}
// 3. mai : Dai Dai
function mai(t) {
  ground(T.yellow, { r: .3 }, t); big(t < 14.05 ? '15 MAI' : 'COUPE DU MONDE', 0, -740, t < 14.05 ? 380 : 300, T.red, T.white, t, t < 14.05 ? 11.48 : 14.35);
  const e = eo(seg(t, 12.15, 12.5)); if (t < 14.05) at(0, -180, () => { pop.scale(.4 + .6 * e); disc(330, t, { kind: 'vinyl', label: T.yellow, hole: T.red }); });
  else { const b = Math.abs(Math.sin((t - 14.05) * 5)); ball(0, 60 - 330 * b, 190, t); }
  if (t > 12.55 && t < 14.05) slip('« DAI DAI »', 0, -320, 170, t, 12.6, { drop: T.red, ink: T.red });
  burna(-290, 560, 640, { t, pose: t > 12.6 ? 'mic' : 'idle', mouth: t > 12.6 ? 'open' : 'smile', jump: t > 14 ? leap(t) * .6 : 0 });
  if (t > 13.1) shaki(290 + 600 * (1 - eo(seg(t, 13.1, 13.4))), 560, 620, { t, pose: 'up', mouth: 'open', jump: t > 14 ? leap(t + .3) * .6 : 0 });
  if (t > 13.3 && t < 14.05) slip('SHAKIRA', 290, -120, 110, t, 13.31, { drop: T.blue });
}
// 4. juin : l'ouverture à Mexico
function juin(t) {
  if (t < 18.35) { ground(T.red, { y: .45 }, t); big(t < 17.15 ? '11 JUIN' : 'STADE AZTECA', 0, -730, t < 17.15 ? 380 : 300, T.yellow, T.blue, t, t < 17.15 ? 15.79 : 17.23); bowl(0, 60, lerp(1.25, .98, eo(seg(t, 15.8, 16.5))) + .25 * ei(seg(t, 17.9, 18.35)), t); if (t > 16.6) { slip('MEXICO', -170, -430, 140, t, 16.67); flagV(300, -430, 230, MX, { rot: .06 }); } return; }
  ground(T.blue, { r: .4 }, t); beams(t); big('OUVERTURE', 0, -740, 330, T.yellow, T.red, t, 18.99); if (t < 19) slip('CÉRÉMONIE', 0, -500, 150, t, 18.44); scene(430);
  shaki(330, 440, 560, { t, pose: 'up', mouth: 'open', jump: leap(t + .3) * .5 }); const e = eo(seg(t, 19.6, 19.95)); burna(-150, 440 + 900 * (1 - e), 760, { t, pose: 'mic', mouth: 'open', jump: leap(t) * .5 });
  for (let k = 0; k < 5; k++) fan(-430 + k * 215, 1130, 380, k, { t, pose: 'up', mouth: 'open', jump: Math.abs(Math.sin(t * 8 + k)) * 40 }); confetti(t, 19.7);
}
// 5. juillet : la finale
function juillet(t) {
  if (t < 24.05) { ground(T.yellow, { r: .28 }, t); big(t < 21.85 ? '19 JUILLET' : 'LA FINALE', 0, -730, 340, T.red, T.white, t, t < 21.85 ? 20.77 : 21.9);
    ball(0, 330 - 420 * Math.abs(Math.sin(t * 4)), 170, t);
    if (t > 22.55) { const e = 700 * (1 - eo(seg(t, 22.55, 22.85))), f = 700 * (1 - eo(seg(t, 23.1, 23.4))); flagV(-265 - e, -260, 430, ES, { hz: [0, .25, .75, 1], rot: -.05 }); flagV(265 + f, -260, 430, AR, { hz: [0, .333, .667, 1], sun: true, rot: .05 }); slip('ESPAGNE', -265 - e, -30, 110, t, 22.65); slip('ARGENTINE', 265 + f, -30, 110, t, 23.15, { drop: T.blue }); } return; }
  const R = t >= 28.13; pop.fill(PAGE, R ? T.red : T.blue); if (R) for (let k = 0; k < 14; k++) { const a = k * TAU / 14 + t * .2; pop.over([[0, 100], [Math.cos(a) * 1500, 100 + Math.sin(a) * 1500], [Math.cos(a + .22) * 1500, 100 + Math.sin(a + .22) * 1500]], { y: .6 }); } else { pop.over(PAGE, { r: .6 }); }
  if (t < 26.9) { beams(t); big('1RE FOIS', 0, -720, 360, T.yellow, T.red, t, 24.4); if (t > 25) slip("DE L'HISTOIRE", 0, -470, 140, t, 25.01); if (t > 25.9) { big('UN SHOW', 0, -170, 300, T.white, T.red, t, 25.97); slip('À LA MI-TEMPS', 0, 60, 150, t, 26.4, { drop: T.red }); } scene(430); return; }
  if (!R) pop.over([[-60, -HH], [60, -HH], [420, 520], [-420, 520]], { y: .9 });
  scene(500, R ? T.blue : T.red);
  if (!R) { burna(0, 560, 900, { t, pose: 'idle' }); at(0, 0, () => { const e = ellipsePts(0, 0, 1, 1, 8); }); shade(t); big('QUI EST LÀ ?', 0, -740, 320, T.yellow, T.red, t, 27.1); }
  else { burna(0, 560, 1000, { t, pose: 'up', mouth: 'open', jump: leap(t) }); big('BURNA BOY', 0, -740, 370, T.yellow, T.blue, t, 28.13); confetti(t, 28.13); }
}
function shade() { const p = (x, w) => pop.black(rectPts(x - w / 2, -400, w, 900)); pop.shape([[-300, -330], [300, -330], [300, 500], [-300, 500]], T.red, 14, { closed: true }); for (let k = 0; k < 8; k++) pop.over(rectPts(-296 + k * 75, -324, 36, 820), { b: .6 }); pop.text('?', 0, 100, { size: 560, fill: T.yellow, outline: 26 }); }
// 6. numéro un mondial
function numero1(t) {
  ground(T.yellow, { r: .3 }, t); globe(0, -90, 340, t); big('N° 1 MONDIAL', 0, -740, 330, T.red, T.white, t, 30.05); if (t > 31) slip('BILLBOARD', 0, -500, 150, t, 31.09, { ink: T.red });
  const e = eo(seg(t, 29.2, 29.6)); at(0, 700 * (1 - e), () => { pop.shape(rectPts(-190, 330, 380, 900), T.red, 14, { closed: true }); pop.shape(rectPts(-520, 460, 330, 800), T.blue, 12, { closed: true }); pop.shape(rectPts(190, 500, 330, 800), T.blue, 12, { closed: true }); pop.text('1', 0, 465, { size: 240, fill: T.yellow, outline: 14 }); burna(0, 330, 620, { t, pose: 'up', mouth: 'smile', jump: t > 30.4 ? leap(t) : 0 }); shaki(355, 500, 430, { t, pose: 'up', mouth: 'open', jump: leap(t + .2) * .5 }); fan(-355, 460, 400, 3, { t, pose: 'up', mouth: 'open', jump: leap(t + .5) * .5 }); });
}
// 7. octobre : le Stade de France, vraies images
function octobre(t) {
  if (t < 33.86) { ground(T.blue, { r: .4 }, t); big(t < 32.9 ? '25 OCTOBRE' : 'STADE DE FRANCE', 0, -730, 340, T.yellow, T.red, t, t < 32.9 ? 31.93 : 32.96); bowl(0, 60, lerp(1.2, 1, eo(seg(t, 31.9, 32.5))), t); if (t > 32.9) flagV(0, 60, 330, FR, { rot: -.05 }); return; }
  pop.fill(PAGE, T.red); for (let k = 0; k < 14; k++) { const a = k * TAU / 14; pop.over([[0, -150], [Math.cos(a) * 1500, -150 + Math.sin(a) * 1500], [Math.cos(a + .22) * 1500, -150 + Math.sin(a + .22) * 1500]], { y: .5 }); }
  const L = t >= 36.72, w = 720, h = 960; at(0, -95, () => { const r = rectPts(-w / 2, -h / 2, w, h); pop.fill(rectPts(-w / 2 + 2, -h / 2 + 4, w + 36, h + 36), T.blue); pop.shape(rectPts(-w / 2 - 22, -h / 2 - 22, w + 44, h + 44), T.white, 12, { closed: true }); pop.unblack(r); pop.S.drawImage(FILM[Math.max(0, Math.min(92, Math.floor((t - 33.86) * 24 + .001)))], -w / 2, -h / 2, w, h); pop.outline(r, 8, { closed: true }); }, -.02, 1 + .12 * (1 - eo(seg(t, 33.86, 34.1))));
  big(L ? 'ENCORE LUI !' : 'NFL À PARIS', 0, -780, 270, T.yellow, T.blue, t, L ? 36.74 : 34.3); if (t > 35.6 && !L) slip('SHOW DE LA MI-TEMPS', 0, 470, 110, t, 35.7, { drop: T.blue });
  if (L) burna(330 + 600 * (1 - eo(seg(t, 36.6, 36.95))), 590, 620, { t, pose: 'mic', mouth: 'open' });
  pop.text('IMAGES : NFL PARIS GAME', 0, 765, { size: 38, fill: T.white });
}
// 8. novembre : 14 nominations, une victoire
function novembre(t) {
  ground(T.yellow, { r: .28 }, t); const V1 = t >= 41.95;
  const m = t < 38.35 ? ['NOVEMBRE', 37.9] : t < 40.2 ? ['« DAI DAI »', 38.41] : V1 ? ['1 VICTOIRE', 42.0] : ['14 NOMINATIONS', 40.4]; big(m[0], 0, -740, 330, T.red, T.white, t, m[1], { id: m[0] });
  if (t < 40.2) { env(150, -180 + Math.sin(t * 5) * 12, 2.3 * (.3 + .7 * eo(seg(t, 38.3, 38.6))), .08); if (t > 39.5) slip('GRAMMY', 170, -450, 130, t, 39.6); burna(-250, 560, 720, { t, pose: t > 39.1 ? 'up' : 'idle', mouth: 'smile' }); return; }
  for (let k = 0; k < 14; k++) { const a = 40.25 + k * .055, e = seg(t, a, a + .16); if (e <= 0) continue; const x = -390 + (k % 5) * 195 + (k > 9 ? 97 : 0), y = -470 + Math.floor(k / 5) * 175; if (V1 && k === 7) { gramo(x, y + 90, .62 * (1 + .5 * (1 - eo(seg(t, 42, 42.2))))); continue; } env(x, y, .82 * (.4 + .6 * eo(e)), (hash(k) - .5) * .16); if (V1 && k < 13) at(x, y, () => { pop.line([[-60, -44], [60, 44]], 16, { taper: 0 }); pop.line([[60, -44], [-60, 44]], 16, { taper: 0 }); }); }
  burna(0, 580, 540, { t, pose: V1 ? 'shrug' : 'up', mouth: V1 ? 'flat' : 'smile' });
}
// 9. la question
function question(t) {
  pop.fill(PAGE, T.white); pop.fill([[-HW, -HH], [HW, -HH], [HW, -140], [-HW, 40]], T.red); pop.fill([[-HW, 40], [HW, -140], [HW, HH], [-HW, HH]], T.blue); for (let k = 0; k < 9; k++) pop.over([[-HW + k * 130, -HH], [-HW + k * 130 + 60, -HH], [-HW + k * 130 + 60, -HH + 330], [-HW + k * 130, -HH + 330]], { y: .4 }); pop.line([[-HW - 20, 43], [HW + 20, -143]], 18, { taper: 0 });
  big('7 FÉVRIER', 0, -740, 340, T.yellow, T.blue, t, 43.6); if (t > 44.8) big('LA DEUXIÈME ?', 0, -470, 270 * (1 + .02 * Math.sin(t * 7)), T.white, T.blue, t, 45.0);
  const j = Math.abs(Math.sin(t * 5)); gramo(250, 130 - 90 * j, 1.25, Math.sin(t * 5) * .1); burna(-170, 540, 720, { t, pose: 'trophy', mouth: 'open', jump: 70 * j });
  if (t > 45.8) slip(t < 47 ? 'DIS-MOI EN COMMENTAIRE' : 'ABONNE-TOI', 0, 520, 92, t, t < 47 ? 45.85 : 47.04, { ink: t < 47 ? null : T.red });
}
// 10. signature
function fin(t) {
  ground(T.red, { y: .42 }, t); const s = 48.15, z = Math.exp(lerp(Math.log(2.1), 0, eo(seg(t, s, s + .9)))); at(0, -170, () => disc(440, t, { txt: ['BIG', 'VASS'], hole: T.red, spin: 1.6 }), 0, z);
  const e = 700 * (1 - eo(seg(t, 48.35, 48.75))); vass(-385 - e, 225, 380, { t, pose: 'wave' }); burna(385 + e, 225, 380, { t, pose: 'up', mouth: 'smile' });
  big('LE BIG VASS', 0, 330, 250, T.yellow, T.blue, t, 48.64); slip('POUR VOUS SERVIR', 0, 540, 100, t, 49.52, { drop: T.blue });
}
const SC = [[0, hook], [5.95, fevrier], [11.4, mai], [15.7, juin], [20.68, juillet], [29.08, numero1], [31.82, octobre], [37.62, novembre], [43.05, question], [48.15, fin]];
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
  if (t < 48.15) subtitle(t);
  const q = 1 - eo(seg(t, 0, .3)); pop.present({ cell: 13, offMax: t < .3 ? 26 : 4, ...(q > 0 ? { off: [[-22 * q, 8 * q], [1.2 + 20 * q, -.8], [-1, 1 - 18 * q]] } : {}) });
};
window.TEXTS = () => pop.reads.slice();
window.READY = true;
