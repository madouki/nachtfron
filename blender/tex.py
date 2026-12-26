import numpy as np, cv2
from scipy.spatial import cKDTree
A='/home/claude/game/site/assets/'
def noise(n,beta,seed,lo=1):
    r=np.random.default_rng(seed); f=np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n,np.fft.fftfreq(n)*n)); f[0,0]=1
    s=np.fft.fft2(r.standard_normal((n,n)))*f**(-beta/2)*(f>=lo); x=np.real(np.fft.ifft2(s)); return (x/x.std()).astype(np.float32)
def nrm(h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k
    n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return n
def save(name,col,h,rough,k,q=86):
    cv2.imwrite(A+name+'_c.jpg',np.clip(col[...,::-1]*255,0,255).astype(np.uint8),[1,q])
    n=nrm(h,k); cv2.imwrite(A+name+'_n.jpg',np.clip((n[...,::-1]*.5+.5)*255,0,255).astype(np.uint8),[1,90])
    cv2.imwrite(A+name+'_r.jpg',cv2.resize(np.clip(np.dstack([rough*0,rough,rough*0])*255,0,255).astype(np.uint8),(512,512)),[1,82])
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def blocks(n,rows,cols,seed,gap,jit,rnd=.35):
    """Quader mit unregelmaessigen Fugen; liefert Abstand zur Fuge und Block-ID"""
    r=np.random.default_rng(seed); w1,w2=noise(n,3,seed+1,3),noise(n,3,seed+2,3); Y,X=np.mgrid[0:n,0:n].astype(np.float32)
    X=(X+w1*jit)%n;Y=(Y+w2*jit)%n; hs=np.r_[0,np.cumsum(1+r.uniform(-rnd,rnd,rows))]; hs=hs/hs[-1]*n; d=np.zeros((n,n),np.float32); idd=np.zeros((n,n),int)
    ri=np.clip(np.searchsorted(hs,Y,'right')-1,0,rows-1)
    for i in range(rows):
        m=ri==i; ws=np.r_[0,np.cumsum(1+r.uniform(-rnd,rnd,cols))]; ws=ws/ws[-1]*n; o=r.uniform(0,n); x=(X[m]+o)%n; c=np.clip(np.searchsorted(ws,x,'right')-1,0,cols-1)
        dx=np.minimum(x-ws[c],ws[c+1]-x); dy=np.minimum(Y[m]-hs[i],hs[i+1]-Y[m]); q=gap*3
        a=np.clip(q-dx,0,None);b=np.clip(q-dy,0,None); d[m]=np.where((dx<q)&(dy<q),q-np.hypot(a,b),np.minimum(dx,dy)); idd[m]=i*cols+c
    return d,idd
mix=lambda a,b,t:a*(1-t[...,None])+np.array(b)*t[...,None]
def wall():
    n=1024; d,i=blocks(n,8,4,4,5,1.6); r=np.random.default_rng(9); f=noise(n,1.6,1); b=noise(n,2.6,2); g=noise(n,.8,3)
    e=ss(1,13,d+f*1.5); tone=r.uniform(-1,1,64)[i]; tilt=r.uniform(-.25,.25,64)[i]
    h=e*(1+tilt)+f*.055*e+g*.02-ss(1.5,2.3,b+f*.35)*.25
    c=np.ones((n,n,3))*np.array([.40,.385,.375]); c*=(1+tone*.13+f*.07+g*.035+b*.06)[...,None]; c=mix(c,[.12,.115,.115],(1-e)*.85)
    c=mix(c,[.27,.25,.21],ss(.3,1.8,b)*.55); c=mix(c,[.16,.19,.13],ss(.9,2.2,noise(n,2.4,8)+(1-e)*.8)*.55)
    save('wall',c,h,np.clip(.86-e*.08+f*.03,0,1),5.5)
def floor():
    n=1024; d,i=blocks(n,5,4,14,4,1.2,.2); r=np.random.default_rng(19); f=noise(n,1.6,11); b=noise(n,2.7,12); g=noise(n,.7,13); e=ss(1,9,d+f)
    cr=np.abs(noise(n,2.6,15)); crk=(1-ss(.0,.022,cr))*ss(.2,1,noise(n,3,16)); h=e*(1+r.uniform(-.3,.3,64)[i])+f*.045+g*.012-crk*.5
    c=np.ones((n,n,3))*np.array([.33,.325,.33])*(1+r.uniform(-.17,.17,64)[i]+f*.06+b*.07)[...,None]; c=mix(c,[.07,.068,.068],np.clip((1-e)*.9+crk*.8,0,1)); c=mix(c,[.17,.155,.13],ss(.4,2,b)*.5)
    save('floor',c,h,np.clip(.62-ss(.2,1.6,b)*.26+(1-e)*.3+f*.04,.2,1),5)
def stone():
    n=1024; f=noise(n,1.7,21); b=noise(n,2.7,22); g=noise(n,.7,23); pit=ss(1.6,2.6,noise(n,1.3,24)); h=f*.12+g*.025-pit*.4
    c=np.ones((n,n,3))*np.array([.44,.425,.405])*(1+f*.08+b*.1+g*.03)[...,None]; c=mix(c,[.2,.19,.18],np.clip(pit*.6+ss(.8,2.4,b)*.45,0,1)); save('stone',c,h,np.clip(.82+f*.04,0,1),3.5)
def rock():
    n=1024; r=np.random.default_rng(31); p=r.uniform(0,n,(70,2)); P=np.concatenate([p+[a,b] for a in(-n,0,n) for b in(-n,0,n)]); v=np.tile(r.uniform(-1,1,(70,3)),(9,1))
    w=noise(n,2.6,32)*22; w2=noise(n,2.6,33)*22; Y,X=np.mgrid[0:n,0:n]; q=np.c_[(X+w).ravel(),(Y+w2).ravel()]; D,I=cKDTree(P).query(q,k=2)
    k=(D[:,1]-D[:,0]).reshape(n,n).astype(np.float32); dx=q-P[I[:,0]]; t=((dx*v[I[:,0],:2]).sum(1)/70+v[I[:,0],2]).reshape(n,n); f=noise(n,1.8,34); h=t*.9+ss(0,16,k)*.6+f*.12
    c=np.ones((n,n,3))*np.array([.24,.24,.25])*(1+t*.12+f*.12)[...,None]; c=mix(c,[.06,.06,.065],(1-ss(0,12,k))*.8); save('rock',c,h,np.clip(.88+f*.03,0,1),5)
def dirt():
    n=1024; f=noise(n,1.4,41); b=noise(n,2.6,42); g=noise(n,.5,43); sn=ss(.2,1.2,b+f*.25); h=f*.12*(1-sn*.7)+g*.03+sn*.25
    c=np.ones((n,n,3))*np.array([.12,.105,.09])*(1+f*.18+g*.08)[...,None]; c=mix(c,[.56,.58,.63],sn*.9); save('dirt',c,h,np.clip(.95-sn*.2,0,1),4)
def roof():
    n=512; Y,X=np.mgrid[0:n,0:n].astype(np.float32); R=16; ry=Y/n*R; i=np.floor(ry); fy=ry-i; x=X/n*12+(i%2)*.5; j=np.floor(x); fx=x-j; r=np.random.default_rng(5).uniform(-1,1,(R,13)); t=r[i.astype(int),(j%12).astype(int)]
    f=noise(n,1.6,51); e=ss(0,.06,np.minimum(fx,1-fx))*ss(0,.08,1-fy+(np.abs(fx-.5)**2)*-.8); h=fy*.8*e+t*.1+f*.05
    c=np.ones((n,n,3))*np.array([.115,.135,.165])*(1+t*.25+f*.12)[...,None]; c=mix(c,[.02,.02,.025],1-e); save('roof',c,h,np.clip(.6+f*.05,0,1),6)
def wood():
    n=512; Y,X=np.mgrid[0:n,0:n].astype(np.float32); pl=X/n*5; i=np.floor(pl).astype(int)%5; fx=pl-np.floor(pl); r=np.random.default_rng(6).uniform(-1,1,5)[i]; a=noise(n,1.5,61); a=cv2.blur(np.tile(a,(3,1)),(1,91))[n:2*n]; a/=a.std(); e=ss(0,.04,np.minimum(fx,1-fx)); f=noise(n,1.8,62)
    h=e+a*.09+f*.02; c=np.ones((n,n,3))*np.array([.17,.105,.065])*(1+r*.2+a*.2+f*.07)[...,None]; c=mix(c,[.02,.015,.01],1-e); save('wood',c,h,np.clip(.75+a*.05,0,1),4)
def grunge():
    n=512; f=noise(n,1.8,71); g=noise(n,.9,72); Y,X=np.mgrid[0:n,0:n].astype(np.float32); s=2*np.pi*64/n
    wv=np.sin(X*s)*np.cos(Y*s); cv2.imwrite(A+'fab_n.jpg',np.clip((nrm(wv*.5+f*.12,1.3)[...,::-1]*.5+.5)*255,0,255).astype(np.uint8),[1,88])
    m=np.clip(.68+f*.13+g*.05,0,1); cv2.imwrite(A+'grunge.jpg',(m*255).astype(np.uint8),[1,86]); cv2.imwrite(A+'grunge_n.jpg',np.clip((nrm(f*.5+g*.12,1.2)[...,::-1]*.5+.5)*255,0,255).astype(np.uint8),[1,88])
for q in(wall,floor,stone,rock,dirt,roof,wood,grunge): q()
import glob; T=[cv2.resize(cv2.imread(A+k+'_c.jpg'),(300,300)) for k in('wall','floor','stone','rock','dirt','roof','wood')]; N=[cv2.resize(cv2.imread(A+k+'_n.jpg'),(300,300)) for k in('wall','floor','stone','rock','dirt','roof','wood')]
cv2.imwrite('/home/claude/game/test/tex.jpg',np.vstack([np.hstack(T),np.hstack(N)]))
