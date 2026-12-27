# Virtuelles Orchester: spielt die Noten aus lese.py mit eigenen Instrumenten ein (alles berechnet, keine Samples)
import json,sys,re,zlib,subprocess,numpy as np
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt,resample_poly
SR=44100; D='/home/claude/game/ton/'; Z='/home/claude/game/site/assets/ton/'
hz=lambda m:440*2**((m-69)/12); cent=lambda c:2**(c/1200)
def rg(*k): return np.random.default_rng(zlib.crc32(repr(k).encode()))
def huell(n,a,r,ende):   # Anstieg a, Ende der Note bei ende, Ausklang r (Sekunden)
    t=np.arange(n)/SR; e=np.clip(t/a,0,1); e=e*e*(3-2*e); x=np.clip((t-ende)/r,0,1); return e*(1-x*x*(3-2*x))
def pan2(x,p): a=(p+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)],1)*1.414
def band(x,lo,hi,o=2): return sosfilt(butter(o,[lo/(SR/2),min(hi,SR*.47)/(SR/2)],'band',output='sos'),x,axis=0)
def tief(x,f,o=2): return sosfilt(butter(o,min(f,SR*.47)/(SR/2),'low',output='sos'),x,axis=0)
def hoch(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x,axis=0)
def saege(ph,f0,hell=1.):   # bandbegrenzter Saegezahn aus Teiltoenen ueber Phase (Umlaeufe)
    x=np.zeros_like(ph); K=int(min(38,9500/f0)); w=2*np.pi*ph
    for k in range(1,K+1): x+=np.sin(k*w)/k**hell
    return x
# ---------------- Orgel: Register aus echten Pfeifenreihen, Anblasgeraeusch, leichte Verstimmung je Pfeife
PRI=[1,.62,.40,.27,.17,.11,.08,.05,.035,.025]; FLO=[1,.16,.10,.03,.02]; REED=[.8,1,.95,.85,.72,.6,.5,.42,.34,.27,.22,.17,.13,.1]
def orgel(m,d,x,r):
    f=hz(m); n=int((d+.16)*SR); t=np.arange(n)/SR; o=np.zeros((n,2)); lang=d>.55; bass=m<51
    R=[(1,PRI,.85),(2,PRI,.42)]                                   # 8' und 4'
    if bass: R=[(.5,FLO,.75),(1,PRI,.8),(1,REED,.16),(2,FLO,.25)]  # Pedal mit 16' und Zunge
    elif lang: R+=[(1,FLO,.5),(3,FLO,.14),(4,PRI,.16)]
    else: R+=[(4,FLO,.24),(3,FLO,.12)]                             # laufende Figuren hell und schlank
    for i,(k,H,a) in enumerate(R):
        for s in ((-1,1) if i<2 else (0,)):
            fk=f*k*cent(r.uniform(-2.2,2.2)+s*1.6); ph=2*np.pi*(fk*t+r.random()); y=np.zeros(n)
            for j,h in enumerate(H,1):
                if fk*j>12500: break
                an=.045/(1+.35*j)+.006; y+=h*np.sin(j*ph+r.random()*6)*np.minimum(1,t/an)
            o+=pan2(y*a*(.6 if s else 1),.32*s if s else r.uniform(-.3,.3))
    e=huell(n,.012,.085,d); c=band(r.normal(size=n),f*1.8,min(9000,f*5.5))*np.exp(-t/.018)*.55; return (o+pan2(c,0))*e[:,None]
# ---------------- Cembalo: gezupfte Saitenpaare mit steifen Teiltoenen, 8' und 4', Daempfer am Tastenende
def cembalo(m,d,x,r):
    f=hz(m); T=min(5.,d+.5); n=int(T*SR); t=np.arange(n)/SR; o=np.zeros((n,2))
    for k,a,p,zp in((1,1.,-.22,.13),(1,.7,.24,.21),(2,.38,.05,.17)):
        fk=f*k*cent(r.uniform(-1.8,1.8)); B=2.2e-4; y=np.zeros(n)
        for j in range(1,int(min(46,13000/fk))+1):
            fj=fk*j*np.sqrt(1+B*j*j); A=abs(np.sin(np.pi*j*zp))/j**.98; tau=(2.3*(220/fk)**.55)/(1+.17*j+.004*j*j); y+=A*np.sin(2*np.pi*fj*t+r.random()*6.28)*np.exp(-t/tau)
        o+=pan2(y*a,p)
    e=np.minimum(1,t/.0012)*np.where(t<d,1,np.exp(-(t-d)/.07)); q=hoch(r.normal(size=n),2600)*np.exp(-t/.0035)*.9; holz=band(r.normal(size=n),180,420)*np.exp(-t/.02)*.5; o=o*e[:,None]+pan2(q+holz,0)
    return tief(o,9500,1)
