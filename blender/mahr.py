# Nachtmahr aus dem Paket von Nachtmahr Remastered (eigenes Projekt) holen und als kleine Datei fuer Nachtfron ablegen
# Aufbau: Laenge Kopf (u32), Kopf (JSON), dann je Teil Lage (u16x4), Normale (i8x4), Farbe + Glut (u8x4), Metall (u8), Index (u16)
import gzip,base64,struct,json,sys,numpy as np
z=gzip.decompress(base64.b64decode(open(sys.argv[1]).read())); n=struct.unpack('<I',z[:4])[0]; H=json.loads(z[4:4+n]); b=z[4+n:]
out=bytearray(); K={}
def put(a):
    global out
    while len(out)%4: out+=b'\0'
    o=len(out); out+=a.tobytes(); return o
for k in('kopf','kiefer','brust','ober','unter','hand'):
    h=H['mahr'+k]; g=lambda key,t,m,c:np.frombuffer(b,t,c*m,h[key]).reshape(c,m)
    C=g('C',np.uint8,4,h['n']).copy(); O=g('O',np.uint8,4,h['n']); C[:,3]=O[:,2]
    assert h['b']==2; K[k]=dict(n=h['n'],i=h['i'],lo=h['lo'],sc=h['sc'],P=put(g('P',np.uint16,4,h['n'])),N=put(g('N',np.int8,4,h['n'])),C=put(C),M=put(O[:,1].copy()),I=put(np.frombuffer(b,np.uint16,h['i'],h['I'])))
hd=json.dumps(K,separators=(',',':')).encode(); hd+=b' '*(-len(hd)%4); d=struct.pack('<I',len(hd))+hd+bytes(out); open(sys.argv[2],'wb').write(gzip.compress(d,9,mtime=0)); print(len(d),K['hand'])
