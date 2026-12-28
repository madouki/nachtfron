# Drittes Gebiet: der Sturmturm. Bauhelfer und Backen kommen aus level2.py
import re
_s=open('/home/claude/game/blend/level2.py').read(); _pre=_s[:_s.index('# ---------- Schachtgrund')]; _post=_s[_s.index('# ===================== Blender'):]
exec(_pre)
H=40.; Z.clear(); COL.clear(); CYL.clear(); FLO.clear(); LIT.clear(); FLAME.clear()
COLD=(.42,.56,1.)
def pfl(x0,z0,x1,z1,y=H,mat='floor'): ground(mat,x0,z0,x1,z1,y,1.15); flo(x0,z0,x1,z1,y)
def dial(x,y,z,r,sg=1,face='wax'):   # Zifferblatt, Blick nach +z*sg
    n=40; V=[(x,y,z)]+[(x+sg*r*math.sin(a),y+r*math.cos(a),z) for a in np.linspace(0,2*math.pi,n+1)[:-1]]; G().add(V,[(0,1+(i+1)%n,1+i) for i in range(n)],face,smooth=False)
    for q,t in((1.0,.05),(.80,.018),(.34,.022)): tub('gold',[(x+r*q*math.sin(a),y+r*q*math.cos(a),z+sg*.04) for a in np.linspace(0,2*math.pi,49)],r*t,6,cap=False)
    for i in range(12):
        a=i*math.pi/6; d=np.array((math.sin(a)*sg,math.cos(a),0)); c=np.array((x,y,z+sg*.05)); tub('black',[c+d*r*.83,c+d*r*.96],r*(.022 if i%3 else .040),4)
        tub('gold',[c+d*r*.36,c+d*r*.78],r*.007,4)
    for a,l,w in((.62,.74,.030),(4.35,.50,.042)):
        d=np.array((math.sin(a)*sg,math.cos(a),0)); c=np.array((x,y,z+sg*.12)); tub('iron',[c-d*r*.12,c+d*r*l*.7,c+d*r*l],[r*w,r*w*.8,.01],5)
    ball(G(),(x,y,z+sg*.1),r*.06,'gold',None,10,6)
def blatt(P,a,b,w,mat='messing',d=.02):   # Ornamentblatt: spitz zulaufend von a nach b
    a,b=np.array(a,float),np.array(b,float); tub(mat,[P(*a),P(*(a+(b-a)*.35)),P(*(a+(b-a)*.7)),P(*b)],[w*.35,w,w*.6,.004],5)
def uhr(x,y,z,r,sg=1):   # Grosses Zifferblatt: Milchglas von hinten beleuchtet (Zeichnung kommt im Spiel dazu), davor ein Messingkranz mit Lilien
    n=48; P=lambda u,v,o=0:(x+sg*u,y+v,z+sg*o); V=[P(0,0)]+[P(r*math.sin(a),r*math.cos(a)) for a in np.linspace(0,2*math.pi,n+1)[:-1]]; uv=[(.5,.5)]+[(.5+.5*math.sin(a),.5+.5*math.cos(a)) for a in np.linspace(0,2*math.pi,n+1)[:-1]]; G().add(V,[(0,1+(i+1)%n,1+i) for i in range(n)],'ziffer',uv,None,False)
    kr=lambda q,t,o,m,k=6: tub(m,[P(r*q*math.sin(a),r*q*math.cos(a),o) for a in np.linspace(0,2*math.pi,61)],r*t,k,cap=False)
    kr(1.015,.052,.05,'messing',8); kr(1.085,.022,.10,'gold'); kr(.955,.012,.09,'gold',5); kr(.66,.008,.06,'messing',5); kr(.235,.014,.07,'messing',5)
    for i in range(12):
        a=i*math.pi/6; d=lambda q,w=0:(r*(q*math.sin(a)+w*math.cos(a)),r*(q*math.cos(a)-w*math.sin(a)))
        ball(G(),P(*d(1.015),.05+r*.045),r*(.050 if i%3 else .072),'gold',None,10,6)
        if i%3==0:
            for w,l in((0,1.30),(-.075,1.19),(.075,1.19)): blatt(lambda u,v:P(u,v,.08),d(1.07),d(l,w),r*.030)
            tub('gold',[P(*d(1.13,-.06),.10),P(*d(1.13,.06),.10)],r*.013,5)
        else: blatt(lambda u,v:P(u,v,.08),d(1.07),d(1.165),r*.020)
        tub('messing',[P(*d(.245),.06),P(*d(.65),.06)],r*.006,4)
