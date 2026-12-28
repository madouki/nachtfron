import bpy, json, math, sys, time, numpy as np
from mathutils import Vector, noise as mn
from geo import *
OUT='/home/claude/game/site/assets/'; R0=np.random.default_rng(77); U=lambda a,b:float(R0.uniform(a,b))
Z={}; zone='yard'; COL=[];CYL=[];FLO=[];LIT=[];FLAME=[];SHAFT=[]
def G():
    return Z.setdefault(zone,Geo())
def col(*b): COL.append([round(float(v),3) for v in (min(b[0],b[3]),min(b[1],b[4]),min(b[2],b[5]),max(b[0],b[3]),max(b[1],b[4]),max(b[2],b[5]))])
def cyl(x,z,r,y0,y1): CYL.append([round(float(v),3) for v in(x,z,r,y0,y1)])
def flo(x0,z0,x1,z1,y,y2=None,ax=None): FLO.append([min(x0,x1),min(z0,z1),max(x0,x1),max(z0,z1),y]+([y2,ax] if ax else []))
def quad(mat,p,u,v,st=1.3,g=None):
    p,u,v=map(lambda a:np.array(a,float),(p,u,v)); a=max(1,round(np.linalg.norm(u)/st)); b=max(1,round(np.linalg.norm(v)/st))
    V=[p+u*i/a+v*j/b for j in range(b+1) for i in range(a+1)]; F=[(j*(a+1)+i,j*(a+1)+i+1,(j+1)*(a+1)+i+1,(j+1)*(a+1)+i) for j in range(b) for i in range(a)]
    (g or G()).add(V,F,mat,smooth=False)
def box(mat,x0,y0,z0,x1,y1,z1,c=True,st=1.3,skip='',bev=0,g=None):
    x0,x1=min(x0,x1),max(x0,x1);y0,y1=min(y0,y1),max(y0,y1);z0,z1=min(z0,z1),max(z0,z1); X,Y,W=x1-x0,y1-y0,z1-z0; b=bev
    q=lambda *a:quad(mat,*a,st,g)
    if 'S' not in skip: q((x0+b,y0+b,z1),(X-2*b,0,0),(0,Y-2*b,0))
    if 'N' not in skip: q((x1-b,y0+b,z0),(-X+2*b,0,0),(0,Y-2*b,0))
    if 'E' not in skip: q((x1,y0+b,z1-b),(0,0,-W+2*b),(0,Y-2*b,0))
    if 'W' not in skip: q((x0,y0+b,z0+b),(0,0,W-2*b),(0,Y-2*b,0))
    if 'T' not in skip: q((x0+b,y1,z1-b),(X-2*b,0,0),(0,0,-W+2*b))
    if 'B' not in skip: q((x0+b,y0,z0+b),(X-2*b,0,0),(0,0,W-2*b))
    if b:
        q((x0+b,y1-b,z1),(X-2*b,0,0),(0,b,-b)); q((x1-b,y1-b,z0),(-X+2*b,0,0),(0,b,b)); q((x1,y1-b,z1-b),(0,0,-W+2*b),(-b,b,0)); q((x0,y1-b,z0+b),(0,0,W-2*b),(b,b,0))
        q((x0,y0+b,z1-b),(b,0,b),(0,Y-2*b,0)); q((x1-b,y0+b,z1),(b,0,-b),(0,Y-2*b,0)); q((x1,y0+b,z0+b),(-b,0,-b),(0,Y-2*b,0)); q((x0+b,y0+b,z0),(-b,0,b),(0,Y-2*b,0))
    if c: col(x0,y0,z0,x1,y1,z1)
def lathe(mat,x,z,prof,n=16,fold=None,g=None,y=0,sub=1,cap=True):
    loft(g or G(),[(y+a,x,z,r,r) for a,r in prof],mat,None,n=n,sub=sub,fold=fold,cap=cap)
def tub(mat,P,r,n=6,g=None,cap=True): tube(g or G(),P,r,mat,None,n,cap)
def arcy(d,a,k=1.): return k*math.sqrt(max(0,(2*a)**2-(a+abs(d))**2))
def wallx(ax,c0,c1,pos,th,y0,y1,ops=(),mat='wall',c=True,trim=True,glass=None,k=1.,cy=None):
    """Wand entlang x oder z mit Spitzbogenoeffnungen (mitte,halbbreite,sohle,kaempfer)"""
    B=lambda a,b,h0,h1,cc: box(mat,*((a,h0,pos-th/2,b,h1,pos+th/2) if ax=='x' else (pos-th/2,h0,a,pos+th/2,h1,b)),c=cc)
    P=lambda t,y,o:(t,y,pos+o) if ax=='x' else (pos+o,y,t)
    t=c0
    for m,a,s,sp in sorted(ops):
        B(t,m-a,y0,y1,c); t=m+a
        if s>y0: B(m-a,m+a,y0,s,c)
        if s>y0 and c: COL.append(COL.pop()[:4]+[y1]+[COL[-1][5]] if 0 else COL.pop()); b=COL[-1]; b[4]=y1 if s-y0>1.6 else b[4]
        N=14; ds=np.linspace(-a,a,N+1)
        for d0,d1 in zip(ds,ds[1:]):
            h0,h1=sp+arcy(d0,a,k),sp+arcy(d1,a,k)
            for o,sg in((th/2,1),(-th/2,-1)):
                v=[P(m+d0,h0,o),P(m+d1,h1,o),P(m+d1,y1,o),P(m+d0,y1,o)]; f=(0,1,2,3) if (sg>0)==(ax=='x') else (3,2,1,0); G().add(v,[f],mat,smooth=False)
            v=[P(m+d0,h0,-th/2),P(m+d1,h1,-th/2),P(m+d1,h1,th/2),P(m+d0,h0,th/2)]; G().add(v,[(0,1,2,3) if ax=='x' else (3,2,1,0)],mat,smooth=False)
        if c: 
            b=(m-a,sp+arcy(0,a,k)*.8,pos-th/2,m+a,y1,pos+th/2) if ax=='x' else (pos-th/2,sp+arcy(0,a,k)*.8,m-a,pos+th/2,y1,m+a); col(*b)
        if trim:
            for o in(th/2+.02,-th/2-.02):
                for q,r in((0,.11),(.2,.07)):
                    aa=a+q; tub('stone',[P(m-aa,s,o),P(m-aa,sp,o)]+[P(m+d,sp+arcy(d,aa,k),o) for d in np.linspace(-aa,aa,17)]+[P(m+aa,s,o)],r)
        if glass:
            ap=arcy(0,a,k); H=sp+ap-s; V=[];F=[];uv=[]; N=12
            for i,d in enumerate(np.linspace(-a,a,N+1)):
                for y in(s,sp+arcy(d,a,k)): V.append(P(m+d,y,0)); uv.append(((d+a)/(2*a),(y-s)/H))
            for i in range(N): F.append((2*i,2*i+2,2*i+3,2*i+1))
            G().add(V,F,glass,uv,None,False); fr='stone'; tub(fr,[P(m,s,0),P(m,sp+ap*.35,0)],.07)
            for e in(-1,1): tub(fr,[P(m+e*a/2+d,sp-.0+arcy(d,a/2,k)*.8,0) for d in np.linspace(-a/2,a/2,9)],.06)
            tub(fr,[P(m+.27*a*2*.5*math.sin(q),sp+ap*.55+.27*a*math.cos(q),0) for q in np.linspace(0,6.283,17)],.055,cap=False)
            for y in np.arange(s+1.1,sp,1.1): tub('iron',[P(m-a,y,0),P(m+a,y,0)],.018,4)
    B(t,c1,y0,y1,c)
def light(x,y,z,p=60,c=(1,.52,.2),r=.12): LIT.append((x,y,z,p,c,r))
def flame(x,y,z,s=1.): FLAME.append([round(x,3),round(y,3),round(z,3),round(s,2)])
def candle(x,y,z,h=.2,r=.03):
    lathe('wax',x,z,[(0,r*1.5),(.02,r*1.1),(h,r),(h+.004,r*.2)],8,y=y); flame(x,y+h+.05,z,.55)
def candles(x,y,z,n=7,p=30,s=.35):
    for i in range(n): a=i*2.4; q=s*math.sqrt(i/n); candle(x+q*math.sin(a),y,z+q*math.cos(a),U(.08,.32),U(.022,.04))
    light(x,y+.55,z,p)
def candelabra(x,y,z,p=70):
    lathe('iron',x,z,[(0,.24),(.05,.22),(.09,.06),(.7,.03),(.75,.06),(.8,.03),(1.5,.028),(1.56,.05)],10,y=y)
    for i in range(6): 
        a=i*1.047; q=.34; tub('iron',[(x,y+1.4,z),(x+q*.6*math.sin(a),y+1.32,z+q*.6*math.cos(a)),(x+q*math.sin(a),y+1.52,z+q*math.cos(a))],.014,5); candle(x+q*math.sin(a),y+1.53,z+q*math.cos(a),U(.1,.2),.024)
    candle(x,y+1.56,z,.2,.026); light(x,y+2.05,z,p); cyl(x,z,.25,y,y+1.6)
