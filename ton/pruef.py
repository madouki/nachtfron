# Vergleich alt/neu: Spektrum, Dynamik, Stimmung, Breite, Schleifennaht
import sys; from orchester import *; ALT='/home/claude/game/site_bak18/assets/ton/'
def lade(n,pf):
    q=subprocess.run(['ffmpeg','-v','error','-i',pf+n+'.mp3','-f','f32le','-ar',str(SR),'-ac','2','-'],capture_output=True,check=True).stdout; return np.frombuffer(q,'f4').reshape(-1,2)
B=[(30,90),(90,250),(250,700),(700,2000),(2000,5000),(5000,12000)]
for n in sys.argv[1:]:
    for nm,pf in(('alt',ALT),('neu',Z)):
        L=json.load(open(pf+'ton.json'))['st'][n][0]; x=lade(n,pf); y=x[:int(L*SR)]; s=np.abs(np.fft.rfft(y.mean(1)))**2; f=np.fft.rfftfreq(len(y),1/SR); T=s[(f>30)&(f<12000)].sum(); w=int(.4*SR); e=np.array([np.sqrt((y[i:i+w]**2).mean()) for i in range(0,len(y)-w,w)]); c=np.corrcoef(y[:,0],y[:,1])[0,1]; cr=abs(y).max()/np.sqrt((y**2).mean())
        nz=np.concatenate([y,x[:SR]]); nz[len(y):len(y)+min(SR,len(x)-len(y))]+=x[len(y):len(y)+SR]; a,b=[np.sqrt((nz[len(y)+int(o*SR):len(y)+int((o+.3)*SR)]**2).mean()) for o in(-.3,.0)]
        print(n.ljust(7),nm,' '.join('%5.1f'%(10*np.log10(s[(f>=lo)&(f<hi)].sum()/T+1e-9)) for lo,hi in B),'dB | dyn %.1f dB crest %.1f korr %.2f naht %.2f->%.2f'%(20*np.log10(np.quantile(e,.95)/np.quantile(e,.1)),cr,c,a,b))