def zeiger(l,w,gross):   # Zeiger im gotischen Schnitt, Drehpunkt im Ursprung, zeigt nach oben
    o=.0; tub('messing',[(0,-l*.24,o),(0,-l*.12,o),(0,0,o)],[w*.9,w*.5,w*.8],6); tub('gold',[(w*1.7*math.sin(a),-l*.27+w*1.7*math.cos(a),o) for a in np.linspace(0,2*math.pi,15)],w*.42,5,cap=False)
    tub('messing',[(0,0,o),(0,l*.40,o)],[w*.8,w*.5],6)
    for s in(1,-1): tub('messing',[(0,l*.38,o),(s*l*.085,l*.48,o),(s*l*.075,l*.58,o),(0,l*.70,o)],[w*.45,w*.5,w*.5,w*.35],5); tub('gold',[(0,l*.52,o),(s*l*.045,l*.545,o),(0,l*.60,o)],w*.25,4)
    if gross: tub('gold',[(l*.05*math.sin(a),l*.24+l*.05*math.cos(a),o) for a in np.linspace(0,2*math.pi,13)],w*.32,5,cap=False)
    tub('messing',[(0,l*.69,o),(0,l*.85,o),(0,l,o)],[w*.55,w*.7,.004],5)
def rad(N_,arme=6,ring=False):   # Zahnrad mit gleichem Zahnmass: Halbmesser waechst mit der Zaehnezahl, damit alle ineinandergreifen
    m=.13; R=N_*m/2; n=N_*4; th=.13; P=[]
    for i in range(n): q=R+(.10 if i%4 in(1,2) else -.085); a=2*math.pi*i/n; P.append((q*math.sin(a),q*math.cos(a)))
    k=(R-.42 if not ring else R-.30); I=[(k*math.sin(2*math.pi*i/n),k*math.cos(2*math.pi*i/n)) for i in range(n)]; kb=(k+.10); I2=[(kb*math.sin(2*math.pi*i/n),kb*math.cos(2*math.pi*i/n)) for i in range(n)]
    V=[(p[0],p[1],z) for z in(th*.8,-th*.8) for p in P]+[(p[0],p[1],z) for z in(th*.55,-th*.55) for p in I]+[(p[0],p[1],z) for z in(th,-th) for p in I2]; F=[]
    for i in range(n): j=(i+1)%n; F+=[(j,n+j,n+i,i),(4*n+i,4*n+j,j,i),(2*n+i,2*n+j,4*n+j,4*n+i),(n+j,5*n+j,5*n+i,n+i)[::1],(5*n+j,3*n+j,3*n+i,5*n+i),(3*n+i,3*n+j,2*n+j,2*n+i)]
    G().add(V,F,'messing',smooth=False)
    if ring:
        for i in range(24): a=i*math.pi/12; ball(G(),((R-.16)*math.sin(a),(R-.16)*math.cos(a),th),.05,'gold',None,6,4)
        return
    tub('gold',[((k-.02)*math.sin(a),(k-.02)*math.cos(a),0) for a in np.linspace(0,2*math.pi,41)],.045,5,cap=False)
    for i in range(arme):   # geschwungene Speichen
        a=2*math.pi*i/arme; b=.32; tub('messing',[(k*q*math.sin(a+b*math.sin(q*math.pi)),k*q*math.cos(a+b*math.sin(q*math.pi)),0) for q in(.12,.35,.6,.82,1.0)],[.10*min(1.3,R),.075*min(1.3,R),.065,.07,.10],6)
        if R>1: q=.62; a2=a+math.pi/arme; tub('gold',[(k*q*math.sin(a2)+.11*R*math.sin(w),k*q*math.cos(a2)+.11*R*math.cos(w),0) for w in np.linspace(0,2*math.pi,13)],.028,5,cap=False)
    r0=.15*min(2,R+.3); tub('messing',[(0,0,-th*1.4),(0,0,th*1.4)],r0,12); tub('gold',[(0,0,th*1.4),(0,0,th*1.9)],[r0*.7,r0*.35],10); tub('iron',[(0,0,-.9),(0,0,-th)],r0*.45,8)
