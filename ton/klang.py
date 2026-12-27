# Alle Soundeffekte, physikalisch nachempfunden und berechnet: klingende Koerper (Metall, Stein, Holz), Stimmen aus Kehlkopf und Mundraum, stroemende Luft, Wasser, Glut
# python3 klang.py           alles neu berechnen und als fx.mp3 schreiben (Lautheit je Effekt wie in der alten Fassung)
import sys,json,time,subprocess,numpy as np,scipy.io.wavfile as W
from orchester import SR,Z,rg,band,tief,hoch,pan2,glocke,glas,pauke,chor,raum,hz
from scipy.signal import fftconvolve,stft,istft
ALT='/home/claude/game/site_bak19/assets/ton/'
T=lambda d: np.arange(int(d*SR))/SR
def leg(o,x,t=0,g=1.):   # Klang x ab Zeit t auf die Spur o mischen
    i=int(t*SR); x=x if x.ndim==2 else np.stack([x,x],1); n=min(len(x),len(o)-i)
    if n>0: o[i:i+n]+=x[:n]*g
    return o
leer=lambda d: np.zeros((int(d*SR),2))
def an(x,a=.002): n=max(1,int(a*SR)); x=x.copy(); w=np.linspace(0,1,n); x[:n]*=w if x.ndim==1 else w[:,None]; return x
def spek(x,H):   # zeitabhaengiges Filter: H(Zeit, Frequenz) auf dem Spektrum
    n=len(x); f,t,X=stft(x,SR,nperseg=1024,noverlap=768); X*=H(t[None,:],np.maximum(f,20)[:,None]); y=istft(X,SR,nperseg=1024,noverlap=768)[1]; return np.pad(y,(0,max(0,n-len(y))))[:n]
def bahn(d,P): return lambda t: np.exp(np.interp(t/d,[p[0] for p in P],[np.log(p[1]) for p in P]))
def luft(d,F,b,E,r,rauh=.0):   # Luftzug: F = Frequenzverlauf, b = Breite in Oktaven, E = Lautstaerkeverlauf
    fn=bahn(d,F); o=[]
    for s in(0,1):
        y=spek(r.normal(size=int(d*SR)),lambda t,f: np.exp(-(np.log2(f/fn(t))/b)**2)+.22*np.exp(-(np.log2(f/(fn(t)*2.3))/(b*1.3))**2)); t=T(d); e=np.interp(t/d,[p[0] for p in E],[p[1] for p in E]); 
        if rauh: e=e*(1+rauh*tief(r.normal(size=len(t)),22)*8)
        o.append(y*e)
    m=(o[0]+o[1])*.5; return np.stack([m+.45*o[0],m+.45*o[1]],1)
def moden(F,A,Ta,d,r,doppel=.0012,breit=.5):   # klingender Koerper aus einzelnen Eigentoenen
    t=T(d); o=np.zeros((len(t),2))
    for f,a,z in zip(F,A,Ta):
        if f>16000: continue
        for s in((-1,1) if doppel else (0,)): o+=pan2(a*np.sin(2*np.pi*f*(1+s*doppel)*t+r.random()*6.28)*np.exp(-t/z),breit*s*r.random())
    return o
def klick(d,f0,f1,z,r): t=T(d); return band(r.normal(size=(len(t),2))*.6+r.normal(size=(len(t),1))*.6,f0,f1)*np.exp(-t/z)[:,None]
def bums(f0,f1,z,r,d=None,k=.03):   # dumpfer Koerperschlag, Tonhoehe faellt schnell
    t=T(d or z*5); p=np.cumsum(f1+(f0-f1)*np.exp(-t/k))/SR; y=np.sin(2*np.pi*p)+.25*np.sin(2*np.pi*p*2.1)*np.exp(-t/(z*.4)); return an(np.tanh(1.5*y*np.exp(-t/z)),.0015)
def klinge(f,z,r,n=9,hell=1.):   # Schwertstahl: Eigentoene eines Stabs, fast unharmonisch
    k=np.array([1,1.42,2.756,3.61,5.404,6.9,8.933,11.1,13.34][:n])*(1+r.normal(size=n)*.012); return f*k,[(.5+.5*r.random())*hell**i/(1+.16*i) for i in range(n)],[z/(1+.42*i+.13*i*i) for i in range(n)]
def stahl(f,z,d,r,hell=1.,anschlag=.6): return an(moden(*klinge(f,z,r,9,hell),d,r)+klick(d,2500,12000,.006,r)*anschlag*2.2,.0006)
def platte(f,z,d,r,n=26,anschlag=.5):   # Blech, Ruestung: viele dichte Eigentoene
    F=f*np.sort(r.uniform(1,14,n))**.92; return an(moden(F,(F/f)**-.55*r.uniform(.3,1,n),z*(F/f)**-.62,d,r,.0008)*.5+klick(d,900,8000,.008,r)*anschlag,.0006)
def koernung(d,n,r,F,z,vert=lambda u:u,g=lambda q:1,breit=.7):   # viele kleine Stuecke: Kies, Splitter, Funken
    o=leer(d+.25)
    for i in range(n):
        q=vert(r.random()); f=r.uniform(*F); x=moden([f,f*r.uniform(1.4,2.2),f*r.uniform(2.4,3.4)],[1,.6,.35],[z*r.uniform(.5,1.6)]*3,min(.25,z*7),r,0); x+=klick(len(x)/SR,f*.7,min(15000,f*2.6),z*.5,r)[:len(x)]*.9
        leg(o,pan2(x[:,0],r.uniform(-breit,breit)),q*d,r.uniform(.25,1)*g(q))
    return o
