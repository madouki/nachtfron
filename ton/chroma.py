from pruef import *
def ch(x):
    m=x.mean(1); w=16384; o=[]
    f=np.fft.rfftfreq(w,1/SR); g=(f>110)&(f<1800); pc=np.round(12*np.log2(f[g]/440)).astype(int)%12
    for i in range(0,len(m)-w,w//2): s=np.abs(np.fft.rfft(m[i:i+w]*np.hanning(w)))[g]**1.; o.append(np.bincount(pc,s,12))
    o=np.array(o); return o/(np.linalg.norm(o,axis=1)[:,None]+1e-9)
for n in (__import__('sys').argv[1:] or ('amb0','amb1','amb2','amb3','amb4','boss','boss2','stunde','forge','watch','glock','titel','rast','sieg')):
    L=json.load(open(ALT+'ton.json'))['st'][n][0]; a,b=[ch(lade(n,p)[:int(L*SR)]) for p in(ALT,Z)]; k=min(len(a),len(b)); c=(a[:k]*b[:k]).sum(1); print(n.ljust(7),'Harmonie-Gleichheit %.3f, schwaechste Stelle %.2f'%(c.mean(),np.quantile(c,.02)))
