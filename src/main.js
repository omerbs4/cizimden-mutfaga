import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import Lenis from 'lenis';
import { createScene } from './scene.js';
gsap.registerPlugin(ScrollTrigger);
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = gsap.utils.clamp(0, 1), tl = (n) => Math.round(n).toLocaleString('tr-TR') + ' ₺';

// ---------- harflere ayır ----------
const split = (el) => $$(':scope > span', el).flatMap((line) => { const t = line.textContent; line.textContent = ''; const out = []; t.split(/(\s+)/).forEach((w) => { if (!w.trim()) return line.append(' '); const ws = document.createElement('span'); ws.style.cssText = 'display:inline-block;white-space:nowrap'; [...w].forEach((ch) => { const s = document.createElement('span'); s.className = 'ch'; s.textContent = ch; ws.append(s); out.push(s); }); line.append(ws); }); return out; });
const heads = {};
for (const [k, s] of [['h1', 'h1'], ['read', '[data-say=read]'], ['build', '[data-say=build]'], ['huge', '.huge'], ['end', '#haber h2']]) { const el = $(s); if (!el.hasAttribute('aria-label') && k !== 'read' && k !== 'build') el.setAttribute('aria-label', el.textContent.replace(/\s+/g, ' ').trim()); heads[k] = split(el); }

// ---------- akıcı kaydırma ----------
let lenis; if (!calm) { lenis = new Lenis({ lerp: .09, anchors: true }); lenis.on('scroll', ScrollTrigger.update); gsap.ticker.add((t) => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0); }

// ---------- şerit metre ----------
const tape = $('.tape canvas'), num = $('.tape span'); let tw, th;
const LEN = 500, CM = 34;
const tapeSize = () => { const d = Math.min(devicePixelRatio, 2); tw = tape.clientWidth; th = tape.clientHeight; tape.width = tw * d; tape.height = th * d; tape.getContext('2d').setTransform(d, 0, 0, d, 0, 0); tapeDraw(); };
let pos = 0;
function tapeDraw() {
  const c = tape.getContext('2d'); c.clearRect(0, 0, tw, th); c.fillStyle = '#12181a'; c.textAlign = 'right'; c.textBaseline = 'middle'; const v = pos * LEN, a = Math.floor(v - th / 2 / CM) - 1, b = v + th / 2 / CM + 1;
  for (let i = a; i < b; i++) for (let m = 0; m < 10; m += tw > 30 ? 2 : 5) { const y = th / 2 + (i + m / 10 - v) * CM; c.fillRect(0, y, m === 0 ? tw * .42 : m === 5 ? tw * .3 : tw * .17, 1.4); if (m === 0 && tw > 30 && i >= 0 && i <= LEN) { c.fillStyle = i % 10 === 0 ? '#c43a1e' : '#12181a'; c.font = `${i % 10 === 0 ? 750 : 600} 14px "Funnel Display Variable"`; c.fillText(i, tw - 4, y); c.fillStyle = '#12181a'; } }
  num.textContent = Math.round(v);
}
addEventListener('resize', tapeSize);

// ---------- menü: aşağı inerken saklanır ----------
let last = 0; ScrollTrigger.create({ start: 0, end: 'max', onUpdate(s) { pos = s.progress; tapeDraw(); const y = s.scroll(); if (Math.abs(y - last) > 6) { $('.nav').classList.toggle('up', y > last && y > innerHeight * .5); last = y; } } });