# ---------------- Streicher: sechs Pulte mit eigenem Vibrato, Korpusresonanzen, Bogengeraeusch
def korpus(x,m):
    y=x*.55
    for f,b,a in((280,120,.8),(460,160,.7),(720,260,.45),(1150,420,.35),(2700,1300,.42)): y=y+band(x,f-b/2,f+b/2,1)*a
    return y
def streicher(m,d,x,r):
    br=float(x or 5); f=hz(m); kurz=d<.32; n=int((d+(.14 if kurz else .34))*SR); t=np.arange(n)/SR; o=np.zeros((n,2)); V=5 if kurz else 7
    for i in range(V):
        vib=0 if kurz else np.sin(2*np.pi*(r.uniform(4.9,6.2)*t+r.random()))*np.clip((t-.12)/.5,0,1)*r.uniform(7,14)
        dr=np.interp(t,np.linspace(0,t[-1],6),r.uniform(-4,4,6)); c=r.uniform(-6,6)+vib+dr; ph=np.cumsum(f*2**(c/1200))/SR+r.random(); y=saege(ph,f,1.12); y*=1+.05*np.sin(2*np.pi*r.uniform(3,7)*t+r.random()*6); o+=pan2(y,(i/(V-1)*2-1)*.72)
    o=korpus(o,m); o=tief(o,min(8500,420+f*br*1.25),1); bo=band(r.normal(size=n),1800,6500)*.10*(np.exp(-t/.03) if kurz else .22)
    if kurz: e=np.minimum(1,t/.009)*np.exp(-np.maximum(0,t-.03)/(d*1.05+.05))*(1-np.clip((t-d)/.13,0,1))
    else: a=min(.16,d*.28); e=huell(n,a,.30,d)*(1+.10*np.sin(np.pi*np.clip(t/d,0,1)))
    return hoch((o+pan2(bo*V*.5,0))*e[:,None],70,1)
# ---------------- Chor: zwoelf Stimmen, Glottisimpuls durch Formanten
FO={'a':((760,110,1.),(1180,130,.62),(2650,210,.24),(3400,280,.16)),'o':((430,90,1.),(790,110,.50),(2500,200,.10),(3300,280,.07))}
def chor(m,d,x,r):
    vo=x if x in FO else 'a'; f=hz(m); n=int((d+.75)*SR); t=np.arange(n)/SR; S=(.86 if m<57 else 1. if m<67 else 1.1); o=np.zeros((n,2)); V=11
    for i in range(V):
        vz=r.uniform(0,.07); vib=np.sin(2*np.pi*(r.uniform(4.6,6.)*t+r.random()))*np.clip((t-.25)/.7,0,1)*r.uniform(10,24); dr=np.interp(t,np.linspace(0,t[-1],7),r.uniform(-7,7,7)); c=r.uniform(-9,9)+vib+dr-28*np.exp(-t/.07)
        ph=np.cumsum(f*2**(c/1200))/SR+r.random(); y=saege(ph,f,1.35)+r.normal(size=n)*.05; g=np.zeros(n)
        for q,b,a in FO[vo]: q*=S*r.uniform(.97,1.03); g+=band(y,q-b*.75,q+b*.75,1)*a
        o+=pan2(g*huell(n,min(.38,d*.3)+vz,.55,d),(i/(V-1)*2-1)*.85)
    return hoch(o,110,1)
# ---------------- Blech fuer Giesserei und Bosse
def blech(m,d,x,r):
    f=hz(m); n=int((d+.22)*SR); t=np.arange(n)/SR; o=np.zeros((n,2))
    for i in range(3):
        c=r.uniform(-4,4)-35*np.exp(-t/.03)+np.sin(2*np.pi*(5.1*t+r.random()))*np.clip((t-.35)/.5,0,1)*5; ph=np.cumsum(f*2**(c/1200))/SR+r.random(); y=np.zeros(n); la=np.clip(t/.09,0,1)*(.75+.25*np.exp(-t/.25))
        for j in range(1,int(min(26,9000/f))+1): y+=np.sin(2*np.pi*j*ph)*j**-.55*np.exp(-j*f/(500+2300*la))
        o+=pan2(y,(i-1)*.4)
    return o*huell(n,.035,.16,d)[:,None]
