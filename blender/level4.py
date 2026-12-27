# Sprungwege: fuenf kleine Verstecke in den bestehenden Gebieten. Bauhelfer und Backen kommen aus level2.py
import json as _j
_s=open('/home/claude/game/blend/level2.py').read(); _pre=_s[:_s.index('# ---------- Schachtgrund')]; _post=_s[_s.index('# ===================== Blender'):]
exec(_pre)
Z.clear(); COL.clear(); CYL.clear(); FLO.clear(); LIT.clear(); FLAME.clear(); random.seed(77) if 'random' in globals() else None
ORT=[(-11.5,1,14),(10,7,-122),(-8.75,-23,-326.6),(8,40,-466),(8,40,-507),(0,-18,-260),(-6,-18,-300),(6,-18,-300),(11,2,-43),(-10,8,-108),(-9,-18,-283.5),(16,-20,-328),(14,42,-461.5),(-14.2,1,-43),(-10,6,-114.4),(-11,-18,-296),(-9,-22,-353),(-11,41,-517.9)]
FREMD=[]
for f in('level','under','tower'):
    for l in _j.load(open('/home/claude/game/site/assets/%s.json'%f))['lights']:
        if any((l[0]-o[0])**2+(l[1]-o[1])**2+(l[2]-o[2])**2<15**2 for o in ORT): FREMD.append((l[0],l[1],l[2],l[3],tuple(l[4:7]),.12))
def huelle(x0,y0,z0,x1,y1,z1):   # Schattenhuelle nur fuers Backen
    global zone; a=zone; zone='occl'; t=.3
    for q in((x0-t,y0,z0,x0,y1,z1),(x1,y0,z0,x1+t,y1,z1),(x0,y0,z0-t,x1,y1,z0),(x0,y0,z1,x1,y1,z1+t),(x0,y1,z0,x1,y1+t,z1),(x0,y0-t,z0,x1,y0,z1)): box('stone',*q,c=False)
    zone=a
def kante(x0,y0,z0,x1,y1,z1): COL.append([round(float(v),3) for v in(min(x0,x1),y0,min(z0,z1),max(x0,x1),y1,max(z0,z1))]+[1])
def stufe(x0,z0,x1,z1,y0,y1,mat='stone',deck=.12):   # Block, auf den man springen kann
    box(mat,x0,y0,z0,x1,y1-deck,z1,c=False,bev=.03); box('stone',x0-.07,y1-deck,z0-.07,x1+.07,y1,z1+.07,c=False,bev=.045); flo(x0-.05,z0-.05,x1+.05,z1+.05,y1); kante(x0,y0,z0,x1,y1,z1)
def saeule(x,z,r,y,tief,mat='stone'):   # Pfeilerstumpf im Abgrund
    lathe(mat,x,z,[(y-tief,r*.55),(y-tief*.5,r*.62),(y-1.5,r*.70),(y-1.0,r*.78),(y-.55,r*1.0),(y-.10,r*1.04),(y,r*1.0)],18,fold=(6,.05),sub=2,cap=False)
    ground('floor',x-.01,z-.01,x+.01,z+.01,y-.01) if 0 else None; n=22; V=[(x,y,z)]+[(x+r*.99*math.sin(a),y,z+r*.99*math.cos(a)) for a in np.linspace(0,2*math.pi,n+1)[:-1]]; G().add(V,[(0,1+i,1+(i+1)%n) for i in range(n)],'stone',smooth=False); FLO.append(['c',x,z,round(r+.06,2),y])
# ---------- Gruft auf dem Gottesacker: Grabstufe, Grabstufe, Dach
zone='grave'
stufe(-9.9,14.9,-8.4,16.5,0,.9); stufe(-12.0,14.95,-10.5,16.5,0,1.8)
box('wall',-14.1,0,10.6,-10.2,2.45,14.6,c=False,st=1.3); box('stone',-14.35,2.45,10.35,-9.95,2.7,14.85,c=False,bev=.07); flo(-14.3,10.4,-10.0,14.8,2.7); kante(-14.1,0,10.6,-10.2,2.7,14.6)
for x in(-14.1,-10.2):
    for z in(10.6,14.6): box('stone',x-.2,0,z-.2,x+.2,2.5,z+.2,c=False,bev=.05)
    pinn(x,2.7,10.62,.62)
