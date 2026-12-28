# Der Barbar: muskuloeser Koerper aus weich verschmolzenen Volumen (Abstandsfeld), dazu Fell, Eisen, silberner Bart und die gesprungene Glocke als Schulterpanzer
import sys,math,numpy as np
sys.argv=[a for a in sys.argv if a!='hero']+['_']; import chars as C; from chars import *
from skimage.measure import marching_cubes; import fast_simplification as FS
C.MATS['haut']=((.36,.205,.135),0,.6); C.MATS['farbe']=((.03,.08,.13),0,.7); C.MATS['maehne']=((.05,.035,.026),0,.8); C.MATS['blue2']=((.10,.20,.27),0,.4); C.MATS['maehne2']=((.13,.075,.042),0,.8); C.MATS['fell']=((.11,.085,.065),0,.95)
def ell(b,c,r): c=np.array(c,float); r=np.array(r,float); return b,lambda p:(lambda k0,k1:k0*(k0-1)/np.maximum(k1,1e-6))(np.linalg.norm((p-c)/r,axis=-1),np.linalg.norm((p-c)/r**2,axis=-1))
def keg(b,a,e,r0,r1):
    a=np.array(a,float); e=np.array(e,float); d=e-a; L=d@d
    def f(p): t=np.clip(((p-a)@d)/L,0,1); return np.linalg.norm(p-a-t[...,None]*d,axis=-1)-(r0+(r1-r0)*t)
    return b,f
def form(g,Pr,mi,ma,res,ziel,k=.016,minus=(),farbe=None,mat='haut',fm='farbe',us=1.):   # Volumen verschmelzen, Oberflaeche ziehen, Knochengewichte aus der Naehe der Muskeln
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
    xc=(mi[0]+ma[0])/2; rr=(ma[0]-mi[0])*.32; uv=[(abs(math.atan2(p[0]-xc,p[2]+.02))*rr*.55*us,p[1]*.55*us) for p in V]   # gleiches Mass in beide Richtungen, sonst sieht Haut nach Holz aus
    mid=(a+b+c)/3; M=np.array([bool(farbe and farbe(q)) for q in mid]); lk={tuple(np.round(v,6)):w for v,w in zip(V,ws)}; fw=lambda p:lk[tuple(np.round(np.array(p,float),6))]
    for m,sel in((mat,~M),(fm,M)):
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
        o,d=P(R); o=np.array(o); d=np.array(d,float); d/=np.linalg.norm(d); L=l*R.uniform(.7,1.3); mt='maehne2' if mat=='fell' and R.random()<.34 else mat; m=o+d*L*.5+np.array(zug)*L*.12; e=o+d*L*.8+np.array(zug)*L*.62; tube(g,[o-d*.012,m,e],[r*R.uniform(.8,1.2),r*.8,.001],mt,w,4,False)