def fleisch(d,r,tiefe=1.): t=T(d); return luft(d,[(0,1700),(.25,520),(1,210)],.95,[(0,1),(.12,.75),(.5,.2),(1,0)],r,.5)*2.4+pan2(bums(170,58,.055,r,d)*1.1*tiefe,0)
VO={'a':(730,1090,2440),'o':(430,780,2300),'u':(320,700,2200),'e':(480,1750,2450),'i':(300,2150,2900),'ae':(690,1550,2400),'x':(850,1650,3100)}
def stimme(d,F,V,E,r,rauh=.3,hauch=.25,kehl=.0,zitter=.02,groesse=1.,q=.11,kratz=0.):   # Kehlkopf (unregelmaessige Impulse) durch wandernde Mundraeume
    t=T(d); n=len(t); f0=bahn(d,F)(t)*(1+zitter*tief(r.normal(size=n),14)*14+.012*rauh*tief(r.normal(size=n),70)*8); p=np.cumsum(f0)/SR; ph=p%1
    s=np.where(ph<.62,np.sin(np.pi*ph/.62)**2,0); s=np.diff(s,prepend=0)*SR/f0*.08
    if kehl: s=s*(1+kehl*np.sign(np.sin(np.pi*p)))+kehl*.5*np.diff(np.maximum(0,np.sin(np.pi*p))**3,prepend=0)*SR/f0*.06   # halbe Tonhoehe: Knurren
    zu=np.floor(p).astype(int); s*=(1+rauh*r.normal(size=zu.max()+2)[zu]*.8)
    if kratz: s=np.tanh(s*(1+kratz*4))*(1-kratz*.3)+kratz*.35*r.normal(size=n)*np.abs(np.sin(np.pi*ph))
    h=r.normal(size=n)*(.35+.65*(ph<.5))*hauch*.45; x=s/np.sqrt((s**2).mean()+1e-9)*.35+h
    vt=[v[0] for v in V]; Q=np.array([VO[v[1]] for v in V],float)/groesse
    def H(tt,f):
        y=0
        for i,(g,b) in enumerate(((1,q),(.72,q),(.40,q*1.2))): c=np.interp(tt/d,vt,Q[:,i]); y=y+g*np.exp(-np.abs(np.log2(f/c)/ (b*2.2))**1.6)
        return y+.05*np.minimum(1,(400/f))+.10*np.exp(-(np.log2(f/(3700/groesse))/.35)**2)
    y=spek(x,H); return y*np.interp(t/d,[e[0] for e in E],[e[1] for e in E])
def blase(f,z,r): t=T(z*6); return an(np.sin(2*np.pi*np.cumsum(f*(1+.9*t/(z*6))**1.5)/SR)*np.exp(-t/z),.002)   # Luftblase im Wasser
def knister(d,n,r): o=leer(d+.05); [leg(o,pan2(klick(.02,1500,9000,.0016,r)[:,0],r.uniform(-.8,.8)),r.random()*d,r.random()**3*3) for _ in range(n)]; return o
HA={}
def hall(x,g,TT=1.3,hell=.8,vor=.006):   # Steinraum um den Klang
    k=(TT,hell); HA.setdefault(k,None)
    if HA[k] is None: q=raum(TT,hell,vor,int(TT*100)); HA[k]=q/np.sqrt((q**2).sum()/2)
    n=len(x)+int(TT*.95*SR); w=np.stack([fftconvolve(x.mean(1)*.7+x[:,c]*.3,HA[k][:,c])[:n] for c in(0,1)],1); o=np.zeros((n,2)); o[:len(x)]=x; w=np.pad(w,((0,n-len(w)),(0,0))); return o+w*g
