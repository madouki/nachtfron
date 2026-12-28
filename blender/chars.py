import bpy, math, sys, numpy as np
from mathutils import Quaternion, Euler, Vector
from geo import *
OUT='/home/claude/game/site/assets/'
MATS=dict(cloth=((.035,.055,.065),0,.95),cloth2=((.40,.36,.29),0,.95),steel=((.42,.44,.47),1,.38),dark=((.10,.10,.115),1,.5),
 leather=((.075,.045,.03),0,.7),skin=((.42,.38,.33),0,.75),bone=((.62,.57,.46),0,.6),gold=((.62,.40,.16),1,.36),
 rag=((.10,.085,.07),0,1),red=((.16,.012,.018),0,.85),black=((.012,.012,.016),0,.9),glow=((1,.42,.10),0,.5),blue=((.25,.6,1),0,.5),wood=((.09,.05,.028),0,.75),hair=((.6,.6,.6),0,.6))
def rig(leg=1.,arm=1.,sh=.2,cape=True):
    h=.98*leg; J={'root':(None,(0,0,0)),'hips':('root',(0,h,0)),'spine':('hips',(0,h+.13,0)),'chest':('spine',(0,h+.33,0)),'neck':('chest',(0,h+.54,.0)),'head':('neck',(0,h+.62,.015))}
    for s,n in((1,'L'),(-1,'R')):
        y=h+.48
        J['arm'+n]=('chest',(s*sh,y,0)); J['fore'+n]=('arm'+n,(s*sh,y-.28*arm,0)); J['hand'+n]=('fore'+n,(s*sh,y-.54*arm,0))
        J['thigh'+n]=('hips',(s*.1,h-.03,0)); J['shin'+n]=('thigh'+n,(s*.1,h*.52,0)); J['foot'+n]=('shin'+n,(s*.1,.09,0))
    J['weapon']=('handR',(-sh,h+.48-.62*arm,0))
    if cape:
        p='chest'
        for i in range(4): J['cape%d'%i]=(p,(0,h+.47-i*.3*leg,-.13-.02*i)); p='cape%d'%i
    return J,h
def bl(ys):  # Gewichte entlang der Hoehe: [(y,bone),...] absteigend
    def f(p):
        y=p[1]
        if y>=ys[0][0]: return {ys[0][1]:1.}
        for (a,b),(c,d) in zip(ys,ys[1:]):
            if y>=c:
                t=(a-y)/(a-c); t=t*t*(3-2*t)
                return {b:1-t,d:t} if b!=d else {b:1.}
        return {ys[-1][1]:1.}
    return f
def torsoW(h): return bl([(h+.40,'chest'),(h+.24,'spine'),(h+.05,'hips')])
def skirtW(h):
    def f(p):
        k=min(1,max(0,(h+.04-p[1])/(h*.3)))*.93; l=min(1,max(0,.5+p[0]*4.5))
        return {'hips':1-k,'thighL':k*l,'thighR':k*(1-l)}
    return f
def capeW(J):
    return bl([(J['chest'][1][1]+.2,'chest')]+[(J['cape%d'%i][1][1]-.12,'cape%d'%i) for i in range(4)])
def hand(g,J,s,mat,r=1.):
    n='hand'+s; x,y,z=J[n][1]
    ball(g,(x,y-.05*r,.0),(.032*r,.06*r,.045*r),mat,n,10,6)
    for i in range(4): tube(g,[(x+(.0),y-.07*r-.002*i,-.033*r+.022*r*i),(x-(.03 if x>0 else -.03)*r,y-.10*r,-.033*r+.022*r*i),(x-(.05 if x>0 else -.05)*r,y-.075*r,-.033*r+.022*r*i)],.0115*r,mat,n,6)
def limbs(g,J,h,arm,sleeve,boot,glove,fat=1.,plates=None):
    for s in 'LR':
        x,y,_=J['arm'+s][1]; ye=J['fore'+s][1][1]; yh=J['hand'+s][1][1]
        loft(g,[(y+.05,x*.93,0,.045*fat,.055*fat),(y,x,0,.062*fat,.066*fat),(y-.14*arm,x,0,.055*fat,.058*fat),(ye,x,0,.047*fat,.05*fat)],sleeve,'arm'+s,n=14)
        ball(g,(x,ye,0),.05*fat,sleeve,'fore'+s,12,6)
        loft(g,[(ye,x,0,.047*fat,.05*fat),(ye-.08*arm,x,0,.05*fat,.052*fat),(yh+.02,x,0,.034*fat,.037*fat)],sleeve,'fore'+s,n=14)
        hand(g,J,s,glove,fat*1.05)
        if plates:
            loft(g,[(ye-.03,x,0,.056*fat,.062*fat),(ye-.1*arm,x,0,.060*fat,.062*fat),(yh+.05,x,0,.044*fat,.046*fat),(yh+.02,x,0,.055*fat,.055*fat)],plates,'fore'+s,n=14)
            ball(g,(x,ye,-.012),(.062*fat,.055,.062*fat),plates,'fore'+s,12,6)
        X=J['thigh'+s][1][0]; yk=J['shin'+s][1][1]
        loft(g,[(h+.02,X,0,.085*fat,.095*fat),(h-.15,X,0,.082*fat,.09*fat),(yk,X,0,.056*fat,.062*fat)],boot[0],'thigh'+s,n=14)
        ball(g,(X,yk,0),.06*fat,boot[0],'shin'+s,12,6)
        loft(g,[(yk,X,0,.057*fat,.062*fat),(yk-.12,X,-.008,.06*fat,.068*fat),(.16,X,0,.04*fat,.045*fat),(.07,X,0,.045*fat,.052*fat)],boot[1],'shin'+s,n=14)
        loft(g,[(-.085,X,.045,.03*fat,.045),(-.03,X,.055,.043*fat,.06),(.07,X,.04,.046*fat,.04),(.15,X,.026,.04*fat,.026),(.20,X,.02,.012,.012)],boot[1],'foot'+s,axis='z',n=12)
        if plates:
            loft(g,[(yk+.05,X,.012,.05*fat,.07*fat),(yk,X,.014,.07*fat,.08*fat),(yk-.12,X,.008,.068*fat,.075*fat),(.14,X,.008,.05*fat,.055*fat)],plates,'shin'+s,n=12,arc=(-115,115))
            ball(g,(X,yk+.01,.03),(.055*fat,.06,.055*fat),plates,'shin'+s,12,6)
def pauld(g,J,s,mat,layers=3,r=.11,trim=None):
    x,y,_=J['arm'+s][1]; sg=1 if x>0 else -1
    for i in range(layers):
        q=r*(1.+.04*i); yy=y+.045-.055*i
        R=[(yy+q*.75*math.cos(a),x+sg*(.02+.012*i),0,q*math.sin(a)+1e-4,q*1.08*math.sin(a)+1e-4) for a in np.linspace(0.02 if i==0 else .7,1.62,7)]
        loft(g,R,mat,'arm'+s if i else 'arm'+s,n=18,sub=1,cap=False)
        if trim: tube(g,[(R[-1][1]+R[-1][3]*math.sin(t),R[-1][0],R[-1][4]*math.cos(t)) for t in np.linspace(0,2*math.pi,19)],.007,trim,'arm'+s,5,False)
def face(g,h,mat,w='head',sc=1.):
    y=h+.74; loft(g,[(y+.115*sc,0,-.005,.02,.025),(y+.10*sc,0,-.005,.062,.075),(y+.03*sc,0,0,.078,.098),(y-.03*sc,0,.006,.072,.094),(y-.085*sc,0,.022,.05,.07),(y-.12*sc,0,.032,.022,.038)],mat,w,n=18)
    loft(g,[(h+.68,0,-.005,.047,.05),(h+.58,0,-.01,.05,.052),(h+.50,0,-.01,.07,.065)],mat,'neck',n=12)
def eyes(g,h,mat,z=.09,dx=.03,r=.011,y=.742):
    for s in(1,-1): ball(g,(s*dx,h+y,z),(r*1.5,r*.8,r),mat,'head',8,5)
def glaive(g,J):
    x,y,z=J['weapon'][1]; w='wA'; o=np.array((x,y,z))
    tube(g,[o+(0,0,t) for t in(-.85,-.4,0,.5,1.0)],.0155,'wood',w,8)
    for t in(-.86,-.32,.34,.72): tube(g,[o+(0,0,t-.025),o+(0,0,t+.025)],.023,'gold',w,10)
    tube(g,[o+(0,0,-.98),o+(0,0,-.86)],[.002,.022],'steel',w,8)
    # Glocke am Klingenhals
    R=[(.84,.012),(.87,.045),(.93,.058),(1.0,.066),(1.04,.088),(1.05,.09)]
    loft(g,[(y+0,x,z,.001,.001),(y,x,z,.002,.002)],'gold',w,n=4,sub=1)
    P=[o+(0,0,t) for t,_ in R]; tube(g,P,[r for _,r in R],'gold',w,18)
    plate(g,[(1.0,.03),(1.12,.075),(1.32,.10),(1.52,.075),(1.70,-.02),(1.60,-.035),(1.42,-.02),(1.28,-.045),(1.18,-.13),(1.13,-.05),(1.0,-.03)],.014,'steel',w,o)
    tube(g,[o+(.0151,.02,1.12),o+(.0151,.045,1.3),o+(.0151,.03,1.5)],.004,'glow',w,5);tube(g,[o+(-.0151,.02,1.12),o+(-.0151,.045,1.3),o+(-.0151,.03,1.5)],.004,'glow',w,5)
def totenglocke(g,J):
    # schwere Bronzeglocke quer auf dem Schaft
    w='wB'; o=np.array(J['weapon'][1]); tube(g,[o+(0,0,t) for t in(-.9,-.3,.4,1.16)],[.02,.021,.023,.026],'dark',w,9)
    for t in(-.88,-.35,.3,.66,.86): tube(g,[o+(0,0,t-.03),o+(0,0,t+.03)],.032,'gold',w,10)
    tube(g,[o+(0,0,-1.0),o+(0,0,-.9)],[.004,.03],'steel',w,8)
    x,y,z=o+(0,0,1.08); R=[(.25,.015),(.245,.07),(.21,.115),(.10,.135),(-.05,.155),(-.17,.19),(-.235,.235),(-.265,.24)]
    loft(g,[(y+a,x,z,b,b) for a,b in R],'gold',w,n=28,sub=3,cap=False); loft(g,[(y+a,x,z,b*.9,b*.9) for a,b in R[2:]],'dark',w,n=20,sub=2,cap=False,flip=True)
    for a in(-.215,-.03,.115): b=np.interp(a,[q[0] for q in R[::-1]],[q[1] for q in R[::-1]]); loft(g,[(y+a-.014,x,z,b+.004,b+.004),(y+a,x,z,b+.016,b+.016),(y+a+.014,x,z,b+.004,b+.004)],'steel',w,n=28,sub=1,cap=False)
    ball(g,(x,y-.24,z),.075,'steel',w,12,8); ball(g,(x,y+.27,z),(.035,.045,.035),'steel',w,10,6)
    for i in range(6): t=i*math.pi/3+.3; tube(g,[(x+.158*math.sin(t),y+.05,z+.158*math.cos(t)),(x+.172*math.sin(t),y-.09,z+.172*math.cos(t))],.0055,'glow',w,5)
