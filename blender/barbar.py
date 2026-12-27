# Der Barbar: muskuloeser Koerper aus weich verschmolzenen Volumen (Abstandsfeld), dazu Fell, Eisen, silberner Bart und die gesprungene Glocke als Schulterpanzer
import sys,math,numpy as np
sys.argv=[a for a in sys.argv if a!='hero']+['_']; import chars as C; from chars import *
from skimage.measure import marching_cubes; import fast_simplification as FS
C.MATS['haut']=((.36,.205,.135),0,.6); C.MATS['farbe']=((.03,.08,.13),0,.7); C.MATS['maehne']=((.05,.035,.026),0,.8); C.MATS['fell']=((.11,.085,.065),0,.95)
def ell(b,c,r): c=np.array(c,float); r=np.array(r,float); return b,lambda p:(lambda k0,k1:k0*(k0-1)/np.maximum(k1,1e-6))(np.linalg.norm((p-c)/r,axis=-1),np.linalg.norm((p-c)/r**2,axis=-1))
def keg(b,a,e,r0,r1):
    a=np.array(a,float); e=np.array(e,float); d=e-a; L=d@d
    def f(p): t=np.clip(((p-a)@d)/L,0,1); return np.linalg.norm(p-a-t[...,None]*d,axis=-1)-(r0+(r1-r0)*t)
    return b,f
def form(g,Pr,mi,ma,res,ziel,k=.016,minus=(),farbe=None,mat='haut'):   # Volumen verschmelzen, Oberflaeche ziehen, Knochengewichte aus der Naehe der Muskeln
    ax=[np.arange(mi[i],ma[i]+res,res) for i in range(3)]; X=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype('f4')
    def feld(p):
        s=0
        for _,f in Pr: s=s+np.exp(-np.clip(f(p),-.25,.6)/k)
        d=-k*np.log(s)
        for f,q in minus: h=np.clip(.5-.5*(d+f(p))/q,0,1); d=d*(1-h)-f(p)*h+q*h*(1-h)
        return d
    V,F,_,_=marching_cubes(feld(X),0,spacing=(res,)*3); V=V+np.array(mi); F=F.astype(int)
    if len(F)>ziel: V,F=FS.simplify(V.astype('f4'),F,target_count=ziel,agg=4); V=np.array(V,float)
    D=np.stack([f(V) for _,f in Pr],1); W=np.exp(-(D-D.min(1,keepdims=True))/.018); ws=[]
    for i in range(len(V)):
        w={}; [w.__setitem__(Pr[j][0],w.get(Pr[j][0],0)+W[i,j]) for j in range(len(Pr)) if W[i,j]>.03]; t=sum(sorted(w.values())[-4:]); w=dict(sorted(w.items(),key=lambda q:-q[1])[:4]); ws.append({a:float(b/t) for a,b in w.items()})
    e=.002; n=np.stack([feld(V+np.eye(3)[i]*e)-feld(V-np.eye(3)[i]*e) for i in range(3)],1); a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]
    if (np.cross(b-a,c-a)*n[F[:,0]]).sum()<0: F=F[:,::-1]
    xc=(mi[0]+ma[0])/2; uv=[(abs(math.atan2(p[0]-xc,p[2]+.02))*.32,p[1]*1.5) for p in V]; mid=(a+b+c)/3; M=np.array([bool(farbe and farbe(q)) for q in mid]); lk={tuple(np.round(v,6)):w for v,w in zip(V,ws)}; fw=lambda p:lk[tuple(np.round(np.array(p,float),6))]
    for m,sel in((mat,~M),('farbe',M)):
        if sel.any(): g.add([tuple(v) for v in V],[tuple(int(x) for x in q) for q in F[sel]],m,uv,fw)
