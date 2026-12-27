# Einspielen: Noten -> Orchester -> Raum -> Mischung -> mp3. Aufruf: python3 spiele.py [Stuecke]
import time; from orchester import *
E=json.load(open(D+'ereignisse.json')); M=json.load(open(Z+'ton.json')); ALT='/home/claude/game/site_bak18/assets/ton/'; MA=json.load(open(ALT+'ton.json'))
# Raum: Nachhall s, Hoehenanteil, Vorlauf s, Hallanteil
R={'frei':(2.0,.8,.018,.20),'dom':(4.4,.95,.030,.46),'gruft':(3.9,.62,.034,.50),'halle':(2.6,.85,.022,.30),'turm':(2.3,.9,.020,.24),'schrein':(3.4,.9,.026,.40),'arena':(3.0,.9,.024,.29)}
WO=dict(amb0='frei',amb1='dom',amb2='gruft',amb3='turm',amb4='halle',k0='frei',k1='dom',k2='gruft',k3='turm',k4='halle',boss='arena',boss2='arena',stunde='arena',forge='halle',forge2='halle',watch='turm',watch2='turm',glock='frei',dboss2='arena',dforge2='halle',dwatch2='turm',dglock='frei',titel='schrein',rast='schrein',sieg='arena')
MAL={'amb1':2,'amb4':2}   # kurze Stuecke in zwei Fassungen hintereinander
GR={'p':1.,'h':1.12,'s':1.22,'c':1.25,'pk':1.15,'gk':1.1,'gl':1.05,'t':1.,'n':.62,'b':1.}
HU={'p':.004,'h':.007,'s':.010,'c':.020,'pk':.004,'gk':.005,'gl':.008,'t':.004,'n':.004,'b':.008}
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
    return o,L*mal
def spiele(n):
    t0=time.time(); ev,L,pg=E[n]; ev=[(k,t,v,p,w,pg[k]) for k,t,v,p,w in ev]; ev,L=arrangieren(n,ev,L); N=int((L+7)*SR); tr=np.zeros((N,2),'f4'); se=np.zeros((N,2),'f4'); r=rg(n); z={}
    for k,t,v,p,w in ev:
        a=art(k); z[k]=z.get(k,0)+1; lang=k.count('|')>1 and a in 'psc' and float(k.split('|')[1])>.9; y=note(k,z[k]%(2 if lang else 3)); i=max(0,int((t+.03+abs(r.normal(0,HU[a])) )*SR)); g=v*GR[a]*r.uniform(.91,1.08)*(1+.10*np.sin(2*np.pi*t/L*max(1,round(L/16))-1.2)); q=y[:N-i]
        gl,gr=np.clip(1-max(0,p)*.8,.2,1),np.clip(1+min(0,p)*.8,.2,1); q=q*np.array([gl,gr],'f4')*g; tr[i:i+len(q)]+=q; se[i:i+len(q)]+=q*(1+.7*(w or 0))
    T,he,vo,an=R[WO[n]]; ir=hall.setdefault(WO[n],raum(T,he,vo,7)); se=hoch(se,130,1); H=np.stack([fftconvolve(se[:,c]*.75+se[:,1-c]*.25,ir[:,c])[:N] for c in(0,1)],1); x=hoch(tr+H*an,30,2); x=x+hoch(x,5200,1)*.16
    # Summe: sanfte Verdichtung, dann weiche Spitzen
    e=np.sqrt(tief((x**2).mean(1),7,1).clip(1e-12)); th=np.quantile(e[:int(L*SR)],.60); x*=(np.maximum(e/th,1)**-.20)[:,None]; x/=np.quantile(abs(x),.9998)*1.12; x=np.tanh(x*.95)/np.tanh(.95); f=int(1.2*SR); en=int((L+5)*SR); x=x[:en]; x[-f:]*=np.linspace(1,0,f)[:,None]**1.5; x*=.86/abs(x).max()
    a=lade(n,ALT)[:int(MA['st'][n][0]*SR)]; k=laut(a)*MA['st'][n][1]/laut(x[:int(L*SR)]); import scipy.io.wavfile as W; W.write(f'/tmp/m_{n}.wav',SR,(x*32767).astype('i2')); subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'/tmp/m_{n}.wav','-c:a','libmp3lame','-b:a','96k' if n[0] in 'kd' else '112k',Z+n+'.mp3'],check=True)
    M['st'][n]=[round(L,5),round(float(k),4)]; print(n.ljust(8),'%.1fs noten %d zeit %.0fs k %.3f (alt %.3f) spitze*k %.2f'%(L,len(ev),time.time()-t0,k,MA['st'][n][1],k*.86),flush=True)
for n in (sys.argv[1:] or E): spiele(n); cache.clear() if len(cache)>2500 else 0
M['v']=int(time.time()); json.dump(M,open(Z+'ton.json','w'),separators=(',',':'),default=float)