def brazier(x,y,z,p=170):
    lathe('iron',x,z,[(0,.32),(.05,.3),(.1,.07),(.85,.05),(.95,.16),(1.15,.42),(1.3,.46),(1.27,.41),(1.12,.3)],14,y=y); flame(x,y+1.42,z,2.6); light(x,y+1.9,z,p,(1,.45,.15),.25); cyl(x,z,.4,y,y+1.3)
def torch(x,y,z,nx,nz,p=70):
    tub('iron',[(x,y-.3,z),(x+nx*.3,y-.1,z+nz*.3),(x+nx*.34,y+.1,z+nz*.34)],.03); lathe('iron',x+nx*.34,z+nz*.34,[(0,.05),(.18,.12),(.2,.1)],8,y=y); flame(x+nx*.34,y+.32,z+nz*.34,1.5); light(x+nx*.5,y+.55,z+nz*.5,p)
def merlons(ax,a,b,pos,y,th=.6):
    n=max(1,round((b-a)/2)); s=(b-a)/n
    for i in range(n):
        t=a+s*(i+.2); p=(t,y,pos-th/2,t+s*.6,y+1.15,pos+th/2) if ax=='x' else (pos-th/2,y,t,pos+th/2,y+1.15,t+s*.6); box('stone',*p,c=False,bev=.06)
    p=(a,y,pos-th/2,b,y+.45,pos+th/2) if ax=='x' else (pos-th/2,y,a,pos+th/2,y+.45,b); box('wall',*p,c=False); q=(a,y,pos-th/2,b,y+1.2,pos+th/2) if ax=='x' else (pos-th/2,y,a,pos+th/2,y+1.2,b); col(*q)
def tower(x,z,r,y0,h,roof=True,win=True,c=True,n=20):
    P=[(y0+i*2.4,r) for i in range(int(h/2.4)+1)]+[(y0+h,r)]; lathe('wall',x,z,P,n,cap=False); lathe('stone',x,z,[(y0+h-.9,r+.02),(y0+h-.4,r+.35),(y0+h,r+.4),(y0+h+.05,r+.38)],n,cap=False)
    for f in(.33,.66): lathe('stone',x,z,[(y0+h*f-.2,r+.0),(y0+h*f-.08,r+.14),(y0+h*f+.08,r+.14),(y0+h*f+.2,r)],n,cap=False)
    if roof:
        lathe('roof',x,z,[(y0+h,r+.75),(y0+h+r*.5,r*.86),(y0+h+r*1.8,r*.5),(y0+h+r*3.6,r*.12),(y0+h+r*4.0,.03)],n,sub=2,cap=False); tub('iron',[(x,y0+h+r*3.9,z),(x,y0+h+r*3.9+2,z)],.05); ball(G(),(x,y0+h+r*3.9+1,z),.18,'iron',None,8,5)
    if win:
        for k in range(int(h/7)):
            for a in(0,1.57,3.14,4.71):
                if U(0,1)<.6:
                    yy=y0+5+k*7; s,co=math.sin(a),math.cos(a); X=np.array((co,0,-s))*.34; q=np.array((x+s*(r+.03),yy,z+co*(r+.03))); G().add([q-X,q+X,q+X+(0,1.4,0),q+(0,1.95,0),q-X+(0,1.4,0)],[(0,1,2,3,4)],'lit',smooth=False); tub('stone',[q-X*1.2,q-X*1.2+(0,1.4,0),q+(0,2.1,0),q+X*1.2+(0,1.4,0),q+X*1.2],.08)
    if c: cyl(x,z,r,y0,y0+h)
def figure(x,y,z,ang,s=1.4,mat='stone',g=None):
    """verhuellte Steinfigur mit Glocke"""
    q=Geo(); loft(q,[(0,0,0,.34,.32),(.5,0,0,.27,.25),(1.0,0,0,.2,.16),(1.35,0,0,.235,.15),(1.48,0,0,.2,.13),(1.54,0,0,.1,.1)],mat,None,n=36,sub=4,fold=(9,.07,0)); loft(q,[(1.5,0,.0,.13,.12),(1.66,0,.02,.115,.135),(1.8,0,0,.09,.11),(1.86,0,-.02,.01,.02)],mat,None,n=18)
    ball(q,(0,1.655,.085),(.065,.09,.055),'black',None,10,6)
    for e in(1,-1): tube(q,[(e*.22,1.42,0),(e*.25,1.15,.06),(e*.06,1.08,.27)],[.075,.08,.05],mat,None,10)
    tube(q,[(0,1.12,.29),(0,1.04,.29),(0,.95,.29),(0,.88,.29)],[.02,.07,.085,.12],mat,None,14); c,n=math.cos(ang),math.sin(ang); V=[(x+s*(p[0]*c+p[2]*n),y+s*p[1],z+s*(-p[0]*n+p[2]*c)) for p in q.v]
    (g or G()).add(V,q.f,mat); 
    gg=g or G(); L=len(q.m); gg.m[-L:]=q.m
def statue(x,y,z,ang,s=1.4,h=1.2):
    box('stone',x-.62,y,z-.62,x+.62,y+.22,z+.62,c=False,bev=.05); box('stone',x-.5,y+.2,z-.5,x+.5,y+h-.12,z+.5,c=False,bev=.05); box('stone',x-.6,y+h-.14,z-.6,x+.6,y+h,z+.6,c=False,bev=.05); figure(x,y+h,z,ang,s); cyl(x,z,.7,y,y+3)
def rockp(x,y,z,r,mat='rock',sq=.7):
    q=Geo(); ball(q,(0,0,0),1,mat,None,12,8); sd=U(0,99); V=[]
    for p in q.v:
        v=Vector(p); k=1+.45*mn.noise(v*1.3+Vector((sd,0,0)))+.15*mn.noise(v*3.7+Vector((sd,3,0))); V.append((x+r*k*v.x,y+r*k*v.y*sq,z+r*k*v.z))
    G().add(V,q.f,mat,smooth=True)
def tree(x,y,z,s=1.):
    def br(p,d,r,l,dep):
        P=[np.array(p)];R=[r]
        for i in range(4):
            d=d+R0.normal(0,.2,3)+np.array((0,.05,0)); d/=np.linalg.norm(d); P.append(P[-1]+d*l/4); R.append(r*(1-.13*(i+1)))
        tub('bark',P,R,7 if dep<2 else 4)
        if dep<4:
            for i in range(3 if dep<2 else 2): e=d+R0.normal(0,.62,3)+np.array((0,.12,0)); br(P[-1-(i%2)],e/np.linalg.norm(e),R[-1]*.72,l*.7,dep+1)
    br((x,y-.2,z),np.array((U(-.15,.15),1,U(-.15,.15))),.24*s,2.4*s,0); cyl(x,z,.3*s,y,y+3)
def tomb(x,z,a,k):
    q=Geo(); h=U(.7,1.25); w=U(.3,.42)
    if k==0: pr=[(-w,0),(w,0),(w,h*.7)]+[(w*math.cos(t),h*.7+w*.9*math.sin(t)) for t in np.linspace(.2,2.94,9)]+[(-w,h*.7)]
    else: pr=[(-w,0),(w,0),(w,h*.75),(w*.55,h*.95),(0,h*1.25),(-w*.55,h*.95),(-w,h*.75)]
    n=len(pr); t=.09; V=[(p[0],p[1],t) for p in pr]+[(p[0],p[1],-t) for p in pr]; F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]
    c,s=math.cos(a),math.sin(a); l=U(-.14,.14); l2=U(-.12,.12); V=[(p[0]+l*p[1],p[1]-.05,p[2]+l2*p[1]) for p in V]; G().add([(x+p[0]*c+p[2]*s,p[1],z-p[0]*s+p[2]*c) for p in V],F,'stone',smooth=False); cyl(x,z,.38,0,1.1)
    for i in range(2): rockp(x+U(-.6,.6),-.02,z+U(.3,.7),U(.07,.16))
def banner(x,y,z,ax,w=1.5,h=5,sg=1):
    N,M=8,14; V=[];uv=[]
    for j in range(M+1):
        for i in range(N+1):
            u,v=i/N,j/M; o=.10*math.sin(u*9+v*3)*v; yy=y-h*v-(.55*(1-abs(2*u-1)) if j==M else 0); V.append((x+(u-.5)*w,yy,z+o) if ax=='x' else (x+o,yy,z+(u-.5)*w)); uv.append((u,1-v))
    G().add(V,[(j*(N+1)+i,(j+1)*(N+1)+i,(j+1)*(N+1)+i+1,j*(N+1)+i+1) for j in range(M) for i in range(N)],'banner',uv); tub('iron',[(x-w*.58,y+.03,z),(x+w*.58,y+.03,z)] if ax=='x' else [(x,y+.03,z-w*.58),(x,y+.03,z+w*.58)],.035)