def sichel(g,o,w):
    o=np.array(o); tube(g,[o+(0,0,-.15),o+(0,0,.17)],.016,'leather',w,8); ball(g,o+(0,0,-.165),.026,'gold',w,10,6); tube(g,[o+(0,0,.14),o+(0,0,.19)],[.024,.02],'gold',w,10)
    A=[math.radians(a) for a in np.linspace(205,-38,13)]; ou=[(.40+.27*math.cos(a),.035+.25*math.sin(a)) for a in A]; q=[(.385+.225*math.cos(a),.01+.20*math.sin(a)) for a in A[:-1]]
    V=[];F=[]
    for i,(a,b) in enumerate(zip(ou,q+[ou[-1]])):
        m=((a[0]+b[0])/2,(a[1]+b[1])/2); e=.010*(1-i/len(ou)*.6); V+=[o+(0,a[1],a[0]),o+(e,m[1],m[0]),o+(0,b[1],b[0]),o+(-e,m[1],m[0])]
        if i: j=4*i; F+=[(j-4+k,j-4+(k+1)%4,j+(k+1)%4,j+k) for k in range(4)]
    g.add(V,F,'steel',w=w,smooth=False)
    for s in(1,-1): tube(g,[o+(s*.0085,(a[1]+b[1])/2,(a[0]+b[0])/2) for a,b in list(zip(ou,q))[1:9]],.0032,'glow',w,4)
def griff(g,o,w):   # Griff des Glockenstrangs, die Schnur selbst rechnet das Spiel
    o=np.array(o); tube(g,[o+(0,0,-.13),o+(0,0,.02),o+(0,0,.15)],[.017,.0145,.019],'leather',w,9)
    for t in(-.09,-.03,.03,.09): tube(g,[o+(0,0,t-.006),o+(0,0,t+.006)],.0195,'red',w,9)
    ball(g,o+(0,0,-.15),.028,'gold',w,12,7); tube(g,[o+(0,0,.14),o+(0,0,.165),o+(0,0,.20)],[.026,.028,.016],'gold',w,12)
def hero():   # Die Laeuterin als Monsterjaegerin: Krempenhut, Beinmaske, langer Ledermantel, Gurte mit Pfloecken, Phiolen und Schellen
    J,h=rig(); g=Geo(); o=J['weapon'][1]
    for n in('wA','wB','wC','wD'): J[n]=('weapon',o)
    J['weaponL']=('handL',(-o[0],o[1],o[2])); totenglocke(g,J); sichel(g,o,'wC'); sichel(g,(-o[0],o[1],o[2]),'weaponL'); griff(g,o,'wD')
    T=torsoW(h)
    loft(g,[(h-.08,0,0,.155,.12),(h+.06,0,0,.128,.098),(h+.20,0,0,.134,.10),(h+.36,0,.006,.176,.124),(h+.48,0,0,.168,.106),(h+.55,0,-.005,.075,.075)],'cloth',T,n=26)
    # Weste mit Schnuerung und silberner Brustplatte
    loft(g,[(h+.07,0,.004,.134,.106),(h+.2,0,.006,.141,.109),(h+.30,0,.01,.165,.122)],'red',T,n=24,arc=(-112,112))
    loft(g,[(h+.27,0,.012,.160,.122),(h+.38,0,.016,.186,.136),(h+.47,0,.006,.168,.118)],'steel',T,n=22,arc=(-88,88))
    for k in range(5): y=h+.09+.04*k; [tube(g,[(-.03*q,y,.111+.012*k*.6),(.03*q,y+.035,.113+.012*k*.6)],.0035,'gold',T,5) for q in(1,-1)]
    tube(g,[(0,h+.29,.139),(0,h+.38,.155),(0,h+.46,.131)],.007,'gold',T,6); tube(g,[(-.15,h+.355,.075),(-.08,h+.33,.131),(0,h+.315,.146),(.08,h+.33,.131),(.15,h+.355,.075)],.007,'gold',T,6)
    # Langer Ledermantel, vorn weit offen, mit goldenem Saum
    M=[(h+.10,0,0,.146,.115),(h-.05,0,-.008,.196,.162),(h-.3,0,-.02,.25,.222),(h-.56,0,-.035,.305,.283),(h-.80,0,-.05,.352,.335)]
    loft(g,M,'leather',skirtW(h),n=60,sub=4,arc=(38,322),fold=(9,.075,1.2),hem=.05)
    for a in(38,322):
        t=math.radians(a); tube(g,[(x+rx*math.sin(t)*1.005,y,c+rz*math.cos(t)*1.01) for y,x,c,rx,rz in [(h+.08,0,0,.147,.116),(h-.05,0,-.008,.196,.162),(h-.3,0,-.02,.25,.222),(h-.56,0,-.035,.305,.283),(h-.76,0,-.047,.345,.328)]],.0065,'gold',skirtW(h),5)
    loft(g,[(h+.04,0,.0,.146,.116),(h-.15,0,.0,.172,.146),(h-.30,0,0,.186,.166)],'cloth',skirtW(h),n=40,arc=(-46,46),fold=(9,.03,1),hem=.05)
    # Kragen und Revers
    loft(g,[(h+.47,0,-.008,.120,.108),(h+.56,0,-.022,.128,.122),(h+.655,0,-.045,.150,.142)],'leather','chest',n=34,arc=(52,308),fold=(3,.03)); loft(g,[(h+.47,0,-.008,.114,.102),(h+.56,0,-.022,.122,.116),(h+.65,0,-.045,.144,.136)],'red','chest',n=34,arc=(52,308),flip=True)
    for q in(1,-1): plate2=[(q*.115,h+.50,.098),(q*.10,h+.42,.141),(q*.13,h+.30,.128),(q*.125,h+.17,.090)]; tube(g,plate2,[.022,.030,.024,.012],'leather',T,7)
    # Hueftgurt, Schaerpe, gekreuzte Brustgurte
    loft(g,[(h+.115,0,0,.150,.118),(h+.095,0,0,.158,.125),(h+.05,0,0,.158,.126),(h+.03,0,0,.150,.118)],'dark','hips',n=28,sub=1); loft(g,[(h+.03,0,0,.153,.121),(h-.01,0,0,.166,.134),(h-.045,0,0,.166,.136)],'red','hips',n=30,fold=(8,.03))
    loft(g,[(h-.02,.115,.085,.034,.014),(h-.22,.135,.135,.045,.016),(h-.50,.15,.185,.056,.012)],'red',skirtW(h),n=10,hem=.07)
    tube(g,[(0,h+.108,.132),(.03,h+.073,.136),(0,h+.038,.133),(-.03,h+.073,.136),(0,h+.108,.132)],.0065,'gold','hips',6)
    for q in(1,-1):
        B=[(q*.135,h+.47,-.06),(q*.150,h+.485,.04),(q*.105,h+.40,.136),(0,h+.29,.148),(-q*.10,h+.17,.110),(-q*.142,h+.09,.02)]
        for d in(-.012,0,.012): tube(g,[(x,y+d,z+.008) for x,y,z in B],.0085,'leather',T,5)
    for k in range(5): f=k/4; x=.098-.19*f; y=h+.385-.205*f; z=.158-.03*abs(f-.3)-.012*f; tube(g,[(x,y+.03,z),(x+.002,y-.035,z+.004)],[.0095,.0085],'glow' if k in(1,3) else 'steel',T,7); tube(g,[(x,y+.028,z),(x,y+.040,z)],.0115,'gold',T,7)
    # Pfloecke am Rueckengurt, Schellen und Laterne an der Huefte
    for k in range(4): x=.168-.004*k; z=.055-.045*k; tube(g,[(x,h+.13,z),(x+.012,h-.03,z+.004),(x+.016,h-.10,z+.006)],[.012,.0105,.001],'wood','hips',7); tube(g,[(x+.003,h+.075,z),(x+.004,h+.062,z)],.0145,'gold','hips',7)
    for k,(x,z) in enumerate(((-.085,.112),(-.115,.088),(-.142,.060))): ball(g,(x,h-.005-.008*k,z+.012),.017,'gold','hips',9,6)
    X=-.19; Y=h-.1; tube(g,[(X,h+.05,.0),(X-.01,Y+.09,.0)],.004,'gold','hips',5)
    loft(g,[(Y+.09,X-.01,.0,.01,.01),(Y+.06,X-.01,.0,.036,.036),(Y+.05,X-.01,.0,.036,.036)],'gold','hips',n=6,sub=1); ball(g,(X-.01,Y+.01,.0),(.02,.03,.02),'glow','hips',8,6); loft(g,[(Y-.02,X-.01,.0,.034,.034),(Y-.04,X-.01,.0,.034,.034)],'gold','hips',n=6,sub=1)
    for a in range(6): t=a*1.047; tube(g,[(X-.01+.031*math.sin(t),Y+.05,.031*math.cos(t)),(X-.01+.031*math.sin(t),Y-.02,.031*math.cos(t))],.003,'gold','hips',4)
    limbs(g,J,h,1.,'cloth',('leather','dark'),'leather',1.02)
    for s in 'LR':   # Stulpenhandschuhe und Stulpenstiefel mit Schnallen
        x,_,_=J['arm'+s][1]; ye=J['fore'+s][1][1]; yh=J['hand'+s][1][1]; loft(g,[(yh+.0,x,0,.042,.045),(yh+.08,x,0,.050,.053),(ye-.09,x,0,.066,.069),(ye-.06,x,0,.072,.075)],'leather','fore'+s,n=16,cap=False); loft(g,[(yh+.035,x,.0,.049,.052),(ye-.115,x,.0,.064,.067)],'steel','fore'+s,n=12,arc=(-70,70) if s=='L' else (-50,50))
        for y,r in((yh+.05,.052),(ye-.105,.068)): loft(g,[(y-.007,x,0,r,r+.003),(y+.007,x,0,r,r+.003)],'gold','fore'+s,n=16,sub=1,cap=False)
        X_=J['thigh'+s][1][0]; yk=J['shin'+s][1][1]; loft(g,[(yk+.075,X_,.0,.083,.090),(yk+.05,X_,.0,.078,.086),(yk-.08,X_,0,.066,.073)],'dark','shin'+s,n=16,cap=False); loft(g,[(yk+.03,X_,.012,.066,.082),(yk-.05,X_,.012,.070,.078),(yk-.20,X_,.004,.052,.060)],'steel','shin'+s,n=12,arc=(-62,62))
        for y,r in((yk-.12,.066),(yk-.27,.050)): loft(g,[(y-.008,X_,0,r,r+.007),(y+.008,X_,0,r,r+.007)],'gold','shin'+s,n=14,sub=1,cap=False)
    pauld(g,J,'L','steel',4,.108,'gold'); pauld(g,J,'R','leather',2,.09,'gold')
    # Kopf: Beinmaske mit goldener Naht, silbernes Haar, breiter Krempenhut mit Band und Schelle
    face(g,h,'bone'); loft(g,[(h+.80,0,.012,.066,.088),(h+.74,0,.014,.074,.096),(h+.68,0,.022,.058,.084),(h+.625,0,.03,.03,.058)],'bone','head',n=16,arc=(-75,75))
    for s in(1,-1): ball(g,(s*.031,h+.745,.103),(.017,.006,.008),'glow','head',8,5)
    tube(g,[(0,h+.80,.102),(0,h+.74,.113),(0,h+.64,.09)],.004,'gold','head',5)
    loft(g,[(h+.86,0,-.012,.082,.102),(h+.78,0,-.018,.092,.112),(h+.69,0,-.030,.088,.105),(h+.60,0,-.045,.075,.085),(h+.52,0,-.060,.045,.05)],'hair','head',n=26,arc=(62,298),fold=(13,.035,.5),hem=.05)
    R_=np.random.default_rng(4)
    for k in range(17):   # Haarstraehnen im Nacken, verschieden dick und lang, enden im Kragen
        t=math.radians(74+13.2*k+R_.uniform(-4,4)); d=R_.uniform(-.004,.006); e=R_.uniform(.60,.665); q=t+R_.uniform(-.14,.14); tube(g,[((.082+d)*math.sin(t),h+.822,-.014+(.098+d)*math.cos(t)),((.096+d)*math.sin(t),h+.74,-.022+(.113+d)*math.cos(t)),((.090+d)*math.sin(q),h+.68,-.032+(.102+d)*math.cos(q)),(.068*math.sin(q),h+e,-.042+.074*math.cos(q))],[.009,R_.uniform(.010,.017),R_.uniform(.008,.013),.002],'hair','head',6)
    # Maske: Augenhoehlen, Brauenbogen, Nase, Atemschlitze, Sprung quer ueber die Wange
    for q in(1,-1):
        ball(g,(q*.031,h+.746,.0985),(.0245,.0145,.008),'black','head',10,6); tube(g,[(q*.010,h+.765,.112),(q*.032,h+.775,.105),(q*.058,h+.760,.082)],[.0045,.0065,.003],'bone','head',6)
        tube(g,[(q*.050,h+.700,.088),(q*.040,h+.672,.093)],.0022,'black','head',4)
    tube(g,[(0,h+.765,.110),(0,h+.725,.124),(0,h+.708,.120)],[.005,.010,.007],'bone','head',7)
    for k in range(-2,3): tube(g,[(k*.0105,h+.680-.001*k*k,.1035-.0011*k*k),(k*.0098,h+.654-.001*k*k,.0985-.0011*k*k)],.0024,'black','head',4)
    tube(g,[(.022,h+.800,.100),(.030,h+.778,.1085),(.046,h+.735,.099),(.040,h+.712,.101),(.055,h+.690,.083)],.0021,'black','head',4)
    for i in(-1,1):
        for q,(dx,dz,l) in enumerate(((0,0,.42),(.018,-.02,.30))): tube(g,[(i*(.078+dx),h+.80,.050+dz),(i*(.088+dx),h+.66,.062+dz),(i*(.092+dx),h+.52,.108+dz*.5),(i*(.088+dx),h+.80-l,.148+dz*.4)],[.014,.017,.015,.003],'hair',lambda p:{'head':1.} if p[1]>h+.60 else {'chest':1.},7)
    hz=lambda t,u:.022*math.cos(2*t)*u   # Krempe seitlich hochgezogen
    V=[];F=[];n=40
    for lay in(0,1):
        for r,y,u in((.098,.838,0),(.150,.832,.4),(.205,.826,1.),(.232,.830,1.35)):
            for k in range(n): t=2*math.pi*k/n; V.append((r*.94*math.sin(t),h+y-hz(t,u)*1.3-.012*lay*(1-u*.6)+.014*u*(-math.cos(t)),-.012+r*1.08*math.cos(t)))
    for lay in(0,1):
        for a in range(3):
            for k in range(n): q=(4*lay+a)*n; f=(q+k,q+(k+1)%n,q+n+(k+1)%n,q+n+k); F.append(f[::-1] if lay==0 else f)
    for k in range(n): a,b=3*n,7*n; F.append((a+k,b+k,b+(k+1)%n,a+(k+1)%n))
    oben=[f for f in F if min(f)<4*n and max(f)<4*n]; unten=[f for f in F if f not in oben]; g.add(V,oben,'cloth',w='head'); g.add(V,unten,'black',w='head')
    loft(g,[(h+.83,0,-.012,.094,.110),(h+.88,0,-.014,.091,.106),(h+.95,0,-.020,.080,.092),(h+.985,0,-.024,.058,.068),(h+.975,0,-.022,.02,.024)],'cloth','head',n=26)
    loft(g,[(h+.842,0,-.012,.0975,.1135),(h+.880,0,-.014,.0945,.1095)],'red','head',n=26,sub=1,cap=False); ball(g,(.088,h+.865,.030),(.012,.019,.019),'gold','head',9,6)
    tube(g,[(.088,h+.87,.0),(.112,h+.93,-.05),(.118,h+1.0,-.12),(.100,h+1.03,-.20)],[.004,.013,.012,.002],'red','head',6)
    # Schulterkragen, darunter setzt der bewegliche Umhang an
    loft(g,[(h+.575,0,-.018,.115,.100),(h+.54,0,-.015,.172,.140),(h+.49,0,-.014,.224,.160),(h+.42,0,-.020,.246,.178)],'cloth','chest',n=40,arc=(66,294),fold=(9,.04,1),cap=False,hem=.02); 
    for q in(1,-1): ball(g,(q*.118,h+.495,.098),(.024,.024,.012),'gold','chest',12,6)
    tube(g,[(-.118,h+.495,.103),(-.05,h+.455,.142),(.05,h+.455,.142),(.118,h+.495,.103)],.0055,'gold','chest',5)
    glaive(g,J); return J,g