K={}; 
def K_(name,n=1,wet=.12,TT=1.,ende=None): return lambda fn: K.__setitem__(name,(fn,n,wet,TT,ende)) or fn
midi=lambda f: 69+12*np.log2(f/440)
def turm(f,d,r,a=1.): return glocke(midi(f),r,d)*a
# ---------------- Waffen
@K_('swing',3,.05)
def _(r,k): d=.27; return luft(d,[(0,420),(.42,r.uniform(1500,1900)),(1,620)],.55,[(0,0),(.16,.25),(.42,1),(.62,.4),(1,0)],r)+stahl(r.uniform(2100,2500),.10,d,r,1,0)*.018
@K_('heavy',3,.07)
def _(r,k): d=.46; return luft(d,[(0,190),(.45,r.uniform(760,950)),(1,240)],.7,[(0,0),(.2,.3),(.46,1),(.66,.45),(1,0)],r,.3)+luft(d,[(0,90),(.5,190),(1,80)],.5,[(0,0),(.45,1),(1,0)],r)*.9
@K_('foe',3,.07)
def _(r,k): d=.36; return luft(d,[(0,240),(.5,r.uniform(700,900)),(1,300)],.6,[(0,0),(.25,.3),(.5,1),(1,0)],r,.5)
@K_('sichel',3,.08)
def _(r,k): d=.19; return luft(d,[(0,1500),(.45,r.uniform(4000,4800)),(1,2200)],.42,[(0,0),(.4,1),(1,0)],r)+stahl(3300*r.uniform(.95,1.05),.14,.35,r,1,0)[:int(d*SR)]*.03
@K_('wucht',2,.10)
def _(r,k): d=.62; return luft(d,[(0,95),(.55,430),(1,130)],.75,[(0,0),(.3,.25),(.56,1),(.75,.4),(1,0)],r,.5)*.7+luft(d,[(0,58),(.55,105),(1,50)],.4,[(0,0),(.5,1),(1,0)],r)*3.2
@K_('hit',4,.08)
def _(r,k): d=.30; o=leg(leer(.5),fleisch(d,r)); leg(o,koernung(.05,5,r,(700,1700),.006),.004,.30); return leg(o,stahl(r.uniform(1500,1900),.07,.4,r,.8,.5),0,.10)
@K_('krit',2,.22,1.8)
def _(r,k): o=leg(leer(1.5),fleisch(.4,r,1.4),0,1.1); leg(o,bums(130,34,.20,r,1.1),.0,1.); leg(o,stahl(1180,.55,1.4,r,1,.9),0,.28); leg(o,koernung(.22,16,r,(900,2600),.008,lambda u:u*u),.02,.35); return leg(o,turm(293.7,1.4,r),.01,.16)
@K_('clang',3,.16)
def _(r,k): f=r.uniform(820,1050); o=leg(leer(.9),stahl(f,.24,.9,r,1,1.)); leg(o,stahl(f*1.37,.17,.7,r,1,.6),.012,.7); return leg(o,bums(210,120,.03,r,.2),0,.4)
@K_('parry',2,.30,2.2)
def _(r,k): o=leg(leer(2.6),stahl(980*r.uniform(.98,1.02),.95,2.5,r,1.03,1.3)); leg(o,stahl(1467,.7,2.2,r,1,.8),.006,.7); leg(o,turm(392,2.5,r),.0,.42); leg(o,koernung(.18,14,r,(4200,9000),.006,lambda u:u*u),.0,.22); return leg(o,bums(190,85,.05,r,.3),0,.55)
@K_('funke',3,.10)
def _(r,k): return leg(leg(leer(.32),koernung(.16,9,r,(3800,9500),.007,lambda u:u*u),0,.8),stahl(r.uniform(2300,2900),.07,.3,r,1,.8),0,.5)
@K_('wurf',2,.05)
def _(r,k): d=.34; x=luft(d,[(0,520),(.35,1700),(1,700)],.55,[(0,0),(.3,1),(1,0)],r); t=T(d); return x*(1+.7*np.sin(2*np.pi*17*t))[:,None]
@K_('wurfK',2,.08)
def _(r,k): d=.36; x=luft(d,[(0,900),(.4,2600),(1,1500)],.4,[(0,0),(.2,1),(1,0)],r); t=T(d); return x*(np.maximum(0,np.sin(2*np.pi*13.5*t+.6))**2)[:,None]*1.6+stahl(1900,.12,d,r,1,0)*.03
@K_('wurfG',1,.35,2.4)
def _(r,k): o=leg(leer(1.9),glas(midi(880),r)[:int(1.8*SR)],0,.8); leg(o,glas(midi(1320),r)[:int(1.4*SR)],.03,.35); return leg(o,luft(.3,[(0,1500),(.5,6000),(1,3500)],.5,[(0,0),(.3,1),(1,0)],r),0,.7)
@K_('wurfL',2,.16)
def _(r,k): d=.95; o=leg(leer(1.1),luft(d,[(0,260),(.15,900),(1,300)],1.,[(0,0),(.08,1),(.4,.45),(1,0)],r,1.)); leg(o,koernung(.05,8,r,(2400,5200),.02),0,.5); leg(o,bums(115,48,.12,r,.6),0,.9); return leg(o,knister(.8,40,r),.05,.4)
@K_('bruch',1,.18)
def _(r,k): o=leg(leer(1.5),bums(120,42,.13,r,.8),0,1.); leg(o,luft(.7,[(0,900),(.3,400),(1,180)],1.1,[(0,1),(.3,.5),(1,0)],r,.8),0,1.); return leg(o,koernung(1.05,46,r,(420,2300),.014,lambda u:u**1.8,lambda q:1-q*.6),.02,.6)
@K_('peits',3,.06)
def _(r,k): d=.30; return luft(d,[(0,480),(.5,r.uniform(1900,2400)),(.8,3600),(1,1500)],.5,[(0,0),(.2,.3),(.62,1),(.78,.5),(1,0)],r)
@K_('knall',3,.30,1.5)
def _(r,k): o=leg(leer(.55),klick(.10,900,9500,.0045,r),0,1.6); leg(o,luft(.12,[(0,5200),(.3,1700),(1,500)],1.0,[(0,1),(.15,.45),(1,0)],r),0,.7); leg(o,bums(260,120,.018,r,.12),0,.35); return leg(o,turm(1174.7*r.uniform(.99,1.01),.5,r),.002,.13)
# ---------------- Laeuterin
@K_('step',4,.05)
def _(r,k): o=leg(leer(.16),klick(.05,300,1500,.007,r),0,.55); leg(o,bums(150,95,.018,r,.1),0,.55); return leg(o,klick(.07,1400,5200,.012,r),.028+r.random()*.012,.16)
@K_('schrittE',4,.02)
def _(r,k): o=leg(leer(.2),luft(.12,[(0,420),(1,170)],.8,[(0,1),(.3,.6),(1,0)],r),0,1.); return leg(o,koernung(.09,11,r,(1500,4200),.0035),.01,.08)
@K_('schrittW',4,.12)
def _(r,k): o=leg(leer(.34),luft(.26,[(0,700),(.3,1500),(1,500)],.9,[(0,0),(.12,1),(.4,.4),(1,0)],r,1.),0,.8); [leg(o,pan2(blase(r.uniform(420,1100),.018,r),r.uniform(-.5,.5)),r.uniform(.03,.2),.32) for _ in range(5)]; return o
@K_('schwer',3,.07)
def _(r,k): o=leg(leer(.5),bums(105,44,.07,r,.4),0,1.); leg(o,klick(.12,200,1100,.02,r),0,.5); return leg(o,platte(620,.05,.3,r,18,.4),.02,.13)
@K_('stoff',3,.02)
def _(r,k): d=.18; return luft(d,[(0,1100),(.4,2100),(1,1300)],.9,[(0,0),(.25,.8),(.45,.3),(.65,.7),(1,0)],r,1.2)
@K_('roll',3,.04)
def _(r,k): d=.36; o=leg(leer(.42),luft(d,[(0,700),(.4,1300),(1,500)],1.,[(0,0),(.15,.8),(.4,.35),(.62,.8),(1,0)],r,1.)); leg(o,bums(120,70,.03,r,.2),.13,.6); return leg(o,bums(105,60,.03,r,.18),.23,.4)
@K_('hurt',3,.06)
def _(r,k): o=leg(leer(.55),fleisch(.32,r,1.2)); leg(o,pan2(stimme(.30,[(0,300+30*k),(.25,350+20*k),(1,215)],[(0,'ae'),(1,'o')],[(0,0),(.08,1),(.4,.7),(1,0)],r,.25,.55,0,.01,.87),0),.03,1.5); return leg(o,platte(900,.05,.3,r,14,.3),.01,.12)
@K_('fluegel',2,.07)
def _(r,k): o=leer(.75); leg(o,luft(.26,[(0,260),(.35,900),(1,240)],.9,[(0,0),(.3,1),(1,0)],r,.6),0,1.2); leg(o,bums(125,55,.06,r,.35),.05,.55); leg(o,luft(.34,[(0,380),(.4,760),(1,190)],.9,[(0,0),(.35,.9),(1,0)],r,.6),.17); return leg(o,koernung(.32,16,r,(2600,5200),.0025),.04,.10)
@K_('luftschritt',2,.14)
def _(r,k): d=.46; o=leg(leer(.75),luft(d,[(0,380),(.3,2700),(1,480)],.6,[(0,0),(.25,1),(.5,.45),(1,0)],r)); leg(o,luft(.3,[(0,130),(1,70)],.5,[(0,0),(.3,1),(1,0)],r),0,.9); return leg(o,glas(midi(1174.7),r)[:int(.6*SR)],.03,.035)
@K_('heal',1,.45,2.)
def _(r,k):
    o=leer(1.9); [leg(o,glas(midi(f),r)[:int(1.4*SR)],i*.09,.32) for i,f in enumerate((392,494,587,784))]; leg(o,sum(np.pad(chor(m,1.0,'a',r)[:int(1.6*SR)],((0,max(0,int(1.6*SR)-len(chor(m,1.0,'a',r)))),(0,0))) for m in(55,62,67))*.35,.05); [leg(o,pan2(blase(r.uniform(300,800),.02,r),r.uniform(-.4,.4)),.02+i*.06,.25) for i in range(6)]; return o
