// The picture guide for JLCPCB's preview: node guide.js pads.svg ink.svg marks.json out.png
const fs = require('fs'), { chromium } = require('playwright');
const [pads, ink, marks, out] = process.argv.slice(2);
const inner = f => fs.readFileSync(f, 'utf8').replace(/^[\s\S]*?<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '');
const R = '#d11a1a', B = '#0057b8', M = JSON.parse(fs.readFileSync(marks));
let o = '', put = (x, y, s, t, c = R) => `<text x="${x}" y="${y}" font-size="${s}" fill="${c}" stroke="#fff" stroke-width=".5" paint-order="stroke" font-weight="700" text-anchor="middle">${t}</text>`;
for (const { ref, pads: P } of M) {
  const one = P.find(p => p.n === '1');
  if (ref[0] === 'J') {
    const up = one.y < 50, x = ref === 'J101' ? 10 : (P[0].x + P[1].x) / 2, e = ref === 'J101' ? 9.6 : up ? -0.4 : 100.4, d = up ? 1 : -1;
    o += `<path d="M${x} ${e - 3.2 * d}V${e}m-1.2 ${-1.3 * d}l1.2 ${1.3 * d}l1.2 ${-1.3 * d}" fill="none" stroke="${B}" stroke-width=".6"/>`;
  } else if (ref[0] === 'C') o += put(one.x, one.y + 1.3, 4, '+');
  else if (ref[0] === 'D' && !['D310', 'D320'].includes(ref)) {
    const other = P.find(p => p.n === '2'), across = Math.abs(one.x - other.x) > Math.abs(one.y - other.y), L = Math.max(1.4, across ? one.h : one.w) + .5;
    o += across ? `<rect x="${one.x - .4}" y="${one.y - L / 2}" width=".8" height="${L}" fill="${R}"/>` : `<rect x="${one.x - L / 2}" y="${one.y - .4}" width="${L}" height=".8" fill="${R}"/>`;
  } else o += `<circle cx="${one.x}" cy="${one.y}" r=".6" fill="${R}" stroke="#fff" stroke-width=".15"/>`;
  if (ref === 'Q205' || ref === 'Q207') {
    const t = P.filter(p => p.n === '2').sort((a, b) => b.w * b.h - a.w * a.h)[0];
    o += `<rect x="${t.x - 3.2}" y="${t.y - 3.2}" width="6.4" height="6.4" fill="${B}" fill-opacity=".85"/>` + put(t.x, t.y - .5, 1.7, ref, '#fff').replace(/stroke="#fff" stroke-width=".5"/, '') + put(t.x, t.y + 1.6, 1.5, 'TAB', '#fff').replace(/stroke="#fff" stroke-width=".5"/, '');
  }
}
const key = [['<circle cx="1.5" cy="0" r=".8" fill="' + R + '"/>', 'Pin 1 of a chip or transistor. Match it to the dot or notch.'], [`<rect x="1.1" y="-1.3" width=".8" height="2.6" fill="${R}"/>`, 'The striped end of a diode, or the - side of a light.'],
  [`<text x="1.5" y="1.3" font-size="4" font-weight="700" fill="${R}" text-anchor="middle">+</text>`, 'The + leg of a round capacitor. The can is striped on the other side.'], [`<rect x="0" y="-1.3" width="3" height="2.6" fill="${B}"/>`, 'Q205 and Q207: the big metal tab goes here. CHECK THESE FIRST.'],
  [`<path d="M1.5 -1.4V1.2m-1 -1l1 1l1 -1" fill="none" stroke="${B}" stroke-width=".5"/>`, 'Wires go into the screw terminals from this side.']];
const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4 -13 108 137" width="1512" height="1918" font-family="Arial,Liberation Sans,sans-serif"><rect x="-4" y="-13" width="108" height="137" fill="#fff"/>
<text x="0" y="-8" font-size="4.2" font-weight="700">Which way every part must sit</text><text x="0" y="-4.8" font-size="2.1">Compare with JLCPCB's preview, seen from the top. Parts without a mark can sit either way.</text>
<g opacity=".5">${inner(pads)}</g><g>${inner(ink)}</g>${o}
${key.map(([s, t], i) => `<g transform="translate(1 ${105 + 4 * i})">${s}<text x="5" y=".8" font-size="2.3">${t}</text></g>`).join('')}</svg>`;
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1512, height: 1918 } }); await p.setContent(`<body style="margin:0">${svg}`); await p.screenshot({ path: out }); await b.close(); })();
