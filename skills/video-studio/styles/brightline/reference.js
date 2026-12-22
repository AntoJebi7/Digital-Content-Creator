{
  // ---------- Brightline: a template-based promo on a modern white system ----------
  // Real footage and photos, white pages and white cards with soft two-layer shadows, one accent colour, small line icons
  // drawn on, numbers that count and charts that grow. Everything the user edits lives in CONFIG: fonts, brand, palette,
  // music, voiceover cues and the SCENE LIST. Each scene names a template and the transition it enters with
  // ('wipe', 'push', 'fade', 'rise'); the template catalogue and each template's fields are in style.md.
  // Scene starts come from CONFIG.cues (from the voiceover), media from window.MEDIA (assemble.py --media DIR).
  // Every frame is a pure function of t.
  const CONFIG = {
    // fonts and look: Brightline is Inter with heavy, tightly tracked titles; swap these for a brand's own Google Fonts
    type: { head: 'Inter', body: 'Inter', titleWeight: 800, lightWeight: 500, titleTrack: -0.032 },
    look: { kickerDot: true },
    brand: {
      name: 'BRAND NAME Realty', wordmark: 'BRAND NAME', sub: 'REALTY', est: 'EST. 2008', tagline: 'Local experts. Real results.',
      logo: null,   // window.MEDIA name of a logo image; null draws the placeholder mark
      lanes: ['Buying', 'Selling', 'New homes', 'Valuations'], phone: '(555) 010-2026', web: 'example.com',
      legal: 'BRAND NAME Realty LLC', fair: 'Equal Housing Opportunity', note: '',
    },
    palette: {
      bg: '#FFFFFF', bg2: '#F4F6F9', ink: '#0B1220', ink2: '#2B3546', mute: '#3A4556', line: '#E4E7EC', track: '#EDF0F4',
      accent: '#2457F5', accentSoft: '#C9D6FD', accentTint: '#ECF1FF', bench: '#B4BCC8', ok: '#12B76A',
      surface: '#F4F6F9', surface2: '#ECEFF3', text: '#2B3546', tint: '#ECF1FF', dot: '#9AA3B0',
      partnerInk: '#0B1220', partnerAccent: '#12B76A', partnerTint: '#E8F7F0',   // a sister company's own colours, used only in its scene
    },
    music: {
      bpm: 96, gain: 0.34,
      intro: [['G3', 'B3', 'D4', 'F#4'], ['A3', 'C#4', 'E4', 'A4']],
      body: [['D3', 'F#3', 'A3', 'C#4'], ['B2', 'D3', 'F#3', 'A3'], ['G2', 'B2', 'D3', 'F#3'], ['A2', 'C#3', 'E3', 'G3']],
      outro: [['G3', 'B3', 'D4', 'F#4'], ['D3', 'F#3', 'A3', 'D4']],
    },
    // scene start times in seconds (from the voiceover) and the total length; scene i runs cues[i] .. cues[i+1]
    cues: [0, 3.34, 6.78, 10.06, 14.9, 19.15, 24.7, 27.62], end: 32.4,
    voOffset: 0.5,   // the voiceover file starts this many seconds into the video
    voName: 'voiceover',   // window.MEDIA[voName] is the voiceover audio, played in sync by the player
    scenes: [
      { template: 'hook', clip: 'clip_hook', clipIn: 0.2, photo: 'hero_home', kb: { z: [1.12, 1.0], f: [[0.5, 0.52], [0.5, 0.5]] },
        vo: 'The right home changes everything.', kicker: 'BRAND NAME REALTY', lines: ['Find the home', 'that fits', 'your life.'] },
      { template: 'brand', in: 'wipe', vo: "Since 2008, we've helped families find theirs." },
      { template: 'lowerThird', in: 'push', clip: 'clip_team', clipIn: 0.8, vkb: { z: [1.13, 1.17], f: [[0.55, 0.64], [0.56, 0.64]] }, photo: 'team', kb: { z: [1.0, 1.08], f: [[0.56, 0.3], [0.58, 0.3]] },
        vo: '24 local agents who know every street.', kicker: 'MEET THE TEAM', title: '24 local agents',
        sub: 'who know every street, school and market', chips: ['Buying', 'Selling', 'Relocation', 'Valuations'] },
      { template: 'statChart', in: 'wipe', vo: 'More than 1,000 homes sold in five years and growing every year.',
        kicker: 'HOMES SOLD', counterSub: 'homes sold in the last five years', chartTitle: 'Homes sold per year',
        series: [['2021', 168], ['2022', 192], ['2023', 205], ['2024', 231], ['2025', 264]], note: 'Sample data for illustration' },
      { template: 'compare', in: 'push', clip: 'clip_consult', clipIn: 0.3, photo: 'consult', kb: { z: [1.04, 1.12], f: [[0.44, 0.45], [0.46, 0.45]] },
        vo: 'Our listings sell in 18 days. The market takes 41.', kicker: 'DAYS ON MARKET', lines: ['Sold in less than', 'half the time.'], unit: 'days',
        rows: [{ label: 'Our listings', value: 18, ours: true }, { label: 'Area median', value: 41 }],
        caption: 'Personal guidance, start to finish', note: 'Sample data · median days on market, 2025' },
      { template: 'heroStat', in: 'fade', clip: 'clip_keys', clipIn: 0.05, rate: 0.9, photo: 'keys_family', kb: { z: [1.03, 1.12], f: [[0.5, 0.4], [0.5, 0.4]] },
        vo: "That's $612 million in sales, at over 99% of asking price.",
        main: { kicker: 'SALES VOLUME', prefix: '$', value: 612, suffix: 'M', label: 'in homes sold since 2021' },
        side: { kicker: 'SALE-TO-LIST', from: 90, value: 99.2, decimals: 1, suffix: '%', label: 'of asking price, on average' } },
      { template: 'cards', in: 'wipe', vo: 'Every home, handled with the same care.', kicker: 'RECENTLY SOLD', title: 'Every home, handled with care.',
        cards: [
          { clip: 'clip_card1', clipIn: 1.0, photo: 'craftsman', price: 845000, beds: 4, baths: 3, sqft: 2450, tag: 'Sold in 12 days' },
          { clip: 'clip_card2', clipIn: 1.0, photo: 'living', price: 1260000, beds: 5, baths: 4, sqft: 3800, tag: 'Sold over asking' },
          { clip: 'clip_card3', clipIn: 0.5, photo: 'kitchen', price: 695000, beds: 3, baths: 2, sqft: 1900, tag: 'Sold in 9 days' },
        ] },
      { template: 'cta', in: 'rise', photo: 'agent_headshot', vo: 'Thinking of selling? Book your free home valuation today.',
        kicker: 'FREE HOME VALUATION', lines: ['Thinking of', 'selling?'], sub: 'Book your free home valuation today.',
        caption: 'Talk to a local expert', button: 'Call (555) 010-2026', web: 'or visit example.com' },
    ],
  };

  // ---------- basics ----------
  const P = CONFIG.palette, B = CONFIG.brand;
  const MX = 72;
  const TAU = Math.PI * 2, cl = H.clamp, lerp = H.lerp;
  const seg = (t, a, b) => cl((t - a) / (b - a));
  const eQuint = (u) => 1 - Math.pow(1 - cl(u), 5);
  const eInCubic = (u) => Math.pow(cl(u), 3);
  const eIO = (u) => H.ease.inOut(cl(u));
  const eBack = (u, s = 1.25) => { u = cl(u); return u >= 1 ? 1 : 1 + (s + 1) * Math.pow(u - 1, 3) + s * Math.pow(u - 1, 2); };
  const countE = (u) => 1 - Math.pow(1 - cl(u), 3.2);
  const TY = CONFIG.type, LOOK = CONFIG.look || {};
  const HEAD = `"${TY.head}", sans-serif`, BODY = `"${TY.body}", sans-serif`, TW = TY.titleWeight, LW = TY.lightWeight, TT = TY.titleTrack;
  const FT = (w, px) => `${w} ${px}px ${HEAD}`;
  const FB = (w, px) => `${w} ${px}px ${BODY}`;
  const F = FB;
  const fmtInt = (v) => Math.round(v).toLocaleString('en-US');
  const money = (v) => '$' + fmtInt(v);
  const LAY = {};
  function lay(name) {
    let c = LAY[name];
    if (!c) c = LAY[name] = H.layer(1280, 720);
    const x = c.getContext('2d');
    x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.filter = 'none';
    x.clearRect(0, 0, 1280, 720);
    return c;
  }
  const SC = CONFIG.scenes.map((s, i) => Object.assign({ i, t0: CONFIG.cues[i], t1: i + 1 < CONFIG.cues.length ? CONFIG.cues[i + 1] : CONFIG.end }, s));
  SC.forEach((s, i) => { s.dur = s.t1 - s.t0; const nx = SC[i + 1]; s.exit = !!nx && (nx.in === 'wipe' || nx.in === 'fade'); });
  const DUR = CONFIG.end;
  const TR = { wipe: 0.8, push: 0.7, fade: 0.7, rise: 0.7 };

  // ---------- drawing helpers ----------
  function rr(c, x, y, w, h, r) {
    r = Math.max(0, Math.min(r, w / 2, h / 2));
    c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath();
  }
  function txt(c, s, x, y, font, color, align, ls) {
    c.font = font; c.fillStyle = color; c.textAlign = align || 'left'; c.textBaseline = 'alphabetic';
    c.letterSpacing = (ls || 0) + 'px'; c.fillText(s, x, y); c.letterSpacing = '0px';
  }
  function tw(c, s, font, ls) { c.font = font; c.letterSpacing = (ls || 0) + 'px'; const w = c.measureText(s).width; c.letterSpacing = '0px'; return w; }
  // title words rise one by one out of a line mask
  function riseWords(c, text, x, y, font, px, color, lt, t0, o) {
    o = o || {};
    const st = o.stagger == null ? 0.06 : o.stagger, d = o.dur || 0.8, ls = o.ls || 0;
    c.save(); c.font = font; c.letterSpacing = ls + 'px';
    const words = text.split(' '), sp = c.measureText(' ').width, ws = words.map((w) => c.measureText(w).width);
    const total = ws.reduce((a, b) => a + b, 0) + sp * (words.length - 1);
    let xx = o.align === 'center' ? x - total / 2 : o.align === 'right' ? x - total : x;
    c.beginPath(); c.rect(xx - 16, y - px * 1.12, total + 32, px * 1.5); c.clip();
    c.fillStyle = color; c.textAlign = 'left'; c.textBaseline = 'alphabetic';
    words.forEach((w, i) => {
      const u = seg(lt, t0 + i * st, t0 + i * st + d);
      if (u > 0) { const e = eQuint(u); c.save(); c.globalAlpha *= cl(u * 2.2); c.fillText(w, xx, y + (1 - e) * px * 0.95); c.restore(); }
      xx += ws[i] + sp;
    });
    c.restore();
  }
  function fadeUp(c, s, x, y, font, color, u, align, ls) {
    if (u <= 0) return;
    const e = eQuint(u); c.save(); c.globalAlpha *= cl(u * 1.8);
    txt(c, s, x, y + (1 - e) * 14, font, color, align, ls); c.restore();
  }
  // numbers: fixed-width digits while counting, natural spacing once settled
  function num(c, s, x, y, font, color, align, settled, ls) {
    ls = ls || 0; c.font = font; c.letterSpacing = '0px';
    let dw = 0; for (const d of '0123456789') dw = Math.max(dw, c.measureText(d).width);
    const adv = (ch) => (!settled && ch >= '0' && ch <= '9' ? dw : c.measureText(ch).width);
    let w = 0; for (const ch of s) w += adv(ch) + ls; w -= ls;
    let xx = align === 'right' ? x - w : align === 'center' ? x - w / 2 : x;
    c.fillStyle = color; c.textAlign = 'center'; c.textBaseline = 'alphabetic';
    for (const ch of s) { const a = adv(ch); c.fillText(ch, xx + a / 2, y); xx += a + ls; }
    return w;
  }
  const numL = (c, s, x, y, px, weight, color, align, ls, settled) => num(c, s, x, y, F(weight, px), color, align, settled, ls);
  const riseW = (c, text, x, y, px, weight, color, lt, t0, o) => riseWords(c, text, x, y, F(weight, px), px, color, lt, t0, o);
  // kicker with an accent dot; letters track in from wide
  function kickerDot(c, s, x, y, u, color, align) {
    if (u <= 0) return;
    const e = eQuint(u), ls = lerp(9, 2.5, e);
    c.save(); c.globalAlpha *= cl(u * 1.8);
    if (align === 'center') { txt(c, s, x, y, F(700, 20), color || P.accent, 'center', ls); c.restore(); return; }
    c.fillStyle = color || P.accent; c.beginPath(); c.arc(x + 4, y - 7, 4 * e, 0, TAU); c.fill();
    txt(c, s, x + 16, y, F(700, 20), color || P.accent, 'left', ls); c.restore();
  }
  // the brand's one card shadow (a hairline plus a soft lift); k scales it over footage
  function card(c, x, y, w, h, r, fill, k) {
    k = k == null ? 1 : k;
    c.save(); c.shadowColor = `rgba(16,26,43,${0.1 * k})`; c.shadowBlur = 32; c.shadowOffsetY = 12;
    rr(c, x, y, w, h, r); c.fillStyle = fill || P.bg; c.fill(); c.restore();
    c.save(); c.shadowColor = `rgba(16,26,43,${0.08 * k})`; c.shadowBlur = 3; c.shadowOffsetY = 1;
    rr(c, x, y, w, h, r); c.fillStyle = fill || P.bg; c.fill(); c.restore();
  }
  function numW(c, s, px, weight, ls) {
    ls = ls || 0; c.font = F(weight, px); c.letterSpacing = '0px';
    let dw = 0; for (const d of '0123456789') dw = Math.max(dw, c.measureText(d).width);
    let w = 0; for (const ch of s) w += (ch >= '0' && ch <= '9' ? dw : c.measureText(ch).width) + ls; return w - ls;
  }
  function pill(c, x, y, w, h, fill) { rr(c, x, y, w, h, h / 2); c.fillStyle = fill; c.fill(); }
  function footnote(c, s, x, y, color) { txt(c, s, x, y, F(500, 18), color || P.mute, 'left'); }
  function vgrad(c, x, y0, y1, w, a0, a1) {
    const g = c.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, `rgba(11,18,32,${a0})`); g.addColorStop(1, `rgba(11,18,32,${a1})`);
    c.fillStyle = g; c.fillRect(x, y0, w, y1 - y0);
  }
  // the placeholder brand mark: a blue rounded square with a white house line; prog draws it on
  function mark(c, x, y, size, prog, inv) {
    const sq = eBack(seg(prog, 0, 0.45), 1.4), dr = seg(prog, 0.3, 1);
    if (sq <= 0) return;
    c.save(); c.translate(x, y); c.scale(sq, sq);
    rr(c, -size / 2, -size / 2, size, size, size * 0.26); c.fillStyle = inv ? P.bg : P.accent; c.fill();
    const k = size / 100; c.lineCap = 'round'; c.lineJoin = 'round'; c.lineWidth = 8 * k; c.strokeStyle = inv ? P.accent : P.bg;
    const roof = [[-28, 2], [0, -24], [28, 2]], body = [[-19, -6], [-19, 26], [19, 26], [19, -6]];
    polyOn(c, roof.map(([a, b]) => [a * k, b * k]), seg(dr, 0, 0.5));
    polyOn(c, body.map(([a, b]) => [a * k, b * k]), seg(dr, 0.35, 1));
    c.restore();
  }
  function polyOn(c, pts, prog) {
    if (prog <= 0) return;
    let total = 0; const L = [];
    for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push(d); total += d; }
    let left = total * cl(prog);
    c.beginPath(); c.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < pts.length && left > 0; i++) {
      const d = L[i - 1], k = Math.min(1, left / d);
      c.lineTo(lerp(pts[i - 1][0], pts[i][0], k), lerp(pts[i - 1][1], pts[i][1], k)); left -= d;
    }
    c.stroke();
  }
  function accentBar(c, x, y, u, color, align) {
    const e = eQuint(u); if (e <= 0) return;
    const w = 56 * e; c.fillStyle = color || P.accent;
    rr(c, align === 'center' ? x - w / 2 : x, y, w, 4, 2); c.fill();
  }
  // kicker, title lines, accent bar and an optional sub; returns the times it used
  function titleBlock(c, s, x, y, lt, t0, o) {
    o = o || {};
    const px = o.px || 52, lh = o.lh || 60, col = o.color || P.ink, acc = o.accent || P.accent, al = o.align || 'left';
    if (s.kicker) {
      if (LOOK.kickerDot && al === 'left') kickerDot(c, s.kicker, x, y, seg(lt, t0, t0 + 0.8), acc);
      else fadeUp(c, s.kicker, x, y, FB(700, 20), acc, seg(lt, t0, t0 + 0.6), al, 0.4);
    }
    const first = y + (s.kicker ? 16 + px * 0.92 : 0), lines = s.lines || [s.title];
    lines.forEach((ln, i) => riseWords(c, ln, x - (al === 'left' ? 2 : 0), first + i * lh, FT(TW, px), px, col, lt, t0 + 0.12 + i * 0.14, { ls: px * TT, align: al }));
    const last = first + (lines.length - 1) * lh, tb = t0 + 0.12 + lines.length * 0.14 + 0.4;
    accentBar(c, x, last + 24, seg(lt, tb, tb + 0.6), acc, al);
    const subs = s.sub ? (Array.isArray(s.sub) ? s.sub : [s.sub]) : [];
    subs.forEach((ln, i) => fadeUp(c, ln, x, last + 70 + i * 32, FB(500, 22), P.text, seg(lt, tb + 0.15 + i * 0.08, tb + 0.75 + i * 0.08), al));
    return { bottom: last + (subs.length ? 70 + (subs.length - 1) * 32 : 28) };
  }
  // ---------- icons: 24 px line glyphs in the Lucide manner, drawn on with a dash ----------
  const ICON_D = {
    wallet: ['M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1', 'M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4'],
    badgeCheck: ['M12 2.5a9.5 9.5 0 1 0 0 19a9.5 9.5 0 1 0 0-19z', 'M8 12.2l2.8 2.8L16.2 9.5'],
    home: ['M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8', 'M3 10a2 2 0 0 1 .709-1.528l7-5.999a2 2 0 0 1 2.582 0l7 5.999A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z'],
    filePen: ['M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z', 'M14 2v6h6', 'M8 13h8', 'M8 17h5'],
    search: ['M11 3a8 8 0 1 0 0 16a8 8 0 1 0 0-16z', 'M21 21l-4.3-4.3'],
    key: ['M7.5 11a4.5 4.5 0 1 0 0 9a4.5 4.5 0 1 0 0-9z', 'M10.7 12.3L20.5 2.5', 'M16.5 6.5l3 3', 'M14 9l2 2'],
    mapPin: ['M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0', 'M12 7a3 3 0 1 0 0 6a3 3 0 1 0 0-6z'],
    phone: ['M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z'],
    globe: ['M12 2a10 10 0 1 0 0 20a10 10 0 1 0 0-20z', 'M2 12h20', 'M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z'],
    hardHat: ['M2 18a1 1 0 0 0 1 1h18a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1H3a1 1 0 0 0-1 1v2z', 'M10 10V5a1 1 0 0 1 1-1h2a1 1 0 0 1 1 1v5', 'M4 15v-3a6 6 0 0 1 6-6', 'M14 6a6 6 0 0 1 6 6v3'],
    calendar: ['M5 4h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z', 'M16 2v4', 'M8 2v4', 'M3 10h18'],
    heart: ['M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7z'],
    check: ['M20 6L9 17l-5-5'],
    building: ['M6 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18z', 'M6 12H4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2', 'M18 9h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-2', 'M10 6h4', 'M10 10h4', 'M10 14h4', 'M10 18h4'],
    eho: ['M2.5 11L12 3.5l9.5 7.5', 'M5 9.2V20.5h14V9.2', 'M8.5 13.2h7', 'M8.5 16.8h7'],
  };
  const ICONS = {};
  for (const k in ICON_D) ICONS[k] = ICON_D[k].map((d) => new Path2D(d));
  function icon(c, name, x, y, size, color, prog, weight) {
    const ps = ICONS[name]; if (!ps) return;
    prog = prog == null ? 1 : prog; if (prog <= 0) return;
    c.save(); c.translate(x, y); c.scale(size / 24, size / 24);
    c.strokeStyle = color; c.lineWidth = weight || 1.6; c.lineCap = 'round'; c.lineJoin = 'round';
    if (prog < 1) { c.setLineDash([70 * prog, 200]); }
    ps.forEach((p) => c.stroke(p));
    c.restore();
  }
  // ---------- media ----------
  const isVid = (m) => !!m && m.tagName === 'VIDEO';
  function media(slot) {
    const M = window.MEDIA || {};
    if (typeof slot === 'string') return M[slot] || null;
    return (slot.clip && M[slot.clip] && M[slot.clip].readyState >= 2 && M[slot.clip]) || M[slot.photo] || null;
  }
  function photo(c, slot, x, y, w, h, kb, u) {
    const im = media(slot), name = typeof slot === 'string' ? slot : (slot.clip || slot.photo);
    if (w <= 1 || h <= 1) return;
    c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
    if (!im) { placeholder(c, name, x, y, w, h); c.restore(); return; }
    if (isVid(im)) kb = (typeof slot === 'object' && slot.vkb) || { z: [1.0, 1.05], f: kb ? kb.f : [[0.5, 0.5], [0.5, 0.5]] };
    kb = kb || { z: [1, 1], f: [[0.5, 0.5], [0.5, 0.5]] };
    const e = H.smooth(0, 1, cl(u)), z = lerp(kb.z[0], kb.z[1], e);
    const fx = lerp(kb.f[0][0], kb.f[1][0], e), fy = lerp(kb.f[0][1], kb.f[1][1], e);
    const iw = im.videoWidth || im.naturalWidth || im.width, ih = im.videoHeight || im.naturalHeight || im.height;
    const s = Math.max(w / iw, h / ih) * z, dw = iw * s, dh = ih * s;
    let ox = x + w / 2 - fx * dw, oy = y + h / 2 - fy * dh;
    ox = Math.min(x, Math.max(x + w - dw, ox)); oy = Math.min(y, Math.max(y + h - dh, oy));
    c.imageSmoothingQuality = 'high'; c.drawImage(im, ox, oy, dw, dh);
    c.restore();
  }
  function placeholder(c, name, x, y, w, h) {
    c.fillStyle = P.surface2; c.fillRect(x, y, w, h);
    txt(c, 'MEDIA SLOT', x + w / 2, y + h / 2 - 6, FB(700, 20), P.mute, 'center', 3);
    txt(c, name || '', x + w / 2, y + h / 2 + 24, FB(500, 18), P.mute, 'center');
  }
  // a logo or other fixed image, drawn at height h (never recoloured or stretched)
  function logoImg(c, name, cx, top, h, align) {
    const im = (window.MEDIA || {})[name];
    if (!im) { placeholder(c, name, cx - h / 2, top, h, h); return h; }
    const iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height, w = h * iw / ih;
    c.imageSmoothingQuality = 'high'; c.drawImage(im, align === 'left' ? cx : cx - w / 2, top, w, h);
    return w;
  }
  function brandMark(c, cx, top, h) {
    if (B.logo && (window.MEDIA || {})[B.logo]) { logoImg(c, B.logo, cx, top, h); return; }
    mark(c, cx, top + h * 0.3, h * 0.5, 1);
    txt(c, B.wordmark, cx, top + h * 0.82, F(800, Math.round(h * 0.2)), P.ink, 'center', -1);
    txt(c, B.sub, cx + 3, top + h * 0.98, F(600, Math.round(h * 0.08)), P.ink2, 'center', 5);
  }
  const kbU = (s, lt) => (lt + 0.6) / (s.dur + 1.2);
  // a panel of media that opens from its right edge
  function openPanel(c, s, slot, X, Y, W, Hh, lt, a, b, kb) {
    const e = eQuint(seg(lt, a, b)), w = W * e;
    if (w <= 1) return;
    c.save(); rr(c, X + W - w, Y, w, Hh, 8); c.clip(); photo(c, slot, X, Y, W, Hh, kb, kbU(s, lt)); c.restore();
  }

  // ---------- templates ----------
  const T = {};

  // HOOK: the skyline fills the frame, then a white panel slides in and the clip re-frames beside it
  T.hook = {
    ev: { panel: [0.25, 1.05], head: 0.75 },
    bg(c, s, lt) {
      const ev = this.ev, PW = 560, e = eQuint(seg(lt, ev.panel[0], ev.panel[1])), px = PW * e;
      photo(c, s, px, 0, 1280 - px, 720, s.kb, kbU(s, lt));
      c.fillStyle = P.bg; c.fillRect(0, 0, px, 720);
    },
    fg(c, s, lt) { titleBlock(c, s, MX, 278, lt, this.ev.head, { px: 64, lh: 74 }); },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('whoosh', t + ev.panel[0], { dur: 0.7, gain: 0.22 });
      k.play('tock', t + ev.head + 0.3, { f: 660, gain: 0.14 });
    },
  };

  // BRAND LOGO: the logo settles in, the accent bar draws, the tagline rises and the service lanes follow
  T.brandLogo = {
    ev: { logo: 0.05, bar: 0.55, tag: 0.75, lanes: 1.45, gap: 0.12 },
    bg(c) { c.fillStyle = P.bg; c.fillRect(0, 0, 1280, 720); },
    fg(c, s, lt) {
      const ev = this.ev, u = seg(lt, ev.logo, ev.logo + 0.9), e = eQuint(u);
      if (u > 0) {
        c.save(); c.globalAlpha *= cl(u * 1.6); c.translate(640, 250); const sc = lerp(0.92, 1, e); c.scale(sc, sc);
        brandMark(c, 0, -86, 172); c.restore();
      }
      accentBar(c, 640, 374, seg(lt, ev.bar, ev.bar + 0.6), P.accent, 'center');
      riseWords(c, B.tagline, 640, 452, FT(LW, 46), 46, P.ink, lt, ev.tag, { align: 'center', ls: 46 * TT * 0.5 });
      const f = FB(600, 17), ls = 2.2, sep = 36;
      const ws = B.lanes.map((l) => tw(c, l.toUpperCase(), f, ls)), total = ws.reduce((a, b) => a + b, 0) + sep * (ws.length - 1);
      let x = 640 - total / 2;
      B.lanes.forEach((l, i) => {
        const ul = seg(lt, ev.lanes + i * ev.gap, ev.lanes + i * ev.gap + 0.6);
        fadeUp(c, l.toUpperCase(), x, 534, f, P.text, ul, 'left', ls);
        if (i < B.lanes.length - 1 && ul > 0) { c.save(); c.globalAlpha *= cl(ul * 2); c.fillStyle = P.dot; c.beginPath(); c.arc(x + ws[i] + sep / 2, 528, 2.5, 0, TAU); c.fill(); c.restore(); }
        x += ws[i] + sep;
      });
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('ding', t + ev.logo + 0.35, { f: 'F5', gain: 0.24 });
      k.play('stroke', t + ev.bar, { material: 'pen', dur: 0.4, gain: 0.2 });
      B.lanes.forEach((_, i) => k.play('tock', t + ev.lanes + i * ev.gap + 0.1, { f: 620 + i * 70, gain: 0.1 }));
    },
  };

  // MOSAIC: three media tiles open in turn beside the title, each with a label chip
  T.mosaic = {
    ev: { head: 0.2, tiles: 0.1, gap: 0.16, label: 0.6 },
    R: [[584, 72, 304, 576], [904, 72, 304, 280], [904, 368, 304, 280]],
    // the tiles live in the background so they stay on screen through the outgoing wipe
    bg(c, s, lt) {
      const ev = this.ev;
      c.fillStyle = P.bg; c.fillRect(0, 0, 1280, 720);
      s.tiles.forEach((d, i) => {
        const [x, y, w, h] = this.R[i], u = seg(lt, ev.tiles + i * ev.gap, ev.tiles + i * ev.gap + 1.0), e = eQuint(u);
        if (u <= 0) return;
        const vh = h * e, z = lerp(1.16, 1.03, e) + 0.05 * seg(lt, 0, s.dur + 0.6);
        c.save(); rr(c, x, y + h - vh, w, vh, 8); c.clip();
        photo(c, d, x, y, w, h, { z: [z, z], f: [d.f, d.f] }, 0);
        c.restore();
      });
    },
    fg(c, s, lt) {
      const ev = this.ev;
      titleBlock(c, s, MX, 238, lt, ev.head);
      s.tiles.forEach((d, i) => {
        const [x, y, w, h] = this.R[i];
        const ul = seg(lt, ev.tiles + i * ev.gap + ev.label, ev.tiles + i * ev.gap + ev.label + 0.6);
        if (ul > 0) {
          const f = FB(600, 18), cw = tw(c, d.label, f) + 32, ee = eQuint(ul);
          c.save(); c.globalAlpha *= cl(ul * 2); c.translate(0, (1 - ee) * 10);
          card(c, x + 16, y + h - 16 - 40, cw, 40, 6, P.bg, 0.9);
          txt(c, d.label, x + 32, y + h - 16 - 14, f, P.ink, 'left'); c.restore();
        }
      });
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      s.tiles.forEach((_, i) => {
        k.play('swish', t + ev.tiles + i * ev.gap, { gain: 0.16, dur: 0.22, pan: i ? 0.4 : 0 });
        k.play('pop', t + ev.tiles + i * ev.gap + ev.label + 0.1, { f: 600 + i * 90, gain: 0.14, pan: i ? 0.4 : 0 });
      });
    },
  };

  // STEPS: title and an opening clip panel above a step track; the accent progress line lights each step in turn
  T.steps = {
    ev: { head: 0.15, panel: [0.1, 0.9], track: [0.55, 1.3], nodes: 0.7, gap: 0.08, run: 1.35, runEnd: 0.9 },
    bg(c, s, lt) {
      c.fillStyle = P.bg; c.fillRect(0, 0, 1280, 720);
      openPanel(c, s, s, 720, 96, 488, 312, lt, this.ev.panel[0], this.ev.panel[1], { z: [1.04, 1.04], f: [[0.5, 0.5], [0.5, 0.5]] });
    },
    fg(c, s, lt) {
      const ev = this.ev, n = s.steps.length, Y = 528, R = 34;
      titleBlock(c, s, MX, 188, lt, ev.head);
      const xs = s.steps.map((_, i) => MX + 1136 * (i + 0.5) / n), x0 = xs[0], x1 = xs[n - 1];
      const ut = eQuint(seg(lt, ev.track[0], ev.track[1]));
      if (ut > 0) { c.fillStyle = P.line; rr(c, x0, Y - 1, (x1 - x0) * ut, 2, 1); c.fill(); }
      const p = (n - 1) * eIO(seg(lt, ev.run, s.dur - ev.runEnd));
      if (p > 0) { c.fillStyle = P.accent; rr(c, x0, Y - 1.5, (x1 - x0) * p / (n - 1), 3, 1.5); c.fill(); }
      s.steps.forEach(([ic, label], i) => {
        const u = seg(lt, ev.nodes + i * ev.gap, ev.nodes + i * ev.gap + 0.6);
        if (u <= 0) return;
        const e = eBack(u, 1.4), act = seg(p, i - 0.25, i), ea = eBack(act, 1.8), x = xs[i];
        c.save(); c.globalAlpha *= cl(u * 2); c.translate(x, Y); const sc = lerp(0.6, 1, e) * (1 + 0.06 * Math.sin(Math.PI * act)); c.scale(sc, sc);
        c.save(); c.shadowColor = 'rgba(16,26,43,0.08)'; c.shadowBlur = 16; c.shadowOffsetY = 6;
        c.beginPath(); c.arc(0, 0, R, 0, TAU); c.fillStyle = P.bg; c.fill(); c.restore();
        c.lineWidth = 1.5; c.strokeStyle = P.line; c.beginPath(); c.arc(0, 0, R - 0.75, 0, TAU); c.stroke();
        if (act > 0) { c.beginPath(); c.arc(0, 0, R * cl(ea, 0, 1.2), 0, TAU); c.fillStyle = P.accent; c.fill(); }
        icon(c, ic, -14, -14, 28, act > 0.5 ? P.bg : P.ink, seg(lt, ev.nodes + i * ev.gap + 0.1, ev.nodes + i * ev.gap + 0.9));
        c.restore();
        c.save(); c.globalAlpha *= cl(u * 2);
        txt(c, String(i + 1).padStart(2, '0'), x, Y - R - 20, FB(700, 15), P.mute, 'center', 1);
        txt(c, label, x, Y + R + 38, FB(600, 20), P.ink, 'center');
        c.restore();
      });
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev, n = s.steps.length;
      k.play('swish', t + ev.panel[0], { gain: 0.16, dur: 0.3, pan: 0.4 });
      s.steps.forEach((_, i) => k.play('tock', t + ev.nodes + i * ev.gap + 0.12, { f: 520 + i * 40, gain: 0.08 }));
      const span = s.dur - ev.runEnd - ev.run;
      for (let i = 0; i < n; i++) {
        const tt = ev.run + span * (i === 0 ? 0 : 0.5 - 0.5 * Math.cos(Math.PI * i / (n - 1)));
        k.play('pop', t + tt, { f: 560 + i * 70, gain: 0.16, pan: -0.5 + i * 0.2 });
      }
      k.play('success', t + s.dur - ev.runEnd + 0.05, { f: 'F6', gain: 0.18 });
    },
  };

  // VALUE CARD: a home on screen, a white card with a mini map of nearby sales, the address field and the button
  T.valueCard = {
    ev: { card: [0.2, 0.95], head: 0.35, map: 0.9, comps: 1.4, gap: 0.14, type: [2.0, 2.9], press: 3.35, shine: 3.45 },
    bg(c, s, lt) { photo(c, s, 0, 0, 1280, 720, s.kb, kbU(s, lt)); },
    fg(c, s, lt) {
      const ev = this.ev, W = 520, Hh = 516, X = 1280 - MX - W, Y = (720 - Hh) / 2, PAD = 36;
      const uc = eQuint(seg(lt, ev.card[0], ev.card[1]));
      if (uc <= 0) return;
      c.save(); c.globalAlpha *= cl(uc * 1.6); c.translate(0, (1 - uc) * 40);
      card(c, X, Y, W, Hh, 8, P.bg, 1.4);
      titleBlock(c, { kicker: s.kicker, title: s.title }, X + PAD, Y + 58, lt, ev.head, { px: 36, lh: 44 });
      // mini map
      const mx = X + PAD, my = Y + 160, mw = W - PAD * 2, mh = 178, um = eQuint(seg(lt, ev.map, ev.map + 0.6));
      c.save(); c.globalAlpha *= um; rr(c, mx, my, mw, mh, 6); c.fillStyle = P.surface2; c.fill(); c.clip();
      c.strokeStyle = P.bg; c.lineCap = 'round';
      const roads = [[0, 0.32, 1, 0.26, 8], [0, 0.74, 1, 0.8, 6], [0.22, 0, 0.18, 1, 6], [0.56, 0, 0.6, 1, 8], [0.84, 0, 0.8, 1, 5], [0.3, 1, 0.7, 0, 4]];
      roads.forEach(([a, b, cc, d, wdt], i) => {
        const ur = eQuint(seg(lt, ev.map + 0.1 + i * 0.06, ev.map + 0.7 + i * 0.06));
        c.lineWidth = wdt; c.beginPath(); c.moveTo(mx + a * mw, my + b * mh); c.lineTo(mx + lerp(a, cc, ur) * mw, my + lerp(b, d, ur) * mh); c.stroke();
      });
      const cx = mx + mw * 0.47, cy = my + mh * 0.54;
      for (let r = 0; r < 2; r++) {
        const ph = ((lt - ev.comps + r * 0.9) % 1.8) / 1.8;
        if (lt > ev.comps) { c.beginPath(); c.arc(cx, cy, 14 + ph * 70, 0, TAU); c.strokeStyle = `rgba(161,29,43,${0.35 * (1 - ph)})`; c.lineWidth = 2; c.stroke(); }
      }
      const comps = [[0.17, 0.64], [0.7, 0.22], [0.87, 0.56], [0.33, 0.8], [0.68, 0.8]];
      comps.forEach(([dx, dy], i) => {
        const u = seg(lt, ev.comps + i * ev.gap, ev.comps + i * ev.gap + 0.5);
        if (u <= 0) return;
        const e = eBack(u, 1.6), px = mx + dx * mw, py = my + dy * mh;
        c.save(); c.globalAlpha *= cl(u * 2.5); c.translate(px, py); c.scale(e, e);
        c.save(); c.shadowColor = 'rgba(16,26,43,0.14)'; c.shadowBlur = 8; c.shadowOffsetY = 2;
        c.beginPath(); c.arc(0, 0, 16, 0, TAU); c.fillStyle = P.bg; c.fill(); c.restore();
        icon(c, 'home', -9, -9.5, 18, P.ink, 1, 1.9); c.restore();
      });
      const up = eBack(seg(lt, ev.map + 0.3, ev.map + 0.8), 1.5);
      if (up > 0) {
        c.save(); c.translate(cx, cy); c.scale(up, up);
        c.beginPath(); c.arc(0, 0, 12, 0, TAU); c.fillStyle = P.accent; c.fill();
        c.beginPath(); c.arc(0, 0, 4.5, 0, TAU); c.fillStyle = P.bg; c.fill(); c.restore();
      }
      const ul = seg(lt, ev.map + 0.5, ev.map + 1.0);
      if (ul > 0) {
        const f = FB(600, 16), w = tw(c, s.mapLabel, f) + 28;
        c.save(); c.globalAlpha *= cl(ul * 2); card(c, mx + 12, my + 12, w, 34, 6, P.bg, 0.6); txt(c, s.mapLabel, mx + 26, my + 34, f, P.ink, 'left'); c.restore();
      }
      c.restore();
      // address field and button
      const fy = Y + 360, uf = seg(lt, ev.map + 0.4, ev.map + 1.0);
      if (uf > 0) {
        c.save(); c.globalAlpha *= cl(uf * 2);
        rr(c, mx, fy, mw, 52, 6); c.fillStyle = P.bg; c.fill(); c.lineWidth = 1.5; c.strokeStyle = lt > ev.type[0] && lt < ev.press ? P.accent : P.line; c.stroke();
        icon(c, 'mapPin', mx + 16, fy + 15, 22, P.ink);
        const nch = Math.round(s.field.length * seg(lt, ev.type[0], ev.type[1])), shown = s.field.slice(0, nch);
        txt(c, shown, mx + 50, fy + 33, FB(500, 19), P.mute, 'left');
        if (lt > ev.type[0] - 0.3 && lt < ev.press && Math.floor(lt * 2.4) % 2 === 0) { c.fillStyle = P.ink; c.fillRect(mx + 52 + tw(c, shown, FB(500, 19)), fy + 15, 1.5, 22); }
        c.restore();
      }
      const ub = seg(lt, ev.map + 0.6, ev.map + 1.2);
      if (ub > 0) {
        const by = fy + 68, press = 1 - 0.035 * Math.sin(Math.PI * seg(lt, ev.press, ev.press + 0.25));
        c.save(); c.globalAlpha *= cl(ub * 2); c.translate(mx + mw / 2, by + 26); c.scale(press, press);
        rr(c, -mw / 2, -26, mw, 52, 6); c.fillStyle = P.accent; c.fill();
        const sh = seg(lt, ev.shine, ev.shine + 0.7);
        if (sh > 0 && sh < 1) {
          c.save(); rr(c, -mw / 2, -26, mw, 52, 6); c.clip();
          const gx = lerp(-mw / 2 - 80, mw / 2 + 80, eIO(sh)), g = c.createLinearGradient(gx - 70, 0, gx + 70, 0);
          g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,0.32)'); g.addColorStop(1, 'rgba(255,255,255,0)');
          c.fillStyle = g; c.fillRect(-mw / 2, -26, mw, 52); c.restore();
        }
        txt(c, s.button.toUpperCase(), 0, 7, FB(700, 17), P.bg, 'center', 2); c.restore();
      }
      c.restore();
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('swish', t + ev.card[0], { gain: 0.22, dur: 0.25, pan: 0.4 });
      k.play('pop', t + ev.map + 0.4, { f: 520, gain: 0.18 });
      [0, 1, 2, 3, 4].forEach((i) => k.play('pop', t + ev.comps + i * ev.gap + 0.1, { f: 700 + i * 60, gain: 0.1, pan: 0.3 }));
      for (let i = 0; i < 8; i++) k.play('tock', t + ev.type[0] + i * 0.11, { f: 1500 + (i % 3) * 120, gain: 0.05 });
      k.play('select', t + ev.press, { gain: 0.35 });
      k.play('sparkle', t + ev.shine + 0.1, { n: 3, gain: 0.12 });
    },
  };

  // BUILD: framing footage, then a white seam sweeps across to the finished home; a lower-third card names the partner
  T.build = {
    ev: { card: 0.35, head: 0.5, wipe: 1.0 },
    bg(c, s, lt) {
      photo(c, s, 0, 0, 1280, 720, null, kbU(s, lt));
      const e = eIO(seg(lt, s.reveal, s.reveal + this.ev.wipe)), x = 1280 * e;
      if (x > 0) {
        c.save(); c.beginPath(); c.rect(0, 0, x, 720); c.clip(); photo(c, s.alt, 0, 0, 1280, 720, null, kbU(s, lt)); c.restore();
        if (e < 1) { c.save(); c.shadowColor = 'rgba(16,26,43,0.3)'; c.shadowBlur = 18; c.fillStyle = P.bg; c.fillRect(x - 3, 0, 6, 720); c.restore(); }
      }
    },
    fg(c, s, lt) {
      const ev = this.ev, PAD = 32, Hh = 252, X = MX, Y = 720 - MX - Hh;
      const W = Math.max(tw(c, s.lines[0], FT(TW, 44)), tw(c, s.lines[1], FT(TW, 44)) + 80, tw(c, s.sub, FB(500, 22))) + PAD * 2;
      const uc = eQuint(seg(lt, ev.card, ev.card + 0.7));
      if (uc <= 0) return;
      c.save(); c.globalAlpha *= cl(uc * 1.6); c.translate(0, (1 - uc) * 28);
      card(c, X, Y, W, Hh, 8, P.bg, 1.4);
      titleBlock(c, s, X + PAD, Y + 54, lt, ev.head, { px: 44, lh: 52 });
      const ui = eBack(seg(lt, ev.head + 0.4, ev.head + 0.9), 1.5);
      if (ui > 0) {
        const cx = X + W - PAD - 26, cy = Y + PAD + 26;
        c.save(); c.translate(cx, cy); c.scale(ui, ui); c.beginPath(); c.arc(0, 0, 26, 0, TAU); c.fillStyle = P.tint; c.fill();
        icon(c, s.icon, -14, -14, 28, P.accent, seg(lt, ev.head + 0.5, ev.head + 1.3)); c.restore();
      }
      c.restore();
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('swish', t + ev.card, { gain: 0.22, dur: 0.25 });
      k.play('whoosh', t + s.reveal, { dur: ev.wipe, gain: 0.2 });
      k.play('ding', t + s.reveal + ev.wipe * 0.9, { f: 'C6', gain: 0.18 });
    },
  };

  // AREAS: a photo band above, a light counter counting up, the area chips landing; the office area in the accent colour, spoken names pulse
  T.areas = {
    ev: { head: 0.3, count: [0.45, 1.6], chips: 0.55, gap: 0.06, legend: 1.6 },
    BAND: 280,
    layout(c, s) {
      if (s._lay) return s._lay;
      const f = FB(600, 19), x0 = 496, x1 = 1280 - MX, h = 46, gx = 10, gy = 12, rows = [[]];
      let x = x0;
      s.areas.forEach((a) => {
        const w = tw(c, a, f) + 58;
        if (x + w > x1 && rows[rows.length - 1].length) { rows.push([]); x = x0; }
        rows[rows.length - 1].push({ a, w, x }); x += w + gx;
      });
      const Ht = rows.length * h + (rows.length - 1) * gy, top = 500 - Ht / 2 - 18;
      const out = []; rows.forEach((r, ri) => r.forEach((it) => out.push(Object.assign(it, { y: top + ri * (h + gy), h }))));
      return (s._lay = { chips: out, bottom: top + Ht });
    },
    bg(c, s, lt) {
      c.fillStyle = P.bg; c.fillRect(0, 0, 1280, 720);
      photo(c, s, 0, 0, 1280, this.BAND, s.kb, kbU(s, lt));
    },
    fg(c, s, lt) {
      const ev = this.ev, L = this.layout(c, s);
      if (LOOK.kickerDot) kickerDot(c, s.kicker, MX, 360, seg(lt, ev.head, ev.head + 0.8)); else fadeUp(c, s.kicker, MX, 360, FB(700, 20), P.accent, seg(lt, ev.head, ev.head + 0.6), 'left', 0.4);
      const ua = seg(lt, ev.count[0] - 0.1, ev.count[0] + 0.2);
      if (ua > 0) {
        const uc = seg(lt, ev.count[0], ev.count[1]);
        c.save(); c.globalAlpha *= ua; num(c, String(Math.round(s.count * countE(uc))), MX - 8, 524, FT(LW, 168), P.ink, 'left', true); c.restore();
      }
      accentBar(c, MX, 552, seg(lt, ev.count[1] - 0.2, ev.count[1] + 0.4));
      s.label.forEach((ln, i) => fadeUp(c, ln, MX, 598 + i * 32, FB(600, 24), P.ink, seg(lt, ev.count[0] + 0.3 + i * 0.08, ev.count[0] + 0.9 + i * 0.08)));
      L.chips.forEach((it, i) => {
        const u = seg(lt, ev.chips + i * ev.gap, ev.chips + i * ev.gap + 0.5);
        if (u <= 0) return;
        const e = eBack(u, 1.5), off = it.a === s.office, ts = s.spoken[it.a];
        const sp = ts != null ? seg(lt, ts, ts + 0.25) : 0, pulse = ts != null ? Math.exp(-Math.pow((lt - ts - 0.12) / 0.16, 2)) : 0;
        c.save(); c.globalAlpha *= cl(u * 2.5); c.translate(it.x + it.w / 2, it.y + it.h / 2); const sc = lerp(0.8, 1, e) * (1 + 0.07 * pulse); c.scale(sc, sc);
        if (off) {
          c.save(); c.shadowColor = 'rgba(161,29,43,0.28)'; c.shadowBlur = 14; c.shadowOffsetY = 5; rr(c, -it.w / 2, -it.h / 2, it.w, it.h, 6); c.fillStyle = P.accent; c.fill(); c.restore();
        } else {
          rr(c, -it.w / 2, -it.h / 2, it.w, it.h, 6); c.fillStyle = P.bg; c.fill();
          c.lineWidth = lerp(1.5, 2, sp); c.strokeStyle = sp > 0 ? P.ink : P.line; c.stroke();
        }
        icon(c, 'mapPin', -it.w / 2 + 14, -10, 20, off ? P.bg : P.ink, 1, 1.8);
        txt(c, it.a, -it.w / 2 + 42, 7, FB(600, 19), off ? P.bg : P.ink, 'left');
        c.restore();
      });
      const ul = seg(lt, ev.legend, ev.legend + 0.6);
      if (ul > 0) {
        c.save(); c.globalAlpha *= cl(ul * 2); const y = L.bottom + 40;
        rr(c, 496, y - 13, 14, 14, 3); c.fillStyle = P.accent; c.fill();
        txt(c, s.legend, 520, y, FB(500, 18), P.text, 'left'); c.restore();
      }
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      let last = -9;
      for (let x = ev.count[0]; x < ev.count[1] - 0.05; x += 1 / 60) {
        const rate = lerp(10, 3, seg(x, ev.count[0], ev.count[1]));
        if (x - last >= 1 / rate) { k.play('count', t + x, { gain: 0.14 }); last = x; }
      }
      k.play('ding', t + ev.count[1], { f: 'A5', gain: 0.18 });
      s.areas.forEach((_, i) => { if (i % 2 === 0) k.play('pop', t + ev.chips + i * ev.gap + 0.12, { f: 560 + i * 25, gain: 0.07, pan: 0.4 }); });
      Object.values(s.spoken).forEach((ts) => k.play('tock', t + ts + 0.05, { f: 900, gain: 0.08, pan: 0.4 }));
    },
  };

  // PARTNER: a sister or affiliated company in its own colours: its logo, title, pill chips, a photo panel and its note
  T.partner = {
    ev: { panel: [0.1, 0.9], logo: 0.15, head: 0.4, chips: 1.6, gap: 0.12, note: 1.4 },
    bg(c, s, lt) {
      c.fillStyle = P.bg; c.fillRect(0, 0, 1280, 720);
      openPanel(c, s, s, 680, 72, 528, 576, lt, this.ev.panel[0], this.ev.panel[1], s.kb);
    },
    fg(c, s, lt) {
      const ev = this.ev, ul = seg(lt, ev.logo, ev.logo + 0.8);
      if (ul > 0 && s.logo) { const e = eQuint(ul); c.save(); c.globalAlpha *= cl(ul * 1.6); c.translate(MX, 116 + (1 - e) * 16); logoImg(c, s.logo, 0, 0, 84, 'left'); c.restore(); }
      const PI = (s.colors && s.colors.ink) || P.partnerInk, PA = (s.colors && s.colors.accent) || P.partnerAccent, PT = (s.colors && s.colors.tint) || P.partnerTint;
      titleBlock(c, s, MX, 270, lt, ev.head, { color: PI, accent: PA });
      let x = MX; const y = 556, f = FB(600, 18);
      s.chips.forEach((label, i) => {
        const u = seg(lt, ev.chips + i * ev.gap, ev.chips + i * ev.gap + 0.5), w = tw(c, label, f) + 64;
        if (u > 0) {
          const e = eBack(u, 1.5);
          c.save(); c.globalAlpha *= cl(u * 2.5); c.translate(x + w / 2, y + 21); c.scale(lerp(0.8, 1, e), lerp(0.8, 1, e));
          rr(c, -w / 2, -21, w, 42, 21); c.fillStyle = PT; c.fill();
          icon(c, 'check', -w / 2 + 16, -9, 18, PA, seg(lt, ev.chips + i * ev.gap + 0.15, ev.chips + i * ev.gap + 0.6), 2.2);
          txt(c, label, -w / 2 + 42, 6, f, PI, 'left'); c.restore();
        }
        x += w + 10;
      });
      if (s.note) fadeUp(c, s.note, MX, 690, FB(500, 15), P.mute, seg(lt, ev.note, ev.note + 0.6));
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('swish', t + ev.panel[0], { gain: 0.16, dur: 0.3, pan: 0.4 });
      k.play('ding', t + ev.logo + 0.3, { f: 'D6', gain: 0.16 });
      s.chips.forEach((_, i) => k.play('pop', t + ev.chips + i * ev.gap + 0.1, { f: 620 + i * 80, gain: 0.13 }));
    },
  };

  // PROFILE: a 4:5 headshot opens from the bottom on a soft offset block; name, role and three facts with icons
  T.profile = {
    ev: { photo: [0.1, 0.95], head: 0.3, role: 1.05, facts: 1.4, gap: 0.16 },
    bg(c, s, lt) {
      c.fillStyle = P.bg; c.fillRect(0, 0, 1280, 720);
      const u = eQuint(seg(lt, 0, 0.9));
      c.fillStyle = P.surface; rr(c, 196, 178, 336 * u, 420, 8); c.fill();
    },
    fg(c, s, lt) {
      const ev = this.ev, X = 164, Y = 146, W = 336, Hh = 420, e = eQuint(seg(lt, ev.photo[0], ev.photo[1]));
      if (e > 0) {
        const vh = Hh * e;
        c.save(); c.shadowColor = 'rgba(16,26,43,0.12)'; c.shadowBlur = 30; c.shadowOffsetY = 12; rr(c, X, Y + Hh - vh, W, vh, 8); c.fillStyle = P.bg; c.fill(); c.restore();
        c.save(); rr(c, X, Y + Hh - vh, W, vh, 8); c.clip();
        const z = lerp(1.12, 1.02, e); photo(c, s.photo, X, Y, W, Hh, { z: [z, z], f: [[0.5, 0.4], [0.5, 0.4]] }, 0); c.restore();
      }
      const L = 600;
      titleBlock(c, { kicker: s.kicker, title: s.name }, L, 236, lt, ev.head, { px: 64, lh: 70 });
      fadeUp(c, s.role, L, 396, FT(LW, 34), P.ink, seg(lt, ev.role, ev.role + 0.6));
      s.facts.forEach(([ic, label], i) => {
        const u = seg(lt, ev.facts + i * ev.gap, ev.facts + i * ev.gap + 0.6), y = 460 + i * 48;
        if (u <= 0) return;
        const ee = eQuint(u); c.save(); c.globalAlpha *= cl(u * 2); c.translate((1 - ee) * 16, 0);
        icon(c, ic, L, y - 20, 24, P.ink, seg(lt, ev.facts + i * ev.gap, ev.facts + i * ev.gap + 0.8));
        txt(c, label, L + 40, y, FB(500, 22), P.text, 'left'); c.restore();
      });
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('swish', t + ev.photo[0], { gain: 0.18, dur: 0.3, pan: -0.4 });
      k.play('tock', t + ev.head + 0.4, { f: 660, gain: 0.12 });
      s.facts.forEach((_, i) => k.play('pop', t + ev.facts + i * ev.gap + 0.1, { f: 640 + i * 70, gain: 0.12, pan: 0.3 }));
    },
  };

  // OFFICE: title, address and phone on the left; a quiet street map draws on at the right and a pin drops on the square
  T.office = {
    ev: { map: [0.05, 0.8], roads: 0.3, head: 0.25, pin: 1.35, tag: 1.85, rows: 1.2, gap: 0.18 },
    M: [680, 72, 528, 576],
    bg(c, s, lt) { c.fillStyle = P.bg; c.fillRect(0, 0, 1280, 720); },
    drawMap(c, s, lt) {
      const ev = this.ev, [X, Y, W, Hh] = this.M, cx = X + W * 0.5, cy = Y + Hh * 0.49;
      c.save(); rr(c, X, Y, W, Hh, 8); c.fillStyle = P.surface2; c.fill(); c.clip();
      const z = 1 + 0.06 * eIO(seg(lt, 0.4, s.dur)); c.translate(cx, cy); c.scale(z, z); c.translate(-cx, -cy);
      c.strokeStyle = P.bg; c.lineCap = 'butt';
      const roads = [
        [0, 0.18, 1, 0.14, 7], [0, 0.36, 1, 0.38, 12], [0, 0.62, 1, 0.6, 12], [0, 0.82, 1, 0.86, 7],
        [0.14, 0, 0.12, 1, 7], [0.36, 0, 0.38, 1, 12], [0.64, 0, 0.62, 1, 12], [0.86, 0, 0.9, 1, 7], [0, 1, 0.42, 0.38, 6], [0.58, 0.62, 1, 0.1, 6],
      ];
      roads.forEach(([a, b, cc, d, wdt], i) => {
        const u = eQuint(seg(lt, ev.roads + i * 0.05, ev.roads + 0.7 + i * 0.05));
        if (u <= 0) return;
        c.lineWidth = wdt; c.beginPath(); c.moveTo(X + a * W, Y + b * Hh); c.lineTo(X + lerp(a, cc, u) * W, Y + lerp(b, d, u) * Hh); c.stroke();
      });
      const sq = eQuint(seg(lt, ev.roads + 0.5, ev.roads + 1.0)), bx0 = X + 0.38 * W + 12, bx1 = X + 0.62 * W - 12, by0 = Y + 0.38 * Hh + 12, by1 = Y + 0.6 * Hh - 12;
      const sw = (bx1 - bx0) * sq, sh = (by1 - by0) * sq;
      if (sq > 0) {
        c.fillStyle = '#D9DEE5'; rr(c, cx - sw / 2, cy - sh / 2, sw, sh, 6); c.fill();
        c.save(); c.globalAlpha *= cl((sq - 0.5) * 2); txt(c, s.mapLabel, cx, cy + sh / 2 - 16, FB(600, 16), P.ink, 'center'); c.restore();
      }
      const up = seg(lt, ev.pin, ev.pin + 0.45), tipY = cy + 6;
      if (up > 0) {
        const drop = (1 - eBack(up, 1.8)) * -60, py = tipY + drop;
        const ring = seg(lt, ev.pin + 0.35, ev.pin + 1.4);
        if (ring > 0 && ring < 1) { c.beginPath(); c.ellipse(cx, tipY, 10 + ring * 60, (10 + ring * 60) * 0.42, 0, 0, TAU); c.strokeStyle = `rgba(161,29,43,${0.5 * (1 - ring)})`; c.lineWidth = 2; c.stroke(); }
        c.save(); c.globalAlpha *= cl(up * 3); c.fillStyle = 'rgba(16,26,43,0.16)'; c.beginPath(); c.ellipse(cx, tipY, 10, 4, 0, 0, TAU); c.fill(); c.restore();
        c.save(); c.globalAlpha *= cl(up * 3); c.translate(cx, py);
        c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(-6, -10, -18, -20, -18, -34); c.arc(0, -34, 18, Math.PI, 0); c.bezierCurveTo(18, -20, 6, -10, 0, 0); c.closePath();
        c.fillStyle = P.accent; c.fill(); c.beginPath(); c.arc(0, -34, 7, 0, TAU); c.fillStyle = P.bg; c.fill(); c.restore();
      }
      c.restore();
      const ut = seg(lt, ev.tag, ev.tag + 0.5);
      if (ut > 0) {
        const f = FB(700, 17), w = tw(c, s.pinLabel, f) + 64, e = eBack(ut, 1.5), tx = cx, ty = cy + 6 - 52 - 14 - 44;
        c.save(); c.globalAlpha *= cl(ut * 2.5); c.translate(tx, ty + 20); c.scale(lerp(0.8, 1, e), lerp(0.8, 1, e));
        card(c, -w / 2, -22, w, 44, 6, P.bg, 1);
        icon(c, 'building', -w / 2 + 14, -10, 20, P.ink, 1, 1.8);
        txt(c, s.pinLabel, -w / 2 + 44, 6, f, P.ink, 'left'); c.restore();
      }
    },
    fg(c, s, lt) {
      const ev = this.ev, um = eQuint(seg(lt, ev.map[0], ev.map[1]));
      if (um > 0) { c.save(); c.globalAlpha *= cl(um * 1.6); c.translate((1 - um) * 40, 0); this.drawMap(c, s, lt); c.restore(); }
      titleBlock(c, s, MX, 214, lt, ev.head);
      const rows = [
        { ic: 'mapPin', lines: s.address, y: 426 },
        { ic: 'phone', lines: [B.phone], y: 520, big: true },
      ];
      rows.forEach((r, i) => {
        const u = seg(lt, ev.rows + i * ev.gap, ev.rows + i * ev.gap + 0.6);
        if (u <= 0) return;
        const e = eQuint(u); c.save(); c.globalAlpha *= cl(u * 2); c.translate((1 - e) * 16, 0);
        icon(c, r.ic, MX, r.y - 21, 26, P.ink, seg(lt, ev.rows + i * ev.gap, ev.rows + i * ev.gap + 0.8));
        r.lines.forEach((ln, j) => txt(c, ln, MX + 42, r.y + j * 32, r.big ? FB(700, 26) : FB(j ? 500 : 600, 22), j ? P.text : P.ink, 'left'));
        c.restore();
      });
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('stroke', t + ev.roads, { material: 'pen', dur: 0.9, gain: 0.14 });
      k.play('pop', t + ev.pin + 0.3, { f: 480, gain: 0.24 });
      k.play('tock', t + ev.tag + 0.1, { f: 820, gain: 0.12 });
      [0, 1].forEach((i) => k.play('pop', t + ev.rows + i * ev.gap + 0.1, { f: 640 + i * 90, gain: 0.1, pan: -0.4 }));
    },
  };

  // END: logo, a direct line, the call button and the website, then the legal line, fair housing and the affiliate note
  T.end = {
    ev: { logo: 0.05, head: 0.55, button: 1.25, web: 1.45, legal: 1.9, note: 2.2, shine: 2.6 },
    bg(c) { c.fillStyle = P.bg; c.fillRect(0, 0, 1280, 720); },
    fg(c, s, lt) {
      const ev = this.ev, u = seg(lt, ev.logo, ev.logo + 0.9), e = eQuint(u);
      if (u > 0) { c.save(); c.globalAlpha *= cl(u * 1.6); c.translate(640, 182); const sc = lerp(0.94, 1, e); c.scale(sc, sc); brandMark(c, 0, -86, 172); c.restore(); }
      titleBlock(c, { title: s.title }, 640, 354, lt, ev.head, { px: 52, align: 'center' });
      const bf = FB(700, 18), label = ('Call ' + B.phone).toUpperCase(), bw = tw(c, label, bf, 2) + 64, bh = 58;
      const wf = FB(600, 22), ww = tw(c, B.web, wf), total = bw + 40 + 34 + ww, x0 = 640 - total / 2, by = 420;
      const ub = seg(lt, ev.button, ev.button + 0.55);
      if (ub > 0) {
        const eb = eBack(ub);
        c.save(); c.globalAlpha *= cl(ub * 2.5); c.translate(x0 + bw / 2, by + bh / 2); c.scale(lerp(0.85, 1, eb), lerp(0.85, 1, eb));
        c.save(); c.shadowColor = 'rgba(161,29,43,0.3)'; c.shadowBlur = 20; c.shadowOffsetY = 8; rr(c, -bw / 2, -bh / 2, bw, bh, 6); c.fillStyle = P.accent; c.fill(); c.restore();
        const sh = seg(lt, ev.shine, ev.shine + 0.7);
        if (sh > 0 && sh < 1) {
          c.save(); rr(c, -bw / 2, -bh / 2, bw, bh, 6); c.clip();
          const gx = lerp(-bw / 2 - 80, bw / 2 + 80, eIO(sh)), g = c.createLinearGradient(gx - 70, 0, gx + 70, 0);
          g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,0.32)'); g.addColorStop(1, 'rgba(255,255,255,0)');
          c.fillStyle = g; c.fillRect(-bw / 2, -bh / 2, bw, bh); c.restore();
        }
        txt(c, label, 0, 7, bf, P.bg, 'center', 2); c.restore();
      }
      const uw = seg(lt, ev.web, ev.web + 0.6);
      if (uw > 0) {
        const ew = eQuint(uw); c.save(); c.globalAlpha *= cl(uw * 2); c.translate((1 - ew) * 12, 0);
        icon(c, 'globe', x0 + bw + 40, by + bh / 2 - 12, 24, P.ink, uw);
        txt(c, B.web, x0 + bw + 74, by + bh / 2 + 8, wf, P.ink, 'left'); c.restore();
      }
      const ud = eQuint(seg(lt, ev.legal - 0.2, ev.legal + 0.5));
      if (ud > 0) { c.fillStyle = P.line; c.fillRect(640 - 568 * ud, 540, 1136 * ud, 1.5); }
      const ul = seg(lt, ev.legal, ev.legal + 0.6);
      if (ul > 0) {
        const f = FB(600, 17), a = B.legal, b = B.fair, wa = tw(c, a, f), wb = tw(c, b, f), gap = 36, tot = wa + gap + 30 + wb, lx = 640 - tot / 2, y = 584;
        c.save(); c.globalAlpha *= cl(ul * 2);
        txt(c, a, lx, y, f, P.ink, 'left');
        c.fillStyle = P.dot; c.beginPath(); c.arc(lx + wa + gap / 2, y - 6, 2.5, 0, TAU); c.fill();
        icon(c, 'eho', lx + wa + gap, y - 19, 24, P.ink, 1, 1.8);
        txt(c, b, lx + wa + gap + 30, y, f, P.ink, 'left'); c.restore();
      }
      if (B.note) fadeUp(c, B.note, 640, 626, FB(500, 15), P.mute, seg(lt, ev.note, ev.note + 0.6), 'center');
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('ding', t + ev.logo + 0.35, { f: 'F5', gain: 0.22 });
      k.play('select', t + ev.button + 0.12, { gain: 0.4 });
      k.play('sparkle', t + ev.shine + 0.15, { n: 3, gain: 0.14 });
      k.play('success', t + ev.legal + 0.3, { f: 'F6', gain: 0.18 });
    },
  };

  // BRAND: the mark draws on, the wordmark tracks in from wide, then the sub-line and tagline
  T.brand = {
    ev: { mark: 0.05, word: 0.35, sub: 0.85, tag: 1.05 },
    bg(c) { c.fillStyle = P.bg; c.fillRect(0, 0, 1280, 720); },
    fg(c, s, lt) {
      const ev = this.ev;
      mark(c, 640, 214, 96, seg(lt, ev.mark, ev.mark + 1.0));
      const u = seg(lt, ev.word, ev.word + 0.9), e = eQuint(u);
      if (u > 0) { c.save(); c.globalAlpha *= cl(u * 1.6); txt(c, B.wordmark, 640, 372, F(800, 80), P.ink, 'center', lerp(30, -1.5, e)); c.restore(); }
      fadeUp(c, B.sub + '  ·  ' + B.est, 643, 424, F(600, 22), P.ink2, seg(lt, ev.sub, ev.sub + 0.6), 'center', 6);
      const ul = eQuint(seg(lt, ev.sub + 0.1, ev.sub + 0.7));
      if (ul > 0) { c.fillStyle = P.accent; c.fillRect(640 - 28 * ul, 458, 56 * ul, 4); }
      riseW(c, B.tagline, 640, 530, 36, 600, P.ink2, lt, ev.tag, { align: 'center', ls: -0.6 });
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('pop', t + ev.mark + 0.18, { f: 520, gain: 0.25 });
      k.play('stroke', t + ev.mark + 0.3, { material: 'pen', dur: 0.6, gain: 0.35 });
      k.play('ding', t + ev.word + 0.55, { f: 'D6', gain: 0.3 });
    },
  };

  // LOWER THIRD: people photo; an accent bar grows, the white card wipes open, the text rises, chips follow
  T.lowerThird = {
    ev: { card: 0.25, kicker: 0.4, title: 0.5, sub: 0.72, chips: 1.05, gap: 0.09 },
    bg(c, s, lt) { photo(c, s, 0, 0, 1280, 720, s.kb, kbU(s, lt)); vgrad(c, 0, 400, 720, 1280, 0, 0.34); },
    fg(c, s, lt) {
      const ev = this.ev, PAD = 32, x = MX, h = 172, y = 720 - 56 - h;
      const w = Math.max(tw(c, s.title, F(800, 46), -1.4), tw(c, s.sub, F(500, 24)), tw(c, s.kicker, F(700, 20), 2.5) + 18) + PAD * 2;
      const uc = eQuint(seg(lt, ev.card, ev.card + 0.7));
      if (uc > 0) {
        c.save(); c.globalAlpha *= cl(uc * 1.6); c.translate(0, (1 - uc) * 28);
        card(c, x, y, w, h, 20);
        kickerDot(c, s.kicker, x + PAD, y + 50, seg(lt, ev.kicker, ev.kicker + 0.7));
        riseW(c, s.title, x + PAD - 2, y + 106, 46, 800, P.ink, lt, ev.title, { ls: -1.4 });
        fadeUp(c, s.sub, x + PAD, y + 142, F(500, 24), P.ink2, seg(lt, ev.sub, ev.sub + 0.6));
        c.restore();
      }
      let cx = x; const cy = y - 14 - 22;
      s.chips.forEach((label, i) => {
        const u = seg(lt, ev.chips + i * ev.gap, ev.chips + i * ev.gap + 0.5), cw = tw(c, label, F(600, 22)) + 40;
        if (u > 0) {
          const e = eBack(u); c.save(); c.globalAlpha *= cl(u * 2.5); c.translate(cx + cw / 2, cy); c.scale(lerp(0.85, 1, e), lerp(0.85, 1, e));
          card(c, -cw / 2, -22, cw, 44, 22, P.bg, 0.8);
          txt(c, label, 0, 8, F(600, 22), P.ink, 'center'); c.restore();
        }
        cx += cw + 10;
      });
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('swish', t + ev.card, { gain: 0.3, dur: 0.22 });
      k.play('tock', t + ev.title + 0.15, { f: 680, gain: 0.16 });
      s.chips.forEach((_, i) => k.play('pop', t + ev.chips + i * ev.gap + 0.1, { f: 560 + i * 80, gain: 0.2 }));
    },
  };

  // STAT + CHART: a big counter block centred on a chart card, on a light grey page; a computed growth badge
  T.statChart = {
    ev: { kicker: 0.15, count: [0.35, 1.9], label: 0.6, card: [0.25, 0.9], grid: 0.55, bars: 0.75, gap: 0.14, barDur: 0.7, badge: 3.25 },
    total(s) { return s.series.reduce((a, b) => a + b[1], 0); },
    bg(c) { c.fillStyle = P.bg2; c.fillRect(0, 0, 1280, 720); },
    fg(c, s, lt) {
      const ev = this.ev, X = 1280 - MX - 616, Y = 112, Wc = 616, Hc = 496;
      kickerDot(c, s.kicker, MX, 228, seg(lt, ev.kicker, ev.kicker + 0.8));
      const ua = seg(lt, ev.count[0] - 0.1, ev.count[0] + 0.3);
      if (ua > 0) {
        c.save(); c.globalAlpha *= ua;
        const uc = seg(lt, ev.count[0], ev.count[1]); numL(c, fmtInt(this.total(s) * countE(uc)), MX - 6, 372, 140, 800, P.ink, 'left', -5, uc >= 1);
        c.restore();
      }
      fadeUp(c, s.counterSub, MX, 434, F(500, 26), P.ink2, seg(lt, ev.label, ev.label + 0.6));
      const ub = seg(lt, ev.badge, ev.badge + 0.5);
      if (ub > 0) {
        const g = Math.round((s.series[s.series.length - 1][1] / s.series[0][1] - 1) * 100), lab = `↑ ${g}% since ${s.series[0][0]}`;
        const w = tw(c, lab, F(700, 22)) + 40, e = eBack(ub);
        c.save(); c.globalAlpha *= cl(ub * 2.5); c.translate(MX + w / 2, 494); c.scale(lerp(0.8, 1, e), lerp(0.8, 1, e));
        pill(c, -w / 2, -22, w, 44, P.accentTint); txt(c, lab, 0, 8, F(700, 22), P.accent, 'center'); c.restore();
      }
      const uc = eQuint(seg(lt, ev.card[0], ev.card[1]));
      if (uc > 0) {
        c.save(); c.globalAlpha *= cl(uc * 1.5); c.translate(0, (1 - uc) * 40);
        card(c, X, Y, Wc, Hc, 22);
        txt(c, s.chartTitle, X + 40, Y + 64, F(700, 26), P.ink, 'left', -0.4);
        txt(c, `${s.series[0][0]}-${s.series[s.series.length - 1][0]}`, X + Wc - 40, Y + 64, F(600, 22), P.ink2, 'right');
        const base = Y + Hc - 76, top = Y + 132, max = Math.max(...s.series.map((d) => d[1])), scaleMax = Math.ceil(max / 100) * 100;
        const ug = eQuint(seg(lt, ev.grid, ev.grid + 0.6));
        for (let g = 0; g <= 3; g++) {
          const gy = base - (base - top) * (g / 3);
          c.fillStyle = g === 0 ? P.line : P.track; c.fillRect(X + 40, Math.round(gy), (Wc - 80) * ug, g === 0 ? 2 : 1.5);
        }
        const n = s.series.length, step = (Wc - 80) / n, bw = Math.min(64, step * 0.52);
        s.series.forEach(([lab, v], i) => {
          const bx = X + 40 + step * i + (step - bw) / 2, u = seg(lt, ev.bars + i * ev.gap, ev.bars + i * ev.gap + ev.barDur), last = i === n - 1;
          const hh = (base - top) * (v / scaleMax) * eQuint(u);
          if (u > 0) {
            c.save(); rr(c, bx, base - hh, bw, hh + 8, 10); c.clip();
            c.fillStyle = last ? P.accent : P.accentSoft; c.fillRect(bx, base - hh, bw, hh); c.restore();
            c.save(); c.globalAlpha *= cl((u - 0.25) * 2);
            numL(c, fmtInt(v * eQuint(u)), bx + bw / 2, base - hh - 16, 24, 700, last ? P.accent : P.ink, 'center', 0, u >= 1);
            c.restore();
          }
          txt(c, lab, bx + bw / 2, base + 40, F(600, 22), P.ink2, 'center');
        });
        c.restore();
      }
      footnote(c, s.note, MX, 676);
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      let last = -9;
      for (let x = ev.count[0]; x < ev.count[1] - 0.05; x += 1 / 60) {
        const rate = lerp(12, 4, seg(x, ev.count[0], ev.count[1]));
        if (x - last >= 1 / rate) { k.play('count', t + x, { gain: 0.22 }); last = x; }
      }
      k.play('ding', t + ev.count[1], { f: 'A5', gain: 0.25 });
      s.series.forEach((_, i) => k.play('pop', t + ev.bars + i * ev.gap + ev.barDur * 0.6, { f: 460 + i * 60, gain: 0.18, pan: -0.2 + i * 0.12 }));
      k.play('success', t + ev.badge + 0.1, { f: 'D6', gain: 0.22 });
    },
  };

  // SPLIT COMPARE: data on the left, a rounded people clip on the right, two track bars and a computed "faster" badge
  T.compare = {
    ev: { photo: [0.0, 0.8], kicker: 0.25, head: 0.4, rows: 0.75, rowGap: 1.55, rowDur: 0.8, badge: 3.25, caption: 1.2 },
    panel: { X: 640, Y: 48, W: 1280 - MX - 640, H: 624 },
    bg(c, s, lt) {
      const ev = this.ev, { X, Y, W: Wp, H: Hp } = this.panel, e = eQuint(seg(lt, ev.photo[0], ev.photo[1]));
      c.fillStyle = P.bg; c.fillRect(0, 0, 1280, 720);
      const w = Wp * e;
      if (w > 1) { c.save(); rr(c, X + Wp - w, Y, w, Hp, 24); c.clip(); photo(c, s, X, Y, Wp, Hp, s.kb, kbU(s, lt)); c.restore(); }
    },
    fg(c, s, lt) {
      const ev = this.ev, L = MX, R = 584, { X, Y, H: Hp } = this.panel;
      kickerDot(c, s.kicker, L, 172, seg(lt, ev.kicker, ev.kicker + 0.8));
      s.lines.forEach((ln, i) => riseW(c, ln, L - 2, 248 + i * 62, 54, 800, P.ink, lt, ev.head + i * 0.14, { ls: -1.6 }));
      const max = Math.max(...s.rows.map((r) => r.value));
      s.rows.forEach((r, i) => {
        const y = 392 + i * 92, u = seg(lt, ev.rows + i * ev.rowGap, ev.rows + i * ev.rowGap + ev.rowDur), e = eQuint(u);
        if (u <= 0) return;
        c.save(); c.globalAlpha *= cl(u * 2);
        txt(c, r.label, L, y, F(600, 24), P.ink, 'left');
        numL(c, `${Math.round(r.value * e)} ${s.unit}`, R, y, 26, 800, r.ours ? P.accent : P.ink, 'right', 0, u >= 1);
        pill(c, L, y + 16, R - L, 14, P.track);
        pill(c, L, y + 16, Math.max(14, (R - L) * (r.value / max) * e), 14, r.ours ? P.accent : P.bench);
        c.restore();
      });
      const ours = s.rows.find((r) => r.ours), other = s.rows.find((r) => !r.ours), ub = seg(lt, ev.badge, ev.badge + 0.5);
      if (ours && other && ub > 0) {
        const lab = `${(other.value / ours.value).toFixed(1)}× faster`, w = tw(c, lab, F(700, 22)) + 40, e = eBack(ub);
        c.save(); c.globalAlpha *= cl(ub * 2.5); c.translate(L + w / 2, 596); c.scale(lerp(0.8, 1, e), lerp(0.8, 1, e));
        pill(c, -w / 2, -22, w, 44, P.accent); txt(c, lab, 0, 8, F(700, 22), P.bg, 'center'); c.restore();
      }
      footnote(c, s.note, L, 676);
      const uc = seg(lt, ev.caption, ev.caption + 0.6);
      if (uc > 0) {
        const w = tw(c, s.caption, F(600, 22)) + 64, e = eQuint(uc), cx = X + 28, cy = Y + Hp - 28 - 50;
        c.save(); c.globalAlpha *= cl(uc * 2); c.translate(0, (1 - e) * 16);
        card(c, cx, cy, w, 50, 25, P.bg, 0.9);
        c.fillStyle = P.accent; c.beginPath(); c.arc(cx + 26, cy + 25, 5, 0, TAU); c.fill();
        txt(c, s.caption, cx + 42, cy + 33, F(600, 22), P.ink, 'left'); c.restore();
      }
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('swish', t + ev.photo[0] + 0.05, { gain: 0.22, dur: 0.3 });
      k.play('tock', t + ev.head + 0.15, { f: 680, gain: 0.16 });
      s.rows.forEach((r, i) => {
        const t0 = t + ev.rows + i * ev.rowGap;
        k.tone(t0, { f: [[0, r.ours ? 330 : 220], [ev.rowDur, r.ours ? 560 : 300]], type: 'triangle', dur: ev.rowDur, gain: 0.03, a: 0.05 });
        k.play('tock', t0 + ev.rowDur * 0.7, { f: r.ours ? 900 : 560, gain: 0.2 });
      });
      k.play('pop', t + ev.caption + 0.1, { f: 640, gain: 0.18 });
      k.play('success', t + ev.badge + 0.1, { f: 'E6', gain: 0.25 });
    },
  };

  // HERO STAT: people clip with two white stat cards bottom-aligned on the grid; the main number is the biggest hit
  T.heroStat = {
    ev: { cardA: 0.2, main: [0.45, 1.8], cardB: 3.0, side: [3.25, 3.95] },
    bg(c, s, lt) { photo(c, s, 0, 0, 1280, 720, s.kb, kbU(s, lt)); vgrad(c, 0, 380, 720, 1280, 0, 0.36); },
    fg(c, s, lt) {
      const ev = this.ev, m = s.main, sd = s.side, PAD = 32, bottom = 720 - MX;
      const ua = eQuint(seg(lt, ev.cardA, ev.cardA + 0.75));
      if (ua > 0) {
        const w = 470, h = 228, x = MX, y = bottom - h;
        c.save(); c.globalAlpha *= cl(ua * 1.6); c.translate(0, (1 - ua) * 48);
        card(c, x, y, w, h, 22);
        kickerDot(c, m.kicker, x + PAD, y + 50, seg(lt, ev.cardA + 0.15, ev.cardA + 0.9));
        const um = seg(lt, ev.main[0], ev.main[1]), v = m.value * countE(um);
        const pulse = 1 + 0.045 * Math.exp(-Math.pow((lt - ev.main[1] - 0.05) / 0.12, 2));
        c.save(); c.translate(x + PAD - 4, y + 150); c.scale(pulse, pulse);
        numL(c, m.prefix + fmtInt(v) + m.suffix, 0, 0, 92, 800, P.ink, 'left', -2, um >= 1); c.restore();
        const ul = eQuint(seg(lt, ev.main[1], ev.main[1] + 0.5));
        if (ul > 0) { c.fillStyle = P.accent; rr(c, x + PAD, y + 170, 120 * ul, 4, 2); c.fill(); }
        fadeUp(c, m.label, x + PAD, y + 202, F(500, 22), P.ink2, seg(lt, ev.main[0] + 0.3, ev.main[0] + 0.9));
        c.restore();
      }
      const ub = eQuint(seg(lt, ev.cardB, ev.cardB + 0.7));
      if (ub > 0) {
        const w = 360, h = 172, x = 1280 - MX - w, y = bottom - h;
        c.save(); c.globalAlpha *= cl(ub * 1.6); c.translate(0, (1 - ub) * 48);
        card(c, x, y, w, h, 22);
        kickerDot(c, sd.kicker, x + PAD, y + 50, seg(lt, ev.cardB + 0.1, ev.cardB + 0.8));
        const us = seg(lt, ev.side[0], ev.side[1]), v = lerp(sd.from || 0, sd.value, countE(us));
        numL(c, v.toFixed(sd.decimals || 0) + sd.suffix, x + PAD - 3, y + 114, 60, 800, P.accent, 'left', -1.5, us >= 1);
        txt(c, sd.label, x + PAD, y + 148, F(500, 22), P.ink2, 'left');
        c.restore();
      }
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('swish', t + ev.cardA, { gain: 0.25, dur: 0.25 });
      k.play('riser', t + ev.main[0], { dur: ev.main[1] - ev.main[0], gain: 0.2 });
      let last = -9;
      for (let x = ev.main[0]; x < ev.main[1] - 0.05; x += 1 / 60) {
        const rate = lerp(12, 4, seg(x, ev.main[0], ev.main[1]));
        if (x - last >= 1 / rate) { k.play('count', t + x, { gain: 0.22 }); last = x; }
      }
      k.play('impact', t + ev.main[1], { gain: 0.42 });
      k.play('ding', t + ev.main[1] + 0.02, { f: 'D6', gain: 0.32 });
      k.play('swish', t + ev.cardB, { gain: 0.22, dur: 0.22, pan: 0.5 });
      k.play('pop', t + ev.side[1], { f: 760, gain: 0.22, pan: 0.5 });
    },
  };

  // CARDS: three listing cards on the grid; each clip thumbnail plays, a "Sold" status pill lands on each
  T.cards = {
    ev: { kicker: 0.12, title: 0.25, cards: 0.35, gap: 0.1, status: 0.95, statusGap: 0.14 },
    bg(c) { c.fillStyle = P.bg2; c.fillRect(0, 0, 1280, 720); },
    fg(c, s, lt) {
      const ev = this.ev, PAD = 24, GAP = 28, n = s.cards.length, CW = (1280 - MX * 2 - GAP * (n - 1)) / n, CH = 420, Y = 224, PH = 208;
      kickerDot(c, s.kicker, MX, 122, seg(lt, ev.kicker, ev.kicker + 0.8));
      riseW(c, s.title, MX - 2, 178, 46, 800, P.ink, lt, ev.title, { ls: -1.4, stagger: 0.045 });
      s.cards.forEach((d, i) => {
        const x = MX + i * (CW + GAP), u = eQuint(seg(lt, ev.cards + i * ev.gap, ev.cards + i * ev.gap + 0.85));
        if (u <= 0) return;
        c.save(); c.globalAlpha *= cl(u * 1.6); c.translate(0, (1 - u) * 70);
        card(c, x, Y, CW, CH, 20);
        c.save(); rr(c, x, Y, CW, CH, 20); c.clip();
        photo(c, d, x, Y, CW, PH, { z: [1.14, 1.02], f: [[0.5, 0.5], [0.5, 0.5]] }, seg(lt, 0, s.dur + 0.6));
        c.restore();
        numL(c, money(d.price), x + PAD - 1, Y + PH + 56, 34, 800, P.ink, 'left', -0.8, true);
        txt(c, `${d.beds} beds · ${d.baths} baths`, x + PAD, Y + PH + 90, F(500, 22), P.ink2, 'left');
        txt(c, `${fmtInt(d.sqft)} sq ft`, x + PAD, Y + PH + 120, F(500, 22), P.ink2, 'left');
        c.fillStyle = P.line; c.fillRect(x + PAD, Y + PH + 142, CW - PAD * 2, 1.5);
        txt(c, d.tag, x + PAD, Y + PH + 180, F(700, 22), P.accent, 'left');
        const us = seg(lt, ev.status + i * ev.statusGap, ev.status + i * ev.statusGap + 0.45);
        if (us > 0) {
          const e = eBack(us, 1.6), w = 92, h = 40;
          c.save(); c.globalAlpha *= cl(us * 2.5); c.translate(x + 16 + w / 2, Y + 16 + h / 2); c.scale(lerp(0.7, 1, e), lerp(0.7, 1, e));
          card(c, -w / 2, -h / 2, w, h, h / 2, P.bg, 0.8);
          c.fillStyle = P.ok; c.beginPath(); c.arc(-w / 2 + 22, 0, 5, 0, TAU); c.fill();
          txt(c, 'Sold', -w / 2 + 36, 7, F(700, 20), P.ink, 'left'); c.restore();
        }
        c.restore();
      });
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('tock', t + ev.title + 0.15, { f: 680, gain: 0.16 });
      s.cards.forEach((_, i) => {
        k.play('swish', t + ev.cards + i * ev.gap, { gain: 0.18, dur: 0.16, pan: -0.5 + i * 0.5 });
        k.play('pop', t + ev.status + i * ev.statusGap + 0.12, { f: 700 + i * 90, gain: 0.22, pan: -0.5 + i * 0.5 });
      });
    },
  };

  // CTA: headshot in a drawn ring on a soft panel, headline, a call button with a light sweep, the logo lockup on the final chord
  T.cta = {
    ev: { ring: 0.15, kicker: 0.3, head: 0.42, sub: 1.15, button: 1.45, web: 1.75, shine: 2.6, lockup: 3.35 },
    bg(c) { c.fillStyle = P.bg; c.fillRect(0, 0, 1280, 720); c.fillStyle = P.bg2; c.fillRect(0, 0, 512, 720); },
    fg(c, s, lt) {
      const ev = this.ev, cx = 256, cy = 300, R = 136, X = 584;
      const uh = eQuint(seg(lt, ev.ring - 0.05, ev.ring + 0.7));
      if (uh > 0) {
        c.save(); c.globalAlpha *= uh; c.translate(cx, cy); const sc = lerp(0.9, 1, uh); c.scale(sc, sc);
        c.save(); c.shadowColor = 'rgba(16,24,40,0.16)'; c.shadowBlur = 36; c.shadowOffsetY = 14;
        c.beginPath(); c.arc(0, 0, R, 0, TAU); c.fillStyle = P.bg; c.fill(); c.restore();
        c.beginPath(); c.arc(0, 0, R, 0, TAU); c.clip();
        photo(c, s.photo, -R, -R, R * 2, R * 2, { z: [1.06, 1.0], f: [[0.5, 0.42], [0.5, 0.42]] }, seg(lt, 0, s.dur));
        c.restore();
        const ur = eQuint(seg(lt, ev.ring, ev.ring + 0.9));
        c.save(); c.strokeStyle = P.accent; c.lineWidth = 4; c.lineCap = 'round';
        c.beginPath(); c.arc(cx, cy, R + 12, -Math.PI / 2, -Math.PI / 2 + TAU * ur); c.stroke(); c.restore();
      }
      fadeUp(c, s.caption, cx, 508, F(600, 26), P.ink, seg(lt, ev.ring + 0.45, ev.ring + 1.05), 'center');
      kickerDot(c, s.kicker, X, 180, seg(lt, ev.kicker, ev.kicker + 0.8));
      s.lines.forEach((ln, i) => riseW(c, ln, X - 3, 258 + i * 76, 72, 800, P.ink, lt, ev.head + i * 0.14, { ls: -2.4 }));
      fadeUp(c, s.sub, X, 390, F(500, 26), P.ink2, seg(lt, ev.sub, ev.sub + 0.6));
      const ub = seg(lt, ev.button, ev.button + 0.55);
      if (ub > 0) {
        const w = tw(c, s.button, F(700, 26)) + 72, h = 68, by = 424, e = eBack(ub);
        c.save(); c.globalAlpha *= cl(ub * 2.5); c.translate(X + w / 2, by + h / 2); c.scale(lerp(0.85, 1, e), lerp(0.85, 1, e));
        c.save(); c.shadowColor = 'rgba(36,87,245,0.35)'; c.shadowBlur = 24; c.shadowOffsetY = 10; pill(c, -w / 2, -h / 2, w, h, P.accent); c.restore();
        const sh = seg(lt, ev.shine, ev.shine + 0.7);
        if (sh > 0 && sh < 1) {
          c.save(); rr(c, -w / 2, -h / 2, w, h, h / 2); c.clip();
          const gx = lerp(-w / 2 - 80, w / 2 + 80, eIO(sh)), g = c.createLinearGradient(gx - 70, 0, gx + 70, 0);
          g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,0.38)'); g.addColorStop(1, 'rgba(255,255,255,0)');
          c.fillStyle = g; c.fillRect(-w / 2, -h / 2, w, h); c.restore();
        }
        txt(c, s.button, 0, 9, F(700, 26), P.bg, 'center'); c.restore();
      }
      fadeUp(c, s.web, X, 540, F(500, 24), P.ink2, seg(lt, ev.web, ev.web + 0.6));
      const ul = seg(lt, ev.lockup - 0.2, ev.lockup + 0.6);
      if (ul > 0) {
        const e = eQuint(ul);
        c.save(); c.globalAlpha *= cl(ul * 1.8); c.fillStyle = P.line; c.fillRect(X, 584, (1280 - MX - X) * e, 1.5); c.restore();
        mark(c, X + 22, 636, 44, seg(lt, ev.lockup - 0.1, ev.lockup + 0.7));
        c.save(); c.globalAlpha *= cl(ul * 1.8);
        txt(c, B.wordmark, X + 60, 647 + (1 - e) * 10, F(800, 30), P.ink, 'left', -0.6);
        txt(c, B.sub, X + 72 + tw(c, B.wordmark, F(800, 30), -0.6), 646 + (1 - e) * 10, F(600, 20), P.ink2, 'left', 4);
        c.restore();
      }
    },
    sound(k, s) {
      const t = s.t0, ev = this.ev;
      k.play('stroke', t + ev.ring, { material: 'pen', dur: 0.7, gain: 0.25 });
      k.play('tock', t + ev.head + 0.15, { f: 680, gain: 0.16 });
      k.play('select', t + ev.button + 0.12, { gain: 0.5 });
      k.play('sparkle', t + ev.shine + 0.15, { n: 4, gain: 0.2 });
      k.play('success', t + ev.lockup + 0.05, { f: 'D6', gain: 0.32 });
    },
  };

  // ---------- scenes, transitions and the persistent brand badge ----------
  function drawScene(c, i, t) {
    const s = SC[i], lt = t - s.t0, tp = T[s.template];
    c.save(); tp.bg(c, s, lt); c.restore();
    const xo = s.exit ? eInCubic(seg(lt, s.dur - 0.32, s.dur - 0.02)) : 0;
    if (xo < 1) { c.save(); c.globalAlpha = 1 - xo; c.translate(0, -16 * xo); tp.fg(c, s, lt); c.restore(); }
  }
  const TRANS = {
    // an accent hairline sweeps left to right; the new scene is revealed behind it
    wipe(c, a, b, p) {
      const e = eIO(p), x = 1280 * e;
      a(c);
      if (x > 0) { c.save(); c.beginPath(); c.rect(0, 0, x, 720); c.clip(); b(c); c.restore(); }
      if (e > 0 && e < 1) {
        c.save(); c.shadowColor = 'rgba(16,26,43,0.22)'; c.shadowBlur = 24; c.fillStyle = P.bg; c.fillRect(x - 10, 0, 10, 720); c.restore();
        c.fillStyle = P.accent; c.fillRect(x - 3, 0, 3, 720);
      }
    },
    push(c, a, b, p) {
      const e = eIO(p);
      c.save(); c.translate(-1280 * 0.32 * e, 0); a(c); c.restore();
      c.fillStyle = `rgba(16,26,43,${0.14 * e})`; c.fillRect(0, 0, 1280, 720);
      const x = 1280 * (1 - e);
      c.save(); c.shadowColor = 'rgba(16,26,43,0.22)'; c.shadowBlur = 40; c.fillStyle = P.bg; c.fillRect(x, 0, 1280, 720); c.restore();
      c.save(); c.beginPath(); c.rect(x, 0, 1280 - x, 720); c.clip(); c.translate(x, 0); b(c); c.restore();
    },
    rise(c, a, b, p) {
      const e = eIO(p);
      c.save(); c.translate(0, -720 * 0.3 * e); a(c); c.restore();
      c.fillStyle = `rgba(16,26,43,${0.14 * e})`; c.fillRect(0, 0, 1280, 720);
      const y = 720 * (1 - e);
      c.save(); c.shadowColor = 'rgba(16,26,43,0.22)'; c.shadowBlur = 40; c.fillStyle = P.bg; c.fillRect(0, y, 1280, 720); c.restore();
      c.save(); c.beginPath(); c.rect(0, y, 1280, 720 - y); c.clip(); c.translate(0, y); b(c); c.restore();
    },
    fade(c, a, b, p) {
      a(c);
      const L = lay('fade'), x = L.getContext('2d'), e = eIO(p), sc = lerp(1.035, 1, e);
      x.translate(640, 360); x.scale(sc, sc); x.translate(-640, -360); b(x);
      c.save(); c.globalAlpha = e; c.drawImage(L, 0, 0, 1280, 720); c.restore();
    },
  };
  function badge(c, t) {
    const i0 = SC.findIndex((s) => s.template === 'brand' || s.template === 'brandLogo'), iE = SC.length - 1;
    if (i0 < 0 || i0 >= iE || !['end', 'cta'].includes(SC[iE].template)) return;
    const u = seg(t, SC[i0].t1 + 0.3, SC[i0].t1 + 0.9) * (1 - seg(t, SC[iE].t0 - 0.5, SC[iE].t0 - 0.15));
    if (u <= 0) return;
    const hasLogo = B.logo && (window.MEDIA || {})[B.logo], label = hasLogo ? B.name : B.wordmark, f = FB(hasLogo ? 700 : 800, hasLogo ? 16 : 18);
    const e = eQuint(u), w = tw(c, label, f) + (hasLogo ? 66 : 72);
    c.save(); c.globalAlpha *= cl(u * 1.5); c.translate(0, (1 - e) * -10);
    card(c, MX, 30, w, 46, hasLogo ? 6 : 23, P.bg, 0.8);
    if (hasLogo) { logoImg(c, B.logo, MX + 10, 36, 34, 'left'); txt(c, label, MX + 50, 59, f, P.ink, 'left'); }
    else { mark(c, MX + 24, 53, 26, 1); txt(c, label, MX + 46, 60, f, P.ink, 'left', -0.2); }
    c.restore();
  }
  function frameAt(c, W, Hh, t) {
    t = cl(t, 0, DUR - 1e-6);
    let drawn = false;
    for (let j = 1; j < SC.length && !drawn; j++) {
      const s = SC[j], h = (TR[s.in] || 0.7) / 2;
      if (s.in && t >= s.t0 - h && t < s.t0 + h) {
        TRANS[s.in](c, (cc) => drawScene(cc, j - 1, t), (cc) => drawScene(cc, j, t), (t - (s.t0 - h)) / (2 * h));
        drawn = true;
      }
    }
    if (!drawn) { let i = SC.length - 1; while (i > 0 && t < SC[i].t0) i--; drawScene(c, i, t); }
    badge(c, t);
  }

  // ---------- clip clock: every video slot maps scene time to its own media time ----------
  function visibleScenes(t) {
    const out = [];
    SC.forEach((s, i) => {
      const hin = s.in ? (TR[s.in] || 0.7) / 2 : 0, nx = SC[i + 1], hout = nx && nx.in ? (TR[nx.in] || 0.7) / 2 : 0;
      if (t >= s.t0 - hin - 0.05 && t <= s.t1 + hout + 0.05) out.push(s);
    });
    return out;
  }
  function slotsOf(s) { return [s, s.alt].concat(s.tiles || [], s.cards || []).filter((d) => d && d.clip); }
  function clipTimes(t) {
    const want = new Map(), M = window.MEDIA || {};
    for (const s of visibleScenes(t)) for (const slot of slotsOf(s)) {
      const v = M[slot.clip];
      if (!isVid(v) || !v.duration) continue;
      const mt = (slot.clipIn || 0) + (t - (s.t0 - 0.5)) * (slot.rate || 1);
      want.set(slot.clip, { time: Math.max(0, Math.min(v.duration - 0.05, mt)), rate: slot.rate || 1 });
    }
    return want;
  }
  window.PREPARE = async (t) => {
    const M = window.MEDIA || {}, jobs = [];
    for (const [name, w] of clipTimes(t)) {
      const v = M[name];
      if (!v.paused) v.pause();
      if (Math.abs(v.currentTime - w.time) < 0.004) continue;
      jobs.push(new Promise((res) => { const done = () => res(); v.addEventListener('seeked', done, { once: true }); setTimeout(done, 3000); v.currentTime = w.time; }));
    }
    await Promise.all(jobs);
  };
  window.SYNC = (t, playing, soundOn) => {
    const M = window.MEDIA || {}, want = clipTimes(t);
    for (const [name, el] of Object.entries(M)) {
      if (!el || !el.tagName || (el.tagName !== 'VIDEO' && el.tagName !== 'AUDIO')) continue;
      if (name === CONFIG.voName) {
        const vt = t - CONFIG.voOffset, on = playing && soundOn && vt >= 0 && vt < (el.duration || 0);
        el.muted = false;
        if (on) { if (el.paused) { el.currentTime = vt; el.play().catch(() => {}); } else if (Math.abs(el.currentTime - vt) > 0.25) el.currentTime = vt; }
        else if (!el.paused) el.pause();
        continue;
      }
      const w = want.get(name);
      if (!w || !playing) { if (!el.paused) el.pause(); if (w && Math.abs(el.currentTime - w.time) > 0.05) el.currentTime = w.time; continue; }
      el.playbackRate = w.rate;
      if (el.paused) { el.currentTime = w.time; el.play().catch(() => {}); }
      else if (Math.abs(el.currentTime - w.time) > 0.2) el.currentTime = w.time;
    }
  };

  registerStyle({
    id: 'brightline',
    name: 'Brightline',
    category: 'Promo video',
    description: 'A modern white template system for promos: real footage and photos, white pages and white cards with soft two-layer shadows, one accent colour, Inter with heavy tightly tracked titles, small line icons drawn on, counters that settle, bar charts that grow, map and step graphics, a persistent brand badge and a closing card.',
    motion: 'Quintic ease-outs with a little overshoot on chips and buttons: titles rise word by word out of line masks, panels and tiles open from an edge, cards rise and settle, icons draw on, counters slow as they settle, content lifts away before each wipe, and scenes change with an accent hairline wipe, a parallax push, a rise and one crossfade.',
    fonts: ['800 64px "Inter"', '700 28px "Inter"', '600 28px "Inter"', '500 24px "Inter"', '400 20px "Inter"'],
    duration: 5,
    frameT: 4.6,
    readsPixels: false,
    explainerDuration: DUR,
    explainerNote: 'A voiceover-led scene list of reusable templates driven by one CONFIG; scene starts follow the voiceover cues.',
    explainerSound(k) {
      const M = CONFIG.music, first = SC[1].t0, last = SC[SC.length - 1].t0, g = M.gain * (CONFIG.voName && (window.MEDIA || {})[CONFIG.voName] ? 0.7 : 1);
      k.music('pad', 0, first, { bpm: M.bpm, chords: M.intro, gain: g * 1.4 });
      k.music('pulse', first, last, { bpm: M.bpm, chords: M.body, gain: g });
      k.music('pad', last, DUR, { bpm: M.bpm, chords: M.outro, gain: g * 1.4 });
      for (let j = 1; j < SC.length; j++) {
        const s = SC[j], h = (TR[s.in] || 0.7) / 2;
        k.play('whoosh', s.t0 - h, { dur: 2 * h, gain: s.in === 'fade' ? 0.1 : 0.18 });
      }
      SC.forEach((s) => T[s.template].sound(k, s));
    },
    explainer(ctx, W, Hh, t) { frameAt(ctx, W, Hh, t); },
    draw(ctx, W, Hh, t) { const s = SC[5]; frameAt(ctx, W, Hh, s.t0 + 0.6 + (t / 5) * (s.dur - 0.9)); },
  });
  window.BRIGHTLINE = { CONFIG, SC, T };
}