def gear(g,o,r,teeth,mat='gold',th=.12):   # Rad in der x/y-Ebene
    o=np.array(o,float); n=teeth*4; P=[]
    for i in range(n): q=r*(1.10 if i%4 in(1,2) else .95); a=2*math.pi*i/n; P.append((q*math.sin(a),q*math.cos(a)))
    I=[(p[0]*.72,p[1]*.72) for p in P]; V=[o+(p[0],p[1],z) for z in(th,-th) for p in P]+[o+(p[0],p[1],z) for z in(th,-th) for p in I]; F=[]
    for i in range(n): j=(i+1)%n; F+=[(j,n+j,n+i,i),(3*n+i,3*n+j,2*n+j,2*n+i),(2*n+i,2*n+j,j,i),(n+j,3*n+j,3*n+i,n+i)]
    g.add(V,F,mat,smooth=False)
    for k in range(5): a=k*2*math.pi/5; tube(g,[o,o+(r*.76*math.sin(a),r*.76*math.cos(a),0)],[r*.06,r*.045],mat,None,6)
    tube(g,[o+(0,0,-th*2.2),o+(0,0,th*2.2)],r*.13,'iron',None,10)
# ---------- Turmkammer
zone='spire'
pfl(-6.4,-444.6,6.4,-430); quad('wall',(-6.4,H+8,-444),(12.8,0,0),(0,0,14),1.6)
wallx('x',-7,7,-429.4,1.2,H,H+8); wallx('x',-7.6,7.6,-444.6,1.2,H,H+8,[(0,2.2,H,H+3.0)])
for s in(1,-1):
    wallx('z',-444,-430,s*7.,1.2,H,H+8,[(-433.6,1.0,H+2.0,H+4.0),(-440.4,1.0,H+2.0,H+4.0)]); torch(s*6.35,H+3,-437,-s,0,80); statue(s*5.2,H,-442.4,math.pi,1.3,1.0); candles(s*5.4,H,-431.4,10,50,.45)
    box('wall',s*7.6,H-34,-445.2,s*6.6,H,-428.8,c=False,st=2.4); 
box('wall',-7,H-34,-429.4,7,H,-428.8,c=False,st=2.4); box('stone',-8,H+8,-445.6,8,H+8.5,-428.4,c=False,bev=.1)
lathe('roof',0,-437,[(H+8.5,11.6),(H+10.5,9.4),(H+17,5.2),(H+25,1.2),(H+28,.05)],8,sub=2,cap=False)
for x in(-7.4,7.4):
    for z in(-445,-429): pinn(x,H+8.5,z,1.3)
lathe('stone',0,-435,[(H,2.5),(H+.10,2.5),(H+.10,2.15),(H+.01,2.1)],28,cap=False); lathe('iron',0,-435,[(H+.02,2.1),(H+.02,.02)],28,cap=False)
for a in range(8): t=a*math.pi/4; tub('gold',[(0,H+.05,-435),(2.1*math.sin(t),H+.05,-435+2.1*math.cos(t))],.035,5)
chainv(0,-435,H+5.6,H+8,.09); light(0,H+6,-436,190,COLD,1.2); banner(0,H+7.4,-443.9,'x',1.7,3.0)
# ---------- Dachgrat
R0Z,R1Z=-445.2,-486.
pfl(-2.5,R1Z,2.5,R0Z)
for s in(1,-1):
    for za,zb in((-455.4,R0Z),(-471.4,-460.6),(R1Z,-476.6)): box('stone',s*2.5,H-.6,za,s*2.95,H+.22,zb,c=False,bev=.05)
    for i in range(3):  # Dachflaeche in Streifen
        pass
    n=16; V=[]
    for j in range(9):
        t=j/8; 
        for i in range(n+1): z=R0Z+(R1Z-R0Z)*i/n; V.append((s*(2.9+13*t),H-.45-17*t**.92+.12*math.sin(i*1.7+j),z))
    G().add(V,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(8) for i in range(n)],'roof',smooth=False)
    for z0,z1 in((-460.6,-455.4),(-476.6,-471.4)):  # Plattformen
        x0,x1=sorted((s*2.5,s*6.6)); pfl(x0,z0,x1,z1); xs=s*6.6
        box('wall',s*2.6,H-9,z0,xs,H-.02,z1,c=False,skip='T'); merlons('z',z0,z1,xs-s*.25,H,.5); merlons('x',x0,x1,z0+.2,H,.4); merlons('x',x0,x1,z1-.2,H,.4)
        brazier(s*5.4,H,(z0+z1)/2,210); garg(xs+s*.3,H-1.4,(z0+z1)/2,s*1.571,1.2)
    for z in(-450.3,-466.0,-481.4):
        pinn(s*3.35,H-.7,z,1.15); tub('stone',[(s*3.4,H-.8,z),(s*7,H-3.2,z),(s*11,H-9,z),(s*12.4,H-14,z)],[.30,.30,.34,.4],7); torch(s*2.95,H+1.5,z,-s,0,60)
    light(s*5,H+7,-458,120,COLD,2.0); light(s*4,H+8,-476,120,COLD,2.0)
    for i in range(7): z=U(R1Z+2,R0Z-2); candles(s*2.2,H,z,4,16,.18)
