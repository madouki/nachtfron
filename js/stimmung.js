// Stimmung: Feuer der Laeuteschreine, Mondfenster der Turmkammer, Wasserfaden im Schacht
import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { LV, MOON, uTime, uFlash } from './world.js';
const NS = `float h1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}`;
const ADD = { transparent: true, depthWrite: false, blending: T.AdditiveBlending };
// Quadrat, das sich zur Kamera dreht: aufrecht (Flamme) oder ganz (Schein)
const steh = (b, h, y) => `varying vec2 u;varying float na;void main(){u=uv;vec3 c=(modelMatrix*vec4(0.,${y},0.,1.)).xyz;vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]);na=smoothstep(.7,2.,distance(c,cameraPosition));gl_Position=projectionMatrix*viewMatrix*vec4(c+r*position.x*${b}+vec3(0.,position.y+.5,0.)*${h},1.);}`;

// ---------- Laeuteschreine: ruhende Glut, nach dem Anschlagen ein volles Feuer. Beim Rasten laeuft ein Lichtring ueber den Boden
export function schreinBau(scene, L) {
  const eb = new T.PlaneGeometry(1, 1), kreis = new T.CircleGeometry(1, 40).rotateX(-Math.PI / 2);
  return L.map((s, i) => {
    const u = { t: uTime, k: { value: .1 }, w: { value: 9 }, s: { value: i * 3.7 } }, g = new T.Group(); g.position.set(...s.p); scene.add(g);
    const netz = (geo, vs, fs, o) => { const m = new T.Mesh(geo, new T.ShaderMaterial({ ...ADD, uniforms: u, vertexShader: vs, fragmentShader: fs })); m.renderOrder = o; m.frustumCulled = false; g.add(m); return m; };
    // Flamme: drei Zungen aus steigendem Rauschen, unten blau angehaucht
    netz(eb, steh('1.15', '1.25', '.38'), `varying vec2 u;varying float na;uniform float t,k,s;${NS}void main(){float y=u.y,x=(u.x-.5)*2.;float a=ns(vec2(x*2.2+s,y*2.4-t*2.1)),b=ns(vec2(x*5.+s,y*5.-t*3.7));x+=(a-.5)*.52*y+(b-.5)*.34*y;float hoch=k*(.72+.28*ns(vec2(t*1.7,s)));float z=y/max(.05,hoch),br=.66*pow(max(0.,1.-z),.72)*(.72+.56*a)*smoothstep(-.06,.16,y)*(.55+.45*min(1.,k));
float zu=.62+.38*ns(vec2(x*4.5+s,y*3.2-t*3.1)),f=smoothstep(br,br*.25,abs(x))*step(z,1.)*zu;float kern=smoothstep(.62,.0,abs(x)/max(.02,br))*(1.-z);vec3 c=mix(vec3(1.9,.34,.03),vec3(3.2,1.5,.38),kern)*f+vec3(.10,.22,.75)*f*smoothstep(.22,.02,y)*.6;gl_FragColor=vec4(c*(.55+.6*b)*na,1.);}`, 6);
    // Schein in der Luft: laeuft ohne Rand aus
    netz(eb, steh('4.4', '4.4', '-1.15'), `varying vec2 u;varying float na;uniform float t,k,s;void main(){vec2 p=u*2.-1.;float r=dot(p,p);if(r>1.)discard;float q=1.-r,f=.92+.08*sin(t*7.+s)*sin(t*3.1+s);gl_FragColor=vec4(vec3(1.,.42,.12)*(exp(-r*9.)*.42+exp(-r*2.6)*.10)*q*q*min(1.6,k)*f*(.4+.6*na),1.);}`, 5);
    // Licht am Boden: flackert, die Buegel werfen Schatten, der Ring laeuft beim Rasten nach aussen
    const b = netz(kreis, `varying vec2 p;varying float d;uniform float w;void main(){float R=w<2.4?9.:4.2;p=position.xz*R;vec4 q=viewMatrix*modelMatrix*vec4(position.x*R,.045,position.z*R,1.);d=-q.z;gl_Position=projectionMatrix*q;}`, `varying vec2 p;varying float d;uniform float t,k,s,w;${NS}void main(){float r=length(p),a=atan(p.y,p.x),fl=.86+.14*ns(vec2(t*6.,s));float sch=1.-.62*smoothstep(.13,.0,abs(sin(a+.05*sin(t*5.+s))))*smoothstep(.55,.9,r);float l=exp(-r*r*.33)*smoothstep(4.2,2.6,r)*.34*min(1.5,k)*fl*sch*(.8+.4*ns(p*2.3+s));
float R=w*4.4,rg=w<2.4?exp(-pow((r-R)*2.6,2.))*(1.-w/2.4)*smoothstep(9.,7.,r)*(.6+.8*ns(vec2(a*6.,r*1.4-t))):0.;gl_FragColor=vec4((vec3(1.,.40,.11)*l+vec3(1.25,.70,.24)*rg*1.1)*exp(-d*.02),1.);}`, 2);
    return { g, u, b, an: false, wecken() { u.w.value = 0; u.k.value = 1.9; }, tick(dt, wach, da) { g.visible = da; if (!da) return; const z = (wach ? 1 : .16) * (LV.low ? .78 : 1); u.k.value += (z - u.k.value) * Math.min(1, dt * (u.k.value > z ? 1.1 : 2.4)); u.w.value = Math.min(9, u.w.value + dt); } };
  });
}

