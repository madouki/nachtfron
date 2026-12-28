# Glasturm: Wendeltreppe um eine Kristallsaeule, ringsum riesige Buntglasfenster. Vorbild ist der Glasturm aus nacht/remastered (eigenes Projekt).
# Bauhelfer und Backen kommen aus level2.py. Die Bogenstuecke in WEG liest auch das Spiel (glasturm.json, Bodenart 's')
_s=open('/home/claude/game/blend/level2.py').read(); _pre=_s[:_s.index('# ---------- Schachtgrund')]; _post=_s[_s.index('# ===================== Blender'):]
exec(_pre)
Z.clear(); COL.clear(); CYL.clear(); FLO.clear(); LIT.clear(); FLAME.clear()
zone='glas'; TZ=-660.; RW=13.6; R0_,R1_=7.6,12.2; RM=9.9; TOP=36.; HF=12.6; g2r=math.radians
def P(a,r,y): t=g2r(a); return (r*math.sin(t),y,TZ+r*math.cos(t))
# Bogenstuecke: von Winkel, bis Winkel, Hoehe unten, Hoehe oben
WEG=[(18,100,0,4.5),(100,150,4.5,4.5),(150,230,4.5,9),(230,290,9,9),(290,370,9,13.5),(370,420,13.5,13.5),(447,480,13.5,13.5),(480,560,13.5,18),(560,620,18,18),(620,700,18,22.5),(700,750,22.5,22.5),(785,820,22.5,22.5),(820,900,22.5,27),(900,960,27,27),(960,1040,27,31.5),(1040,1080,31.5,31.5),(1080,1160,31.5,36),(1160,1236,36,36)]
for a0,a1,y0,y1 in WEG: FLO.append(['s',0,TZ,R0_,R1_,a0,a1,y0,y1])
FLO.append(['c',0,TZ,RW-.2,0.]); FLO.append(['c',0,TZ,5.0,TOP]); FLO.append(['s',0,TZ,4.8,7.7,1172,1196,TOP,TOP])
def bogen(mat,a0,a1,r0,r1,yu,yo,st=5.,seiten='oiua',glatt=False):   # Ringstueck: Hoehen als Funktion des Winkels
    n=max(1,round((a1-a0)/st)); V=[]; F=[]
    for i in range(n+1):
        a=a0+(a1-a0)*i/n; V+=[P(a,r0,yo(a)),P(a,r1,yo(a)),P(a,r1,yu(a)),P(a,r0,yu(a))]
    for i in range(n):
        j=4*i
        if 'o' in seiten: F.append((j,j+1,j+5,j+4))
        if 'a' in seiten: F.append((j+1,j+2,j+6,j+5))
        if 'u' in seiten: F.append((j+2,j+3,j+7,j+6))
        if 'i' in seiten: F.append((j+3,j,j+4,j+7))
    F+=[(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)]; G().add(V,F,mat,smooth=glatt)
# Feinere Ringe fuer die Laufflaeche, sonst hat das gebackene Licht zu wenig Punkte
def podest(a0,a1,y,r0=R0_,r1=R1_):
    n=max(2,round((a1-a0)/5)); m=5; V=[P(a0+(a1-a0)*i/n,r0+(r1-r0)*j/m,y) for i in range(n+1) for j in range(m+1)]; G().add(V,[(i*(m+1)+j,i*(m+1)+j+1,(i+1)*(m+1)+j+1,(i+1)*(m+1)+j) for i in range(n) for j in range(m)],'floor',smooth=True)
    bogen('stone',a0,a1,r0-.12,r1+.12,lambda a:y-.55,lambda a:y-.012,5,'iua'); bogen('stone',a0,a1,r0-.22,r0+.06,lambda a:y-.20,lambda a:y+.02,5); bogen('stone',a0,a1,r1-.06,r1+.22,lambda a:y-.20,lambda a:y+.02,5)
    for a in np.arange(a0+4,a1-1,(a1-a0-8)/max(1,round((a1-a0-8)/24))+1e-6): konsol(a,y)
def konsol(a,y):   # Bogentraeger von der Wand unter die Bahn
    tub('stone',[P(a,RW,y-4.2),P(a,RW-.9,y-2.6),P(a,RW-2.6,y-1.4),P(a,R0_+1.4,y-.65)],[.30,.26,.22,.18],6); ball(G(),P(a,RW-.1,y-4.3),.34,'stone',None,8,5); tub('gold',[P(a,RW-.9,y-2.45),P(a,RW-2.6,y-1.24),P(a,R0_+1.4,y-.50)],.035,4)
