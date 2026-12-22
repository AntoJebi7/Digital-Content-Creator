// Drawn subjects. Each returns SVG for a 1000 x 1000 box in the brand's colours:
// p = {bg, ink, a, b, c, paper}. Scenes fill the box, cut-outs leave the ground empty.
const rep = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join('');
const rot = (deg, s) => `<g transform="rotate(${deg} 500 500)">${s}</g>`;
const ring = (r, f, cx = 500, cy = 500) => `<circle cx="${cx}" cy="${cy}" r="${r}" fill="${f}"/>`;
const pol = (r, deg, cx = 500, cy = 500) => [cx + r * Math.cos(deg * Math.PI / 180), cy + r * Math.sin(deg * Math.PI / 180)].map((v) => v.toFixed(1)).join(' ');

const ART = {
  // open fish tin seen from above
  tin: (p) => {
    const fish = (x, f) => `<g transform="translate(${x} 0) ${f ? 'rotate(180 0 520)' : ''}">
      <path d="M-62 250 Q-66 190 0 150 Q66 190 62 250 L56 800 Q0 840 -56 800Z" fill="${p.c}"/>
      <path d="M0 150 Q66 190 62 250 L56 800 Q30 820 0 822Z" fill="${p.ink}" opacity=".78"/>
      <path d="M-62 292 Q0 336 62 292" fill="none" stroke="${p.bg}" stroke-width="9"/><circle cx="-24" cy="232" r="15" fill="${p.paper}"/><circle cx="-24" cy="232" r="7" fill="${p.ink}"/>
      ${rep(9, (i) => `<path d="M-40 ${380 + i * 44} l26 20 l26 -20" fill="none" stroke="${p.paper}" stroke-width="5" opacity=".55"/>`)}</g>`;
    return rot(-14, `<rect x="150" y="70" width="700" height="860" rx="130" fill="${p.ink}"/><rect x="172" y="92" width="656" height="816" rx="112" fill="${p.paper}"/>
      <rect x="196" y="116" width="608" height="768" rx="92" fill="${p.a}"/>${[278, 426, 574, 722].map((x, i) => fish(x, i % 2)).join('')}
      <path d="M150 700 Q150 930 280 930 H720 Q850 930 850 800 V760 Q700 870 500 850 Q290 830 150 700Z" fill="${p.b}"/>
      <path d="M150 700 Q290 830 500 850 Q700 870 850 760" fill="none" stroke="${p.paper}" stroke-width="16"/>
      <ellipse cx="545" cy="894" rx="62" ry="24" fill="none" stroke="${p.paper}" stroke-width="12"/>`);
  },
  // coffee from above
  cup: (p) => `${ring(470, p.paper)}${ring(470, p.ink).replace('/>', ' opacity=".06"/>')}${ring(438, p.paper)}${ring(300, p.ink).replace('/>', ' opacity=".12"/>')}
      <g transform="rotate(38 500 500)"><rect x="730" y="452" width="190" height="96" rx="48" fill="${p.a}"/><rect x="770" y="476" width="118" height="48" rx="24" fill="${p.paper}"/></g>
      ${ring(278, p.a)}${ring(246, p.ink)}<path d="M500 254 A246 246 0 1 0 746 500 A200 200 0 1 1 500 254Z" fill="${p.b}"/>
      ${ring(118, p.b, 540, 452)}${ring(62, p.paper, 540, 452)}
      <g transform="rotate(-32 500 500)"><rect x="488" y="842" width="24" height="10" fill="${p.ink}"/><rect x="180" y="868" width="500" height="22" rx="11" fill="${p.ink}"/><ellipse cx="725" cy="879" rx="84" ry="46" fill="${p.ink}"/></g>`,
  // arched window to the sea
  arch: (p) => `<rect width="1000" height="1000" fill="${p.a}"/><path d="M640 0 H1000 V1000 H860Z" fill="${p.ink}" opacity=".1"/>
      <path d="M190 1000 V430 A310 310 0 0 1 810 430 V1000Z" fill="${p.ink}" opacity=".22" transform="translate(26 14)"/>
      <clipPath id="ac"><path d="M190 1000 V430 A310 310 0 0 1 810 430 V1000Z"/></clipPath><g clip-path="url(#ac)"><rect width="1000" height="1000" fill="${p.b}"/>${ring(118, p.paper, 590, 430)}
      <rect y="560" width="1000" height="440" fill="${p.c}"/>${rep(8, (i) => `<rect x="${590 - 105 + i * 11 + (i % 2) * 22}" y="${578 + i * 25}" width="${210 - i * 24}" height="10" fill="${p.paper}" opacity=".85"/>`)}
      <path d="M190 560 L330 480 L420 520 L500 560Z" fill="${p.ink}"/><rect x="190" y="806" width="620" height="20" fill="${p.paper}"/>${rep(12, (i) => `<rect x="${206 + i * 54}" y="826" width="12" height="174" fill="${p.paper}"/>`)}</g>
      <path d="M190 1000 V430 A310 310 0 0 1 270 222 Q300 620 236 1000Z" fill="${p.paper}"/><path d="M236 1000 Q300 620 270 222 L300 192 Q352 640 300 1000Z" fill="${p.paper}" opacity=".62"/>`,
  // white house in hard sun
  house: (p) => `<rect width="1000" height="1000" fill="${p.b}"/>${ring(74, p.paper, 176, 170)}<path d="M0 790 H1000 V1000 H0Z" fill="${p.c}"/>
      <rect x="250" y="250" width="560" height="560" fill="${p.paper}"/><path d="M810 250 L1000 330 V810 H810Z" fill="${p.a}"/><path d="M250 250 H810 V286 H250Z" fill="${p.ink}" opacity=".9"/>
      <path d="M250 286 H620 L250 560Z" fill="${p.ink}" opacity=".1"/><rect x="330" y="360" width="150" height="170" fill="${p.ink}"/><path d="M330 360 H480 L330 470Z" fill="${p.a}"/>
      <rect x="560" y="360" width="190" height="80" fill="${p.ink}"/><path d="M590 810 V640 A70 70 0 0 1 730 640 V810Z" fill="${p.a}"/><path d="M660 570 A70 70 0 0 1 730 640 V810 H660Z" fill="${p.ink}" opacity=".35"/>
      ${rep(5, (i) => `<rect x="${570 - i * 26}" y="${810 + i * 24}" width="${180 + i * 52}" height="24" fill="${i % 2 ? p.paper : p.a}"/>`)}
      <rect x="126" y="690" width="16" height="130" fill="${p.ink}"/>${[[134, 600, 110], [70, 680, 70], [205, 676, 78]].map(([x, y, r]) => ring(r, p.ink, x, y)).join('')}${ring(18, p.a, 100, 590)}${ring(18, p.a, 180, 650)}${ring(18, p.a, 128, 690)}`,
  // weight plate end-on
  plate: (p) => `${ring(480, p.a)}${ring(452, p.ink)}${ring(440, p.a)}<path id="pt" d="M500 160 A340 340 0 1 1 499 160" fill="none"/>
      <text font-size="150" font-weight="900" fill="${p.paper}" letter-spacing="6"><textPath data-fit="off" href="#pt" startOffset="0">20 KG</textPath></text><text font-size="150" font-weight="900" fill="${p.paper}" letter-spacing="6"><textPath data-fit="off" href="#pt" startOffset="50%">20 KG</textPath></text>
      ${ring(270, p.ink)}${ring(256, p.b)}${rep(6, (i) => `<g transform="rotate(${i * 60} 500 500)"><rect x="470" y="272" width="60" height="96" rx="30" fill="${p.ink}"/></g>`)}
      ${ring(108, p.paper)}${ring(78, p.ink)}${ring(56, p.c)}<path d="M500 444 A56 56 0 0 1 500 556Z" fill="${p.paper}" opacity=".5"/>`,
  // combed hair
  hair: (p) => `<rect width="1000" height="1000" fill="${p.a}"/>${rep(17, (i) => { const y = -260 + i * 84; return `<path d="M-40 ${y + 90} C240 ${y - 90} 380 ${y + 330} 640 ${y + 160} S960 ${y + 30} 1060 ${y + 170}" fill="none" stroke="${[p.ink, p.b, p.a, p.c][i % 4]}" stroke-width="${i % 3 ? 62 : 84}"/>`; })}
      <g transform="translate(560 90) rotate(24)"><rect width="330" height="120" rx="30" fill="${p.paper}"/>${rep(16, (i) => `<rect x="${12 + i * 19.6}" y="100" width="11" height="300" rx="5" fill="${p.paper}"/>`)}<rect x="0" y="100" width="22" height="310" rx="10" fill="${p.paper}"/><rect x="308" y="100" width="22" height="310" rx="10" fill="${p.paper}"/></g>`,
  // tooth and mirror
  tooth: (p) => `${ring(470, p.b)}<path d="M500 262 C400 190 236 214 226 384 C218 520 286 560 300 690 C312 800 330 880 384 880 C452 880 430 660 500 660 C570 660 548 880 616 880 C670 880 688 800 700 690 C714 560 782 520 774 384 C764 214 600 190 500 262Z" fill="${p.paper}"/>
      <path d="M500 262 C600 190 764 214 774 384 C782 520 714 560 700 690 C688 800 670 880 616 880 C600 880 590 860 584 832 C660 760 640 600 680 500 C720 380 640 270 500 262Z" fill="${p.a}" opacity=".22"/>
      <g transform="rotate(34 760 300)"><rect x="744" y="400" width="32" height="560" rx="16" fill="${p.ink}"/>${ring(140, p.ink, 760, 300)}${ring(116, p.c, 760, 300)}<path d="M690 372 L826 236 L842 270 L720 392Z" fill="${p.paper}" opacity=".8"/></g>`,
  // pots on a shelf
  pots: (p) => `<rect width="1000" height="1000" fill="${p.b}"/><rect y="800" width="1000" height="200" fill="${p.ink}"/>
      <path d="M96 800 C20 640 60 520 150 470 V360 H290 V470 C380 520 420 640 344 800Z" fill="${p.a}"/><path d="M220 360 H290 V470 C380 520 420 640 344 800 H250 C330 640 300 520 220 470Z" fill="${p.ink}" opacity=".18"/><ellipse cx="220" cy="360" rx="70" ry="17" fill="${p.ink}"/>
      <path d="M420 800 V250 Q420 210 450 200 V110 H550 V200 Q580 210 580 250 V800Z" fill="${p.paper}"/><path d="M510 110 H550 V200 Q580 210 580 250 V800 H510Z" fill="${p.ink}" opacity=".12"/><ellipse cx="500" cy="110" rx="50" ry="12" fill="${p.ink}"/>${rep(5, (i) => `<rect x="420" y="${330 + i * 72}" width="160" height="${26 - i * 4}" fill="${p.c}"/>`)}
      <path d="M640 520 H960 C960 690 900 800 800 800 C700 800 640 690 640 520Z" fill="${p.c}"/><path d="M800 520 H960 C960 690 900 800 800 800 C870 740 870 620 800 520Z" fill="${p.ink}" opacity=".2"/><ellipse cx="800" cy="520" rx="160" ry="30" fill="${p.ink}"/>`,
  // pencil, set square, protractor
  maths: (p) => `<rect width="1000" height="1000" fill="${p.a}"/><path d="M0 1000 A620 620 0 0 1 1000 640 V1000Z" fill="${p.b}"/>
      <path d="M90 900 H700 L90 290Z" fill="${p.c}"/><path d="M190 800 H460 L190 530Z" fill="${p.a}"/>${rep(12, (i) => `<rect x="${120 + i * 40}" y="868" width="6" height="${i % 2 ? 20 : 32}" fill="${p.ink}"/>`)}
      <g transform="rotate(42 560 440)"><rect x="470" y="60" width="180" height="640" fill="${p.paper}"/><rect x="470" y="60" width="60" height="640" fill="${p.ink}" opacity=".14"/><rect x="590" y="60" width="60" height="640" fill="${p.ink}" opacity=".28"/>
      <rect x="470" y="-10" width="180" height="78" fill="${p.ink}"/><path d="M470 -10 V-60 Q470 -110 520 -110 H600 Q650 -110 650 -60 V-10Z" fill="${p.c}"/><path d="M470 700 H650 L560 890Z" fill="${p.b}"/><path d="M533 832 H587 L560 890Z" fill="${p.ink}"/></g>`,
  // record
  record: (p) => `${ring(485, p.ink)}${rep(9, (i) => `<circle cx="500" cy="500" r="${465 - i * 27}" fill="none" stroke="${p.paper}" stroke-width="2.5" opacity="${i % 3 ? .16 : .4}"/>`)}
      <path d="M500 500 L${pol(478, -62)} A478 478 0 0 1 ${pol(478, -34)}Z" fill="${p.paper}" opacity=".13"/><path d="M500 500 L${pol(478, 118)} A478 478 0 0 1 ${pol(478, 146)}Z" fill="${p.paper}" opacity=".13"/>
      ${ring(196, p.a)}<path d="M304 500 A196 196 0 0 0 696 500Z" fill="${p.b}"/>${ring(26, p.paper)}`,
  // wheel
  wheel: (p) => `${rep(40, (i) => `<g transform="rotate(${i * 9} 500 500)"><path d="M478 8 H522 L514 60 H486Z" fill="${p.ink}"/></g>`)}${ring(470, p.ink)}${ring(404, p.paper).replace('/>', ' opacity=".14"/>')}${ring(396, p.ink)}${ring(318, p.c)}${ring(292, p.ink)}
      ${rep(5, (i) => `<g transform="rotate(${i * 72} 500 500)"><path d="M452 470 L418 206 Q500 176 582 206 L548 470Z" fill="${p.paper}"/><path d="M500 188 Q548 190 582 206 L548 470 H500Z" fill="${p.c}"/></g>`)}
      ${ring(104, p.paper)}${ring(66, p.a)}${rep(5, (i) => ring(13, p.ink, ...pol(86, i * 72 - 54).split(' ')))}`,
  // a month, one day taken
  month: (p) => `<rect width="1000" height="1000" fill="${p.b}"/>${rep(49, (i) => { const x = 40 + (i % 7) * 134, y = 40 + Math.floor(i / 7) * 134, on = [9, 10, 15, 25, 26, 27, 33, 37].includes(i); return i === 24 ? '' : `<rect x="${x}" y="${y}" width="116" height="116" rx="18" fill="${on ? p.c : p.paper}" opacity="${on ? 1 : .92}"/>`; })}
      <g transform="rotate(-9 500 500)"><rect x="372" y="380" width="290" height="290" rx="40" fill="${p.ink}" opacity=".25" transform="translate(18 22)"/><rect x="372" y="380" width="290" height="290" rx="40" fill="${p.a}"/><path d="M446 530 L502 586 L596 470" fill="none" stroke="${p.paper}" stroke-width="40" stroke-linecap="square"/></g>`,
};
const SCENE = new Set(['arch', 'house', 'hair', 'pots', 'maths', 'month']);
