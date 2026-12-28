import * as T from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { LV, lightAt, floorAt, collide } from './world.js';
const v1 = new T.Vector3(), v2 = new T.Vector3(), v3 = new T.Vector3(), v4 = new T.Vector3(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), q3 = new T.Quaternion();
const S = new T.Vector3(), E = new T.Vector3(), H = new T.Vector3(), G = new T.Vector3();
const LOOK = { maehne2: [.105, .062, .038], blue2: [.10, .22, .30], kupfer2: [.27, .075, .026], gruen: [.07, .20, .11], haut2: [.43, .245, .175], kupfer: [.17, .040, .014], mund: [.26, .055, .050], maehne: [.050, .034, .026], haut: [.27, .135, .088], farbe: [.022, .07, .115], fell: [.105, .078, .056], cloth: [.026, .042, .052], cloth2: [.33, .29, .225], leather: [.07, .038, .022], skin: [.30, .265, .235], bone: [.55, .49, .38], rag: [.075, .062, .052], red: [.15, .010, .016], black: [.012, .012, .017], wood: [.075, .04, .02], hair: [.55, .55, .56], stone: [.085, .09, .11], steel: [.40, .42, .46], dark: [.12, .12, .14], gold: [.60, .37, .13] };
// Schwache Hardware: alle Stoffe einer Figur zu einem Netz mit Eckpunktfarben verschmelzen
function fuse(kind) {
  const g = LV.gltf[kind]; if (g.fused) return; g.fused = true; const L = []; g.scene.traverse(n => { if (n.isSkinnedMesh) L.push(n); }); if (L.length < 2) return;
  const G = L.map(n => { const q = new T.BufferGeometry(), a = n.geometry.attributes, c = a.position.count, k = n.material.name, m = k === 'glow' ? 2 : k === 'blue' ? 3 : ['steel', 'dark', 'gold'].includes(k) ? 1 : HAAR[k] ? -.02 : 0, l = LOOK[k] ?? [.3, .3, .3], col = new Float32Array(c * 4); for (let i = 0; i < c; i++) col.set([...l, m], i * 4); for (const t of ['position', 'normal', 'uv', 'skinIndex', 'skinWeight']) q.setAttribute(t, a[t]); q.setAttribute('look', new T.BufferAttribute(col, 4)); q.setIndex(n.geometry.index); return q; });
  const M = mergeGeometries(G); L[0].geometry = M; L[0].material = L[0].material.clone(); L[0].material.name = 'fused'; L.slice(1).forEach(n => n.parent.remove(n));
}
export const verschmelzen = kind => { if (LV.low) fuse(kind); };
const HAAR = { maehne: 1, maehne2: 1, kupfer: 1, kupfer2: 1, fell: 1, hair: 1 }; // duenne Straehnen bestehen nur aus Kanten: weniger Kantenlicht, sonst glitzern sie weiss
const LIN = (k, kind) => kind === 'hero' && k === 'cloth' ? 'if(!gl_FrontFacing)diffuseColor.rgb*=vec3(9.,.28,.5);' : '';
// Die Spielfigur hebt sich immer vom Dunkel ab: Aufhellung von der Kamera her und kuehles Licht an den oberen Kanten
const HELD = '+diffuseColor.rgb*vec3(.20,.215,.27)*max(dot(normal,Vv),0.)+vec3(.16,.24,.42)*pow(clamp(1.-dot(normal,Vv),0.,1.),2.2)*(.15+.85*clamp((vec4(normal,0.)*viewMatrix).y*.8+.35,0.,1.))*(.10+diffuseColor.rgb*1.6)';
const GANG = { walk: 1, run: 1, sprint: 1 }; // Schrittfolge beim Wechsel beibehalten
export class Actor {
  constructor(kind, scene, o = {}) {
    this.kind = kind; if (LV.low) fuse(kind); const g = LV.gltf[kind]; this.root = clone(g.scene); this.root.updateMatrixWorld = () => { }; // rechnet update() selbst, der Renderer muss es nicht wiederholen
    this.pos = new T.Vector3(); this.yaw = 0; this.r = o.r ?? .38; this.scale = o.scale ?? 1; this.root.scale.setScalar(this.scale); scene.add(this.root); this.bones = {}; this.vy = 0; this.speed = 0; this.flash = { value: 0 }; this.U = { pd: { value: new T.Vector3(0, 1, 0) }, pc: { value: new T.Color() }, pa: { value: new T.Color(.045, .058, .085) }, fl: this.flash, dz: { value: 0 }, el: { value: new T.Color(0, 0, 0) }, g0: { value: new T.Color(3.4, 1.05, .16) }, g1: { value: new T.Color(.35, 1.15, 3.4) } }; this.glow = LV.low && g.fused ? [{ color: this.U.g0.value }, { color: this.U.g1.value }] : []; // Augen und Glut stecken im selben Netz, Merkmal 2 und 3
    const M = {}; this.root.traverse(n => {
      if (n.isBone) this.bones[n.name] = n; if (n.isMesh) {
        n.frustumCulled = false; if (n.isSkinnedMesh) n.boundingSphere = new T.Sphere(new T.Vector3(0, 1, 0), 2); n.castShadow = !LV.low; n.receiveShadow = !LV.low; const k = n.material.name; n.material = M[k] ??= this.mat(k, n.material);
      }
    });
    { let sk = null; this.root.traverse(n => { if (!n.isSkinnedMesh) return; const s = n.skeleton; if (!sk) sk = s; else if (s !== sk && s.bones.length === sk.bones.length && s.bones.every((b, i) => b === sk.bones[i] && s.boneInverses[i].equals(sk.boneInverses[i]))) { s.dispose(); n.bind(sk, n.bindMatrix); } }); if (sk && LV.low) { const u = sk.update; sk.update = () => { if (this.frisch === false) return; this.frisch = false; u.call(sk); }; } } // ein Skelett je Figur, sonst geht es doppelt an die Grafikkarte
    this.mix = new T.AnimationMixer(this.root); this.clips = {}; for (const a of g.animations) { if (kind === 'hero') a.tracks = a.tracks.filter(t => !/^(wA|wB|wC|wD)\.|^weaponL\.(scale|position)/.test(t.name)); const c = this.mix.clipAction(a); this.clips[a.name] = c; }
    this.cape = [0, 1, 2, 3].map(() => ({ x: .12, z: 0, vx: 0, vz: 0 })); this.cur = null; this.ik = 0; this.ikT = o.ik ?? 0; this.grip = o.grip ?? .36; this.twist = 0; this.lyaw = 0;
  }
  mat(k, src) {
    const X = LV.tex; if (k === 'glow' || k === 'blue') { const c = k === 'glow' ? [3.4, 1.05, .16] : [.35, 1.15, 3.4]; const m = new T.MeshBasicMaterial({ color: new T.Color(...c) }); this.glow.push(m); return m; }
    if (k === 'fused') return this.lowMat();
    const me = ['steel', 'dark', 'gold'].includes(k), cl = ['cloth', 'cloth2', 'rag', 'red', 'black', 'fell'].includes(k), m = new T.MeshStandardMaterial({ color: new T.Color(...(LOOK[k] ?? [.3, .3, .3])), metalness: me ? .88 : 0, roughness: me ? (k === 'gold' ? .36 : .42) : cl ? .92 : .7, map: X.grunge, normalMap: cl ? X.fab_n : X.grunge_n, side: cl ? T.DoubleSide : T.FrontSide, normalScale: new T.Vector2(cl ? .7 : ['haut', 'haut2', 'farbe', 'mund'].includes(k) ? .10 : .45, cl ? .7 : ['haut', 'haut2', 'farbe', 'mund'].includes(k) ? .10 : .45) });
    m.customProgramCacheKey = () => 'fig' + LIN(k, this.kind) + (HAAR[k] ? 'h' : '') + (this.kind === 'hero');
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, this.U); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 pd,pc,pa,el;uniform float fl,dz;float hh(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}')
        .replace('#include <map_fragment>', `#include <map_fragment>
${LIN(k, this.kind)}if(dz>0.){float nz=texture2D(map,vMapUv*.7).r*.75+hh(floor(vMapUv*90.))*.25;if(nz<dz)discard;}`)
        .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        vec3 Lp=normalize((viewMatrix*vec4(pd,0.)).xyz),Vv=normalize(vViewPosition);float nl=clamp((dot(normal,Lp)+.3)/1.3,0.,1.);float sp=pow(max(dot(normalize(Lp+Vv),normal),0.),mix(14.,46.,metalnessFactor));float rim=pow(clamp(1.-dot(normal,Vv),0.,1.),3.);
        totalEmissiveRadiance+=diffuseColor.rgb*(1.-metalnessFactor*.72)*(pc*nl+pa*(1.4+normal.y))+pc*sp*mix(.025,1.2,metalnessFactor)*mix(vec3(1.),diffuseColor.rgb*2.2,metalnessFactor)*${HAAR[k] ? '.4' : '1.'}+vec3(.10,.15,.25)*rim*${HAAR[k] ? '.12' : '.42'}*(.35+diffuseColor.rgb*2.)${this.kind === 'hero' ? HELD : ''}+el*(rim*1.3+.03)+vec3(1.,.55,.3)*fl;
        if(dz>0.)totalEmissiveRadiance+=vec3(2.4,.7,.12)*smoothstep(.10,.0,texture2D(map,vMapUv*.7).r*.75+hh(floor(vMapUv*90.))*.25-dz);`);
    }; return m;
  }
  lowMat() {
    const m = new T.MeshLambertMaterial({ map: LV.tex.grunge, side: T.DoubleSide }); m.customProgramCacheKey = () => 'low' + (this.kind === 'hero'); m.onBeforeCompile = s => { Object.assign(s.uniforms, this.U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 look;varying vec4 vLk;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLk=look;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vLk;uniform vec3 pd,pc,pa,el,g0,g1;uniform float fl,dz;').replace('#include <map_fragment>', '#include <map_fragment>\nif(dz>0.&&diffuseColor.r<dz)discard;diffuseColor.rgb*=vLk.a>1.5?vec3(0.):vLk.rgb;' + (this.kind === 'hero' ? 'if(!gl_FrontFacing&&vLk.r<.03&&vLk.b>.03)diffuseColor.rgb=vec3(.21,.010,.022)*(diffuseColor.r*8.+.6);' : '')).replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      vec3 Lp=normalize((viewMatrix*vec4(pd,0.)).xyz),Vv=normalize(vViewPosition);float nl=clamp((dot(normal,Lp)+.3)/1.3,0.,1.);float sp=pow(max(dot(normalize(Lp+Vv),normal),0.),mix(14.,40.,vLk.a));float rim=pow(clamp(1.-dot(normal,Vv),0.,1.),3.);
      totalEmissiveRadiance+=diffuseColor.rgb*(1.-vLk.a*.55)*(pc*nl+pa*(1.4+normal.y))+pc*sp*mix(vec3(vLk.a<-.01?.006:.016),diffuseColor.rgb*2.4,max(vLk.a,0.))+vec3(.10,.15,.25)*rim*(vLk.a<-.01?.12:.42)*(.35+diffuseColor.rgb*2.)${this.kind === 'hero' ? HELD : ''}+el*(rim*1.3+.03)+vec3(1.,.55,.3)*fl;if(dz>0.)totalEmissiveRadiance+=vec3(2.4,.7,.12)*step(.0,dz)*.35;if(vLk.a>1.5)totalEmissiveRadiance=vLk.a<2.5?g0:g1;`); }; return m;
  }
  play(n, { fade = .12, rate = 1, loop = false, at = 0, force = false } = {}) {
    const a = this.clips[n]; if (!a) return; if (this.cur === a && !force) { a.timeScale = rate; return; }
    const p = this.cur; a.reset(); a.setLoop(loop ? T.LoopRepeat : T.LoopOnce, Infinity); a.clampWhenFinished = true; a.timeScale = rate; a.time = at; if (loop && p && GANG[n] && GANG[this.name]) a.time = p.time / p.getClip().duration * a.getClip().duration; a.enabled = true; a.setEffectiveWeight(1); a.play(); if (p && p !== a) a.crossFadeFrom(p, fade, false); else if (p === a) a.fadeIn(.03); this.cur = a; this.name = n;
  }
  move(dx, dz, dt, edge = false) {
    const ox = this.pos.x, oz = this.pos.z; this.pos.x += dx; this.pos.z += dz; const hy = this.pos.y; if (this.jump) this.pos.y = Math.min(hy, this.jy); collide(this.pos, this.r, 1.7, hy); this.pos.y = hy; let f = floorAt(this.pos.x, this.pos.z, this.pos.y);
    if (edge && f < this.pos.y - .8) { this.pos.x = ox; this.pos.z = oz; f = floorAt(ox, oz, this.pos.y); }
    if (this.vy > 0 || this.pos.y > f + .32 || (this.vy < 0 && this.pos.y > f + .02)) { this.vy -= 22 * dt; this.pos.y += (this.vy + 11 * dt) * dt; if (this.vy <= 0 && this.pos.y <= f) { this.jump = 0; this.land = -this.vy; this.pos.y = f; this.vy = 0; } } else { this.pos.y += (f - this.pos.y) * Math.min(1, dt * 16); this.vy = 0; }
  }
  update(dt, t, vel = v4.set(0, 0, 0)) {
    this.frisch = true; // ferne Gegner bewegen sich seltener, dann bleibt auch ihr Skelett auf der Grafikkarte liegen
    this.root.position.copy(this.pos); this.root.rotation.set(this.nick ?? 0, this.yaw + this.lyaw, this.lage ?? 0, 'YXZ'); this.mix.update(dt); if (this.dreh) { const b = this.bones, w = this.dreh; b.spine?.rotateY(-w * .5); b.chest?.rotateY(-w * .5); b.head?.rotateY(w * .7); } if (this.lyaw) { const b = this.bones.spine; if (b) b.rotateY(-this.lyaw * .85); }
    if (this.look && this.bones.head) { this.bones.head.rotateY(this.look); }
    // Umhang: gedaempfte Feder je Knochen
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw), fw = vel.x * s + vel.z * c, sd = vel.x * c - vel.z * s, dy = this.yaw - (this.py ?? this.yaw); this.py = this.yaw; const tr = Math.atan2(Math.sin(dy), Math.cos(dy)) / Math.max(dt, .004);
    const grenz = this.jump ? .30 : .62, zug = this.jump ? Math.max(-.12, Math.min(.24, -this.vy * .034)) : 0; this.cape.forEach((k, i) => { const b = this.bones['cape' + i]; if (!b) return; const w = Math.sin(t * 2.1 + i * .9 + this.pos.x) * .035 + Math.sin(t * 3.7 + i * 1.7) * .02, tx = Math.max(this.jump ? -.16 : -.02, Math.min(grenz, fw * (this.jump ? .02 : i ? .045 : .085) + zug)) + w + (i ? -.02 : .09), tz = Math.max(-.4, Math.min(.4, sd * .04 - tr * .035)); k.vx += ((tx - k.x) * 60 - k.vx * 9) * dt; k.vz += ((tz - k.z) * 50 - k.vz * 8) * dt; k.x += k.vx * dt; k.z += k.vz * dt; b.rotation.set(k.x, 0, k.z); });
    T.Object3D.prototype.updateMatrixWorld.call(this.root, true); this.ik += ((this.noik ? 0 : this.ikT) - this.ik) * Math.min(1, dt * 10); if (this.ik > .02) this.solve();
    lightAt(this.pos, this.U.pd.value, this.U.pc.value); if (this.flash.value > 0) this.flash.value = Math.max(0, this.flash.value - dt * 3.4);
  }
  solve() { // Linke Hand greift den Schaft (2-Knochen-IK)
    const a = this.bones.armL, f = this.bones.foreL, h = this.bones.handL, w = this.bones.weapon; S.setFromMatrixPosition(a.matrixWorld); E.setFromMatrixPosition(f.matrixWorld); H.setFromMatrixPosition(h.matrixWorld); G.set(0, 0, this.grip).applyMatrix4(w.matrixWorld); G.y += .07 * this.scale; v1.copy(H).lerp(G, this.ik); const la = S.distanceTo(E), lb = E.distanceTo(H); v2.copy(v1).sub(S); let d = v2.length(); const mx = la + lb - .004; if (d > mx) { v1.copy(S).addScaledVector(v2, mx / d); d = mx; } d = Math.max(d, Math.abs(la - lb) + .02); v2.normalize();
    v3.copy(E).sub(S).multiplyScalar(1 / la); v3.y -= .55; v3.addScaledVector(v2, -v3.dot(v2)).normalize(); const co = Math.max(-1, Math.min(1, (la * la + d * d - lb * lb) / (2 * la * d))), si = Math.sqrt(1 - co * co); v4.copy(S).addScaledVector(v2, la * co).addScaledVector(v3, la * si);
    const aim = (b, from, o, to) => { q1.setFromUnitVectors(v2.copy(from).sub(o).normalize(), v3.copy(to).sub(o).normalize()); b.getWorldQuaternion(q2); q2.premultiply(q1); b.parent.getWorldQuaternion(q3).invert(); b.quaternion.copy(q3.multiply(q2)); b.updateMatrixWorld(true); };
    const e = v4.clone(); aim(a, E, S, e); E.setFromMatrixPosition(f.matrixWorld); H.setFromMatrixPosition(h.matrixWorld); aim(f, H, E, v1.clone());
  }
  wp(z, y, out, b = 'weapon') { return out.set(0, y, z).applyMatrix4(this.bones[b].matrixWorld); }
  dispose(scene) { scene.remove(this.root); this.mix.stopAllAction(); this.root.traverse(n => { if (n.isMesh) { n.material.dispose(); n.skeleton?.dispose(); } }); }
}
export class Trail {
  constructor(scene, col) { this.n = 44; this.p = new Float32Array(this.n * 6); this.a = new Float32Array(this.n * 2); const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(this.p, 3)); g.setAttribute('al', new T.BufferAttribute(this.a, 1)); const e = [], s = new Float32Array(this.n * 2); for (let i = 0; i < this.n; i++) { s[i * 2 + 1] = 1; if (i) e.push(i * 2 - 2, i * 2 - 1, i * 2, i * 2, i * 2 - 1, i * 2 + 1); } g.setIndex(e); g.setAttribute('sd', new T.BufferAttribute(s, 1)); this.m = new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { c: { value: new T.Color(...col) } }, vertexShader: `attribute float al,sd;varying float a,s;void main(){a=al;s=sd;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`, fragmentShader: `uniform vec3 c;varying float a,s;void main(){float e=clamp(s,0.,1.);gl_FragColor=vec4(c*a*a*(.25+.75*smoothstep(1.,.8,a))*smoothstep(.1,.6,e)*(pow(e,7.)*1.5+pow(e,2.)*.30*(.35+.65*pow(.5+.5*sin(e*46.+a*3.),2.)))*smoothstep(1.,.97,e),1.);}` })); this.m.frustumCulled = false; this.m.renderOrder = 7; this.m.visible = false; scene.add(this.m); this.h = []; this.x = new T.Vector3(); this.y = new T.Vector3(); }
  // Zwischen den gemessenen Klingenlagen wird rund interpoliert, damit die Spur auch bei wenig Bildern geschwungen bleibt
  update(dt, on, act, z0, z1, y0 = 0, y1 = 0) {
    this.h.forEach(q => q.l -= dt * 5.5); this.h = this.h.filter(q => q.l > 0);
    if (on) { act.wp(z0, y0, this.x, this.bone); act.wp(z1, y1, this.y, this.bone); this.h.unshift({ a: this.x.toArray(), b: this.y.toArray(), l: 1 }); if (this.h.length > 18) this.h.pop(); }
    const H = this.h, L = H.length; this.m.visible = L > 1; if (L < 2) return;
    for (let i = 0; i < this.n; i++) {
      const u = i / (this.n - 1) * (L - 1), k = Math.min(L - 2, Math.floor(u)), t = u - k, q0 = H[Math.max(0, k - 1)], q1 = H[k], q2 = H[k + 1], q3 = H[Math.min(L - 1, k + 2)], t2 = t * t, t3 = t2 * t;
      for (let c = 0; c < 3; c++) for (const [f, o] of [['a', 0], ['b', 3]]) this.p[i * 6 + o + c] = .5 * (2 * q1[f][c] + (q2[f][c] - q0[f][c]) * t + (2 * q0[f][c] - 5 * q1[f][c] + 4 * q2[f][c] - q3[f][c]) * t2 + (3 * q1[f][c] - q0[f][c] - 3 * q2[f][c] + q3[f][c]) * t3);
      this.a[i * 2] = this.a[i * 2 + 1] = q1.l + (q2.l - q1.l) * t;
    }
    this.m.geometry.attributes.position.needsUpdate = this.m.geometry.attributes.al.needsUpdate = true;
  }
}
export class Particles {
  constructor(scene, tex, n = 700) { this.n = n; this.P = []; this.pos = new Float32Array(n * 3); this.col = new Float32Array(n * 3); this.sz = new Float32Array(n); const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(this.pos, 3)); g.setAttribute('color', new T.BufferAttribute(this.col, 3)); g.setAttribute('sz', new T.BufferAttribute(this.sz, 1)); this.g = g; const m = new T.Points(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { m: { value: tex } }, vertexShader: `attribute vec3 color;attribute float sz;varying vec3 c;void main(){c=color;vec4 q=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*q;gl_PointSize=min(220.,sz*700./max(.3,-q.z));}`, fragmentShader: `uniform sampler2D m;varying vec3 c;void main(){gl_FragColor=vec4(c*texture2D(m,gl_PointCoord).a,1.);}` })); m.frustumCulled = false; m.renderOrder = 8; scene.add(m); }
  emit(p, n, { c = [2.5, .9, .2], v = 3, up = 1, s = .05, l = .6, g = 6, r = .1, dir } = {}) { for (let i = 0; i < n; i++) { if (this.P.length >= this.n) this.P.shift(); const a = Math.random() * 6.283, z = Math.random() * 2 - 1, q = Math.sqrt(1 - z * z), k = v * (.3 + Math.random() * .9); this.P.push({ x: p.x + (Math.random() - .5) * r * 2, y: p.y + (Math.random() - .5) * r * 2, z: p.z + (Math.random() - .5) * r * 2, vx: q * Math.cos(a) * k + (dir ? dir.x * v : 0), vy: z * k + up, vz: q * Math.sin(a) * k + (dir ? dir.z * v : 0), l: l * (.5 + Math.random() * .8), m: l * 1.3, s: s * (.5 + Math.random()), c, g }); } }
  update(dt) { this.P = this.P.filter(p => (p.l -= dt) > 0); let i = 0; for (const p of this.P) { p.vy -= p.g * dt; p.vx *= 1 - dt * 1.4; p.vz *= 1 - dt * 1.4; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; const k = Math.min(1, p.l / p.m * 1.6); this.pos.set([p.x, p.y, p.z], i * 3); this.col.set([p.c[0] * k, p.c[1] * k, p.c[2] * k], i * 3); this.sz[i++] = p.s; } this.g.setDrawRange(0, i); for (const a of ['position', 'color', 'sz']) this.g.attributes[a].needsUpdate = true; }
}