def gelaender(a0,a1,h,r,aus=()):   # Bruestung: Messinglauf, Eisenstaebe mit Kugeln
    A=np.linspace(a0,a1,max(2,round((a1-a0)/6))+1); tub('gold',[P(a,r,h(a)+.96) for a in A],.055,6); tub('iron',[P(a,r,h(a)+.14) for a in A],.03,4)
    for a in np.arange(a0+1.5,a1,3.2): tub('iron',[P(a,r,h(a)),P(a,r,h(a)+.94)],.020,4)
    for a in np.arange(a0,a1+.1,(a1-a0)/max(1,round((a1-a0)/20))): lathe('stone',*[P(a,r,0)[k] for k in(0,2)],[(0,.15),(.12,.16),(.2,.09),(1.0,.08),(1.08,.15),(1.16,.13)],8,y=h(a)); ball(G(),P(a,r,h(a)+1.25),.10,'gold',None,8,5)
for q,(a0,a1,y0,y1) in enumerate(WEG):
    h=lambda a,a0=a0,a1=a1,y0=y0,y1=y1:y0+(y1-y0)*(a-a0)/(a1-a0)
    if y0==y1: podest(a0,a1,y0)
    else:
        n=round((y1-y0)/.1875)   # Stufen
        for i in range(n):
            b0,b1=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; y=y0+(y1-y0)*(i+1)/n; V=[P(b,r,y) for b in(b0-.35,b1) for r in(R0_,(R0_+R1_)/2,R1_)]+[P(b0-.35,r,y-(y1-y0)/n-.02) for r in(R0_,(R0_+R1_)/2,R1_)]; G().add(V,[(0,1,4,3),(1,2,5,4),(6,7,1,0),(7,8,2,1)],'floor',smooth=False)
        bogen('stone',a0,a1,R0_-.10,R1_+.10,lambda a:h(a)-.75,lambda a:h(a)-.06,5,'iua'); bogen('stone',a0,a1,R0_-.24,R0_+.05,lambda a:h(a)-.22,lambda a:h(a)+.16,5); bogen('stone',a0,a1,R1_-.05,R1_+.24,lambda a:h(a)-.22,lambda a:h(a)+.16,5)
        for a in(a0+16,(a0+a1)/2,a1-16): konsol(a,h(a)-.1)
    if y0==y1==TOP: gelaender(a0+1,1171,h,R0_-.02); gelaender(1197,a1-1,h,R0_-.02)
    else: gelaender(a0+(1 if y0==y1 else 0),a1-(1 if y0==y1 else 0),h,R0_-.02)
    gelaender(a0+(1 if y0==y1 else 0),a1-(1 if y0==y1 else 0),h,R1_+.02)
# Laeufer in der Mitte der Bahn
for a0,a1,y0,y1 in WEG:
    if y0==y1: n=max(2,round((a1-a0)/4)); V=[P(a0+(a1-a0)*i/n,r,y0+.018) for i in range(n+1) for r in(RM-.75,RM,RM+.75)]; G().add(V,[(i*3+j,i*3+j+1,i*3+j+4,i*3+j+3) for i in range(n) for j in(0,1)],'carpet',smooth=True)
    else:
        n=round((y1-y0)/.1875)
        for i in range(n): b0,b1=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; y=y0+(y1-y0)*(i+1)/n+.014; dy=(y1-y0)/n; G().add([P(b0-.37,RM-.75,y),P(b0-.37,RM+.75,y),P(b1,RM+.75,y),P(b1,RM-.75,y),P(b0-.37,RM-.75,y-dy),P(b0-.37,RM+.75,y-dy)],[(0,1,2,3),(4,5,1,0)],'carpet',smooth=False)
# Boden mit goldener Rosette
r_=[.01,2.2,4.,6.,8.,10.,12.,RW]; V=[P(a,r,0) for r in r_ for a in np.arange(0,360,5)]; G().add(V,[(j*72+i,(j+1)*72+i,(j+1)*72+(i+1)%72,j*72+(i+1)%72) for j in range(len(r_)-1) for i in range(72)],'floor')
for r in(3.0,3.2,6.4,11.2,11.5): tub('gold',[P(a,r,.006) for a in np.linspace(0,360,73)],.035,4,cap=False)
for i in range(12):
    a=i*30; tub('gold',[P(a,3.2,.006),P(a+9,4.6,.006),P(a,6.4,.006),P(a-9,4.6,.006),P(a,3.2,.006)],.028,4); tub('gold',[P(a+15,6.4,.006),P(a+22,8.6,.006),P(a+15,11.2,.006),P(a+8,8.6,.006),P(a+15,6.4,.006)],.028,4)
