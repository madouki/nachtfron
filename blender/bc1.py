# Texturen fuer schwache Grafik und Konsole: BC1 mit allen Verkleinerungsstufen, bleibt im Grafikspeicher komprimiert (8:1)
import etcpak,struct,glob,numpy as np; from PIL import Image
A='/home/claude/game/site/assets/'
def lin(x): x=x/255.; return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def srgb(x): return np.where(x<=.0031308,x*12.92,1.055*np.clip(x,0,1)**(1/2.4)-.055)*255
for n in 'wall_c floor_c stone_c rock_c dirt_c roof_c wood_c grunge'.split():
    im=np.asarray(Image.open(A+n+'.jpg').convert('RGB')).astype('f4')[::-1]; S=n!='grunge'; L=lin(im) if S else im/255.; W=L.shape[0]; out=struct.pack('<4sHHB3x',b'BC1a',W,W,int(S))
    while True:
        q=np.clip(srgb(L) if S else L*255,0,255).round().astype('u1'); w=q.shape[0]
        if w<4: q=np.tile(q,(4//w,4//w,1))
        q=np.dstack([q,np.full(q.shape[:2],255,'u1')]); out+=etcpak.compress_bc1_dither(q.tobytes(),q.shape[1],q.shape[0]) if w>64 else etcpak.compress_bc1(q.tobytes(),q.shape[1],q.shape[0])
        if w==1: break
        L=L.reshape(w//2,2,w//2,2,3).mean((1,3))
    open(A+n+'.bc1','wb').write(out)
    B=np.frombuffer(out[12:12+W*W//2],'<u2').reshape(-1,4); I=(B[:,2].astype('u4')|B[:,3].astype('u4')<<16)
    k=lambda c:np.stack([(c>>11)*255/31,(c>>5&63)*255/63,(c&31)*255/31],1); a,b=k(B[:,0]),k(B[:,1]); g4=(B[:,0]>B[:,1])[:,None]; P=np.stack([a,b,np.where(g4,(2*a+b)/3,(a+b)/2),np.where(g4,(a+2*b)/3,0)],1); X=np.stack([P[np.arange(len(I)),I>>(2*i)&3] for i in range(16)],1); D=X.reshape(W//4,W//4,4,4,3).transpose(0,2,1,3,4).reshape(W,W,3)
    print(n,W,len(out),'Fehler RGB',round(float(np.sqrt(((D-im)**2).mean())),2),'vertauscht',round(float(np.sqrt(((D[...,::-1]-im)**2).mean())),2))