box('stone',-10.24,0,11.9,-10.06,2.1,13.3,c=False,bev=.03); box('black',-10.10,.05,12.15,-10.03,1.9,13.05,c=False)
bellat(-9.98,2.28,12.6,.34); candles(-13.6,2.7,12.6,8,55,.3); candles(-8.9,.9,16.1,4,24,.18); candles(-11.0,1.8,16.2,4,24,.18); skull(-13.5,2.7,11.4,.7,1.1); vine(-12.2,0,14.72,0,1,2.5,3)
light(-12.4,4.6,12.6,45,(1,.6,.3),.3)
# ---------- Kathedrale: Sarkophage an der Ostwand, darueber eine Empore am Fenster
zone='nave'; Y=5.
for z0,z1,h,x in((-130.3,-128.5,.9,9.4),(-127.4,-125.7,1.8,9.6),(-124.7,-123.1,2.7,9.8)): stufe(x,z0,10.98,z1,Y,Y+h); candles(10.7,Y+h,(z0+z1)/2+.5,3,18,.14)
box('stone',9.2,Y+3.32,-122.3,10.98,Y+3.6,-115.4,c=False,bev=.06); flo(9.15,-122.35,10.98,-115.35,Y+3.6); kante(9.2,Y+3.3,-122.3,10.98,Y+3.6,-115.4)
for z in(-121.6,-118.85,-116.1): tub('stone',[(10.95,Y+1.7,z),(10.5,Y+2.3,z),(9.9,Y+2.9,z),(9.35,Y+3.35,z)],[.24,.21,.19,.17],7); ball(G(),(10.95,Y+1.65,z),.27,'stone',None,9,6)
for k in range(9): z=-121.9+k*.78; lathe('stone',9.34,z,[(Y+3.6,.07),(Y+3.72,.05),(Y+3.9,.09),(Y+4.1,.05),(Y+4.22,.07)],8) if k>1 else None
box('stone',9.24,Y+4.22,-120.6,9.44,Y+4.34,-115.4,c=False,bev=.03); COL.append([9.2,Y+3.6,-120.6,9.45,Y+4.7,-115.4]); COL.append([9.2,Y+3.6,-115.5,11,Y+4.7,-115.3])
candelabra(10.5,Y+3.6,-116.2,75); CYL.pop() if CYL and abs(CYL[-1][0]-10.5)<.01 else None; light(10.2,Y+5.2,-118.5,40,(1,.6,.3),.3); huelle(-11,-2,-151,11.02,26,-96)
# ---------- Giesserei: Insel in der Lava
zone='forge'; K=-23.
saeule(-8.75,-326.6,.98,K+.22,3.2,'stone'); lathe('iron',-8.75,-326.6,[(K+.0,1.06),(K+.10,1.10),(K+.2,1.06)],18,cap=False); candles(-9.35,K+.22,-326.6,3,14,.16); huelle(-17.5,K-5,-356,17.5,K+12,-315)
light(-8.75,K-.4,-324.6,60,(1,.32,.06),.6); light(-8.75,K-.4,-328.8,60,(1,.32,.06),.6)
# ---------- Dachgrat: Pfeilerstuempfe hinaus zum Totentuermchen
zone='spire'; H=40.
saeule(5.2,-464.2,.98,H,30); saeule(8.0,-466.3,.98,H+.3,30); saeule(11.6,-466.7,1.95,H+.9,34); lathe('wall',11.6,-466.7,[(H-33,1.5),(H-1.2,1.5)],18,cap=False)
for i in range(9):
    a=math.radians(-60+i*37); a=a if i else a; x,z=11.6+1.72*math.sin(a+.9),-466.7+1.72*math.cos(a+.9)
    if x<10.4: continue
    box('stone',x-.17,H+.9,z-.17,x+.17,H+1.9+.25*(i%2),z+.17,c=False,bev=.04)