def locke(g,P,br,di,mat,w,mitte,n=6,sub=3):   # flache, spitz zulaufende Haarstraehne, liegt mit der breiten Seite am Kopf; mitte: Kopfachse (x,z)
    P=np.array(P,float); Q=cr(P,sub); L=len(Q); V=[];U=[];F=[];d=0
    for i in range(L):
        f=i/(L-1); t=Q[min(i+1,L-1)]-Q[max(i-1,0)]; t/=np.linalg.norm(t)+1e-9; a=np.array((Q[i][0]-mitte[0],.25*max(0,Q[i][1]-mitte[2]),Q[i][2]-mitte[1])); a=a-t*(a@t); a/=np.linalg.norm(a)+1e-9; s=np.cross(t,a)
        k=min(1,.45+f*2.2)*(1-f**2.6)+.02; d+=np.linalg.norm(Q[i]-Q[i-1]) if i else 0
        for j in range(n): b=2*math.pi*j/n; V.append(Q[i]+a*math.cos(b)*di*k+s*math.sin(b)*br*k); U.append((j/n*.05,d))
    for i in range(L-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    F.append(tuple(range(n))[::-1]); F.append(tuple((L-1)*n+j for j in range(n))); g.add(V,F,mat,U,w)
def barbar():
    J,h=rig(sh=.245); g=Geo(); o=J['weapon'][1]
    for n in('wA','wB','wC','wD'): J[n]=('weapon',o)
    J['weaponL']=('handL',(-o[0],o[1],o[2])); totenglocke(g,J); sichel(g,o,'wC'); sichel(g,(-o[0],o[1],o[2]),'weaponL'); griff(g,o,'wD'); glaive(g,J)
    # Rumpf
    P=[ell('chest',(0,h+.35,-.004),(.168,.165,.112)),ell('spine',(0,h+.15,0),(.128,.150,.090)),ell('hips',(0,h-.0,-.004),(.148,.115,.108)),keg('neck',(0,h+.47,-.018),(0,h+.66,.0),.084,.070)]
    for s in(1,-1):
        P+=[ell('chest',(s*.084,h+.388,.078),(.098,.069,.064)),keg('chest',(s*.045,h+.585,-.022),(s*.190,h+.508,-.022),.044,.060),ell('chest',(s*.150,h+.290,-.040),(.062,.140,.066)),ell('chest',(s*.085,h+.405,-.082),(.074,.080,.040)),ell('spine',(s*.104,h+.125,.026),(.038,.085,.050)),keg('spine',(s*.032,h+.05,-.088),(s*.034,h+.30,-.098),.028,.030),keg('chest',(s*.135,h+.47,.012),(s*.215,h+.480,0),.060,.062)]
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
    form(g,K,(-.11,h+.545,-.14),(.11,h+.895,.145),.0050,4200,.0058,aug)
    for s in(1,-1):
        ball(g,(s*.0310,h+.7465,.0810),(.0130,.0080,.0095),'rag','head',10,7); ball(g,(s*.0305,h+.7465,.0878),(.0066,.0070,.0040),'blue2','head',9,6); ball(g,(s*.0305,h+.7465,.0908),(.0032,.0038,.0022),'black','head',7,5)
        tube(g,[(s*.0130,h+.7500,.0885),(s*.022,h+.7560,.0915),(s*.035,h+.7565,.0880),(s*.0470,h+.7495,.0755)],[.0030,.0052,.0052,.0026],'haut','head',7); tube(g,[(s*.0125,h+.7478,.0905),(s*.022,h+.7528,.0940),(s*.035,h+.7530,.0900),(s*.0475,h+.7470,.0770)],[.0012,.0022,.0022,.0010],'black','head',5)
    # Zwei Streifen Kriegsbemalung quer ueber die linke Gesichtshaelfte
    for x0,y0,y1,r in((.024,.800,.700,.0062),(.043,.792,.704,.0048)): strich(g,K,[(x0+.012*f,h+y0+(y1-y0)*f,0) for f in np.linspace(0,1,9)],r,'head',lambda o:(o[0]*4,0,1))
    # Arme und Beine
    for s,S in((1,'L'),(-1,'R')):
        x,y,_=J['arm'+S][1]; ye=J['fore'+S][1][1]; yh=J['hand'+S][1][1]; A,B='arm'+S,'fore'+S
        Q=[ell(A,(x+s*.014,y+.002,0),(.082,.094,.088)),keg(A,(x-s*.055,y+.005,0),(x,y-.02,0),.060,.055),keg(A,(x,y,0),(x,ye+.02,0),.050,.040),ell(A,(x-s*.004,y-.148,.030),(.053,.085,.053)),ell(A,(x+s*.004,y-.135,-.030),(.052,.098,.050)),ell(B,(x,ye,-.004),(.043,.040,.046)),keg(B,(x,ye,0),(x,yh+.01,0),.044,.030),ell(B,(x+s*.016,ye-.070,.012),(.047,.088,.047)),ell(B,(x-s*.012,ye-.080,-.010),(.036,.080,.036))]
        ring=(lambda p:any(abs(p[1]-(y-q)-.018*math.sin(6*math.atan2(p[2],p[0]-x)))<.0085 for q in(.175,.205))) if S=='R' else None
        form(g,Q,(x-.155,yh-.01,-.13),(x+.155,y+.12,.13),.0072,3300,.0075)
        if S=='R': [strich(g,Q,[(x+.001*math.sin(t),y-v-.016*math.sin(3*t),.001*math.cos(t)) for t in np.linspace(0,2*math.pi,25)],.0065,A,lambda o:(o[0]-x,0,o[2])) for v in(.165,.200)]
        hand(g,J,S,'haut',1.14)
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
            for k in range(6): v=ye-.075-.029*k; r=.056-.0032*k; tube(g,[(x+r*math.sin(t),v+.010*math.sin(t+k),r*1.03*math.cos(t)) for t in np.linspace(0,2*math.pi,13)],.0125,'red' if k%2 else 'leather','fore'+S,5,False)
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
            hi=abs((a+180)%360-180)>105; e=.86 if hi else 1.
            loft(g,[(h+.010,0,0,.164+r,.128+r),(h-l*.28,0,-.002,(.205+r)*e,(.166+r)*e),(h-l*.6,0,-.004,(.222+r)*e,(.190+r)*e),(h-l*(1+.05*(k%3)),0,-.010,(.240+r)*e,(.222+r)*e)],m,skirtW(h),n=3,sub=2,arc=(a-13.5,a+13.5),hem=.03,seed=k)
            if lay and not hi: tube(g,[((.243+r)*math.sin(t),h-l*.90,-.009+(.224+r)*math.cos(t)),((.247+r)*math.sin(t),h-l*.97,-.009+(.228+r)*math.cos(t))],.011,'gold',skirtW(h),6)
    loft(g,[(h+.0,0,.133,.066,.010),(h-.2,0,.172,.080,.012),(h-.47,0,.205,.072,.010)],'red',skirtW(h),n=12,hem=.06); loft(g,[(h+.0,0,-.130,.075,.010),(h-.2,0,-.158,.092,.012),(h-.45,0,-.186,.085,.010)],'red',skirtW(h),n=12,hem=.06)
    # Fellharnisch: fellbesetzte Riemen von beiden Schultern zum Eisenring, von dort um die Rippen
    M=(0,h+.285,.150)
    def riemen(Pk,n,seed,b=.021):
        Q=cr([(i,*p) for i,p in enumerate(Pk)],8)[:,1:]; Q=np.array(Q)
        for d in(-1,0,1):
            q=[]
            for i in range(len(Q)):
                t=Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]; a=np.array((Q[i][0],0,Q[i][2]+.02)); a/=np.linalg.norm(a)+1e-6; c=np.cross(t,a); c/=np.linalg.norm(c)+1e-6; q.append(Q[i]+c*d*b*.62+a*(.004 if d==0 else 0))
            tube(g,q,.0145 if d==0 else .0125,'leather',T,6)
        def ort(R):
            i=R.integers(1,len(Q)-1); t=Q[i+1]-Q[i-1]; a=np.array((Q[i][0],0,Q[i][2]+.02)); a/=np.linalg.norm(a)+1e-6; c=np.cross(t,a); c/=np.linalg.norm(c)+1e-6; v=R.choice((-1,1)); return Q[i]+c*v*b*1.05+a*.002,c*v*1.+a*.42+np.array((0,-.35,0))
        fell(g,ort,T,n,.060,.0105,seed)
        for i in range(3,len(Q)-2,5): a=np.array((Q[i][0],0,Q[i][2]+.02)); a/=np.linalg.norm(a)+1e-6; ball(g,Q[i]+a*.017,.0085,'gold',T,8,5)
    for s in(1,-1):
        riemen([(s*.165,h+.525,-.03),(s*.150,h+.530,.045),(s*.118,h+.455,.142),(s*.060,h+.365,.166),(s*.022,h+.300,.156)],62,31+s)
        riemen([(s*.022,h+.272,.152),(s*.075,h+.225,.140),(s*.142,h+.180,.080),(s*.158,h+.165,.0),(s*.120,h+.165,-.090)],46,41+s,.017)
    tube(g,[(.036*math.sin(t),h+.285+.036*math.cos(t),.163) for t in np.linspace(0,2*math.pi,17)],.0085,'steel',T,7,False); loft(g,[(h+.262,0,.168,.008,.008),(h+.250,0,.170,.018,.015),(h+.222,0,.170,.021,.018),(h+.204,0,.170,.030,.024)],'gold',T,n=12); ball(g,(0,h+.198,.170),.009,'steel',T,8,5)
    fell(g,lambda R:(lambda t:((.162*math.sin(t),h+.090,.122*math.cos(t)),(math.sin(t),.25,math.cos(t))))(R.uniform(0,6.28)),'hips',70,.050,.010,51)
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
    loft(g,[(h+.884,0,-.020,.020,.024),(h+.872,0,-.020,.058,.070),(h+.83,0,-.024,.083,.100),(h+.765,0,-.034,.084,.094),(h+.70,0,-.046,.072,.080),(h+.63,0,-.056,.056,.052)],'maehne','head',n=22,arc=(62,298))
    ball(g,(0,h+.832,-.024),(.084,.080,.102),'maehne','head',18,7,lo=5)
    Mk=(0,-.03,h+.80)
    # Seiten und Nacken: drei Lagen, unten lang, oben kuerzer, jede Straehne schwingt und die Spitzen stehen aus
    for lage,(n,yo,lo_,hi_,ab) in enumerate(((17,.800,.30,.37,.000),(16,.845,.24,.33,.010),(14,.885,.19,.27,.019))):
        for k in range(n):
            t=math.radians(66+228*(k+.5*(lage%2))/(n-1+.5*(lage%2))+R_.uniform(-4,4)); l=R_.uniform(lo_,hi_)*(1-.16*abs(math.cos(t/2))); s_,c_=math.sin(t),math.cos(t); sw=R_.uniform(.10,.22)*R_.choice((-1,1)); zu=(math.pi-t)*.20
            ro=.090*math.sqrt(max(.05,1-((yo-.790)/.118)**2))+.006+ab*.4; q=lambda f,r,o=0:(r*math.sin(t+zu*f+sw*math.sin(f*5.2)+o),h+yo-l*f,-.028-.030*f+r*1.10*math.cos(t+zu*f+sw*math.sin(f*5.2)+o))
            locke(g,[(ro*.55*s_,h+yo+.020,-.026+ro*.66*c_),q(.0,ro),q(.25,.096+ab),q(.52,.094+ab),q(.78,.104+ab),q(1.,.126+ab)],R_.uniform(.017,.024),R_.uniform(.007,.010),'maehne2' if R_.random()<.26 else 'maehne',kopf,Mk)
    # Stirnhaar: vom Ansatz hochgeworfen, nach hinten und zu den Seiten
    for lage in(0,1):
        for k in range(13-2*lage):
            a=(k-(6-lage))/(6-lage); e=R_.uniform(-.004,.006); hb=.016*lage; x0=.060*a*(1-.15*lage)
            locke(g,[(x0,h+.826+.010*lage-.006*a*a,.082-.030*a*a-.012*lage),(x0*1.10+.004,h+.868+e+hb-.012*a*a,.076-.032*a*a),(x0*1.30+.006,h+.905+e+hb-.030*a*a,.020-.012*a*a),(x0*1.45+.006,h+.893+hb-.036*a*a,-.055),(x0*1.62+.005,h+.835+hb-.034*a*a,-.112+.034*a*a),(x0*1.8,h+.775,-.142+.050*a*a)],.0145,.0085,'maehne2' if (k+lage)%4==1 else 'maehne','head',Mk)
    for s in(1,-1):
        Z=[(s*.082,h+.80,.030),(s*.094,h+.71,.036),(s*.104,h+.61,.066),(s*.108,h+.53,.100)]
        for q in(0,1): tube(g,[(x+.0055*math.cos(i*2.2+q*3.14),y_,z+.0055*math.sin(i*2.2+q*3.14)) for i,(x,y_,z) in enumerate([tuple(a[d]+(b[d]-a[d])*f for d in range(3)) for a,b in zip(Z,Z[1:]) for f in(0,.33,.66)]+[Z[-1]])],.0078,'maehne',lambda p:{'head':1.} if p[1]>h+.62 else {'chest':1.},5)
        tube(g,[np.array(Z[2])+(0,.009,0),np.array(Z[2])-(0,.009,0)],.0135,'gold','chest',8); ball(g,np.array(Z[-1])-(0,.012,0),(.0125,.015,.0125),'gold','chest',9,6)
        tube(g,[(s*.007,h+.772,.099),(s*.030,h+.781,.096),(s*.060,h+.768,.071)],[.005,.0085,.003],'maehne','head',5); tube(g,[(s*.003,h+.700,.113),(s*.026,h+.693,.106),(s*.045,h+.668,.092)],[.006,.0095,.003],'maehne','head',6)
    band=lambda t,y,d=0:((.0965+d)*math.sin(t),h+y+.010*math.cos(t),-.022+(.1165+d)*math.cos(t))
    for y,r in((.795,.0065),(.806,.0085),(.817,.0065)): tube(g,[band(t,y,.002 if y==.806 else 0) for t in np.linspace(0,2*math.pi,37)],r,'leather','head',6,False)
    for t in(-.9,-.6,-.3,.3,.6,.9): ball(g,band(t,.806,.008),(.0065,.0065,.006),'gold','head',7,5)
    loft(g,[(h+.842,0,.103,.006,.005),(h+.834,0,.104,.017,.007),(h+.812,0,.105,.020,.009),(h+.800,0,.105,.027,.011),(h+.796,0,.105,.026,.010)],'gold','head',n=14)
    for q in(1,-1): tube(g,[(q*.006,h+.796,-.140),(q*.022,h+.72,-.168),(q*.030,h+.62,-.178),(q*.044,h+.54,-.190)],[.009,.011,.010,.002],'leather',kopf,5)
    for k in range(46):
        a=R_.uniform(-1.05,1.05); v=R_.random(); x0=.066*a; z0=.094-.054*a*a-.010*v; y0=h+.676+.055*a*a-.032*v; l=(.075-.028*abs(a))*R_.uniform(.75,1.15); tube(g,[(x0,y0,z0-.014),(x0*1.08,y0-.018,z0+.010),(x0*.92,y0-l*.7,z0+.013),(x0*.72,y0-l,z0+.006)],[.010,R_.uniform(.010,.014),.009,.001],'maehne','head',5,False)
    loft(g,[(h+.712,0,.026,.069,.062),(h+.672,0,.040,.066,.062),(h+.630,0,.052,.050,.050),(h+.598,0,.062,.026,.030)],'maehne','head',n=18,arc=(-96,96),fold=(7,.05,.4))
    return J,g
if __name__=='__main__': export('barbar',*barbar(),hero_clips())
