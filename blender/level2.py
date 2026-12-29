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
zone='crypt'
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

B=-20.; C=B-3; BELLS=[]
def skull(x,y,z,a,s=1.):
    q=Geo(); ball(q,(0,.02,-.01),(.085,.09,.105),'skull',None,8,5); ball(q,(0,-.065,.045),(.05,.045,.05),'skull',None,6,4)
    for e in(1,-1): ball(q,(e*.034,.005,.083),(.024,.024,.016),'black',None,5,3)
    c,n=math.cos(a),math.sin(a); G().add([(x+s*(p[0]*c+p[2]*n),y+s*p[1],z+s*(-p[0]*n+p[2]*c)) for p in q.v],q.f,'stone'); G().m[-len(q.m):]=q.m
def chainv(x,z,y0,y1,r=.05):
    n=int((y1-y0)/(r*5))
    for i in range(n):
        y=y0+(i+.5)*r*5; u=(1,0) if i%2 else (0,1); tub('iron',[(x+u[0]*r*1.3*math.sin(a),y+r*3.3*math.cos(a),z+u[1]*r*1.3*math.sin(a)) for a in np.linspace(0,2*math.pi,7)],r*.42,4,cap=False)
def bellat(x,y,z,s,mat='gold'):
    P=[(0,.01),(-.03,.12),(-.12,.27),(-.35,.36),(-.75,.44),(-.98,.58),(-1.06,.68),(-1.1,.69),(-1.06,.60),(-.7,.40),(-.3,.30),(-.1,.15)]
    lathe(mat,x,z,[(y+a*s,r*s) for a,r in P],24,sub=2,cap=False); 
    for t,r in((-.2,.33),(-.9,.52)): lathe(mat,x,z,[(y+(t-.03)*s,r*s),(y+t*s,(r+.03)*s),(y+(t+.03)*s,r*s)],24,cap=False)
    ball(G(),(x,y-1.05*s,z),.10*s,'iron',None,9,6); tub('iron',[(x,y-1.0*s,z),(x,y,z)],.025*s,5)
def lava(x0,z0,x1,z1,y,st=1.): quad('lava',(x0,y,z1),(x1-x0,0,0),(0,0,z0-z1),st)
def spitz(t): return arcy(t,1.)/math.sqrt(3)   # Spitzbogen, Breite -1..1, Hoehe 0..1
def innen(V,F):   # Flaechen nach unten drehen, sonst backt das Licht von der falschen Seite
    o=[]
    for f in F:
        a,b,c=(np.array(V[f[i]],float) for i in(0,1,2)); n=np.cross(b-a,c-a)
        if np.linalg.norm(n)<1e-9: a,b,c=(np.array(V[f[i]],float) for i in(0,2,3)); n=np.cross(b-a,c-a)
        o.append(f if n[1]<=0 else f[::-1])
    return o
def fuss(x,z): return .43 if abs(abs(x)-5.4)<.1 and not(z>-265.6 or z<-303.6) else .30   # Abstand der Rippe von der Pfeilerachse
def rippe_(a,b,y,h,r,ab=.05):   # Rippe von a nach b (Grundriss); d'=(d^4+r0^4)^1/4 haelt sie unten vor dem Kern
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); u=(b-a)/L; P=[(a[0]+u[0]*fuss(*a),y-.02,a[1]+u[1]*fuss(*a))]
    for t in [math.sin(q) for q in np.linspace(-math.pi/2,math.pi/2,23)][1:-1]:
        d=(1+t)*L/2; o,rr=(a,1) if t<=0 else (b,-1); e=min(d,L-d); e=(e**4+fuss(*o)**4)**.25; e=min(e,L/2) if abs(t)>.02 else L/2; q=o+u*e*rr; P.append((q[0],y-ab*min(1,4*(1-abs(t)))+h*spitz(t),q[1]))
    P.append((b[0]-u[0]*fuss(*b),y-.02,b[1]-u[1]*fuss(*b))); tub('stone',P,r,8)
def kreuzgrat(x0,x1,z0,z1,y,h,rippe=.12,stein=True):
    """Ein Joch Kreuzgratgewoelbe: zwei Spitztonnen durchdringen sich, vier geschlossene Kappen, Grate ueber die Diagonalen"""
    mx,mz,ax,az=(x0+x1)/2,(z0+z1)/2,(x1-x0)/2,(z1-z0)/2; S=7; W=[math.sin(q) for q in np.linspace(-math.pi/2,math.pi/2,13)]
    for d in range(4):
        V=[]
        for i in range(S+1):
            e=.004+.996*i/S
            for r in W:
                u,v=(e,r*e) if d<2 else (r*e,e); u,v=(-u,v) if d==1 else (u,-v) if d==3 else (u,v); V.append((mx+ax*u,y+h*spitz(min(abs(u),abs(v))),mz+az*v))
        n=len(W); F=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(S) for j in range(n-1)]; G().add(V,innen(V,F),'wall',smooth=True)
    rippe_((x0,z0),(x1,z1),y,h,rippe); rippe_((x0,z1),(x1,z0),y,h,rippe)
    lathe('stone',mx,mz,[(y+h-.34,.06),(y+h-.30,.22),(y+h-.18,.34),(y+h-.04,.36),(y+h+.02,.30)],12); lathe('gold',mx,mz,[(y+h-.40,.02),(y+h-.36,.10),(y+h-.30,.13)],8)