@K_('herz',2,.0)
def _(r,k): o=leg(leer(.42),tief(bums(66,38,.055,r,.25),150),0,1.); return leg(o,tief(bums(60,34,.06,r,.2),130),.19,.7)
@K_('death',1,.5,3.2)
def _(r,k):
    o=leer(4.2); [leg(o,chor(m,3.2,'o',r),0,.55) for m in(38,41,45,50)]; leg(o,pauke(38,r),0,.8); return leg(o,turm(98,4.1,r),.02,.65)
@K_('win',1,.5,2.8)
def _(r,k):
    o=leer(3.9); [leg(o,chor(m,3.0-i*.14,'a',r),i*.16,.4) for i,m in enumerate((50,57,62,66,69))]; [leg(o,turm(f,3.2,r),i*.16,.30) for i,f in enumerate((146.8,220,293.7,370))]; return o
@K_('level',1,.45,2.)
def _(r,k): o=leer(2.1); [leg(o,glas(midi(f),r)[:int(1.6*SR)],i*.07,.4) for i,f in enumerate((294,440,587,740,880,1174))]; return leg(o,turm(146.8,2.,r),0,.5)
# ---------------- Glocken und Einschlaege
@K_('bell',1,.4,3.)
def _(r,k): o=leg(leer(3.9),turm(196,3.9,r)); return leg(o,bums(160,98,.05,r,.3),0,.35)
@K_('shrine',1,.5,3.4)
def _(r,k): o=leg(leer(5.4),turm(146.8,5.4,r)); return leg(o,turm(220,4.6,r),.02,.22)
@K_('small',1,.35,2.)
def _(r,k): return turm(587.3,1.9,r)
@K_('fern',1,1.6,3.4)
def _(r,k): return tief(turm(110,3.9,r),900)
@K_('pickup',1,.35,2.)
def _(r,k): o=leg(leer(2.1),turm(440,2.,r)); leg(o,turm(587.3,1.9,r),.13,.8); return leg(o,koernung(.25,10,r,(5200,9800),.02,lambda u:u),.05,.07)
@K_('brk',1,.3,2.4)
def _(r,k): o=leg(leer(2.9),turm(98,2.8,r),0,.9); leg(o,bums(150,40,.18,r,1.),0,1.); leg(o,stahl(700,.4,1.6,r,1,1.),0,.4); return leg(o,koernung(.55,26,r,(600,3200),.013,lambda u:u*u),.0,.4)
@K_('amboss',1,.25,1.6)
def _(r,k): o=leg(leer(1.4),stahl(1240,.42,1.4,r,.95,1.4)); leg(o,stahl(1890,.3,1.,r,.9,0),0,.5); return leg(o,bums(170,95,.05,r,.3),0,.5)
@K_('thud',3,.12)
def _(r,k): o=leg(leer(.8),bums(110,34,.15,r,.8),0,1.2); leg(o,luft(.5,[(0,420),(1,90)],1.,[(0,1),(.2,.5),(1,0)],r,.5),0,1.); return leg(o,koernung(.35,12,r,(420,1500),.011,lambda u:u**1.5),.03,.22)
@K_('boom',2,.25,1.8)
def _(r,k): o=leg(leer(1.2),bums(140,30,.26,r,1.2,.05),0,1.3); leg(o,luft(1.,[(0,1100),(.12,480),(1,80)],1.2,[(0,1),(.15,.7),(.5,.25),(1,0)],r,.6),0,1.6); return leg(o,koernung(.8,24,r,(350,1700),.014,lambda u:.08+.92*u**1.4),.02,.32)
@K_('thunder',1,.5,3.)
def _(r,k):
    d=2.9; t=T(d); o=leer(d); e=np.exp(-t/.95)*(1+2.2*np.clip(tief(r.normal(size=len(t)),5)*22,-.4,1.2)); x=r.normal(size=(len(t),2))*.6+r.normal(size=(len(t),1)); leg(o,tief(x,170)*e[:,None]*3.2*np.minimum(1,t/.02)[:,None]); leg(o,luft(.7,[(0,2600),(.2,900),(1,200)],1.2,[(0,1),(.08,.5),(.16,.9),(.4,.3),(1,0)],r,1.4),0,1.1); return o