for i in range(26): rockp(U(-2.2,2.2),H,U(R1Z+1,R0Z-1),U(.05,.17),'stone')
# ferne Tuerme
for x,z,r,y,h in((31,-452,4.6,H-44,46),(-34,-466,5.4,H-46,56),(27,-492,3.6,H-40,40),(-27,-516,4.2,H-44,52),(38,-530,6.0,H-50,64),(-40,-560,6.5,H-50,60),(30,-582,4.4,H-46,54),(-18,-600,4.0,H-46,56),(8,-608,5.2,H-50,60)): tower(x,z,r,y,h,c=False,n=14)
# ---------- Uhrwerkhalle
zone='clock'; W0,W1=-486.,-522.; D=H-6.
wallx('x',-13.2,13.2,W0-.6,1.4,H,H+15,[(0,2.4,H,H+3.2)]); wallx('x',-13.2,13.2,W1-.6,1.4,H,H+15,[(0,2.4,H,H+3.2)])
for q in(W0,W1): box('wall',-13.2,H-8,q-1.3,13.2,H-.03,q+.1,c=False,st=2.,skip='T')
box('wall',-13.2,H-34,W0-1.2,13.2,H-8,W0,c=False,st=2.6,skip='T')
uhr(0,H+11.6,W0+.16,3.1,1); light(0,H+11.4,W0+3.2,330,(1,.62,.28),.8); light(0,H+5.5,W0+3,70,(1,.6,.3),.4)
uhr(0,H+11.2,W1+.16,3.0,1); light(0,H+10.6,W1+4.0,420,(1,.60,.26),1.)
lathe('roof',0,(W0+W1)/2-0,[(H+15.6,27),(H+17,24),(H+30,5),(H+39,.1)],4,cap=False) if 0 else None
for s in(1,-1):
    quad('roof',(s*15,H+14.6,W0+1.2) if s>0 else (s*15,H+14.6,W1-1.8),(0,0,(W1-W0-3) if s>0 else -(W1-W0-3)),(-s*15,13,0),2.0); pinn(s*13,H+15,W0-.4,1.8); pinn(s*13,H+15,W1-.6,1.8)
    wallx('z',W1,W0,s*12.6,1.2,H-8,H+15,[(-492.5-7.8*i,1.35,H+3.4,H+7.6) for i in range(4)],glass='glass'); box('wall',s*13.2,H-34,W1,s*12,H-8,W0,c=False,st=2.6,skip='T')
    x0,x1=sorted((s*3.,s*12.)); pfl(x0,-500.4,x1,-496.2); 
    for za,zb in((-496.2,W0),(-514.,-500.4)):   # Gruben
        quad('stone',(s*3.,D,zb) if s>0 else (s*3.,D,za),(0,0,za-zb) if s>0 else (0,0,zb-za),(0,6,0),1.5); quad('black',(x0,D,zb),(x1-x0,0,0),(0,0,za-zb),3.)
        quad('stone',(x1,D,zb),(x0-x1,0,0),(0,6,0),1.5) if zb!=W0 else None; quad('stone',(x0,D,za),(x1-x0,0,0),(0,6,0),1.5)
        box('stone',s*2.7,H,za,s*3.05,H+.16,zb,c=False,bev=.04)
        light(s*7.5,H-2.6,(za+zb)/2,150,(1,.5,.2),.6)
    for z in(-490.,-504.,-513.4): box('stone',s*11.0,H-8,z-.6,s*12.1,H+14.4,z+.6,bev=.06); garg(s*10.9,H+8.6,z,-s*1.571,1.15); lathe('stone',s*11.0,z,[(H+8.0,.4),(H+8.5,.8),(H+8.6,.8)],10)
    candelabra(s*4.2,H,-515.6,90); candelabra(s*10.4,H,-498.3,80); 
    box('wood',s*11.9,H+11.2,W1,s*11.2,H+11.7,W0,c=False,st=2)