def pauke(m,r):
    f=hz(m)*1.; n=int(2.3*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for k,a,T in((1,1,.95),(1.504,.62,.7),(1.742,.25,.32),(2.0,.42,.52),(2.245,.2,.26),(2.494,.25,.4),(2.98,.14,.25)): y+=a*np.sin(2*np.pi*f*k*(t+.0016*np.exp(-t/.04))+r.random()*.6)*np.exp(-t/T)
    s=tief(r.normal(size=n),900)*np.exp(-t/.022)*2.6+tief(r.normal(size=n),190)*np.exp(-t/.09)*3; return pan2((y+s)*np.minimum(1,t/.002),.12)
def glocke(m,r,T=8.5):
    f=hz(m); n=int(T*SR); t=np.arange(n)/SR; o=np.zeros((n,2))
    for k,a,z in((.5,.55,7),(1,.75,4.6),(1.195,.62,3.6),(1.5,.28,2.6),(2,.9,2.9),(2.52,.22,1.6),(2.66,.26,1.5),(3.01,.34,1.4),(4.03,.26,.9),(5.2,.18,.6),(6.6,.12,.4),(8.1,.08,.28)):
        for s in(-1,1): o+=pan2(a*.5*np.sin(2*np.pi*f*k*(1+s*.0007)*t+r.random()*6)*np.exp(-t/z),.4*s)
    s=band(r.normal(size=n),1500,7000)*np.exp(-t/.012)*.6; return (o+pan2(s,0))*np.minimum(1,t/.0015)[:,None]*np.clip((T-t)/1.2,0,1)[:,None]
def glas(m,r):
    f=hz(m); n=int(3.6*SR); t=np.arange(n)/SR; o=np.zeros((n,2))
    for k,a,z in((1,1,1.5),(2.003,.22,.9),(2.76,.30,.55),(5.4,.13,.22),(8.9,.05,.1)):
        for s in(-1,1): o+=pan2(a*np.sin(2*np.pi*f*k*(1+s*.0009)*t+r.random()*6)*np.exp(-t/z),.5*s)
    return o*np.minimum(1,t/.003)[:,None]
def zupf(f,d,r):   # Kontrabass, gezupft
    n=int((d+.7)*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for j in range(1,16): y+=abs(np.sin(np.pi*j*.19))/j**1.1*np.sin(2*np.pi*f*j*np.sqrt(1+9e-5*j*j)*t+r.random()*6)*np.exp(-t/(.85/(1+.32*j)))
    y+=tief(r.normal(size=n),700)*np.exp(-t/.012)*.7; return pan2(y*np.minimum(1,t/.004)*(1-np.clip((t-d)/.6,0,1)),-.08)
def trommel(f0,f1,d,r):
    n=int((d*2.2+.25)*SR); t=np.arange(n)/SR; f=f1*1.12+(f0-f1)*np.exp(-t/(d*.16)); ph=np.cumsum(f)/SR; y=np.sin(2*np.pi*ph)*np.exp(-t/(d*.62))+.45*np.sin(2*np.pi*ph*1.59)*np.exp(-t/(d*.25))+tief(r.normal(size=n),1400)*np.exp(-t/.007)*1.1+tief(r.normal(size=n),260)*np.exp(-t/(d*.3))*.9
    return pan2(y*np.minimum(1,t/.0015),r.uniform(-.1,.1))
def ton(f,d,ty,to,r):
    n=int((d+.12)*SR); t=np.arange(n)/SR; fr=f*(max(to,1)/f)**np.clip(t/d,0,1) if to else np.full(n,f); ph=np.cumsum(fr)/SR; y=np.sin(2*np.pi*ph)
    if ty=='triangle': y+=.12*np.sin(6*np.pi*ph)+.10*np.sin(2*np.pi*ph*2.756)*np.exp(-t/(d*.25))
    return pan2(y*np.minimum(1,t/.003)*np.exp(-t*5.2/d),r.uniform(-.35,.35))
def rausch(d,f0,f1,q,ty,r):
    n=int((d+.1)*SR); t=np.arange(n)/SR; x=r.normal(size=(n,2)); fm=np.sqrt(f0*f1); y=tief(x,max(f0,f1)) if ty=='lowpass' else hoch(x,min(f0,f1)*.9) if ty=='highpass' else band(x,fm*(1-.42/q**.5),fm*(1+.75/q**.5),1)
    return y*(np.minimum(1,t/(d*.10+.001))*np.exp(-t*4.6/d))[:,None]
# ---------------- Grosses Orchester: Hoerner, Tremolo, Becken, Beckenwirbel, grosse Trommel
def horn(m,d,x,r):   # weich, schwillt an; x = Anteil des Anschwellens
    f=hz(m); n=int((d+.45)*SR); t=np.arange(n)/SR; o=np.zeros((n,2)); sw=float(x or .4)
    e=np.clip(t/(d*sw+.05),0,1)**1.3
    for i in range(4):
        c=r.uniform(-5,5)-22*np.exp(-t/.05)+np.sin(2*np.pi*(4.8*t+r.random()))*np.clip((t-.4)/.6,0,1)*4; ph=np.cumsum(f*2**(c/1200))/SR+r.random(); y=np.zeros(n); la=.35+.65*e
        for j in range(1,int(min(18,5200/f))+1): y+=np.sin(2*np.pi*j*ph)*j**-.7*np.exp(-j*f/(260+1100*la))
        o+=pan2(y,(i/1.5-1)*.55)
    return o*(e*(1-np.clip((t-d)/.42,0,1)**1.5))[:,None]
def tremolo(m,d,x,r):
    y=streicher(m,max(d,.4),x or 6,r); t=np.arange(len(y))/SR; w=2*np.pi*np.cumsum(6.6+.5*np.sin(2*np.pi*.7*t+r.random()*6))/SR; return y*(.38+.62*np.abs(np.sin(w))**.7)[:,None]
def becken(d,r):
    n=int(3.6*SR); t=np.arange(n)/SR; o=np.zeros((n,2)); F=np.exp(r.uniform(np.log(320),np.log(11000),150))
    for f in F: o+=pan2(np.sin(2*np.pi*f*t+r.random()*6.28)*np.exp(-t/(1.5*(900/f)**.35)),r.uniform(-.8,.8))*.14
    return hoch((o+r.normal(size=(n,2))*np.exp(-t/.5)[:,None]*.5)*np.minimum(1,t/.004)[:,None],500)
def beckenwirbel(d,r): x=becken(d,r)[:int(1.6*SR)]; n=int((d+.5)*SR); t=np.arange(n)/SR; y=hoch(r.normal(size=(n,2)),2600)+band(r.normal(size=(n,2)),900,3800)*.8; return y*(np.clip(t/d,0,1)**2.6*(1-np.clip((t-d)/.4,0,1)))[:,None]
def grosse(m,r): n=int(2.6*SR); t=np.arange(n)/SR; ph=np.cumsum(36+34*np.exp(-t/.035))/SR; return pan2((np.sin(2*np.pi*ph)*np.exp(-t/.75)+tief(r.normal(size=n),700)*np.exp(-t/.016)*1.6+tief(r.normal(size=n),120)*np.exp(-t/.28)*5)*np.minimum(1,t/.002),0)
cache={}
def note(key,var):
    k=(key,var)
    if k in cache: return cache[k]
    r=rg(key,var); g=re.match(r'^(pk|gl|gk|p|h|s|c|b)(\d+)(?:\|([\d.]+)\|(.*))?$',key)
    if g:
        i,m,d,x=g.group(1),int(g.group(2)),float(g.group(3) or 1),g.group(4); y={'p':lambda:orgel(m,d,x,r),'h':lambda:cembalo(m,d,x,r),'s':lambda:streicher(m,d,x,r),'c':lambda:chor(m,d,x,r),'b':lambda:blech(m,d,x,r),'pk':lambda:pauke(m,r),'gl':lambda:glas(m,r),'gk':lambda:glocke(m,r)}[i]()
    else:
        q=key.split('|')
        if q[0][0] in 'wr' : y=(horn if q[0][0]=='w' else tremolo)(int(q[0][1:]),float(q[1]),q[2],r)
        elif q[0] in('y','z','g'): y={'y':lambda:becken(1,r),'z':lambda:beckenwirbel(float(q[1]),r),'g':lambda:grosse(0,r)}[q[0]]()
        elif q[0]=='t':
            f,d,ty,to=float(q[1]),float(q[2]),q[3],float(q[4])
            if ty=='sawtooth': y=blech(round(69+12*np.log2(f/440)),d*.92,'',r)
            elif to and f<130: y=trommel(f,to,d,r)
            elif ty=='triangle' and f<180 and not to: y=zupf(f,d,r)
            else: y=ton(f,d,ty,to,r)
        else: y=rausch(float(q[1]),float(q[2]),float(q[3]),float(q[4]),q[5],r)
    cache[k]=y=y.astype('f4')/np.sqrt((y**2).sum()/2/SR); return y   # auf Energie 1
# ---------------- Hallraeume: dichter Nachhall mit frequenzabhaengiger Dauer
def raum(T,hell,vor,seed):
    r=np.random.default_rng(seed); n=int((T*1.25+.1)*SR); t=np.arange(n)/SR; o=np.zeros((n,2))
    for lo,hi,k in((40,180,1.12),(180,700,1.),(700,2200,.86),(2200,5200,.60*hell),(5200,12000,.34*hell)): o+=band(r.normal(size=(n,2)),lo,hi,2)*(10**(-3*t/(T*k)))[:,None]
    o*=(1-np.exp(-t/.020))[:,None]; v=int(vor*SR); o=np.concatenate([np.zeros((v,2)),o])
    for i in range(11): a=int((vor*.45+.006+.0085*i+r.uniform(0,.006))*SR); o[a,i%2]+=2.6*(.82**i); o[a+int(.0007*SR),1-i%2]+=1.2*(.82**i)
    return (o/np.sqrt((o**2).sum()/2)).astype('f4')