for a in(20,75,130): t=math.radians(a); x,z=11.6+1.75*math.sin(t),-466.7+1.75*math.cos(t); CYL.append([round(x,2),round(z,2),.45,H,H+3])
brazier(12.2,H+.9,-466.3,150); garg(13.4,H+.6,-466.7,1.57,.9); light(11.4,H+3.2,-466.7,60,(1,.6,.3),.3)
# ---------- Uhrwerkhalle: ein liegendes Zahnrad ueber dem Schacht, dahinter eine Nische
zone='clock'; n=16*4; P=[]
for i in range(n): q=1.12*(1.10 if i%4 in(1,2) else .97); a=2*math.pi*i/n; P.append((q*math.sin(a),q*math.cos(a)))
o=np.array((5.6,H,-506.7)); V=[o+(p[0],0,p[1]) for p in P]+[o+(p[0],-.24,p[1]) for p in P]+[o]; G().add(V,[(2*n,i,(i+1)%n) for i in range(n)]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)],'gold',smooth=False); FLO.append(['c',5.6,-506.7,1.2,H])
for q in(.34,.80): tub('iron',[(5.6+q*math.sin(a),H+.012,-506.7+q*math.cos(a)) for a in np.linspace(0,2*math.pi,33)],.03,5,cap=False)
tub('iron',[(5.6,H-.2,-506.7),(5.6,H-6,-506.7)],[.22,.30],10); lathe('iron',5.6,-506.7,[(H-.7,.24),(H-.5,.55),(H-.24,.6)],14,cap=False)
box('wall',9.6,H-6,-509.3,12.0,H+.12,-505.0,c=False,st=2.0); box('stone',9.5,H+.12,-509.4,12.05,H+.3,-504.9,c=False,bev=.05); flo(9.5,-509.4,12.05,-504.9,H+.3)
candles(11.6,H+.3,-508.8,7,45,.3); candles(11.6,H+.3,-505.5,5,30,.25); light(10.6,H+2.6,-507.2,60,(1,.6,.3),.3); huelle(-12.05,H-6.2,-522,12.05,H+15,-486)
# ---------- Schachtgrund und Beinhaus: Schaedelnischen mit Glocke an den kahlen Stirnwaenden
zone='crypt'
def nische(x,z,w,h,rei):
    b=B; hw=w/2; sp=b+h*.62; ap=b+h
    box('stone',x-hw-.28,b,z,x+hw+.28,b+.5,z+.62,c=False,bev=.05); COL.append([x-hw-.3,b,z-.1,x+hw+.3,b+h,z+.62])
    for s in(1,-1): lathe('stone',x+s*hw,z+.27,[(b+.5,.21),(b+.62,.22),(b+.7,.13),(sp-.25,.12),(sp-.15,.15),(sp,.23),(sp+.1,.23)],12,sub=2,cap=False)
    for o,r in((0,.13),(.2,.08)):
        for s in(1,-1): tub('stone',[(x+s*(hw+o)*math.cos(t)**.9,sp+.08+(ap-sp+o)*math.sin(t)**.82,z+.25-o*.5) for t in np.linspace(0,1.57,11)],r,7)
    ball(G(),(x,ap+.32,z+.2),.17,'stone',None,9,6)
    for r in range(rei):
        y=b+.5+r*.47; k=int((w-.35)/.27)
        if r: box('stone',x-hw+.05,y-.09,z,x+hw-.05,y,z+.36,c=False,bev=.02)
        for i in range(k):
            if U(0,1)<.10: continue
            if r==0 and abs(i-(k-1)/2)<1.6: continue
            skull(x+(i-(k-1)/2)*.27+U(-.02,.02),y+.105,z+.2+U(-.03,.03),U(-.35,.35),1.1+U(-.1,.12))
    candles(x,b+.5,z+.36,6,34,.22); bellat(x,ap-.28,z+.3,.40); chainv(x,z+.3,ap-.3,ap+.02,.03); light(x,b+h*.55,z+1.15,34,(1,.58,.28),.25)
for s in(1,-1):
    nische(s*4.0,-264.0,1.9,4.6,4); nische(s*6.0,-304.0,2.9,5.4,5); nische(s*9.9,-304.0,2.5,4.6,4)
    vine(s*7.95,B+.2,-303.96,0,1,5.2,4); vine(s*2.75,B+3.6,-263.96,0,1,3.2,3)
# ---------- Fuenf Rabenhorste: nur mit der Schwinge zu erreichen (Stufe 2.5)
def rabe(x,y,z,ang,s=1.):   # steinerner Rabe als Wegzeichen
    q=Geo(); loft(q,[(-.30,0,.16,.05,.04),(-.12,0,.24,.10,.10),(.06,0,.33,.12,.13),(.18,0,.42,.08,.09),(.26,0,.47,.05,.05)],'stone',None,axis='z',n=9); ball(q,(0,.52,.27),(.075,.075,.09),'stone',None,8,6); loft(q,[(.33,0,.515,.03,.03),(.47,0,.49,.006,.008)],'stone',None,axis='z',n=6)
    for e in(1,-1): loft(q,[(-.42,e*.07,.12,.02,.03),(-.05,e*.13,.33,.03,.10),(.12,e*.12,.40,.02,.05)],'stone',None,axis='z',n=6); tube(q,[(e*.05,.2,.03),(e*.05,0,.06)],[.016,.014],'stone',None,4)
    c,n=math.cos(ang),math.sin(ang); G().add([(x+s*(p[0]*c+p[2]*n),y+s*p[1],z+s*(-p[0]*n+p[2]*c)) for p in q.v],q.f,'stone'); L=len(q.m); G().m[-L:]=q.m
