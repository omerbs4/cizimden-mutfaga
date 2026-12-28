// Kurşun kalem çizimi. Çizgiler Blender modelinden gelir (blender/kitchen.py "lines"), el titremesi burada eklenir.
// Kırmızı kanal: çizgiler, yeşil kanal: ölçüler ve notlar. Renkleri sahne verir.
const rnd = (s) => { const x = Math.sin(s * 91.7 + 4.1) * 43758.5; return x - Math.floor(x); };
const ease = (t) => t * (2 - t);
function stroke(c, x0, y0, x1, y1, seed, t, w, a) {
  const L = Math.hypot(x1 - x0, y1 - y0); if (L < 3 || t <= 0) return;
  const nx = -(y1 - y0) / L, ny = (x1 - x0) / L, o = Math.min(9, L * .05) * rnd(seed + 9), dx = (x1 - x0) / L, dy = (y1 - y0) / L;
  const ax = x0 - dx * o, ay = y0 - dy * o, n = Math.max(3, Math.round(L / 26)), amp = Math.min(2.6, 1 + L * .003), M = L + o * 2, end = ease(Math.min(1, t));
  c.lineWidth = w; c.globalAlpha = a; c.beginPath();
  for (let i = 0; i <= n; i++) { const k = (i / n) * end, off = (rnd(seed + i * 1.7) - .5) * amp + Math.sin(k * 3 + seed) * amp * .7; c.lineTo(ax + dx * M * k + nx * off, ay + dy * M * k + ny * off); }
  c.stroke();
}
export function drawSketch(cv, data, p) {
  const c = cv.getContext('2d'), W = cv.width, H = cv.height; c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.fillStyle = '#000'; c.fillRect(0, 0, W, H);
  c.globalCompositeOperation = 'lighter'; c.lineCap = 'round'; c.strokeStyle = '#f00'; const N = data.lines.length;
  const T = p * 1.35;
  data.lines.forEach((l, i) => { const t = (T - (i / N) * .8) / .2; if (t <= 0) return; const [, a, b, d, e] = l; stroke(c, a * W, b * H, d * W, e * H, i * 3.1, t, 3.1, .74); stroke(c, a * W + 1.5, b * H - 1, d * W - 1, e * H + 1.5, i * 5.3 + 2, t - .15, 1.7, .42); });
  c.strokeStyle = c.fillStyle = '#0f0'; c.font = '46px "Patrick Hand"'; c.textAlign = 'center'; c.textBaseline = 'middle';
  data.dims.forEach(([a, b, d, e, s], i) => {
    const t = (T - .86 - i * .035) / .14; if (t <= 0 || Math.max(b, e) > 1.05) return;
    const x0 = a * W, y0 = b * H, x1 = d * W, y1 = e * H, L = Math.hypot(x1 - x0, y1 - y0), nx = -(y1 - y0) / L, ny = (x1 - x0) / L; stroke(c, x0, y0, x1, y1, i * 7 + 50, t, 2.4, .85);
    for (const [x, y] of [[x0, y0], [x1, y1]]) stroke(c, x - nx * 11 - ny * 5, y - ny * 11 + nx * 5, x + nx * 11 + ny * 5, y + ny * 11 - nx * 5, i + x, t, 2.4, .85);
    c.globalAlpha = Math.min(1, Math.max(0, t)); let an = Math.atan2(y1 - y0, x1 - x0); if (an > 1.2 || an < -1.2) an = -Math.PI / 2; const side = s === '80' || (s === '60' && y0 > H / 2) ? 1 : -1;
    c.save(); c.translate((x0 + x1) / 2 + (an === -Math.PI / 2 ? -30 : nx * 30 * side), (y0 + y1) / 2 + (an === -Math.PI / 2 ? 0 : ny * 30 * side)); c.rotate(an); c.fillText(s, 0, 0); c.restore();
  });
  c.globalAlpha = Math.min(1, Math.max(0, (T - 1.2) / .12)); c.textAlign = 'left'; c.save(); c.translate(W * .415, H * .075); c.rotate(-.02); c.fillText('kapak ceviz, kulpsuz', 0, 0); c.fillText('tezgâh kuvars', 6, 50); c.restore(); c.globalAlpha = 1;
}