def gurt(a,b,y,h,r=.17): rippe_(a,b,y,h,min(r,.18),.03)
def pfeiler(x,z,y,k):   # Buendelpfeiler: Kern, vier alte und vier junge Dienste, jeder mit eigenem Kapitell unter seiner Rippe. k: Kaempfer
    box('stone',x-.86,y,z-.86,x+.86,y+.34,z+.86,c=False,bev=.06); lathe('stone',x,z,[(y+.34,.80),(y+.50,.80),(y+.56,.74),(y+.62,.66),(y+.70,.72),(y+.78,.70),(y+.84,.60)],16,cap=False)
    lathe('stone',x,z,[(y+.8,.44),(y+2.3,.42),(k-.6,.42),(k-.1,.46),(k+.5,.40),(k+1.2,.36),(k+1.9,.30)],12,cap=False)
    ri=[(1,0),(-1,0),(0,1),(0,-1)]+[(sx*(5.4 if sx*x<0 else 3.3),sz*3.75) for sx in(1,-1) for sz in(1,-1)]
    for i,(u,v) in enumerate(ri):
        q=math.hypot(u,v); px,pz=x+u/q*.43,z+v/q*.43; w=.165 if i<4 else .13
        lathe('stone',px,pz,[(y+.80,w+.07),(y+.90,w+.07),(y+.98,w),(k-.72,w),(k-.69,w+.035),(k-.64,w+.035),(k-.61,w),(k-.50,w+.005),(k-.34,w+.03),(k-.20,w+.10),(k-.15,w+.12),(k-.13,w+.08),(k-.10,w+.13),(k-.02,w+.14),(k,w+.02)],10,cap=False)
        lathe('stone',px,pz,[(y+2.36,w),(y+2.40,w+.05),(y+2.48,w+.06),(y+2.56,w+.05),(y+2.60,w)],10,cap=False)
        for a in(-.7,0,.7):   # Knospen am Kapitell
            c,n=math.cos(a),math.sin(a); du,dv=(u*c-v*n)/q,(u*n+v*c)/q; tub('stone',[(px+du*w*.95,k-.50,pz+dv*w*.95),(px+du*(w+.07),k-.33,pz+dv*(w+.07)),(px+du*(w+.15),k-.23,pz+dv*(w+.15)),(px+du*(w+.13),k-.29,pz+dv*(w+.13))],[.025,.035,.04,.03],5)
def konsolB(x,y,z,nx,nz=0):   # Wandvorlage: Kapitell, kurzes Dienstbuendel, Kegel mit Knauf
    lathe('stone',x,z,[(y-1.45,.03),(y-1.38,.09),(y-1.30,.07),(y-1.0,.20),(y-.86,.27),(y-.80,.33),(y-.74,.27),(y-.40,.27),(y-.22,.36),(y-.14,.44),(y-.10,.40),(y-.02,.47),(y+.02,.46),(y+.04,.28),(y+1.3,.24)],14,cap=False)
def konsole(x,y,z,s=1.): lathe('stone',x,z,[(y-.75*s,.05),(y-.6*s,.14*s),(y-.3*s,.22*s),(y-.12*s,.40*s),(y,.42*s)],10)
def gang(a,z0,z1,y,rippen,st=1.2):   # Durchgang entlang z mit Spitztonne: Halbbreite a, Kaempfer y
    ds=[a*math.sin(q) for q in np.linspace(-math.pi/2,math.pi/2,17)]; m=max(2,round(abs(z1-z0)/st)); V=[(d,y+arcy(d,a),z0+(z1-z0)*j/m) for j in range(m+1) for d in ds]; G().add(V,innen(V,[(j*17+i,j*17+i+1,(j+1)*17+i+1,(j+1)*17+i) for j in range(m) for i in range(16)]),'wall',smooth=True)
    for z in rippen:
        tub('stone',[(d*.985,y+arcy(d,a)*.985,z) for d in ds],.17,7)
        for s in(1,-1): konsole(s*(a-.02),y+.05,z,.75)
