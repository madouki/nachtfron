# Aschenkraehe: fliegender Gegner. Koerpermitte liegt 1 m ueber dem Nullpunkt, damit Trefferhoehen wie bei Menschen gelten
from chars import *
def kraehe():
    g=Geo(); o=np.array((0,1.,0)); J={'root':(None,(0,0,0)),'hips':('root',tuple(o)),'head':('hips',(0,1.09,.17)),'tail':('hips',(0,1.02,-.20))}
    for s,n in((1,'L'),(-1,'R')): J['wing'+n]=('hips',(s*.07,1.07,.05)); J['tip'+n]=('wing'+n,(s*.40,1.07,.05)); J['foot'+n]=('hips',(s*.05,.90,-.02))
    loft(g,[(-.24,0,1.02,.03,.03),(-.12,0,1.0,.085,.085),(.02,0,1.0,.112,.118),(.13,0,1.04,.088,.10),(.20,0,1.09,.06,.068)],'black','hips',axis='z',n=14,sub=2)
    ball(g,(0,1.115,.235),(.062,.066,.08),'black','head',14,9); loft(g,[(.275,0,1.118,.030,.034),(.34,0,1.108,.022,.024),(.41,0,1.082,.006,.008)],'bone','head',axis='z',n=8)
    for s in(1,-1): ball(g,(s*.050,1.135,.262),(.013,.013,.014),'glow','head',8,5)
    for i in range(9): a=i*.7; tube(g,[(.03*math.sin(a),1.05+.03*math.cos(a)+.02,.16-.01*i),(.075*math.sin(a),1.06+.075*math.cos(a),.10-.012*i)],[.018,.003],'rag','hips',4)
    def feder(w,p,d,l,b,m='black',th=.0):   # Feder als gewoelbtes Blatt
        p=np.array(p,float); d=np.array(d,float); d/=np.linalg.norm(d); q=np.cross((0,1,0),d); q/=np.linalg.norm(q); V=[]
        for t,k in((0,.35),(.35,1.),(.75,.86),(.93,.5),(1,.06)): c=p+d*l*t+np.array((0,-.035*l*t*t,0)); V+=[c-q*b*k,c+np.array((0,.012,0)),c+q*b*k]
        g.add(V,[(3*i+j,3*i+j+1,3*i+j+4,3*i+j+3) for i in range(4) for j in(0,1)],m,w=w,smooth=True)
    for s,n in((1,'L'),(-1,'R')):
        tube(g,[(s*.06,1.07,.05),(s*.24,1.095,.09),(s*.40,1.08,.05)],[.032,.026,.022],'black','wing'+n,8); tube(g,[(s*.40,1.08,.05),(s*.58,1.085,.07),(s*.74,1.075,.03)],[.022,.016,.008],'black','tip'+n,8)
        for i in range(7): x=.08+.052*i; feder('wing'+n,(s*x,1.07-.003*i,.06),(s*(.10+.05*i),0,-1),.30+.010*i,.038)
        for i in range(8): k=i/7; feder('tip'+n,(s*(.42+.045*i),1.072-.002*i,.055-.02*k),(s*(.42+1.6*k),0,-1+.45*k),.40+.06*math.sin(k*3)+.05*k,.034)
        for i in range(6): x=.10+.055*i; feder('wing'+n,(s*x,1.088,.075),(s*.25,0,-1),.15,.034,'rag')
        tube(g,[(s*.05,.92,-.02),(s*.052,.84,.0),(s*.052,.79,.0)],.009,'bone','foot'+n,5)
        for a in(-.5,0,.5,3.14): tube(g,[(s*.052,.79,0),(s*.052+.05*math.sin(a),.782,.055*math.cos(a))],[.008,.004],'bone','foot'+n,4)
    for i in range(7): a=(i-3)*.16; feder('tail',(0,1.02,-.19),(math.sin(a),0,-math.cos(a)),.30,.032)
    return J,g
def clips():
    W=lambda a,b,y=0,y2=0,x=0,**k:dict(wingL=(x,y,a),wingR=(x,-y,-a),tipL=(x*.6,y2,b),tipR=(x*.6,-y2,-b),**k)
    sit=dict(W(-24,8,74,34,-8),hips=(-24,0,0),head=(20,0,0),tail=(14,0,0)); H=lambda y,x=20:P(sit,head=(x,y,0))
    up=W(52,34,-4,4,-6,hips=(-8,0,0),head=(8,0,0),footL=(70,0,0),footR=(70,0,0),loc=(0,-.05,0)); mi=W(4,30,0,6,8,hips=(-6,0,0),head=(6,0,0),footL=(70,0,0),footR=(70,0,0)); dn=W(-40,-22,6,0,-4,hips=(-10,0,0),head=(10,0,0),footL=(70,0,0),footR=(70,0,0),loc=(0,.06,0)); mu=W(6,-40,10,26,-14,hips=(-7,0,0),head=(7,0,0),footL=(70,0,0),footR=(70,0,0))
    F=lambda T:[(0,up),(T*.22,mi),(T*.45,dn),(T*.72,mu),(T,up)]
    hov=lambda p:P(p,hips=(-46,0,0),head=(38,0,0),tail=(-30,0,0),footL=(-30,0,0),footR=(-30,0,0))
    dive=W(14,-6,44,30,0,hips=(16,0,0),head=(-14,0,0),footL=(80,0,0),footR=(80,0,0)); dive2=P(dive,**W(20,-2,40,28))
    lahm=W(-34,-30,20,20,0,hips=(8,0,24),head=(24,20,0),loc=(0,-.72,0)); lahm2=P(lahm,**W(-18,-16,24,16),hips=(14,0,10),loc=(0,-.72,0))
    ht=W(62,40,-20,-10,0,hips=(-50,0,18),head=(-20,0,0))
    return dict(idle=[(0,sit),(.6,H(34)),(1.1,H(30,4)),(1.7,H(-38)),(2.3,H(-30,26)),(2.8,sit)],flieg=F(.44),schrei=[(0,hov(up)),(.07,hov(mi)),(.14,hov(dn)),(.21,hov(mu)),(.28,hov(up))],sturz=[(0,dive),(.15,dive2),(.3,dive)],
      hit=[(0,ht),(.12,ht),(.34,up)],stagger=[(0,ht),(.25,lahm),(.6,lahm2),(.9,lahm),(1.3,lahm2),(1.7,lahm),(2.7,lahm)],death=[(0,ht),(.2,P(ht,root=(0,130,0))),(.45,P(lahm,root=(0,260,0),loc=(0,-.80,0),hips=(10,0,150))),(.5,P(lahm,root=(0,265,0),loc=(0,-.80,0),hips=(10,0,160)))])
if __name__=='__main__': export('kraehe',*kraehe(),clips())
