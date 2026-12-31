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
  // Himra, d'après ses photos : look 1 (Zénith : locks, bonnet blanc, lunettes) et look 2 (crâne rasé, bouc, grosse chaîne)
  const SK = '#6A4430', SK2 = '#452A1D', LOCK = '#9A5426', NOIR = '#25252E';
  function crown(y = -66, k = 1) { pop.save(); pop.translate(0, y); pop.scale(k); const c = [[-70, 0], [-84, -74], [-40, -36], [0, -92], [40, -36], [84, -74], [70, 0]]; body(c, T.yellow, 10); for (const [x, yy] of [[-84, -80], [0, -98], [84, -80]]) body(el(x, yy, 11), T.red, 6); body(rectPts(-72, -14, 144, 24), T.yellow, 8); for (const x of [-40, 0, 40]) pop.fill(el(x, -2, 7), x ? T.blue : T.red); pop.restore(); }
  function himra(x, y, h, o = {}) {
    const mouth = o.mouth || 'flat', rase = o.look === 2, t = o.t || 0;
    wrap(x, y, h, () => draw({
      wide: true, ...o, skin: SK, top: NOIR, legs: '#C6D3D6',
      ink: rase ? (a, b) => { const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2; pop.line([[mx - 10, my - 9], [mx + 2, my - 2], [mx + 11, my - 10]], 5, { taper: 0 }); pop.line([[mx - 9, my + 6], [mx + 3, my + 11], [mx + 11, my + 3]], 5, { taper: 0 }); } : null,
      torso: () => {
        for (const s of [-1, 1]) { const p = [[s * 74, -205], [s * 44, -222], [s * 40, -196], [s * 58, -170]]; paint(p, SK); pop.line([[s * 42, -220], [s * 40, -196], [s * 58, -168]], 6, { taper: 0 }); }
        body(rectPts(-27, -258, 54, 50), SK, 8); paint(rectPts(-60, -104, 120, 14), T.white); pop.black(rectPts(-62, -92, 124, 6));
        const c = el(0, -222, 40, rase ? 66 : 56, .12, Math.PI - .12); pop.line(c, rase ? 28 : 20, { taper: 0, weight: 0 }); pop.fill(pop.ribbon(c, rase ? 16 : 10, { taper: .001, tmin: 1 }), T.white);
        if (rase) { for (let k = 1; k < 9; k++) { const q = c[k * 4 + 2]; q && pop.black(el(q[0], q[1], 4)); } body(el(0, -152, 21, 24), T.white, 8); paint(el(0, -152, 9, 11), T.yellow); } else body(el(0, -164, 15), T.white, 7);
      },
    }, () => {
      const sw = k => Math.sin(t * 5 + k) * 7 + (o.sway || 0);
      if (!rase) for (const s of [-1, 1]) for (let k = 3; k >= 0; k--) { const x0 = s * (40 + k * 11), L = 118 - k * 10; limb([[x0, -30], [s * (62 + k * 13), 30], [s * (62 + k * 15) + sw(k), L]], 15, k % 2 ? LOCK : '#6B3819'); }
      for (const s of [-1, 1]) if (rase) body(el(s * 71, 4, 14, 20), SK, 8);
      const f = el(0, 0, 70, 82); body(f, SK, 10);
      pop.save(); pop.clip(f);
      pop.black([[-80, 22], [-61, 24], [-46, 44], [-28, 52], [-24, 30], [24, 30], [28, 52], [46, 44], [61, 24], [80, 22], [80, 90], [-80, 90]]); paint(el(0, 41, 25, 14), SK);
      pop.restore();
      if (mouth === 'smile') { const m = [...el(0, 38, 24, 16, 0, Math.PI), [24, 38]]; pop.black(el(0, 43, 28, 17)); pop.fill(m, T.white); }
      else if (mouth === 'open') { pop.black(el(0, 44, 21, 19)); pop.fill(el(0, 48, 14, 11), T.red); pop.fill(rectPts(-12, 30, 24, 7), T.white); }
      else { paint(el(0, 42, 20, 8), '#8C5347'); pop.line([[-18, 42], [18, 42]], 4, { taper: 0 }); }
      paint([[-10, 8], [0, -6], [10, 8], [8, 17], [-8, 17]], SK2);
      if (rase) { pop.fill(el(-32, -56, 15, 7), T.white); for (const s of [-1, 1]) { pop.fill(el(s * 29, -10, 13, 9), T.white); pop.black(el(s * 27, -9, 7)); pop.line([[s * 46, -27], [s * 14, -24]], 10, { taper: .2 }); pop.black([[s * 45, -20], [s * 13, -20], [s * 13, -13], [s * 45, -13]]); } }
      else {
        for (const s of [-1, 1]) { const g = [[s * 6, -22], [s * 64, -24], [s * 62, 2], [s * 44, 11], [s * 18, 9], [s * 6, -4]]; pop.black(g); pop.fill([[s * 34 - 14, -15], [s * 34 - 4, -15], [s * 34 - 14, 1], [s * 34 - 20, 1]], { b: .35 }); }
        pop.black(rectPts(-74, -24, 148, 8));
        body([...el(0, -40, 76, 62, Math.PI, TAU), [76, -30], [-76, -30]], T.white, 10); pop.line([[-72, -48], [0, -42], [72, -48]], 6, { taper: 0 });
      }
      if (o.crown) crown(rase ? -70 : -92 - (o.crownY || 0), .95);
    }));
  }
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
  // Burna Boy, d'après son show NFL à Paris : bonnet rouge, locks, lunettes, barbe, blouson bordeaux
  function burna(x, y, h, o = {}) {
    const mouth = o.mouth || 'flat', t = o.t || 0, S1 = '#5B3828', S2 = '#3A2218', BD = '#64202E', PT = '#96474F', RG = '#D3214B', LK = '#1C1413', B = '#15100F';
    wrap(x, y, h, () => draw({ wide: true, shoes: '#2A2A2E', ...o, skin: S1, sleeve: BD, fore: BD, top: BD, legs: PT,
      torso: () => { body(rectPts(-25, -256, 50, 46), S1, 8); body([[-52, -222], [-20, -236], [0, -206], [20, -236], [52, -222], [30, -196], [-30, -196]], BD, 7); pop.line([[0, -204], [0, -96]], 6, { taper: 0 }); for (const s of [-1, 1]) pop.line([[s * 22, -172], [s * 56, -178]], 5, { taper: 0 }); body(rectPts(-64, -104, 128, 14), '#451521', 6); },
    }, () => {
      const sw = k => Math.sin(t * 5 + k) * 7;
      for (const s of [-1, 1]) for (let k = 2; k >= 0; k--) { const L = 112 - k * 12; limb([[s * (46 + k * 10), -20], [s * (64 + k * 11), 36], [s * (62 + k * 14) + sw(k), L]], 14, k % 2 ? '#3B2820' : LK); }
      const f = el(0, 0, 70, 82); body(f, S1, 10);
      pop.save(); pop.clip(f); paint([[-80, 4], [-60, 8], [-50, 32], [-28, 26], [0, 20], [28, 26], [50, 32], [60, 8], [80, 4], [80, 90], [-80, 90]], B); pop.restore(); pop.outline(f, 10, { closed: true, weight: 0 });
      if (mouth === 'smile') { pop.fill([...el(0, 36, 26, 17, 0, Math.PI), [26, 36]], T.white); }
      else if (mouth === 'open') { pop.fill(el(0, 45, 17, 15), T.red); pop.fill(rectPts(-12, 31, 24, 7), T.white); }
      else paint(mouth === 'sad' ? el(0, 48, 22, 9, Math.PI, TAU) : el(0, 42, 20, 7), '#9A5A50');
      paint([[-10, 6], [0, -8], [10, 6], [8, 15], [-8, 15]], S2);
      pop.black([[-74, -26], [74, -26], [66, -2], [44, 8], [14, 4], [0, -8], [-14, 4], [-44, 8], [-66, -2]]); for (const s of [-1, 1]) pop.fill([[s * 36 - 14, -18], [s * 36 - 2, -18], [s * 36 - 12, -3], [s * 36 - 20, -4]], { b: .4 });
      body([...el(0, -40, 77, 64, Math.PI, TAU), [78, -26], [-78, -26]], RG, 10); pop.line([[-74, -46], [0, -40], [74, -46]], 6, { taper: 0 });
    }));
  }
  // chanteuse : coiffure et tenue au choix
  function diva(x, y, h, o = {}) {
    const hair = o.hair || '#1E1512', skin = o.skin || '#A56B43', top = o.top || T.yellow, t = o.t || 0;
    wrap(x, y, h, () => draw({ seed: 2.2, ...o, skin, sleeve: skin, fore: skin, top, legs: o.bas || skin }, () => {
      const w = Math.sin(t * 6) * 6; body([[-60, -76], [-92, -20], [-84, 30], [-106 + w, 80], [-88 + w, 128], [-40, 104], [40, 104], [88 + w, 128], [106 + w, 80], [84, 30], [92, -20], [60, -76], [0, -98]], hair, 9);
      const f = el(0, 2, 62, 74); body(f, skin, 9); pop.save(); pop.clip(f); paint([[-80, -90], [80, -90], [80, -16], [40, -46], [6, -58], [-40, -40], [-80, -10]], hair); pop.restore(); pop.outline(f, 9, { closed: true, weight: 0 });
      for (const s of [-1, 1]) for (let k = 0; k < 3; k++) pop.line([[s * (14 + k * 14), -86 + k * 7], [s * (68 + k * 5), -30 + k * 6], [s * (66 + k * 7), 40], [s * (60 + k * 13) + w, 104]], 5, { taper: .3 });
      for (const s of [-1, 1]) { pop.black(el(s * 24, -2, 8, 11)); pop.line([[s * 34, -10], [s * 42, -16]], 5, { taper: 0 }); pop.line([[s * 38, -28], [s * 14, -26]], 6, { taper: .2 }); }
      if (o.mouth === 'open') { pop.black(el(0, 42, 19, 17)); pop.fill(el(0, 46, 12, 9), T.red); } else { pop.black([...el(0, 34, 26, 17, 0, Math.PI), [26, 34]]); pop.fill([...el(0, 35, 20, 10, 0, Math.PI), [20, 35]], T.white); }
    }));
  }
  return { burna, diva, fan, vass };
}