@K_('splash',2,.22,1.6)
def _(r,k): o=leg(leer(1.),luft(.75,[(0,500),(.2,1500),(1,520)],1.2,[(0,0),(.07,1),(.3,.5),(1,0)],r,1.),0,1.); leg(o,bums(120,62,.07,r,.4),0,.8); [leg(o,pan2(blase(r.uniform(260,1300),r.uniform(.012,.035),r),r.uniform(-.8,.8)),r.uniform(.05,.75),r.uniform(.15,.5)) for _ in range(20)]; return o
@K_('gate',1,.25,1.8)
def _(r,k):
    d=2.45; o=leg(leer(d+.1),luft(d,[(0,120),(.5,160),(1,110)],.9,[(0,0),(.05,.8),(.92,.8),(1,0)],r,1.),0,1.1)
    for i in range(14): leg(o,platte(r.uniform(420,520),.07,.35,r,20,.8),i*.17,.5); leg(o,bums(130,75,.03,r,.18),i*.17,.4)
    leg(o,pan2(knarre(d,r,95,130),.2),0,.18); return o
def knarre(d,r,f0,f1):   # Holz oder Eisen, das haftet und gleitet
    t=T(d); f=np.linspace(f0,f1,len(t))*(1+.25*tief(r.normal(size=len(t)),6)*20); p=np.cumsum(f)/SR; z=np.diff(np.floor(p),prepend=0)*r.uniform(.4,1,len(t)); return sum(g*fftconvolve(z,np.exp(-T(.03)/.006)*np.sin(2*np.pi*q*T(.03)))[:len(t)] for q,g in((640,1),(1130,.8),(1980,.5),(3100,.25)))
# ---------------- Gegner
@K_('ghoul',3,.10)
def _(r,k): d=.62+.1*r.random(); f=r.uniform(88,112); return pan2(stimme(d,[(0,f*.8),(.3,f*1.25),(1,f*.62)],[(0,'o'),(.35,'a'),(1,'u')],[(0,0),(.12,.8),(.4,1),(1,0)],r,.7,.5,.65,.03,1.08,.12,.35),0)+luft(d,[(0,700),(.5,1100),(1,500)],.6,[(0,0),(.4,1),(1,0)],r,.8)*.20
@K_('ghoulT',2,.16)
def _(r,k): d=1.05; o=leg(leer(1.3),pan2(stimme(d,[(0,150),(.15,190),(1,52)],[(0,'a'),(.4,'o'),(1,'u')],[(0,0),(.05,1),(.5,.6),(1,0)],r,.8,.6,.6,.03,1.1,.12,.4),0)); leg(o,luft(.8,[(0,900),(1,320)],.6,[(0,0),(.3,1),(1,0)],r,1.),.3,.25); return leg(o,bums(110,55,.06,r,.3),.62,.13)
@K_('geist',2,.9,2.4)
def _(r,k):
    d=1.05; o=leer(1.2)
    for i in range(3): leg(o,pan2(stimme(d,[(0,0+r.uniform(380,470)),(.4,r.uniform(520,620)),(1,r.uniform(300,380))],[(0,'u'),(.5,'i'),(1,'u')],[(0,0),(.35,1),(1,0)],r,.05,1.5,0,.012,.92,.09),(-.6,0,.6)[i]),i*.05,.5)
    return leg(o,fluestern(1.,r),.05,.35)
