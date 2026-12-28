# Texturen fuer schwache Grafik und Konsole: BC1 mit allen Verkleinerungsstufen, bleibt im Grafikspeicher komprimiert (8:1)
import etcpak,struct,gzip,numpy as np; from PIL import Image
A='/home/claude/game/site/assets/'
def lin(x): x=x/255.; return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x): return np.where(x<=.0031308,x*12.92,1.055*np.clip(x,0,1)**(1/2.4)-.055)*255
def stufen(im,S):
    L=lin(im) if S else im/255.; H,W=L.shape[:2]; out=struct.pack('<4sHHB3x',b'BC1a',W,H,int(S))
    while True:
        q=np.clip(srgb(L) if S else L*255,0,255).round().astype('u1'); h,w=q.shape[:2]; q=np.pad(q,((0,-h%4),(0,-w%4),(0,0)),'edge')
        q=np.dstack([q,np.full(q.shape[:2],255,'u1')]); out+=(etcpak.compress_bc1_dither if min(w,h)>64 else etcpak.compress_bc1)(q.tobytes(),q.shape[1],q.shape[0])
        if w==h==1: return out
        if w>1: L=L[:,:w//2*2].reshape(h,w//2,2,3).mean(2); w//=2
        if h>1: L=L[:h//2*2].reshape(h//2,2,w,3).mean(1)
def zurueck(out,W,H):
    B=np.frombuffer(out[12:12+W*H//2],'<u2').reshape(-1,4); I=(B[:,2].astype('u4')|B[:,3].astype('u4')<<16)
    k=lambda c:np.stack([(c>>11)*255/31,(c>>5&63)*255/63,(c&31)*255/31],1); a,b=k(B[:,0]),k(B[:,1]); g4=(B[:,0]>B[:,1])[:,None]; P=np.stack([a,b,np.where(g4,(2*a+b)/3,(a+b)/2),np.where(g4,(a+2*b)/3,0)],1); X=np.stack([P[np.arange(len(I)),I>>(2*i)&3] for i in range(16)],1); return X.reshape(H//4,W//4,4,4,3).transpose(0,2,1,3,4).reshape(H,W,3)
Q='/home/claude/game/blend/quelle/'
for n in 'wall_c floor_c stone_c rock_c dirt_c roof_c wood_c grunge glas rose banner'.split():
    im=np.asarray(Image.open(Q+n+'.png' if n in('glas','rose','banner') else A+n+'.jpg').convert('RGB')).astype('f4')[::-1]; out=stufen(im,n!='grunge'); H,W=im.shape[:2]; D=zurueck(out,W,H)
    open(A+n+'.bc1.gz','wb').write(gzip.compress(out,9,mtime=0)); print(n,W,H,len(out),'Fehler RGB',round(float(np.sqrt(((D-im)**2).mean())),2)); Image.fromarray(D[::-1].clip(0,255).astype('u1')).save('/tmp/bc_'+n+'.png')