def steps(ax,a,b,c0,c1,y0,y1,mat='stone'):
    """Treppe: a->b entlang Achse (Richtung Aufstieg)"""
    n=round((y1-y0)/.2); 
    for i in range(n):
        t0=a+(b-a)*i/n; t1=a+(b-a)*(i+1)/n; h=y0+(y1-y0)*(i+1)/n; nose=-.03*np.sign(b-a)
        p=(c0,h-.32 if i else y0-.1,t0+nose,c1,h,t1) if ax=='z' else (t0+nose,h-.32 if i else y0-.1,c0,t1,h,c1); box(mat,*p,c=False,st=1.6,skip='B')
    if ax=='z': flo(c0,a,c1,b,*((y0,y1) if a<b else (y1,y0)),'z')
    else: flo(a,c0,b,c1,*((y0,y1) if a<b else (y1,y0)),'x')
def ground(mat,x0,z0,x1,z1,y,st=1.,amp=0.,skipf=None):
    a=round((x1-x0)/st);b=round((z1-z0)/st); V=[(x0+(x1-x0)*i/a,y+(amp*mn.noise(Vector((i*.31,j*.31,y))) if 0<i<a and 0<j<b else 0),z0+(z1-z0)*j/b) for j in range(b+1) for i in range(a+1)]
    G().add(V,[(j*(a+1)+i,(j+1)*(a+1)+i,(j+1)*(a+1)+i+1,j*(a+1)+i+1) for j in range(b) for i in range(a)],mat,smooth=True)
def cliff(x0,z0,x1,z1,y,depth=46,flare=9,st=1.6,seed=0,skirt=0):
    P=[]; 
    for (ax,az),(bx,bz) in zip([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],[(x1,z0),(x1,z1),(x0,z1),(x0,z0)]):
        n=max(1,round(math.hypot(bx-ax,bz-az)/st)); P+=[(ax+(bx-ax)*i/n,az+(bz-az)*i/n) for i in range(n)]
    cx,cz=(x0+x1)/2,(z0+z1)/2; L=14; V=[]
    for j in range(L+1):
        t=j/L; yy=y-depth*t**1.4
        for x,z in P:
            d=np.array((x-cx,z-cz)); d/=np.linalg.norm(d); w=Vector((x*.13+seed,yy*.11,z*.13)); k=(flare*t**.8+4.5*mn.noise(w)*min(1,t*5)+1.8*mn.noise(w*3.1)*min(1,t*6)) if j else skirt; V.append((x+d[0]*k,yy,z+d[1]*k))
    n=len(P); G().add(V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(L) for i in range(n)],'rock',smooth=False)
# ===================== 1 Friedhof
zone='grave'
ground('dirt',-15,0,15,27,0,.9,.10); flo(-15,0,15,27,0); cliff(-15,0,15,27,0,seed=1,skirt=.05)
for i in range(13):
    for k in(-1,0,1):
        if U(0,1)<.86: x=k*1.05+U(-.1,.1); z=1.2+i*1.75+U(-.1,.1); box('floor',x-.48,-.1,z-.78,x+.48,.045+U(0,.03),z+.78,c=False,bev=.03)
for i in range(30):
    x=U(-13,13); z=U(2.5,25)
    if abs(x)<2.6 or (abs(x-5)<2.6 and abs(z-17)<2.6) or(abs(x)<4 and z>20): continue
    tomb(x,z,U(-.3,.3)+(math.pi if z<13 else 0),i%2)
for x,z,s in((-11,20,1.3),(12,8,1.15),(-12.5,6,1.0),(10.5,24,.9),(-5,24.5,.8)): tree(x,0,z,s)
def fence(ax,a,b,pos):
    n=round((b-a)/.32)
    for i in range(n+1):
        t=a+(b-a)*i/n; big=i%9==0; h=2.0 if big else 1.55+.1*(i%2); r=.05 if big else .016; p=lambda y:(t,y,pos) if ax=='x' else (pos,y,t); tub('iron',[p(0),p(h),p(h+.16)],[r,r,.002],4)
    for y in(.25,1.35): tub('iron',[(a,y,pos),(b,y,pos)] if ax=='x' else [(pos,y,a),(pos,y,b)],.022,4)
    col(*((a,0,pos-.15,b,3,pos+.15) if ax=='x' else (pos-.15,0,a,pos+.15,3,b)))
fence('x',-14.6,14.6,26.6); fence('z',.4,26.6,-14.6); fence('z',.4,26.6,14.6); fence('x',-14.6,-4.4,.4); fence('x',4.4,14.6,.4)
# Gruft hinter dem Start
box('wall',-3.2,0,24.2,3.2,3.6,26.4); box('stone',-3.5,3.5,24,3.5,3.9,26.6,c=False,bev=.08); G().add([(-3.4,3.9,24.1),(3.4,3.9,24.1),(0,5.6,24.1),(-3.4,3.9,26.5),(3.4,3.9,26.5),(0,5.6,26.5)],[(1,0,2),(0,3,5,2),(4,1,2,5)],'roof',smooth=False)
box('wood',-1,0,24.1,1,2.5,24.25,c=False); tub('stone',[(-1.1,0,24.1),(-1.1,1.8,24.1)]+[(d,1.8+arcy(d,1.1,.7),24.1) for d in np.linspace(-1.1,1.1,11)]+[(1.1,0,24.1)],.12); candles(-2.1,0,23.8,8,45); candles(2.2,0,23.8,6,30)
statue(-3.6,0,1.6,math.pi+.35,1.5); statue(3.6,0,1.6,math.pi-.35,1.5); brazier(-2.6,0,4.2,150); brazier(2.6,0,4.2,150)
for i in range(16): rockp(U(-14,14),-.05,U(1,26),U(.12,.4))
for i in range(7): x,z=[(-7,10),(8,13),(-9,15),(6,6),(-6,4.5),(9,20),(-8,22)][i]; candles(x,0,z,5,16,.25)
# ===================== 2 Bruecke
zone='bridge'
box('floor',-3.6,-.9,-34,3.6,0,0,c=False,st=1.,skip='SN'); flo(-3.6,-34,3.6,0,0)
wallx('z',-34,0,0,6.6,-34,-.85,[(-6,4.4,-34,-12),(-17,4.4,-34,-12),(-28,4.4,-34,-12)],c=False,trim=False)
for s in(1,-1):
    box('stone',s*3.25,0,-34,s*3.75,.85,0,bev=.05); COL[-1][4]=3; box('stone',s*3.15,.85,-34,s*3.85,1.02,0,c=False,bev=.05)
    for z in(-6,-17,-28): statue(s*3.35,.3,z,-s*math.pi/2,1.35,1.0)
    for z in(-11.5,-22.5): lathe('stone',s*3.5,z,[(1,.3),(1.15,.16),(1.6,.12),(1.7,.3),(1.76,.3)],10); flame(s*3.5,2.0,z,1.7); light(s*3.3,2.5,z,95)
for i in range(18): rockp(U(-3,3),.0,U(-33,-1),U(.05,.16))
# ===================== 3 Torhaus und Hof
zone='yard'
for s in(1,-1): tower(s*7.6,-38.5,4.4,-6,24)
wallx('x',-4,4,-36,2.4,0,13,[(0,2.5,0,3.4)]); wallx('x',-4,4,-41,2.0,0,13,[(0,2.5,0,3.4)]); merlons('x',-4,4,-35.2,13)
box('floor',-4.,-.6,-42,4.,0,-34,c=False,st=1.); flo(-4,-42,4,-34,0); box('wall',-4,0,-40,-3.6,8,-37.2); box('wall',3.6,0,-40,4,8,-37.2); quad('wall',(-4,8,-40),(8,0,0),(0,0,3)); torch(-3.6,2.7,-38.6,1,0); torch(3.6,2.7,-38.6,-1,0); banner(-3.2,10.5,-34.6,'x',1.3,4.5); banner(3.2,10.5,-34.6,'x',1.3,4.5)
ground('floor',-18,-78,18,-42,0,1.); flo(-18,-78,18,-42,0); cliff(-20,-150,20,-40,-.4,flare=14,seed=5,st=2.6)
wallx('x',-19,-3.9,-41.4,1.6,-3,9); wallx('x',3.9,19,-41.4,1.6,-3,9)
wallx('z',-79,-41,18.8,1.6,-4,10); wallx('z',-79,-41,-18.8,1.6,-4,10,[(-61,.72,6.9,8.05),(-69,.72,6.9,8.05)],glass='glass'); merlons('z',-79,-41,18.8,10); merlons('x',-18,-12,-41.4,9); merlons('x',12,18,-41.4,9); merlons('z',-79,-41,-18.8,10)
for sx in(1,-1): tower(sx*18.8,-41.4,3.0,-8,24,win=True); tower(sx*19.2,-79,3.6,-8,30)
# Arkaden Ost
wallx('z',-76,-44,13.6,.8,0,6.2,[(-47.5-5*i,1.9,0,2.6) for i in range(6)]); box('stone',13.2,6.2,-76,18.1,6.55,-44,c=False); box('stone',13.0,6.1,-76,13.3,6.7,-44,c=False,bev=.05)
G().add([(13,6.6,-76),(13,6.6,-44),(18.1,9.2,-44),(18.1,9.2,-76)],[(0,1,2,3)],'roof',smooth=False)
for i in range(3): torch(17.95,2.6,-50-10*i,-1,0,60)
for x,z,s in((16.6,-46,1),(16.4,-58,.8),(17,-68,1),(16.6,-73,.8)):
    box('wood',x-s*.45,0,z-s*.45,x+s*.45,s*.9,z+s*.45,bev=.03); lathe('wood',x-.3,z+1.2,[(0,.3),(.45,.38),(.9,.3)],12,sub=3); cyl(x-.3,z+1.2,.38,0,1)
