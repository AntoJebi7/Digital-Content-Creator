// Meta's own limits for WhatsApp business messages, read from its guides in December 2026.
// A film must not show a message that WhatsApp would refuse.
const len = (s) => [...String(s ?? '')].length;
export function checkWhatsApp(messages) {
  const bad = []; const max = (what, s, n) => { if (len(s) > n) bad.push(`${what} has ${len(s)} characters, the limit is ${n}: "${String(s).slice(0, 40)}"`); }, few = (what, n, top) => { if (n > top) bad.push(`${what}: ${n}, the limit is ${top}`); };
  for (const m of messages) {
    if (m.from === 'them' && (m.header || m.footer || m.buttons || m.offer || m.cards || m.call)) {
      const b = m.buttons || [], n = (t) => b.filter((x) => x.type === t).length, list = n('list') > 0;
      max('message text', m.text, m.offer ? 600 : 1024); max('footer', m.footer, 60); if (typeof m.header === 'string') max('text header', m.header, 60); if (!m.text) bad.push('a business message needs text');
      few('buttons', b.length, 10); few('link buttons', n('url'), 2); few('phone buttons', n('phone'), 1); few('copy buttons', n('copy'), 1); b.forEach((x) => max('button label', x.text, list ? 20 : 40));
      const kinds = b.map((x) => x.type === 'reply'); if (kinds.filter((k, i) => i && k !== kinds[i - 1]).length > 1) bad.push('reply buttons must sit together, not mixed between the others');
      if (list && b.length > 1) bad.push('a list message has only its list button'); if (n('flow') && b.length > 1 && b.some((x) => x.type === 'flow') && n('flow') > 1) bad.push('one Flow button per message');
      if (m.offer) { max('offer text', m.offer.text, 16); max('offer code', m.offer.code, 15); if (m.footer) bad.push('a limited-time offer cannot have a footer'); if (m.header && !['image', 'video'].includes(m.header.kind)) bad.push('a limited-time offer takes an image or video header'); }
      if (m.call && (b.length || m.cards || m.header)) bad.push('a call request cannot be mixed with buttons, cards or a header');
      if (m.cards) { if (m.cards.length < 2) bad.push('a carousel needs at least 2 cards'); few('cards', m.cards.length, 10); const shape = (c) => (c.buttons || []).map((x) => x.type).join() + !!c.price; if (new Set(m.cards.map(shape)).size > 1) bad.push('every card needs the same kind and number of buttons'); m.cards.forEach((c) => { few('buttons on a card', (c.buttons || []).length, 2); (c.buttons || []).forEach((x) => max('card button', x.text, 25)); max('card text', c.text, 160); }); }
      if (m.sections) { few('list sections', m.sections.length, 10); few('list rows', m.sections.reduce((a, s) => a + s.rows.length, 0), 10); m.sections.forEach((s) => { max('section title', s.title, 24); s.rows.forEach(([a, d]) => { max('list row', a, 24); max('list row description', d, 72); }); }); }
    }
    if (m.do === 'flow') for (const s of m.screens) for (const p of s.parts) { if (['heading', 'subheading'].includes(p.kind)) max(p.kind, p.text, 80); if (['text', 'area', 'dropdown'].includes(p.kind)) max('Flow field label', p.label, 20); if (['radio', 'check', 'chips'].includes(p.kind)) p.options.forEach((o) => max('Flow choice', [].concat(o)[0], 30)); if (p.kind === 'optin') max('opt-in text', p.text, 120); if (p.help) max('Flow help text', p.help, 80); max('Flow button', s.next, 35); }
  }
  return bad;
}
