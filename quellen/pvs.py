# Sichtbarkeit vorab: welche Abschnitte sind von wo zu sehen? Ergebnis: site/assets/sicht.json (nur Stufe 0)
import json,sys
from play import *
JS=r"""async()=>{const g=__g,W=g.W,R=g.R,w=await import('/site/js/world.js'),T=await import('three');g.setTier(0);const C=W.group.children,N=C.length,id=o=>o.userData.zone+'_'+o.userData.k;
const S=new T.Scene(),M=C.map((o,i)=>{const m=new T.Mesh(o.geometry,new T.MeshBasicMaterial({color:new T.Color().setRGB(((i+1)&255)/255,((i+1)>>8)/255,0,T.LinearSRGBColorSpace),side:o.material.side??2,fog:false,toneMapped:false}));m.material.side=T.DoubleSide;m.matrixAutoUpdate=false;m.matrix.copy(o.matrix);m.matrixWorld.copy(o.matrixWorld);m.frustumCulled=true;const gl=o.material.transparent;m.renderOrder=gl?1:0;m.material.depthWrite=!gl;S.add(m);return m});
const Q=320,rt=new T.WebGLRenderTarget(Q,Q,{type:T.UnsignedByteType,minFilter:T.NearestFilter,magFilter:T.NearestFilter,colorSpace:T.NoColorSpace}),px=new Uint8Array(Q*Q*4),cam=new T.PerspectiveCamera(92,1,.08,700);
const B={},SCH=4;const dirs=[[0,0,-1],[0,0,1],[1,0,0],[-1,0,0],[0,1,.01],[0,-1,.01]];
const F=w.LV.flo,P=new Map();const add=(x,y,z)=>{const k=[Math.round(x/3),Math.round(y/1.5),Math.round(z/3)].join();if(!P.has(k))P.set(k,[x,y,z])};
for(const f of F){if(f[0]==='c'){for(let a=-f[3];a<=f[3];a+=3)for(let b=-f[3];b<=f[3];b+=3)if(a*a+b*b<=f[3]*f[3])for(const h of [1,3.2])add(f[1]+a,f[4]+h,f[2]+b);continue}const nx=Math.max(1,Math.ceil((f[2]-f[0])/3)),nz=Math.max(1,Math.ceil((f[3]-f[1])/3));for(let i=0;i<=nx;i++)for(let j=0;j<=nz;j++){const x=f[0]+(f[2]-f[0])*(.04+.92*i/nx),z=f[1]+(f[3]-f[1])*(.04+.92*j/nz),y=w.floorAt(x,z,Math.max(f[4],f[5]??f[4])+.3);if(y>-99)for(const h of [1,3.2])add(x,y+h,z)}}
let n=0;const alt=R.getRenderTarget();R.setClearColor(0,0);const cc=R.toneMapping;for(const [x,y,z] of P.values()){const b=Math.floor(z/SCH);const s=B[b]??=new Set();for(const d of dirs){cam.position.set(x,y,z);cam.up.set(0,1,0);cam.lookAt(x+d[0],y+d[1],z+d[2]);cam.updateMatrixWorld();R.setRenderTarget(rt);R.clear();R.render(S,cam);R.readRenderTargetPixels(rt,0,0,Q,Q,px);const z2=new Map();for(let i=0;i<px.length;i+=4){const v=px[i]+px[i+1]*256;if(v)z2.set(v,(z2.get(v)||0)+1)}for(const [v,c] of z2)if(c>1)s.add(v-1)}n++}
R.setRenderTarget(alt);const out={};for(const b in B)out[b]=[...B[b]].sort((a,b)=>a-b);return {n:N,schritt:SCH,namen:C.map(o=>id(o)+Math.round(o.userData.z0??0)),z:out,punkte:n}}"""
def f(pg):
    r=pg.evaluate(JS); print('abschnitte',r['n'],'punkte',r['punkte'],'zellen',len(r['z']))
    for b in ('5','2','-1','-5','-12','-16','-26','-35'): 
        if b in r['z']: print(b,len(r['z'][b]))
    json.dump(r,open('sicht_roh.json','w'))
run(f,320,200)
