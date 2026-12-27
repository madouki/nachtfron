# Einspielen: Noten -> Orchester -> Raum -> Mischung -> mp3. Aufruf: python3 spiele.py [Stuecke]
import time; from orchester import *
E=json.load(open(D+'ereignisse.json')); M=json.load(open(Z+'ton.json')); ALT='/home/claude/game/site_bak18/assets/ton/'; MA=json.load(open(ALT+'ton.json'))
# Raum: Nachhall s, Hoehenanteil, Vorlauf s, Hallanteil
R={'frei':(2.0,.8,.018,.20),'dom':(4.4,.95,.030,.46),'gruft':(3.9,.62,.034,.50),'halle':(2.6,.85,.022,.30),'turm':(2.3,.9,.020,.24),'schrein':(3.4,.9,.026,.40),'arena':(3.0,.9,.024,.29)}
WO=dict(amb0='frei',amb1='dom',amb2='gruft',amb3='turm',amb4='halle',k0='frei',k1='dom',k2='gruft',k3='turm',k4='halle',boss='arena',boss2='arena',stunde='arena',forge='halle',forge2='halle',watch='turm',watch2='turm',glock='frei',dboss2='arena',dforge2='halle',dwatch2='turm',dglock='frei',titel='schrein',rast='schrein',sieg='arena')
MAL={'amb1':2,'amb4':2}   # kurze Stuecke in zwei Fassungen hintereinander
GR={'p':1.,'h':1.12,'s':1.22,'c':1.25,'pk':1.15,'gk':1.1,'gl':1.05,'t':1.,'n':.62,'b':1.,'w':1.05,'r':1.1,'y':.8,'z':.8,'g':1.1}
HU={'p':.004,'h':.007,'s':.010,'c':.020,'pk':.004,'gk':.005,'gl':.008,'t':.004,'n':.004,'b':.008,'w':.012,'r':.010,'y':.003,'z':.001,'g':.003}
hall={}
def art(k): return re.match(r'pk|gk|gl|[a-z]',k).group(0)
def lade(n,pf):
    q=subprocess.run(['ffmpeg','-v','error','-i',pf+n+'.mp3','-f','f32le','-ar',str(SR),'-ac','2','-'],capture_output=True,check=True).stdout; return np.frombuffer(q,'f4').reshape(-1,2)