def ghoul():
    J,h=rig(.93,1.12,.185); g=Geo(); T=torsoW(h)
    loft(g,[(h-.08,0,0,.125,.09),(h+.06,0,0,.095,.07),(h+.2,0,0,.115,.085),(h+.36,0,.0,.155,.105),(h+.47,0,-.01,.14,.085),(h+.54,0,-.01,.06,.06)],'skin',T,n=22)
    for i in range(5):  # Rippen
        y=h+.18+i*.05
        for s in(1,-1): tube(g,[(s*r*math.sin(a),y+.03*math.cos(a)*-1,rz*math.cos(a)) for a in np.linspace(.15,2.2,7) for r,rz in[(.112+.011*i,.09+.006*i)]],.008,'skin',T,5)
    limbs(g,J,h,1.12,'skin',('skin','skin'),'skin',.74)
    loft(g,[(h+.05,0,0,.118,.092),(h-.1,0,0,.15,.12),(h-.35,0,0,.185,.165),(h-.55,0,0,.21,.19)],'rag',skirtW(h),n=36,fold=(9,.09,1),hem=.2,cap=False,seed=3)
    loft(g,[(h+.60,0,-.02,.085,.085),(h+.53,0,-.02,.16,.125),(h+.43,0,-.02,.205,.15),(h+.3,0,-.02,.215,.16)],'rag','chest',n=36,fold=(8,.07,1),hem=.14,cap=False,seed=5)
    ys=[h+.48-.1*i for i in range(9)]
    loft(g,[(y,0,-.03-.01*i,.16+.012*i,.11+.012*i) for i,y in enumerate(ys)],'rag',capeW(J),n=26,sub=2,arc=(115,245),fold=(9,.08,.8),hem=.25,seed=8)
    face(g,h,'bone'); eyes(g,h,'glow',.102,.03,.006)
    for s in(1,-1): ball(g,(s*.03,h+.742,.084),(.022,.021,.02),'black','head',8,5)
    loft(g,[(h+.68,0,.075,.032,.018),(h+.66,0,.075,.034,.02)],'black','head',n=10,sub=1)
    H=[(h+.56,0,-.02,.10,.09),(h+.66,0,-.02,.098,.108),(h+.78,0,-.02,.095,.115),(h+.87,0,-.04,.05,.07),(h+.9,0,-.07,.01,.015)]
    loft(g,H,'rag','head',n=22,arc=(58,302),fold=(6,.04))
    # Kerze auf dem Kopf, Wachs
    loft(g,[(h+.97,0,-.03,.016,.016),(h+.88,0,-.03,.02,.02),(h+.85,0,-.03,.05,.055)],'bone','head',n=10); ball(g,(0,h+.995,-.03),(.009,.022,.009),'glow','head',8,6)
    x,y,z=J['weapon'][1]; o=np.array((x,y,z)); tube(g,[o+(0,0,-.14),o+(0,0,.32)],.014,'wood','weapon',7)
    plate(g,[(.28,.05),(.42,.10),(.62,.09),(.78,-.02),(.82,-.17),(.74,-.08),(.6,-.01),(.44,-.01),(.28,-.04)],.008,'dark','weapon',o); return J,g