// ---------- Mond durch die Fenster der Turmkammer: Bahnen in der Luft und Fensterbilder am Boden, im Blitz gleissend
export function kammerBau(scene) {
  const g = new T.Group(); scene.add(g); const H = 40, s = MOON.x > 0 ? 1 : -1, P = [], U = [], K = [], BP = [], BU = [], BK = []; let n = 0;
  const vier = (A, B, a, b, c, d, u, k) => { A.push(...a, ...b, ...c, ...a, ...c, ...d); B.push(...u[0], ...u[1], ...u[2], ...u[0], ...u[2], ...u[3]); return k; };
  for (const e of [s, -s]) for (const z of [-433.6, -440.4]) { const st = e === s ? 1 : .32, x0 = e * 6.5, x1 = x0 - e * 5.6, dz = MOON.z > 0 ? -1.2 : 1.2;
    for (const o of LV.low ? [0] : [-.5, 0, .5]) { vier(P, U, [x0, H + 5.2, z + o], [x0, H + 2.1, z + o], [x1 + e * 1.6, H + .05, z + o * 1.5 + dz], [x1 - e * 1.5, H + .05, z + o * 1.5 + dz], [[0, 0], [0, 1], [1, 1], [1, 0]]); for (let i = 0; i < 6; i++) K.push(st, n); n++; }
    vier(BP, BU, [x1 + e * 1.7, H + .05, z + dz * .75 - 1.05], [x1 + e * 1.7, H + .05, z + dz * .75 + 1.05], [x1 - e * 1.7, H + .05, z + dz * 1.15 + 1.35], [x1 - e * 1.7, H + .05, z + dz * 1.15 - 1.35], [[0, 0], [1, 0], [1, 1], [0, 1]]); for (let i = 0; i < 6; i++) BK.push(st, n); }
  const geo = (p, u, k) => { const q = new T.BufferGeometry(); q.setAttribute('position', new T.Float32BufferAttribute(p, 3)); q.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); q.setAttribute('k', new T.Float32BufferAttribute(k, 2)); return q; };
  const vs = 'attribute vec2 k;varying vec2 u,q;varying vec3 w;void main(){u=uv;q=k;w=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', un = { t: uTime, f: uFlash };
  const add = (q, fs, o) => { const m = new T.Mesh(q, new T.ShaderMaterial({ ...ADD, side: T.DoubleSide, uniforms: un, vertexShader: vs, fragmentShader: `varying vec2 u,q;varying vec3 w;uniform float t,f;${NS}${fs}` })); m.renderOrder = o; m.frustumCulled = false; g.add(m); };
  add(geo(P, U, K), `void main(){float y=u.y,e=smoothstep(0.,.16,y)*smoothstep(1.,.84,y)*pow(1.-u.x,1.1),r=ns(vec2(y*8.+q.y,t*.12))*ns(vec2(y*21.+q.y,t*.2)),st=.7+.6*ns(w.xy*1.4+vec2(t*.13,-t*.2)),na=smoothstep(.4,3.,length(w-cameraPosition));gl_FragColor=vec4(vec3(.42,.54,1.05)*(.24+1.9*f)*(.3+2.4*r)*e*st*na*q.x*.55,1.);}`, 4);
  add(geo(BP, BU, BK), `void main(){vec2 p=vec2(u.x*2.-1.,u.y);float bo=p.y<.62?1.-smoothstep(.72,.84,abs(p.x)):1.-smoothstep(.72,.86,length(vec2(p.x,(p.y-.62)*2.1)));float sp=smoothstep(.03,.09,abs(p.x))*smoothstep(.02,.05,abs(p.y-.34));float a=bo*sp*smoothstep(0.,.06,p.y)*(.75+.4*ns(w.xz*1.6+t*.05));gl_FragColor=vec4(vec3(.40,.52,1.)*a*(.26+2.2*f)*q.x,1.);}`, 2);
  return g;
}

