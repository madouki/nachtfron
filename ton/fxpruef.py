# Vergleich alt/neu: Einsatz (50 % der Spitze), Zeitpunkt der groessten Lautheit, Klangschwerpunkt
import sys; from klang import *
def neu(): M=json.load(open(Z+'ton.json')); x=lade(Z+'fx.mp3'); o=(abs(x[:int(.35*SR)]).max(1).argmax())/SR-.1; return {n:[x[int((a+o)*SR):int((a+o+d)*SR)] for a,d in L] for n,L in M['fx'].items()}
def m(x):
    e=np.sqrt(np.convolve((x**2).mean(1),np.ones(441)/441,'same')); S=np.abs(np.fft.rfft(x.mean(1)))**2; f=np.fft.rfftfreq(len(x),1/SR); return (e>.5*e.max()).argmax()/SR*1e3,e.argmax()/SR*1e3,np.exp((S*np.log(f+20)).sum()/S.sum()),len(x)/SR
if __name__=='__main__':
    A,B=alte(),neu(); print('Dauer alt %.0f neu %.0f'%tuple(sum(len(x) for L in D.values() for x in L)/SR for D in(A,B)))
    for n in B: a,b=[np.mean([m(x) for x in D[n]],0) for D in(A,B)]; print(n.ljust(11),'Einsatz %4.0f>%4.0f  Spitze %4.0f>%4.0f ms  Schwerpunkt %5.0f>%5.0f Hz  %.2f>%.2fs'%(a[0],b[0],a[1],b[1],a[2],b[2],a[3],b[3]),'  <<' if b[0]>a[0]+22 else '')