def fluestern(d,r,n=None):   # unverstaendliches Raunen: Hauch durch schnell wechselnde Mundformen
    o=leer(d+.1)
    for s in range(3):
        m=int(d*7); P=[(i/m,r.choice(list('aoei'))) for i in range(m+1)]; E=[(0,0)]+[(i/(2*m),(1 if i%2 else .12)*r.uniform(.5,1)) for i in range(1,2*m)]+[(1,0)]; leg(o,pan2(stimme(d,[(0,120),(1,110)],P,E,r,0,3.,0,.02,r.uniform(.85,1.05),.10),(-.7,.1,.7)[s]),r.random()*.08,.7)
    return hoch(o,300)
@K_('geistT',1,1.1,2.8)
def _(r,k):
    d=1.4; o=leer(1.5)
    for i in range(4): leg(o,pan2(stimme(d,[(0,r.uniform(700,820)),(.12,r.uniform(900,1000)),(1,r.uniform(170,230))],[(0,'i'),(.3,'a'),(1,'u')],[(0,0),(.04,1),(.45,.55),(1,0)],r,.15,1.1,0,.015,.88,.10),(-.7,-.2,.3,.7)[i]),i*.02,.5)
    return leg(o,luft(1.2,[(0,3200),(1,500)],.4,[(0,0),(.1,1),(1,0)],r),.05,.4)
@K_('ritter',3,.14)
def _(r,k):
    d=.7; f=r.uniform(62,74); o=leg(leer(.95),pan2(stimme(d,[(0,f),(.3,f*1.2),(1,f*.7)],[(0,'u'),(.4,'o'),(1,'u')],[(0,0),(.12,1),(.5,.7),(1,0)],r,.5,.4,.5,.02,1.28,.12,.2),0)); o=o+.5*np.pad(o,((int(.0031*SR),0),(0,0)))[:len(o)]+.3*np.pad(o,((int(.0053*SR),0),(0,0)))[:len(o)]   # hohler Helm
    q=.05
    for i in range(5): leg(o,platte(r.uniform(700,1300),.05,.3,r,16,.5),q,.16*r.uniform(.5,1)); q+=r.uniform(.06,.14)
    return o
@K_('ruestT',1,.18)
def _(r,k):
    o=leg(leer(1.6),pan2(stimme(.9,[(0,92),(.15,108),(1,38)],[(0,'a'),(.5,'o'),(1,'u')],[(0,0),(.06,1),(.6,.5),(1,0)],r,.7,.5,.5,.02,1.28,.12,.3),0))
    for q,g in((0,.5),(.16,.6),(.27,.5),(.44,1.),(.52,.6),(.70,.8),(.83,.35),(.94,.2)): leg(o,platte(r.uniform(330,900),.12,.6,r,24,.8),q,g*.55)
    return leg(o,bums(110,40,.11,r,.6),.44,1.)
@K_('zahn',1,.12)
def _(r,k):
    o=leer(1.35); [leg(o,platte(r.uniform(1500,1700),.022,.1,r,10,1.),i*.055,.6) for i in range(9)]; leg(o,pan2(knarre(.5,r,160,260),0),0,.25); return leg(o,glas(midi(1318.5),r)[:int(.9*SR)],.5,.35)
@K_('stein',3,.12)
def _(r,k): d=.62; return leg(leg(leer(.8),luft(d,[(0,260),(.5,380),(1,190)],.8,[(0,0),(.15,1),(.4,.5),(.65,.9),(1,0)],r,1.6),0,1.2),koernung(.55,16,r,(380,1500),.010),0,.40)
@K_('steinT',1,.16)
def _(r,k): o=leg(leer(1.5),bums(95,40,.12,r,.7),0,.9); leg(o,luft(1.1,[(0,800),(1,170)],1.1,[(0,1),(.3,.6),(1,0)],r,1.),0,1.); return leg(o,koernung(1.1,44,r,(260,1600),.016,lambda u:u**1.5,lambda q:1.1-q*.8),0,.6)
@K_('roar',1,.4,2.6)
def _(r,k):
    d=2.1; o=leer(2.3)
    for i,(f,g,p) in enumerate(((58,1.35,0),(74,1.2,-.5),(88,1.12,.5))): leg(o,pan2(stimme(d,[(0,f*.8),(.18,f*1.5),(.6,f*1.35),(1,f*.7)],[(0,'o'),(.2,'a'),(.6,'ae'),(1,'o')],[(0,0),(.10,.8),(.25,1),(.65,.8),(1,0)],r,.8,.6,.7,.03,g,.13,.6),p),i*.03,1.)
    leg(o,luft(d,[(0,300),(.3,900),(1,240)],.9,[(0,0),(.2,1),(.7,.6),(1,0)],r,1.),0,.4); return leg(o,bums(70,32,.4,r,1.6,.1),.05,.6)