def strich(g,Pr,weg,r,w,richt):   # Farbstrich: von aussen auf die Haut gelotet
    f=lambda p:min(float(q(np.array(p)[None])[0]) for _,q in Pr); L=[]
    for o in weg:
        d=np.array(richt(o),float); d/=np.linalg.norm(d); q=np.array(o,float)+d*.22
        for _ in range(60):
            e=f(q)
            if e<.0015: break
            q=q-d*max(e*.7,.0012)
        L.append(tuple(q-d*.001))
    n=len(L); tube(g,L,[r*(.25+1.*math.sin(math.pi*(i+.6)/(n+.2))**.6) for i in range(n)],'farbe',w,5)
def fell(g,P,w,n,l,r,seed,mat='fell',zug=(0,-.6,0)):   # Zotteln: P liefert Ort und Richtung
    R=np.random.default_rng(seed)
    for _ in range(n):
        o,d=P(R); o=np.array(o); d=np.array(d,float); d/=np.linalg.norm(d); L=l*R.uniform(.7,1.3); m=o+d*L*.5+np.array(zug)*L*.12; e=o+d*L*.8+np.array(zug)*L*.62; tube(g,[o-d*.012,m,e],[r*R.uniform(.8,1.2),r*.8,.001],mat,w,4,False)