def knight():
    J,h=rig(1.12,1.06,.27); g=Geo(); T=torsoW(h)
    loft(g,[(h-.1,0,0,.19,.15),(h+.05,0,0,.17,.135),(h+.2,0,.01,.2,.16),(h+.36,0,.015,.25,.19),(h+.48,0,0,.225,.155),(h+.56,0,-.01,.1,.095)],'dark',T,n=28)
    loft(g,[(h+.2,0,.015,.208,.17),(h+.36,0,.022,.258,.2),(h+.47,0,.01,.225,.17)],'steel',T,n=20,arc=(-70,70))
    tube(g,[(0,h+.18,.19),(0,h+.34,.232),(0,h+.47,.18)],.014,'gold',T,6)
    for i in range(3): loft(g,[(h+.1-.09*i,0,0,.185+.018*i,.148+.018*i),(h+.0-.09*i,0,0,.215+.022*i,.175+.022*i)],'dark',skirtW(h),n=30,sub=2,cap=False)
    loft(g,[(h-.02,0,0,.2,.165),(h-.3,0,0,.25,.22),(h-.66,0,-.01,.29,.26)],'red',skirtW(h),n=48,arc=(20,340),fold=(10,.07,1),hem=.1,seed=2)
    limbs(g,J,h,1.06,'dark',('dark','dark'),'dark',1.38,'steel')
    pauld(g,J,'L','steel',4,.15,'gold'); pauld(g,J,'R','steel',4,.15,'gold')
    face(g,h,'black')
    loft(g,[(h+.58,0,0,.095,.1),(h+.64,0,.008,.098,.115),(h+.72,0,.012,.105,.13),(h+.82,0,0,.1,.118),(h+.89,0,-.01,.06,.07),(h+.91,0,-.01,.01,.01)],'steel','head',n=24,pw=.9)
    ball(g,(0,h+.752,.115),(.07,.011,.035),'black','head',12,5); eyes(g,h,'glow',.138,.03,.009,.752)
    tube(g,[(0,h+.92,-.08),(0,h+.90,.06),(0,h+.79,.138),(0,h+.6,.122)],.012,'gold','head',6)
    for i in range(7): # Kerzenkrone
        a=math.radians(-100+i*33.3+180-0); X=.10*math.sin(a);Z=.115*math.cos(a)-.01; t=.07+.03*math.sin(i*2.3)
        tube(g,[(X,h+.82,Z),(X*1.08,h+.86+t,Z*1.08)],.012,'bone','head',7); ball(g,(X*1.08,h+.885+t,Z*1.08),(.008,.02,.008),'glow','head',7,5)
    ys=[h+.52-.13*i for i in range(10)]
    loft(g,[(y,0,-.04-.014*i,.24+.018*i,.16+.018*i) for i,y in enumerate(ys)],'red',capeW(J),n=40,sub=2,arc=(110,250),fold=(11,.06,.8),hem=.2,seed=4)
    x,y,z=J['weapon'][1]; o=np.array((x,y,z)); tube(g,[o+(0,0,-.9),o+(0,0,1.15)],.021,'wood','weapon',8)
    ball(g,o+(0,0,-.92),.045,'dark','weapon',10,6)
    # Schwerer Axthammer
    plate(g,[(.9,.05),(.84,.24),(.96,.34),(1.2,.36),(1.32,.22),(1.24,.05)],.03,'steel','weapon',o,.25)
    plate(g,[(.98,-.03),(.95,-.2),(1.04,-.16),(1.12,-.2),(1.13,-.03)],.045,'dark','weapon',o,.2); tube(g,[o+(0,0,1.12),o+(0,0,1.46)],[.03,.002],'steel','weapon',6); return J,g
def wraith():
    J,h=rig(1.05,1.1,.18); g=Geo(); T=torsoW(h)
    def W(p): 
        return bl([(h+.36,'chest'),(h+.2,'spine'),(h-.0,'hips')])(p)
    loft(g,[(h+.56,0,0,.07,.07),(h+.47,0,0,.17,.105),(h+.3,0,0,.15,.11),(h+.05,0,0,.13,.11),(h-.25,0,-.02,.2,.19),(h-.6,0,-.08,.29,.29),(h-.9,0,-.17,.26,.3)],'rag',W,n=54,sub=5,fold=(11,.1,1.3),hem=.32,cap=False,seed=6)
    loft(g,[(h+.56,0,0,.1,.1),(h+.47,0,0,.2,.135),(h+.36,0,0,.225,.155)],'red','chest',n=36,fold=(8,.05,1),cap=False,hem=.03)
    for s in 'LR':
        x,y,_=J['arm'+s][1]; ye=J['fore'+s][1][1]; yh=J['hand'+s][1][1]
        loft(g,[(y+.05,x*.9,0,.05,.055),(y-.1,x,0,.055,.06),(ye,x,0,.06,.065)],'rag','arm'+s,n=14); loft(g,[(ye+.03,x,0,.06,.064),(ye-.12,x,-.02,.075,.09),(yh+.02,x,-.06,.1,.15)],'rag','fore'+s,n=24,fold=(7,.09,1),cap=False,hem=.06)
        tube(g,[(x,ye,0),(x,yh,0)],.018,'bone','fore'+s,7); hand(g,J,s,'bone',1.)
    face(g,h,'bone'); eyes(g,h,'blue',.103,.03,.006); 
    for s in(1,-1): ball(g,(s*.03,h+.742,.084),(.024,.028,.02),'black','head',8,5)
    ball(g,(0,h+.655,.085),(.02,.036,.02),'black','head',10,6)
    H=[(h+.52,0,-.02,.12,.11),(h+.62,0,-.02,.10,.115),(h+.74,0,-.02,.108,.13),(h+.84,0,-.03,.082,.105),(h+.89,0,-.05,.04,.06),(h+.905,0,-.06,.006,.01)]
    loft(g,H,'rag','head',n=26,arc=(50,310),fold=(7,.03)); loft(g,[(a,b,c,d*.92,e*.92) for a,b,c,d,e in H],'black','head',n=20,arc=(50,310),flip=True)
    tube(g,[(.17*math.sin(a),h+.80+.02*math.sin(5*a),-.03+.17*math.cos(a)) for a in np.linspace(0,2*math.pi,33)],.007,'gold','head',6,False)
    
    for i in range(5):
        a=math.radians(-70+35*i); X=.17*math.sin(a+math.pi); Z=-.03+.17*math.cos(a+math.pi); tube(g,[(X,h+.79,Z),(X,h+.93+.04*(i%2),Z)],.012,'bone','head',7); ball(g,(X,h+.96+.04*(i%2),Z),(.008,.02,.008),'blue','head',7,5)
    x,y,z=J['weapon'][1]; o=np.array((x,y,z)); tube(g,[o+(0,0,-.7),o+(0,0,.7)],.014,'dark','weapon',7)
    tube(g,[o+(0,.13*math.sin(a),.84+.13*math.cos(a)) for a in np.linspace(0,2*math.pi,25)],.011,'gold','weapon',6,False); ball(g,o+(0,0,.84),(.045,.06,.045),'blue','weapon',12,8); return J,g
def boss():
    J,h=rig(1.12,1.18,.24); g=Geo(); T=torsoW(h)
    loft(g,[(h-.1,0,0,.17,.13),(h+.06,0,0,.13,.105),(h+.2,0,0,.155,.125),(h+.36,0,0,.215,.15),(h+.48,0,-.01,.2,.125),(h+.56,0,0,.075,.075)],'black',T,n=28)
    for i in range(6):
        y=h+.13+i*.055
        for s in(1,-1): tube(g,[(s*(.15+.012*i)*math.sin(a),y-.035*math.cos(a),(.128+.007*i)*math.cos(a)) for a in np.linspace(.12,2.0,8)],.0105,'bone',T,6)
    tube(g,[(0,h+.12,.13),(0,h+.3,.158),(0,h+.46,.15)],.016,'bone',T,6)
    ball(g,(0,h+.28,.09),(.05,.075,.05),'blue','chest',12,8)
    limbs(g,J,h,1.18,'black',('black','black'),'bone',1.0,'gold')
    loft(g,[(h+.09,0,0,.15,.125),(h-.08,0,0,.2,.17),(h-.38,0,-.02,.28,.26),(h-.7,0,-.05,.37,.37),(h-.98,0,-.09,.45,.48)],'red',skirtW(h),n=72,sub=4,arc=(16,344),fold=(13,.08,1.1),hem=.06,seed=1)
    loft(g,[(h+.08,0,.01,.14,.12),(h-.2,0,.015,.17,.17),(h-.62,0,.03,.2,.23)],'bone',skirtW(h),n=20,arc=(-17,17),hem=.05)
    loft(g,[(h+.10,0,0,.155,.13),(h+.04,0,0,.165,.14)],'gold','hips',n=30,sub=1)
    # Stola und Schulterkragen
    for s in(1,-1): loft(g,[(h+.52,s*.09,.08,.04,.05),(h+.3,s*.105,.15,.036,.014),(h-.0,s*.10,.16,.036,.014),(h-.55,s*.13,.265,.045,.014)],'gold',T,n=10)
    loft(g,[(h+.62,0,-.01,.10,.10),(h+.53,0,-.01,.21,.16),(h+.44,0,-.01,.31,.2),(h+.36,0,-.02,.335,.215)],'red','chest',n=48,fold=(10,.05,1),cap=False,hem=.04)
    face(g,h,'bone'); eyes(g,h,'blue',.106,.032,.0075)
    for s in(1,-1): ball(g,(s*.032,h+.742,.084),(.026,.026,.022),'black','head',8,5)
    for i in range(7): tube(g,[(-.03+.01*i,h+.668,.098-.0012*(i-3)**2),(-.03+.01*i,h+.645,.096-.0012*(i-3)**2)],.0045,'bone','head',5)
    # Hoher Chorkragen + Haarkranz
    loft(g,[(h+.50,0,-.02,.13,.12),(h+.66,0,-.05,.19,.17),(h+.84,0,-.09,.26,.22)],'red','chest',n=30,arc=(70,290),fold=(12,.04,1)); loft(g,[(h+.50,0,-.015,.125,.115),(h+.66,0,-.045,.185,.165),(h+.84,0,-.085,.255,.215)],'gold','chest',n=30,arc=(70,290),flip=True)
    # Orgelpfeifen auf dem Ruecken
    for i in range(11):
        a=(i-5)/5; H=1.0-.55*abs(a)**1.3+.05*(i%2); X=.42*a; Z=-.27+.10*abs(a); r=.032-.008*abs(a); lean=.35*a
        b=np.array((X*.55,h+.12+.12*abs(a),Z)); e=b+np.array((X*.45+lean*.25,H,-.10)); d=e-b
        tube(g,[b,b+d*.10,b+d*.13,b+d],[.008,r,r,r],'gold' if i%2 else 'steel','chest',12)
        tube(g,[b+d*.985,b+d*1.0],r*1.16,'gold','chest',12); m=b+d*.2; tube(g,[m+(0,-.02,-r*.95),m+(0,.03,-r*.95)],.012,'blue','chest',6)
    for k in(.3,.62): tube(g,[(x,h+.30+k*.55-.12*abs(x)*2,-.31+.08*abs(x)-.06*k) for x in np.linspace(-.40,.40,9)],.016,'dark','chest',6)
    ys=[h+.44-.14*i for i in range(10)]
    loft(g,[(y,0,-.05-.02*i,.24+.035*i,.16+.03*i) for i,y in enumerate(ys)],'black',capeW(J),n=48,sub=2,arc=(112,248),fold=(13,.06,.8),hem=.16,seed=7)
    # Dirigierstab-Sense
    x,y,z=J['weapon'][1]; o=np.array((x,y,z)); tube(g,[o+(0,0,-.75),o+(0,0,1.25)],.017,'dark','weapon',8)
    for t in(-.4,.35,.8): tube(g,[o+(0,0,t-.03),o+(0,0,t+.03)],.027,'gold','weapon',10)
    ball(g,o+(0,0,-.79),.045,'gold','weapon',10,6)
    plate(g,[(1.18,.06),(1.33,.05),(1.30,-.16),(1.18,-.40),(.95,-.66),(.70,-.82),(.90,-.58),(1.04,-.36),(1.13,-.14),(1.15,-.03)],.016,'steel','weapon',o,.4)
    ball(g,o+(0,.0,1.24),(.05,.05,.07),'blue','weapon',10,6); return J,g