def horst(x0,z0,x1,z1,y,wx,wz,gr):   # Steinbalkon auf Konsolen, Wand liegt in Richtung (wx,wz)
    box('stone',x0,y-.3,z0,x1,y,z1,c=False,bev=.06); box('stone',x0+.08,y-.42,z0+.08,x1-.08,y-.3,z1-.08,c=False,bev=.04); flo(x0,z0,x1,z1,y); kante(x0,y-.3,z0,x1,y,z1)
    n=3
    for i in range(n):
        t=(i+.5)/n
        if wx: z=z0+(z1-z0)*t; w=x1 if wx>0 else x0; v=x0 if wx>0 else x1; P=[(w,y-1.55,z),(w+(v-w)*.3,y-1.15,z),(w+(v-w)*.62,y-.72,z),(w+(v-w)*.86,y-.42,z)]
        else: x=x0+(x1-x0)*t; w=z1 if wz>0 else z0; v=z0 if wz>0 else z1; P=[(x,y-1.55,w),(x,y-1.15,w+(v-w)*.3),(x,y-.72,w+(v-w)*.62),(x,y-.42,w+(v-w)*.86)]
        tub('stone',P,[.19,.17,.15,.13],7); ball(G(),P[0],.21,'stone',None,8,6)
zone='yard'
horst(8.6,-44.6,12.4,-42.0,2.5,0,1,0); rabe(9.0,2.5,-44.2,math.pi*.9,1.25); rabe(12.0,2.5,-44.2,-math.pi*.92,1.25); candles(11.6,2.5,-42.7,7,60,.26); bellat(10.5,2.02,-44.3,.2); vine(10.4,0.1,-42.02,0,-1,5.0,5); light(10.5,4.2,-43.4,45,(1,.6,.3),.3)
zone='nave'
horst(-10.98,-106.2,-8.9,-102.8,Y+2.5,-1,0,0); horst(-10.98,-111.6,-8.9,-108.4,Y+4.9,-1,0,0); rabe(-9.2,Y+2.5,-103.1,2.2,1.2); rabe(-9.2,Y+4.9,-108.7,1.1,1.2); rabe(-9.2,Y+4.9,-111.3,2.2,1.2); candles(-10.5,Y+2.5,-105.8,5,34,.2); candles(-10.5,Y+4.9,-108.9,8,60,.3); light(-9.6,Y+6.6,-110,45,(1,.6,.3),.3)
zone='crypt'
lathe('stone',-9.0,-283.5,[(B-.2,1.2),(B+.3,1.15),(B+.5,.95),(B+1.5,.86),(B+2.1,.92),(B+2.34,1.18),(B+2.5,1.2)],18,fold=(8,.06),sub=2,cap=False); V=[(-9.0,B+2.5,-283.5)]+[(-9.0+1.19*math.sin(a),B+2.5,-283.5+1.19*math.cos(a)) for a in np.linspace(0,2*math.pi,23)[:-1]]; G().add(V,[(0,1+i,1+(i+1)%22) for i in range(22)],'stone',smooth=False); FLO.append(['c',-9.0,-283.5,1.2,B+2.5]); kante(-9.85,B,-284.35,-8.15,B+2.5,-282.65)
rabe(-9.6,B+2.5,-283.9,.6,1.15); candles(-8.6,B+2.5,-284.2,5,36,.2); skull(-9.5,B+2.62,-282.9,.4,1.1)
zone='forge'
horst(14.9,-330.0,17.0,-326.2,K+2.5,1,0,0); rabe(15.2,K+2.5,-326.6,-1.9,1.25); rabe(15.2,K+2.5,-329.6,-1.2,1.25); candles(16.6,K+2.5,-329.4,6,44,.24); light(16,K+4.2,-328,45,(1,.55,.25),.3)
zone='spire'
saeule(14.6,-460.6,1.35,H+3.3,36); lathe('wall',14.6,-460.6,[(H-33,1.1),(H+2.4,1.1)],16,cap=False)
for a in(0,70,140,215,290): t=math.radians(a); pinn(14.6+1.12*math.sin(t),H+3.3,-460.6+1.12*math.cos(t),.34) if a not in(215,) else None
rabe(15.2,H+3.3,-460.0,2.6,1.3); candles(14.9,H+3.3,-461.2,5,40,.2); light(14.4,H+5.2,-460.6,40,(1,.6,.3),.3)
zone='crypt'
# ---------- Vermauerte Nischen: Rahmen an der Wand, die Fuellung ist eine bewegliche Mauer im Spiel
def nische(wx,wz,nx,nz,y,p=26):
    def q(m,u0,y0,d0,u1,y1,d1,c=False,bev=.03):
        X=[wx+nx*d+(-nz)*u for u in(u0,u1) for d in(d0,d1)]; Q=[wz+nz*d+nx*u for u in(u0,u1) for d in(d0,d1)]; box(m,min(X),y0,min(Q),max(X),y1,max(Q),c=c,bev=bev,st=.45) if m=='wall' else box(m,min(X),y0,min(Q),max(X),y1,max(Q),c=c,bev=bev)
        if c: COL.append([round(float(v),3) for v in(min(X),y0,min(Q),max(X),y1,max(Q))])
    W=lambda u,h,d:(wx+nx*d-nz*u,y+h,wz+nz*d+nx*u)
    for e in(1,-1): q('stone',e*.76,y,0,e*1.12,y+2.02,.78,c=True); q('stone',e*.70,y,0,e*1.20,y+.20,.86); q('stone',e*.70,y+1.86,0,e*1.20,y+2.02,.86); tub('stone',[W(e*.94,.2,.80),W(e*.94,1.0,.81),W(e*.94,1.86,.80)],[.085,.075,.085],8); candles(*W(e*1.02,0,1.02),3,p,.10)
    q('stone',-1.24,y+2.02,0,1.24,y+2.30,.90); q('black',-.76,y+.0,.012,.76,y+2.02,.03)
    P=[(-1.16,2.30),(1.16,2.30),(.62,2.78),(0,3.18),(-.62,2.78)]; V=[W(u,h,.72) for u,h in P]+[W(u,h,.0) for u,h in P]; G().add(V,[(0,1,2,4),(4,2,3)]+[(i,5+i,5+(i+1)%5,(i+1)%5) for i in range(1,5)],'stone',smooth=False)
    for e in(1,-1): tub('stone',[W(e*1.16,2.33,.76),W(e*.64,2.80,.77),W(0,3.22,.78)],[.055,.05,.05],6); a=W(e*1.06,2.30,.62); pinn(a[0],a[1],a[2],.42)
    a=W(0,2.52,.82); skull(a[0],a[1],a[2],math.atan2(nx,nz),1.25); a=W(0,3.2,.7); ball(G(),a,.07,'stone',None,8,6)
