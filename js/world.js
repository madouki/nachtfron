import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
export const uTime = { value: 0 }, uFlash = { value: 0 }, fogU = { uFD: { value: .018 }, uFC: { value: new T.Color(.055, .075, .115) }, uFM: { value: new T.Color(.20, .27, .40) }, uFH: { value: .09 } };
export const MOON = new T.Vector3(-.34, .40, -.85).normalize();
// Hoehennebel mit Mondstreuung in allen Materialien
const SC = T.ShaderChunk;
SC.fog_pars_vertex = `#ifdef USE_FOG\nvarying vec3 vFW;\n#endif`;
SC.fog_vertex = `#ifdef USE_FOG\nvFW=(inverse(viewMatrix)*mvPosition).xyz;\n#endif`;
SC.fog_pars_fragment = `#ifdef USE_FOG\nvarying vec3 vFW;uniform vec3 fogColor;uniform float fogDensity;uniform float fogNear;uniform float fogFar;\n#endif`;
// fogColor = Grundton, fogDensity = Dichte; Mondanteil fest verrechnet
SC.fog_fragment = `#ifdef USE_FOG
vec3 fd=vFW-cameraPosition;float fl=length(fd);vec3 fn=fd/max(fl,.001);
float hm=exp(-max(0.,(vFW.y+cameraPosition.y)*.5+2.)*.055);float low=exp(-max(0.,vFW.y+3.)*.16);
float ff=1.-exp(-fl*fogDensity*(.35+hm*.9+low*.6));
float ms=pow(max(dot(fn,vec3(-.34,.40,-.85)),0.),5.);
vec3 fc=fogColor*(1.+ms*vec3(3.1,2.0,2.2));
gl_FragColor.rgb=mix(gl_FragColor.rgb,fc,ff);
if(!(dot(gl_FragColor.rgb,vec3(1.))<500.))gl_FragColor.rgb=vec3(0.);
#endif`;
const canvas = (w, h, f, srgb = true) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); if (srgb) t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; };
let seed = 7; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function glassTex(rose) {
  return canvas(512, rose ? 512 : 1024, (g, w, h) => {
    const n = rose ? 260 : 300, P = [...Array(n)].map(() => { const u = R(), v = R(); return [u * w, v * h, u, v]; }), im = g.createImageData(w, h), pal = [[24, 54, 150], [130, 16, 34], [196, 122, 28], [18, 96, 104], [82, 28, 118], [210, 190, 150]];
    const col = P.map(([, , u, v]) => { let k; if (rose) { const r = Math.hypot(u - .5, v - .5), a = Math.atan2(v - .5, u - .5); k = r < .16 ? 2 : (Math.floor((a / 6.283 + .5) * 12) % 2 ? (r > .36 ? 0 : 1) : (r > .36 ? 1 : 0)); } else { const c = Math.abs(u - .5), e = Math.hypot(u - .5, (v - .3) * 1.8); k = e < .16 ? 2 : c < .1 ? 5 : c > .4 ? 4 : v > .72 ? 3 : v % .22 < .06 ? 1 : 0; } const b = .55 + R() * .6; return pal[k].map(x => x * b); });
    const cs = 40, grid = {}; P.forEach((p, i) => (grid[(p[0] / cs | 0) + ',' + (p[1] / cs | 0)] ??= []).push(i));
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let a = 1e9, b = 1e9, k = 0; const gx = x / cs | 0, gy = y / cs | 0; for (let i = -2; i < 3; i++) for (let j = -2; j < 3; j++) { const l = grid[(gx + i) + ',' + (gy + j)]; if (l) for (const q of l) { const d = (P[q][0] - x) ** 2 + (P[q][1] - y) ** 2; if (d < a) { b = a; a = d; k = q; } else if (d < b) b = d; } } const e = Math.min(1, Math.max(0, (Math.sqrt(b) - Math.sqrt(a) - 1.6) / 2)), o = (y * w + x) * 4; for (let c = 0; c < 3; c++) im.data[o + c] = (col[k][c]) * e; im.data[o + 3] = 255; }
    g.putImageData(im, 0, 0);
  });
}
const bannerTex = () => canvas(256, 768, (g, w, h) => {
  g.fillStyle = '#3c0a10'; g.fillRect(0, 0, w, h); for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${R() > .5 ? '0,0,0' : '120,40,40'},${R() * .09})`; g.fillRect(R() * w, R() * h, 2 + R() * 3, 20 + R() * 60); }
  g.strokeStyle = g.fillStyle = '#a8833f'; g.lineWidth = 5; g.strokeRect(16, 16, w - 32, h - 10); g.lineWidth = 7; const x = w / 2, y = 330; // Glocke ueber Mondsichel
  g.beginPath(); g.moveTo(x - 12, y - 110); g.bezierCurveTo(x - 62, y - 90, x - 44, y - 10, x - 82, y + 46); g.lineTo(x + 82, y + 46); g.bezierCurveTo(x + 44, y - 10, x + 62, y - 90, x + 12, y - 110); g.closePath(); g.fill(); g.beginPath(); g.arc(x, y + 66, 15, 0, 7); g.fill(); g.beginPath(); g.arc(x, y - 124, 13, 0, 7); g.stroke();
  g.beginPath(); g.arc(x, y + 40, 100, .35, 2.79); g.stroke(); for (let i = 0; i < 5; i++) { g.beginPath(); g.moveTo(x, y + 180 + i * 44); g.lineTo(x + 12, y + 196 + i * 44); g.lineTo(x, y + 212 + i * 44); g.lineTo(x - 12, y + 196 + i * 44); g.fill(); }
});
export const softTex = () => canvas(256, 256, (g) => { for (let i = 0; i < 46; i++) { const a = R() * 6.28, r = R() * 62, x = 128 + r * Math.cos(a), y = 128 + r * Math.sin(a), s = 26 + R() * 40, q = g.createRadialGradient(x, y, 0, x, y, s); q.addColorStop(0, 'rgba(255,255,255,.075)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 256, 256); } });
export const dotTex = () => canvas(64, 64, g => { const q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.35, 'rgba(255,255,255,.42)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); });
export function skyMesh() {
  return new T.Mesh(new T.SphereGeometry(420, 40, 24), new T.ShaderMaterial({
    side: T.BackSide, depthWrite: false, fog: false, uniforms: { t: uTime, m: { value: MOON }, fl: uFlash, oc: { value: 5 } }, vertexShader: `varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position.z=gl_Position.w*.99999;}`,
    fragmentShader: `varying vec3 d;uniform float t,fl;uniform vec3 m;float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+7.;a*=.5;}return s;}
    void main(){vec3 v=normalize(d);float md=dot(v,m);vec3 c=mix(vec3(.030,.044,.075),vec3(.008,.012,.030),smoothstep(-.05,.6,v.y));c+=vec3(.24,.12,.23)*pow(max(md,0.),6.)*.5;c+=vec3(.10,.012,.026)*exp(-abs(v.y-.05)*7.)*(.35+max(md,0.));
    vec2 q=v.xz/(abs(v.y)+.16);float cl=fb(q*1.25+vec2(t*.012,t*.004)),c2=fb(q*2.6-vec2(t*.02,0.)+cl);float den=smoothstep(.42,.78,cl*.75+c2*.35);
    float st=step(.9972,h(floor(v.xy*vec2(260.,260.)+v.z*90.)))*smoothstep(.05,.4,v.y);c+=st*.5*(1.-den);
    float a=acos(clamp(md,-1.,1.));float disc=smoothstep(.088,.085,a);vec2 mp=(v.xy-m.xy)*22.;float cr=.62+.5*fb(mp*1.2+3.);c=mix(c,vec3(1.,.83,.64)*cr*2.3,disc*(1.-den*.3));c+=vec3(.80,.42,.36)*exp(-a*7.5)*.45;
    vec3 cc=mix(vec3(.022,.030,.050),vec3(.46,.32,.44),pow(max(md,0.),8.)*.85*(1.2-den));c=mix(c,cc,den*.82);
    float az=atan(v.x,v.z);float r1=.035+.16*fb(vec2(az*3.2,1.))*.9,r2=.0+.13*fb(vec2(az*5.7,9.));float e=.004;c=mix(c,vec3(.040,.055,.088)+vec3(.09,.12,.17)*pow(max(md,0.),4.),smoothstep(r1+e,r1-e,v.y));c=mix(c,vec3(.022,.031,.052)+vec3(.05,.07,.10)*pow(max(md,0.),4.),smoothstep(r2+e,r2-e,v.y));
    c=mix(c,vec3(.05,.07,.108)*(1.+2.*pow(max(md,0.),5.)),smoothstep(.07,-.10,v.y));c+=vec3(.55,.60,.95)*fl*(.25+den*1.1)*exp(-length(v.xz-vec2(.55,-.75))*1.3);gl_FragColor=vec4(c,1.);}`
  }));
}
export const LV = {};
export async function loadAll(onp, low) {
  LV.low = low;
  const B = 'assets/', L = new T.LoadingManager(), gl = new GLTFLoader(L), tl = new T.TextureLoader(L), files = ['castle', 'hero', 'ghoul', 'knight', 'wraith', 'boss', 'under', 'diver', 'stoker', 'founder', 'tower', 'cog', 'garg', 'warden'], tot = Object.fromEntries(files.map(f => [f, window.__sizes[f + (low ? '_lo' : '')]])), got = {};
  const upd = () => onp(Math.min(.99, Object.values(got).reduce((a, b) => a + b, 0) / Object.values(tot).reduce((a, b) => a + b, 0)));
  const bin = async f => { const src = B + f + (low ? '_lo' : '') + '.glb'; let body = null; if (window.DecompressionStream) { const r = await fetch(src + '.gz').catch(() => null); if (r?.ok) body = r.body.pipeThrough(new DecompressionStream('gzip')); } if (!body) { const r = await fetch(src); if (!r.ok) throw Error(f + ' ' + r.status); body = r.body; } const rd = body.getReader(), P = []; let n = 0; for (; ;) { const { done, value } = await rd.read(); if (done) break; P.push(value); n += value.length; got[f] = n; upd(); } const u = new Uint8Array(n); let o = 0; for (const p of P) { u.set(p, o); o += p.length; } return new Promise((y, z) => gl.parse(u.buffer, '', y, z)); };
  const tex = (n, srgb) => new Promise((y, z) => tl.load(B + n + '.jpg', t => { t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = T.SRGBColorSpace; y(t); }, undefined, () => z(Error(n))));
  const names = ['wall', 'floor', 'stone', 'rock', 'dirt', 'roof', 'wood'], X = {};
  const [lvl, und, tow, ...M] = await Promise.all([fetch(B + 'level.json').then(r => r.json()), fetch(B + 'under.json').then(r => r.json()), fetch(B + 'tower.json').then(r => r.json()), ...files.map(bin), ...names.flatMap(n => [tex(n + '_c', 1).then(t => X[n + 'c'] = t), tex(n + '_n').then(t => X[n + 'n'] = t), tex(n + '_r').then(t => X[n + 'r'] = t)]), ...['fab_n', 'grunge', 'grunge_n'].map(n => tex(n).then(t => X[n] = t))]);
  Object.assign(LV, lvl); for (const k of ['col', 'cyl', 'flo', 'flame', 'lights']) LV[k] = LV[k].concat(und[k], tow[k]); LV.bells = und.bells; LV.tex = X; LV.gltf = Object.fromEntries(files.map((f, i) => [f, M[i]])); return LV;
}
// Fluessiges Metall und dunkles Wasser: je ein kleiner eigener Shader
const NOI = `float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}`, WV = `varying vec3 w;void main(){w=(modelMatrix*vec4(position,1.)).xyz;gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`;
export const uHeat = { value: 1 };
const LAVA = new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { t: uTime, k: uHeat }, vertexShader: WV, fragmentShader: `varying vec3 w;uniform float t,k;${NOI}void main(){vec2 p=w.xz*.55+vec2(w.y*.7,w.y*-.5);p.y-=w.y*0.+t*.05;float a=n(p*1.3+vec2(t*.10,-t*.07)),b=n(p*3.1-vec2(t*.13,t*.05)+a*1.6);float c=smoothstep(.34,.72,a*.55+b*.55);vec3 col=mix(vec3(.16,.012,.004),mix(vec3(1.5,.26,.02),vec3(3.2,1.55,.36),smoothstep(.55,.95,c)),c);float d=length(w-cameraPosition);gl_FragColor=vec4(mix(col*k,vec3(.10,.03,.012),1.-exp(-d*.010)),1.);}` });
const WATER = new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: uTime }, vertexShader: WV, fragmentShader: `varying vec3 w;uniform float t;${NOI}void main(){vec2 p=w.xz;vec2 g=vec2(n(p*1.7+vec2(t*.35,t*.2))-n(p*1.7+vec2(t*.35+.15,t*.2)),n(p*1.7+vec2(-t*.25,t*.3))-n(p*1.7+vec2(-t*.25,t*.3+.15)))*1.1;vec3 v=normalize(cameraPosition-w),N=normalize(vec3(g.x,1.,g.y));float f=pow(clamp(1.-dot(v,N),0.,1.),3.);vec3 r=reflect(-v,N);
  float sx=abs(fract((w.z+270.)/7.5+r.z*.32+.5)-.5);float warm=smoothstep(.20,.0,sx)*smoothstep(.15,.8,abs(r.x))*(.6+.4*n(p*5.+t));vec3 c=mix(vec3(.006,.022,.026),vec3(.05,.115,.135),f)+vec3(1.15,.46,.14)*warm*f*1.5+vec3(.30,.55,.62)*pow(clamp(r.y,0.,1.),30.)*.12;float d=length(w-cameraPosition);gl_FragColor=vec4(c,mix(.60,.93,f)*(1.-.25*smoothstep(20.,50.,d)));}` });
export function buildWorld(scene) {
  const X = LV.tex, W = { props: {} };
  const bake = m => { m.onBeforeCompile = s => { s.uniforms.uT = uTime; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 uv1;attribute vec2 uv2;varying vec3 vBk;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvBk=vec3(uv1,uv2.x)*4.;vBk*=vBk;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vBk;uniform float uT;').replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\nfloat fk=1.+.05*sin(uT*7.+vViewPosition.x)+.04*sin(uT*13.3);float nb=.72+.28*clamp(dot(normal,normalize((viewMatrix*vec4(.2,1.,.25,0.)).xyz))*.8+.6,0.,1.35);totalEmissiveRadiance+=diffuseColor.rgb*vBk*nb*fk*1.15;`); }; return m; };
  const lam = o => { const { metalness, roughness, roughnessMap, normalMap, normalScale, flatShading, ...q } = o; const m = new T.MeshLambertMaterial(q); if (metalness > .5) m.color.multiplyScalar(.8); return m; }, Mat = o => LV.low ? lam(o) : new T.MeshStandardMaterial(o);
  const std = (n, o = {}) => bake(Mat({ map: X[n + 'c'], normalMap: X[n + 'n'], roughnessMap: X[n + 'r'], metalness: 0, normalScale: new T.Vector2(1.1, 1.1), ...o }));
  const pl = (c, me, ro, o = {}) => bake(Mat({ color: new T.Color(...c), metalness: me, roughness: ro, normalMap: X.grunge_n, ...o }));
  const gt = glassTex(false), rt = glassTex(true), glow = (t, k) => new T.MeshBasicMaterial({ map: t, color: new T.Color(k, k, k), side: T.DoubleSide });
  const M = { wall: std('wall', { side: T.DoubleSide }), floor: std('floor'), stone: std('stone'), rock: std('rock', { flatShading: false }), dirt: std('dirt'), roof: std('roof', { side: T.DoubleSide }), wood: std('wood'), carpet: pl([.17, .014, .022], 0, 1, { normalMap: X.fab_n, map: X.grunge }), iron: pl([.045, .046, .052], .75, .55), gold: pl([.55, .35, .13], .9, .38, { emissive: new T.Color(.035, .02, .006) }), tin: pl([.50, .51, .54], .9, .33, { emissive: new T.Color(.02, .021, .026) }), wax: pl([.72, .62, .46], 0, .6, { emissive: new T.Color(.10, .045, .012) }), bark: pl([.055, .045, .04], 0, 1), black: new T.MeshBasicMaterial({ color: 0x010101 }), banner: bake(Mat({ map: bannerTex(), normalMap: X.fab_n, side: T.DoubleSide, roughness: 1 })), glass: glow(gt, 1.35), rose: glow(rt, 2.6), lit: new T.MeshBasicMaterial({ color: new T.Color(2.6, 1.15, .32) }), vine: pl([.05, .034, .028], 0, .95), leaf: pl([.045, .085, .038], 0, .75, { side: T.DoubleSide }), rose_: pl([.42, .012, .03], 0, .55, { emissive: new T.Color(.05, .001, .004) }), lava: LAVA, water: WATER, ember: new T.MeshBasicMaterial({ color: new T.Color(3.2, .9, .15) }) };
  W.mat = M; const plain = {}, g = LV.gltf.castle.scene; for (const o of [...LV.gltf.under.scene.children, ...LV.gltf.tower.scene.children]) g.add(o); const grp = new T.Group(); W.group = grp;
  [...g.children].forEach(o => {
    const nm = o.name; if (nm.startsWith('prop_')) { o.traverse(q => { if (q.isMesh) { const k = q.material.name; q.material = plain[k] ??= (() => { const b = M[k]; if (b.isMeshBasicMaterial) return b; const c = b.clone(); c.onBeforeCompile = () => { }; c.emissive = new T.Color(.012, .012, .015).add(b.emissive); return c; })(); q.castShadow = q.receiveShadow = true; } }); W.props[nm.slice(5)] = o; return; }
    const k = nm.slice(nm.indexOf('_') + 1); o.userData = { zone: nm.split('_')[0], k }; o.material = M[k] ?? M.stone; o.castShadow = !['glass', 'rose', 'lit', 'black', 'carpet', 'dirt', 'wax', 'leaf', 'rose_', 'vine', 'gold', 'lava', 'water'].includes(k) && !/^(crypt|forge|pit|spire|clock|belfry)_/.test(nm); o.receiveShadow = true; o.matrixAutoUpdate = false; o.updateMatrix(); grp.add(o);
  }); if (LV.low) split(grp); scene.add(grp);
  // Flammen
  LV.flame.sort((a, b) => b[2] - a[2]); const n = LV.flame.length, geo = new T.InstancedBufferGeometry(); const pg = new T.PlaneGeometry(1, 1); geo.index = pg.index; geo.setAttribute('position', pg.attributes.position); geo.setAttribute('uv', pg.attributes.uv); geo.setAttribute('of', new T.InstancedBufferAttribute(new Float32Array(LV.flame.flat()), 4)); geo.instanceCount = n;
  const fm = new T.Mesh(geo, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { t: uTime }, vertexShader: `attribute vec4 of;varying vec2 u;varying float s;uniform float t;void main(){u=uv;s=fract(of.x*3.7+of.z*1.3);float k=of.w;vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]);vec3 p=of.xyz+r*position.x*.30*k+vec3(0,1,0)*(position.y+.34)*.36*k*(1.+.12*sin(t*11.+s*40.));gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`, fragmentShader: `varying vec2 u;varying float s;uniform float t;void main(){vec2 p=u*2.-1.;float y=u.y;p.x+=sin(t*8.+s*50.+y*5.)*.13*y;float w=.30*sqrt(max(0.,1.-y))*smoothstep(-.02,.22,y);w=max(w,.004);float f=1.-smoothstep(w*.25,w,abs(p.x));float h=exp(-dot(p*vec2(1.6,1.2)+vec2(0,.35),p*vec2(1.6,1.2)+vec2(0,.35))*3.2);vec3 c=mix(vec3(2.6,.62,.08),vec3(3.6,2.3,.9),f*(1.-y*.8))*f+vec3(1.,.38,.09)*h*.42;gl_FragColor=vec4(c,1.);}` })); fm.frustumCulled = false; fm.renderOrder = 5; scene.add(fm); W.flames = { geo, z: LV.flame.map(f => f[2]), all: new Float32Array(LV.flame.flat()), a: -1, b: -1 }; W.shaft = null;
  // Lichtbahnen
  const sp = [], su = [], sc = []; LV.shaft.forEach(([x, y, z, s]) => { const c = s > 0 ? [.30, .46, .95] : [.75, .26, .30]; for (const o of [-1.0, 0, 1.0]) { const a = [x, y + 2.3, z + o], b = [x, y - 2.6, z + o], c1 = [x - s * 8.2, y - 5.6, z + o - .9], d = [x - s * 8.2, y - 9.4, z + o - .9]; [a, b, d, a, d, c1].forEach(p => sp.push(...p)); su.push(0, 1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1); for (let i = 0; i < 6; i++) sc.push(...c); } });
  const sg = new T.BufferGeometry(); sg.setAttribute('position', new T.Float32BufferAttribute(sp, 3)); sg.setAttribute('uv', new T.Float32BufferAttribute(su, 2)); sg.setAttribute('color', new T.Float32BufferAttribute(sc, 3));
  const sh = new T.Mesh(sg, new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { t: uTime }, vertexShader: `attribute vec3 color;varying vec2 u;varying vec3 c,w;void main(){u=uv;c=color;w=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`, fragmentShader: `varying vec2 u;varying vec3 c,w;uniform float t;void main(){float e=smoothstep(0.,.14,u.x)*smoothstep(0.,.3,u.y)*smoothstep(1.,.7,u.y)*pow(clamp(1.-u.x,0.,1.),1.5);float d=.75+.25*sin(w.z*3.+w.y*1.7+t*.4)*sin(w.y*2.3-t*.3);float n=smoothstep(.4,3.5,length(w-cameraPosition));gl_FragColor=vec4(c*e*d*n*.17,1.);}` })); sh.renderOrder = 4; scene.add(sh); W.shaft = sh;
  // Lichtbahnen im zweiten Gebiet: Schacht, Gitterlicht ueber dem Wasser, Ofenfenster
  const vp = [], vu = [], vc = [], beam = (a, b, d, e, c) => { [a, b, d, a, d, e].forEach(q => vp.push(...q)); vu.push(0, 1, 0, 0, 1, 0, 0, 1, 1, 0, 1, 1); for (let i = 0; i < 6; i++) vc.push(...c); };
  for (let i = 0; i < 4; i++) { const q = i * Math.PI / 4 + .3, x = Math.cos(q), z = Math.sin(q); beam([x * 1.5, -10.8, -256 + z * 1.5], [-x * 1.5, -10.8, -256 - z * 1.5], [-x * 2.5, -19.9, -256 - z * 2.5], [x * 2.5, -19.9, -256 + z * 2.5], [.62, .86, 1.5]); }
  for (const [x, z, k] of [[-1.5, -273, 1], [2.5, -281.5, -1], [-2.5, -290, 1], [1.5, -298, -1]]) for (const o of [-.7, 0, .7]) beam([x - .5, -12.2, z + o], [x + .7, -12.2, z + o], [x + k * 3.6 + 1.3, -19.7, z + o * 1.5 + 1], [x + k * 3.6 - 1.3, -19.7, z + o * 1.5 + 1], [.36, .74, 1.15]);
  for (const k of [1, -1]) for (let i = 0; i < 3; i++) for (const o of [-1.1, 0, 1.1]) { const z = -326 - 8.5 * i + o; beam([k * 17, -16.9, z], [k * 17, -20.6, z], [k * 7.5, -22.9, z - .8], [k * 7.5, -19.8, z - .8], [1.5, .56, .13]); }
  const beams = () => { const vg = new T.BufferGeometry(); vg.setAttribute('position', new T.Float32BufferAttribute(vp.splice(0), 3)); vg.setAttribute('uv', new T.Float32BufferAttribute(vu.splice(0), 2)); vg.setAttribute('color', new T.Float32BufferAttribute(vc.splice(0), 3)); const vm = new T.Mesh(vg, sh.material); vm.renderOrder = 4; scene.add(vm); return vm; };
  W.shaft2 = beams();
  // Rotunde: Mondlicht aus der Kuppel und schraege Bahnen rundum
  for (let i = 0; i < 4; i++) { const q = i * Math.PI / 4 + .2, x = Math.cos(q), z = Math.sin(q); beam([x * 1.6, 24, -173 + z * 1.6], [-x * 1.6, 24, -173 - z * 1.6], [-x * 3.6, 5.1, -173 - z * 3.6], [x * 3.6, 5.1, -173 + z * 3.6], [.44, .56, 1.05]); }
  for (let i = 0; i < 8; i++) { const q = (i + .5) * Math.PI / 4; if (Math.cos(q) < -.9) continue; const x = Math.sin(q), z = Math.cos(q), c = i % 2 ? [.62, .30, .85] : [.34, .50, 1.0]; for (const o of [-.8, 0, .8]) { const X = z * o, Z = -x * o; beam([x * 20 + X, 17.5, -173 + z * 20 + Z], [x * 20 + X, 13.5, -173 + z * 20 + Z], [x * 9 + X * 1.5, 5.2, -173 + z * 9 + Z * 1.5], [x * 11 + X * 1.5, 8.6, -173 + z * 11 + Z * 1.5], c); } }
  W.shaft3 = beams();
  // Glutschein aus dem offenen Schacht (haengt am Loch, siehe game.js)
  for (let i = 0; i < 6; i++) { const q = i * Math.PI / 6, x = Math.cos(q), z = Math.sin(q); beam([x * 2.1, -.5, z * 2.1], [-x * 2.1, -.5, -z * 2.1], [-x * 3.3, 6.2, -z * 3.3], [x * 3.3, 6.2, z * 3.3], [.62, .22, .05]); }
  W.holeLight = beams();
  // Sturmturm: Licht durch die Hallenfenster, Aufzugslicht in der Gussgrube
  for (let i = 0; i < 4; i++) for (const o of [-.9, 0, .9]) { const z = -492.5 - 7.8 * i + o; beam([-12, 48.4, z], [-12, 44, z], [-1.5, 40.2, z + 1.6], [-1.5, 44, z + 1.6], [.40, .52, 1.05]); }
  W.shaft4 = beams();
  for (let i = 0; i < 6; i++) { const q = i * Math.PI / 6, x = Math.cos(q), z = Math.sin(q); beam([x * 1.5, -8, -380 + z * 1.5], [-x * 1.5, -8, -380 - z * 1.5], [-x * 1.9, -23, -380 - z * 1.9], [x * 1.9, -23, -380 + z * 1.9], [.7, .95, 1.7]); }
  W.lift = beams(); W.liftOn = false;
  // Farbiges Fensterlicht auf dem Kirchenboden
  const dp = [], du = []; LV.shaft.forEach(([, , z, s]) => { const a = [s * 10.4, 5.045, z + 1.3], b = [s * 10.4, 5.045, z - 1.3], c = [s * 4.4, 5.045, z - 2.3], d = [s * 4.4, 5.045, z + .3]; const q = s > 0 ? [a, b, c, a, c, d] : [b, a, d, b, d, c], u = s > 0 ? [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]] : [[1, 0], [0, 0], [0, 1], [1, 0], [0, 1], [1, 1]]; q.forEach(p => dp.push(...p)); u.forEach(p => du.push(...p)); }); const dg = new T.BufferGeometry(); dg.setAttribute('position', new T.Float32BufferAttribute(dp, 3)); dg.setAttribute('uv', new T.Float32BufferAttribute(du, 2));
  W.pool = new T.Mesh(dg, new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { m: { value: gt }, t: uTime }, vertexShader: `varying vec2 u;varying float d;void main(){u=uv;vec4 q=modelViewMatrix*vec4(position,1.);d=-q.z;gl_Position=projectionMatrix*q;}`, fragmentShader: `uniform sampler2D m;uniform float t;varying vec2 u;varying float d;void main(){vec3 c=texture2D(m,u,1.6).rgb;float a=smoothstep(0.,.10,u.x)*smoothstep(1.,.90,u.x)*smoothstep(0.,.08,u.y)*smoothstep(1.,.62,u.y+abs(u.x-.5)*.5);gl_FragColor=vec4(c*a*(.50+.05*sin(t*.7))*exp(-d*.018),1.);}` })); W.pool.renderOrder = 3; scene.add(W.pool);
  // Bodennebel
  const st = softTex(); W.mist = []; const mm = (x, y, z, s, a) => { const m = new T.Sprite(new T.SpriteMaterial({ map: st, color: 0x5d7396, opacity: a, transparent: true, depthWrite: false, fog: false })); m.position.set(x, y, z); m.scale.set(s, s * .36, 1); m.userData = { x, a, s: .2 + R() * .3, p: R() * 9 }; scene.add(m); W.mist.push(m); };
  for (let i = 0; i < 16; i++) mm(-14 + R() * 28, .6, 1 + R() * 24, 9 + R() * 6, .22); for (let i = 0; i < 14; i++) mm((i % 2 ? 1 : -1) * (6 + R() * 6), -2 - R() * 4, -2 - i * 2.3, 14 + R() * 8, .3); for (let i = 0; i < 9; i++) mm(-14 + R() * 28, .7, -74 + R() * 30, 10, .13); for (let i = 0; i < 26; i++) mm((i % 2 ? 1 : -1) * (9 + R() * 16), 29 + R() * 6, -446 - i * 6.4, 20 + R() * 12, .34);
  // Schnee/Staub
  const N = 1100, pp = new Float32Array(N * 3); for (let i = 0; i < N * 3; i++) pp[i] = R() * 26; const qg = new T.BufferGeometry(); qg.setAttribute('position', new T.BufferAttribute(pp, 3)); W.dust = { c: { value: new T.Color(.7, .8, 1) }, a: { value: 1 }, v: { value: new T.Vector3(.5, -1.1, .3) }, o: { value: new T.Vector3() } };
  const pm = new T.Points(qg, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { t: uTime, c: W.dust.c, a: W.dust.a, v: W.dust.o, m: { value: dotTex() } }, vertexShader: `uniform float t;uniform vec3 v;varying float o;void main(){vec3 p=position+v+vec3(sin(t*.7+position.y),0.,cos(t*.6+position.x))*.35;p=mod(p-cameraPosition,26.)-13.+cameraPosition;vec4 q=viewMatrix*vec4(p,1.);o=smoothstep(13.,6.,-q.z)*smoothstep(1.6,4.5,-q.z);gl_Position=projectionMatrix*q;gl_PointSize=min(26.,(16.+18.*fract(position.x*7.))/-q.z*2.);}`, fragmentShader: `uniform sampler2D m;uniform vec3 c;uniform float a;varying float o;void main(){gl_FragColor=vec4(c*texture2D(m,gl_PointCoord).a*o*a*.55,1.);}` })); pm.frustumCulled = false; pm.renderOrder = 6; scene.add(pm); W.snow = pm; { const n = 130, p = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) p[i] = R() * 22; const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); W.petals = new T.Points(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: uTime }, vertexShader: `uniform float t;varying float o,r;void main(){vec3 p=position+vec3(t*.9,-t*.75,t*.35)+vec3(sin(t*1.3+position.y*2.),0.,cos(t*1.1+position.x*2.))*.55;p=mod(p-cameraPosition,22.)-11.+cameraPosition;vec4 q=viewMatrix*vec4(p,1.);r=t*2.4+position.x*9.;o=smoothstep(11.,7.,-q.z)*smoothstep(.9,2.4,-q.z);gl_Position=projectionMatrix*q;gl_PointSize=min(22.,74./max(.5,-q.z));}`, fragmentShader: `varying float o,r;void main(){vec2 p=gl_PointCoord*2.-1.;float c=cos(r),s=sin(r);p=mat2(c,-s,s,c)*p;p.y*=1.3+.9*sin(r*.7);float a=smoothstep(1.,.72,length(p*vec2(1.25,1.)));if(a*o<.05)discard;gl_FragColor=vec4(mix(vec3(.10,.004,.012),vec3(.52,.02,.05),.5+.5*p.y),a*o);}` })); W.petals.frustumCulled = false; W.petals.renderOrder = 6; scene.add(W.petals); }
  return W;
}
function split(grp) { // je Material Abschnitte von 14 m Tiefe mit gemeinsamen Eckpunkten
  for (const o of [...grp.children]) {
    const g = o.geometry, ix = g.index.array, p = g.attributes.position; if (ix.length < 1800) continue; const B = new Map(); for (let i = 0; i < ix.length; i += 3) { const z = (p.getZ(ix[i]) + p.getZ(ix[i + 1]) + p.getZ(ix[i + 2])) / 3, k = Math.floor(z / 14); let b = B.get(k); if (!b) B.set(k, b = []); b.push(ix[i], ix[i + 1], ix[i + 2]); } if (B.size < 2) continue;
    grp.remove(o); for (const b of B.values()) { const q = new T.BufferGeometry(); for (const n in g.attributes) q.setAttribute(n, g.attributes[n]); q.setIndex(new T.BufferAttribute(new Uint32Array(b), 1)); const bb = new T.Box3(), v = new T.Vector3(); for (const i of b) bb.expandByPoint(v.fromBufferAttribute(p, i)); q.boundingBox = bb; q.boundingSphere = bb.getBoundingSphere(new T.Sphere()); const m = new T.Mesh(q, o.material); m.castShadow = o.castShadow; m.receiveShadow = o.receiveShadow; m.userData = { ...o.userData, z0: bb.min.z, z1: bb.max.z }; m.matrixAutoUpdate = false; grp.add(m); }
  }
}
// ---------------- Kollision
export const dyn = []; // bewegliche Sperren: {b:[x0,y0,z0,x1,y1,z1], on:true}
export function floorAt(x, z, y) {
  let h = -1e9; for (const f of LV.flo) {
    let q; if (f[0] === 'c') { if ((x - f[1]) ** 2 + (z - f[2]) ** 2 > f[3] ** 2) continue; q = f[4]; }
    else { if (x < f[0] - .05 || x > f[2] + .05 || z < f[1] - .05 || z > f[3] + .05) continue; q = f[4]; if (f.length > 5) { const t = f[6] === 'z' ? (z - f[1]) / (f[3] - f[1]) : (x - f[0]) / (f[2] - f[0]); q = f[4] + (f[5] - f[4]) * Math.min(1, Math.max(0, t)); } }
    if (q <= y + .75 && q > h) h = q;
  } return h;
}
export function collide(p, r, h = 1.7) {
  const y0 = p.y + .5, y1 = p.y + h; const bx = b => {
    if (b[4] < y0 || b[1] > y1 || p.x < b[0] - r || p.x > b[3] + r || p.z < b[2] - r || p.z > b[5] + r) return;
    const cx = Math.max(b[0], Math.min(p.x, b[3])), cz = Math.max(b[2], Math.min(p.z, b[5])); let dx = p.x - cx, dz = p.z - cz, d = Math.hypot(dx, dz);
    if (d > 1e-5) { if (d < r) { p.x = cx + dx / d * r; p.z = cz + dz / d * r; } } else { const a = [p.x - b[0], b[3] - p.x, p.z - b[2], b[5] - p.z], i = a.indexOf(Math.min(...a)); if (i === 0) p.x = b[0] - r; else if (i === 1) p.x = b[3] + r; else if (i === 2) p.z = b[2] - r; else p.z = b[5] + r; }
  };
  for (const b of LV.col) bx(b); for (const d of dyn) if (d.on) bx(d.b);
  for (const c of LV.cyl) { if (c[4] < y0 || c[3] > y1) continue; const dx = p.x - c[0], dz = p.z - c[1], d = Math.hypot(dx, dz), m = c[2] + r; if (d < m && d > 1e-5) { p.x = c[0] + dx / d * m; p.z = c[1] + dz / d * m; } }
  if (p.z < -152 && p.z > -230 && p.y > 3) { const dx = p.x, dz = p.z + 173, d = Math.hypot(dx, dz), m = 19.9 - r; if (d > m && !(Math.abs(p.x) < 3 && p.z > -156)) { p.x = dx / d * m; p.z = -173 + dz / d * m; } }
  if (p.z < -362 && p.z > -410) { const dx = p.x, dz = p.z + 380, d = Math.hypot(dx, dz), m = 15.7 - r; if (d > m && !(Math.abs(p.x) < 2.9 && p.z > -366.5)) { p.x = dx / d * m; p.z = -380 + dz / d * m; } }
  if (p.z < -541 && p.y > 43) { const dx = p.x, dz = p.z + 556, d = Math.hypot(dx, dz), m = 16.5 - r; if (d > m && !(Math.abs(p.x) < 2.9 && p.z > -542.5)) { p.x = dx / d * m; p.z = -556 + dz / d * m; } }
  if (p.z < -354.8 && p.z > -365.5) p.x = Math.max(-3.05 + r, Math.min(3.05 - r, p.x));
  if (p.z < -149.8 && p.z > -156 && p.y > 3) p.x = Math.max(-3.3 + r, Math.min(3.3 - r, p.x)) * (p.z > -153.4 ? 1 : 0) + (p.z > -153.4 ? 0 : p.x);
}
export function castSeg(a, b, pad = .22) { // Kamera: erster Treffer 0..1
  let best = 1; const d = [b.x - a.x, b.y - a.y, b.z - a.z], o = [a.x, a.y, a.z];
  const t = B => { let t0 = 0, t1 = best; for (let i = 0; i < 3; i++) { const lo = B[i] - pad, hi = B[i + 3] + pad; if (Math.abs(d[i]) < 1e-6) { if (o[i] < lo || o[i] > hi) return; } else { let p = (lo - o[i]) / d[i], q = (hi - o[i]) / d[i]; if (p > q) [p, q] = [q, p]; t0 = Math.max(t0, p); t1 = Math.min(t1, q); if (t0 > t1) return; } } if (t0 > 0) best = Math.min(best, t0); };
  for (const c of LV.col) t(c); for (const q of dyn) if (q.on && !q.soft) t(q.b);
  for (const c of LV.cyl) if (c[2] > .55 && c[4] - c[3] > 2.6) { const fx = o[0] - c[0], fz = o[2] - c[1], A = d[0] * d[0] + d[2] * d[2], Bq = 2 * (fx * d[0] + fz * d[2]), C = fx * fx + fz * fz - (c[2] + pad) ** 2, D = Bq * Bq - 4 * A * C; if (D > 0 && A > 1e-6) { const q = (-Bq - Math.sqrt(D)) / (2 * A), y = o[1] + d[1] * q; if (q > 0 && q < best && y > c[3] && y < c[4]) best = q; } }
  return best;
}
export function lightAt(p, dir, col) { // Kerzenlicht fuer Figuren
  col.setRGB(0, 0, 0); dir.set(0, .4, 0); for (const l of LV.lights) { const dx = l[0] - p.x, dy = l[1] - p.y - 1.1, dz = l[2] - p.z, d2 = dx * dx + dy * dy + dz * dz; if (d2 > 170) continue; const k = l[3] / (4 * 9.87 * (d2 + .7)) * (1 - d2 / 170), i = 1 / Math.sqrt(d2 + .1), lum = k * (l[4] + l[5] + l[6]); col.r += k * l[4]; col.g += k * l[5]; col.b += k * l[6]; dir.x += dx * i * lum; dir.y += dy * i * lum; dir.z += dz * i * lum; } if (p.z < -410 && (p.z > -486 || p.z < -522)) { col.r += .30; col.g += .36; col.b += .56; dir.x += MOON.x * .9; dir.y += MOON.y * 1.6; dir.z += MOON.z * .5; } dir.normalize();
}