# Wand mit Fenstern: zehn je Stockwerk, dazwischen Buendelpfeiler
NF=10; TI=[.9,.9+HF+1.0,.9+2*(HF+1.0)]; HH=TI[2]+HF+.8; A_,SP=3.02,8.47; K_=(HF-SP)/(math.sqrt(3)*A_)
for i in range(NF):
    a=i*36.; t=g2r(a); X=np.array((math.cos(t),0,-math.sin(t))); nr=-np.array((math.sin(t),0,math.cos(t))); rr=RW*math.cos(g2r(18))+.32
    for k,yb in enumerate(TI):
        c=np.array((0,0,TZ))-nr*rr; Q=lambda d,y,o=0:c+X*d+np.array((0,yb+y,0))+nr*o; V=[];uv=[]
        for d in np.linspace(-A_,A_,15):
            for y in(0,SP+arcy(d,A_,K_)): V.append(Q(d,y)); uv.append((.5+d/A_*.482,y/HF))
        if not(i==4 and k==2 and 0): G().add(V,[(2*j,2*j+2,2*j+3,2*j+1) for j in range(14)],'glas'+'abc'[(i+k)%3],uv,None,False)
        # Wandzwickel ueber dem Bogen, Bruestung darunter
        ds=np.linspace(-A_,A_,15); W=HF+1.0
        for d0,d1 in zip(ds,ds[1:]): G().add([Q(d0,SP+arcy(d0,A_,K_),.10),Q(d1,SP+arcy(d1,A_,K_),.10),Q(d1,W,.10),Q(d0,W,.10)],[(0,1,2,3)],'wall',smooth=False)
        q=lambda o,r,m,aa=A_: tub(m,[Q(-aa,0,o),Q(-aa,SP,o)]+[Q(d,SP+arcy(d,aa,K_),o) for d in np.linspace(-aa,aa,17)]+[Q(aa,SP,o),Q(aa,0,o)],r,6)
        q(.10,.13,'stone'); q(.20,.08,'stone',A_+.17); q(.26,.035,'gold',A_+.05)
        tub('stone',[Q(0,0,.08),Q(0,SP-.42,.08)],.085,6); ry=HF-3.06; R=2.32; tub('stone',[Q(R*math.sin(w),ry+R*math.cos(w),.08) for w in np.linspace(0,2*math.pi,33)],.09,6,cap=False)
        for e in(-1,1): tub('stone',[Q(e*1.5+d,HF*.44+arcy(d,1.22,1.0),.07) for d in np.linspace(-1.22,1.22,13)],.06,5)
        box_=[Q(-A_-.3,-.02,.55),Q(A_+.3,-.02,.55),Q(A_+.3,-.28,.55),Q(-A_-.3,-.28,.55),Q(-A_-.3,-.02,0),Q(A_+.3,-.02,0)]; G().add(box_,[(3,2,1,0),(0,1,5,4)],'stone',smooth=False)
        G().add([Q(-4.4,-1.0,.05),Q(4.4,-1.0,.05),Q(4.4,0,.05),Q(-4.4,0,.05)],[(0,1,2,3)],'wall',smooth=False)
        if k!=1 or 1: light(*(c+nr*1.5+np.array((0,yb+6.8,0))),[(150,(.34,.50,1.)),(125,(.62,.36,1.)),(140,(1.,.30,.34))][(i+k)%3][0],[(.40,.55,1.),(.62,.42,1.),(1.,.38,.38)][(i+k)%3],1.6)
    # Pfeiler
    b=a+18; pc=lambda o,r:P(b+math.degrees(o/RW),r,0)
    yy=np.linspace(0,HH,12); quad('wall',P(b-7.5,RW*.985,0),np.array(P(b+7.5,RW*.985,0))-np.array(P(b-7.5,RW*.985,0)),(0,HH,0),1.6)
    for o,r,w in((0,RW-.30,.34),(-.62,RW-.05,.22),(.62,RW-.05,.22)): x,_,z=pc(o,r); lathe('stone',x,z,[(y,w) for y in yy],8,cap=False)
    x,_,z=pc(0,RW-.25); lathe('stone',x,z,[(0,.95),(.5,.95),(.7,.72),(.95,.60)],10,cap=False)
    for yk in TI[1:]+[HH]: lathe('stone',x,z,[(yk-1.7,.45),(yk-1.3,.60),(yk-1.0,.85),(yk-.75,.85),(yk-.6,.62)],10,cap=False); lathe('gold',x,z,[(yk-1.95,.47),(yk-1.87,.52),(yk-1.79,.47)],10,cap=False)
    for yk in(5.2,18.8,32.4):   # Laternen an den Pfeilern
        lx,_,lz=pc(0,RW-1.05); tub('iron',[P(b,RW-.4,yk+1.0),P(b,RW-.8,yk+1.25),P(b,RW-1.05,yk+.95)],.03,5); lathe('gold',lx,lz,[(yk+.95,.02),(yk+.80,.16),(yk+.72,.19)],6); lathe('gold',lx,lz,[(yk,.05),(yk+.06,.17),(yk+.10,.17)],6); [tub('iron',[(lx+.16*math.sin(w),yk+.08,lz+.16*math.cos(w)),(lx+.18*math.sin(w),yk+.74,lz+.18*math.cos(w))],.012,4) for w in np.arange(0,6.2,1.047)]; flame(lx,yk+.34,lz,1.1)
        if i%2==0: light(lx-(lx)*.05,yk+.5,lz,42,(1,.62,.28),.3)