# Brunnen
lathe('stone',0,-60,[(0,3.5),(.12,3.45),(.2,3.2),(.7,3.1),(.82,3.3),(.95,3.3),(.95,2.95),(.45,2.85),(.4,0.01)],32,cap=False); lathe('stone',0,-60,[(.4,.9),(.8,.55),(1.7,.42),(1.9,.7),(2.05,1.35),(2.2,1.45),(2.2,1.3),(2.05,.01)],20); figure(0,2.1,-60,0,1.5); cyl(0,-60,3.35,0,3)
for i in range(6): a=i*1.05; candles(3.15*math.sin(a),.95,-60+3.15*math.cos(a),4,18,.14)
# Westtreppe -> Wehrgang
steps('z',-47,-57,-18,-15.2,0,6); box('wall',-15.2,0,-57,-14.8,1.1,-47,c=False)
for i in range(10): z=-47-i; h=(i+1)*.6; box('wall',-15.2,0,z-1,-14.75,h+.9,z)
box('wall',-18,0,-60,-14.8,5.7,-57,c=False,skip='TW'); col(-18,0,-60,-14.8,5.4,-57.1)
box('floor',-18,5.6,-74,-14.8,6,-57,c=False,st=1.); flo(-18,-74,-14.8,-57,6); wallx('z',-73.4,-60,-15.1,.6,0,5.6,[(-63,1.5,0,2.2),(-69.5,1.5,0,2.2)]); merlons('z',-73.6,-57,-15.,6,.4)
# Nordmauer mit Tor
wallx('x',-18,18,-78.6,1.6,0,12,[(0,2.6,0,3.8)]); wallx('x',-15.2,18,-73.8,.7,0,5.6,[(-10.5,1.8,0,2.6),(-5.6,1.8,0,2.6),(0,2.6,0,3.0),(5.6,1.8,0,2.6),(10.5,1.8,0,2.6)],k=.8)
box('floor',-18,5.6,-77.8,12,6,-73.4,c=False,st=1.); flo(-18,-77.8,12,-73.4,6); merlons('x',-15,12,-73.6,6,.4); merlons('x',-18,18,-78.6,12); col(11.8,6,-77.8,12.2,8,-73.4); box('wall',11.8,5.6,-77.8,12.3,8.4,-73.4,c=False)
torch(-7,8.4,-77.8,0,1,80); torch(7,8.4,-77.8,0,1,80); candles(-17.2,6,-75,7,40,.3); torch(-17.95,8.6,-65,1,0,60); torch(-3.4,3.2,-73.4,0,1,95); torch(3.4,3.2,-73.4,0,1,95); brazier(-9,0,-50,170); brazier(9,0,-50,170); brazier(-9,0,-70,150); brazier(9,0,-70,150)
banner(-3.9,11.2,-77.7,'x',1.6,3.6); banner(3.9,11.2,-77.7,'x',1.6,3.6)
for i in range(34): rockp(U(-13,13),0,U(-72,-43),U(.06,.22),'stone')
for x,z in((-11.5,-54),(6,-66),(11,-61)):
    for i in range(5): rockp(x+U(-.7,.7),.1,z+U(-.6,.6),U(.2,.5),'stone')
    cyl(x,z,.8,0,1)
# ===================== 4 Grosse Treppe und Fassade
zone='stair'
box('floor',-5.4,-.6,-84,5.4,0,-78,c=False,st=1.); flo(-5.4,-84,5.4,-78,0); steps('z',-84,-95,-5.4,5.4,0,5); ground('floor',-6,-97,6,-95,5,1.); flo(-6,-97,6,-95,5)
for s in(1,-1):
    wallx('z',-95.2,-79,s*5.9,1.,-1,8.5); merlons('z',-95,-79,s*5.9,8.5,.5)
    for z,y in((-83,0),(-94,5)): statue(s*4.5,y,z,0 if z<-90 else -s*math.pi/2,1.35,1.1)
    torch(s*5.4,4.2,-87,-s,0,75); torch(s*5.4,7,-92,-s,0,75); tower(s*13.6,-93.5,3.4,-8,50,win=True); tower(s*23,-112,4.6,-20,52,c=False); tower(s*19,-140,3.6,-20,64,c=False)
wallx('x',-11,11,-96.6,1.8,4,15,[(0,2.4,5,8.6)])
# Giebel mit Rosette
def gable(z,th,y0,w,h,rose=None):
    N=22; xs=np.linspace(-w,w,N*2+1); ry,rr=rose or(0,0)
    for x0,x1 in zip(xs,xs[1:]):
        t0,t1=y0+h*(1-abs(x0)/w),y0+h*(1-abs(x1)/w); c0,c1=[math.sqrt(max(0,rr*rr-x*x)) for x in(x0,x1)]
        for zz,fl in((z+th/2,0),(z-th/2,1)):
            for a0,b0,a1,b1 in(((y0,ry-c0,y0,ry-c1),(ry+c0,t0,ry+c1,t1)) if rose and(c0 or c1) else((y0,t0,y0,t1),)):
                v=[(x0,a0,zz),(x1,a1,zz),(x1,b1,zz),(x0,b0,zz)]; G().add(v,[(3,2,1,0) if fl else(0,1,2,3)],'wall',smooth=False)
    if rose:
        n=36; V=[(0,ry,z)]+[(rr*math.sin(i*6.2832/n),ry+rr*math.cos(i*6.2832/n),z) for i in range(n)]; G().add(V,[(0,1+(i+1)%n,1+i) for i in range(n)]+[],'rose',[(.5,.5)]+[(.5+.5*math.sin(i*6.2832/n),.5+.5*math.cos(i*6.2832/n)) for i in range(n)],None,False)
        for zz in(z+th/2+.03,z-th/2-.03,z): tub('stone',[(rr*math.sin(a),ry+rr*math.cos(a),zz) for a in np.linspace(0,6.2832,37)],.17,cap=False)
        tub('stone',[(rr*.32*math.sin(a),ry+rr*.32*math.cos(a),z) for a in np.linspace(0,6.2832,25)],.09,cap=False)
        for i in range(12): a=i*math.pi/6; tub('stone',[(rr*.32*math.sin(a),ry+rr*.32*math.cos(a),z),(rr*.98*math.sin(a),ry+rr*.98*math.cos(a),z)],.07); b=a+math.pi/12; tub('stone',[(rr*.8*math.sin(b)+.2*rr*math.sin(q),ry+rr*.8*math.cos(b)+.2*rr*math.cos(q),z) for q in np.linspace(0,6.2832,13)],.045,cap=False)
    for s in(1,-1): tub('stone',[(s*w*1.02,y0,z+th/2),(0,y0+h*1.02,z+th/2)],.3)
