# Durchgang zum Orgelturm: die runde Aussenmauer (Radius 24) ragt bis z=-149 ins Kirchenschiff und verdeckt die Tuer. Diese Flaechen entfernen.
# Beliebig oft ausfuehrbar, nach jedem Bau der Burg: python3 tuer.py
import json,struct,numpy as np
A='/home/claude/game/site/assets/'
for n in('castle','castle_lo'):
    b=bytearray(open(A+n+'.glb','rb').read()); L=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+L]); B=28+L
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; o=B+v.get('byteOffset',0)+a.get('byteOffset',0); t={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]; k={'SCALAR':1,'VEC3':3}[a['type']]; return np.frombuffer(b,t,a['count']*k,o).reshape(-1,k)
    for nd in j['nodes']:
        if nd.get('name')!='boss_wall': continue
        for p in j['meshes'][nd['mesh']]['primitives']:
            P=acc(p['attributes']['POSITION'])+np.array(nd.get('translation',(0,0,0))); I=acc(p['indices']).reshape(-1,3); T=P[I]; r=np.hypot(T[...,0],T[...,2]+173)
            w=(np.abs(r-24)<.25).all(1)&(np.abs(T[...,0]).max(1)<9.6)&(T[...,2].min(1)>-151.2); print(n,'entfernt',int(w.sum())); I[w]=0
    open(A+n+'.glb','wb').write(b)