pfl(-3.,-514.,3.,W0+.0); pfl(-12.,W1,12.,-514.); pfl(-3,W0,3,W0+1.4); 
for z in(-491.2,-498.3,-505.4,-510.6): box('wood',-12,H+12.0,z-.28,12,H+12.6,z+.28,c=False,st=2); 
quad('wall',(-12,H+15,W1),(24,0,0),(0,0,W0-W1),2.4)
for i in range(22): rockp(U(-2.6,2.6),H,U(-513,W0-1),U(.05,.14),'stone')
for x in(-9.6,9.6):
    light(x,H+5,-505,170,(1,.64,.36),1.); masswerk((x*.66,0,W1+.13),(1,0,0),(0,0,1),1.05,H+1.7,H+5.2); light(x*.66,H+4.4,W1+1.6,120,(1,.58,.24),.6)
    tub('messing',[(x*.66+1.22*q,H+1.55,W1+.2) for q in(-1,1)],.10,7); box('stone',x*.66-1.5,H,W1+.02,x*.66+1.5,H+1.5,W1+.34,c=False,bev=.06)
    for q in(-1,1): tub('messing',[(x*.66+q*1.22,H+1.55,W1+.2),(x*.66+q*1.22,H+5.2,W1+.2)]+[(x*.66+d,H+5.2+arcy(d,1.22),W1+.2) for d in(np.linspace(q*1.22,0,9))],.075,7); ball(G(),(x*.66+q*1.22,H+5.2,W1+.24),.15,'gold',None,8,5)
    blatt(lambda u,v:(u,v,W1+.24),(x*.66,H+7.25),(x*.66,H+8.2),.12)
statue(-9.8,H,-520.4,0,1.4,1.1); statue(10.2,H,-520.4,0,1.4,1.1)
# ---------- Aussentreppe
zone='belfry'; Y=H+5.
pfl(-3.,-525.2,3.,W1); steps('z',-525.2,-535.2,-3,3,H,Y); pfl(-3.,-541.,3.,-535.2,Y)
for s in(1,-1):
    box('wall',s*3.,H-10,-525.4,s*3.6,H+1.1,W1-1.2,st=1.6); 
    for i in range(5): z=-525.2-2*i; box('wall',s*3.,H-10,z-2,s*3.6,H+1.9+i,z,st=1.6); box('stone',s*2.95,H+1.9+i,z-2,s*3.65,H+2.05+i,z,c=False,bev=.03)
    box('wall',s*3.,H-10,-540.0,s*3.6,Y+1.2,-535.2,st=1.6); torch(s*2.95,Y+1.4,-537.4,-s,0,80); torch(s*2.95,H+2.9,-529.3,-s,0,60); pinn(s*3.3,Y+1.2,-539.3,1.1)