def rabe(r,d,f,g=1.): return stimme(d,[(0,f*.85),(.2,f*1.12),(1,f*.72)],[(0,'ae'),(.25,'x'),(1,'a')],[(0,0),(.08,1),(.6,.8),(1,0)],r,.9,.5,.35,.02,.62,.13,.9)*g
@K_('kraehe',3,.14)
def _(r,k): o=leer(.72); f=r.uniform(340,420); leg(o,pan2(rabe(r,.24,f),0),0); return leg(o,pan2(rabe(r,.27,f*.95),0),.30,.85)
@K_('kraeheT',2,.16)
def _(r,k): o=leer(.75); leg(o,pan2(rabe(r,.36,520),0),0); return leg(o,luft(.4,[(0,500),(.4,1100),(1,350)],.9,[(0,0),(.3,1),(1,0)],r,2.),.12,.5)
@K_('raben',2,.7,2.2)
def _(r,k): o=leer(1.05)
@K_('bats',1,.18)
def _(r,k): return None
# ---------------- Umgebung und Oberflaeche
@K_('kerze',2,.10)
def _(r,k): o=leg(leer(.36),koernung(.07,10,r,(2600,6500),.016)); return leg(o,luft(.2,[(0,2400),(1,900)],.7,[(0,1),(1,0)],r),.02,.5)
@K_('gust',1,.35,2.)
def _(r,k): d=2.7; return luft(d,[(0,260),(.3,620),(.6,980),(1,340)],.42,[(0,0),(.3,.7),(.6,1),(1,0)],r,.9)+luft(d,[(0,700),(.5,1750),(1,900)],.13,[(0,0),(.45,1),(1,0)],r,.4)*.9
@K_('fire',2,.08)
def _(r,k): d=.8; return leg(luft(d,[(0,180),(.25,900),(1,300)],1.1,[(0,0),(.15,1),(.5,.5),(1,0)],r,1.6)*1.2,knister(.75,46,r),0,.6)
@K_('glimm',2,.5,1.8)
def _(r,k): return leg(leg(leer(.8),glas(midi(2637),r)[:int(.7*SR)],0,.6),glas(midi(3951),r)[:int(.6*SR)],.03,.4)
@K_('asche',2,.4,1.6)
def _(r,k): o=leg(leer(.65),luft(.4,[(0,1400),(1,5200)],.7,[(0,0),(.3,1),(1,0)],r,1.),0,.8); [leg(o,glas(midi(f),r)[:int(.5*SR)],.05*i,.22) for i,f in enumerate((1318,1568,2093))]; return o
@K_('uiA',2,.05)
def _(r,k): return an(moden([740,1480*1.36,2900],[1,.35,.15],[.028,.014,.007],.13,r,0),.001)
@K_('uiB',2,.25,1.4)
def _(r,k): return leg(leg(leer(.5),turm(440,.5,r)*np.exp(-T(.5)/.16)[:,None],0,.7),klick(.05,700,3200,.006,r),0,.6)
@K_('kauz',1,1.1,2.4)
def _(r,k):
    o=leer(1.75)
    for q,d,f in((0,.30,392),(.55,.17,372),(.76,.85,380)): t=T(d); p=np.cumsum(f*(1+.03*np.sin(np.pi*t/d))*(1+(.008*np.sin(2*np.pi*13*t) if d>.5 else 0)))/SR; leg(o,pan2((np.sin(2*np.pi*p)+.10*np.sin(4*np.pi*p)+.05*np.sin(6*np.pi*p))*np.sin(np.pi*np.minimum(t/d,1))**.7*((1+.35*np.sin(2*np.pi*13*t)) if d>.5 else 1),.2),q); leg(o,luft(d,[(0,f*2),(1,f*2)],.5,[(0,0),(.4,1),(1,0)],r),q,.10)
    return o
@K_('wolf',1,1.3,3.)
def _(r,k):
    o=leer(2.7)
    for q,g,p,m in((0,1.,-.3,1.),(.55,.55,.5,1.19)): leg(o,pan2(stimme(2.05,[(0,250*m),(.18,430*m),(.62,452*m),(1,270*m)],[(0,'u'),(.3,'o'),(.7,'u'),(1,'u')],[(0,0),(.2,.9),(.65,1),(1,0)],r,.05,.25,0,.008,1.05,.14),p),q,g)
    return tief(o,2600)
@K_('tropf',4,.9,2.4)
def _(r,k): f=r.uniform(700,1250); return leg(leg(leer(.3),blase(f,.022,r),0,1.),blase(f*1.35,.012,r),.055,.35)
@K_('kette',2,.18)
def _(r,k): return None
@K_('knarz',2,.22,1.6)
def _(r,k): d=.75; e=np.interp(T(d)/d,[0,.2,.5,.8,1],[0,1,.55,.9,0]); return pan2(knarre(d,r,r.uniform(48,62),r.uniform(95,125))*e,r.uniform(-.2,.2))
@K_('zisch',1,.15)
def _(r,k): d=1.1; return leg(luft(d,[(0,2400),(.15,5600),(1,3400)],.9,[(0,0),(.05,1),(.35,.45),(1,0)],r,.9),knister(.9,30,r),0,.35)
@K_('raunen',2,.8,2.6)
def _(r,k): return fluestern(1.25,r)
def raben(r,k):
    o=leer(1.05); q=0
    for i in range(3): leg(o,pan2(rabe(r,.24,r.uniform(330,390)),r.uniform(-.7,.7)),q,r.uniform(.5,1)); q+=r.uniform(.28,.38)
    return tief(o,3600)
