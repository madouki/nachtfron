# Die Jaegerin, neu geformt: Gesicht und Oberkoerper aus verschmolzenen Volumen, kupferroter Zopf mit Schellen, Krempenhut, Mieder, langer Mantel, Knochenmaske am Guertel
import sys; sys.argv=[a for a in sys.argv if a!='hero']+['_']
from barbar import *; from barbar import C as CH
C.MATS['haut2']=((.52,.33,.25),0,.55); C.MATS['kupfer2']=((.42,.14,.05),0,.6); C.MATS['gruen']=((.08,.20,.12),0,.4); C.MATS['kupfer']=((.30,.085,.030),0,.6); C.MATS['mund']=((.30,.075,.07),0,.5)
def jaegerin():
    J,h=rig(sh=.180); g=Geo(); o=J['weapon'][1]
    for n in('wA','wB','wC','wD'): J[n]=('weapon',o)
    J['weaponL']=('handL',(-o[0],o[1],o[2])); totenglocke(g,J); sichel(g,o,'wC'); sichel(g,(-o[0],o[1],o[2]),'weaponL'); griff(g,o,'wD'); glaive(g,J)
    T=torsoW(h); K=skirtW(h); R_=np.random.default_rng(4)
    # Rumpf: schmale Taille, Mieder ueber dunklem Hemd
    P=[ell('chest',(0,h+.37,-.006),(.128,.135,.090)),ell('spine',(0,h+.17,0),(.100,.120,.076)),ell('hips',(0,h+.0,-.004),(.140,.105,.104)),keg('neck',(0,h+.46,-.018),(0,h+.56,-.006),.058,.046)]
    for s in(1,-1): P+=[ell('chest',(s*.056,h+.372,.058),(.062,.060,.058)),keg('chest',(s*.035,h+.525,-.018),(s*.150,h+.478,-.012),.034,.044),ell('chest',(s*.092,h+.40,-.050),(.060,.085,.042)),ell('hips',(s*.070,h-.03,-.050),(.078,.085,.066))]
    rand=lambda x:h+.415-.030*math.cos(min(1.57,abs(x)*16))+.02*abs(x)*4
    form(g,P,(-.21,h-.14,-.17),(.21,h+.56,.17),.0076,5200,.012,(),lambda p:h+.055<p[1]<rand(p[0]),'cloth','leather')
    # Mieder: Goldstaebe, Schnuerung, Saum
    ob=lambda x,y,d=.0:np.array(loten(P,(x,y,0),(x*.8,0,1),d))
    for x in(-.082,-.044,.044,.082): tube(g,[ob(x*(1-.16*math.sin(3.1*f)),h+.075+.30*f,.002) for f in np.linspace(0,1,8)],.0036,'gold',T,5)
    for k in range(7):
        y=h+.095+.040*k
        for q in(1,-1): tube(g,[ob(-.026*q,y,.004),ob(0,y+.018,.007),ob(.026*q,y+.036,.004)],.0032,'red',T,5)
    tube(g,[ob(x,rand(x),.002) for x in np.linspace(-.118,.118,19)],.0055,'gold',T,6)
    # Glockenbrosche am Hemdkragen
    loft(g,[(h+.515,0,.052,.006,.005),(h+.505,0,.060,.013,.010),(h+.487,0,.067,.015,.011),(h+.476,0,.071,.021,.015)],'gold','chest',n=12); ball(g,(0,h+.472,.073),.006,'steel','chest',8,5)
    # Kopf: Stirn, Wangenknochen, schmales Kinn
    H=[ell('head',(0,h+.780,-.012),(.074,.086,.094)),ell('head',(0,h+.712,.020),(.054,.062,.064)),ell('head',(0,h+.660,.052),(.020,.019,.022)),keg('head',(-.030,h+.772,.070),(.030,h+.772,.070),.0095,.0095),keg('head',(0,h+.752,.084),(0,h+.716,.101),.0062,.0090),keg('neck',(0,h+.50,-.012),(0,h+.67,.0),.047,.042),keg('head',(-.0165,h+.6880,.0765),(0,h+.6885,.0825),.0036,.0054),keg('head',(.0165,h+.6880,.0765),(0,h+.6885,.0825),.0036,.0054),ell('head',(0,h+.6805,.0800),(.0150,.0052,.0068))]
    for s in(1,-1): H+=[ell('head',(s*.042,h+.720,.054),(.020,.017,.022)),ell('head',(s*.077,h+.735,-.006),(.008,.024,.015)),ell('head',(s*.009,h+.714,.094),(.0065,.0055,.007)),keg('head',(s*.052,h+.700,.014),(s*.016,h+.657,.050),.016,.013)]
    aug=[(ell('',(s*.0290,h+.7460,.092),(.0165,.0105,.014))[1],.008) for s in(1,-1)]
    form(g,H,(-.10,h+.505,-.13),(.10,h+.885,.13),.0046,3800,.0052,aug,lambda p:(p[0]/.0205)**2+((p[1]-h-.6838)/(.0082 if p[1]<h+.6838 else .0072-.0022*math.exp(-(p[0]/.003)**2)))**2<1 and p[2]>.07,'haut2','mund',.35)
    for s in(1,-1):
        ball(g,(s*.0290,h+.7455,.0755),(.0125,.0085,.0090),'cloth2','head',10,7); ball(g,(s*.0286,h+.7455,.0812),(.0068,.0074,.0036),'gruen','head',9,6); ball(g,(s*.0286,h+.7455,.0838),(.0034,.0040,.0021),'black','head',7,5); tube(g,[(s*.0125,h+.7480,.0815),(s*.021,h+.7555,.0840),(s*.033,h+.7568,.0800),(s*.0450,h+.7515,.0690)],[.0025,.0044,.0044,.0022],'haut2','head',7)
        tube(g,[(s*.0140,h+.7470,.0855),(s*.022,h+.7540,.0870),(s*.034,h+.7550,.0830),(s*.0455,h+.7510,.0725)],[.0014,.0026,.0030,.0012],'black','head',5)   # Lidstrich
        tube(g,[(s*.0110,h+.7680,.0885),(s*.026,h+.7775,.0850),(s*.049,h+.7710,.0655)],[.0018,.0036,.0011],'kupfer','head',5)
        ball(g,(s*.078,h+.708,.002),(.006,.010,.006),'gold','head',8,6)
    tube(g,[(.0470,h+.735,.0705),(.0400,h+.712,.0765),(.0330,h+.694,.0790)],[.0006,.0016,.0006],'mund','head',4)   # alte Narbe
    # Hemdkragen, Mantelkragen
    loft(g,[(h+.500,0,-.012,.066,.062),(h+.545,0,-.010,.056,.054),(h+.600,0,-.006,.053,.053),(h+.634,0,-.006,.057,.057)],'cloth','neck',n=24,cap=False)
    loft(g,[(h+.455,0,-.010,.122,.092),(h+.53,0,-.022,.110,.098),(h+.600,0,-.044,.128,.116)],'leather','chest',n=34,arc=(56,304),fold=(3,.03)); loft(g,[(h+.455,0,-.010,.116,.087),(h+.53,0,-.022,.104,.092),(h+.596,0,-.044,.122,.110)],'red','chest',n=34,arc=(56,304),flip=True)
    tube(g,[(.0545*math.sin(t)*1.05,h+.634,-.006+.057*math.cos(t)) for t in np.radians(np.linspace(0,360,25))],.0036,'gold','neck',5); tube(g,[(( .129)*math.sin(t),h+.601,-.044+.117*math.cos(t)) for t in np.radians(np.linspace(57,303,31))],.0042,'gold','chest',5)
    # Langer Mantel: vorn offen, hinten geschlitzt, Goldsaum
    M=[(h+.13,0,0,.116,.092),(h+.02,0,-.004,.160,.128),(h-.12,0,-.006,.196,.160),(h-.36,0,-.006,.240,.198),(h-.62,0,.012,.280,.220),(h-.82,0,.018,.302,.236)]
    for a0,a1 in((42,177),(183,318)):
        loft(g,M,'leather',K,n=34,sub=4,arc=(a0,a1),fold=(9,.075,1.2),hem=.05)
        for a in[q for q in(a0,a1) if q in(42,318)]:
            t=math.radians(a); tube(g,[(x+rx*math.sin(t)*1.006,y,c+rz*math.cos(t)*1.012) for y,x,c,rx,rz in M[:-1]+[(h-.78,0,.017,.298,.233)]],.0052,'gold',K,5)
    loft(g,[(h+.03,0,.004,.150,.118),(h-.11,0,.004,.168,.140),(h-.24,0,.004,.178,.156)],'cloth',K,n=36,arc=(-48,48),fold=(9,.03,1),hem=.05)
    # Zwei Guertel, Schaerpe, Glockenschliesse
    for y,d,a in((h+.070,.0,.0),(h+.018,.012,.035)):
        for r_,m,w in((.0125,'dark',0),(.0032,'gold',.013),(.0032,'gold',-.013)): tube(g,[((.139+d)*math.sin(t),y+w+a*math.sin(t+.4),(.108+d)*math.cos(t)) for t in np.linspace(0,2*math.pi,33)],r_,m,'hips',6,False)
    loft(g,[(h+.098,0,.112,.007,.006),(h+.084,0,.116,.020,.012),(h+.052,0,.118,.024,.015),(h+.030,0,.120,.036,.020)],'gold','hips',n=14); ball(g,(0,h+.024,.122),.010,'steel','hips',8,5)
    loft(g,[(h+.02,.100,.082,.030,.013),(h-.18,.125,.132,.042,.015),(h-.46,.142,.180,.052,.012)],'red',K,n=10,hem=.07); loft(g,[(h+.02,.066,.104,.022,.011),(h-.14,.080,.142,.030,.013),(h-.33,.088,.170,.036,.011)],'red',K,n=10,hem=.06)
    # Knochenmaske der alten Laeuterinnen, am Guertel
    X,Y,Z=-.150,h-.065,.090; loft(g,[(Y+.062,X,Z,.026,.012),(Y+.040,X,Z+.004,.042,.020),(Y,X,Z+.006,.040,.022),(Y-.040,X,Z+.006,.026,.018),(Y-.062,X,Z+.004,.010,.010)],'bone','hips',n=16)
    for q in(1,-1): ball(g,(X+q*.017,Y+.010,Z+.024),(.011,.008,.007),'black','hips',8,5)
    for k in(-1,0,1): tube(g,[(X+k*.008,Y-.026,Z+.026),(X+k*.007,Y-.042,Z+.023)],.0018,'black','hips',4)
    tube(g,[(X,Y+.060,Z),(X+.01,h+.05,.080)],.004,'leather','hips',5)
    # Brustgurt mit Phiolen
    B=[(-.090,h+.500,-.030),(-.105,h+.485,.045)]+[tuple(ob(x,y,.010)) for x,y in((-.075,h+.425),(-.020,h+.340),(.045,h+.240),(.090,h+.165))]+[(.128,h+.110,.0)]
    for d in(-.009,.009): tube(g,[(x,y+d,z) for x,y,z in cr([(i,*p) for i,p in enumerate(B)],4)[:,1:]],.0078,'dark',T,5)
    for x,y,m in((-.060,h+.405,'glow'),(-.030,h+.355,'steel'),(.004,h+.303,'glow'),(.036,h+.253,'steel')):
        q=ob(x,y,.020); tube(g,[q+(0,.026,0),q-(0,.028,0)],[.0085,.0075],m,T,7); tube(g,[q+(0,.024,0),q+(0,.036,0)],.0102,'gold',T,7)
    # Pfloecke hinten am Guertel, Schellen
    for k in range(4): x=.150-.004*k; z=.040-.040*k; tube(g,[(x,h+.12,z),(x+.012,h-.03,z+.004),(x+.016,h-.10,z+.006)],[.011,.0098,.001],'wood','hips',7); tube(g,[(x+.003,h+.070,z),(x+.004,h+.057,z)],.0135,'gold','hips',7)
    limbs(g,J,h,1.,'cloth',('dark','leather'),'leather',.84)
    for s,S in((1,'L'),(-1,'R')):
        x,ya,_=J['arm'+S][1]; ye=J['fore'+S][1][1]; yh=J['hand'+S][1][1]; X_=J['thigh'+S][1][0]; yk=J['shin'+S][1][1]
        ball(g,(x-s*.004,ya+.004,0),(.054,.060,.056),'cloth','arm'+S,14,9)
        loft(g,[(yh+.0,x,0,.033,.036),(yh+.08,x,0,.041,.044),(ye-.08,x,0,.055,.058),(ye-.045,x,0,.064,.067)],'leather','fore'+S,n=16,cap=False); loft(g,[(yh+.035,x,.0,.041,.044),(ye-.10,x,.0,.054,.058)],'steel','fore'+S,n=12,arc=(-60,60))
        for y,r in((yh+.05,.043),(ye-.09,.0575)): loft(g,[(y-.006,x,0,r,r+.003),(y+.006,x,0,r,r+.003)],'gold','fore'+S,n=16,sub=1,cap=False)
        for k in range(4): v=ya-.075-.022*k; tube(g,[(x+(.053-.0012*k)*math.sin(t),v,(.056-.0012*k)*math.cos(t)) for t in np.linspace(0,2*math.pi,13)],.0052,'red','arm'+S,5,False) if S=='R' else None
        # Stiefel bis uebers Knie, Stulpe, Schienbeinplatte, Schnallen
        loft(g,[(yk+.13,X_,.0,.080,.086),(yk+.10,X_,.0,.072,.079),(yk+.0,X_,.004,.057,.064),(yk-.12,X_,-.006,.058,.066),(yk-.28,X_,0,.041,.047)],'leather',lambda p,S=S,yk=yk:{'thigh'+S:1.} if p[1]>yk+.03 else {'shin'+S:1.},n=18,cap=False); loft(g,[(yk+.02,X_,.012,.052,.064),(yk-.06,X_,.010,.055,.064),(yk-.24,X_,.004,.042,.049)],'steel','shin'+S,n=12,arc=(-55,55))
        tube(g,[(X_+.081*math.sin(t),yk+.13,.087*math.cos(t)) for t in np.linspace(0,2*math.pi,17)],.0048,'gold','thigh'+S,5,False)
        for y,r in((yk-.09,.0605),(yk-.22,.048)): loft(g,[(y-.007,X_,-.003,r,r+.007),(y+.007,X_,-.003,r,r+.007)],'gold','shin'+S,n=14,sub=1,cap=False)
    pauld(g,J,'L','steel',3,.088,'gold')
    # Haar: Kappe unter dem Hut, Straehnen, Stirnlocken, dicker Zopf ueber den Ruecken
    kopf=lambda p:{'head':1.} if p[1]>h+.60 else {'chest':1.}
    loft(g,[(h+.86,0,-.012,.074,.090),(h+.78,0,-.018,.082,.100),(h+.70,0,-.030,.078,.092),(h+.62,0,-.046,.062,.070),(h+.575,0,-.060,.038,.042)],'kupfer','head',n=22,arc=(66,294)); Mk=(0,-.03,h+.76)
    for lage,(n,ab) in enumerate(((19,.0),(14,.008))):   # nach hinten in den Zopf gekaemmt, jede Straehne mit eigenem Schwung
        for k in range(n):
            t=math.radians(64+232*(k+.5*lage)/(n-1+lage)+R_.uniform(-3,3)); sw=R_.uniform(.04,.10)*R_.choice((-1,1)); zu=math.pi-t; q=lambda f,r,y:(r*math.sin(t+zu*f+sw),h+y,-.014-.030*f+r*1.18*math.cos(t+zu*f+sw))
            locke(g,[(.074*math.sin(t),h+.845,-.012+.090*math.cos(t)),q(0,.086+ab,.790),q(.14,.090+ab,.735),q(.36,.080+ab,.680),q(.66,.056+ab,.632),(.014*math.sin(t),h+.590,-.112)],R_.uniform(.012,.017),.0065,'kupfer2' if R_.random()<.3 else 'kupfer','head',Mk)
    for i in(-1,1):   # weiche Locken vor den Ohren
        for q in range(6):
            f=q/5; l=(.30-.09*f)*R_.uniform(.88,1.1); ph=R_.uniform(-.5,.5); wl=lambda u:.013*math.sin(u*7.5+ph+f)*u
            locke(g,[(i*(.056+.014*f),h+.830,.056-.055*f)]+[(i*(.070+.013*f+wl(u)+.010*u),h+.80-l*u,.062-.058*f+.010*math.cos(u*7+ph)*u+.012*u) for u in(.12,.34,.56,.78,1.)],.0105,.0060,'kupfer2' if q%3==1 else 'kupfer','head' if q>2 else kopf,(0,-.01,h+.7),sub=3)
    zl=[(0,h+.615,-.100),(.020,h+.52,-.150),(.050,h+.40,-.168),(.070,h+.27,-.160),(.078,h+.13,-.158),(.080,h-.02,-.172)]; Zk=cr([(i,*p) for i,p in enumerate(zl)],7)[:,1:]; zw=bl([(h+.62,'head'),(h+.50,'chest'),(h+.26,'chest'),(h+.10,'spine')]); n=len(Zk)
    for q in range(3): tube(g,[Zk[i]+np.array((.0165*math.sin(i*.95+q*2.094),0,.0110*math.sin(2*(i*.95+q*2.094))))*(1-.45*i/n) for i in range(n)],[.0150*(1-.42*i/n) for i in range(n)],'kupfer',zw,7)
    for i,r in((3,.030),(int(n*.55),.026),(n-4,.021)): a=Zk[min(i+1,n-1)]-Zk[i-1]; a=a/np.linalg.norm(a); tube(g,[Zk[i]-a*.010,Zk[i]+a*.010],r,'gold',zw,10); ball(g,Zk[i]+np.array((.022,-.012,-.012)),.0105,'gold',zw,8,5)
    for k in range(7): t=k*.9; tube(g,[Zk[-1]+np.array((.004*math.sin(t),.01,.004*math.cos(t))),Zk[-1]+np.array((.016*math.sin(t),-.035,.014*math.cos(t))),Zk[-1]+np.array((.008*math.sin(t),-.085-.010*(k%3),.008*math.cos(t)))],[.006,.0085,.001],'kupfer',zw,5)
    # Krempenhut, leicht schraeg, eine Seite mit Glocke und Feder hochgesteckt
    kip=lambda x,y,z:(x,y+.10*x*(1 if x>0 else .55)-.05*z,z); V=[];F=[];n=44; hz=lambda t,u:(.030*math.cos(2*t)+(.045*max(0,math.sin(t))**3))*u
    for lay in(0,1):
        for r,y,u in((.090,.838,0),(.135,.833,.4),(.180,.827,1.),(.208,.831,1.35)):
            for k in range(n): t=2*math.pi*k/n; V.append(kip(r*.95*math.sin(t),h+y-.030*math.cos(2*t)*u*.9+.040*max(0,math.sin(t))**3*u-.011*lay*(1-u*.6)-.010*u*math.cos(t),-.012+r*1.08*math.cos(t)))
    for lay in(0,1):
        for a in range(3):
            for k in range(n): q=(4*lay+a)*n; f=(q+k,q+(k+1)%n,q+n+(k+1)%n,q+n+k); F.append(f[::-1] if lay==0 else f)
    for k in range(n): a,b=3*n,7*n; F.append((a+k,b+k,b+(k+1)%n,a+(k+1)%n))
    oben=[f for f in F if max(f)<4*n]; unten=[f for f in F if max(f)>=4*n]; g.add(V,oben,'cloth',w='head'); g.add(V,unten,'black',w='head')
    tube(g,[V[3*n+k%n] for k in range(n+1)],.0036,'gold','head',5,False)
    loft(g,[(h+.832,0,-.012,.087,.101),(h+.88,0,-.016,.083,.097),(h+.935,0,-.026,.070,.082),(h+.965,.004,-.034,.050,.060),(h+.955,.002,-.030,.018,.022)],'cloth','head',n=26); loft(g,[(h+.842,0,-.012,.0905,.1045),(h+.876,0,-.0155,.0875,.1015)],'red','head',n=26,sub=1,cap=False)
    ball(g,(.086,h+.866,.022),(.011,.018,.018),'gold','head',9,6)
    for c,l in((1,1.),(.6,.8)): tube(g,[(.086,h+.87,.0),(.108,h+.93*1-.01*(1-c),-.05*l),(.112,h+.86+.13*l,-.12*l),(.094,h+.86+.155*l,-.20*l)],[.004,.013*c+.002,.012*c,.002],'red' if c==1 else 'bone','head',6)
    # Schulterkragen, darunter setzt der bewegliche Umhang an
    loft(g,[(h+.555,0,-.024,.098,.088),(h+.525,0,-.018,.150,.118),(h+.475,0,-.016,.198,.140),(h+.41,0,-.022,.220,.158)],'cloth','chest',n=40,arc=(68,292),fold=(9,.04,1),cap=False,hem=.02)
    for q in(1,-1): ball(g,(q*.108,h+.482,.070),(.020,.020,.011),'gold','chest',12,6)
    tube(g,[(-.108,h+.482,.076),(-.045,h+.455,.108),(.045,h+.455,.108),(.108,h+.482,.076)],.0048,'gold','chest',5)
    return J,g
def loten(Pr,o,d,ab):
    f=lambda p:min(float(q(np.array(p)[None])[0]) for _,q in Pr); d=np.array(d,float); d/=np.linalg.norm(d); q=np.array(o,float)+d*.24
    for _ in range(60):
        e=f(q)
        if e<.0012: break
        q=q-d*max(e*.7,.001)
    return q+d*(ab+.004)
if __name__=='__main__': export('hero',*jaegerin(),hero_clips())