// ---------- Wasserfaden im Schacht: faellt aus der Kathedrale herab, sammelt sich zur Lache, Ringe laufen nach aussen
export function schachtBau(scene) {
  const g = new T.Group(); scene.add(g); g.position.set(0, -20, -256); const un = { t: uTime };
  const add = (q, m, o) => { const x = new T.Mesh(q, m); x.renderOrder = o; x.frustumCulled = false; g.add(x); return x; };
  add(new T.CircleGeometry(3.1, 48).rotateX(-Math.PI / 2).translate(0, .035, 0), new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: un, vertexShader: 'varying vec3 p,w;void main(){p=position;vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}', fragmentShader: `varying vec3 p,w;uniform float t;${NS}void main(){float r=length(p.xz),a=atan(p.z,p.x),rand=2.35+.42*sin(a*3.+1.)+.24*sin(a*7.)+.3*ns(p.xz*2.);float m=smoothstep(rand,rand-.35,r);if(m<.01)discard;float ph=r*7.-t*5.5,am=exp(-r*.85);vec2 d=p.xz/max(r,.01);vec3 N=normalize(vec3(d.x*cos(ph)*am*.55+(ns(p.xz*3.+t*.5)-.5)*.16,1.,d.y*cos(ph)*am*.55+(ns(p.xz*3.-t*.4)-.5)*.16)),V=normalize(cameraPosition-w),R=reflect(-V,N);float f=.10+.9*pow(1.-max(0.,dot(V,N)),3.);float ob=smoothstep(.45,1.,R.y);vec3 c=vec3(.006,.016,.024)+vec3(.24,.40,.62)*ob*f*1.6+vec3(1.1,.48,.14)*smoothstep(.55,.95,R.x)*f*.28+vec3(.6,.85,1.1)*pow(max(0.,R.y),60.)*.55+vec3(.22,.33,.42)*smoothstep(.6,.0,r)*(.35+.65*ns(vec2(a*5.,t*9.)));gl_FragColor=vec4(c,m*(.72+.25*f));}` }), 1);
  // Strahl: zwei gekreuzte Baender mit fallenden Faeden, unten Spritzer
  const q = mergeGeometries([0, 1.05, 2.1].slice(0, LV.low ? 2 : 3).map(r => new T.PlaneGeometry(.95, 12).translate(0, 6, 0).rotateY(r)));
  add(q, new T.ShaderMaterial({ ...ADD, side: T.DoubleSide, uniforms: un, vertexShader: 'varying vec2 u;varying float na;void main(){u=uv;vec4 q=modelMatrix*vec4(position,1.);na=smoothstep(.6,2.4,distance(q.xz,cameraPosition.xz));gl_Position=projectionMatrix*viewMatrix*q;}', fragmentShader: `varying vec2 u;varying float na;uniform float t;${NS}void main(){float x=u.x*2.-1.,y=1.-u.y,b=.20+.55*y*y+.10*ns(vec2(y*4.-t*2.,3.));x+=(ns(vec2(y*3.-t*1.3,7.))-.5)*.22;float a=ns(vec2(x*6.,y*9.-t*4.6)),c=ns(vec2(x*17.,y*26.-t*11.));float f=smoothstep(b,b*.2,abs(x))*smoothstep(.42,1.,a*.62+c*.5)*smoothstep(0.,.25,y);gl_FragColor=vec4(vec3(.30,.44,.60)*f*(.35+.45*y)*na*.62,1.);}` }), 5);
  const n = LV.low ? 40 : 90, w = new Float32Array(n * 3); for (let i = 0; i < n; i++) { w[i * 3] = i * 2.399; w[i * 3 + 1] = (i * 37 % 97) / 97; w[i * 3 + 2] = (i * 53 % 89) / 89; }
  const pg = new T.BufferGeometry(); pg.setAttribute('position', new T.BufferAttribute(w, 3));
  const pt = new T.Points(pg, new T.ShaderMaterial({ ...ADD, uniforms: un, vertexShader: 'uniform float t;varying float a;void main(){float f=fract(t*(.9+.7*position.y)+position.z*7.),v=.35+.75*position.y,h=(.5+.8*position.z);vec3 p=vec3(sin(position.x)*f*v,4.*h*f*(1.-f)*.55+.05,cos(position.x)*f*v);a=1.-f;vec4 q=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*q;gl_PointSize=clamp(22./max(.5,-q.z),1.2,7.);}', fragmentShader: 'varying float a;void main(){float l=length(gl_PointCoord*2.-1.);gl_FragColor=vec4(vec3(.40,.55,.72)*smoothstep(1.,.1,l)*a*.55,1.);}' })); pt.frustumCulled = false; pt.renderOrder = 5; g.add(pt);
  return g;
}