def masswerk(c,X,nr,a,s,sp,k=1.,mat='feuer',N=12):   # Spitzbogenfenster: Bleiglas, Mittelpfosten, zwei Lanzetten, Dreipass im Kreis. c Fusspunkt, X Breitenrichtung, nr nach innen
    c,X,nr=(np.array(q,float) for q in(c,X,nr)); ap=arcy(0,a,k); H=sp+ap-s; P=lambda d,y,o=0:c+X*d+np.array((0,y,0))+nr*o; V=[];uv=[]
    for d in np.linspace(-a,a,N+1):
        for y in(s,sp+arcy(d,a,k)): V.append(P(d,y)); uv.append(((d+a)/(2*a),(y-s)/H))
    G().add(V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(N)],mat,uv,None,False); o=.07
    tub('stone',[P(0,s,o),P(0,sp+ap*.30,o)],.075,6)
    for e in(-1,1): tub('stone',[P(e*a/2+d,sp-.05+arcy(d,a/2,k)*.82,o) for d in np.linspace(-a/2,a/2,11)],.065,6)
    my=sp+ap*.56; R=.29*a; tub('stone',[P(R*math.sin(q),my+R*math.cos(q),o) for q in np.linspace(0,2*math.pi,19)],.06,6,cap=False)
    for i in range(3): q=i*2.0944; tub('stone',[P(.45*R*math.sin(q)+.46*R*math.sin(q+w),my+.45*R*math.cos(q)+.46*R*math.cos(q+w),o) for w in np.linspace(-2.1,2.1,9)],.032,5)
    for y in np.arange(s+.9,sp-.1,.9): tub('iron',[P(-a,y,.03),P(a,y,.03)],.022,4)
    for e in(-1,1): tub('iron',[P(e*a/2,s,.03),P(e*a/2,sp+arcy(0,a/2,k)*.75,.03)],.016,4)
# ---------- Schachtgrund
zone='crypt'
ground('floor',-7,-264,7,-250,B,1.); flo(-7,-264.6,7,-250,B); ground('wall',-7,-264,7,-250,B+9,2)
wallx('x',-7.6,7.6,-249.4,1.2,B,B+9); wallx('z',-264,-250,7.6,1.2,B,B+9); wallx('z',-264,-250,-7.6,1.2,B,B+9); wallx('x',-13,13,-264.6,1.2,B,B+9,[(0,2.4,B,B+3.0)])
lathe('stone',0,-256,[(B,2.7),(B+.12,2.7),(B+.12,2.3),(B+.02,2.25)],28,cap=False); light(0,B+8,-256,260,(.42,.60,1.),1.6)
for s in(1,-1):
    statue(s*5.6,B,-262,0,1.35,1.0); candles(s*5.6,B,-252,12,60,.5); torch(s*6.95,B+3,-257,-s,0,70)
for i in range(18): a=U(0,6.28); r=U(.4,3.2); rockp(r*math.sin(a),B,-256+r*math.cos(a),U(.08,.34),'stone')
banner(0,B+8.3,-263.9,'x',1.8,3.2)
# ---------- Beinhaus unter Wasser
W0,W1=-265.2,-304.
ground('floor',-12,W1,12,W0,B,1.2); flo(-12,W1-.8,12,W0,B); quad('water',(-12,B+.24,W0),(24,0,0),(0,0,W1-W0),3.)
for s in(1,-1):
    wallx('z',W1,W0,s*12.6,1.2,B-1,B+10,[(-270-7.5*i,1.7,B,B+2.6) for i in range(5)],c=False); col(s*12,B,W1,s*14,B+10,W0)
    for i in range(5):
        zc=-270-7.5*i; box('stone',s*12.4,B,zc-1.9,s*14.2,B+.7,zc+1.9,c=False,bev=.05); quad('wall',(s*14.2,B,zc+(1.9 if s>0 else -1.9)),(0,0,-3.8 if s>0 else 3.8),(0,6.5,0))
        for r in range(6):
            for k in range(10-r%2): skull(s*(12.75+.17*r),B+.80+.185*r,zc-1.55+.345*k+(.17 if r%2 else 0)+U(-.03,.03),-s*1.571+U(-.25,.25),1.05+U(-.1,.12))
        candles(s*12.35,B+.7,zc-1.45,3,20,.10); candles(s*12.35,B+.7,zc+1.45,3,20,.10)
    for i in range(4):
        z=-273.7-7.5*i; x=s*5.4; pfeiler(x,z,B,B+4.2); cyl(x,z,.82,B,B+6)
        torch(x-s*.60,B+2.1,z,-s,0,50) if i%2==0 else None
Zs=[W0,-273.7,-281.2,-288.7,-296.2,W1]; Xs=[-12.,-5.4,5.4,12.]; KY,KH=B+4.2,4.0
for z1,z0 in zip(Zs,Zs[1:]):
    for x0,x1 in zip(Xs,Xs[1:]): kreuzgrat(x0,x1,z0,z1,KY,KH,.13 if x1-x0>8 else .11)
    for x in(-5.4,5.4): gurt((x,z0),(x,z1),KY,KH)
    light(0,KY+1.2,(z0+z1)/2,95,(.46,.66,1.),1.2); [light(s*8.7,KY+.9,(z0+z1)/2,48,(.95,.66,.42) if s>0 else (.46,.66,1.),.8) for s in(1,-1)]   # Streiflicht auf Kappen und Grate
    for s in(1,-1): gurt((s*11.96,z0),(s*11.96,z1),KY,KH,.13)
for z in Zs:
    zz=min(W0-.04,max(W1+.04,z)); k=.13 if z in(W0,W1) else .17
    for x0,x1 in zip(Xs,Xs[1:]): gurt((x0,zz),(x1,zz),KY,KH,k)
    for s in(1,-1): konsolB(s*11.9,KY,zz,-s)
    if z in(W0,W1): [konsolB(s*5.4,KY,zz,0) for s in(1,-1)]