gable(-96.6,1.6,15,11,15,(18.8,3.0))
# ===================== 5 Kathedrale
zone='nave'; Y=5
ground('floor',-11,-151,11,-96,Y,1.); flo(-11,-151,11,-96,Y); ground('carpet',-1.5,-149,1.5,-98,Y+.025,1.)
bz=[-96-9*i for i in range(7)]
for s in(1,-1):
    wallx('z',-150,-96,s*11.6,1.2,-2,14.5,[(-100.5-9*i,1.5,Y+2.2,Y+5.6) for i in range(6)],glass='glass')
    wallx('z',-150,-96,s*6,.9,Y+4,16,[(-100.5-9*i,3.7,Y+4,Y+4.2) for i in range(6)],c=False,k=.72)
    for i,z in enumerate(bz):
        if 0<i<6:
            x=s*6; box('stone',x-.95,Y,z-.95,x+.95,Y+.35,z+.95,c=False,bev=.06); lathe('stone',x,z,[(Y+.35,.86),(Y+.5,.9),(Y+.62,.66),(Y+3.6,.62),(Y+3.75,.7),(Y+4.2,.98),(Y+4.35,.98)],32,fold=(8,.07)); lathe('stone',x-s*.42,z,[(Y+4.2,.2),(Y+8,.17),(Y+10.6,.17),(Y+10.8,.3),(Y+11,.34)],10); cyl(x,z,.85,Y,Y+12)
        P=[(d,16+arcy(d,5.55,.8),z) for d in np.linspace(-5.55,5.55,21)]
        if s>0: tub('stone',P,.24,8)
        tub('stone',[(s*6,Y+4.3,z),(s*8.6,Y+7.3,z),(s*11,Y+4.3,z)],.16)
        if i<6:
            zc=z-4.5
            tub('stone',[(d,16+arcy(d,5.55,.8)-.03,z-4.5+4.5*d/5.55*s) for d in np.linspace(-5.55,5.55,21)],.13,6)
            SHAFT.append([s*10.9,Y+7.4,zc,s]); light(s*10.2,Y+5.2,zc,55,(.35,.55,1) if s>0 else (1,.35,.3),.6)
            if i in(0,2,4): candelabra(s*4.4,Y,z-4.4,80)
            elif i!=5: 
                for k in(-1.6,0,1.6): # Baenke
                    xx=s*3.4; zz=zc+k; box('wood',xx-1.35,Y+.42,zz-.2,xx+1.35,Y+.48,zz+.22,c=False,bev=.015); box('wood',xx-1.35,Y+.5,zz+.2,xx+1.35,Y+1.05,zz+.26,c=False,bev=.015)
                    for e in(-1.38,1.3): box('wood',xx+e,Y,zz-.24,xx+e+.08,Y+1.1,zz+.3,c=False,bev=.015)
                    col(xx-1.4,Y,zz-.25,xx+1.4,Y+1.1,zz+.3)
            torch(s*10.95,Y+3,z-.4,-s,0,45) if i else None
    quad('wall',(s*6 if s>0 else -11,14.5,-150),(5,0,0),(0,0,54),1.8)
    # Dach aussen
    G().add([(s*12.3,14.4,-97),(s*12.3,14.4,-151),(0,30,-151),(0,30,-97)],[(0,1,2,3) if s>0 else(3,2,1,0)],'roof',smooth=False)
    for i in range(1,6): box('wall',s*12.2,-2,bz[i]-.6,s*14,11,bz[i]+.6,c=False)
N=20; ds=np.linspace(-5.6,5.6,N+1); M=36; V=[(d,16+arcy(d,5.6,.8),-96-54*j/M) for j in range(M+1) for d in ds]; G().add(V,[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(M) for i in range(N)],'wall',smooth=True)
wallx('x',-11,11,-150.6,1.6,Y,28,[(0,2.4,Y,Y+3.6)])
for z in(-109.5,-127.5): # Kronleuchter
    y=Y+7.6; tub('iron',[(0,24,z),(0,y,z)],.02,4)
    for r,h in((1.5,0),(.8,.6)):
        tub('iron',[(r*math.sin(a),y+h,z+r*math.cos(a)) for a in np.linspace(0,6.2832,33)],.04,6,cap=False)
        for i in range(12 if r>1 else 6): a=i*6.2832/(12 if r>1 else 6); candle(r*math.sin(a),y+h+.04,z+r*math.cos(a),.2,.03)
        for i in range(4): a=i*1.571; tub('iron',[(0,y+1.3,z),(r*math.sin(a),y+h,z+r*math.cos(a))],.015,4)
    light(0,y+.6,z,300); 
candles(-9.6,Y,-147.5,12,60,.5); candles(9.3,Y,-149,10,50,.5); statue(-9.4,Y,-98.6,.7,1.4,1.1); statue(9.4,Y,-98.6,-.7,1.4,1.1)
for i in range(24): rockp(U(-10,10),Y,U(-148,-98),U(.05,.15),'stone')
# ===================== 6 Orgelrotunde
zone='boss'; CX,CZ,RR=0,-173,21.
N=24; box('floor',-3.2,Y-.4,-153.5,3.2,Y,-150,c=False,st=1.); flo(-3.2,-154,3.2,-150,Y)
rings=[0.01,1.5,3,4.5,6,7.5,9,10.5,12,13.5,15,16.5,18,19.5,21.3]; V=[(r*math.sin(a),Y,CZ+r*math.cos(a)) for r in rings for a in np.linspace(0,2*math.pi,73)[:-1]]; G().add(V,[(j*72+i,(j+1)*72+i,(j+1)*72+(i+1)%72,j*72+(i+1)%72) for j in range(len(rings)-1) for i in range(72)],'floor'); FLO.append(['c',CX,CZ,21.3,Y])
for r in(4.6,4.9,11.6): tub('gold',[(r*math.sin(a),Y+.005,CZ+r*math.cos(a)) for a in np.linspace(0,6.2832,73)],.03,5,cap=False)
for i in range(12): a=i*math.pi/6; tub('gold',[(4.9*math.sin(a),Y+.005,CZ+4.9*math.cos(a)),(11.6*math.sin(a+.26),Y+.005,CZ+11.6*math.cos(a+.26))],.025,5)
for i in range(N):
    a0,a1=(i-.5)*2*math.pi/N,(i+.5)*2*math.pi/N; am=(a0+a1)/2; p=lambda a,y,r=RR:np.array((r*math.sin(a),y,CZ+r*math.cos(a)))
    y0=Y if i else Y+7; quad('wall',p(a1,y0),p(a0,y0)-p(a1,y0),(0,20-(y0-Y),0),1.4)
    q=p(a0,0,RR-.3); lathe('stone',q[0],q[2],[(Y,.75),(Y+.3,.75),(Y+.45,.5),(Y+14,.42),(Y+14.3,.62),(Y+14.8,.75)],12); T=[p(a0,Y+14.8+11*math.sin(t),(RR-.3)*math.cos(t)) for t in np.linspace(0,1.5,11)]; tub('stone',T,.28,7)
    if i not in(0,11,12,13):
        w=1.25; c=p(am,0,RR*math.cos(math.pi/N)-.12); X=(p(a0,0)-p(a1,0)); X/=np.linalg.norm(X); nr=-np.array((math.sin(am),0,math.cos(am))); s0,sp=Y+3.6,Y+9.4; Q=[];uv=[];F=[]
        for k,d in enumerate(np.linspace(-w,w,11)):
            for y in(s0,sp+arcy(d,w)): Q.append(c+X*d+(0,y,0)); uv.append(((d+w)/(2*w),(y-s0)/(sp+arcy(0,w)-s0)))
        for k in range(10): F.append((2*k,2*k+2,2*k+3,2*k+1))
        G().add(Q,F,'glass',uv,None,False); o=nr*.05; tub('stone',[c+X*-w+(0,s0,0)+o,c+X*-w+(0,sp,0)+o]+[c+X*d+(0,sp+arcy(d,w),0)+o for d in np.linspace(-w,w,13)]+[c+X*w+(0,s0,0)+o,c-X*w+(0,s0,0)+o],.16); tub('stone',[c+(0,s0,0)+o,c+(0,sp+1.2,0)+o],.07); l=c+nr*1.4; light(l[0],Y+6.5,l[2],150,(.42,.55,1) if i%2 else (.78,.40,1),.8)
    if i%2 and i not in(1,23,11,13): q=p(am,0,RR-1.6); candles(q[0],Y,q[2],10,60,.5)
V=[];uv=[]
for j in range(9):
    t=j/8*1.5
    for i in range(49): a=i*2*math.pi/48; r=(RR+.1)*math.cos(t); V.append((r*math.sin(a),Y+15+11.2*math.sin(t),CZ+r*math.cos(a)))
G().add(V,[(j*49+i,(j+1)*49+i,(j+1)*49+i+1,j*49+i+1) for j in range(8) for i in range(48)],'wall'); quad('wall',(-3.4,Y,-150.2),(0,0,-3),(0,9,0)); quad('wall',(3.4,Y,-153.2),(0,0,3),(0,9,0)); quad('wall',(-3.4,Y+8,-153),(6.8,0,0),(0,0,2.8))
lathe('wall',0,CZ,[(-8,24),(20,24),(26,24)],24,cap=False); # danach tuer.py laufen lassen: vor dem Durchgang wird diese Mauer aufgeschnitten
lathe('stone',0,CZ,[(25.4,24),(26,24.8),(26.5,24.8)],24,cap=False); lathe('roof',0,CZ,[(26.4,25),(33,20),(42,11),(54,3.5),(66,.1)],24,sub=2,cap=False)
# Orgel
oz=CZ-17.6; box('wood',-7.5,Y,oz-2.2,7.5,Y+2.2,oz+1.2,c=False,bev=.06,st=1.); box('gold',-7.6,Y+2.15,oz-2.2,7.6,Y+2.35,oz+1.3,c=False,bev=.05); box('wood',-1.6,Y+.0,oz+1.2,1.6,Y+1.15,oz+2.1,c=False,bev=.04); box('wax',-1.4,Y+1.15,oz+1.35,1.4,Y+1.2,oz+1.95,c=False); cyl(0,oz,0.1,Y,Y+1)
for x,rz in((-6,3),(-3,3),(0,3.6),(3,3),(6,3)): cyl(x,oz-.2,rz*.62,Y,Y+5)
for i in range(-17,18):
    x=i*.42; k=abs(i)/17; H=(12.5-6.5*math.sin(min(1,k*1.0)*1.4)+2.4*(1 if abs(i) in(8,9,10) else 0)); r=.19-.03*(i%2); z=oz-.4+.45*math.cos(k*5); m='tin'
    tub(m,[(x,Y+2.3,z),(x,Y+3.1,z),(x,Y+3.2,z),(x,Y+3.2+H,z)],[.05,r,r,r],12); tub('gold',[(x,Y+3.1+H,z),(x,Y+3.25+H,z)],r*1.15,12); G().add([(x-r*.6,Y+3.4,z+r*.99),(x+r*.6,Y+3.4,z+r*.99),(x+r*.35,Y+3.75,z+r*1.02),(x-r*.35,Y+3.75,z+r*1.02)],[(0,1,2,3)],'black',smooth=False)