def laut(x):   # gehoerrichtige Lautheit, grob nach BS.1770, leise Stellen ausgenommen
    y=hoch(x,95,2); y=y+hoch(x,1800,1)*.55; w=int(.4*SR); e=np.array([(y[i:i+w]**2).mean() for i in range(0,len(y)-w,w//2)]); return np.sqrt(e[e>e.max()*.01].mean())
def arrangieren(n,ev,L):
    o=[]; mal=MAL.get(n,1); kampf=n[0] in 'kd'
    for u in range(mal):
        for k,t,v,p,w,en in ev:
            a=art(k); t0=t-.05+u*L; o.append((k,t0,v*en,p,w)); q=k.split('|')
            if a in 'pshc' and len(q)>1 and a!='h':
                m=int(q[0][1:]); d=float(q[1])
                if a=='p' and d>.9 and 50<=m<=76 and n in('amb0','amb1','amb3','titel'): o.append((f's{m}|{q[1]}|3.4',t0,v*en*.55,-p,.3))
                if a=='p' and d>.3 and m>=69 and n in('boss','boss2','stunde','watch','watch2','glock'): o.append((f'b{m-12}|{q[1]}|',t0,v*en*.62,.15,.3))
                if n=='amb1' and u and a=='p' and m>=69 and d<.6: o.append((f'c{m}|{d*1.5:.3f}|a',t0,v*en*.85,p,.6))
                if n=='amb1' and u and a=='p' and m<50 and d>.4: o.append((f's{m}|{q[1]}|4',t0,v*en*.8,.2,.2))
                if n=='amb4' and u and a=='s' and q[2]=='3.2': o.append((f'b{m}|{q[1]}|',t0,v*en*.75,-.2,.3))
                if n=='amb4' and u and a=='p' and m<50 and d>1: [o.append((f'c{m+12+z}|{q[1]}|o',t0,v*en*.42,.0,.6)) for z in(0,7)]
                if n in('titel','amb2') and a=='c' and m>=70 and d<2.2: o.append((f'gl{m}',t0,v*en*.30,.1,.8))
    return gross(n,o,L*mal),L*mal
# Grosses Orchester: liest die Harmonien aus dem Satz und legt Schichten darueber, die sich ueber das Stueck steigern
KAMPF={'boss','boss2','stunde','forge','forge2','watch','watch2','glock'}
TAKT=dict(amb0=(96,8),amb1=(32,8),amb2=(48,12),amb3=(48,8),amb4=(24,8),k0=(16,8),k1=(16,8),k2=(8,12),k3=(8,8),k4=(8,8),boss=(32,12),boss2=(48,12),forge=(16,14),forge2=(16,14),watch=(24,12),watch2=(24,12),glock=(16,12),stunde=(32,12),dboss2=(8,12),dforge2=(8,14),dwatch2=(8,12),dglock=(8,12),titel=(32,12),rast=(16,12),sieg=(7,12))
KURVE={}
def gross(n,ev,L):
    mal=MAL.get(n,1); B,ra=TAKT[n]; bar=L/mal/B; N_=B*mal; kampf=n in KAMPF; dicht=n[0] in 'kd'; leise=n in('rast','amb2'); titel=n in('titel','sieg'); r=rg('gross',n); W_=4 if bar>1.55 else 8; o=[]
    noten=[(t,int(k.split('|')[0][1:]),float(k.split('|')[1]) if k.count('|') else .5,v) for k,t,v,p,w in ev if k[0] in 'cpshb' and re.match(r'^[cpshb]\d+',k)]; lang=[v for t,m,d,v in noten if d>.7] or [v for *_,v in noten]; ref=float(np.median(lang))
    def harm(i):   # Toene des Taktes nach Dauer gewichtet, Bass gesondert
        a,b=i*bar-.03,(i+1)*bar-.03; g=np.zeros(12); ba=None
        for t,m,d,v in noten:
            u=min(b,t+min(d,bar*2))-max(a,t)
            if u>.02:
                g[m%12]+=u*(1.6 if t<a+.1 else 1)*(1.5 if m<52 else 1)
                if t<a+.12 and t>a-.02 and m<56 and (ba is None or m<ba): ba=m
        if g.max()<=0: return None
        f=[c for c in np.argsort(-g) if g[c]>.22*g.max()]; wahl=[f[0]]
        for c in f[1:]:
            if all(min((c-x)%12,(x-c)%12)>2 for x in wahl) and len(wahl)<4: wahl.append(c)
        return (ba%12 if ba is not None else wahl[0]),wahl
    H=[harm(i) for i in range(N_)]; H=[h or next((H[q] for q in range(i,-1,-1) if H[q]),None) or next(x for x in H if x) for i,h in enumerate(H)]
    def I(i): x=i/N_; s=[.40,.70,.55,.80,.62,1.][min(5,int(x*6))]; return .78+.22*s if kampf else 1. if dicht or n=='sieg' else s
    for k,t,v,p,w in ev: o.append((k,t,v*(.82+.26*I(max(0,min(N_-1,int((t+.03)/bar))))),p,w))
    lage=lambda c,lo:lo+(c-lo)%12; g0=ref*(.55 if leise else .75 if dicht else 1.); i=0
    while i<N_:
        q=1
        while i+q<N_ and q<2 and H[i+q][0]==H[i][0] and set(H[i+q][1])==set(H[i][1]) and (i+q)%W_: q+=1   # gleiche Harmonie: Klang durchhalten
        t=i*bar; d=q*bar; s=I(i); g=g0; ba,pc=H[i]; b0=lage(ba,33); en=lambda c:c*np.sqrt(d/1.5)
        o.append((f's{b0+12}|{d*.98:.3f}|5',t,en(g*.60*(.45+.55*s)),-.35,.3)); o.append((f's{b0}|{d*.98:.3f}|4',t,en(g*.58*(.45+.55*s)),-.45,.3))
        spitze=(i+q)%W_==0
        for z,m in enumerate(pc[:3]): o.append((f'w{lage(m,50)}|{d*.96:.3f}|{.8 if spitze else .35}',t,en(g*(.62 if kampf or titel or dicht else .42)*(.30+.70*s)),.35-.2*z,.6))
        if s>.6 and not leise:
            for z,m in enumerate(pc[:4]): o.append((f'r{lage(m,67)}|{d*.97:.3f}|7',t,en(g*(.46 if kampf or dicht else .36)*s),-.5+.3*z,.6))
        if s>.92 and not leise and n[0]!='k':
            for m in(b0,b0+12): o.append((f'b{m}|{d*.92:.3f}|',t,en(g*.60),.4,.4))
            for z,m in enumerate(pc[:4]): o.append((f'c{lage(m,57)}|{d*1.02:.3f}|a',t,en(g*.60),-.4+.27*z,.8)); o.append((f'c{lage(m,69)}|{d*1.02:.3f}|a',t,en(g*.44),.4-.27*z,.8))
        i+=q
    for i in range(N_):
        t=i*bar; s=I(i); g=g0; ba,pc=H[i]; b0=lage(ba,33); pm=lage(ba,40); st=bar/ra; ton=[lage(c,48) for c in pc]
        if (kampf or n[0]=='d') and (s>.85 or i%2==0 or n[0]=='d') or titel and s>.9:   # Streicherfigur im Puls des Stuecks
            for q in range(ra):
                bet=q%3==0 if ra==12 else q in(0,4,8,11) if ra==14 else q%4==0; m=b0+12 if bet or len(ton)<2 else ton[(q*2+i)%len(ton)]
                o.append((f's{m}|{st*.82:.3f}|7',t+q*st,g*(.44 if bet else .27),-.25,.25))
        if i%W_==0 and not leise: o.append(('g|1',t,g*(1.45 if kampf or dicht else 1.0)*(.45+.55*s),0,.5)); o.append((f'pk{pm}',t,g*1.05*(.45+.55*s),.1,.4))
        if i%W_==0 and not leise and (s>.7 or kampf or titel) and n[0]!='k': o.append(('y|1',t,g*(.80 if kampf or n[0]=='d' else .5)*s,.25,.6))
        if i%W_==W_-1 and not leise and (i%(2*W_)==2*W_-1 or kampf or titel):   # Paukenwirbel und Beckenwirbel in die naechste Phrase
            le=min(bar*.98,2.4); z=int(le/.062); a=t+bar-le
            for q in range(z): o.append((f'pk{pm}',a+q*le/z+r.uniform(-.004,.004),g*(.09+.50*(q/z)**2)*(.4+.6*s),.12,.35))
            o.append((f'z|{le:.2f}',a,g*.60*(.35+.65*s),.2,.5))
        if kampf and s>.9 or n[0]=='d' and i%2==0:
            for q in((0,.5,.75) if ra==12 else (0,.5)): o.append(('g|1',t+q*bar,g*.55,0,.3))
    print('   ',n,'Takte',N_,'je %.3f s'%bar,'Noten',len(ev),'->',len(o),flush=True); KURVE[n]=(bar,[0. if dicht else (I(i)-1)*(17. if kampf else 5. if n in('rast','sieg') else 12.5) for i in range(N_)]); return o
def spiele(n):
    t0=time.time(); ev,L,pg=E[n]; ev=[(k,t,v,p,w,pg[k]) for k,t,v,p,w in ev]; ev,L=arrangieren(n,ev,L); N=int((L+7)*SR); tr=np.zeros((N,2),'f4'); se=np.zeros((N,2),'f4'); r=rg(n); z={}
    for k,t,v,p,w in ev:
        a=art(k); z[k]=z.get(k,0)+1; lang=k.count('|')>1 and a in 'pscwr' and float(k.split('|')[1])>.9; y=note(k,z[k]%(2 if lang else 3)); i=max(0,int((t+.03+abs(r.normal(0,HU[a])) )*SR)); g=v*GR[a]*r.uniform(.91,1.08)*(1+.10*np.sin(2*np.pi*t/L*max(1,round(L/16))-1.2)); q=y[:N-i]
        gl,gr=np.clip(1-max(0,p)*.8,.2,1),np.clip(1+min(0,p)*.8,.2,1); q=q*np.array([gl,gr],'f4')*g; tr[i:i+len(q)]+=q; se[i:i+len(q)]+=q*(1+.7*(w or 0))
    T,he,vo,an=R[WO[n]]; ir=hall.setdefault(WO[n],raum(T,he,vo,7)); se=hoch(se,130,1); H=np.stack([fftconvolve(se[:,c]*.75+se[:,1-c]*.25,ir[:,c])[:N] for c in(0,1)],1); x=hoch(tr+H*an,30,2); x=x+hoch(x,5200,1)*.16
    # Summe: sanfte Verdichtung, dann weiche Spitzen
    e=np.sqrt(tief((x**2).mean(1),7,1).clip(1e-12)); th=np.quantile(e[:int(L*SR)],.60); x*=(np.maximum(e/th,1)**-.12)[:,None]; ba_,ku=KURVE[n]; t_=np.arange(0,len(x)/SR+.1,.05); gk=np.array([ku[min(len(ku)-1,int(q/ba_))] for q in t_]); gk=np.convolve(np.pad(gk,20,'edge'),np.hanning(23)/np.hanning(23).sum(),'same')[20:-20]; gk[t_>=L]=ku[-1]; x*=(10**(np.interp(np.arange(len(x))/SR,t_,gk)/20))[:,None]   # Spannungsbogen
    x/=np.quantile(abs(x),.9998)*1.12; x=np.tanh(x*.95)/np.tanh(.95); f=int(1.2*SR); en=int((L+5)*SR); x=x[:en]; x[-f:]*=np.linspace(1,0,f)[:,None]**1.5; x*=.86/abs(x).max()
    a=lade(n,ALT)[:int(MA['st'][n][0]*SR)]; k=laut(a)*MA['st'][n][1]/laut(x[:int(L*SR)])*(1.10 if n in KAMPF else 1.); import scipy.io.wavfile as W; W.write(f'/tmp/m_{n}.wav',SR,(x*32767).astype('i2')); subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'/tmp/m_{n}.wav','-c:a','libmp3lame','-b:a','96k' if n[0] in 'kd' else '112k',Z+n+'.mp3'],check=True)
    M['st'][n]=[round(L,5),round(float(k),4)]; print(n.ljust(8),'%.1fs noten %d zeit %.0fs k %.3f (alt %.3f) spitze*k %.2f'%(L,len(ev),time.time()-t0,k,MA['st'][n][1],k*.86),flush=True)
for n in (sys.argv[1:] or E): spiele(n); cache.clear() if len(cache)>2500 else 0
M['v']=int(time.time()); json.dump(M,open(Z+'ton.json','w'),separators=(',',':'),default=float)
