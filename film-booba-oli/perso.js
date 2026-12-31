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
    loupe: [[-98, -115], [120, -180]], wave: [[-98, -115], [118, -345]], shout: [[-60, -262], [118, -330]],
  };
  const elbow = (s, h, side) => [(s[0] + h[0]) / 2 + side * (h[1] < -200 ? 30 : 18), (s[1] + h[1]) / 2 + 14];
  function draw(o, head) {
    const { pose = 'idle', t = 0, skin, sleeve, top, legs, shoes = T.white, jump = 0 } = o, bob = Math.sin(t * 6 + (o.seed || 0)) * 4;
    pop.save(); pop.translate(0, -jump);
    for (const s of [-1, 1]) { limb([[s * 26, -105], [s * 32, -26]], 36, legs); body([...el(s * 42, -14, 38, 20, Math.PI, TAU), [s * 42 + 38, 2], [s * 42 - 38, 2]], shoes, 8); }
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
  // l'artiste : crâne rasé, barbe, lunettes noires, chaîne dorée, débardeur blanc
  const SK = '#B07448', SK2 = '#8A5733';
  function booba(x, y, h, o = {}) {
    const mouth = o.mouth || 'flat';
    wrap(x, y, h, () => draw({
      ...o, skin: SK, top: T.white, legs: T.blue,
      ink: (a, b) => { const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2; pop.line([[mx - 10, my - 9], [mx + 2, my - 2], [mx + 11, my - 10]], 5, { taper: 0 }); pop.line([[mx - 9, my + 6], [mx + 3, my + 11], [mx + 11, my + 3]], 5, { taper: 0 }); },
      torso: () => {
        for (const s of [-1, 1]) { const p = [[s * 74, -205], [s * 44, -222], [s * 40, -196], [s * 58, -170]]; paint(p, SK); pop.line([[s * 42, -220], [s * 40, -196], [s * 58, -168]], 6, { taper: 0 }); }
        const c = el(0, -222, 40, 56, .12, Math.PI - .12); pop.line(c, 22, { taper: 0, weight: 0 }); pop.fill(pop.ribbon(c, 12, { taper: .001, tmin: 1 }), T.yellow); body(el(0, -164, 15), T.yellow, 7);
      },
    }, () => {
      for (const s of [-1, 1]) body(el(s * 72, 4, 14, 20), SK, 8);
      const f = el(0, 0, 72, 82); body(f, SK, 10);
      pop.save(); pop.clip(f);
      paint([...el(0, -30, 80, 60, Math.PI, TAU), [56, -34], [40, -42], [-40, -42], [-56, -34]], '#3B2A20');         // cheveux ras
      pop.black([[-80, -6], [-60, 0], [-54, 26], [-34, 24], [0, 18], [34, 24], [54, 26], [60, 0], [80, -6], [80, 90], [-80, 90]]);
      pop.restore();
      pop.fill(el(-34, -52, 14, 6), T.white);
      if (mouth === 'smile') { const m = [...el(0, 38, 27, 17, 0, Math.PI), [27, 38]]; pop.fill(m, T.white); }
      else if (mouth === 'open') { pop.fill(el(0, 44, 17, 15), T.red); pop.fill(rectPts(-12, 31, 24, 7), T.white); }
      else { paint(mouth === 'sad' ? el(0, 48, 22, 9, Math.PI, TAU) : el(0, 42, 20, 7), SK2); }
      paint([[-9, 4], [0, -8], [9, 4], [7, 14], [-7, 14]], SK2);
      for (const s of [-1, 1]) { const g = [[s * 8, -22], [s * 62, -24], [s * 60, 2], [s * 44, 12], [s * 18, 10], [s * 8, -4]]; pop.black(g); pop.fill([[s * 34 - 14, -15], [s * 34 - 4, -15], [s * 34 - 14, 2], [s * 34 - 20, 2]], { b: .35 }); }
      pop.black(rectPts(-74, -24, 148, 9));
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
  // Oli : casquette beige, barbe courte, sweat noir à capuche. nu = Bigflo (sans casquette, cheveux bruns, sweat rouge)
  function oli(x, y, h, o = {}) {
    const mouth = o.mouth || 'flat', S1 = '#DDA67C', S2 = '#B57B55', BE = '#CDBf9F', BE2 = '#9C8E70', H1 = '#25252E', BR = '#2B1D17', big = o.bigflo;
    const top = big ? T.red : H1;
    wrap(x, y, h, () => draw({ seed: 1.3, ...o, skin: S1, top, sleeve: top, fore: top, legs: big ? T.blue : '#5B6B7E',
      torso: () => { body(rectPts(-25, -256, 50, 46), S1, 8); body([[-58, -226], [-30, -204], [0, -190], [30, -204], [58, -226], [44, -190], [0, -168], [-44, -190]], top, 7); for (const s of [-1, 1]) pop.line([[s * 14, -186], [s * 17, -138]], 7, { taper: 0 }); for (const s of [-1, 1]) pop.fill(pop.ribbon([[s * 14, -186], [s * 17, -140]], 4, { taper: .001, tmin: 1 }), T.white); },
    }, () => {
      for (const s of [-1, 1]) body(el(s * 71, 6, 14, 20), S1, 8);
      const f = el(0, 0, 71, 82); body(f, S1, 10);
      pop.save(); pop.clip(f); if (!big) paint([[-80, 0], [-62, 4], [-54, 28], [-34, 27], [0, 21], [34, 27], [54, 28], [62, 4], [80, 0], [80, 90], [-80, 90]], BR); else paint(rectPts(-80, -90, 160, 46), BR); pop.restore(); pop.outline(f, 10, { closed: true, weight: 0 });
      if (mouth === 'smile') { pop.black(el(0, 40, 29, 17)); pop.fill([...el(0, 37, 25, 15, 0, Math.PI), [25, 37]], T.white); }
      else if (mouth === 'open') { pop.black(el(0, 44, 21, 19)); pop.fill(el(0, 48, 14, 11), T.red); pop.fill(rectPts(-12, 30, 24, 7), T.white); }
      else { paint(el(0, 42, 20, 7), '#B8685C'); pop.line([[-18, 42], [18, 42]], 4, { taper: 0 }); }
      paint([[-9, 6], [0, -8], [9, 6], [7, 15], [-7, 15]], S2);
      for (const s of [-1, 1]) { pop.fill(el(s * 29, -8, 13, 10), T.white); pop.black(el(s * 27 + (o.look || 0), -7, 7)); pop.line([[s * 47, -24], [s * 14, -22]], 9, { taper: .2 }); }
      if (big) body([...el(0, -44, 74, 50, Math.PI, TAU), [60, -40], [20, -52], [-20, -46], [-60, -36]], BR, 9);
      else { body([...el(0, -34, 77, 66, Math.PI, TAU), [77, -30], [-77, -30]], BE, 10); pop.line([[0, -98], [0, -50]], 5, { taper: 0 }); body([[-70, -42], [70, -42], [98, -24], [60, -20], [0, -24], [-60, -20], [-98, -24]], BE2, 9); pop.fill(el(0, -66, 9, 9), T.white); }
    }));
  }
  return { booba, oli, fan, vass };
}
