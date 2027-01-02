// Petits personnages dessinés en code. Origine aux pieds, 400 unités de haut ; caricature BD, aucune photo.
import { T, ellipsePts, rectPts } from './engine/pop.js';
import { TAU } from '/core/lib.js';
export function createPersos(pop) {
  const el = (x, y, a, b = a, a0 = 0, a1 = TAU) => ellipsePts(x, y, a, b, 40, a0, a1);
  const paint = (s, ink) => typeof ink === 'string' ? pop.spot(s, ink) : pop.fill(s, ink);
  const body = (s, ink, w = 9) => { paint(s, ink); pop.outline(s, w, { closed: true, weight: 0 }); };
  const limb = (pts, w, ink) => {
    const r = k => pop.ribbon(pts, k, { taper: .001, tmin: 1 });
    pop.black(r(w + 16)); pts.forEach(p => pop.black(el(...p, w / 2 + 8)));
    paint(r(w), ink); pts.forEach(p => paint(el(...p, w / 2), ink));
  };
  const POSE = {                                            // mains [gauche, droite], coudes déduits
    idle: [[-104, -112], [104, -112]], up: [[-112, -345], [112, -345]], stop: [[-98, -115], [118, -330]],
    shrug: [[-138, -222], [138, -222]], mic: [[-120, -300], [34, -236]], sad: [[-84, -98], [84, -98]],
    loupe: [[-98, -115], [120, -180]], throne: [[-116, -118], [116, -118]], trophy: [[-98, -115], [128, -342]], wave: [[-98, -115], [118, -345]], shout: [[-60, -262], [118, -330]],
  };
  const elbow = (s, h, side) => [(s[0] + h[0]) / 2 + side * (h[1] < -200 ? 30 : 18), (s[1] + h[1]) / 2 + 14];
  function draw(o, head) {
    const { pose = 'idle', t = 0, skin, sleeve, top, legs, shoes = T.white, jump = 0 } = o, bob = Math.sin(t * 6 + (o.seed || 0)) * 4;
    pop.save(); pop.translate(0, -jump);
    if (o.sit) pop.translate(0, 0); for (const s of [-1, 1]) { if (o.sit) limb([[s * 24, -88], [s * 58, -84], [s * 46, -26]], 38, legs); else limb([[s * 26, -105], [s * 32, -26]], o.wide ? 46 : 36, legs); body([...el(s * 42, -14, 38, 20, Math.PI, TAU), [s * 42 + 38, 2], [s * 42 - 38, 2]], shoes, 8); }
    pop.translate(0, bob);
    const H = pose === 'cross' ? null : POSE[pose].map(([x, y], i) => [x, y + (y < -250 ? Math.sin(t * 9 + i * 2) * 9 : 0)]);
    const arm = (sh, el_, ha) => { limb([sh, el_], 36, sleeve || skin); limb([el_, ha], 30, o.fore || skin); o.ink?.(sh, el_, ha); body(el(...ha, 21), skin, 8); };
    const back = pose === 'mic' ? [0] : [0, 1];
    if (H) for (const i of back) { const s = i ? 1 : -1, sh = [s * 64, -192]; arm(sh, elbow(sh, H[i], s), H[i]); }
    body([[-74, -205], [-44, -222], [44, -222], [74, -205], [62, -92], [-62, -92], [-74, -205]], top, 10); o.torso?.();
    if (pose === 'cross') { arm([-68, -192], [-88, -138], [34, -132]); arm([68, -192], [88, -146], [-30, -154]); }
    if (pose === 'mic') { arm([64, -192], [98, -168], H[1]); limb([[34, -240], [14, -262]], 12, T.white); pop.black(el(8, -268, 17)); pop.unblack(el(3, -273, 5)); }
    pop.save(); pop.translate(0, pose === 'sad' ? -292 : -312); pop.rotate(o.tilt ?? (pose === 'sad' ? .16 : Math.sin(t * 3 + (o.seed || 0)) * .04)); head(); pop.restore();
    pop.restore();
  }
  const wrap = (x, y, h, fn) => { pop.save(); pop.translate(x, y); pop.scale(h / 400); fn(); pop.restore(); };
  // les fans et la foule
  const SKINS = ['#6B4226', '#E3AE85', '#A56B43', '#F0C6A0', '#7E4E2E'], TOPS = [T.red, T.yellow, T.blue, T.white];
  function fan(x, y, h, k, o = {}) {
    const skin = SKINS[k % 5];
    wrap(x, y, h, () => draw({ seed: k * 2.1, ...o, skin, top: TOPS[(k + (o.shift || 0)) % 4], sleeve: TOPS[(k + (o.shift || 0)) % 4], legs: k % 2 ? T.blue : '#2A2A2A' }, () => {
      if (k % 3 === 1) { const c = el(0, -14, 98, 92); body(c, '#231A16', 9); }                                       // coupe afro
      if (k % 3 === 2) body([...el(0, -8, 84, 88, Math.PI, TAU), [86, 70], [-86, 70]], '#4A2C1A', 9);                // cheveux longs
      const f = el(0, 0, 70, 80); body(f, skin, 9);
      pop.save(); pop.clip(f); if (k % 3 !== 0) paint(rectPts(-80, -90, 160, 46), k % 3 === 1 ? '#231A16' : '#4A2C1A'); pop.restore();
      if (k % 3 === 0) { body([...el(0, -28, 74, 60, Math.PI, TAU), [74, -28], [-74, -28]], TOPS[(k + 1) % 4], 9); body(rectPts(-20, -34, 104, 15), TOPS[(k + 1) % 4], 8); }
      for (const s of [-1, 1]) { pop.black(el(s * 26, -4, 8, 12)); }
      if (o.mouth === 'open') { pop.black(el(0, 38, 24, 22)); pop.fill(el(0, 46, 14, 9), T.red); } else pop.line(o.mouth === 'sad' ? el(0, 48, 22, 14, Math.PI, TAU) : el(0, 24, 26, 20, 0, Math.PI), 8, { taper: 0 });
    }));
  }
  // Big Vass : un disque d'or à la place de la tête (logo Monsieur Vass)
  function vass(x, y, h, o = {}) {
    wrap(x, y, h, () => draw({ ...o, skin: T.white, sleeve: '#23232B', fore: '#23232B', top: '#23232B', legs: '#23232B',
      torso: () => { pop.fill([[-22, -220], [22, -220], [0, -150]], T.white); pop.fill([[-8, -214], [8, -214], [11, -168], [0, -154], [-11, -168]], T.red); pop.line([[-24, -220], [0, -148], [24, -220]], 6, { taper: 0 }); },
    }, () => {
      const R = 88; body(el(0, -6, R), T.yellow, 11); for (const r of [.86, .74, .62]) pop.outline(el(0, -6, R * r), 4, { closed: true, weight: 0 });
      pop.fill([[-56, -58], [-38, -72], [-18, -38], [-27, -30]], T.white); body(el(0, -6, 37), T.red, 7); pop.fill(el(0, -6, 8), T.white);
    }));
  }
  // chanteuse : coiffure et tenue au choix
  function diva(x, y, h, o = {}) {
    const hair = o.hair || '#1E1512', skin = o.skin || '#A56B43', top = o.top || T.yellow, t = o.t || 0;
    wrap(x, y, h, () => draw({ seed: 2.2, ...o, skin, sleeve: skin, fore: skin, top, legs: o.bas || skin }, () => {
      const w = Math.sin(t * 6) * 6; body([[-60, -76], [-92, -20], [-84, 30], [-106 + w, 80], [-88 + w, 128], [-40, 104], [40, 104], [88 + w, 128], [106 + w, 80], [84, 30], [92, -20], [60, -76], [0, -98]], hair, 9);
      if (o.boucles) for (const s of [-1, 1]) for (let n = 0; n < 7; n++) { const a = [s * (66 + Math.sin(n * 2) * 9 + n * 4 + (n > 3 ? w * .6 : 0)), -66 + n * 32]; body(el(...a, 27, 23), hair, 8); pop.line(el(a[0], a[1], 13, 11, .4, 3.6), 5, { taper: 0 }); paint(el(a[0] - 7, a[1] - 7, 7, 5), o.boucles); }
      const f = el(0, 2, 62, 74); body(f, skin, 9); pop.save(); pop.clip(f); paint([[-80, -90], [80, -90], [80, -16], [40, -46], [6, -58], [-40, -40], [-80, -10]], hair); pop.restore(); pop.outline(f, 9, { closed: true, weight: 0 });
      for (const s of [-1, 1]) for (let k = 0; k < 3; k++) pop.line([[s * (14 + k * 14), -86 + k * 7], [s * (68 + k * 5), -30 + k * 6], [s * (66 + k * 7), 40], [s * (60 + k * 13) + w, 104]], 5, { taper: .3 });
      if (o.foulard) { body([...el(0, -34, 70, 54, Math.PI, TAU), [70, -30], [0, -46], [-70, -30]], o.foulard, 9); body(el(30, -88, 24, 17, 0, TAU), o.foulard, 8); body(el(66, -78, 22, 15), o.foulard, 8); }
      for (const s of [-1, 1]) { pop.black(el(s * 24, -2, 8, 11)); pop.line([[s * 34, -10], [s * 42, -16]], 5, { taper: 0 }); pop.line([[s * 38, -28], [s * 14, -26]], 6, { taper: .2 }); }
      if (o.mouth === 'open') { pop.black(el(0, 42, 19, 17)); pop.fill(el(0, 46, 12, 9), T.red); } else { pop.black([...el(0, 34, 26, 17, 0, Math.PI), [26, 34]]); pop.fill([...el(0, 35, 20, 10, 0, Math.PI), [20, 35]], T.white); }
    }));
  }
  // homme au choix : coupe (court, chauve, bob, casquette, long), barbe, casque audio, yeux fermés
  function gars(x, y, h, o = {}) {
    const S = o.skin || '#6B4226', C = o.top || T.white, H = o.hair || '#1B1310', k = o.coupe || 'court';
    wrap(x, y, h, () => draw({ wide: true, shoes: '#2A2A2E', ...o, skin: S, sleeve: o.manche || C, fore: o.long ? (o.manche || C) : S, top: C, legs: o.bas || '#2B3550',
      torso: () => { body(rectPts(-24, -254, 48, 46), S, 8); if (o.motif) for (let n = 0; n < 9; n++) paint(el(-44 + (n % 3) * 44, -186 + Math.floor(n / 3) * 34, 9), o.motif); if (o.logo) pop.text('A', 0, -150, { size: 84, fill: T.white }); if (o.tache) for (const [a, b, q] of [[-34, -176, 11], [-22, -160, 7], [-40, -150, 6], [-26, -140, 9]]) paint(el(a, b, q), '#B9C61E'); if (o.casqueCou) pop.line(el(0, -226, 46, 22, .1, Math.PI - .1), 17, { taper: 0 }); },
    }, () => {
      if (k === 'long') body([...el(0, -8, 80, 84, Math.PI, TAU), [84, 58], [58, 74], [-58, 74], [-84, 58]], H, 9);
      for (const s of [-1, 1]) if (k !== 'long') body(el(s * 70, 4, 13, 19), S, 8);
      const f = el(0, 0, 68, 80); body(f, S, 10); pop.save(); pop.clip(f);
      if (k === 'court') paint([[-80, -90], [80, -90], [80, -24], [56, -30], [46, -48], [-46, -48], [-56, -30], [-80, -24]], H);
      if (k === 'ras') paint([[-80, -90], [80, -90], [80, -14], [60, -18], [52, -42], [30, -52], [-30, -52], [-52, -42], [-60, -18], [-80, -14]], H);
      if (o.barbiche) paint([[-80, 30], [-56, 34], [-30, 62], [30, 62], [56, 34], [80, 30], [80, 90], [-80, 90]], '#3A2418');
      if (k === 'long') paint([[-80, -90], [80, -90], [80, -6], [44, -46], [-10, -54], [-56, -20], [-80, 0]], H);
      if (o.barbe) { paint([[-80, 6], [-58, 10], [-46, 32], [-26, 24], [26, 24], [46, 32], [58, 10], [80, 6], [80, 90], [-80, 90]], o.barbe); }
      pop.restore(); pop.outline(f, 10, { closed: true, weight: 0 });
      if (k === 'bob') { body([...el(0, -34, 74, 52, Math.PI, TAU), [92, -22], [-92, -22]], o.chapeau || T.yellow, 10); }
      if (k === 'casquette') { body([...el(0, -28, 74, 60, Math.PI, TAU), [74, -28], [-74, -28]], o.chapeau || T.red, 9); body(rectPts(-20, -34, 106, 15), o.chapeau || T.red, 8); }
      paint([[-9, 8], [0, -4], [9, 8], [7, 16], [-7, 16]], o.ombre || '#3F2415');
      for (const s of [-1, 1]) { if (o.dort) pop.line(el(s * 28, -8, 13, 9, .2, Math.PI - .2), 7, { taper: 0 }); else if (o.lunettes) { pop.black(el(s * 29, -8, 25, 19)); pop.fill(el(s * 29 - 7, -13, 6, 4), T.white); } else { pop.fill(el(s * 28, -8, 13, 11), T.white); pop.black(el(s * 27, -7, 8)); pop.line([[s * 46, -28], [s * 14, -26]], 9, { taper: .2 }); } }
      if (o.lunettes && !o.dort) pop.line([[-60, -12], [60, -12]], 7, { taper: 0 });
      if (o.bouc && !o.dort) { paint(el(0, 69, 15, 8), '#1B1310'); pop.line([[-22, 22], [0, 18], [22, 22]], 5, { taper: .2 }); }
      const m = o.mouth || 'flat';
      if (o.dort) pop.black(el(0, 42, 9, 7));
      else if (m === 'smile') { pop.black(el(0, 39, 30, 19)); pop.fill([...el(0, 33, 26, 16, 0, Math.PI), [26, 33]], T.white); }
      else if (m === 'open') { pop.black(el(0, 42, 23, 20)); pop.fill(el(0, 48, 14, 10), T.red); pop.fill(rectPts(-13, 26, 26, 7), T.white); }
      else if (m === 'sad') pop.line(el(0, 50, 20, 12, Math.PI, TAU), 8, { taper: 0 });
      else pop.line([[-18, 40], [18, 40]], 8, { taper: 0 });
      if (o.casque) { pop.line(el(0, -14, 82, 84, Math.PI, TAU), 17, { taper: 0, weight: 0 }); for (const s of [-1, 1]) body(el(s * 80, 0, 19, 30), o.casque, 9); }
    }));
  }
  // les quatre de Magic System : même bande, quatre tenues
  const MS = [                                              // d'après la photo du groupe : gris, blanc, bleu, beige imprimé
    { top: '#7D838B', coupe: 'ras', skin: '#8A5A3C', bas: '#3F5C86', barbiche: 1 }, { top: T.white, coupe: 'chauve', skin: '#6B4226', bas: '#3F5C86', sourire: 1, bouc: 1 },
    { top: T.blue, coupe: 'chauve', skin: '#4F3222', bas: '#22252E', bouc: 1, logo: 1 }, { top: '#CFC7B4', coupe: 'ras', skin: '#5E3A26', bas: '#22252E', bouc: 1, tache: 1, montre: 1 }];
  const magic = (k, x, y, h, o = {}) => gars(x, y, h, { ...MS[k], seed: k * 1.7, ...o });
  const sinclar = (x, y, h, o = {}) => gars(x, y, h, { skin: '#EBC09A', ombre: '#C48D66', hair: '#5B3A22', coupe: 'long', barbe: '#B98A66', top: '#23232B', long: true, casqueCou: true, bas: '#34507E', ...o });
  const mercier = (x, y, h, o = {}) => gars(x, y, h, { skin: '#8A5637', hair: '#17110F', barbe: '#2A1B14', top: '#23232B', casque: T.red, ...o });
  const nitefreak = (x, y, h, o = {}) => gars(x, y, h, { skin: '#5A3824', coupe: 'bob', chapeau: '#23232B', top: T.blue, casque: T.yellow, seed: 2, ...o });
  // coiffeuse : tresses et tablier
  const CO = [[T.red, '#7E4E2E', T.yellow], [T.yellow, '#5A3824', T.blue], [T.blue, '#A56B43', T.red]];
  const coiffeuse = (k, x, y, h, o = {}) => diva(x, y, h, { skin: CO[k][1], top: CO[k][0], bas: CO[k][2], foulard: CO[k][2], seed: k * 2, ...o });
  // Tems, d'après sa photo : longues boucles brunes, haut bleu à franges
  const tems = (x, y, h, o = {}) => diva(x, y, h, { skin: '#8A5637', hair: '#3B2417', boucles: '#8A5A2E', top: '#1CA6DC', bas: '#1C7FB8', ...o });
  return { diva, fan, vass, gars, magic, sinclar, mercier, nitefreak, coiffeuse, tems };
}