wallx('x',-4.4,4.4,-540.4,1.0,Y,Y+7.4,[(0,2.2,Y,Y+3.0)]); box('stone',-4.7,Y+7.4,-541.1,4.7,Y+7.8,-539.7,c=False,bev=.06); pinn(-4.1,Y+7.8,-540.4,.9); pinn(4.1,Y+7.8,-540.4,.9); lathe('stone',0,-540.4,[(Y+7.8,.5),(Y+8.1,.42),(Y+9.6,.05)],8)
# ---------- Glockenstuhl (Arena)
CZ=-556.; RR=17.; rings=[.01,1.7,3.4,5.1,6.8,8.5,10.2,11.9,13.6,15.3,17.0]; V=[(r*math.sin(a),Y,CZ+r*math.cos(a)) for r in rings for a in np.linspace(0,2*math.pi,65)[:-1]]
G().add(V,[(j*64+i,(j+1)*64+i,(j+1)*64+(i+1)%64,j*64+(i+1)%64) for j in range(len(rings)-1) for i in range(64)],'floor'); FLO.append(['c',0,CZ,17.1,Y])
lathe('wall',0,CZ,[(Y-46,16.4),(Y-6,16.8),(Y-3,17.6),(Y-.6,18.0),(Y+.02,18.0)],32,cap=False); lathe('stone',0,CZ,[(Y-3.4,17.7),(Y-3.0,18.3),(Y-2.4,18.0)],32,cap=False)
N=32
for i in range(N):
    a=i*2*math.pi/N; am=a+math.pi/N
    if min(am%(2*math.pi),2*math.pi-am%(2*math.pi))<.24: continue
    p=lambda t,r:np.array((r*math.sin(t),0,CZ+r*math.cos(t))); c=[p(a,16.9),p(a+2*math.pi/N,16.9),p(a+2*math.pi/N,17.6),p(a,17.6)]; h=1.0 if i%2 else 1.75
    V=[q+(0,Y,0) for q in c]+[q+(0,Y+h,0) for q in c]; G().add(V,[(1,0,4,5),(0,3,7,4),(3,2,6,7),(2,1,5,6),(4,7,6,5)],'stone',smooth=False)
for r,t in((5.0,.035),(5.45,.022),(11.4,.04),(14.2,.05),(14.6,.025)): tub('gold',[(r*math.sin(a),Y+.006,CZ+r*math.cos(a)) for a in np.linspace(0,2*math.pi,65)],t,5,cap=False)
for i in range(60):
    a=i*math.pi/30; r0,w=((11.7,.09) if i%15==0 else (12.3,.055)) if i%5==0 else (13.6,.02); tub('gold',[(r0*math.sin(a),Y+.007,CZ+r0*math.cos(a)),(14.1*math.sin(a),Y+.007,CZ+14.1*math.cos(a))],w,4)
for i in range(8): a=i*math.pi/4; tub('gold',[(5.45*math.sin(a),Y+.006,CZ+5.45*math.cos(a)),(8.4*math.sin(a),Y+.006,CZ+8.4*math.cos(a)),(5.45*math.sin(a+.785),Y+.006,CZ+5.45*math.cos(a+.785))],.028,4)
P8=[math.pi/8+i*math.pi/4 for i in range(8)]; HB=[11,11,11,6.5,11,11,8.2,11]
for i,a in enumerate(P8):
    x,z=15.9*math.sin(a),CZ+15.9*math.cos(a); h=HB[i]; lathe('stone',x,z,[(Y,1.0),(Y+.35,1.0),(Y+.6,.72),(Y+h-.8,.62),(Y+h-.4,.95),(Y+h,1.0)],14,fold=(7,.06),sub=2); cyl(x,z,.95,Y,Y+12)
    torch(x-math.sin(a)*.72,Y+2.6,z-math.cos(a)*.72,-math.sin(a),-math.cos(a),95); garg(x+math.sin(a)*.3,Y+h,z+math.cos(a)*.3,a,1.1)
    j=(i+1)%8
    if HB[i]==11 and HB[j]==11:
        b=a+math.pi/4; tub('stone',[(15.9*math.sin(a+(b-a)*t),Y+10.6+3.0*math.sin(t*math.pi)**.8,CZ+15.9*math.cos(a+(b-a)*t)) for t in np.linspace(0,1,13)],.42,7)
    elif HB[i]==11 or HB[j]==11:
        s0=0 if HB[i]==11 else 1; tub('stone',[(15.9*math.sin(a+math.pi/4*abs(s0-t)),Y+10.6+3.0*math.sin(t*math.pi)**.8,CZ+15.9*math.cos(a+math.pi/4*abs(s0-t))) for t in np.linspace(0,.42,6)],[.42,.42,.42,.40,.36,.2],7)
for i in(0,1,4,5):   # Tragbalken mit der grossen Glocke
    a,b=P8[i],P8[(i+4)%8] if i<4 else P8[i-4]; tub('wood',[(15.4*math.sin(a),Y+11.2,CZ+15.4*math.cos(a)),(0,Y+15.2,CZ)],.34,6)