for x,z,a in((-3.2,-279,.2),(3.0,-287,-.25),(-2.6,-295.5,.1)):
    box('stone',x-.75,B,z-1.35,x+.75,B+.85,z+1.35,bev=.06); box('stone',x-.85+a*.6,B+.85,z-1.45,x+.85+a*.6,B+1.02,z+1.45,c=False,bev=.05); candles(x,B+1.02,z,9,38,.4)
for x,z in((-8.8,-276),(8.8,-291),(8.6,-268.5),(-8.6,-299)): statue(x,B,z,0 if z>-280 else math.pi*.25*(1 if x<0 else -1),1.4,1.1)
for x,z,y in((0,-272,3.6),(2,-283,4.2),(-2,-291,3.4),(1,-300,4.4),(-9,-284,3.2),(9,-278,3.0)): chainv(x,z,B+y,B+7.8,.045); bellat(x,B+y,z,.42)
for i in range(40): rockp(U(-11,11),B,U(W1+1,W0-1),U(.08,.3),'stone')
wallx('x',-13,13,W1-.6,1.2,B-1,B+10,[(0,2.4,B,B+3.0)])
for yy,za,zb in((B,-264.,W0),(B,W1,W1-1.2),(C,-355.,-355.8)): quad('floor',(-3.,yy,za),(6.,0,0),(0,0,zb-za),1.2)
# ---------- Treppe zur Giesserei
zone='forge'
box('floor',-3,B-.5,-307,3,B,W1-1.2,c=False,skip='N'); flo(-3,-307,3,W1,B); steps('z',-314,-307,-3,3,C,B); box('floor',-3,C-.5,-316,3,C,-314,c=False); flo(-3,-316,3,-314,C)
for s in(1,-1): wallx('z',-315,-305,s*3.6,1.2,C-1,B+6); torch(s*2.95,B+2.4,-308,-s,0,55); torch(s*2.95,B+.6,-312.5,-s,0,55)
gang(3.,-305.1,-314.5,B+2.6,(-305.5,-309.8,-314.1))
for s in(1,-1): candles(s*2.6,B,-306.2,5,30,.16)
light(0,B+5.4,-309.8,60,(1,.55,.26),.5); chainv(0,-309.8,B+5.0,B+7.5,.05); bellat(0,B+5.0,-309.8,.55)
F0,F1=-315.6,-354.
def pf(x0,z0,x1,z1): ground('floor',x0,z0,x1,z1,C,1.2); flo(x0,z0,x1,z1,C)
pf(-17,-321,17,F0); pf(-17,F1-1,17,-349); pf(-6.5,-349,6.5,-321); pf(-17,-349,-11,-321); pf(11,-349,17,-321); pf(-11,-337,-6.5,-333.4); pf(6.5,-337,11,-333.4)
def becken(x0,z0,x1,z1):   # gemauertes Lavabecken: Wand mit Lisenen, profilierte Einfassung, Eisenlippe, Eckpfosten, Ausguesse, erstarrte Schollen am Rand
    for p,u in(((x0,z1),(0,z0-z1)),((x1,z0),(0,z1-z0)),((x1,z1),(x0-x1,0)),((x0,z0),(x1-x0,0))): quad('wall',(p[0],C-2.0,p[1]),(u[0],0,u[1]),(0,2.0,0),.9)
    for e,xx in((1,x0),(-1,x1)):
        box('stone',xx-e*.46,C,z0-.46,xx+e*.0,C+.09,z1+.46,c=False,bev=.03); box('stone',xx-e*.36,C+.09,z0-.36,xx+e*.07,C+.25,z1+.36,c=False,bev=.05); tub('iron',[(xx+e*.07,C+.13,z0),(xx+e*.07,C+.13,z1)],.045,6)
        m=round((z1-z0)/1.75)
        for i in range(m+1): zz=z0+(z1-z0)*i/m; box('stone',xx,C-1.0,zz-.15,xx+e*.15,C-.02,zz+.15,c=False,bev=.04)
        for i in range(m): zz=z0+(z1-z0)*(i+.5)/m; tub('stone',[(xx+e*.06,C-.52+arcy(d,.70)*.42,zz+d) for d in np.linspace(-.70,.70,9)],.05,5)
    for e,zz in((1,z0),(-1,z1)):
        box('stone',x0,C,zz-e*.46,x1,C+.09,zz,c=False,bev=.03); box('stone',x0,C+.09,zz-e*.36,x1,C+.25,zz+e*.07,c=False,bev=.05); tub('iron',[(x0,C+.13,zz+e*.07),(x1,C+.13,zz+e*.07)],.045,6)
        mx=(x0+x1)/2
        for q in(-1.35,1.35):   # Ausguss: Eisenmaul mit Lavastrahl
            tub('iron',[(mx+q,C-.20,zz-e*.05),(mx+q,C-.20,zz+e*.30),(mx+q,C-.24,zz+e*.40)],[.17,.15,.19],10); tub('lava',[(mx+q,C-.21,zz+e*.36),(mx+q,C-.27,zz+e*.50),(mx+q,C-.45,zz+e*.56),(mx+q,C-.85,zz+e*.58)],[.09,.11,.09,.15],8)
    for xx in(x0-.21,x1+.21):
        for zz in(z0-.21,z1+.21):
            box('stone',xx-.30,C,zz-.30,xx+.30,C+.42,zz+.30,c=False,bev=.05); lathe('stone',xx,zz,[(C+.42,.24),(C+.50,.27),(C+.56,.20),(C+.78,.15),(C+.90,.22),(C+.96,.24),(C+1.0,.18)],8,cap=False); lathe('gold',xx,zz,[(C+.98,.10),(C+1.04,.14),(C+1.13,.15),(C+1.22,.10),(C+1.38,.012)],8); cyl(xx,zz,.3,C,C+1.4)
    for i in range(16):
        q=U(0,2*(x1-x0+z1-z0)); a,b=x1-x0,z1-z0; o=U(.12,.42); xx,zz=(x0+q,z0+o) if q<a else (x1-o,z0+q-a) if q<a+b else (x1-q+a+b,z1-o) if q<2*a+b else (x0+o,z1-q+2*a+b)
        rockp(min(x1-.1,max(x0+.1,xx)),C-.78,min(z1-.1,max(z0+.1,zz)),U(.14,.36),'rock',.5)