// ---------- 1: çizimden mutfağa ----------
const S = { zoom: 0, reveal: 0, read: 0, fg: 0, dim: 0, shade: 0, pan: .5, draw: 0 };
const btns = $$('.sw button'); let scene, touched = false;
const pick = (c) => { if (!scene) return; scene.setColor(c); btns.forEach((b) => b.setAttribute('aria-pressed', b.dataset.c === c)); };
btns.forEach((b) => b.addEventListener('click', () => { touched = true; pick(b.dataset.c); }));
gsap.set([heads.read, heads.build], { yPercent: 120 });
if (!calm) {
  const t = gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: { trigger: '#sahne', start: 'top top', end: 'bottom bottom', scrub: .6 } });
  const say = (k, a, b) => { const el = `[data-say=${k}]`; t.set(el, { autoAlpha: 1 }, a).to(heads[k], { yPercent: 0, duration: .45, stagger: .014, ease: 'power3.out' }, a).to(heads[k], { yPercent: -120, duration: .35, stagger: .01, ease: 'power2.in' }, b).set(el, { autoAlpha: 0 }, b + .75); };
  t.to(heads.h1, { yPercent: -125, duration: .5, stagger: .012, ease: 'power2.in' }, .15).to('.hero p,.cue', { autoAlpha: 0, duration: .3 }, .1).set('.hero', { autoAlpha: 0 }, 1.2)
    .to(S, { fg: 1, duration: 1.3, ease: 'power1.in' }, .1).to(S, { zoom: 1, duration: 1.6, ease: 'power2.inOut' }, .15).to(S, { read: 1, duration: .4 }, 1.75);
  say('read', 1.7, 2.6);
  t.to(S, { reveal: 1, duration: 3.1 }, 2.9).to(S, { shade: .85, duration: 1.2 }, 3.4);
  say('build', 3.6, 5.1);
  t.fromTo('.picker', { autoAlpha: 0, y: 70 }, { autoAlpha: 1, y: 0, duration: .5, ease: 'power3.out' }, 6.05).to({}, { duration: 1.6 }, 6.55).to('.picker', { autoAlpha: 0, y: -40, duration: .35 }, 8.1).to(S, { dim: 1, duration: .7 }, 8.2);
  if (innerWidth < innerHeight) { t.fromTo(S, { pan: .5 }, { pan: .12, duration: 1, immediateRender: false }, 1.9).to(S, { pan: .9, duration: 3 }, 3).to(S, { pan: .55, duration: 1 }, 6.05); }
  // renk seçici görününce bir kez kendisi değişir; ziyaretçi dokunduysa karışmaz
  ScrollTrigger.create({ trigger: '#sahne', start: () => 'top+=' + ($('#sahne').offsetHeight - innerHeight) * .775 + ' top', onEnter: () => touched || pick('adacayi'), onLeaveBack: () => touched || pick('ceviz') });
} else { Object.assign(S, { zoom: 1, reveal: 1, fg: 1, shade: .85, draw: 1 }); gsap.set('.picker', { autoAlpha: 1 }); gsap.set('.hero,.cue', { display: 'none' }); $('.hero').style.display = 'none'; }

// ---------- 2: parçalar ----------
const FR = 64, ex = $('.ex canvas'), ec = ex.getContext('2d'), frames = []; let anch, cur = calm ? FR - 1 : 0;
const LABEL = { tezgah: ['Tezgâh', '2 cm kuvars', .13, -.05], kapak: ['Çekmece kapağı', '79,5 × 18,3 cm', -.18, -.07], cekmece: ['Çekmece kutusu', 'huş kontrplak', -.27, .0], yan: ['Yan panel', '58 × 72 cm', -.1, -.13], taban: ['Taban', '76,4 cm', .2, .05], ayak: ['Ayak', '10 cm', -.06, .1] };
const svg = $('.ex svg'), tags = Object.entries(LABEL).map(([k, [n, d]]) => { const b = document.createElement('b'); b.style.opacity = 0; b.innerHTML = `${n}<em>${d}</em>`; $('.tags').append(b); const l = document.createElementNS('http://www.w3.org/2000/svg', 'line'); svg.append(l); return { k, b, l }; });
function drawEx(f) {
  cur = f; const im = frames[Math.round(f)] || frames.findLast?.((x, i) => x && i <= f); if (im) { ec.clearRect(0, 0, 960, 960); ec.drawImage(im, 0, 0, 960, 960); } if (!anch) return;
  const w = ex.clientWidth, row = anch[Math.round(f)], box = $('.ex').getBoundingClientRect(), max = document.documentElement.clientWidth - tw - 8;
  tags.forEach(({ k, b, l }, i) => { const o = clamp((f / (FR - 1) - .62 - i * .045) / .08), [x, y] = row[k], [, , dx, dy] = LABEL[k], x1 = x * w, y1 = y * w; let x2 = (x + dx) * w, y2 = (y + dy) * w; const bw = b.offsetWidth; let left = dx < 0 ? x2 - bw : x2; left = Math.min(Math.max(left, 10 - box.left), max - box.left - bw); x2 = dx < 0 ? left + bw : left; b.style.opacity = o; b.style.transform = `translate(${left}px,${y2 - b.offsetHeight / 2}px) scale(${.8 + .2 * o})`; l.setAttribute('x1', x1); l.setAttribute('y1', y1); l.setAttribute('x2', x1 + (x2 - x1) * o); l.setAttribute('y2', y1 + (y2 - y1) * o); l.style.opacity = o ? 1 : 0; });
}
const loadFrames = async () => { anch = await (await fetch(import.meta.env.BASE_URL + 'img/explode.json')).json(); const order = [...Array(FR).keys()].sort((a, b) => (a % 8 ? 1 : 0) - (b % 8 ? 1 : 0) || a - b); for (let i = 0; i < order.length; i += 8) await Promise.all(order.slice(i, i + 8).map((n) => new Promise((ok) => { const im = new Image(); im.onload = () => { frames[n] = im; if (Math.abs(n - cur) < 8) drawEx(cur); ok(); }; im.onerror = ok; im.src = `${import.meta.env.BASE_URL}img/ex/${String(n).padStart(3, '0')}.webp`; }))); drawEx(cur); };
if (!calm) {
  const o = { f: 0 };
  gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: { trigger: '#parcalar', start: 'top 70%', end: 'bottom bottom', scrub: .5 } })
    .from(heads.huge, { yPercent: 125, duration: .7, stagger: .03, ease: 'power3.out' }, .1).from('.ex', { scale: .6, autoAlpha: 0, duration: .8, ease: 'power2.out' }, .1)
    .to(o, { f: FR - 1, duration: 2.6, onUpdate: () => drawEx(o.f) }, .9).to('.huge', { opacity: .16, duration: .8 }, 1.7).from('.side', { autoAlpha: 0, y: 40, duration: .4 }, 2.5).to({}, { duration: .7 });
}

