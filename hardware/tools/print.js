// Puts the board drawing on one page at real size. All positions are millimetres.
const fs = require('fs'), {chromium} = require('playwright')
const [pads, ink, out] = process.argv.slice(2)
const inner = f => fs.readFileSync(f, 'utf8').replace(/^[\s\S]*?<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '')
const box = f => fs.readFileSync(f, 'utf8').match(/viewBox="([^"]+)"/)[1]
if (box(pads) !== box(ink) || !box(ink).startsWith('0')) throw Error('unexpected drawing size ' + box(ink))
const W = 215.9, X = (W - 100) / 2, Y = 34           // US Letter, also fits A4. Board corner on the page
// what should sit on the board, seen from above: x, y, width, height, words and where they go. Expected sizes, not measured
const parts = [[-0.5, 52.8, 52, 29, 'ESP32 board, 52 x 29', 18, 62], [51.5, 61.3, 30, 12, 'USB plug, 12 wide', 62.8, 72], [69.5, 74.5, 30.5, 20, 'Radio, 30 x 20', 84.75, 93.4]]
const outline = parts.map(([x, y, w, h, t, tx, ty]) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="none" stroke="#0057b8" stroke-width=".35" stroke-dasharray="1.6 1"/>
  <text x="${tx}" y="${ty}" font-size="2.3" fill="#0057b8" stroke="#fff" stroke-width=".7" paint-order="stroke" text-anchor="middle">${t}</text>`).join('')
const ticks = (n, f) => Array.from({length: n + 1}, (_, i) => f(i * 10, i % 5 ? 1.5 : 3)).join('')
const line = d => `<path d="${d}" stroke="#000" stroke-width=".25" fill="none"/>`
const say = (x, y, s, t, more = '') => `<text x="${x}" y="${y}" font-size="${s}" ${more}>${t}</text>`
const todo = [
  'Print at "Actual size" or 100 %. Turn "Fit to page" off.',
  'Measure both lines with a ruler. Both must be 100 mm. If not, fix the print scale and print again.',
  'ESP32 board: push its pins through the two 15-hole rows. All 30 must line up. Antenna end to the left.',
  'ESP32 board: the pin names on the real board match sheet 3 of the schematic, on both sides.',
  'Plug the USB cable in. The plug must not touch the radio (blue dashed boxes).',
  'Radio: all 8 pins line up. Pins and names match sheet 3. Its antenna connector points off the right edge.',
  'Screw terminals: there is room for your wires and a screwdriver.',
  'Zip tie fits through the two holes next to DC IN.',
  'In the box: put the left hole (4.5 mm in, 38 mm down) on the screw spot. The antenna must pass through the side hole.',
  'Corner holes match your standoffs (3.2 mm holes, 92 mm apart).',
]
const page = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}mm" height="279.4mm" viewBox="0 0 ${W} 279.4" font-family="Liberation Sans, Arial, sans-serif">
${say(20, 14, 5, 'Alarm Rescue Board, draft 3.1, real size', 'font-weight="700"')}
${say(20, 19.5, 3, 'Seen from above, the side with the parts. Not mirrored. Blue boxes are expected sizes, not measured.')}
<g transform="translate(${X} ${Y})">
<g>${inner(pads).replace(/#000000/gi, '#a8a8a8')}</g><g>${inner(ink)}</g>${outline}
${[[4, 4], [96, 4], [4, 96], [96, 96], [11, 5.2], [20, 5.2], [4.5, 38.2, 1.85]].map(([x, y, r = 1.6]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="#000" stroke-width=".2"/>`).join('')}
<g transform="translate(0 108)">${line('M0 0H100' + ticks(10, (p, l) => `M${p} ${-l}V${l}`))}${say(50, 7, 3.4, 'This line must be exactly 100 mm', 'text-anchor="middle" font-weight="700"')}</g>
<g transform="translate(-8 0)">${line('M0 0V100' + ticks(10, (p, l) => `M${-l} ${p}H${l}`))}${say(-50, -5, 3.4, 'This line must be exactly 100 mm', 'text-anchor="middle" font-weight="700" transform="rotate(-90)"')}</g>
</g>
${todo.map((t, i) => `<rect x="20" y="${160 + i * 8.5}" width="3.6" height="3.6" fill="none" stroke="#000" stroke-width=".3"/>` + say(26, 163.1 + i * 8.5, 3.5, t)).join('')}
${say(20, 163 + todo.length * 8.5 + 3, 3.2, 'Nothing has been ordered. If anything does not fit, write down how many millimetres it is off.')}
</svg>`
;(async () => {
  const b = await chromium.launch(), p = await b.newPage()
  await p.setContent(`<style>@page{size:215.9mm 279.4mm;margin:0}*{margin:0}svg{display:block}</style>${page}`)
  await p.pdf({path: out, preferCSSPageSize: true, printBackground: true})
  await b.close()
})()