candles(-3.4,Y+2.35,oz+.8,9,50,.3); candles(3.4,Y+2.35,oz+.8,9,50,.3); light(0,Y+4,oz+4,120)

# ===================== Zierrat: Fialen, Wasserspeier, Strebeboegen, Rosenranken
def pinn(x,y,z,s=1.):
    box('stone',x-.3*s,y,z-.3*s,x+.3*s,y+1.1*s,z+.3*s,c=False,bev=.04); lathe('stone',x,z,[(y+1.1*s,.42*s),(y+1.2*s,.42*s),(y+1.25*s,.3*s),(y+3.1*s,.03*s)],8,cap=False); ball(G(),(x,y+3.15*s,z),.09*s,'stone',None,7,5)
    for i in range(4):
        a=i*1.571+.785
        for t in(.25,.5,.75): ball(G(),(x+math.sin(a)*.3*s*(1-t)*.98,y+(1.25+1.85*t)*s,z+math.cos(a)*.3*s*(1-t)*.98),.075*s,'stone',None,5,4)
def garg(x,y,z,ang,s=1.):
    q=Geo(); loft(q,[(-.1,0,.55,.2,.26),(.25,0,.62,.27,.3),(.7,0,.85,.2,.22),(.95,0,.95,.12,.13)],'stone',None,axis='z',n=12); ball(q,(0,1.06,1.08),(.17,.17,.23),'stone',None,12,8); loft(q,[(1.2,0,1.02,.1,.08),(1.45,0,.98,.05,.045)],'stone',None,axis='z',n=8)
    for e in(1,-1):
        tube(q,[(e*.1,1.16,1.0),(e*.2,1.4,.88),(e*.17,1.55,.74)],[.05,.035,.006],'stone',None,6); tube(q,[(e*.17,.8,.72),(e*.26,.4,.92),(e*.2,.05,1.05)],[.085,.06,.07],'stone',None,7); tube(q,[(e*.2,.5,.1),(e*.36,.45,.5),(e*.28,.05,.3)],[.13,.1,.08],'stone',None,7); ball(q,(e*.075,1.1,1.27),.03,'black',None,6,4)
        R=np.array((e*.12,.95,.25)); T=[(e*.75,1.95,.0),(e*1.15,1.35,-.3),(e*.95,.85,-.35),(e*.55,.6,-.2)]; V=[R]+[np.array(t) for t in T]; b=len(V); V+=[v+np.array((0,0,-.05)) for v in V]; F=[(0,i,i+1) for i in range(1,4)]+[(b,b+i+1,b+i) for i in range(1,4)]; q.add(V,F+[f[::-1] for f in F],'stone',smooth=False)
        for t in T: tube(q,[R,t],[.05,.015],'stone',None,5)
    c,n=math.cos(ang),math.sin(ang); G().add([(x+s*(p[0]*c+p[2]*n),y+s*p[1],z+s*(-p[0]*n+p[2]*c)) for p in q.v],q.f,'stone'); L=len(q.m); G().m[-L:]=q.m
def vine(x,y,z,nx,nz,h=4.5,n=5):
    """Dornenranke an einer Wand, Normale (nx,nz)"""
    tx,tz=nz,-nx
    for k in range(n):
        u=U(-.5,.5); P=[(x+tx*u,y,z+tz*u)]; H=h*U(.55,1); m=12
        for i in range(1,m+1): u+=U(-.3,.3)+.04*(k-n/2); o=.05+.05*math.sin(i*1.9+k); P.append((x+tx*u+nx*o,y+H*i/m,z+tz*u+nz*o))
        tub('vine',P,[.05*(1-.75*i/m) for i in range(m+1)],5)
        for i in range(2,m+1):
            for _ in range(5):
                p=np.array(P[i]); a=U(0,6.28); r=U(.06,.34); c=p+np.array((tx*math.cos(a)*r,math.sin(a)*r,tz*math.cos(a)*r))+np.array((nx,0,nz))*U(.03,.12); b=U(0,6.28); w=U(.06,.12); e1=np.array((tx*math.cos(b),math.sin(b),tz*math.cos(b)))*w; e2=np.array((-tx*math.sin(b),math.cos(b),-tz*math.sin(b)))*w*.6+np.array((nx,0,nz))*.03; V=[c-e1,c+e2,c+e1,c-e2]; G().add(V,[(0,1,2,3),(3,2,1,0)],'leaf',smooth=False)
            if U(0,1)<.36: p=np.array(P[i])+np.array((nx,0,nz))*.12; r=U(.05,.085); ball(G(),tuple(p),(r,r*.85,r),'rose_',None,7,5); ball(G(),tuple(p+np.array((nx,0,nz))*r*.55),(r*.6,r*.6,r*.6),'rose_',None,6,4)
zone='yard'
for s in(1,-1):
    garg(s*2.9,13.1,-35.6,0,1.35); garg(s*5.0,24.3,-36.5,s*.5,1.5); garg(s*13.5,12.2,-77.9,0,1.3); garg(s*18.,10.2,-55,-s*1.571,1.25); garg(s*18.,10.2,-68,-s*1.571,1.25)
    for z in(-49,-61.5,-74): pinn(s*18.8,10.4,z,1.15)
    for x in(4.6,9.2): pinn(s*x,12.4,-78.6,1.2)
    vine(s*5.4,0,-42.1,0,-1,6.5,7); vine(s*17.9,0,-46.5,-s,0,6,6)
for x in(-13,-8,-3.2,3.2,8,13): vine(x,0,-73.35,0,1,4.4,4)
for z in(-60,-66.3,-72.5): vine(-14.72,0,z,1,0,4.8,4)
for x in(-9.6,9.6): banner(x,11.4,-77.7,'x',1.7,4.2)
for z in(-48,-54,-60,-66,-72): banner(17.85,9.4,z,'z',1.5,2.6)
zone='bridge'
for s in(1,-1):
    for z in(-3,-14.2,-25.2,-31.5): pinn(s*3.5,1.0,z,.62)
    vine(s*3.2,0,-33.4,0,1,5,5)
zone='grave'
for s in(1,-1): vine(s*2.5,0,23.95,0,-1,3.4,4); garg(s*3.1,3.9,24.5,math.pi,.8); pinn(s*4.4,0,.4,.8)
zone='stair'
for s in(1,-1):
    garg(s*7.4,20,-95.6,s*.35,1.7); pinn(s*11.3,15.2,-96.4,2.0); pinn(s*5.9,8.6,-79.6,1.3); pinn(s*5.9,8.6,-94.6,1.3); banner(s*4.0,17.4,-95.6,'x',1.8,6.5); vine(s*5.35,0,-81,-s,0,5,5)
    for i in range(1,6):
        z=bz[i]; pinn(s*13.1,11,z,1.7); P=[(s*(13+(-6.6)*t),13.2+7.4*math.sin(t*1.5),z) for t in np.linspace(0,1,9)]; tub('stone',P,.3,6)
pinn(0,30,-96.6,1.9)
zone='nave'
for s in(1,-1):
    for i,z in enumerate(bz):
        if 0<i<6: banner(s*4.98,Y+10.4,z,'z',1.25,4.4)
    for i in(1,3,5): candles(s*10.4,Y,bz[i]-1.2,7,28,.35)
zone='boss'
for i in range(2,23,2):
    if i in(12,): continue
    a=i*2*math.pi/24; X=(RR-1.0)*math.sin(a); Zz=CZ+(RR-1.0)*math.cos(a)
    if i in(10,14): continue
    ang=math.atan2(X,Zz-CZ); q=Geo(); garg(X,Y+15,Zz,ang+math.pi,1.1)