zone='yard'; nische(-14.2,-42.02,0,-1,0)
zone='nave'; nische(-10.98,-114.4,1,0,5)
zone='crypt'; nische(-11.98,-296.0,1,0,-20)
zone='forge'; nische(-9.0,-353.98,0,1,-23)
zone='spire'; nische(-12.18,-517.9,1,0,40)
zone='crypt'
light(0,B+6.5,-256,170,(.42,.60,1.),1.2); light(0,B+6,-296,120,(.35,.62,.8),1.2); huelle(-7.02,B-.3,-264.02,7.02,B+9,-249.98); huelle(-12.02,B-.3,-304.02,12.02,B+9.5,-265.2)
PROP={}
_post=_post.replace('under.glb','extra.glb').replace('under.blend','extra.blend').replace('under.json','extra.json').replace('dict(bells=BELLS,','dict(').replace('in LIT:\n','in LIT+FREMD:\n',1)
_post=_post.replace("sun.energy=.0;","sun.energy=1.5; sun.color=(.60,.72,1.); sun.angle=.03; _so=bpy.data.objects.new('s',sun); sc.collection.objects.link(_so); _so.rotation_euler=Vector(conv((.34,-.40,.85))).to_track_quat('-Z','Y').to_euler();")
_post=_post.replace("for n,g in PROP.items(): mk('prop_'+n,g)","[bpy.data.objects.remove(o) for o in list(sc.objects) if o.name.startswith('occl_')]\nfor n,g in PROP.items(): mk('prop_'+n,g)")
exec(_post)