// ---------- 3: teklif ----------
const cells = $$('[data-n]'), total = $('[data-total]');
const fill = (p) => { let sum = 0; cells.forEach((c, i) => { const k = clamp(p * cells.length - i), v = +c.dataset.n * k; sum += v; c.textContent = tl(v); c.parentNode.style.opacity = .18 + .82 * Math.min(1, k * 3); }); total.textContent = tl(sum); };
fill(calm ? 1 : 0);
if (!calm) {
  const o = { p: 0 };
  gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: { trigger: '#teklif', start: 'top 60%', end: 'bottom bottom', scrub: .5 } })
    .from('.sheet', { yPercent: 130, rotation: 14, duration: 1, ease: 'power3.out' }, 0).from('#teklif h2', { y: 120, autoAlpha: 0, duration: .7, ease: 'power3.out' }, .2).from('#teklif .copy p', { y: 60, autoAlpha: 0, duration: .5, ease: 'power3.out' }, .5)
    .to(o, { p: 1, duration: 1.8, onUpdate: () => fill(o.p) }, 1).fromTo('.stamp', { autoAlpha: 0, scale: 2.4 }, { autoAlpha: 1, scale: 1, duration: .22, ease: 'power4.in' }, 2.95).to('.sheet', { y: 5, duration: .06 }, 3.17).to('.sheet', { y: 0, duration: .1 }).to({}, { duration: .5 });
  gsap.from('#paketler li', { yPercent: 60, autoAlpha: 0, stagger: .1, duration: .9, ease: 'power3.out', scrollTrigger: { trigger: '#paketler ul', start: 'top 82%' } });
  gsap.from(heads.end, { yPercent: 125, stagger: .02, duration: .9, ease: 'power3.out', scrollTrigger: { trigger: '#haber h2', start: 'top 78%' } });
  $$('.door img').forEach((i) => gsap.fromTo(i, { yPercent: -7, height: '114%' }, { yPercent: 0, ease: 'none', scrollTrigger: { trigger: '#kimler', start: 'top bottom', end: 'bottom top', scrub: true } }));
} else $('.stamp').style.visibility = 'visible';

// ---------- form: taslakta kayıt yok ----------
$('form').addEventListener('submit', (e) => { e.preventDefault(); const i = $('#mail'), ok = i.checkValidity(); $('form [role=status]').textContent = ok ? 'Bu site bir taslak: adresin kaydedilmedi.' : 'Geçerli bir e-posta adresi yaz.'; i.setAttribute('aria-invalid', !ok); if (!ok) i.focus(); });

// ---------- başlat ----------
// giriş 'y' ile, kaydırma 'yPercent' ile oynar: ikisi birbirini bozmaz
if (!calm) gsap.set(heads.h1, { y: () => parseFloat(getComputedStyle($('h1')).fontSize) * 1.25 });
tapeSize(); document.fonts.ready.then(tapeSize);
const go = () => { document.documentElement.classList.add('ready'); Promise.resolve(scene?.kitchen).catch(console.error).then(loadFrames).then(() => scene?.loadColors()).catch(console.error); ScrollTrigger.refresh(); };
createScene($('#gl'), S, (p) => $('.loader').style.setProperty('--p', p)).then((s) => {
  scene = s; if (import.meta.env.DEV) window.__s = S; gsap.ticker.add(() => { if ($('#sahne').getBoundingClientRect().bottom > 0) s.frame(); }); go();
  if (!calm) { gsap.to(S, { draw: 1, duration: 3, ease: 'power1.inOut', delay: .3 }); gsap.to(heads.h1, { y: 0, duration: 1.1, stagger: .022, ease: 'power4.out', delay: .5 }); }
}).catch((e) => { console.error(e); $('#gl').style.background = `url(${import.meta.env.BASE_URL}img/final-ceviz.webp) center/cover`; gsap.set(heads.h1, { y: 0 }); go(); });