for x0,x1 in((-11,-6.5),(6.5,11)):
    lava(x0,-349,x1,-321,C-.75)
    for za,zb in((-349,-337),(-333.4,-321)): becken(x0,za,x1,zb)
for s in(1,-1):
    wallx('z',F1,F0,s*17.6,1.2,C-1,C+14,[(-326-8.5*i,1.9,C+2.2,C+4.4) for i in range(3)]); 
    for i in range(3): masswerk((s*17.6,0,-326-8.5*i),(0,0,1),(-s,0,0),1.9,C+2.2,C+4.4); light(s*16.4,C+4.8,-326-8.5*i,70,(1,.50,.18),.8)
    for z in(-321.7,-330.2,-338.7,-347.2): box('stone',s*16.0,C,z-.6,s*17.1,C+13,z+.6,bev=.05); garg(s*15.9,C+9.4,z,-s*1.571,1.2); lathe('stone',s*16.0,z,[(C+8.8,.4),(C+9.3,.8),(C+9.45,.8)],10)
wallx('x',-17.6,17.6,F0+.6,1.2,C-1,C+14,[(0,3.0,C-1,B+2.6)]); wallx('x',-17.6,17.6,F1-1,1.6,C-1,C+14,[(0,2.7,C,C+4.0)])
quad('wall',(-18,C+13.97,F1-1.6),(36,0,0),(0,0,F0-F1+2.6),2.4)
for z in(-322,-330.5,-339,-347.5): tub('stone',[(d,C+7.5+6.2*math.sqrt(max(0,1-(d/17)**2)),z) for d in np.linspace(-17,17,25)],.34,7)
# Giesstiegel mit Glutstrahl
for x,z,y in((-8.75,-328,6.2),(8.75,-342,6.6)):
    lathe('iron',x,z,[(C+y,.5),(C+y+.1,1.0),(C+y+.9,1.45),(C+y+1.9,1.6),(C+y+2.0,1.75),(C+y+2.1,1.7),(C+y+1.9,1.45),(C+y+1.6,1.42)],22,sub=2,cap=False); lathe('lava',x,z,[(C+y+1.72,.02),(C+y+1.72,1.45)],18,cap=False)
    for a in(0,2.09,4.19): chainv(x+1.6*math.sin(a),z+1.6*math.cos(a),C+y+2,C+13.6,.075)
    sx=x+(1.4 if x<0 else -1.4)*.0; tub('lava',[(x+1.55,C+y+1.95,z),(x+1.95,C+y+1.6,z),(x+2.05,C+y,z),(x+2.05,C-1.6,z)],[.16,.17,.13,.2],8); light(x+2,C+1,z,240,(1,.32,.06),.6)
# Glocken im Bau
for x,z,y,s in((-14,-324.5,7.6,1.7),(14.2,-333,8.2,2.1),(-3.5,-341,9.6,1.5),(3.8,-327,9.2,1.9),(0,-350.5,10.6,2.4)): chainv(x,z,C+y,C+13.6,.07); bellat(x,C+y,z,s)
for x,z in((-14.4,-331),(14.4,-344.5),(-3.6,-324),(4.4,-346)):
    bellat(x,C+1.5,z,1.35,'iron' if x<-10 else 'gold'); cyl(x,z,1.0,C,C+1.6)