# ===================== Radleuchter, Fahnen und steinerne Laeuter
def leuchter(x,y,z,r,top,p=150,n=8):
    tub('iron',[(x+r*math.sin(a),y,z+r*math.cos(a)) for a in np.linspace(0,6.2832,25)],.055,6,cap=False); tub('gold',[(x+r*.94*math.sin(a),y+.10,z+r*.94*math.cos(a)) for a in np.linspace(0,6.2832,25)],.022,5,cap=False)
    for i in range(4): a=i*math.pi/4; tub('iron',[(x+r*math.sin(a),y,z+r*math.cos(a)),(x-r*math.sin(a),y,z-r*math.cos(a))],.03,5)
    for i in range(4): a=i*math.pi/2+.4; tub('iron',[(x+r*math.sin(a),y,z+r*math.cos(a)),(x,y+r*1.25,z)],.022,4)
    lathe('gold',x,z,[(-.52,.01),(-.42,.09),(-.28,.05),(-.12,.17),(0,.19),(.1,.06),(.2,.05)],10,y=y); tub('iron',[(x,y+r*1.25,z),(x,top,z)],.035,5)
    for i in range(n): a=(i+.5)*2*math.pi/n; q=(x+r*math.sin(a),z+r*math.cos(a)); lathe('iron',*q,[(.03,.03),(.10,.12),(.13,.12)],7,y=y); lathe('wax',*q,[(.12,.05),(.40+.10*(i%3),.045),(.41+.10*(i%3),.01)],7,y=y); flame(q[0],y+.49+.10*(i%3),q[1],.95)
    light(x,y+.75,z,p,(1,.55,.23),.5)
def rbanner(x,y,z,a,w,h):
    N_,M_=6,12; X=np.array((math.cos(a),0,-math.sin(a))); D=np.array((math.sin(a),0,math.cos(a))); V=[];uv=[]
    for j in range(M_+1):
        for i in range(N_+1):
            u,v=i/N_,j/M_; o=.09*math.sin(u*8+v*3+a*5)*v; V.append(np.array((x,y-h*v-(.5*(1-abs(2*u-1)) if j==M_ else 0),z))+X*(u-.5)*w-D*o); uv.append((1-u,1-v))
    G().add(V,[(j*(N_+1)+i,(j+1)*(N_+1)+i,(j+1)*(N_+1)+i+1,j*(N_+1)+i+1) for j in range(M_) for i in range(N_)],'banner',uv); e=X*w*.58; tub('iron',[np.array((x,y+.03,z))-e,np.array((x,y+.03,z))+e],.035,5)
zone='nave'
for z in(-105,-117,-129,-141): leuchter(0,Y+7.4,z,1.35,Y+18,130)
zone='boss'
for i in range(6): a=i*math.pi/3+math.pi/6; leuchter(13.2*math.sin(a),Y+8.3+.5*(i%2),CZ+13.2*math.cos(a),1.6,Y+20.5,170)
for i in range(24):
    if i in(0,1,11,12,13): continue
    a=(i-.5)*2*math.pi/24; q=(RR-1.02)*math.sin(a),CZ+(RR-1.02)*math.cos(a)
    if i%2==0: rbanner(q[0],Y+13.4,q[1],a,1.15,6.2)
for i in(4,7,10,15,18,21): a=(i-.5)*2*math.pi/24; statue((RR-1.95)*math.sin(a),Y,CZ+(RR-1.95)*math.cos(a),a+math.pi,1.7,1.5)
# ===================== Burghof: Laternenketten, gestuerzte Glocke, Brunnenwasser
def bellat(x,y,z,s,mat='gold'):
    P=[(0,.01),(-.03,.12),(-.12,.27),(-.35,.36),(-.75,.44),(-.98,.58),(-1.06,.68),(-1.1,.69),(-1.06,.60),(-.7,.40),(-.3,.30),(-.1,.15)]
    lathe(mat,x,z,[(y+a*s,r*s) for a,r in P],24,sub=2,cap=False)
    for t,r in((-.2,.33),(-.9,.52)): lathe(mat,x,z,[(y+(t-.03)*s,r*s),(y+t*s,(r+.03)*s),(y+(t+.03)*s,r*s)],24,cap=False)
def dreh(teil,mitte,ax,az,ay=0):
    global zone
    alt,zone=zone,'tmp'; teil(); q=Z.pop('tmp'); zone=alt; ca,sa,cz,sz,cy_,sy=math.cos(ax),math.sin(ax),math.cos(az),math.sin(az),math.cos(ay),math.sin(ay); V=[]
    for X,Y_,W in q.v:
        Y_,W=Y_*ca-W*sa,Y_*sa+W*ca; X,Y_=X*cz-Y_*sz,X*sz+Y_*cz; X,W=X*cy_+W*sy,-X*sy+W*cy_; V.append((mitte[0]+X,mitte[1]+Y_,mitte[2]+W))
    g=G(); L=len(g.m); g.add(V,q.f,q.m[0]); g.m[L:]=q.m
def laterne(x,y,z):
    tub('iron',[(x,y+.62,z),(x,y+.34,z)],.012,4); lathe('iron',x,z,[(.18,.20),(.34,.02)],6,y=y); lathe('iron',x,z,[(-.24,.02),(-.20,.16),(-.16,.16)],6,y=y)
    for i in range(4): a=i*math.pi/2+.4; tub('iron',[(x+.16*math.sin(a),y-.18,z+.16*math.cos(a)),(x+.19*math.sin(a),y+.19,z+.19*math.cos(a))],.011,4)
    lathe('wax',x,z,[(-.17,.05),(-.05,.045),(-.04,.01)],6,y=y); flame(x,y+.02,z,.72)
def girlande(a,b,sag,n):
    a,b=np.array(a,float),np.array(b,float); f=lambda t:a+(b-a)*t-np.array((0,sag*4*t*(1-t),0)); tub('iron',[f(t) for t in np.linspace(0,1,19)],.028,4)
    for i in range(n): q=f((i+1)/(n+1)); laterne(q[0],q[1]-.62,q[2]); light(q[0],q[1]-.6,q[2],26,(1,.55,.23),.2)
zone='yard'
for z,sg in((-47.5,2.0),(-54.5,2.4),(-65.5,2.4),(-72,1.9)): girlande((-17.9,9.3,z),(13.1,8.2 if z!=-65.5 else 8.6,z-1),sg,6)
for q in((13.1,8.2,-48.5),(13.1,8.2,-55.5),(13.1,8.6,-66.5),(13.1,8.2,-73)): tub('iron',[(q[0],6.4,q[2]),q],.06,5)
for z in(-61,-69): light(-17.2,8.1,z,55,(.55,.42,1),.4)
banner(-17.86,9.4,-50.5,'z',1.7,4.2); banner(-14.66,5.5,-66.2,'z',1.5,3.8); banner(-14.66,5.5,-60.3,'z',1.2,3.4)
for s in(1,-1): banner(s*13.6,8.6,-40.45,'x',1.9,5.6); banner(s*8.3,5.5,-73.25,'x',1.2,3.5); statue(s*4.4,0,-71.4,0,1.45,1.25)
quad('carpet',(-1.25,.022,-42),(2.5,0,0),(0,0,-14.4),1.); quad('carpet',(-1.25,.022,-63.7),(2.5,0,0),(0,0,-13.6),1.)
V=[(0,.84,-60)]+[(2.98*math.sin(i*math.pi/18),.84,-60+2.98*math.cos(i*math.pi/18)) for i in range(36)]; G().add(V,[(0,1+i,1+(i+1)%36) for i in range(36)],'water',None,None,False)
V=[(0,2.16,-60)]+[(1.28*math.sin(i*math.pi/10),2.16,-60+1.28*math.cos(i*math.pi/10)) for i in range(20)]; G().add(V,[(0,1+i,1+(i+1)%20) for i in range(20)],'water',None,None,False)
# Die Hofglocke ist aus dem Stuhl gestuerzt und steckt schraeg im Pflaster
def gross():
    bellat(0,0,0,2.7,'bronze'); ball(G(),(.25,-2.75,-.75),.32,'iron',None,10,7); tub('iron',[(0,0,0),(.25,-2.7,-.72)],.07,6)
    for a in(0,1.57): tub('bronze',[(.42*math.cos(q)*math.cos(a),.02+.42*math.sin(q),.42*math.cos(q)*math.sin(a)) for q in np.linspace(0,math.pi,9)],.085,6)
    tub('black',[(1.90*math.sin(b),y_,1.90*math.cos(b)) if y_<-2.6 else (r_*2.7*math.sin(b),y_,r_*2.7*math.cos(b)) for y_,b,r_ in((-2.98,.62,.70),(-2.65,.55,.60),(-2.3,.66,.50),(-2.02,.56,.462),(-1.6,.63,.425))],[.07,.06,.05,.035,.01],5)