def bats(r,k):
    o=leer(1.25); [leg(o,luft(.07,[(0,900),(.5,2300),(1,900)],.8,[(0,0),(.4,1),(1,0)],r)*[[r.uniform(.3,1),r.uniform(.3,1)]],i*.055+r.random()*.03,.7) for i in range(20)]
    for i in range(9): t=T(.045); f=r.uniform(5200,7600); leg(o,pan2(np.sin(2*np.pi*np.cumsum(f*(1.15-.4*t/.045))/SR)*np.sin(np.pi*t/.045),r.uniform(-.8,.8)),r.uniform(0,1.1),.10)
    return o
def kette(r,k):
    o=leer(.8); q=0
    for i in range(9): leg(o,stahl(r.uniform(2100,3900),.045,.25,r,.9,.7),q,r.uniform(.3,1)*.5); q+=r.uniform(.03,.10)
    return o
for n,f in(('raben',raben),('bats',bats),('kette',kette)): K[n]=(f,)+K[n][1:]
# ---------------- Lautheit angleichen, alles hintereinander legen
def laut(x): y=hoch(x,140,1)+.5*hoch(x,2000,1); y=np.pad(y,((0,2205),(0,0))); w=2205; c=np.cumsum(np.concatenate([[0],(y**2).mean(1)])); return np.sqrt((c[w:]-c[:-w]).max()/w)
FREI={'gust','kauz','wolf','win','raunen','ghoulT','bats','thunder','knarz','gate','level','herz'}
def ein(x): e=np.sqrt(np.convolve((x**2).mean(1),np.ones(441)/441,'same')); return (e>.5*e.max()).argmax()/SR
def lade(p): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',p,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,'f4').reshape(-1,2).astype('f8')
def alte():
    M=json.load(open(ALT+'ton.json')); x=lade(ALT+'fx.mp3'); o=(abs(x[:int(.35*SR)]).max(1).argmax())/SR-.1; return {n:[x[int((a+o)*SR):int((a+o+d)*SR)] for a,d in L] for n,L in M['fx'].items()}
if __name__=='__main__':
    A=alte(); A['peits']=[x*1.25 for x in A['swing']]; A['knall']=[x*1.1 for x in A['funke']]; assert not set(A)-set(K),set(A)-set(K); M=json.load(open(Z+'ton.json')); P=[np.zeros((int(SR*.4),2))]; P[0][int(SR*.1)]=.95; t=.4; F={}; t0=time.time()
    for n in A:
        fn,m,wet,TT,_=K[n]; F[n]=[]; ziel=np.mean([laut(x) for x in A[n]]); dmax=max(len(x) for x in A[n])/SR; EA=min(ein(x) for x in A[n])
        for k in range(m):
            x=np.asarray(fn(rg('fx',n,k),k)); x=x/abs(x).max(); x=hall(x,wet*np.sqrt((x**2).mean())*3.2 if wet else 0,TT) if wet else x; x=hoch(x,28)
            g=ziel/laut(x); x=x*g; s=abs(x).max(); x=np.tanh(x/.47*.9)/.9*.47 if s>.40 else x
            if n not in FREI:   # Einsatz nicht spaeter als frueher: Anlauf kuerzen
                h=max(0,ein(x)-max(.004,EA-.0165)); x=an(x[int(h*SR):],.005 if h else .0001)
            x=np.concatenate([np.zeros((int(.0165*SR),2)),x]); e=np.maximum.accumulate(abs(x).max(1)[::-1])[::-1]; N=max(2000,int((e>max(.0004,.010*abs(x).max())).sum())); N=min(N,int(max(dmax*1.25,.12)*SR)); x=x[:N].copy(); f=int(min(N*.3,.35*SR)); x[-f:]*=(np.linspace(1,0,f)**1.5)[:,None]
            F[n].append([round(t,4),round(N/SR,3)]); P+=[x,np.zeros((int(SR*.06),2))]; t+=(N+int(SR*.06))/SR
        print(n.ljust(11),f'{m}x{N/SR:.2f}s (alt {dmax:.2f}) laut {laut(x)/ziel:.2f} spitze {abs(x).max():.2f} (alt {max(abs(q).max() for q in A[n]):.2f})',flush=True)
    q=np.concatenate(P); W.write('/tmp/fx.wav',SR,(np.clip(q,-1,1)*32767).astype('i2')); subprocess.run(['ffmpeg','-loglevel','error','-y','-i','/tmp/fx.wav','-c:a','libmp3lame','-b:a','128k',Z+'fx.mp3'],check=True)
    M['fx']=F; M['v']=int(time.time()); json.dump(M,open(Z+'ton.json','w'),separators=(',',':')); print('%.0fs Klang, %.0fs Rechenzeit'%(t,time.time()-t0))
