// Briques du monde : matières, avatars articulés, stades, accessoires. Tout est dessiné en code.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
export { THREE };
const TAU = Math.PI * 2, mats = new Map(), geos = new Map();
export const hash = n => { const x = Math.sin(n * 127.1 + 11.7) * 43758.5453; return x - Math.floor(x); };
export const mat = (c, o = {}) => { const k = c + JSON.stringify(o); if (!mats.has(k)) mats.set(k, new THREE.MeshPhongMaterial({ color: c, shininess: 45, specular: 0x333333, ...o })); return mats.get(k); };
const rbox = (w, h, d, r) => { const k = [w, h, d, r].join(); if (!geos.has(k)) geos.set(k, r ? new RoundedBoxGeometry(w, h, d, 3, r) : new THREE.BoxGeometry(w, h, d)); return geos.get(k); };
export const mesh = (g, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; return o; };
export const box = (w, h, d, c, x, y, z, r = .08) => mesh(rbox(w, h, d, r), typeof c === 'object' ? c : mat(c), x, y, z);
export const cyl = (r0, r1, h, c, x, y, z, n = 32) => mesh(new THREE.CylinderGeometry(r0, r1, h, n), typeof c === 'object' ? c : mat(c), x, y, z);
export function tex(w, h, draw, o = {}) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (o.rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...o.rep); } return t; }
// sol à plots
export function studs(w, d, color, h = 1) {
  const t = tex(128, 128, g => { g.fillStyle = '#e8e8e8'; g.fillRect(0, 0, 128, 128); g.fillStyle = 'rgba(0,0,0,.25)'; g.beginPath(); g.arc(68, 70, 36, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(64, 64, 34, 0, TAU); g.fill(); g.strokeStyle = 'rgba(0,0,0,.12)'; g.lineWidth = 3; g.stroke(); }, { rep: [w, d] });
  const top = new THREE.MeshPhongMaterial({ color, map: t, shininess: 20 }), side = mat(color); const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [side, side, top, side, side, side]); m.position.y = -h / 2; m.receiveShadow = m.castShadow = true; return m;
}
const FACES = {};
function face(kind, eyes, skin) {
  const k = kind + eyes + skin; if (FACES[k]) return FACES[k];
  const t = tex(256, 256, g => {
    g.lineCap = 'round'; g.strokeStyle = g.fillStyle = '#17110f';
    if (eyes) for (const s of [-1, 1]) { g.beginPath(); g.ellipse(128 + s * 44, 104, 14, 22, 0, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(128 + s * 44 + 5, 96, 6, 0, TAU); g.fill(); g.fillStyle = '#17110f'; g.lineWidth = 9; g.beginPath(); if (kind === 'sad') { g.moveTo(128 + s * 66, 68); g.lineTo(128 + s * 28, 56); } else { g.moveTo(128 + s * 66, 60); g.quadraticCurveTo(128 + s * 44, 48, 128 + s * 26, 62); } g.stroke(); }
    const y = 176; g.lineWidth = 10;
    if (kind === 'smile') { g.beginPath(); g.moveTo(82, y - 12); g.quadraticCurveTo(128, y + 58, 174, y - 12); g.closePath(); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(90, y - 8); g.lineTo(166, y - 8); g.quadraticCurveTo(128, y + 14, 90, y - 8); g.fill(); }
    else if (kind === 'open') { g.beginPath(); g.ellipse(128, y + 6, 32, 30, 0, 0, TAU); g.fill(); g.fillStyle = '#e2475a'; g.beginPath(); g.ellipse(128, y + 20, 20, 13, 0, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.fillRect(106, y - 17, 44, 11); }
    else if (kind === 'sad') { g.beginPath(); g.moveTo(90, y + 22); g.quadraticCurveTo(128, y - 18, 166, y + 22); g.stroke(); }
    else { g.beginPath(); g.moveTo(96, y + 4); g.lineTo(160, y + 4); g.stroke(); }
  });
  return FACES[k] = new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false });
}
// avatar : six pièces articulées, 5,3 de haut
export const WHERE = {};
export function avatar(o) {
  const root = new THREE.Group(), P = {}, base = { torso: [0, 3, 0], head: [0, 4, 0], aL: [-1.5, 3.85, 0], aR: [1.5, 3.85, 0], lL: [-.5, 2, 0], lR: [.5, 2, 0] };
  for (const k in base) { P[k] = new THREE.Group(); root.add(P[k]); }
  P.torso.add(box(2, 2, 1.05, o.top));
  if (o.kind === 'burna') { P.torso.add(box(.07, 1.9, .06, '#d9d2cf', 0, 0, .53, 0), box(2.06, .3, 1.12, '#451521', 0, -.86, 0), box(1.5, .3, 1.15, '#7d2a3a', 0, .9, 0)); for (const s of [-1, 1]) { const z = box(.5, .06, .06, '#d9d2cf', s * .55, .05, .53, 0); z.rotation.z = s * -.35; P.torso.add(z); } }
  if (o.kind === 'vass') { P.torso.add(box(.7, 1.5, .05, '#f7f4ee', 0, .25, .53, 0), box(.2, 1, .07, '#e02a2a', 0, .3, .56, 0)); }
  if (o.kind === 'diva') P.torso.add(box(2.05, .3, 1.1, o.belt || o.legs, 0, -.86, 0));
  for (const [k, s] of [['aL', -1], ['aR', 1]]) { P[k].add(box(.96, o.bare ? .7 : 1.6, 1, o.top, 0, o.bare ? -.2 : -.65, 0), box(.9, o.bare ? 1.4 : .5, .94, o.skin, 0, o.bare ? -1.15 : -1.6, 0)); }
  for (const k of ['lL', 'lR']) P[k].add(box(.97, 1.65, 1, o.legs, 0, -.82, 0), box(1, .42, 1.16, o.shoes || '#1d1d21', 0, -1.79, .06));
  let F = null; const mic = new THREE.Group(); mic.add(cyl(.11, .08, .7, '#c81e2c', 0, 0, 0, 12), mesh(new THREE.SphereGeometry(.19, 16, 12), mat('#2a2a2e'), 0, .42, 0)); mic.position.set(0, -1.85, .35); mic.rotation.x = 1.3; P.aR.add(mic); mic.visible = false;
  if (o.kind === 'vass') { const r = tex(512, 512, g => { g.fillStyle = '#f0b81c'; g.fillRect(0, 0, 512, 512); g.strokeStyle = 'rgba(120,70,0,.35)'; g.lineWidth = 4; for (let r = 110; r < 250; r += 15) { g.beginPath(); g.arc(256, 256, r, 0, TAU); g.stroke(); } g.fillStyle = '#e02a2a'; g.beginPath(); g.arc(256, 256, 92, 0, TAU); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(256, 256, 20, 0, TAU); g.fill(); }); const d = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.15, .28, 48), [mat('#c98f10'), new THREE.MeshPhongMaterial({ map: r, shininess: 90 }), mat('#c98f10')]); d.rotation.x = Math.PI / 2; d.rotation.order = 'ZXY'; d.position.y = 1.1; d.castShadow = true; P.head.add(d); }
  else {
    P.head.add(box(1.4, 1.3, 1.25, o.skin, 0, .68, 0, .22)); F = new THREE.Mesh(new THREE.PlaneGeometry(1.25, 1.25), face('smile', o.kind !== 'burna', 0)); F.position.set(0, .68, .634); 
    if (o.kind === 'burna') {
      P.head.add(box(1.54, .62, 1.42, '#d3214b', 0, 1.3, -.02, .2), box(1.6, .2, 1.48, '#a81638', 0, 1.03, -.02, .06));
      P.head.add(box(1.46, .42, 1.3, '#15100f', 0, .14, .02, .1)); F.position.set(0, .66, .7); F.scale.setScalar(1.25);
      for (const s of [-1, 1]) { const g = box(.62, .34, .1, mat('#08080a', { shininess: 140, specular: 0xffffff }), s * .35, .83, .66, .04); P.head.add(g, box(.05, .1, 1, '#08080a', s * .73, .84, .2, 0)); } P.head.add(box(.16, .08, .08, '#08080a', 0, .86, .67, 0));
      for (const s of [-1, 1]) for (let k = 0; k < 4; k++) P.head.add(box(.2, 1.25 + (k % 2) * .25, .2, k % 2 ? '#3b2820' : '#1c1413', s * .82, .28 - (k % 2) * .12, .32 - k * .27, .05)); for (let k = 0; k < 6; k++) P.head.add(box(.2, 1.6, .2, k % 2 ? '#3b2820' : '#1c1413', -.6 + k * .24, .2, -.74, .05));
    }
    if (o.kind === 'diva') { const h = o.hair; P.head.add(box(1.6, .5, 1.45, h, 0, 1.32, -.04, .16), box(1.6, 2.1, .4, h, 0, .3, -.66, .12)); for (const s of [-1, 1]) P.head.add(box(.3, 1.9, .9, h, s * .8, .38, -.18, .1), box(.55, .34, .2, h, s * .46, 1.2, .62, .06)); }
    if (o.kind === 'fan') { if (o.cap) P.head.add(box(1.5, .4, 1.35, o.cap, 0, 1.3, 0, .14), box(1.3, .12, .6, o.cap, 0, 1.14, .85, .04)); else P.head.add(box(1.54, .5, 1.4, o.hair || '#241812', 0, 1.25, -.05, .16), box(1.54, 1, .3, o.hair || '#241812', 0, .7, -.62, .1)); }
    P.head.add(F);
  }
  const R = (g, x, y, z) => g.rotation.set(x, y, z);
  // pose : idle, up, cheer, mic, sad, shrug, wave, walk, dance ; crash = secondes depuis l'éclatement
  function set({ x = 0, y = 0, z = 0, ry = 0, s = 1, t = 0, pose = 'idle', mouth, jump = 0, crash = -1 }) {
    root.visible = true; root.position.set(x, y + jump, z); root.rotation.set(0, ry, 0); root.scale.setScalar(s); WHERE[o.name] = [x, y + jump, z, s]; mic.visible = pose === 'mic';
    const b = Math.sin(t * 5.5), q = Math.sin(t * 11), dn = pose === 'dance', bob = dn ? Math.abs(b) * .12 : Math.abs(Math.sin(t * 2.6)) * .04;
    for (const k in base) { P[k].position.set(base[k][0], base[k][1] - (/^l/.test(k) ? 0 : bob), base[k][2]); R(P[k], 0, 0, 0); }
    R(P.head, 0, Math.sin(t * 1.7) * .1, b * .04); R(P.aL, .12 * b, 0, -.1); R(P.aR, -.12 * b, 0, .1);
    if (pose === 'up') { R(P.aL, -2.95 + .15 * b, 0, .28); R(P.aR, -2.95 - .15 * b, 0, -.28); }
    if (pose === 'cheer') { R(P.aL, -2.9 + .45 * q, 0, -.1); R(P.aR, -2.9 - .45 * q, 0, .1); }
    if (pose === 'mic') { R(P.aR, -2.15, 0, -.62); R(P.aL, -1.2 - .5 * b, 0, -.7); R(P.head, -.12, .1 * b, 0); }
    if (pose === 'sad') { R(P.head, .42, 0, 0); R(P.aL, .1, 0, -.04); R(P.aR, .1, 0, .04); }
    if (pose === 'shrug') { R(P.aL, -.95, 0, -.85); R(P.aR, -.95, 0, .85); R(P.head, 0, 0, .16 * b); }
    if (pose === 'wave') { R(P.aL, -2.9, 0, -.25 + .35 * q); }
    if (pose === 'walk') { R(P.aL, .8 * q, 0, 0); R(P.aR, -.8 * q, 0, 0); R(P.lL, -.75 * q, 0, 0); R(P.lR, .75 * q, 0, 0); }
    if (dn) { R(P.aL, -1.5 + 1.25 * b, 0, -.35); R(P.aR, -1.5 - 1.25 * b, 0, .35); R(P.torso, 0, .22 * b, 0); R(P.head, 0, -.2 * b, .13 * b); R(P.lL, -.4 * Math.max(0, b), 0, -.12); R(P.lR, -.4 * Math.max(0, -b), 0, .12); }
    if (jump > .05 && !dn) { R(P.lL, -.3, 0, -.12); R(P.lR, .3, 0, .12); }
    if (F) F.material = face(mouth || 'smile', o.kind !== 'burna', 0);
    if (crash >= 0) Object.keys(base).forEach((k, i) => { const v = [(hash(i * 3 + 1) - .5) * 9 + base[k][0] * 2, 7 + hash(i * 5) * 7, (hash(i * 7) - .5) * 4], g = 32, fl = k === 'head' ? .1 : k === 'torso' ? .55 : 1.0; let y0 = base[k][1], T = crash; const land = (v[1] + Math.sqrt(v[1] * v[1] + 2 * g * (y0 - fl))) / g, f = Math.min(T, land); let yy = y0 + v[1] * f - g / 2 * f * f; if (T > land) { const b2 = T - land, vb = 5; yy = fl + Math.max(0, vb * b2 - g / 2 * b2 * b2); } const h = f + Math.min(.25, Math.max(0, T - land)) * .5; P[k].position.set(base[k][0] + v[0] * h, yy, v[2] * h); R(P[k], (hash(i) - .5) * 9 * h, (hash(i + 9) - .5) * 9 * h, (hash(i + 5) - .5) * 9 * h); });
  }
  root.visible = false; return { root, set, hide: () => { root.visible = false; }, name: o.name };
}
export const burna = () => avatar({ kind: 'burna', skin: '#6e4532', top: '#7a2738', legs: '#96474f', name: 'BurnaBoy' });
export const shakira = () => avatar({ kind: 'diva', bare: true, skin: '#e3ae85', top: '#e02a2a', legs: '#2456a8', hair: '#e2b04a', shoes: '#f4f0e8', name: 'Shakira' });
export const tyla = () => avatar({ kind: 'diva', bare: true, skin: '#a56b43', top: '#f4f0e8', legs: '#f4f0e8', belt: '#f0b81c', hair: '#1e1512', shoes: '#f0b81c', name: 'Tyla' });
export const vass = () => avatar({ kind: 'vass', skin: '#f7f4ee', top: '#1b1b20', legs: '#1b1b20', name: 'LeBigVass' });
export const fan = k => avatar({ kind: 'fan', skin: ['#8a5637', '#e3ae85', '#5b3828', '#c98a5e'][k % 4], top: ['#f0b81c', '#2f7fe0', '#e02a2a', '#f4f0e8', '#1fa35a'][k % 5], legs: ['#2456a8', '#2b2b30', '#6b4a35'][k % 3], cap: k % 2 ? ['#e02a2a', '#f0b81c'][(k >> 1) % 2] : null, name: '' });
export function trophy() {
  const g = new THREE.Group(), or = mat('#f2b719', { shininess: 120, specular: 0xffffff, side: THREE.DoubleSide, emissive: 0x4a2f00 });
  g.add(box(1.5, .6, 1.5, '#3a2a22', 0, .3, 0), box(1.05, .35, 1.05, or, 0, .75, 0), box(.8, .22, .04, or, 0, .3, .77, 0), cyl(.11, .13, .9, or, 0, 1.3, 0, 16));
  const pts = [[.1, 0], [.14, .3], [.28, .7], [.55, 1.05], [1, 1.35], [1.08, 1.36]].map(p => new THREE.Vector2(...p)), h = mesh(new THREE.LatheGeometry(pts, 40), or, 0, 1.6, 0); h.rotation.set(.5, 0, -.35); g.add(h); g.visible = false; return g;
}
export function ball(r) {
  const V = [], p = (1 + Math.sqrt(5)) / 2; for (const a of [-1, 1]) for (const b of [-p, p]) V.push([0, a, b], [a, b, 0], [b, 0, a]); V.forEach(v => { const l = Math.hypot(...v); v.forEach((c, i) => v[i] = c / l); });
  const t = tex(768, 384, (g, w, h) => { const im = g.createImageData(w, h); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const u = i / w * TAU, a = j / h * Math.PI, d = [-Math.cos(u) * Math.sin(a), Math.cos(a), Math.sin(u) * Math.sin(a)]; const s = V.map(v => v[0] * d[0] + v[1] * d[1] + v[2] * d[2]).sort((x, y) => y - x), c = s[0] > .935 ? 24 : (s[0] - s[1] < .018 && s[0] < .97 ? 60 : 246), k = (j * w + i) * 4; im.data[k] = im.data[k + 1] = im.data[k + 2] = c; im.data[k + 3] = 255; } g.putImageData(im, 0, 0); });
  return mesh(new THREE.SphereGeometry(r, 48, 32), new THREE.MeshPhongMaterial({ map: t, shininess: 60 }));
}
// planète en cubes
const inP = (x, y, P) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > y) !== (P[j][1] > y) && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };
const LAND = [[[-17, 15], [-10, 32], [10, 37], [32, 31], [43, 12], [51, 11], [40, -5], [40, -16], [32, -28], [20, -35], [14, -22], [12, -5], [8, 4], [-8, 4]], [[-10, 36], [0, 44], [-2, 49], [8, 54], [10, 70], [30, 71], [60, 68], [100, 75], [170, 70], [160, 60], [135, 45], [120, 35], [120, 24], [105, 10], [95, 20], [80, 8], [72, 20], [58, 25], [55, 15], [44, 12], [35, 30], [36, 37], [25, 38], [15, 40]], [[-168, 66], [-125, 72], [-80, 74], [-55, 52], [-75, 38], [-81, 25], [-97, 25], [-85, 10], [-106, 22], [-124, 40]], [[-80, 8], [-60, 10], [-35, -6], [-40, -22], [-58, -38], [-70, -54], [-72, -20]], [[114, -22], [130, -12], [143, -11], [153, -28], [145, -38], [116, -34]]];
export function globe(R) {
  const L = [], N = Math.ceil(R); for (let x = -N; x <= N; x++) for (let y = -N; y <= N; y++) for (let z = -N; z <= N; z++) { const d = Math.hypot(x, y, z); if (d <= R && d > R - 1.35) { const lat = Math.asin(y / d) * 57.3, lon = Math.atan2(x, z) * 57.3 + 15, l = lon > 180 ? lon - 360 : lon; L.push([x, y, z, Math.abs(lat) > 74 ? 2 : LAND.some(P => inP(l, lat, P)) ? 1 : 0]); } }
  const m = new THREE.InstancedMesh(rbox(1, 1, 1, .07), mat('#ffffff'), L.length), M = new THREE.Matrix4(), C = new THREE.Color(); L.forEach(([x, y, z, k], i) => { const f = k ? 1.05 : 1; M.makeTranslation(x * f, y * f, z * f); m.setMatrixAt(i, M); C.set(k === 2 ? '#f4f7fa' : k ? ['#3fae49', '#4cbd55', '#379a41'][i % 3] : ['#2f7fe0', '#3a8bea'][i % 2]); m.setColorAt(i, C); }); m.castShadow = m.receiveShadow = true; return m;
}
// stade ovale : gradins en cubes et public qui saute
export function stadium(field, cols, zMax = 99) {
  const g = new THREE.Group(), seats = [], T = 8;
  for (let r = 0; r < T; r++) { const a = 11 + r * 1.25, b = 16 + r * 1.25, n = Math.floor((a + b) * Math.PI / 1.35); for (let k = 0; k < n; k++) { const q = (k + r % 2 / 2) / n * TAU; if (Math.sin(q) * b < zMax) seats.push([Math.cos(q) * a, r * .85 + .6, Math.sin(q) * b, q]); } }
  const base = new THREE.InstancedMesh(rbox(1.5, 1, 1.5, 0), mat('#d8dce4'), seats.length), bod = new THREE.InstancedMesh(rbox(.72, .8, .5, .06), mat('#ffffff'), seats.length), hd = new THREE.InstancedMesh(rbox(.46, .46, .46, .08), mat('#ffffff'), seats.length), M = new THREE.Matrix4(), O = new THREE.Object3D(), C = new THREE.Color();
  seats.forEach(([x, y, z, q], i) => { O.position.set(x, y / 2 - .2, z); O.rotation.set(0, -q, 0); O.scale.set(1, y + .4, 1); O.updateMatrix(); base.setMatrixAt(i, O.matrix); bod.setColorAt(i, C.set(cols[Math.floor(hash(i) * cols.length)])); hd.setColorAt(i, C.set(['#8a5637', '#e3ae85', '#5b3828', '#c98a5e'][Math.floor(hash(i * 2 + 5) * 4)])); });
  const nfl = field === 'nfl', ft = tex(1024, 1536, (c, w, h) => { for (let k = 0; k < 12; k++) { c.fillStyle = k % 2 ? '#3f9c3d' : '#4bae47'; c.fillRect(0, k * h / 12, w, h / 12); } c.strokeStyle = c.fillStyle = '#fff'; c.lineWidth = 12; c.strokeRect(50, 50, w - 100, h - 100); if (nfl) { for (let k = 1; k < 11; k++) { const y = 50 + k * (h - 100) / 11; c.lineWidth = 8; c.beginPath(); c.moveTo(50, y); c.lineTo(w - 50, y); c.stroke(); } c.fillStyle = '#1c3f94'; c.fillRect(56, 56, w - 112, 122); c.fillStyle = '#c8202b'; c.fillRect(56, h - 178, w - 112, 122); c.fillStyle = '#fff'; c.font = '110px Lilita'; c.textAlign = 'center'; c.fillText('PARIS', w / 2, 155); c.fillText('PARIS', w / 2, h - 78); } else { c.beginPath(); c.moveTo(50, h / 2); c.lineTo(w - 50, h / 2); c.stroke(); c.beginPath(); c.arc(w / 2, h / 2, 130, 0, TAU); c.stroke(); for (const y of [50, h - 270]) c.strokeRect(w / 2 - 250, y, 500, 220); } });
  const gr = mesh(new THREE.BoxGeometry(16, .6, 24), mat('#3f9c3d'), 0, -.3, 0), pl = new THREE.Mesh(new THREE.PlaneGeometry(16, 24), new THREE.MeshPhongMaterial({ map: ft, shininess: 5 })); pl.rotation.x = -Math.PI / 2; pl.position.y = .01; pl.receiveShadow = true;
  const under = cyl(1, 1, .5, '#4bae47', 0, -.32, 0, 48); under.scale.set(11.5, 1, 16.5); g.add(base, bod, hd, gr, pl, under); for (const m of [base, bod, hd]) { m.receiveShadow = true; m.frustumCulled = false; }
  if (nfl) for (const s of zMax < 99 ? [-1] : [-1, 1]) { const y = '#ffd21c'; g.add(cyl(.1, .1, 1.6, y, 0, .8, s * 11.6, 10), box(3, .16, .16, y, 0, 1.6, s * 11.6, 0), box(.16, 3, .16, y, -1.5, 3.1, s * 11.6, 0), box(.16, 3, .16, y, 1.5, 3.1, s * 11.6, 0)); }
  g.userData.tick = t => { seats.forEach(([x, y, z, q], i) => { const j = Math.max(0, Math.sin(t * 9 + hash(i * 3) * 6 + q * 2)) * .55; O.rotation.set(0, Math.PI / 2 - q + Math.PI, 0); O.scale.set(1, 1, 1); O.position.set(x, y + .75 + j, z); O.updateMatrix(); bod.setMatrixAt(i, O.matrix); O.position.y += .66; O.updateMatrix(); hd.setMatrixAt(i, O.matrix); }); bod.instanceMatrix.needsUpdate = hd.instanceMatrix.needsUpdate = true; };
  return g;
}
export function flag(w, stripes, hz, sun) { const h = w * .64, g = new THREE.Group(); stripes.forEach((c, i) => { const n = stripes.length; g.add(hz ? box(w, h * (hz[i + 1] - hz[i]), .3, c, 0, h / 2 - h * (hz[i] + hz[i + 1]) / 2, 0, 0) : box(w / n, h, .3, c, -w / 2 + w / n * (i + .5), 0, 0, 0)); }); if (sun) { const s = cyl(h * .13, h * .13, .1, '#f0b81c', 0, 0, .18, 24); s.rotation.x = Math.PI / 2; g.add(s); } g.add(box(.18, h * 2.4, .18, '#c9ccd4', -w / 2 - .12, -h * .62, 0, 0)); return g; }
export function vinyl(R) { const t = tex(1024, 1024, g => { g.fillStyle = '#121216'; g.fillRect(0, 0, 1024, 1024); g.lineWidth = 3; for (let r = 215; r < 500; r += 13) { g.strokeStyle = r % 2 ? '#2f2f38' : '#25252d'; g.beginPath(); g.arc(512, 512, r, 0, TAU); g.stroke(); } g.fillStyle = 'rgba(255,255,255,.14)'; for (const a of [.4, 3.54]) { g.beginPath(); g.moveTo(512, 512); g.arc(512, 512, 500, a, a + .4); g.fill(); } g.fillStyle = '#f0b81c'; g.beginPath(); g.arc(512, 512, 200, 0, TAU); g.fill(); g.fillStyle = '#17110f'; g.font = '92px Lilita'; g.textAlign = 'center'; g.fillText('BIG', 512, 440); g.fillText('VASS', 512, 650); g.fillStyle = '#e02a2a'; g.beginPath(); g.arc(512, 512, 34, 0, TAU); g.fill(); }); const s = mat('#121216'), f = new THREE.MeshPhongMaterial({ map: t, shininess: 90 }), g = new THREE.Group(), m = new THREE.Mesh(new THREE.CylinderGeometry(R, R, .4, 64), [s, f, s]); m.rotation.y = Math.PI / 2; m.castShadow = true; const p = new THREE.Group(); p.add(m); p.rotation.x = Math.PI / 2; g.add(p); return g; }
export const cloud = (x, y, z, s = 1) => { const g = new THREE.Group(); for (const [a, b, w, h] of [[0, 0, 5, 1.6], [-1.2, 1, 2.4, 1.4], [1, .9, 1.8, 1]]) g.add(box(w, h, 2, mat('#ffffff', { emissive: 0x8899aa }), a, b, 0, .15)); g.children.forEach(c => { c.castShadow = false; }); g.position.set(x, y, z); g.scale.setScalar(s); return g; };
