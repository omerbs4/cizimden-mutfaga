// Açılış sahnesi: masa → kâğıt → çizim → bitmiş mutfak. Tek WebGL yüzeyi.
// Masa 10 x 5.625 birim; çizim alanı masada CENTER noktasında, ROT kadar dönük, SIZE boyunda (blender/table.py ile aynı).
import { drawSketch } from './sketch.js';
const CENTER = [1.55, -0.05], ROT = (-5 * Math.PI) / 180, SIZE = [4.6, 2.5875];
export const COLORS = ['ceviz', 'beyaz', 'adacayi', 'petrol'];

const VS = `attribute vec2 p;varying vec2 v;void main(){v=p;gl_Position=vec4(p,0.,1.);}`;
const FS = `precision highp float;varying vec2 v;
uniform sampler2D tBg,tFg,tSk,tData,tA,tB;
uniform vec2 uC,uM;uniform float uH,uAsp,uRot,uReveal,uRead,uMix,uDim,uFg,uShade,uDraw,uLamp,uTall;
float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float sweep(float t,vec4 d,out float edge){float e=(t*1.12-d.r)/.085-d.g;edge=exp(-abs(e)*16.)*step(.001,t)*step(t,.999);return smoothstep(0.,.05,e);}
void main(){
  vec2 q=v*.5*vec2(uH*uAsp,uH);float c=cos(uRot),s=sin(uRot);vec2 w=uC+vec2(c*q.x-s*q.y,s*q.x+c*q.y);
  vec2 tb=w/vec2(10.,5.625)+.5;
  vec3 col=mix(texture2D(tBg,tb).rgb,texture2D(tBg,vec2(w.x*.5-3.2,w.y-2.9)/vec2(10.,5.625)+.5).rgb,smoothstep(2.35,2.75,w.y)*uTall); // telefonda masanın üstü boş kumaşla uzar
  vec2 r=w-vec2(${CENTER[0]},${CENTER[1]});float k=${ROT.toFixed(6)};
  vec2 u=vec2(cos(k)*r.x+sin(k)*r.y,-sin(k)*r.x+cos(k)*r.y)/vec2(${SIZE[0]},${SIZE[1]})+.5;
  float inside=step(0.,u.x)*step(u.x,1.)*step(0.,u.y)*step(u.y,1.);
  vec2 g=v-uM;float lamp=exp(-dot(g*vec2(uAsp,1.),g*vec2(uAsp,1.))*.55);
  col*=mix(1.,.82+.42*lamp,uLamp);
  vec2 su=clamp(u,0.,1.);vec3 sk=texture2D(tSk,su).rgb*inside;
  float gr=.72+.28*hash(floor(u*vec2(1500.,844.)));
  col=mix(col,vec3(.13,.14,.15),sk.r*gr*.86*(1.-uRead*.5));
  col=mix(col,mix(vec3(.13,.14,.15),vec3(.77,.2,.09),uRead),sk.g*gr*.92);
  if(uReveal>0.){
    vec4 d=texture2D(tData,su);vec2 pu=clamp(su+uM*vec2(1.,1.)*(d.b-.55)*.011,0.,1.);
    vec3 a=texture2D(tA,pu).rgb;
    if(uMix>0.){float e2;float m=sweep(uMix,d,e2);a=mix(a,texture2D(tB,pu).rgb,m);a+=vec3(1.,.72,.2)*e2*.35;}
    float e;float m=sweep(uReveal,d,e)*inside;col=mix(col,a,m);col=mix(col,vec3(.98,.74,.12),e*inside*(d.r>.8?.22:.75));
  }
  if(uFg<1.){float z=1.+uFg*1.6;vec2 fw=(w-uC)/z+uC*(1.-uFg*.35)+uM*.05*vec2(1.,1.);vec4 f=texture2D(tFg,fw/vec2(10.,5.625)+.5);f.rgb*=mix(1.,.82+.42*lamp,uLamp);float fa=1.-smoothstep(.55,1.,uFg);col=col*(1.-f.a*fa)+f.rgb*fa;}
  float y=v.y*.5+.5;col*=1.-uShade*(smoothstep(.45,0.,y)*.78+smoothstep(.8,1.,y)*.5);
  col=mix(col,vec3(.055,.110,.133),uDim);col+=(hash(gl_FragCoord.xy)-.5)*.018;
  gl_FragColor=vec4(col,1.);}`;

const img = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().then(() => ok(i), () => ok(i)) : ok(i)); i.onerror = no; i.src = src; });