# ---------------- Animation. Grad um x (vor/zurueck), y (drehen), z (seitlich)
def P(base,**k): d=dict(base); d.update(k); return d
G=dict(hips=(0,-12,0),spine=(4,-6,0),chest=(4,-10,0),head=(-4,24,0),armR=(-28,0,-14),foreR=(-62,0,0),handR=(48,18,0),armL=(-48,0,8),foreL=(-60,-25,0),thighL=(-16,0,4),shinL=(16,0,0),thighR=(12,0,-6),shinR=(14,0,0),footR=(-22,0,0),loc=(0,-.03,0))
E=dict(spine=(14,0,0),chest=(12,0,0),head=(-22,0,0),armR=(-14,0,-12),foreR=(-42,0,0),handR=(20,0,0),armL=(-10,0,14),foreL=(-46,0,0),thighL=(-18,0,3),shinL=(28,0,0),footL=(-10,0,0),thighR=(-4,0,-3),shinR=(22,0,0),footR=(-18,0,0),loc=(0,-.05,0))
def gait(B,st,kn,ar,bob,lean,dur,swingR=.3):
    K=[]
    for i in range(9):
        p=i/8*2*math.pi; s,c=math.sin(p),math.cos(p); q=dict(B)
        q['thighL']=(-st*s-4-kn*.12,0,2);q['shinL']=(8+kn*max(0,c)**1.2+(st*.25 if s<0 else 0)*-s,0,0);q['footL']=(st*.32*s-4,0,0)
        q['thighR']=(st*s-4-kn*.12,0,-2);q['shinR']=(8+kn*max(0,-c)**1.2+(st*.25 if s>0 else 0)*s,0,0);q['footR']=(-st*.32*s-4,0,0)
        q['hips']=(lean*.4,-7*s,2*c); b=B.get('spine',(0,0,0)); q['spine']=(b[0]+lean*.35,b[1]+4*s,-1.5*c); b=B.get('chest',(0,0,0)); q['chest']=(b[0]+lean*.3,b[1]+8*s,0)
        b=B['armL']; q['armL']=(b[0]+ar*s,b[1],b[2]); b=B['armR']; q['armR']=(b[0]-ar*swingR*s,b[1],b[2]); q['loc']=(0,-.03+bob*math.cos(2*p),0); K.append((dur*i/8,q))
    return K