for yk in[0]+TI[1:]+[HH]: tub('stone',[P(a,RW-.10,yk-.55 if yk else .28) for a in np.linspace(0,360,61)],.20,6,cap=False); tub('gold',[P(a,RW-.32,yk-.50 if yk else .46) for a in np.linspace(0,360,61)],.05,5,cap=False)
# Gewoelbe: Rippenkuppel mit goldenem Kranz
M=9; V=[P(a,(RW+.3)*math.cos(u),HH+9*math.sin(u)) for u in np.linspace(0,1.42,M) for a in np.arange(0,360,9)]; G().add(V,innen(V,[(j*40+i,j*40+(i+1)%40,(j+1)*40+(i+1)%40,(j+1)*40+i) for j in range(M-1) for i in range(40)]),'wall',smooth=True)
for i in range(NF): tub('stone',[P(i*36+18,(RW-.1)*math.cos(u),HH+8.9*math.sin(u)) for u in np.linspace(0,1.42,13)],.20,6); tub('gold',[P(i*36+18,(RW-.38)*math.cos(u),HH+8.75*math.sin(u)) for u in np.linspace(0,1.42,13)],.045,4)
tub('gold',[P(a,2.05,HH+8.75) for a in np.linspace(0,360,41)],.14,7,cap=False); light(0,HH+4,TZ,190,(.62,.74,1.),2.)
# Kristallsaeule: Fassung aus Gold, der Kristall selbst leuchtet im Spiel
KR=1.55
for i in range(8): tub('gold',[P(i*45,KR+.05,.3),P(i*45,KR+.05,TOP-.8)],.035,5)
for y in np.arange(2.6,TOP-1,3.6):
    for d,r_,w in((-.42,.10,.07),(-.26,.05,.04),(.26,.05,.04),(.42,.10,.07)): tub('gold',[P(a,KR+r_,y+d) for a in np.linspace(0,360,33)],w,5,cap=False)
    for i in range(12): tub('gold',[P(i*30+9*math.sin(w),KR+.10,y+.17*math.cos(w)) for w in np.linspace(0,2*math.pi,11)],.022,4,cap=False)
