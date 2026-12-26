import math, numpy as np
# Alle Koordinaten in Spielachsen: x links, y oben, z vorne. Blender = (x,-z,y)
class Geo:
    def __init__(s): s.v=[];s.f=[];s.m=[];s.uv=[];s.w=[];s.sm=[]
    def add(s,V,F,mat,uv=None,w=None,smooth=True):
        b=len(s.v); s.v+= [tuple(map(float,p)) for p in V]
        s.uv+= [tuple(u) for u in uv] if uv is not None else [(p[0]+p[2],p[1]) for p in V]
        for p in V: s.w.append(w(p) if callable(w) else {w:1.0} if w else {})
        for f in F: s.f.append(tuple(b+i for i in f)); s.m.append(mat); s.sm.append(smooth)
def cr(P,sub):
    P=np.array(P,float); n=len(P); o=[]
    for i in range(n-1):
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,n-1)]
        for k in range(sub):
            t=k/sub; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(P[-1]); return np.array(o)
def loft(g,R,mat,w,axis='y',n=20,sub=3,arc=None,fold=None,cap=True,pw=1.,flip=False,hem=0,seed=0):
    """R: Ringe (t, cx, co, rx, ro). arc in Grad, 0 = vorne(+z)"""
    R=cr(R,sub) if sub>1 else np.array(R,float); rng=np.random.default_rng(seed)
    full=arc is None; a0,a1=(0,360) if full else arc
    m=n if full else n+1; jag=rng.random(m)*hem
    V=[];U=[]; L=len(R)
    for i,(t,cx,co,rx,ro) in enumerate(R):
        k=i/(L-1)
        for j in range(m):
            a=math.radians(a0+(a1-a0)*j/n); s,c=math.sin(a),math.cos(a)
            q=1.
            if fold: q+=fold[1]*(k**fold[2] if len(fold)>2 else 1)*math.sin(fold[0]*a+2.1*math.sin(a))
            sx=math.copysign(abs(s)**pw,s); cx2=math.copysign(abs(c)**pw,c)
            x=cx+rx*q*sx; o=co+ro*q*cx2
            tt=t+(jag[j]*(1 if R[-1][0]<R[0][0] else -1) if (hem and i==L-1) else 0)
            V.append((x,tt,o) if axis=='y' else (x,o,tt))
            U.append((j/n*(rx+ro)*3.1*2,t*2))
    F=[]
    dn=(R[-1][0]<R[0][0])^flip^(axis=='z')
    for i in range(L-1):
        for j in range(n):
            j2=(j+1)%m; a,b,c,d=i*m+j,i*m+j2,(i+1)*m+j2,(i+1)*m+j
            F.append((a,d,c,b) if dn else (a,b,c,d))
    if full and cap:
        for i,rev in((0,0),(L-1,1)):
            r=R[i]; V.append((r[1],r[0],r[2]) if axis=='y' else (r[1],r[2],r[0])); U.append((0,0)); ci=len(V)-1
            for j in range(n):
                q=(ci,i*m+(j+1)%m,i*m+j)
                F.append(q[::-1] if (rev==1)^dn else q)
    g.add(V,F,mat,U,w)
def ball(g,c,r,mat,w,n=16,k=8,lo=-90,hi=90,arc=None,pw=1.):
    if np.isscalar(r): r=(r,r,r)
    R=[(c[1]+r[1]*math.sin(math.radians(lo+(hi-lo)*i/k)),c[0],c[2],max(1e-4,r[0]*math.cos(math.radians(lo+(hi-lo)*i/k))),max(1e-4,r[2]*math.cos(math.radians(lo+(hi-lo)*i/k)))) for i in range(k+1)]
    loft(g,R,mat,w,n=n,sub=1,arc=arc,cap=False,pw=pw)
def tube(g,P,r,mat,w,n=8,cap=True):
    P=np.array(P,float); L=len(P); r=[r]*L if np.isscalar(r) else r
    V=[];U=[];F=[];d=0; up=None
    for i in range(L):
        t=P[min(i+1,L-1)]-P[max(i-1,0)]; t/=np.linalg.norm(t)+1e-9
        if up is None:
            up=np.cross(t,(1,0,0) if abs(t[0])<.9 else (0,1,0))
        up=up-t*np.dot(up,t); up/=np.linalg.norm(up)+1e-9; s=np.cross(t,up)
        if i: d+=np.linalg.norm(P[i]-P[i-1])
        for j in range(n):
            a=2*math.pi*j/n; V.append(P[i]+r[i]*(math.cos(a)*up+math.sin(a)*s)); U.append((j/n*r[i]*6.3,d))
    for i in range(L-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    if cap: F.append(tuple(range(n))[::-1]); F.append(tuple((L-1)*n+j for j in range(n)))
    g.add(V,F,mat,U,w)
def plate(g,poly,th,mat,w,o=(0,0,0),edge=.3):
    """Klinge: Polygon in (z,y), Mitte dick, Rand scharf"""
    P=np.array(poly,float); c=P.mean(0); I=c+(P-c)*(1-edge); n=len(P); o=np.array(o)
    V=[o+(0,p[1],p[0]) for p in P]+[o+(th,p[1],p[0]) for p in I]+[o+(-th,p[1],p[0]) for p in I]; F=[]
    for i in range(n):
        j=(i+1)%n; F+=[(i,j,n+j,n+i),(j,i,2*n+i,2*n+j)]
    F+=[tuple(range(n,2*n)),tuple(range(3*n-1,2*n-1,-1))]
    g.add(V,F,mat,None,w,False)