// ---------- Sichtbare Bereiche: was hinter Mauern liegt, wird gar nicht erst gezeichnet
const INNER = { nave: ['carpet', 'wood', 'wax', 'iron', 'glass', 'floor', 'banner', 'stone'], boss: ['floor', 'gold', 'tin', 'wax', 'wood', 'glass', 'black', 'stone'] };
export function cull(W, cam, low) {
  const z = cam.position.z, y = cam.position.y, UN = { crypt: 1, forge: 1, pit: 1, spire: 1, clock: 1, belfry: 1 }, deep = z < -230, high = z < -410, inBoss = z < -152.5 && y > 3, inNave = z < -97 && !inBoss && y > 3, back = -Math.sin(cam.rotation.y);
  if (W.sky) W.sky.visible = !deep || high;
  for (const o of W.group.children) {
    const { zone, k } = o.userData; let v = true; if (deep || UN[zone]) { o.visible = deep && !!UN[zone] && (zone === 'spire' ? high : zone === 'clock' ? high && !(z > -429) : zone === 'belfry' ? high && (z < -505 || !low) : high ? false : zone === 'crypt' ? z > -326 : zone === 'forge' ? z < -262 && z > -372 : z < -330); if (low && o.visible && high && o.userData.z1 !== undefined && (k === 'gold' || k === 'iron' || k === 'wax' || k === 'black' || k === 'stone')) { const f = k === 'stone' ? 58 : 34; if (z - o.userData.z1 > f || o.userData.z0 - z > f * .7) o.visible = false; } continue; }
    if (inBoss) v = zone === 'boss' || (zone === 'nave' && !low); else if (inNave) v = zone === 'nave' || (zone === 'boss' && z < -128 && k !== 'roof') || (z > -112 && (zone === 'stair' || zone === 'yard'));
    else { if (INNER[zone]?.includes(k)) v = zone === 'nave' && z < -76 && !(low && k !== 'floor' && k !== 'stone'); if (zone === 'grave') v = z > -46; if (zone === 'bridge') v = z > -52; if (zone === 'yard' && ['wood', 'wax', 'floor'].includes(k)) v = z < -12; if (zone === 'stair' && k === 'floor') v = z < -60; }
    if (low && (k === 'leaf' || k === 'rose_' || k === 'vine')) v = v && Math.abs(z - (o.geometry.boundingSphere?.center.z ?? z)) < 30;
    if (low && v && o.userData.z1 !== undefined) { const far = k === 'wall' || k === 'roof' || k === 'floor' ? 95 : k === 'stone' ? 62 : 30; if (z - o.userData.z1 > far || o.userData.z0 - z > far * .7) v = false; }
    o.visible = v;
  }
  W.shaft3.visible = inBoss && !deep; W.shaft2.visible = deep && z > -358; W.shaft4.visible = high && z < -484 && z > -526; W.lift.visible = W.liftOn && z < -350 && !high; W.shaft.visible = W.pool.visible = z < -90 && !inBoss && !deep; W.petals.visible = z < -34 && z > -99; W.mist.forEach(m => { if (inNave || inBoss || deep && !high) m.visible = false; });
  const f = W.flames, lo = z - (inNave || inBoss || deep ? 60 : low ? 48 : 85), hi = z + (inNave || inBoss || deep ? 45 : low ? 40 : 70); let a = 0, b = f.z.length; while (a < b && f.z[a] > hi) a++; while (b > a && f.z[b - 1] < lo) b--;
  if (a !== f.a || b !== f.b) { f.a = a; f.b = b; const at = f.geo.attributes.of; at.array.set(f.all.subarray(a * 4, b * 4)); at.needsUpdate = true; f.geo.instanceCount = b - a; }
}
// Einfachere Materialien fuer schwache Hardware
export function matQuality(W, low) {
  for (const o of W.group.children) { o.userData.cs ??= o.castShadow; o.castShadow = o.userData.cs && (!low || ['wall', 'roof'].includes(o.userData.k)); }
  for (const k in W.mat) { const m = W.mat[k]; if (!m.isMeshStandardMaterial) continue; m.userData.n ??= m.normalMap; m.userData.r ??= m.roughnessMap; const n = low && !['wall', 'floor', 'stone'].includes(k) ? null : m.userData.n, r = low ? null : m.userData.r; if (m.normalMap !== n || m.roughnessMap !== r) { m.normalMap = n; m.roughnessMap = r; m.needsUpdate = true; } m.envMapIntensity = low ? 0 : 1; }
}
// ---------- Fledermaeuse (eine Zeichenanweisung fuer alle)
export function bats(scene, n = 70) {
  const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([0, 0, .16, .10, 0, 0, 0, 0, -.20, 0, 0, .16, 0, 0, -.20, -.10, 0, 0, .06, 0, .06, .55, 0, .10, .10, 0, -.10, .55, 0, .10, .42, 0, -.16, .10, 0, -.10, .55, 0, .10, .95, 0, -.02, .42, 0, -.16, -.06, 0, .06, -.10, 0, -.10, -.55, 0, .10, -.55, 0, .10, -.10, 0, -.10, -.42, 0, -.16, -.55, 0, .10, -.42, 0, -.16, -.95, 0, -.02], 3));
  const a = new Float32Array(n * 4), c = new Float32Array(n * 4), C = [[-7.6, 27, -38], [0, 22, -58], [13.6, 40, -93], [-19, 36, -79], [0, 14, -14]]; for (let i = 0; i < n; i++) { const q = C[i % 5]; a.set([q[0], q[1] + R() * 8 - 4, q[2], R() * 6.28], i * 4); c.set([5 + R() * 12, (.35 + R() * .5) * (i % 2 ? 1 : -1), 9 + R() * 6, .7 + R() * .6], i * 4); }
  g.setAttribute('a', new T.InstancedBufferAttribute(a, 4)); g.setAttribute('b', new T.InstancedBufferAttribute(c, 4)); g.instanceCount = n; const burst = { value: -99 };
  const m = new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { t: uTime, bt: burst }, vertexShader: `attribute vec4 a,b;uniform float t,bt;varying float f;void main(){float th=a.w+t*b.y;vec3 c=a.xyz+vec3(sin(th)*b.x,sin(t*.9+a.w*3.)*1.4,cos(th)*b.x*.8);vec2 h=normalize(vec2(cos(th)*b.x,-sin(th)*b.x*.8)*sign(b.y));float k=clamp((t-bt)/4.5,0.,1.);if(k<1.&&fract(a.w*7.)<.6){float s=fract(a.w*13.);vec3 o=vec3(mix(-7.,7.,s),3.+s*3.,-73.);vec3 e=vec3(mix(-16.,16.,fract(a.w*5.)),16.+s*9.,-34.);vec3 p2=mix(o,e,k)+vec3(sin(t*6.+a.w*9.),cos(t*5.+a.w*4.),0.)*.6;c=p2;h=normalize((e-o).xz);}vec3 p=position*b.w;p.y+=abs(position.x)*sin(t*b.z+a.w*5.)*.9*b.w;vec3 w=c+vec3(p.x*h.y+p.z*h.x,p.y,-p.x*h.x+p.z*h.y);vec4 q=viewMatrix*vec4(w,1.);f=exp(-length(q.xyz)*.012);gl_Position=projectionMatrix*q;}`, fragmentShader: `varying float f;void main(){gl_FragColor=vec4(mix(vec3(.05,.05,.085),vec3(.006,.005,.01),f),1.);}` })); m.frustumCulled = false; scene.add(m); return { m, burst };
}