for x,z in((-13.6,-350.5),(13.5,-319)): 
    for i in range(3): box('wood',x-.6+.35*i,C+.8*(i//2),z-.6+U(0,.3),x+.25+.35*i,C+.8*(i//2)+.8,z+.3,c=False,bev=.03)
    cyl(x,z,1.0,C,C+1.6)
for i in range(3): BELLS.append([[-14,C,-343.5],[14,C,-325.5],[0,C,-338]][i])
for x,_,z in BELLS:
    box('stone',x-1.3,C,z-.55,x+1.3,C+.25,z+.55,c=False,bev=.05)
    for s in(1,-1): box('wood',x+s*1.08-.12,C+.2,z-.14,x+s*1.08+.12,C+3.3,z+.14,c=False,bev=.02); tub('wood',[(x+s*1.08,C+.25,z-.55),(x+s*1.08,C+1.8,z)],.07,6); tub('wood',[(x+s*1.08,C+.25,z+.55),(x+s*1.08,C+1.8,z)],.07,6); cyl(x+s*1.08,z,.2,C,C+3)
    box('wood',x-1.4,C+3.2,z-.17,x+1.4,C+3.5,z+.17,c=False,bev=.03)
for x,z in((-5.5,-322.5),(5.5,-322.5),(-5.5,-347.5),(5.5,-347.5)): brazier(x,C,z,150)
for x,z in((0,-326),(0,-346),(-14,-329),(14,-338)): light(x,C+9,z,210,(.55,.62,.95),1.2)
for i in range(50):
    x=U(-16,16); z=U(F1+1,F0-1)
    if abs(abs(x)-8.75)>2.7: rockp(x,C,z,U(.05,.2),'stone')
for s in(1,-1): banner(s*5.0,C+11,F1+.1,'x',2.0,6.0); candles(s*3.9,C,-353.3,9,40,.35)
# ---------- Gussgrube (Arena)
zone='pit'; Z2=-380.; RR=21.
box('floor',-3.2,C-.6,-364.6,3.2,C,F1-1.8,c=False,st=1.1); flo(-3.2,-365,3.2,F1,C)
for s in(1,-1): wallx('z',-360,F1-1.6,s*3.7,1.,C-1,C+9)
gang(3.2,-355.6,-359.6,C+3.9,(-356.1,-359.0))
rings=[.01,1.6,3.2,4.8,6.4,8,9.6,11.2,12.8,14.4,16]; V=[(r*math.sin(a),C,Z2+r*math.cos(a)) for r in rings for a in np.linspace(0,2*math.pi,65)[:-1]]; G().add(V,[(j*64+i,(j+1)*64+i,(j+1)*64+(i+1)%64,j*64+(i+1)%64) for j in range(len(rings)-1) for i in range(64)],'floor'); FLO.append(['c',0,Z2,16.1,C])
lathe('stone',0,Z2,[(C,15.9),(C+.14,16.0),(C+.14,16.25),(C-.2,16.3),(C-.8,16.4)],64,cap=False)
rr=[16.2,17.4,18.8,20.2,21.2]; V=[(r*math.sin(a),C-.42,Z2+r*math.cos(a)) for r in rr for a in np.linspace(0,2*math.pi,65)[:-1]]; G().add(V,[(j*64+i,(j+1)*64+i,(j+1)*64+(i+1)%64,j*64+(i+1)%64) for j in range(len(rr)-1) for i in range(64)],'lava')
for i in range(44): a=U(0,6.28); q=U(16.5,16.9) if i%2 else U(20.4,21.0); rockp(q*math.sin(a),C-.46,Z2+q*math.cos(a),U(.16,.42),'rock',.5)
for r in(5.2,5.6,10.4): tub('gold',[(r*math.sin(a),C+.005,Z2+r*math.cos(a)) for a in np.linspace(0,6.2832,65)],.035,5,cap=False)
for i in range(8): a=i*math.pi/4+.39; tub('gold',[(5.6*math.sin(a),C+.005,Z2+5.6*math.cos(a)),(10.4*math.sin(a),C+.005,Z2+10.4*math.cos(a))],.03,5); a+=.39; tub('gold',[(10.4*math.sin(a+q),C+.005,Z2+(10.4)*math.cos(a+q)) if k==0 else ((10.4+3.2*(1-abs(q)/.3))*math.sin(a+q),C+.005,Z2+(10.4+3.2*(1-abs(q)/.3))*math.cos(a+q)) for k,q in((1,-.3),(1,0),(1,.3))],.03,5)
N=20
for i in range(N):
    a0,a1=(i-.5)*2*math.pi/N,(i+.5)*2*math.pi/N; am=(a0+a1)/2; p=lambda a,y,r=RR:np.array((r*math.sin(a),y,Z2+r*math.cos(a))); y0=C-1.2 if i else C+8; quad('wall',p(a1,y0),p(a0,y0)-p(a1,y0),(0,C+17-y0,0),1.6)
    q=p(a0,0,RR-.35); lathe('stone',q[0],q[2],[(C-1.2,.9),(C+.2,.9),(C+.5,.6),(C+11,.52),(C+11.3,.8),(C+11.8,.95)],12); T=[p(a0,C+11.8+9*math.sin(t),(RR-.35)*math.cos(t)) for t in np.linspace(0,1.5,10)]; tub('stone',T,.3,6)
    if i%5==2 or i%5==3:
        w=1.5; c=p(am,0,RR*math.cos(math.pi/N)-.10); X=(p(a0,0)-p(a1,0)); X/=np.linalg.norm(X); masswerk(c,X,-np.array((math.sin(am),0,math.cos(am))),w,C-.9,C+4.2); light(*(c-np.array((math.sin(am),0,math.cos(am)))*1.3+(0,C+3.4,0)),80,(1,.48,.16),.8); nr=-np.array((math.sin(am),0,math.cos(am)))*.06; tub('stone',[c+X*-w+(0,C-.9,0)+nr,c+X*-w+(0,C+4.2,0)+nr]+[c+X*d+(0,C+4.2+arcy(d,w),0)+nr for d in np.linspace(-w,w,13)]+[c+X*w+(0,C-.9,0)+nr],.24)
    elif i: q=p(am,0,RR-.55); garg(q[0],C+7.2,q[2],am+math.pi,1.35); lathe('stone',q[0],q[2],[(C+6.5,.35),(C+7.1,.85),(C+7.2,.85)],10); chainv(*p(am,0,14)[[0,2]],C+9+U(0,3),C+19,.07)
V=[]
for j in range(8):
    t=j/7*1.5
    for i in range(41): a=i*2*math.pi/40; r=(RR+.1)*math.cos(t); V.append((r*math.sin(a),C+12+9.3*math.sin(t),Z2+r*math.cos(a)))
G().add(V,[(j*41+i,(j+1)*41+i,(j+1)*41+i+1,j*41+i+1) for j in range(7) for i in range(40)],'wall')
bellat(0,C+16.5,Z2,5.2); 
for a in(0,1.571,3.14,4.71): chainv(1.1*math.sin(a),Z2+1.1*math.cos(a),C+16.4,C+20.6,.14)
light(0,C+8,Z2,520,(1,.55,.27),1.4)
for i in range(16): a=i*.3927+.2; rockp(14.6*math.sin(a),C,Z2+14.6*math.cos(a),U(.1,.3),'stone')
zone='pit'
def rbanner(x,y,z,a,w,h):
    N_,M_=6,12; X=np.array((math.cos(a),0,-math.sin(a))); D=np.array((math.sin(a),0,math.cos(a))); V=[];uv=[]
    for j in range(M_+1):
        for i in range(N_+1):
            u,v=i/N_,j/M_; o=.09*math.sin(u*8+v*3+a*5)*v; V.append(np.array((x,y-h*v-(.5*(1-abs(2*u-1)) if j==M_ else 0),z))+X*(u-.5)*w-D*o); uv.append((1-u,1-v))
    G().add(V,[(j*(N_+1)+i,(j+1)*(N_+1)+i,(j+1)*(N_+1)+i+1,j*(N_+1)+i+1) for j in range(M_) for i in range(N_)],'banner',uv); e=X*w*.58; tub('iron',[np.array((x,y+.03,z))-e,np.array((x,y+.03,z))+e],.035,5)
for i in range(1,20):
    a=(i-.5)*2*math.pi/20
    if i%2: rbanner((RR-1.12)*math.sin(a),C+10.6,Z2+(RR-1.12)*math.cos(a),a,1.25,5.4)
for i in range(6): a=i*math.pi/3+.26; q=(13.4*math.sin(a),Z2+13.4*math.cos(a)); k=1.5+.4*(i%3); y=C+8.6+.9*(i%2); bellat(q[0],y,q[1],k); chainv(q[0],q[1],y,C+17,.10)
for a in(.9,-.9,2.2,-2.2): candles(17.6*math.sin(a),C,Z2+17.6*math.cos(a),12,70,.6)
PROP={}
def stueck(name,bau):
    global zone
    q=dict(Z); Z.clear(); a,zone=zone,'tmp'; n0=(len(LIT),len(CYL),len(COL)); bau(); PROP[name]=Z['tmp']; del LIT[n0[0]:],CYL[n0[1]:],COL[n0[2]:]; Z.clear(); Z.update(q); zone=a
def korb():   # Plattform: Bohlen, Eisenkranz, Glocke in der Mitte, vier Halterungen mit Ketten
    for k in range(9):
        x=-1.86+.465*k; l=math.sqrt(max(.1,2.06**2-x*x)); box('wood',x-.215,.03,-l,x+.215,.10,l,c=False,st=1.4)
    for r_,y_,m,t in((2.12,.08,'iron',.10),(2.12,.17,'gold',.045),(1.25,.105,'gold',.022),(.62,.105,'gold',.022)): tub(m,[(r_*math.sin(a),y_,r_*math.cos(a)) for a in np.linspace(0,2*math.pi,41)],t,6,cap=False)
    for i in range(8): a=i*math.pi/4; tub('gold',[(.62*math.sin(a),.105,.62*math.cos(a)),(1.25*math.sin(a+.39),.105,1.25*math.cos(a+.39)),(.62*math.sin(a+.785),.105,.62*math.cos(a+.785))],.018,4)
    for i in range(4):
        a=math.pi/4+i*math.pi/2; x,z=2.12*math.sin(a),2.12*math.cos(a); lathe('gold',x,z,[(.0,.17),(.12,.20),(.3,.10),(1.05,.07),(1.12,.13),(1.2,.05)],10); tub('iron',[(x+.13*math.sin(q),1.32+.13*math.cos(q),z) for q in np.linspace(0,2*math.pi,11)],.035,5,cap=False); chainv(x,z,1.4,13.6,.13)
    for i in(0,1,3):   # Gelaender, vorn offen
        a0=math.pi/4+i*math.pi/2; [tub('iron',[(2.12*math.sin(a0+t),y_,2.12*math.cos(a0+t)) for t in np.linspace(0,math.pi/2,9)],.03,5) for y_ in(.55,1.0)]
def schacht():   # Fuehrungsgeruest, 4 m hoch, wird gestapelt
    for i in range(4):
        a=math.pi/4+i*math.pi/2+.16; x,z=2.52*math.sin(a),2.52*math.cos(a); tub('iron',[(x,0,z),(x,4.,z)],.075,6); tub('iron',[(x*.955,0,z*.955),(x*.955,4.,z*.955)],.035,4)
        for y_ in(.9,1.9,2.9,3.9): tub('iron',[(x,y_,z),(x*.955,y_,z*.955)],.03,4)
    for y_,t in((3.86,.06),(3.98,.05)): tub('iron',[(2.52*math.sin(a),y_,2.52*math.cos(a)) for a in np.linspace(0,2*math.pi,37)],t,5,cap=False)
    for i in range(4):
        a=math.pi/4+i*math.pi/2+.16; ball(G(),(2.52*math.sin(a),3.92,2.52*math.cos(a)),.13,'gold',None,8,5)
        b=a+math.pi/2; Q=lambda t,y_:(2.52*math.sin(a+(b-a)*t),y_,2.52*math.cos(a+(b-a)*t)); tub('iron',[Q(t,3.86-.75*(1-math.sqrt(max(0,1-(2*t-1)**2)))) for t in np.linspace(0,1,13)],.03,4)
stueck('korb',korb); stueck('schacht',schacht)
g=PROP['sbell']=Geo(); sv=zone; 
_Z=dict(Z); Z.clear(); zone='tmp'; bellat(0,0,0,1.15); g=PROP['sbell']=Z['tmp']; Z.clear(); Z.update(_Z)
# ===================== Blender
SC=dict(wall=4.6,floor=4.2,stone=2.6,rock=9,dirt=7,roof=3.6,wood=1.8,carpet=1.5); ALB=dict(skull=.5,vine=.06,leaf=(.05,.09,.04),rose_=(.35,.02,.03),wall=.33,floor=.24,stone=.38,rock=.2,dirt=.2,roof=.12,wood=.12,carpet=(.18,.02,.03),banner=(.2,.02,.03),wax=.7,gold=(.5,.32,.12),messing=(.42,.29,.12),tin=.5)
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
    if mat in('glass','rose','banner','feuer','ziffer'): UV=np.array(g.uv)[np.array(ks)[li]]
    else:
        co=np.array([g.v[k] for k in ks])[li]; nr=np.empty(len(me.polygons)*3); me.polygons.foreach_get('normal',nr); nr=np.abs(nr.reshape(-1,3)); tot=np.empty(len(me.polygons),int); me.polygons.foreach_get('loop_total',tot); ax=np.repeat(np.argmax(nr*[1,1,1.02],1),tot)  # 0:x 1:z 2:y
        s=SC.get(mat,1.2); UV=np.where((ax==2)[:,None],co[:,[0,2]]*[1,-1],np.where((ax==0)[:,None],co[:,[2,1]],co[:,[0,1]]))/s
    uv.data.foreach_set('uv',UV.ravel()); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
OB=[]
for zn,g in Z.items():
    for m in sorted(set(g.m)): OB.append(mk(zn+'_'+m,g,m))
nv=sum(len(o.data.vertices) for o in OB); print('## verts',nv,'faces',sum(len(o.data.polygons) for o in OB),'objs',len(OB),'lights',len(LIT),'flames',len(FLAME))
skip={'glass','rose','lit','black','water','lava','grub','feuer','ziffer'}
for o in OB:
    k=o.name.split('_',1)[1]
    if k in skip: o.visible_shadow=False; o.hide_render=k!='lava'
    if k=='lava':
        q=o.data.materials[0].node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(1,.27,.045,1); q.inputs['Emission Strength'].default_value=2.3
for x,y,z,p,c,r in LIT:
    l=bpy.data.lights.new('l','POINT'); l.energy=p; l.color=c; l.shadow_soft_size=r; q=bpy.data.objects.new('l',l); q.location=conv((x,y,z)); sc.collection.objects.link(q)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.10,.16,.22,1); bg.inputs[1].default_value=.10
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
bpy.ops.export_scene.gltf(filepath=OUT+'under.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_materials='EXPORT',export_vertex_color='NONE')
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/game/blend/under.blend')
json.dump(dict(bells=BELLS,col=COL,cyl=CYL,flo=FLO,flame=FLAME,shaft=SHAFT,lights=[[round(float(v),2) for v in l[:4]]+list(l[4]) for l in LIT]),open(OUT+'under.json','w'),separators=(',',':'))