lathe('stone',0,TZ,[(0,2.9),(.28,2.9),(.30,2.6),(.62,2.5),(.64,2.2),(.9,1.9)],24); lathe('gold',0,TZ,[(.86,1.95),(.95,2.02),(1.04,1.9)],24,cap=False)
CYL.append([0,TZ,2.7,0,TOP-1.2])
for y in(3,10,17,24,31): light(0+2.6,y,TZ,70,(.50,.68,1.),.8); light(-2.6,y+3.4,TZ,55,(.62,.5,1.),.8)
# Plattform auf der Saeule, Bruecke dorthin
r_=[.01,1.6,3.2,5.0]; V=[P(a,r,TOP) for r in r_ for a in np.arange(0,360,10)]; G().add(V,[(j*36+i,(j+1)*36+i,(j+1)*36+(i+1)%36,j*36+(i+1)%36) for j in range(3) for i in range(36)],'floor'); lathe('stone',0,TZ,[(TOP-2.6,KR+.2),(TOP-1.9,2.0),(TOP-1.1,3.4),(TOP-.5,4.9),(TOP-.2,5.2),(TOP,5.2)],36,cap=False)
for r in(1.6,4.6): tub('gold',[P(a,r,TOP+.006) for a in np.linspace(0,360,49)],.035,4,cap=False)
for i in range(8): tub('gold',[P(i*45,1.6,TOP+.006),P(i*45+13,3.1,TOP+.006),P(i*45,4.6,TOP+.006),P(i*45-13,3.1,TOP+.006),P(i*45,1.6,TOP+.006)],.026,4)
gelaender(1196-1080+3,1172-1080-3+360,lambda a:TOP,5.02); podest(1172,1196,TOP,4.95,R0_+.1)
light(0,TOP+3.2,TZ,130,(.7,.8,1.),1.)
# Tor zur Turmkammer oben, Aufzugsplatz und Abkuerzung unten
def tor(a,y,r=RW-.75):
    t=g2r(a); X=np.array((math.cos(t),0,-math.sin(t))); nr=-np.array((math.sin(t),0,math.cos(t))); c=np.array((0,0,TZ))-nr*r; Q=lambda d,h,o=0:c+X*d+np.array((0,y+h,0))+nr*o
    for r2,rad_,m,o in((1.15,.20,'stone',0),(1.42,.13,'stone',.05),(1.28,.045,'gold',.18)): tub(m,[Q(-r2,0,o),Q(-r2,2.3,o)]+[Q(d,2.3+arcy(d,r2),o) for d in np.linspace(-r2,r2,15)]+[Q(r2,2.3,o),Q(r2,0,o)],rad_,7)
    V=[Q(d,h,-.10) for d in np.linspace(-1.15,1.15,9) for h in(0,2.3+arcy(d,1.15))]; G().add(V,[(2*j,2*j+2,2*j+3,2*j+1) for j in range(8)],'wood',smooth=False); G().add(V,[(2*j+1,2*j+3,2*j+2,2*j) for j in range(8)],'wood',smooth=False)
    for d in np.linspace(-.92,.92,7): tub('iron',[Q(d,.02,-.06),Q(d,2.3+arcy(d,1.15)-.05,-.06)],.018,4)
    for h in(.5,1.5,2.5): tub('iron',[Q(-1.12,h,-.04),Q(1.12,h,-.04)],.045,5)
    tub('gold',[Q(.34+.12*math.sin(w),1.25+.12*math.cos(w),.02) for w in np.linspace(0,2*math.pi,13)],.025,5,cap=False); bellat(*Q(0,3.75,.55),.42); light(*Q(0,2.9,1.1),60,(1,.64,.30),.3); candles(*Q(-1.75,0,.6),4,18,.16); candles(*Q(1.75,0,.6),4,18,.16)
tor(1222,TOP); tor(200,0)
for a in(125,262,395,590,725,930,1060): candles(*P(a+9,R1_-.55,[4.5,9,13.5,18,22.5,27,31.5][(125,262,395,590,725,930,1060).index(a)]),6,34,.22)
for a,y in((112,4.5),(575,18),(945,27)): x,_,z=P(a,R1_-.8,0); statue(x,y,z,math.pi+g2r(a),1.25,.9)
for i in range(26): a=U(0,360); r=U(3.4,12.4); rockp(*[P(a,r,0)[k] for k in(0,1,2)],U(.05,.16),'stone')
PROP={}
_post=_post.replace('under.glb','glasturm.glb').replace('under.blend','glasturm.blend').replace('under.json','glasturm.json').replace('dict(bells=BELLS,','dict(')
_post=_post.replace("'feuer','ziffer'}","'feuer','ziffer','glasa','glasb','glasc'}").replace("'feuer','ziffer'):","'feuer','ziffer','glasa','glasb','glasc'):").replace("(.10,.16,.22,1); bg.inputs[1].default_value=.10","(.14,.16,.30,1); bg.inputs[1].default_value=.22")
for i,l in enumerate(LIT): LIT[i]=(l[0],l[1],l[2],l[3]*2.4,l[4],l[5])
for a in range(20,1230,45):   # Mondschein auf der Bahn
    y=next((y0+(y1-y0)*(a-a0)/(a1-a0) for a0,a1,y0,y1 in WEG if a0<=a<=a1),None)
    if y is not None: q=P(a,8.6,y+3.6); LIT.append((*q,95,(.66,.70,1.),1.))
exec(_post)