def barbar():
    J,h=rig(sh=.245); g=Geo(); o=J['weapon'][1]
    for n in('wA','wB','wC','wD'): J[n]=('weapon',o)
    J['weaponL']=('handL',(-o[0],o[1],o[2])); totenglocke(g,J); sichel(g,o,'wC'); sichel(g,(-o[0],o[1],o[2]),'weaponL'); griff(g,o,'wD'); glaive(g,J)
    # Rumpf
    P=[ell('chest',(0,h+.35,-.004),(.168,.165,.112)),ell('spine',(0,h+.15,0),(.128,.150,.090)),ell('hips',(0,h-.0,-.004),(.148,.115,.108)),keg('neck',(0,h+.47,-.018),(0,h+.66,.0),.074,.062)]
    for s in(1,-1):
        P+=[ell('chest',(s*.084,h+.388,.078),(.092,.062,.056)),keg('chest',(s*.045,h+.585,-.022),(s*.185,h+.500,-.022),.036,.052),ell('chest',(s*.140,h+.285,-.040),(.056,.135,.062)),ell('chest',(s*.085,h+.405,-.082),(.074,.080,.040)),ell('spine',(s*.104,h+.125,.026),(.038,.085,.050)),keg('spine',(s*.032,h+.05,-.088),(s*.034,h+.30,-.098),.028,.030),keg('chest',(s*.135,h+.47,.012),(s*.215,h+.480,0),.060,.062)]
        for y,z in((.248,.092),(.186,.090),(.124,.086)): P.append(ell('spine',(s*.036,h+y,z+.006),(.034,.0275,.024)))
    kerbe=[(keg('',(0,h+.02,-.130),(0,h+.46,-.140),.013,.016)[1],.02),(keg('',(0,h+.09,.122),(0,h+.45,.142),.008,.010)[1],.016)]
    krall=lambda p:p[2]>.03 and h+.27<p[1]<h+.47 and p[0]<.03 and any(abs((p[1]-h-.37)-1.25*(p[0]+.075)-q)<.010 for q in(-.055,-.012,.031))
    form(g,P,(-.27,h-.12,-.17),(.27,h+.60,.17),.0080,6200,.0085,kerbe)
    for q in(-.055,-.010,.035): strich(g,P,[(-.150+.022*i+q*.35,h+.455-.026*i+q*.9,0) for i in range(8)],.0085,torsoW(h),lambda o:(0,0,1))
    strich(g,P,[(0,h+.30-.03*i,0) for i in range(6)],.006,torsoW(h),lambda o:(0,0,1))
    # Kopf
    K=[ell('head',(0,h+.785,-.014),(.080,.092,.102)),ell('head',(0,h+.700,.022),(.062,.062,.070)),ell('head',(0,h+.655,.050),(.040,.028,.036)),keg('head',(-.040,h+.775,.076),(.040,h+.775,.076),.0145,.0145),keg('head',(0,h+.768,.090),(0,h+.716,.116),.0095,.0155),keg('neck',(0,h+.52,-.014),(0,h+.67,.0),.070,.062),keg('head',(-.020,h+.680,.086),(.020,h+.680,.086),.0085,.0085)]
    for s in(1,-1): K+=[ell('head',(s*.048,h+.722,.062),(.024,.019,.024)),ell('head',(s*.082,h+.735,-.006),(.010,.029,.018)),ell('head',(s*.013,h+.714,.105),(.010,.008,.010)),keg('neck',(s*.022,h+.525,.050),(s*.056,h+.67,-.012),.017,.020)]
    aug=[(ell('',(s*.0315,h+.747,.104),(.019,.012,.016))[1],.010) for s in(1,-1)]
    form(g,K,(-.11,h+.545,-.14),(.11,h+.895,.145),.0052,3400,.0065,aug,lambda p:p[2]>.035 and (h+.732<p[1]<h+.763 and abs(p[0])<.085 or (.036<abs(p[0])<.050 and h+.690<p[1]<h+.735)))
    for s in(1,-1): ball(g,(s*.0315,h+.746,.0835),(.0135,.0085,.0095),'bone','head',9,6); ball(g,(s*.0305,h+.746,.0915),(.0050,.0056,.0028),'glow','head',7,5)
    # Arme und Beine
    for s,S in((1,'L'),(-1,'R')):
        x,y,_=J['arm'+S][1]; ye=J['fore'+S][1][1]; yh=J['hand'+S][1][1]; A,B='arm'+S,'fore'+S
        Q=[ell(A,(x+s*.010,y+.002,0),(.074,.088,.080)),keg(A,(x-s*.055,y+.005,0),(x,y-.02,0),.060,.055),keg(A,(x,y,0),(x,ye+.02,0),.050,.040),ell(A,(x-s*.004,y-.150,.026),(.046,.082,.044)),ell(A,(x+s*.004,y-.135,-.028),(.046,.095,.042)),ell(B,(x,ye,-.004),(.043,.040,.046)),keg(B,(x,ye,0),(x,yh+.01,0),.044,.030),ell(B,(x+s*.014,ye-.070,.012),(.041,.085,.042)),ell(B,(x-s*.012,ye-.080,-.010),(.036,.080,.036))]
        ring=(lambda p:any(abs(p[1]-(y-q)-.018*math.sin(6*math.atan2(p[2],p[0]-x)))<.0085 for q in(.175,.205))) if S=='R' else None
        form(g,Q,(x-.145,yh-.01,-.12),(x+.145,y+.12,.12),.0072,3300,.0075)
        if S=='R': [strich(g,Q,[(x+.001*math.sin(t),y-v-.016*math.sin(3*t),.001*math.cos(t)) for t in np.linspace(0,2*math.pi,25)],.0065,A,lambda o:(o[0]-x,0,o[2])) for v in(.165,.200)]; hand(g,J,S,'haut',1.14)
        X=J['thigh'+S][1][0]; yk=J['shin'+S][1][1]; A,B='thigh'+S,'shin'+S
        Q=[keg(A,(X*.86,h-.05,0),(X,yk+.03,0),.080,.060),ell(A,(X+s*.018,h-.27,.030),(.048,.130,.052)),ell(A,(X-s*.028,yk+.095,.026),(.034,.060,.036)),ell(A,(X,h-.22,-.034),(.060,.160,.052)),ell(B,(X,yk,.014),(.050,.046,.052)),keg(B,(X,yk,0),(X,.12,0),.054,.036),ell(B,(X+s*.010,yk-.130,-.030),(.050,.105,.046))]
        form(g,Q,(X-.14,.08,-.13),(X+.14,h+.08,.13),.0088,2200,.012)
        # Fellstiefel mit Schnuerung
        loft(g,[(yk-.10,X,-.012,.066,.074),(yk-.22,X,-.010,.060,.066),(.15,X,0,.050,.055),(.06,X,0,.054,.060)],'leather',B,n=14); loft(g,[(-.09,X,.045,.034,.045),(-.03,X,.055,.050,.062),(.07,X,.04,.053,.044),(.16,X,.028,.046,.030),(.215,X,.022,.016,.014)],'leather','foot'+S,axis='z',n=12)
        fell(g,lambda R,X=X,yk=yk:(lambda t,q:((X+.062*math.sin(t),yk-.085-.05*q,-.012+.072*math.cos(t)),(math.sin(t),-.35,math.cos(t))))(R.uniform(0,6.28),R.random()),B,46,.085,.011,7+s)
        for q in(1,-1): tube(g,[(X+.064*math.sin(q*t*1.0)*1.02,yk-.15-.032*t,-.006+.071*math.cos(q*t)) for t in np.linspace(0,6.6,16)],.0065,'dark',B,5)
        # Armschienen
        if S=='R': loft(g,[(ye-.075,x,0,.058,.060),(ye-.15,x,0,.052,.054),(yh+.035,x,0,.040,.042)],'steel','fore'+S,n=16,cap=False); [loft(g,[(v-.007,x,0,r,r+.002),(v+.007,x,0,r,r+.002)],'gold','fore'+S,n=16,sub=1,cap=False) for v,r in((ye-.075,.0615),(yh+.04,.0445))]
        else:
            for k in range(6): v=ye-.075-.029*k; r=.056-.0032*k; tube(g,[(x+r*math.sin(t),v+.010*math.sin(t+k),r*1.03*math.cos(t)) for t in np.linspace(0,2*math.pi,13)],.0125,'cloth2' if k%2 else 'leather','fore'+S,5,False)
        for v,r in((y-.095,.066),): loft(g,[(v-.009,x+s*.002,0,r-.004,r),(v+.009,x+s*.002,0,r,r+.004)],'gold','arm'+S,n=18,sub=1,cap=False) if S=='R' else None
    T=torsoW(h)
    # Guertel mit Glockenschliesse, Lederschurz aus Streifen, Lendentuch
    loft(g,[(h+.095,0,0,.150,.112),(h+.075,0,0,.160,.122),(h-.005,0,0,.166,.128),(h-.025,0,0,.158,.120)],'leather','hips',n=30,sub=1); 
    for v in(h+.078,h-.008): tube(g,[(.162*math.sin(t),v,.1245*math.cos(t)) for t in np.linspace(0,2*math.pi,31)],.006,'gold','hips',5,False)
    loft(g,[(h+.085,0,.128,.010,.008),(h+.066,0,.132,.026,.016),(h+.02,0,.134,.034,.020),(h-.012,0,.136,.050,.026),(h-.020,0,.136,.048,.024)],'gold','hips',n=16); ball(g,(0,h-.030,.140),.014,'steel','hips',9,6)
    for lay,(l,r,m) in enumerate(((.40,0,'fell'),(.31,.010,'leather'))):
        n=15
        for k in range(n):
            a=360/n*(k+.5*lay); t=math.radians(a)
            if abs((a+180)%360-180)<20: continue
            loft(g,[(h+.010,0,0,.164+r,.128+r),(h-l*.28,0,-.002,.205+r,.166+r),(h-l*.6,0,-.004,.222+r,.190+r),(h-l*(1+.05*(k%3)),0,-.010,.240+r,.222+r)],m,skirtW(h),n=3,sub=2,arc=(a-13.5,a+13.5),hem=.03,seed=k)
            if lay: tube(g,[((.243+r)*math.sin(t),h-l*.90,-.009+(.224+r)*math.cos(t)),((.247+r)*math.sin(t),h-l*.97,-.009+(.228+r)*math.cos(t))],.011,'gold',skirtW(h),6)
    loft(g,[(h+.0,0,.133,.066,.010),(h-.2,0,.172,.080,.012),(h-.47,0,.205,.072,.010)],'red',skirtW(h),n=12,hem=.06); loft(g,[(h+.0,0,-.130,.075,.010),(h-.2,0,-.180,.092,.012),(h-.45,0,-.215,.085,.010)],'red',skirtW(h),n=12,hem=.06)
    # Kette mit Schellen quer ueber die nackte Brust
    B=[(.172,h+.50,.030),(.120,h+.445,.128),(.020,h+.335,.150),(-.075,h+.215,.128),(-.138,h+.11,.062),(-.150,h+.06,.0)]; Q=cr([(i,*p) for i,p in enumerate(B)],7)[:,1:] if True else B
    for i in range(0,len(Q)-1):
        a,b=np.array(Q[i]),np.array(Q[i+1]); m=(a+b)/2; tube(g,[a+(0,0,.004),b+(0,0,.004)],.0075 if i%2 else .0055,'steel',T,5)
        if i%7==3: ball(g,m+(0,-.022,.010),(.015,.018,.015),'gold',T,9,6)
    # Gesprungene Glocke als Schulterpanzer links
    x,y,_=J['armL'][1]; R=[(y+.120,.006),(y+.116,.040),(y+.095,.072),(y+.055,.090),(y+.0,.100),(y-.045,.118),(y-.066,.138),(y-.074,.136)]
    loft(g,[(a,x+.022,0,r,r*1.06) for a,r in R],'gold','armL',n=26,sub=2,arc=(18,342)); loft(g,[(a-.006,x+.022,0,r*.94,r) for a,r in R[1:]],'dark','armL',n=22,sub=1,arc=(18,342),flip=True)
    for a,r in((y+.048,.0935),(y-.030,.1125),(y-.050,.126)): tube(g,[(x+.022+r*math.sin(t),a,r*1.06*math.cos(t)) for t in np.linspace(.33,5.95,25)],.0055,'dark' if a>y else 'gold','armL',5)
    tube(g,[(x+.022+.014*math.sin(t),y+.135+.018*math.cos(t),0) for t in np.linspace(0,2*math.pi,11)],.006,'gold','armL',5,False)
    # Wolfsfell um Nacken und Schultern, daran haengt der Umhang
    def nacken(R): t=math.radians(R.uniform(72,288)); q=R.random(); r=.105+.115*q; return (r*1.02*math.sin(t),h+.585-.150*q-.02*abs(math.sin(t)),-.030+r*.80*math.cos(t)),(math.sin(t),.30-.5*q,math.cos(t)*.9)
    loft(g,[(h+.590,0,-.020,.090,.085),(h+.565,0,-.024,.150,.118),(h+.515,0,-.026,.212,.150),(h+.445,0,-.034,.238,.166),(h+.385,0,-.040,.240,.168)],'fell','chest',n=30,arc=(70,290),cap=False,hem=.03); fell(g,nacken,'chest',230,.085,.0135,3)
    fell(g,lambda R:(lambda t,q:((-.245-.02+(.05+.045*q)*math.sin(t),h+.56-.075*q,(.05+.05*q)*math.cos(t)),(math.sin(t)-.3,.1-.5*q,math.cos(t))))(R.uniform(0,6.28),R.random()),'armR',60,.080,.0125,5)
    for s in(1,-1): ball(g,(s*.150,h+.505,.062),(.026,.026,.014),'steel','chest',12,6)
    tube(g,[(-.150,h+.505,.070),(-.06,h+.478,.108),(.06,h+.478,.108),(.150,h+.505,.070)],.007,'dark','chest',5)
    # Dunkle Maehne, zur Seite und nach hinten geworfen, kurzer Vollbart, eine graue Straehne, zwei schmale Kriegerzoepfe
    R_=np.random.default_rng(11); kopf=lambda p:{'head':1.} if p[1]>h+.60 else {'head':.5,'chest':.5}
    loft(g,[(h+.893,0,-.020,.018,.020),(h+.880,0,-.020,.060,.072),(h+.835,0,-.024,.086,.103),(h+.765,0,-.040,.086,.094),(h+.68,0,-.058,.072,.078),(h+.60,0,-.072,.058,.056)],'maehne','head',n=26,arc=(50,310),fold=(9,.05,.3))
    ball(g,(0,h+.838,-.026),(.086,.088,.104),'maehne','head',18,8,lo=5)
    for k in range(52):
        t=math.radians(R_.uniform(60,300)); l=R_.uniform(.20,.36); s_,c_=math.sin(t),math.cos(t); b=R_.uniform(-.25,.25); q=t+b; m='hair' if k in(7,8) else 'maehne'; tube(g,[(.026*s_,h+.920,-.018+.030*c_),(.090*s_,h+.846,-.024+.108*c_),(.104*math.sin(q),h+.735,-.040+.112*math.cos(q)),(.122*math.sin(q),h+.80-l*.75,-.070+.112*math.cos(q)),(.112*math.sin(q+b),h+.80-l,-.078+.120*math.cos(q+b))],[.008,R_.uniform(.012,.020),R_.uniform(.013,.021),R_.uniform(.009,.014),.001],m,kopf,5,False)
    for k in range(15):   # Stirnhaar: vom Ansatz nach hinten und zur Seite
        a=(k-7)/7; e=R_.uniform(-.006,.006); tube(g,[(.056*a,h+.834+e-.014*a*a,.077-.030*a*a),(.060*a+.004,h+.872+e,.064-.028*a*a),(.068*a+.008,h+.915-.030*a*a,.008),(.078*a+.006,h+.900-.034*a*a,-.070)],[.0035,.0125,.015,.010],'maehne','head',5,False)
    for s in(1,-1):
        Z=[(s*.082,h+.80,.030),(s*.094,h+.71,.036),(s*.104,h+.61,.066),(s*.108,h+.53,.100)]
        for q in(0,1): tube(g,[(x+.0055*math.cos(i*2.2+q*3.14),y_,z+.0055*math.sin(i*2.2+q*3.14)) for i,(x,y_,z) in enumerate([tuple(a[d]+(b[d]-a[d])*f for d in range(3)) for a,b in zip(Z,Z[1:]) for f in(0,.33,.66)]+[Z[-1]])],.0078,'maehne',lambda p:{'head':1.} if p[1]>h+.62 else {'chest':1.},5)
        tube(g,[np.array(Z[2])+(0,.009,0),np.array(Z[2])-(0,.009,0)],.0135,'gold','chest',8); ball(g,np.array(Z[-1])-(0,.012,0),(.0125,.015,.0125),'gold','chest',9,6)
        tube(g,[(s*.007,h+.772,.099),(s*.030,h+.781,.096),(s*.060,h+.768,.071)],[.005,.0085,.003],'maehne','head',5); tube(g,[(s*.003,h+.700,.113),(s*.026,h+.693,.106),(s*.045,h+.668,.092)],[.006,.0095,.003],'maehne','head',6)
    for k in range(46):
        a=R_.uniform(-1.05,1.05); v=R_.random(); x0=.066*a; z0=.094-.054*a*a-.010*v; y0=h+.676+.055*a*a-.032*v; l=(.075-.028*abs(a))*R_.uniform(.75,1.15); tube(g,[(x0,y0,z0-.014),(x0*1.08,y0-.018,z0+.010),(x0*.92,y0-l*.7,z0+.013),(x0*.72,y0-l,z0+.006)],[.010,R_.uniform(.010,.014),.009,.001],'maehne','head',5,False)
    loft(g,[(h+.712,0,.026,.069,.062),(h+.672,0,.040,.066,.062),(h+.630,0,.052,.050,.050),(h+.598,0,.062,.026,.030)],'maehne','head',n=18,arc=(-96,96),fold=(7,.05,.4))
    return J,g
if __name__=='__main__': export('barbar',*barbar(),hero_clips())
