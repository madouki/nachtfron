# Texturen fuer "Mittel" und "Hoch": Normalen als BC7 (4:1), Rauheit als BC1 (8:1), jeweils mit allen Verkleinerungsstufen
import texture2ddecoder as td,etcpak,struct,gzip,numpy as np; from PIL import Image
A='/home/claude/game/site/assets/'
P=etcpak.BC7CompressBlockParams(); P.init_linear_weights()
def pack(q,bc7):
    h,w=q.shape[:2]; q=np.pad(q,((0,-h%4),(0,-w%4),(0,0)),'edge'); q=np.ascontiguousarray(np.dstack([q,np.full(q.shape[:2],255,'u1')])); b=q.tobytes()
    return etcpak.compress_bc7(b,q.shape[1],q.shape[0],P) if bc7 else etcpak.compress_bc1(b,q.shape[1],q.shape[0])
for n in 'wall_n floor_n stone_n rock_n dirt_n roof_n wood_n fab_n grunge_n wall_r floor_r stone_r rock_r dirt_r roof_r wood_r'.split():
    N=n.endswith('_n'); im=np.asarray(Image.open(A+n+'.jpg').convert('RGB'))[::-1]; L=im.astype('f4'); H,W=L.shape[:2]; out=struct.pack('<4sHHBB2x',b'BC1a',W,H,0,int(N)); erst=None
    while True:
        q=L.clip(0,255).round().astype('u1'); c=pack(q,N); out+=c; erst=erst or c; h,w=L.shape[:2]
        if w==1: break
        L=L.reshape(h//2,2,w//2,2,3).mean((1,3))
        if N: v=L/127.5-1; v/=np.maximum(1e-4,np.linalg.norm(v,axis=2,keepdims=True)); L=(v+1)*127.5
    f=A+n+('.bc7.gz' if N else '.bc1.gz'); z=gzip.compress(out,9,mtime=0); open(f,'wb').write(z)
    fe=''
    if N:
        D=np.frombuffer(td.decode_bc7(erst,W,H),'u1').reshape(H,W,4).astype('f4'); fe=' '.join(f'{np.sqrt(((D[...,list(p)]-im)**2).mean()):.2f}' for p in((2,1,0),(0,1,2)))
    print(n,W,len(out),len(z),fe)
