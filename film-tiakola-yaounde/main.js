// Tiakola à Yaoundé : film sobre, tout en code. V(s) = seconde de la lecture d'origine → seconde du film.
const TL = await (await fetch('timeline.json')).json(), GEO = await (await fetch('afrique.json')).json();
await Promise.all([document.fonts.load('60px Anton'), document.fonts.load('italic 60px Serif4')]);
const logo = new Image(); logo.src = 'logo.png'; await logo.decode();
const IM = {}; for (const n of ['communique', 'tiakola', 'affiche']) { IM[n] = new Image(); IM[n].src = n + '.jpg'; await IM[n].decode(); }
const CL = { scene: 111, abidjan: 89, public: 108 }; for (const k in CL) CL[k] = await Promise.all([...Array(CL[k])].map(async (_, i) => { const m = new Image(); m.src = `clips/${k}_${String(i + 1).padStart(3, '0')}.jpg`; await m.decode(); return m; }));
const W = 1920, H = 1080, TAU = Math.PI * 2, c = document.getElementById('c').getContext('2d');
const V = s => { const m = TL.map; let k = 1; while (k < m.length - 1 && s > m[k][0]) k++; const [a, b] = [m[k - 1], m[k]]; return a[1] + (s - a[0]) * (b[1] - a[1]) / (b[0] - a[0]); };
const cl = x => Math.max(0, Math.min(1, x)), ss = x => (x = cl(x), x * x * (3 - 2 * x)), sg = (t, a, b) => ss((t - a) / (b - a)), lerp = (a, b, u) => a + (b - a) * u, hs = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
const INK = '#EFE8DA', DIM = '#A79F92', OR = '#F0BE6A', BG = '#0C0D12', LINE = '#4A4B55';
let reads = [];
// apparition douce : a = début, b = fin (secondes du film)
const vis = (t, a, b = 1e9, d = .7) => sg(t, a, a + d) * (1 - sg(t, b - .5, b));
function txt(s, x, y, size, o = {}) {
  const al = o.a ?? 1; if (al <= 0) return; c.save(); c.globalAlpha *= al; c.font = o.serif ? `italic ${size}px Serif4` : `${size}px Anton`; c.letterSpacing = (o.ls ?? (o.serif ? 0 : size * .02)) + 'px';
  let w = c.measureText(s).width; const mx = o.max || 1700; if (w > mx) { size *= mx / w; c.font = o.serif ? `italic ${size}px Serif4` : `${size}px Anton`; w = mx; }
  c.textAlign = o.al || 'center'; c.textBaseline = 'middle'; c.fillStyle = o.col || INK; c.fillText(s, x, y + (1 - al) * 14); c.restore();
  if (al > .9) { const x0 = o.al === 'left' ? x : o.al === 'right' ? x - w : x - w / 2; reads.push({ id: s, text: s, x0, x1: x0 + w, y0: y - size / 2, y1: y + size / 2 }); }
}
const bar = (x, y, w, a, col = OR) => { c.save(); c.globalAlpha *= a; c.fillStyle = col; c.fillRect(x - w * a / 2, y, w * a, 4); c.restore(); };
function glow(x, y, r, a, col = '240,176,84') { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(${col},${a})`); g.addColorStop(1, `rgba(${col},0)`); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); }
function base(t) {
  c.fillStyle = BG; c.fillRect(0, 0, W, H); glow(W / 2 + Math.sin(t * .1) * 200, H * 1.05, 1100, .09);
  for (let k = 0; k < 26; k++) { const u = (hs(k) + t * (.012 + .01 * hs(k + 50))) % 1, x = hs(k + 9) * W + Math.sin(t * .4 + k) * 30; c.fillStyle = `rgba(240,190,110,${.22 * Math.sin(u * Math.PI)})`; c.beginPath(); c.arc(x, H * (1.02 - u), 1.6 + 1.8 * hs(k + 3), 0, TAU); c.fill(); }
}
// une bougie : mèche, flamme qui respire
function candle(x, y, s, on, t, k) {
  if (on <= 0) return; const fl = 1 + .07 * Math.sin(t * 7 + k * 2.3) + .04 * Math.sin(t * 13 + k); glow(x, y - 34 * s, 130 * s, .3 * on * fl);
  c.save(); c.translate(x, y); c.scale(s, s); c.globalAlpha *= on; const g = c.createLinearGradient(0, 0, 0, 78); g.addColorStop(0, '#E9D9BC'); g.addColorStop(1, 'rgba(120,96,70,.15)'); c.fillStyle = g; c.fillRect(-11, 0, 22, 78);
  c.strokeStyle = '#2a1d12'; c.lineWidth = 3; c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -9); c.stroke();
  c.translate(Math.sin(t * 3 + k) * 1.5, -8); c.scale(on, on * fl); c.fillStyle = '#F6A93C'; c.beginPath(); c.moveTo(0, -46); c.bezierCurveTo(16, -22, 13, 0, 0, 0); c.bezierCurveTo(-13, 0, -16, -22, 0, -46); c.fill(); c.fillStyle = '#FFF0C4'; c.beginPath(); c.moveTo(0, -27); c.bezierCurveTo(8, -13, 7, -2, 0, -2); c.bezierCurveTo(-7, -2, -8, -13, 0, -27); c.fill(); c.restore();
}
const CAND = [...Array(21)].map((_, i) => { const r = i < 7 ? 0 : i < 14 ? 1 : 2, k = i % 7; return [W / 2 + (k - 3) * 190 + (r === 1 ? 0 : 0) + (hs(i) - .5) * 40, 330 + r * 165 + (hs(i + 30) - .5) * 26, .85 + r * .12]; });
const row = (t, y, on) => { for (let k = 0; k < 21; k++) candle(W / 2 + (k - 10) * 84, y + Math.sin(k * 1.7) * 8, .62, on(k), t, k); };

// ---------- carte ----------
const YAO = [11.52, 3.87], ABI = [-4.03, 5.34];
let cam = { x: 5, y: 8, z: 22 };
const pr = ([x, y]) => [W / 2 + (x - cam.x) * cam.z, H / 2 - (y - cam.y) * cam.z];
function map(hi, a) {
  c.save(); c.globalAlpha *= a; c.lineJoin = 'round';
  for (const g of GEO) { const h = hi[g.n] || 0; c.beginPath(); for (const r of g.r) { r.forEach((p, i) => { const [x, y] = pr(p); i ? c.lineTo(x, y) : c.moveTo(x, y); }); c.closePath(); } c.fillStyle = '#1B1D25'; c.fill(); if (h > 0) { c.fillStyle = `rgba(240,190,106,${.24 * h})`; c.fill(); } c.strokeStyle = h > .3 ? OR : LINE; c.lineWidth = h > .3 ? 3 : 1.5; c.stroke(); }
  c.restore();
}
function pin(p, name, t, a, side = 1) { if (a <= 0) return; const [x, y] = pr(p); c.save(); c.globalAlpha *= a; const u = (t * .45) % 1; c.strokeStyle = `rgba(240,190,106,${.7 * (1 - u)})`; c.lineWidth = 3; c.beginPath(); c.arc(x, y, 12 + u * 46, 0, TAU); c.stroke(); c.fillStyle = OR; c.beginPath(); c.arc(x, y, 11, 0, TAU); c.fill(); c.restore(); txt(name, x + side * 32, y, 54, { al: side > 0 ? 'left' : 'right', a }); }
const shade = (x0, x1, a) => { const g = c.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, `rgba(12,13,18,${a})`); g.addColorStop(1, 'rgba(12,13,18,0)'); c.fillStyle = g; c.fillRect(Math.min(x0, x1), 0, Math.abs(x1 - x0), H); };

// image fournie : cadre fin, zoom très lent (u de 0 à 1)
function photo(im, x, y, w, h, a, u = 0) { if (a <= 0) return; c.save(); c.globalAlpha *= a; c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); const k = Math.max(w / im.width, h / im.height) * (1 + .05 * u), iw = im.width * k, ih = im.height * k; c.imageSmoothingQuality = 'high'; c.drawImage(im, x + (w - iw) / 2, y + (h - ih) / 2, iw, ih); c.restore(); c.strokeStyle = OR; c.lineWidth = 3; c.strokeRect(x, y, w, h); c.restore(); }
// extrait vidéo sans son : démarre à t0, crédit sous l'image
function clip(k, x, y, w, t, t0, a, credit) { if (a <= 0) return; const f = CL[k]; photo(f[Math.max(0, Math.min(f.length - 1, Math.floor((t - t0) * 24 + 1e-3)))], x, y, w, w, a); txt('Vidéo : TikTok ' + credit, x, y + w + 34, 34, { serif: 1, al: 'left', a, col: DIM }); }
const dim = a => { if (a > 0) { c.fillStyle = `rgba(12,13,18,${.95 * a})`; c.fillRect(0, 0, W, H); } };
// ---------- scènes ----------
function ouverture(t) {
  const l = vis(t, .3, V(0) + .1, .5); if (l > 0) { glow(W / 2, H / 2, 420, .16 * l); c.save(); c.globalAlpha = l; c.drawImage(logo, W / 2 - 190, H / 2 - 190, 380, 380); c.restore(); }
  const e = V(4.1); txt('26 DÉCEMBRE 2026', W / 2, 470, 170, { a: vis(t, V(.1), e) }); bar(W / 2, 590, 320, vis(t, V(1.3), e)); txt('YAOUNDÉ, CAMEROUN', W / 2, 670, 84, { a: vis(t, V(2.9), e), col: OR });
  const f = V(10.15); c.save(); c.globalAlpha = 1 - sg(t, f - .5, f + .1); CAND.forEach(([x, y, s], k) => candle(x, y, s, sg(t, V(4.3) + k * .125, V(4.3) + k * .125 + .5), t, k)); txt('21 PERSONNES NE SONT JAMAIS RENTRÉES', W / 2, 860, 84, { a: vis(t, V(5.4), 1e9) }); c.restore();
  const g = V(12.95); txt('PENSÉES AUX FAMILLES', W / 2, 460, 130, { a: vis(t, V(10.4), g) }); txt('ET AUX BLESSÉS', W / 2, 610, 130, { a: vis(t, V(11.9), g), col: OR });
  const h = V(17.05) + 1.2; [["CE QU'ON SAIT", 13.65], ["CE QU'ON NE SAIT PAS", 14.5], ['CE QUE ÇA DOIT CHANGER', 15.7]].forEach(([s, a], i) => { const v = vis(t, V(a), h); bar(420, 395 + i * 150, 60, v); txt(s, 500, 400 + i * 150, 104, { al: 'left', a: v }); });
}
function yaounde(t) {
  const b = V(29.25) + .4, z = sg(t, V(17.2), V(20.4)); cam = { x: lerp(8, 8.2, z), y: lerp(7, 4.9, z), z: lerp(24, 92, z) }; const m = vis(t, V(17.05) + .9, b, .9);
  if (m > 0) { map({ Cameroon: sg(t, V(18.6), V(20)) }, m); c.save(); c.globalAlpha = m; shade(0, 1000, .97); pin(YAO, 'YAOUNDÉ', t, sg(t, V(19), V(19.8)));
    const p = sg(t, V(26.5), V(27.4)), q = vis(t, V(20.8), V(23.2), .5); dim(Math.max(p, q)); clip('scene', 1060, 170, 730, t, V(20.8), q, '@manuel.le.metis'); photo(IM.tiakola, 1060, 170, 730, 730, p, (t - V(26.5)) / 5);
    txt('STADE MILITAIRE', 130, 330, 100, { al: 'left', a: vis(t, V(19.1)) }); txt('DE NGOA-EKELLÉ', 130, 445, 100, { al: 'left', a: vis(t, V(19.7)) });
    const y = 640, s1 = V(26.55); [['Les premières parties ont commencé.', 21.7, s1], ['Dehors, la foule se presse aux entrées.', 23.3, s1], ["C'est la bousculade.", 25.5, s1]].forEach(([s, a, e], i) => txt(s, 130, y + i * 82, 56, { serif: 1, al: 'left', a: vis(t, V(a), e), col: i === 2 ? OR : INK }));
    txt("Tiakola n'est pas encore monté sur scène.", 130, y + 40, 60, { serif: 1, al: 'left', a: vis(t, V(26.9)), max: 840 }); c.restore(); }
  const e = V(36.1) + 1.2; txt('BILAN PROVISOIRE', W / 2, 230, 70, { a: vis(t, V(29.5), e), col: OR }); txt('21', 640, 510, 330, { a: vis(t, V(31.9), e) }); txt('MORTS', 640, 740, 90, { a: vis(t, V(32.4), e), col: DIM }); txt('31', 1280, 510, 330, { a: vis(t, V(32.95), e) }); txt('BLESSÉS', 1280, 740, 90, { a: vis(t, V(33.5), e), col: DIM });
  txt('Source : services du Premier ministre du Cameroun', W / 2, 890, 44, { serif: 1, a: vis(t, V(30.2), e), col: DIM });
}
function abidjan(t) {
  const e = V(54.72) + 1.1, u = sg(t, V(49.1), V(50.4)); cam = { x: lerp(.7, 3.7, u), y: lerp(6.3, 3.0, u), z: lerp(92, 76, u) }; const m = vis(t, V(36.1) + 1, e, .9);
  map({ "Côte d'Ivoire": 1, Cameroon: u }, m); c.save(); c.globalAlpha = m; c.save(); c.globalAlpha *= 1 - u; c.save(); c.translate(W, 0); c.scale(-1, 1); shade(0, 1150, .97); c.restore(); c.restore();
  pin(ABI, 'ABIDJAN', t, sg(t, V(38.6), V(39.3))); pin(YAO, 'YAOUNDÉ', t, u, 1);
  const k = vis(t, V(41), V(41) + 3.7, .5); dim(k); clip('abidjan', 130, 230, 620, t, V(41), k, '@la.melofan');
  const q = V(49.3); txt('20 DÉCEMBRE', 1790, 300, 140, { al: 'right', a: vis(t, V(37), q) }); txt('6 JOURS PLUS TÔT', 1790, 180, 60, { al: 'right', a: vis(t, V(36.4), q), col: OR }); txt('PARC DES EXPOSITIONS', 1790, 420, 76, { al: 'right', a: vis(t, V(38), q), col: DIM });
  [['Concert arrêté après quelques morceaux.', 42], ['Mouvements de foule, malaises dans le public.', 43.6], ["L'organisateur local s'excuse", 45.8], ["et promet d'examiner les faits.", 47.4]].forEach(([s, a], i) => txt(s, 1790, 600 + i * 78, 54, { serif: 1, al: 'right', a: vis(t, V(a), q), max: 1000 }));
  if (u > 0) { c.fillStyle = `rgba(12,13,18,${.72 * u})`; c.fillRect(0, 700, W, 380); } txt('2 VILLES, 2 SOIRÉES', W / 2, 800, 130, { a: vis(t, V(50.3)) }); txt("Aucun lien établi entre les causes à ce jour", W / 2, 925, 60, { serif: 1, a: vis(t, V(52.2)), col: OR }); c.restore();
}
function questions(t) {
  const e1 = V(61.55) + .5, e2 = V(69.95) + .5, e3 = V(74.9) + .5, e4 = V(81.78) + 1.2;
  const head = (n, s, a, e) => { const v = vis(t, V(a), e); txt(n, 130, 200, 130, { al: 'left', a: v, col: OR }); txt(s, 240, 200, 130, { al: 'left', a: v }); };
  head('1', 'LA JAUGE', 55.4, e1); { const a = vis(t, V(57), e1); if (a > 0) { c.save(); c.globalAlpha = a; const n = 150 * sg(t, V(57.4), V(59.2)), inn = sg(t, V(59.7), V(60.8));
    for (let k = 0; k < 150; k++) { if (k > n) break; const x = 160 + (k % 25) * 40, y = 400 + Math.floor(k / 25) * 46 + 20, I = (k % 25) < 10 && Math.floor(k / 25) < 5; c.fillStyle = inn > 0 && I ? OR : `rgba(239,232,218,${1 - .45 * inn})`; c.beginPath(); c.arc(x, y, 12, 0, TAU); c.fill(); }
    if (inn > 0) { c.strokeStyle = OR; c.globalAlpha = a * inn; c.lineWidth = 5; c.strokeRect(134, 392, 410, 238); } c.restore(); }
    txt('≈ 15 000', 1790, 430, 170, { al: 'right', a: vis(t, V(57.8), e1) }); txt('PERSONNES ATTENDUES', 1790, 550, 60, { al: 'right', a: vis(t, V(58.5), e1), col: DIM }); txt('≈ 5 000', 1790, 710, 170, { al: 'right', a: vis(t, V(60.2), e1), col: OR }); txt('PLACES DANS LE STADE', 1790, 830, 60, { al: 'right', a: vis(t, V(61.1), e1), col: DIM }); txt('1 point = 100 personnes. Source : autorités camerounaises', 134, 780, 38, { serif: 1, al: 'left', a: vis(t, V(57.8), e1), col: DIM }); }
  head('2', 'LES BILLETS', 62.2, e2); [[130, 'LE GOUVERNEMENT', ["parle d'une possible", 'billetterie parallèle.'], 63.2, 64.2], [1010, 'LES ORGANISATEURS', ['assurent ne pas avoir vendu', 'plus de billets que de places.'], 66, 67.1]].forEach(([x, a, l, s, s2]) => { const v = vis(t, V(s), e2); if (v <= 0) return; c.save(); c.globalAlpha = v; c.fillStyle = '#181A21'; c.fillRect(x, 400, 780, 380); c.fillStyle = OR; c.fillRect(x, 400, 8, 380); c.restore(); txt(a, x + 60, 490, 72, { al: 'left', a: v }); l.forEach((q, i) => txt(q, x + 60, 610 + i * 76, 56, { serif: 1, al: 'left', a: vis(t, V(s2), e2), col: INK })); });
  head('3', 'LES PORTES', 70.6, e3); { const a = vis(t, V(71.2), e3); if (a > 0) { c.save(); c.globalAlpha = a; glow(1370, 560, 520, .1); c.strokeStyle = INK; c.lineWidth = 9; const k = 1 - sg(t, V(72.4), V(73.5)); for (const s of [-1, 1]) { const x = 1370 + s * (6 + k * 130); c.strokeRect(s > 0 ? x : x - 270, 330, 270, 480); for (let j = 1; j < 6; j++) { c.beginPath(); c.moveTo(x + s * j * 45, 330); c.lineTo(x + s * j * 45, 810); c.stroke(); } } c.restore(); } txt('Selon des rescapés,', 130, 500, 62, { serif: 1, al: 'left', a: vis(t, V(71.4), e3) }); txt('elles étaient fermées,', 130, 590, 62, { serif: 1, al: 'left', a: vis(t, V(72.5), e3), col: OR }); txt('avec la foule massée devant.', 130, 680, 62, { serif: 1, al: 'left', a: vis(t, V(73.4), e3) }); }
  const e = e4; txt("ORGANISATEURS INTERPELLÉS POUR LES BESOINS DE L'ENQUÊTE", W / 2, 330, 72, { a: vis(t, V(75.2), e), col: DIM }); txt('INTERPELLÉ NE VEUT PAS DIRE COUPABLE', W / 2, 520, 124, { a: vis(t, V(78.2), e) }); bar(W / 2, 640, 320, vis(t, V(80), e)); txt("On laisse l'enquête faire son travail.", W / 2, 740, 66, { serif: 1, a: vis(t, V(80.2), e), col: OR });
}
function message(t) {
  const e = V(90.25) + 1, m = vis(t, V(81.78) + 1, e), X = 1350, Y = 110, h = 860, q = h / IM.communique.height, w = IM.communique.width * q, r = IM.communique.width / 1290;
  photo(IM.communique, 130, Y, w, h, m);
  const hl = (x0, y0, x1, y1, a) => { if (a <= 0) return; c.save(); c.globalAlpha *= m; c.fillStyle = 'rgba(240,190,106,.38)'; const z = q * r; c.fillRect(130 + x0 * z, Y + y0 * z, (x1 - x0) * z * a, (y1 - y0) * z); c.restore(); };
  hl(915, 768, 1215, 822, sg(t, V(84.6), V(85.1))); hl(76, 830, 350, 886, sg(t, V(85.1), V(85.6))); hl(76, 1138, 1215, 1192, sg(t, V(87.3), V(89.3))); hl(76, 1200, 250, 1256, sg(t, V(89.3), V(89.7)));
  txt("LE COMMUNIQUÉ DE L'ÉQUIPE", X, 270, 72, { a: vis(t, V(82), e), col: OR, max: 900 }); txt('Source : M3lo World, Instagram', X, 350, 42, { serif: 1, a: vis(t, V(82.6), e), col: DIM });
  const g = V(87.2) + .3; txt('« profondément', X, 540, 96, { serif: 1, a: vis(t, V(84.6), g) }); txt('bouleversés »', X, 660, 96, { serif: 1, a: vis(t, V(85.1), g) });
  [['« Personne ne devrait', 87.3], ['perdre la vie en se rendant', 88.2], ['à un concert. »', 89.4]].forEach(([l, k], i) => txt(l, X, 520 + i * 115, 84, { serif: 1, a: vis(t, V(k), e), max: 960 }));
  const f = V(94.76) + 1.3; photo(IM.affiche, 130, Y, 651, h, vis(t, V(90.25) + 1, f));
  txt('TOURNÉE AFRICAINE', X, 430, 130, { a: vis(t, V(90.8), f), max: 960 }); txt('ANNULÉE', X, 580, 130, { a: vis(t, V(91.8), f), max: 960 }); txt('par respect pour les victimes', X, 730, 64, { serif: 1, a: vis(t, V(92.7), f), col: OR }); txt('et leurs proches', X, 810, 64, { serif: 1, a: vis(t, V(93.8), f), col: OR });
}
function person(x, y, s, col, arms = 0) { c.save(); c.translate(x, y); c.scale(s, s); c.fillStyle = col; c.beginPath(); c.arc(0, -78, 24, 0, TAU); c.fill(); c.beginPath(); c.roundRect(-34, -46, 68, 100, 26); c.fill(); if (arms > 0) { c.globalAlpha *= arms; c.strokeStyle = BG; c.lineWidth = 24; c.lineCap = 'round'; const p = () => { c.beginPath(); c.moveTo(-34, -22); c.lineTo(-22, 14); c.lineTo(14, -4); c.moveTo(34, -22); c.lineTo(22, 14); c.lineTo(-14, -4); c.stroke(); }; p(); c.strokeStyle = '#FFE2AE'; c.lineWidth = 14; p(); } c.restore(); }
function avis(t) {
  const a = V(100.1); clip('public', 130, 170, 730, t, V(96.9), vis(t, V(96.9), a, .5), '@tiakola_meloo'); [['STADES PLEINS', 97.7], ['RECORDS', 98.6], ['GUICHETS FERMÉS', 99.2]].forEach(([s, k], i) => txt(s, 1350, 390 + i * 160, 130, { a: vis(t, V(k), a) * (1 - 0), col: i === 1 ? OR : INK })); txt("LA MUSIQUE, TOUTE L'ANNÉE", W / 2, 540, 120, { a: vis(t, V(95.4), V(97)) });
  const b = V(103.88) + .5; txt("UN STADE PLEIN, CE N'EST UNE VICTOIRE", W / 2, 460, 120, { a: vis(t, V(100.5), b) }); txt('QUE SI TOUT LE MONDE RENTRE CHEZ SOI', W / 2, 620, 120, { a: vis(t, V(102.2), b), col: OR });
  const d = V(110.5) + .6; txt('LE PUBLIC AFRICAIN MÉRITE', W / 2, 230, 96, { a: vis(t, V(104.1), d), col: OR }); [['LES PLUS GRANDS ARTISTES', 105.3], ['DES PORTES OUVERTES', 107.2], ['DES SECOURS', 108.2], ['UNE JAUGE RESPECTÉE', 109.1]].forEach(([s, k], i) => txt(s, W / 2, 400 + i * 135, 104, { a: vis(t, V(k), d) }));
  const f = V(117.92) + .5, m = vis(t, V(110.7), f); if (m > 0) {
    c.save(); c.globalAlpha = m; const go = sg(t, V(114.1), V(115.6)); for (let r = 0; r < 4; r++) for (let k = 0; k < 6; k++) { if (r === 2 && k === 3) continue; person(200 + k * 104 + (r % 2) * 30, 420 + r * 142, .8, '#3A3C47'); }
    const x = lerp(512, 970, go), y = lerp(704, 640, go); if (go > .05) { c.strokeStyle = OR; c.setLineDash([16, 14]); c.lineWidth = 5; c.beginPath(); c.moveTo(560, 690); c.lineTo(x - 50, y); c.stroke(); c.setLineDash([]); } glow(x, y, 170, .2); person(x, y, 1, OR, sg(t, V(115.6), V(116.5))); c.restore();
    txt('DANS UNE FOULE QUI SERRE TROP', W / 2, 180, 92, { a: vis(t, V(111), f), col: OR }); [["N'ATTENDEZ PAS", 113.1], ['ÉCARTEZ-VOUS SUR LE CÔTÉ', 114.1], ['BRAS DEVANT LA POITRINE', 115.6], ['POUR RESPIRER', 117.1]].forEach(([s, k], i) => txt(s, 1150, 420 + i * 125, 76, { al: 'left', a: vis(t, V(k), f), max: 690 })); }
  const g = V(123.86) + .4; txt('VOUS POUVEZ EN PARLER EN COMMENTAIRE', W / 2, 480, 112, { a: vis(t, V(118.3), g) }); txt('Avec respect.', W / 2, 640, 90, { serif: 1, a: vis(t, V(123), g), col: OR });
  const z = V(123.86) + .5; if (t > z) { const o = 1 - sg(t, TL.dur - 1.3, TL.dur - .1); c.save(); c.globalAlpha = o; row(t, 850, k => sg(t, z + k * .06, z + k * .06 + .6)); const l = sg(t, z + .1, z + 1); c.save(); c.globalAlpha *= l; c.drawImage(logo, W / 2 - 150, 130, 300, 300); c.restore(); txt('PRENEZ SOIN DE VOUS', W / 2, 580, 150, { a: vis(t, V(125.2)) }); c.restore(); }
}
const SC = [[0, ouverture, ''], [V(17.05) + .7, yaounde, "CE QU'ON SAIT"], [V(36.1) + .8, abidjan, 'ABIDJAN'], [V(54.72) + .7, questions, 'LES QUESTIONS'], [V(81.78) + .8, message, 'LA RÉACTION'], [V(94.76) + .8, avis, 'MON AVIS']];
window.SCENES = SC.map(s => s[0]); window.DUR = TL.dur;
window.render = t => {
  reads = []; let n = 0; while (n + 1 < SC.length && t >= SC[n + 1][0]) n++;
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; base(t); if (n && t < SC[n][0] + .6) { c.save(); SC[n - 1][1](t); c.restore(); reads = []; } SC[n][1](t);
  const end = 1 - sg(t, V(123.86), V(123.86) + .5), k = sg(t, V(4.2), V(5)) * end; if (k > 0) { c.save(); c.globalAlpha = .85 * k; c.drawImage(logo, W - 150, 36, 110, 110); c.restore(); txt('Informations connues au 30 décembre 2026', W / 2, 1030, 34, { serif: 1, col: DIM, a: k }); }
  if (n && end > 0) txt(SC[n][2], 130, 70, 40, { al: 'left', col: DIM, a: sg(t, SC[n][0] + .3, SC[n][0] + 1) * end, ls: 4 });
  const v = c.createRadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1150); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,.45)'); c.fillStyle = v; c.fillRect(0, 0, W, H);
  const f = Math.max(1 - sg(t, 0, .3), sg(t, TL.dur - .9, TL.dur - .05)); if (f > 0) { c.fillStyle = `rgba(0,0,0,${f})`; c.fillRect(0, 0, W, H); }
};
window.TEXTS = () => reads.slice(); window.READY = true;