export async function createScene(canvas, state, onProgress) {
  const gl = canvas.getContext('webgl', { antialias: false, alpha: false, powerPreference: 'high-performance' });
  if (!gl) throw new Error('WebGL yok');
  const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
  const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'p'); gl.vertexAttribPointer(gl.getAttribLocation(pr, 'p'), 2, gl.FLOAT, false, 0, 0);
  const U = {}; for (const n of ['uC', 'uM', 'uH', 'uAsp', 'uRot', 'uReveal', 'uRead', 'uMix', 'uDim', 'uFg', 'uShade', 'uLamp', 'uTall', 'tBg', 'tFg', 'tSk', 'tData', 'tA', 'tB']) U[n] = gl.getUniformLocation(pr, n);
  gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  const tex = (src, near, pre) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, !!pre); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, near ? gl.NONE : gl.BROWSER_DEFAULT_WEBGL); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); const f = near ? gl.NEAREST : gl.LINEAR; gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; };

  // Önce masa ve çizim (hafif), sonra mutfak, en son diğer renkler: site beklemeden açılır.
  let done = 0; const need = ['table-bg.webp', 'table-fg.webp'], load = (n) => img(import.meta.env.BASE_URL + 'img/' + n);
  const [bg, fg] = await Promise.all(need.map((n) => img(import.meta.env.BASE_URL + 'img/' + n).then((i) => (onProgress(++done / need.length), i))));
  const lines = await (await fetch(import.meta.env.BASE_URL + 'img/lines.json')).json();
  await document.fonts.load('60px "Patrick Hand"', 'çğış 80');
  const sk = document.createElement('canvas'); sk.width = 2048; sk.height = 1152; drawSketch(sk, lines, 0);
  const T = { bg: tex(bg), fg: tex(fg, false, true), sk: tex(sk) }, blank = tex(document.createElement('canvas'));
  const kitchen = Promise.all([load('data.webp'), load('final-ceviz.webp')]).then(([d, f]) => { T.data = tex(d, true); T.ceviz = tex(f); dirty = true; });
  const loadColors = () => Promise.all(COLORS.slice(1).map((c) => load(`final-${c}.webp`).then((i) => { T[c] = tex(i); if (want === c) setColor(c); })));
  const setColor = (c) => { want = c; if (!T[c] || !T.ceviz) return; if (c === (to || from)) return; if (to) from = to; to = c; mix = 0; };

  let dirty = true, lastDraw = -1; const m = [0, 0], mt = [0, 0]; let ready = 0, want = 'ceviz', from = 'ceviz', to = null, mix = 0;
  addEventListener('pointermove', (e) => { mt[0] = (e.clientX / innerWidth) * 2 - 1; mt[1] = 1 - (e.clientY / innerHeight) * 2; }, { passive: true });
  const size = () => { const d = Math.min(devicePixelRatio || 1, 1.75); canvas.width = canvas.clientWidth * d; canvas.height = canvas.clientHeight * d; gl.viewport(0, 0, canvas.width, canvas.height); dirty = true; };
  addEventListener('resize', size); size();
  const lerp = (a, b, t) => a + (b - a) * t; let key = '';

  function frame() {
    m[0] += (mt[0] - m[0]) * .06; m[1] += (mt[1] - m[1]) * .06;
    if (T.ceviz && ready < 1) { ready = Math.min(1, ready + .03); dirty = true; }
    if (to) { mix = Math.min(1, mix + .016); dirty = true; if (mix >= 1) { from = to; to = null; mix = 0; } }
    if (state.draw !== lastDraw) { drawSketch(sk, lines, state.draw); gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, T.sk); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, sk); lastDraw = state.draw; dirty = true; }
    const k = [state.zoom, state.reveal, state.read, state.fg, state.dim, state.shade, state.pan, m[0].toFixed(3), m[1].toFixed(3)].join();
    if (!dirty && k === key) return; key = k; dirty = false;
    const asp = canvas.width / canvas.height, tall = asp < 1;
    const h0 = Math.min(5.625, 10 / asp) * .97, h1 = Math.min(SIZE[1], SIZE[0] / asp) * .965, z = state.zoom;
    const slack = Math.max(0, SIZE[0] - h1 * asp) / 2 * .94, px = lerp(-1, 1, state.pan) * slack, c1 = [CENTER[0] + Math.cos(ROT) * px, CENTER[1] + Math.sin(ROT) * px], c0 = [tall ? CENTER[0] - .15 : 0, tall ? 1.45 + Math.max(0, Math.min(.45, (asp - .46) * 5)) : 0];
    const H = h0 * Math.pow(h1 / h0, z), t = (h0 - H) / (h0 - h1 || 1);
    gl.uniform2f(U.uC, lerp(c0[0], c1[0], t), lerp(c0[1], c1[1], t)); gl.uniform2f(U.uM, m[0], m[1]); gl.uniform1f(U.uH, H); gl.uniform1f(U.uAsp, asp); gl.uniform1f(U.uRot, ROT * t);
    gl.uniform1f(U.uReveal, state.reveal * ready); gl.uniform1f(U.uRead, state.read); gl.uniform1f(U.uMix, to ? mix : 0); gl.uniform1f(U.uDim, state.dim); gl.uniform1f(U.uFg, state.fg); gl.uniform1f(U.uShade, state.shade); gl.uniform1f(U.uLamp, 1 - z); gl.uniform1f(U.uTall, tall ? 1 : 0);
    [['tBg', T.bg], ['tFg', T.fg], ['tSk', T.sk], ['tData', T.data || blank], ['tA', T[from] || blank], ['tB', T[to || from] || blank]].forEach(([n, x], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x); gl.uniform1i(U[n], i); });
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  return { frame, kitchen, loadColors, setColor };
}