def _per(K,p):
    # weiche, geschlossene Kurve durch (Phase, Wert): Catmull-Rom ueber den Umlauf
    p%=1.; n=len(K); i=max(k for k in range(n) if K[k][0]<=p+1e-9); q=[(K[(i+d)%n][0]+((i+d)//n),K[(i+d)%n][1]) for d in(-1,0,1,2)]
    (a,A),(b,B_),(c,C),(d,D)=q; t=(p-b)/(c-b); m0=(C-A)/(c-a)*(c-b); m1=(D-B_)/(d-b)*(c-b); return (2*t**3-3*t*t+1)*B_+(t**3-2*t*t+t)*m0+(-2*t**3+3*t*t)*C+(t**3-t*t)*m1
# Bein ueber einen Schrittzyklus, Phase 0 = Fuss setzt auf: Oberschenkel (vorn negativ), Knie, Fuss
LAUF=dict(th=[(0,-33),(.10,-23),(.22,0),(.34,23),(.46,24),(.60,-4),(.74,-40),(.87,-50)],kn=[(0,20),(.10,40),(.22,32),(.34,17),(.46,50),(.60,96),(.74,90),(.87,50)],fu=[(0,4),(.10,-17),(.22,-31),(.34,6),(.46,26),(.60,16),(.74,2),(.87,-6)])
SPRINT=dict(th=[(0,-40),(.09,-28),(.20,0),(.31,28),(.43,30),(.58,-6),(.72,-54),(.87,-64)],kn=[(0,26),(.09,44),(.20,34),(.31,16),(.43,56),(.58,116),(.72,108),(.87,58)],fu=[(0,10),(.09,-15),(.20,-30),(.31,14),(.43,32),(.58,20),(.72,4),(.87,-4)])
GEHEN=dict(th=[(0,-24),(.14,-17),(.34,2),(.50,18),(.62,15),(.75,-10),(.88,-26)],kn=[(0,6),(.14,19),(.34,10),(.50,12),(.62,40),(.75,56),(.88,28)],fu=[(0,2),(.14,-3),(.34,-13),(.50,-22),(.62,8),(.75,6),(.88,-4)])
def gang(B,X,n,frames,lean,bob,tief,dreh,roll,seit,armL,armR,ell,nick,lag=.05,hink=0,wank=0,brust=1.25,bein=0.,quer=0.,wurf=0.):
    # brust: Gegendrehung der Schultern, bein: Beine bleiben trotz Hueftdrehung geradeaus, quer: Arme vor den Koerper, wurf: Ellbogen klappt vorn zu und oeffnet hinten
    K=[]
    for i in range(n+1):
        f=i/n; q=dict(B); w=2*math.pi*f; s,c=math.cos(w-.35),math.sin(w-.35) # s=1: linkes Bein vorn
        for S,ph,v in(('L',f,1),('R',f+.5+hink*.06,-1)): m=1-hink*.45 if S=='R' else 1; q['thigh'+S]=(_per(X['th'],ph)*m+hink*7*(S=='R')-lean*.4,0,(2.5+hink*3*(S=='R'))*v); q['shin'+S]=(max(3,_per(X['kn'],ph)*(1-hink*.4 if S=='R' else 1)),0,0); q['foot'+S]=(_per(X['fu'],ph)+hink*8*(S=='R'),-hink*14*(S=='R'),0)
        z=math.cos(2*w-1.45) # tiefster Punkt kurz nach dem Aufsetzen
        hy=-dreh*s; cs,ss=math.cos(w-.35-lag*6.28),math.sin(w-.35-lag*6.28); sy=dreh*.55*cs; cy=dreh*brust*cs
        for S in 'LR': t=q['thigh'+S]; q['thigh'+S]=(t[0],-hy*bein,t[2])
        q['hips']=(lean*.4+nick*.5*z,hy,roll*math.sin(w+.3)+wank*math.sin(w)); b=B.get('spine',(0,0,0)); q['spine']=(b[0]+lean*.32-nick*.4*z,b[1]+sy,-roll*.7*math.sin(w+.1)+wank*.8*math.sin(w-.7)); b=B.get('chest',(0,0,0)); q['chest']=(b[0]+lean*.28-nick*.6*z,b[1]+cy,-roll*.5*math.sin(w))
        b=B.get('head',(0,0,0)); q['head']=(b[0]-lean*.5+nick*.7*z,b[1]-(hy+sy+cy)*(.9 if not wank else .4),roll*.25*math.sin(w)-wank*1.3*math.sin(w-1.4))
        a=math.cos(w-.35-lag*9); b=B['armL']; q['armL']=(b[0]+armL*a,b[1],b[2]+3*z); b=B['foreL']; q['foreL']=(b[0]+ell*a,b[1],b[2]); b=B['armR']; q['armR']=(b[0]-armR*a,b[1]-4*a,b[2]-3*z); b=B['foreR']; q['foreR']=(b[0]-ell*.6*a+4*z,b[1],b[2]); b=B['handR']; q['handR']=(b[0]+armR*.45*a,b[1],b[2])
        L=B.get('loc',(0,-.03,0)); q['loc']=(seit*math.sin(w+.2),L[1]+.03-tief-bob*z-hink*.035*math.sin(w+.4),0); 
        if quer or wurf:
            v,r=max(0,a),max(0,-a); e=math.cos(w-.35-lag*9-.55)   # Unterarm laeuft dem Oberarm nach
            t=q['armL']; q['armL']=(t[0],t[1]-quer*v,t[2]+quer*.42*r); t=q['armR']; q['armR']=(t[0],t[1]+quer*r,t[2]-quer*.42*v)
            t=q['foreL']; q['foreL']=(t[0]-wurf*e,t[1]-quer*.5*v,t[2]); t=q['foreR']; q['foreR']=(t[0]+wurf*.7*e,t[1]+quer*.5*r,t[2])
        K.append((frames/30*f,q))
    return K
def mal(X,t,k,f=1,off=0): return dict(th=[(p,v*t+off) for p,v in X['th']],kn=[(p,v*k) for p,v in X['kn']],fu=[(p,v*f) for p,v in X['fu']])
def stehen(I,frames=108,n=18,m=1.):
    # Atem und langsame Gewichtsverlagerung, jede Schicht ein wenig versetzt
    K=[]
    for i in range(n+1):
        w=2*math.pi*i/n; a=lambda v,x=0,y=0,z=0:(v[0]+x,v[1]+y,v[2]+z); b=m*math.sin(2*w); b1=m*math.sin(2*w-.5); g=m*math.sin(w); g1=m*math.sin(w-.6); q=dict(I); I={**{k:(0,0,0) for k in('hips','spine','chest','head','footL','footR','thighL','thighR','shinL','shinR','loc')},**I}
        q['hips']=a(I['hips'],.4*b,1.6*g,1.1*g); q['spine']=a(I['spine'],1.0*b,-1.0*g,-1.0*g); q['chest']=a(I['chest'],2.4*b1,-2.2*g1,-.6*g); q['head']=a(I['head'],-1.8*b1,3.5*m*math.sin(w-1.1),.8*g1)
        q['armR']=a(I['armR'],1.6*b1,0,-1.4*b1); q['foreR']=a(I['foreR'],-1.5*b1); q['armL']=a(I['armL'],1.8*b1,0,1.2*b1); q['foreL']=a(I['foreL'],-2.0*b1)
        d=.9*b; q['thighL']=a(I['thighL'],-d-.4*b,0,-1.1*g); q['shinL']=a(I['shinL'],2*d); q['footL']=a(I.get('footL',(0,0,0)),-d); q['thighR']=a(I['thighR'],-d-.4*b,0,-1.1*g); q['shinR']=a(I['shinR'],2*d); q['footR']=a(I['footR'],-d)
        L=I['loc']; q['loc']=(L[0]+.010*g,L[1]-.008-.005*b,L[2]); K.append((frames/30*i/n,q))
    return K
def mir(p):
    q={}
    for k,v in p.items():
        n=k if k in('loc','hips','spine','chest','neck','head') else k[:-1]+('L' if k[-1]=='R' else 'R')
        q[n]=(v[0],-v[1],-v[2]) if k!='loc' else (-v[0],v[1],v[2])
    return q
def hero_clips():
    G=dict(globals()['G'],weaponL=(64,0,0))
    I=G; R=P(G,armR=(-10,0,-16),foreR=(-48,0,0),handR=(70,10,0),armL=(-20,0,10),foreL=(-70,0,0),hips=(0,0,0),chest=(4,0,0),spine=(4,0,0),head=(-6,0,0))
    wu1=P(G,hips=(0,-38,0),spine=(4,-22,0),chest=(4,-34,0),head=(0,72,0),armR=(-50,-30,-34),foreR=(-54,0,0),handR=(74,-46,0),armL=(-66,-40,0),foreL=(-55,-20,0),thighL=(-30,0,4),shinL=(34,0,0),thighR=(16,0,-6),shinR=(16,0,0),loc=(0,-.09,-.04))
    s1=P(G,hips=(8,34,0),spine=(9,18,0),chest=(8,34,0),head=(-10,-62,0),armR=(-82,34,-6),foreR=(-14,0,0),handR=(82,44,0),armL=(-62,20,12),foreL=(-58,0,0),thighL=(-44,0,2),shinL=(44,0,0),thighR=(30,0,-4),shinR=(18,0,0),footR=(-34,0,0),loc=(0,-.13,.10))
    e1=P(s1,hips=(8,46,0),chest=(8,48,0),armR=(-74,58,-4),handR=(76,60,0),head=(-10,-78,0))
    m1=P(s1,hips=(6,0,0),spine=(8,0,0),chest=(6,2,0),head=(-8,0,0),armR=(-80,4,-10),handR=(80,4,0))
    m2=P(m1); s2=P(wu1,armR=(-76,-44,-26),foreR=(-18,0,0),handR=(84,-60,0),thighL=(-20,0,4),loc=(0,-.10,.16))
    up=P(G,hips=(-6,-8,0),spine=(-10,-8,0),chest=(-14,-8,0),head=(14,12,0),armR=(-168,0,-10),foreR=(-38,0,0),handR=(34,0,0),armL=(-150,0,6),foreL=(-50,0,0),thighL=(-46,0,2),shinL=(60,0,0),loc=(0,.02,.04))
    dn=P(G,hips=(20,4,0),spine=(18,6,0),chest=(20,8,0),head=(-34,-10,0),armR=(-62,4,-6),foreR=(-12,0,0),handR=(66,0,0),armL=(-66,0,10),foreL=(-30,0,0),thighL=(-62,0,2),shinL=(58,0,0),footL=(-14,0,0),thighR=(26,0,-4),shinR=(30,0,0),footR=(-36,0,0),loc=(0,-.24,.22))
    th0=P(G,hips=(0,-44,0),spine=(2,-20,0),chest=(4,-24,0),head=(-2,74,0),armR=(24,0,-24),foreR=(-74,0,0),handR=(56,84,0),armL=(-58,-20,0),foreL=(-50,0,0),thighL=(-26,0,3),shinL=(36,0,0),loc=(0,-.13,-.08))
    th1=P(G,hips=(12,24,0),spine=(12,14,0),chest=(12,22,0),head=(-20,-44,0),armR=(-76,-30,-4),foreR=(-6,0,0),handR=(76,-20,0),armL=(-40,0,24),foreL=(-60,0,0),thighL=(-62,0,2),shinL=(50,0,0),thighR=(38,0,-4),shinR=(14,0,0),footR=(-40,0,0),loc=(0,-.24,.34))
    T=lambda a:P(R,spine=(44,0,0),chest=(34,0,0),head=(30,0,0),hips=(a,0,0),thighL=(-112,0,4),shinL=(118,0,0),thighR=(-104,0,-4),shinR=(122,0,0),armL=(-62,0,10),foreL=(-96,0,0),armR=(-52,0,-10),foreR=(-70,0,0),handR=(40,60,0),loc=(0,-.52,0))
    kn=P(R,hips=(4,0,0),spine=(14,0,0),chest=(10,0,0),head=(22,0,0),thighL=(-88,0,4),shinL=(92,0,0),footL=(-4,0,0),thighR=(4,0,-4),shinR=(94,0,0),footR=(20,0,0),armR=(-52,0,-10),foreR=(-54,0,0),handR=(14,0,0),armL=(-52,0,-4),foreL=(-50,0,0),loc=(0,-.47,0))
    drink=P(R,head=(-22,0,0),armL=(-92,0,-22),foreL=(-104,0,0),chest=(-6,0,0),thighL=(-14,0,4),shinL=(18,0,0))
    ring0=P(up,armR=(-160,0,-6),handR=(-26,0,0)); ring1=P(kn,spine=(22,0,0),chest=(18,0,0),armR=(-66,0,-4),foreR=(-20,0,0),handR=(116,0,0),armL=(-66,0,4),foreL=(-24,0,0),head=(-10,0,0))
    hit=P(G,hips=(-6,14,0),spine=(-14,10,0),chest=(-16,14,0),head=(18,0,0),armL=(-20,0,36),foreL=(-40,0,0),armR=(-10,0,-34),loc=(0,-.07,-.12))
    st=P(G,hips=(10,0,0),spine=(28,0,0),chest=(24,0,0),head=(24,0,0),armL=(-14,0,20),foreL=(-24,0,0),armR=(-14,0,-20),foreR=(-20,0,0),handR=(20,0,0),thighL=(-46,0,6),shinL=(64,0,0),thighR=(-8,0,-6),shinR=(48,0,0),loc=(0,-.24,0))
    dd=P(st,hips=(76,0,0),spine=(8,0,0),chest=(4,0,0),head=(-14,30,0),thighL=(4,0,8),shinL=(12,0,0),thighR=(10,0,-8),shinR=(6,0,0),footL=(50,0,0),footR=(50,0,0),armL=(-130,0,24),foreL=(-30,0,0),armR=(-100,0,-40),foreR=(-20,0,0),handR=(60,0,0),loc=(0,-.86,.35))
    I2=P(I,spine=(6,-6,0),chest=(7,-10,0),head=(-7,24,0),armR=(-30,0,-15),loc=(0,-.042,0))
    C=dict(idle=stehen(I),walk=gang(P(G,hips=(0,0,0),spine=(4,-4,0),chest=(4,-4,0),head=(-6,8,0)),GEHEN,20,30,5,.014,.045,10,4.0,.024,22,13,-7,1.6,brust=1.45,bein=.75,quer=7,wurf=5),run=gang(P(R,foreL=(-80,0,0),foreR=(-62,0,0),armR=(-8,0,-18)),LAUF,18,18,14,.038,.075,17,6.0,.020,50,38,-10,3.0,brust=1.75,bein=.8,quer=16,wurf=17),sprint=gang(P(R,foreL=(-88,0,0),foreR=(-58,0,0),armR=(6,0,-20),handR=(80,12,0)),SPRINT,16,16,26,.046,.095,20,6.0,.015,64,48,-12,3.4,brust=1.75,bein=.8,quer=18,wurf=20),
      l1=[(0,I),(.24,wu1),(.33,m1),(.42,s1),(.56,e1),(.85,I)],l2=[(0,e1),(.18,P(e1,armR=(-60,62,-4),loc=(0,-.08,.04))),(.29,m2),(.38,s2),(.52,s2),(.82,I)],l3=[(0,s2),(.28,up),(.42,dn),(.62,dn),(1.0,I)],
      heavy=[(0,I),(.42,th0),(.56,th1),(.8,th1),(1.15,I)],charge=[(0,I),(.42,th0),(1.4,P(th0,loc=(0,-.17,-.1)))],roll=[(0,P(R,spine=(30,0,0),loc=(0,-.2,0),thighL=(-60,0,0),shinL=(70,0,0),thighR=(-20,0,0),shinR=(60,0,0))),(.12,T(70)),(.24,T(180)),(.36,T(290)),(.46,T(356)),(.62,P(R,hips=(360,0,0),spine=(18,0,0),loc=(0,-.14,0),thighL=(-46,0,0),shinL=(60,0,0)))],
      heal=[(0,R),(.35,drink),(.9,P(drink,head=(-30,0,0))),(1.25,R)],bell=[(0,I),(.45,ring0),(.62,ring1),(.95,ring1),(1.3,I)],hit=[(0,I),(.09,hit),(.2,hit),(.45,I)],stagger=[(0,hit),(.35,st),(1.3,P(st,spine=(32,0,0))),(1.7,I)],death=[(0,hit),(.45,kn),(.9,P(kn,spine=(34,0,0),chest=(26,0,0),head=(30,0,0))),(1.35,dd),(1.4,dd)],rest=[(0,R),(.7,kn),(2.4,P(kn,spine=(17,0,0)))],crit=[(0,I),(.25,th0),(.4,th1),(.95,th1),(1.15,wu1),(1.35,s1),(1.7,I)])
    Z=lambda p,**k:P(p,weaponL=(0,0,0),**k)
    both=lambda p:Z(p,armL=(p['armR'][0],-p['armR'][1],-p['armR'][2]),foreL=p['foreR'],handL=(p['handR'][0],-p['handR'][1],-p['handR'][2]))
    Mw,Mm,Ms,Me=[Z(mir(q)) for q in(wu1,m1,s1,e1)]; uB,dB=both(up),both(dn)
    C['d1']=[(0,I),(.10,wu1),(.17,m1),(.23,s1),(.32,e1),(.58,I)]; C['d2']=[(0,e1),(.10,Mw),(.17,Mm),(.23,Ms),(.32,Me),(.58,I)]; C['d3']=[(0,Me),(.15,uB),(.26,dB),(.44,dB),(.80,I)]
    C['dheavy']=[(0,I),(.42,uB),(.55,dB),(.80,dB),(1.12,I)]; C['dcharge']=[(0,I),(.42,uB),(1.4,P(uB,loc=(0,-.05,-.05)))]
    A=Z(P(G,hips=(8,0,0),spine=(10,0,0),chest=(8,0,0),head=(-14,0,0),armR=(-12,-20,-84),foreR=(-8,0,0),handR=(4,0,0),armL=(-12,20,84),foreL=(-8,0,0),handL=(4,0,0),thighL=(-34,0,8),shinL=(44,0,0),thighR=(-6,0,-8),shinR=(38,0,0),loc=(0,-.14,0)))
    S=[(0,I),(.12,P(A,root=(0,-20,0)))]+[(.12+.055*k,P(A,root=(0,-20+61.7*k,0))) for k in range(1,13)]+[(1.05,P(I,root=(0,720,0)))]; C['dspin']=S
    wH=P(wu1,loc=(0,-.13,-.08),thighL=(-38,0,4),shinL=(46,0,0)); d2=P(dn,loc=(0,-.28,.26))
    C['h1']=[(0,I),(.38,wH),(.50,m1),(.62,s1),(.86,e1),(1.3,I)]; C['h2']=[(0,e1),(.36,P(e1,armR=(-60,62,-4),loc=(0,-.13,.04))),(.50,m2),(.62,s2),(.86,s2),(1.3,I)]; C['h3']=[(0,s2),(.44,up),(.58,d2),(.95,d2),(1.45,I)]
    # Sprung, Fluegelschlag, Luftschritt, Fall, Landung
    ab=P(R,hips=(10,0,0),spine=(12,0,0),chest=(8,0,0),head=(-18,0,0),thighL=(-52,0,3),shinL=(78,0,0),footL=(-20,0,0),thighR=(-20,0,-3),shinR=(66,0,0),footR=(-26,0,0),armL=(24,0,18),foreL=(-40,0,0),armR=(4,0,-22),foreR=(-46,0,0),loc=(0,-.20,0))
    auf=P(R,hips=(4,0,0),spine=(-2,-6,0),chest=(-4,-8,0),head=(-6,12,0),thighL=(-74,0,4),shinL=(82,0,0),footL=(24,0,0),thighR=(16,0,-4),shinR=(26,0,0),footR=(34,0,0),armL=(-64,0,46),foreL=(-34,0,0),armR=(-6,0,-46),foreR=(-38,0,0),handR=(58,0,0),loc=(0,.02,0))
    fl0=P(auf,hips=(6,0,0),spine=(-8,0,0),chest=(-14,0,0),head=(6,0,0),armL=(-24,0,118),foreL=(-14,0,0),armR=(-24,0,-112),foreR=(-16,0,0),handR=(30,0,0),thighL=(-46,0,5),shinL=(74,0,0),thighR=(-24,0,-5),shinR=(70,0,0),loc=(0,.0,0))
    fl1=P(auf,hips=(-4,0,0),spine=(4,0,0),chest=(4,0,0),head=(-14,0,0),armL=(16,0,34),foreL=(-16,0,0),armR=(16,0,-34),foreR=(-18,0,0),handR=(54,0,0),thighL=(-6,0,3),shinL=(22,0,0),footL=(44,0,0),thighR=(16,0,-3),shinR=(20,0,0),footR=(46,0,0),loc=(0,.05,0))
    da=P(R,hips=(52,0,0),spine=(6,0,0),chest=(4,0,0),head=(-52,0,0),armL=(38,0,20),foreL=(-10,0,0),armR=(34,0,-22),foreR=(-14,0,0),handR=(30,0,0),thighL=(-26,0,2),shinL=(30,0,0),footL=(46,0,0),thighR=(22,0,-2),shinR=(12,0,0),footR=(48,0,0),loc=(0,.06,0))
    fa=P(R,hips=(4,0,0),spine=(6,0,0),chest=(4,0,0),head=(14,0,0),armL=(-34,0,66),foreL=(-32,0,0),armR=(-14,0,-58),foreR=(-34,0,0),handR=(48,0,0),thighL=(-44,0,6),shinL=(52,0,0),footL=(20,0,0),thighR=(-6,0,-6),shinR=(42,0,0),footR=(26,0,0),loc=(0,0,0))
    fa2=P(fa,armL=(-30,0,74),armR=(-10,0,-64),thighL=(-38,0,6),shinL=(46,0,0),thighR=(-10,0,-6),shinR=(48,0,0))
    la=P(R,hips=(12,0,0),spine=(18,0,0),chest=(10,0,0),head=(-16,0,0),thighL=(-78,0,6),shinL=(98,0,0),footL=(-22,0,0),thighR=(-34,0,-6),shinR=(92,0,0),footR=(-30,0,0),armL=(-20,0,34),foreL=(-30,0,0),armR=(-8,0,-34),foreR=(-36,0,0),loc=(0,-.32,0))
    C['jup']=[(0,ab),(.10,auf),(.34,auf),(.5,P(auf,thighL=(-58,0,4),shinL=(70,0,0)))]; C['flug']=[(0,fl0),(.07,fl0),(.22,fl1),(.42,P(auf,thighL=(-40,0,4),shinL=(56,0,0)))]
    C['dart']=[(0,auf),(.06,da),(.20,da),(.34,fa)]; C['fall']=[(0,fa),(.35,fa2),(.7,fa)]; C['lande']=[(0,P(fa,loc=(0,-.08,0))),(.07,la),(.14,la),(.40,I)]
    # Glockenstrang: einhaendig, weites Ausholen, kurzer Ruck aus dem Handgelenk, linke Hand haelt die Balance
    L=dict(armL=(-24,0,52),foreL=(-46,0,0),handL=(0,0,0)); W0=Z(P(G,hips=(2,-30,0),spine=(-4,-16,0),chest=(-6,-26,0),head=(4,62,0),armR=(-104,-46,-62),foreR=(-82,0,0),handR=(20,-20,0),thighL=(-32,0,4),shinL=(34,0,0),thighR=(18,0,-6),shinR=(20,0,0),loc=(0,-.09,-.07),**L))
    W1=Z(P(G,hips=(10,30,0),spine=(10,14,0),chest=(10,26,0),head=(-14,-56,0),armR=(-88,6,-6),foreR=(-6,0,0),handR=(74,6,0),thighL=(-52,0,2),shinL=(50,0,0),thighR=(32,0,-4),shinR=(18,0,0),footR=(-36,0,0),loc=(0,-.16,.16),armL=(18,0,44),foreL=(-40,0,0))); W1b=P(W1,armR=(-70,30,-2),handR=(58,20,0))
    X0=Z(P(G,hips=(4,40,0),spine=(4,18,0),chest=(4,34,0),head=(-4,-78,0),armR=(-92,66,-8),foreR=(-70,0,0),handR=(50,40,0),thighL=(-42,0,3),shinL=(44,0,0),loc=(0,-.12,.04),**L)); X1=Z(P(G,hips=(8,-26,0),spine=(8,-14,0),chest=(8,-24,0),head=(-12,56,0),armR=(-84,-34,-22),foreR=(-6,0,0),handR=(76,-24,0),thighL=(-46,0,3),shinL=(46,0,0),thighR=(26,0,-4),shinR=(20,0,0),footR=(-30,0,0),loc=(0,-.14,.14),armL=(-40,0,40),foreL=(-60,0,0)))
    Y0=Z(P(up,armR=(-176,0,-16),foreR=(-66,0,0),handR=(-10,0,0),**L)); Y1=Z(P(dn,armR=(-78,4,-4),foreR=(-4,0,0),handR=(74,0,0),armL=(24,0,40),foreL=(-30,0,0),loc=(0,-.20,.24)))
    C['w1']=[(0,I),(.13,W0),(.20,W0),(.27,W1),(.38,W1b),(.72,I)]; C['w2']=[(0,W1b),(.13,X0),(.20,X0),(.27,X1),(.38,X1),(.72,I)]; C['w3']=[(0,X1),(.17,Y0),(.25,Y0),(.33,Y1),(.52,Y1),(.92,I)]
    zr=Z(P(W0,hips=(-4,-40,0),spine=(-8,-18,0),chest=(-10,-28,0),head=(6,78,0),loc=(0,-.13,-.12))); C['wcharge']=[(0,I),(.42,zr),(1.4,P(zr,loc=(0,-.17,-.14)))]; C['wheavy']=[(0,I),(.42,zr),(.53,W1),(.68,W1),(.80,P(W0,loc=(0,-.13,-.14),hips=(-6,-20,0))),(1.0,P(W0,loc=(0,-.10,-.10))),(1.3,I)]
    kr=[Z(P(G,hips=(2,10*math.sin(q),0),spine=(-4,0,0),chest=(-6,0,0),head=(0,10,0),armR=(-170+16*math.cos(q),0,-14+20*math.sin(q)),foreR=(-14,0,0),handR=(-20+14*math.cos(q),0,18*math.sin(q)),armL=(-10,0,64),foreL=(-30,0,0),thighL=(-30,0,8),shinL=(38,0,0),thighR=(-4,0,-8),shinR=(34,0,0),loc=(0,-.11,0))) for q in np.linspace(0,6*math.pi,19)]
    C['wspin']=[(0,I)]+[(.14+.05*k,q) for k,q in enumerate(kr)]+[(1.35,I)]
    # Haengen an der Peitsche: rechter Arm gestreckt nach oben, Beine angezogen, dann nach vorn geworfen
    H0=Z(P(G,hips=(16,0,0),spine=(-6,0,0),chest=(-10,6,0),head=(-12,0,0),armR=(-176,0,-10),foreR=(-8,0,0),handR=(-30,0,0),armL=(-20,0,48),foreL=(-46,0,0),thighL=(-26,0,4),shinL=(62,0,0),thighR=(8,0,-4),shinR=(70,0,0),footR=(20,0,0))); H1=Z(P(H0,hips=(-26,0,0),chest=(-4,-6,0),head=(6,0,0),armL=(26,0,56),foreL=(-24,0,0),thighL=(-58,0,4),shinL=(26,0,0),thighR=(-34,0,-4),shinR=(40,0,0)))
    C['haken']=[(0,H0),(.30,H0),(.62,H1),(.95,H1)]
    C['hheavy']=[(0,I),(.42,up),(.56,d2),(.98,d2),(1.4,I)]; C['hcharge']=[(0,I),(.42,up),(1.4,P(up,loc=(0,-.06,-.05)))]; C['hart']=[(0,I),(.50,up),(.64,d2),(1.05,d2),(1.45,I)]
    return C
def foe_clips(B,heavy=False,boss=False,art=None):
    art=art or('schreiten' if boss else 'stampfen' if heavy else 'gleiten' if B.get('loc',(0,0,0))[1]>.05 else 'torkeln')
    if art=='torkeln': # Wiedergaenger: ein Bein schleppt nach, der Oberkoerper pendelt, die Arme greifen beim Rennen vor
        wk=gang(B,mal(GEHEN,.9,1.1),20,34,4,.014,.05,7,3,.03,10,12,-5,2.5,.12,1.,5); rn=gang(P(B,armL=(-52,0,8),foreL=(-34,0,0),armR=(-44,0,-10),foreR=(-36,0,0),head=(-30,0,0)),mal(LAUF,.9,.85),20,20,20,.035,.08,11,4,.02,20,16,-14,4,.10,.55,6); idl=stehen(B,96,18,2.2)
    elif art=='stampfen': # Gepanzerte: schwerer Tritt, breite Hueften, jeder Schritt geht durch den ganzen Koerper
        wk=gang(B,mal(GEHEN,.95,.95),20,40,4,.024,.05,8,4.5,.03,12,7,-6,3.2,.07); rn=gang(P(B,armL=(-30,0,16)),mal(LAUF,.82,.72),20,24,15,.042,.075,11,5,.026,26,14,-14,4.5,.07); idl=stehen(B,108,18,1.3)
    elif art=='gleiten': # Lichterfrauen: kaum Schritte, der Koerper wiegt wie im Wasser
        X=mal(GEHEN,.30,.45,.6,9); wk=gang(B,X,20,46,5,.022,0,3,1.5,.02,6,5,-6,2,.14,0,2.5); rn=gang(B,mal(GEHEN,.35,.7,.8,14),20,34,17,.026,0,4,2,.02,9,8,-9,2.5,.14,0,3); idl=stehen(P(B,loc=(0,B['loc'][1]+.01,0)),108,18,2.4)
    else: # Bosse schreiten: lange, ruhige Schritte, Brust voraus
        wk=gang(B,mal(GEHEN,1.05,.95),20,40,3,.018,.045,9,2.4,.02,10,6,-6,2,.08); rn=gang(P(B,armL=(-34,0,26)),mal(LAUF,.85,.72),20,24,17,.034,.075,10,3,.016,22,12,-12,3,.07); idl=stehen(B,120,20,1.5)
    k=1.5 if heavy else 1.
    over=P(B,hips=(-6,-10,0),spine=(-10,-8,0),chest=(-12,-10,0),head=(8,14,0),armR=(-164,0,-14),foreR=(-46,0,0),handR=(30,0,0),armL=(-140 if heavy else -40,0,14),foreL=(-60,0,0),thighL=(-34,0,2),shinL=(40,0,0))
    slam=P(B,hips=(22,6,0),spine=(22,8,0),chest=(20,8,0),head=(-36,-10,0),armR=(-58,0,-6),foreR=(-12,0,0),handR=(62,0,0),armL=(-58 if heavy else 20,0,14),foreL=(-30,0,0),thighL=(-58,0,2),shinL=(56,0,0),thighR=(24,0,-4),shinR=(28,0,0),footR=(-34,0,0),loc=(0,-.22,.26))
    wl=P(B,hips=(2,-44,0),spine=(6,-24,0),chest=(4,-34,0),head=(-4,84,0),armR=(-56,-40,-36),foreR=(-40,0,0),handR=(72,-46,0),armL=(-50,-20,10),foreL=(-60,0,0),thighL=(-26,0,4),shinL=(30,0,0),loc=(0,-.09,-.06))
    mid=P(B,hips=(8,0,0),spine=(10,0,0),chest=(8,0,0),head=(-16,0,0),armR=(-82,0,-8),foreR=(-10,0,0),handR=(84,0,0),armL=(-50,0,20),thighL=(-40,0,2),shinL=(38,0,0),loc=(0,-.13,.12))
    wr=P(mid,hips=(10,44,0),spine=(10,22,0),chest=(8,40,0),head=(-14,-76,0),armR=(-78,50,-4),handR=(80,54,0),loc=(0,-.15,.2))
    pull=P(B,hips=(0,-44,0),spine=(4,-18,0),chest=(4,-20,0),head=(-4,70,0),armR=(26,0,-24),foreR=(-78,0,0),handR=(58,82,0),armL=(-60,-20,4),foreL=(-46,0,0),loc=(0,-.13,-.12))
    stab=P(slam,hips=(12,26,0),spine=(14,14,0),chest=(12,22,0),head=(-22,-48,0),armR=(-78,-32,-4),foreR=(-4,0,0),handR=(80,-22,0),armL=(0,0,34),loc=(0,-.22,.4))
    hit=P(B,hips=(-8,16,0),spine=(-16,12,0),chest=(-18,14,0),head=(20,0,0),armL=(-10,0,40),armR=(-6,0,-36),loc=(0,-.06,-.12))
    st=P(B,hips=(8,0,0),spine=(30,0,0),chest=(26,0,0),head=(28,0,0),armL=(-20,0,10),foreL=(-14,0,0),armR=(-20,0,-10),foreR=(-14,0,0),handR=(30,0,0),thighL=(-88,0,8),shinL=(94,0,0),footL=(-4,0,0),thighR=(2,0,-8),shinR=(96,0,0),footR=(20,0,0),loc=(0,-.47,0))
    dd=P(st,hips=(-82,0,0),spine=(4,0,0),chest=(-4,0,0),head=(-20,34,0),thighL=(-10,0,14),shinL=(22,0,0),thighR=(4,0,-10),shinR=(10,0,0),footL=(30,0,0),footR=(30,0,0),armL=(-20,0,70),foreL=(-20,0,0),armR=(-30,0,-60),foreR=(-20,0,0),loc=(0,-.84,-.3))
    cast=P(B,hips=(0,0,0),spine=(-8,0,0),chest=(-14,0,0),head=(4,0,0),armR=(-150,0,26),foreR=(-20,0,0),handR=(60,0,0),armL=(-150,0,-30),foreL=(-20,0,0),loc=(0,.02,0))
    rel=P(B,spine=(16,0,0),chest=(16,0,0),head=(-20,0,0),armR=(-86,0,-10),foreR=(-10,0,0),handR=(50,0,0),armL=(-86,0,12),foreL=(-8,0,0),loc=(0,-.05,.06))
    B2=P(B,chest=(B['chest'][0]+4,)+tuple(B['chest'][1:]),loc=(0,B['loc'][1]-.015,0))
    C=dict(idle=idl,walk=wk,run=rn,
     over=[(0,B),(.5*k,over),(.62*k,over),(.62*k+.14,slam),(.62*k+.5,slam),(.62*k+1.0,B)],sweep=[(0,B),(.46*k,wl),(.54*k,wl),(.54*k+.09,mid),(.54*k+.18,wr),(.54*k+.45,wr),(.54*k+.95,B)],
     combo=[(0,B),(.42*k,wl),(.42*k+.09,mid),(.42*k+.18,wr),(.42*k+.45,P(wr,loc=(0,-.09,.1))),(.42*k+.54,mid),(.42*k+.63,P(wl,loc=(0,-.12,.2))),(.42*k+1.0,over),(.42*k+1.14,slam),(.42*k+1.5,slam),(.42*k+2.0,B)],
     stab=[(0,B),(.55*k,pull),(.55*k+.12,stab),(.55*k+.42,stab),(.55*k+.9,B)],cast=[(0,B),(.7,cast),(1.1,cast),(1.25,rel),(1.6,rel),(2.0,B)],
     hit=[(0,B),(.09,hit),(.2,hit),(.5,B)],stagger=[(0,hit),(.4,st),(2.4,P(st,spine=(34,0,0))),(2.9,B)],death=[(0,hit),(.45,st),(.8,P(st,spine=(-10,0,0),chest=(-14,0,0))),(1.3,dd),(1.35,dd)])
    if boss:
        S=[(0,B),(.6,wl)]
        for i in range(9): q=dict(mid); q['root']=(0,45*i,0); S.append((.75+.09*i,q))
        for i in range(1,9): q=dict(mid); q['root']=(0,360+45*i,0); S.append((1.47+.09*i,q))
        q=dict(wr); q['root']=(0,720,0); S.append((2.5,q)); q=dict(B); q['root']=(0,720,0); S.append((3.0,q)); C['spin']=S
        j=P(over,thighL=(-80,0,4),shinL=(100,0,0),thighR=(-50,0,-4),shinR=(90,0,0),loc=(0,.1,0)); C['leap']=[(0,B),(.45,P(st,loc=(0,-.36,0))),(.65,j),(1.15,j),(1.3,slam),(1.85,slam),(2.4,B)]
        C['roar']=[(0,B),(.7,P(st,loc=(0,-.4,0))),(1.4,P(cast,head=(-30,0,0))),(2.7,P(cast,head=(-34,0,0),chest=(-18,0,0))),(3.3,B)]
    return C
KB=dict(hips=(0,-14,0),spine=(4,-6,0),chest=(6,-8,0),head=(-8,26,0),armR=(-26,0,-18),foreR=(-58,0,0),handR=(44,14,0),armL=(-46,0,12),foreL=(-56,-20,0),thighL=(-18,0,5),shinL=(20,0,0),thighR=(10,0,-7),shinR=(16,0,0),footR=(-22,0,0),loc=(0,-.04,0))
WB=dict(spine=(6,0,0),chest=(6,0,0),head=(-4,0,0),armR=(-34,0,-16),foreR=(-52,0,0),handR=(2,0,0),armL=(-40,0,14),foreL=(-60,0,0),loc=(0,.12,0))
BB=dict(hips=(0,-8,0),spine=(8,-4,0),chest=(8,-6,0),head=(-14,16,0),armR=(-30,0,-24),foreR=(-50,0,0),handR=(8,0,0),armL=(-26,0,24),foreL=(-70,0,0),thighL=(-14,0,4),shinL=(16,0,0),thighR=(8,0,-5),shinR=(12,0,0),footR=(-18,0,0),loc=(0,-.03,0))
def export(name,J,g,clips):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=30
    conv=lambda p:(p[0],-p[2],p[1])
    ad=bpy.data.armatures.new(name); ao=bpy.data.objects.new(name,ad); sc.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,h) in J.items():
        b=ad.edit_bones.new(n); b.head=conv(h); b.tail=Vector(conv(h))+Vector((0,0,.08)); b.roll=0; b.use_deform=True
        if p: b.parent=ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    me=bpy.data.meshes.new(name+'M'); me.from_pydata([conv(p) for p in g.v],[],g.f); used=sorted(set(g.m))
    for m in used:
        c,mt,ro=MATS[m]; x=bpy.data.materials.new(m); x.use_nodes=True; x.use_backface_culling=False; B=x.node_tree.nodes['Principled BSDF']; B.inputs['Base Color'].default_value=(*c,1);B.inputs['Metallic'].default_value=mt;B.inputs['Roughness'].default_value=ro
        if m in('glow','blue'): B.inputs['Emission Color'].default_value=(*c,1);B.inputs['Emission Strength'].default_value=4
        me.materials.append(x)
    me.polygons.foreach_set('material_index',[used.index(m) for m in g.m]); me.polygons.foreach_set('use_smooth',g.sm)
    uv=me.uv_layers.new(name='UVMap'); li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); uv.data.foreach_set('uv',np.array(g.uv)[li].ravel())
    o=bpy.data.objects.new(name+'M',me); sc.collection.objects.link(o); o.parent=ao; vg={n:o.vertex_groups.new(name=n) for n in J}
    for i,w in enumerate(g.w):
        for b,x in w.items():
            if x>.002: vg[b].add([i],x,'REPLACE')
    md=o.modifiers.new('a','ARMATURE'); md.object=ao
    for b in ao.pose.bones: b.rotation_mode='XYZ'
    ao.animation_data_create()
    for cn,K in clips.items():
        a=bpy.data.actions.new(cn); a.use_fake_user=True; ao.animation_data.action=a
        for t,p in K:
            f=t*30
            for n in J:
                if n.startswith('cape') : continue
                pb=ao.pose.bones[n]; pb.rotation_euler=[math.radians(v) for v in p.get(n,(0,0,0))]; pb.keyframe_insert('rotation_euler',frame=f)
            L=p.get('loc',(0,0,0)); pb=ao.pose.bones['hips']; pb.location=L; pb.keyframe_insert('location',frame=f)
    for cn,K in clips.items():
        if len(K)<15 or cn not in('idle','walk','run','sprint'): continue
        A=bpy.data.actions[cn]
        for fc in [fc for l in A.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]:
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    bpy.ops.export_scene.gltf(filepath=OUT+name+'.glb',export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_optimize_animation_size=True,export_skins=True,export_materials='EXPORT',export_yup=True)
    bpy.ops.wm.save_as_mainfile(filepath='/home/claude/game/blend/'+name+'.blend')
    print('##',name,len(g.v),len(clips))
if __name__=='__main__' and 'hero' in sys.argv: export('hero',*hero(),hero_clips())
elif __name__=='__main__':
    export('hero',*hero(),hero_clips()); export('ghoul',*ghoul(),foe_clips(E)); export('knight',*knight(),foe_clips(KB,True)); export('wraith',*wraith(),foe_clips(WB)); export('boss',*boss(),foe_clips(BB,True,True))