bellat(0,Y+14.4,CZ,3.6); tub('iron',[(0,Y+14.2,CZ),(0,Y+15.4,CZ)],.3,8); light(0,Y+7.5,CZ,300,COLD,2.4); light(0,Y+3,CZ-9,90,COLD,1.5); light(0,Y+3,CZ+9,90,COLD,1.5)
for a in(math.pi/2,-math.pi/2,math.pi): brazier(15.0*math.sin(a),Y,CZ+15.0*math.cos(a),240)
for i in range(30): a=U(0,6.28); r=U(9,16); rockp(r*math.sin(a),Y,CZ+r*math.cos(a),U(.08,.32),'stone')
PROP={}; _Z=dict(Z); Z.clear(); zone='tmp'
for N_ in(12,18,30): rad(N_,5 if N_<20 else 6); PROP['rad%d'%N_]=Z['tmp']; Z.clear()
rad(58,0,True); PROP["kranz58"]=Z['tmp']; Z.clear()
zeiger(2.45,.075,True); PROP['zmin']=Z['tmp']; Z.clear(); zeiger(1.65,.10,False); PROP['zstd']=Z['tmp']; Z.clear()
# Ziependel: Rostpendel mit Linse, Drehpunkt oben
for q in(-.10,0,.10): tub('messing' if q else 'gold',[(q,0,0),(q,-3.15,0)],.022,5)
for y_ in(-.35,-1.7,-3.0): tub('messing',[(-.17,y_,0),(.17,y_,0)],.045,6)
lathe('messing',0,0,[(-.02,.02),(.0,.02)],6) if 0 else None
V=[];n=32
for r_,o_ in((.02,.15),(.18,.14),(.36,.10),(.50,.04),(.53,0),(.50,-.04),(.02,-.06)): V+=[(r_*math.sin(a),-3.55+r_*math.cos(a),o_) for a in np.linspace(0,2*math.pi,n+1)[:-1]]
G().add(V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)[::-1] for j in range(6) for i in range(n)],'gold',smooth=True); tub('messing',[(.53*math.sin(a),-3.55+.53*math.cos(a),0) for a in np.linspace(0,2*math.pi,33)],.045,6,cap=False)
for i in range(12): a=i*math.pi/6; tub('messing',[(.20*math.sin(a),-3.55+.20*math.cos(a),.135),((.44 if i%2 else .36)*math.sin(a),-3.55+(.44 if i%2 else .36)*math.cos(a),.085)],[.022,.006],4)
tub('messing',[(0,-4.06,0),(0,-4.3,0)],[.05,.005],6); ball(G(),(0,0,0),.12,'gold',None,8,5); PROP['zier']=Z['tmp']; Z.clear()
G(); tub('iron',[(0,0,0),(0,-8.6,0)],[.10,.075],7); ball(G(),(0,0,0),.28,'gold',None,10,6); lathe('gold',0,0,[(-8.3,.05),(-8.5,.32),(-8.9,.42),(-9.2,.30),(-9.35,.12)],14,cap=False)
A=np.linspace(math.radians(152),math.radians(388),17); out=[(1.55*math.cos(a),-9.35+1.35*math.sin(a)) for a in A]; inn=[(1.40*math.cos(a),-9.05+1.02*math.sin(a)) for a in A]; V=[];F=[]
for i,(p,q) in enumerate(zip(out,inn)):
    m=((p[0]+q[0])/2,(p[1]+q[1])/2); V+=[(p[0],p[1],0),(m[0],m[1],.075),(q[0],q[1],0),(m[0],m[1],-.075)]
    if i: j=4*i; F+=[(j-4+k,j-4+(k+1)%4,j+(k+1)%4,j+k) for k in range(4)]
G().add(V,F+[f[::-1] for f in F],'tin',smooth=False); PROP['pend']=Z['tmp']; Z.clear(); Z.update(_Z)
_post=_post.replace('under.glb','tower.glb').replace('under.blend','tower.blend').replace('under.json','tower.json').replace('dict(bells=BELLS,','dict(')
_post=_post.replace("sun.energy=.0;","sun.energy=1.5; sun.color=(.60,.72,1.); sun.angle=.03; _so=bpy.data.objects.new('s',sun); sc.collection.objects.link(_so); _so.rotation_euler=Vector(conv((.34,-.40,.85))).to_track_quat('-Z','Y').to_euler();").replace("(.10,.16,.22,1); bg.inputs[1].default_value=.10","(.20,.24,.46,1); bg.inputs[1].default_value=.34")
exec(_post)