dreh(gross,(-12.1,2.35,-60.6),-1.17,0,.55); cyl(-10.9,-58.5,1.75,0,3); cyl(-11.8,-60.1,1.2,0,3); light(-8.2,.8,-55.6,9,(1,.5,.2),.3); candles(-8.2,0,-60.6,9,9,.5)
for a,b,rr in(((-12.9,.12,-60.8),(-9.2,.3,-61.6),.17),((-13.2,.1,-55.7),(-10.1,1.5,-60.9),.15),((-8.7,.13,-56.2),(-7.9,.13,-59.0),.13)): tub('wood',[a,b],rr,6)
for i in range(16): a=i*.4; rockp(-10.9+(1.9+U(0,.5))*math.sin(a),.02,-58.2+(1.9+U(0,.5))*math.cos(a),U(.14,.42),'stone')
tree(-12.2,0,-44.9,1.45); tree(11.7,0,-65,1.35)
for x,z in((-7.4,-66.8),(7.6,-58.6)):
    for e in(1,-1): tub('wood',[(x+e*1.05,0,z),(x+e*.95,3.45,z)],[.13,.10],6); tub('wood',[(x+e*1.0,.9,z-.55),(x+e*1.0,.06,z+.0),(x+e*1.0,.9,z+.55)],.05,5); box('stone',x+e*1.05-.24,0,z-.24,x+e*1.05+.24,.2,z+.24,c=False,bev=.03); cyl(x+e*1.05,z,.2,0,3)
    tub('wood',[(x-1.3,3.4,z),(x+1.3,3.4,z)],.12,6)
# ===================== bewegliche Teile
PROP={}
g=PROP['gate']=Geo()
for i in range(11): x=-2.5+.5*i; tub('iron',[(x,.05,0),(x,.35,0),(x,7.2,0)],[.004,.045,.045],6,g)
for y in np.arange(.7,7.3,.65): box('iron',-2.6,y-.04,-.03,2.6,y+.04,.03,c=False,g=g)
g=PROP['lever']=Geo(); box('stone',-.4,0,-.25,.4,.8,.25,c=False,bev=.05,g=g); lathe('iron',0,0,[(.8,.2),(.86,.2),(.9,.1)],12,g=g)
g=PROP['leverarm']=Geo(); tub('iron',[(0,0,0),(0,1.0,0)],.035,8,g); ball(g,(0,1.02,0),.085,'gold',None,10,6)
g=PROP['shrine']=Geo(); lathe('stone',0,0,[(0,.95),(.1,.93),(.14,.8),(.26,.78),(.3,.6),(.34,.55)],20,g=g)
for s in(1,-1): tub('iron',[(s*.5,.3,0),(s*.52,1.2,0),(s*.4,1.75,0),(0,2.15,0)],[.05,.04,.035,.03],8,g)
tub('iron',[(0,2.1,0),(0,2.4,0)],[.05,.004],6,g); lathe('gold',0,0,[(1.95,.01),(1.92,.05),(1.86,.12),(1.7,.16),(1.5,.19),(1.38,.27),(1.36,.28),(1.38,.24),(1.6,.12)],20,g=g,sub=2,cap=False); ball(g,(0,1.36,0),.05,'iron',None,8,6)
sv=zone
for i in range(9): 
    a=i*.7; q=Geo(); ball(q,(0,0,0),.11,'rock',None,7,5); r=.3 if i else 0; g.add([(p[0]+r*math.sin(a),p[1]+.36,p[2]+r*math.cos(a)) for p in q.v],q.f,'ember' if i%2==0 else 'rock',smooth=False)
# ===================== Blender
SC=dict(wall=4.6,floor=4.2,stone=2.6,rock=9,dirt=7,roof=3.6,wood=1.8,carpet=1.5); ALB=dict(vine=.06,leaf=(.05,.09,.04),rose_=(.35,.02,.03),wall=.33,floor=.24,stone=.38,rock=.2,dirt=.2,roof=.12,wood=.12,carpet=(.18,.02,.03),banner=(.2,.02,.03),wax=.7,gold=(.5,.32,.12),tin=.5)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; conv=lambda p:(p[0],-p[2],p[1])
def mk(name,g,mat=None):
    ids=[i for i,m in enumerate(g.m) if mat is None or m==mat]; used={}; F=[]
    for i in ids: F.append([used.setdefault(v,len(used)) for v in g.f[i]])
    ks=list(used); me=bpy.data.meshes.new(name); me.from_pydata([conv(g.v[k]) for k in ks],[],F); mats=[mat] if mat else sorted(set(g.m))
    for m in mats:
        x=bpy.data.materials.get(m)
        if not x:
            x=bpy.data.materials.new(m); x.use_nodes=True; a=ALB.get(m,.12); a=(a,)*3 if np.isscalar(a) else a; x.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*a,1); x.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=1
        me.materials.append(x)
    me.polygons.foreach_set('use_smooth',[g.sm[i] for i in ids]); me.polygons.foreach_set('material_index',[mats.index(g.m[i]) for i in ids]); me.update()
    n=len(me.loops); li=np.empty(n,int); me.loops.foreach_get('vertex_index',li); uv=me.uv_layers.new(name='UVMap')
    if mat in('glass','rose','banner'): UV=np.array(g.uv)[np.array(ks)[li]]
    else:
        co=np.array([g.v[k] for k in ks])[li]; nr=np.empty(len(me.polygons)*3); me.polygons.foreach_get('normal',nr); nr=np.abs(nr.reshape(-1,3)); tot=np.empty(len(me.polygons),int); me.polygons.foreach_get('loop_total',tot); ax=np.repeat(np.argmax(nr*[1,1,1.02],1),tot)  # 0:x 1:z 2:y
        s=SC.get(mat,1.2); UV=np.where((ax==2)[:,None],co[:,[0,2]]*[1,-1],np.where((ax==0)[:,None],co[:,[2,1]],co[:,[0,1]]))/s
    uv.data.foreach_set('uv',UV.ravel()); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
OB=[]
for zn,g in Z.items():
    for m in sorted(set(g.m)): OB.append(mk(zn+'_'+m,g,m))
nv=sum(len(o.data.vertices) for o in OB); print('## verts',nv,'faces',sum(len(o.data.polygons) for o in OB),'objs',len(OB),'lights',len(LIT),'flames',len(FLAME))
skip={'glass','rose','lit','black','water'}
for o in OB:
    if o.name.split('_',1)[1] in skip: o.visible_shadow=False; o.hide_render=True
for x,y,z,p,c,r in LIT:
    l=bpy.data.lights.new('l','POINT'); l.energy=p; l.color=c; l.shadow_soft_size=r; q=bpy.data.objects.new('l',l); q.location=conv((x,y,z)); sc.collection.objects.link(q)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.32,.45,.72,1); bg.inputs[1].default_value=.42
sun=bpy.data.lights.new('s','SUN'); sun.energy=.0; sc.render.engine='CYCLES'; sc.cycles.samples=int(sys.argv[1]) if len(sys.argv)>1 else 48; sc.cycles.max_bounces=3; sc.cycles.diffuse_bounces=3; sc.cycles.sample_clamp_indirect=4; sc.cycles.use_light_tree=True; sc.render.bake.target='VERTEX_COLORS'
t=time.time(); bpy.ops.object.select_all(action='DESELECT'); BK=[o for o in OB if o.name.split('_',1)[1] not in skip]
for o in BK: a=o.data.color_attributes.new('bake','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=a; o.select_set(True)
bpy.context.view_layer.objects.active=BK[0]
bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS'); print('## bake',round(time.time()-t))
for o in BK:
    me=o.data; n=len(me.vertices); c=np.empty(n*4,np.float32); me.color_attributes['bake'].data.foreach_get('color',c); c=c.reshape(-1,4)[:,:3]
    e=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',e); e=e.reshape(-1,2)
    for _ in range(2):  # Rauschen glaetten
        s=c*1.5; k=np.full(n,1.5); np.add.at(s,e[:,0],c[e[:,1]]); np.add.at(s,e[:,1],c[e[:,0]]); np.add.at(k,e[:,0],1); np.add.at(k,e[:,1],1); c=s/k[:,None]
    c=np.sqrt(np.clip(c,0,16))/4; li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li)
    for nm,A in(('b1',np.c_[c[:,0],1-c[:,1]]),('b2',np.c_[c[:,2],np.zeros(n)])): me.uv_layers.new(name=nm).data.foreach_set('uv',A[li].astype(np.float32).ravel())
    me.color_attributes.remove(me.color_attributes['bake']); me.uv_layers.active_index=0
    if o is BK[0]: print('## mean',c.mean(0))
for n,g in PROP.items(): mk('prop_'+n,g)
bpy.ops.object.select_all(action='DESELECT')
for o in sc.objects:
    if o.type=='MESH': o.hide_render=False; o.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT+'castle.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_materials='EXPORT',export_vertex_color='NONE')
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/game/blend/castle.blend')
json.dump(dict(col=COL,cyl=CYL,flo=FLO,flame=FLAME,shaft=SHAFT,lights=[[round(float(v),2) for v in l[:4]]+list(l[4]) for l in LIT]),open(OUT+'level.json','w'),separators=(',',':'))
