from chars import *
import chars
def bellhelm(g,h,s=1.,mat='gold',w='head',crack=False,eye='blue'):
    y=h+.60; P=[(y,.155),(y+.02,.165),(y+.05,.15),(y+.14,.118),(y+.26,.106),(y+.33,.09),(y+.375,.05),(y+.385,.008)]
    loft(g,[(y+(a-y)*s,0,0,r*s,r*s*1.06) for a,r in P],mat,w,n=26,sub=2,cap=False); loft(g,[(y+(a-y)*s,0,0,r*s*.94,r*s) for a,r in P[:-1]],'black',w,n=20,sub=1,cap=False,flip=True)
    for t in(.075,.10,.29): tube(g,[((.15 if t<.2 else .102)*s*math.sin(a),y+t*s,(.158 if t<.2 else .108)*s*math.cos(a)) for a in np.linspace(0,2*math.pi,25)],.006*s,mat,w,5,False)
    tube(g,[(0,y+.37*s,0),(0,y+.46*s,0)],.02*s,mat,w,6); tube(g,[(.045*s*math.sin(a),y+(.47+.045*math.cos(a))*s,0) for a in np.linspace(0,2*math.pi,13)],.012*s,mat,w,5,False)
    for e in(1,-1): ball(g,(e*.043*s,y+.185*s,.112*s),(.016*s,.052*s,.016*s),'black',w,10,6); ball(g,(e*.043*s,y+.185*s,.124*s),(.0055*s,.030*s,.006*s),eye,w,7,5)
def chain(g,P,r,mat,w):
    P=cr(P,6)
    for i,p in enumerate(P[:-1]):
        d=P[i+1]-p; d=d/(np.linalg.norm(d)+1e-6); u=np.cross(d,(0,1,0) if i%2 else (1,.2,0)); u/=np.linalg.norm(u)+1e-6
        tube(g,[p+(d*math.cos(a)*1.5+u*math.sin(a))*r*2 for a in np.linspace(0,2*math.pi,7)],r*.55,mat,w,4,False)
def diver():
    J,h=rig(.95,1.12,.19); g=Geo(); T=torsoW(h)
    loft(g,[(h-.08,0,0,.115,.085),(h+.06,0,0,.085,.065),(h+.2,0,0,.105,.08),(h+.36,0,0,.15,.10),(h+.47,0,-.01,.135,.08),(h+.54,0,-.01,.06,.06)],'black',T,n=20)
    for i in range(6):
        y=h+.13+i*.055
        for s in(1,-1): tube(g,[(s*(.108+.010*i)*math.sin(a),y-.03*math.cos(a),(.09+.006*i)*math.cos(a)) for a in np.linspace(.12,2.3,7)],.0095,'bone',T,5)
    tube(g,[(0,h+.1,.09),(0,h+.3,.115),(0,h+.46,.10)],.013,'bone',T,5)
    limbs(g,J,h,1.12,'bone',('bone','bone'),'bone',.62)
    loft(g,[(h+.05,0,0,.12,.095),(h-.12,0,0,.165,.14),(h-.4,0,0,.215,.20),(h-.62,0,0,.24,.23)],'cloth',skirtW(h),n=40,fold=(9,.10,1),hem=.24,cap=False,seed=13)
    loft(g,[(h+.62,0,0,.10,.10),(h+.55,0,-.01,.17,.13),(h+.46,0,-.01,.215,.155),(h+.40,0,-.01,.21,.155)],'gold','chest',n=28,cap=False)
    for i in range(8): a=i*.785+.3; ball(g,(.19*math.sin(a),h+.49,-.01+.145*math.cos(a)),.016,'steel','chest',6,4)
    bellhelm(g,h,1.12); chain(g,[(-.17,h+.45,.1),(-.05,h+.30,.17),(.08,h+.32,.17),(.18,h+.46,.09)],.010,'dark','chest')
    ys=[h+.42-.11*i for i in range(9)]; loft(g,[(y,0,-.03-.012*i,.17+.014*i,.12+.014*i) for i,y in enumerate(ys)],'cloth',capeW(J),n=28,sub=2,arc=(112,248),fold=(9,.09,.8),hem=.3,seed=18)
    x,y,z=J['weapon'][1]; o=np.array((x,y,z)); tube(g,[o+(0,0,-.55),o+(0,0,1.0)],.015,'wood','weapon',7)
    tube(g,[o+(0,0,.95),o+(0,0,1.25),o+(0,.10,1.42),o+(0,.22,1.38),o+(0,.25,1.24)],[.022,.018,.016,.012,.003],'steel','weapon',7); plate(g,[(1.02,.03),(1.16,.05),(1.55,0),(1.16,-.05),(1.02,-.03)],.012,'steel','weapon',o); chain(g,[o+(0,-.02,.9),o+(0,-.16,.7),o+(0,-.03,.45)],.009,'dark','weapon'); return J,g
def stoker():
    J,h=rig(.98,1.06,.29); g=Geo(); T=torsoW(h)
    loft(g,[(h-.1,0,.02,.22,.2),(h+.06,0,.045,.265,.255),(h+.2,0,.05,.275,.27),(h+.36,0,.02,.27,.21),(h+.48,0,-.01,.235,.165),(h+.57,0,-.02,.11,.11)],'skin',T,n=30)
    loft(g,[(h+.42,0,.03,.255,.215),(h+.2,0,.055,.285,.285),(h+.0,0,.04,.27,.26),(h-.3,0,.03,.29,.28),(h-.62,0,.03,.31,.30)],'leather',lambda p:skirtW(h)(p) if p[1]<h else T(p),n=34,arc=(-78,78),fold=(7,.025,1),hem=.06)
    for i in range(5): y=h+.06+i*.062; tube(g,[(.105*math.sin(a)*1.0,y,.075+.305*math.cos(a*.42)) for a in np.linspace(-1.5,1.5,7)],.011,'dark',T,5)
    ball(g,(0,h+.19,.325),(.10,.15,.04),'glow',T,14,8); tube(g,[(.115*math.sin(a),h+.19+.165*math.cos(a),(.352-.02*abs(math.sin(a)))) for a in np.linspace(0,2*math.pi,21)],.016,'dark',T,6,False)
    loft(g,[(h+.06,0,.04,.272,.262),(h+.0,0,.035,.275,.265)],'dark','hips',n=30,sub=1,cap=False)
    limbs(g,J,h,1.06,'skin',('rag','leather'),'leather',1.5); 
    for s in 'LR': pauld(g,J,s,'dark',2,.135,'steel')
    for s in(1,-1):
        for i in range(4): tube(g,[(s*(.24+.05*i),h+.56-.03*i,-.02),(s*(.27+.07*i),h+.72-.05*i,-.05)],[.024,.004],'dark','chest',6)
    y=h+.56; loft(g,[(y,0,.0,.125,.13),(y+.06,0,.01,.135,.145),(y+.22,0,.01,.128,.138),(y+.30,0,0,.10,.11),(y+.33,0,0,.01,.01)],'dark','head',n=22); ball(g,(0,y+.185,.125),(.095,.014,.035),'glow','head',12,5)
    for i in range(3): tube(g,[(-.05+.05*i,y+.13,.142),(-.05+.05*i,y+.06,.146)],.008,'glow','head',5)
    for i in range(6): a=i*1.047; ball(g,(.13*math.sin(a),y+.25,.01+.14*math.cos(a)),.014,'steel','head',6,4)
    tube(g,[(.08,y+.28,-.09),(.11,y+.46,-.14),(.10,y+.52,-.2)],.028,'dark','head',8)
    x,yy,z=J['weapon'][1]; o=np.array((x,yy,z)); tube(g,[o+(0,0,-.75),o+(0,0,1.1)],.02,'dark','weapon',8); ball(g,o+(0,0,1.28),(.20,.17,.20),'dark','weapon',16,8,lo=-90,hi=8); ball(g,o+(0,.01,1.28),(.17,.05,.17),'glow','weapon',14,6)
    tube(g,[o+(.2*math.sin(a),.02,1.28+.2*math.cos(a)) for a in np.linspace(0,2*math.pi,21)],.02,'steel','weapon',6,False); return J,g
def founder():
    J,h=rig(1.14,1.14,.255); g=Geo(); T=torsoW(h)
    loft(g,[(h-.1,0,0,.19,.15),(h+.06,0,0,.135,.11),(h+.2,0,.015,.165,.14),(h+.34,0,.03,.215,.18),(h+.46,0,0,.205,.135),(h+.57,0,-.01,.08,.08)],'black',T,n=30)
    for i in range(7):
        y=h+.09+i*.05
        for s in(1,-1): tube(g,[(s*(.148+.012*i)*math.sin(a),y-.02*math.cos(a),(.125+.0135*i)*math.cos(a)) for a in np.linspace(.32,2.4,8)],.012,'gold',T,6)
    loft(g,[(h+.40,0,.135,.012,.03),(h+.30,0,.15,.036,.045),(h+.18,0,.115,.04,.045),(h+.06,0,.085,.012,.03)],'glow',T,n=12)
    limbs(g,J,h,1.14,'black',('black','black'),'gold',1.12,'gold')
    # Rock wie eine geborstene Glocke
    loft(g,[(h+.08,0,0,.155,.13),(h-.06,0,0,.225,.2),(h-.3,0,-.01,.29,.28),(h-.62,0,-.03,.37,.38),(h-.86,0,-.04,.47,.49),(h-.93,0,-.04,.50,.52)],'dark',skirtW(h),n=64,sub=4,arc=(20,340),fold=(10,.035,1.2),hem=.03,seed=21)
    loft(g,[(h+.06,0,0,.145,.12),(h-.3,0,-.01,.25,.24),(h-.7,0,-.03,.34,.35),(h-.98,0,-.04,.43,.45)],'red',skirtW(h),n=56,sub=3,fold=(12,.08,1.1),hem=.08,cap=False,seed=22)
    for f,r,rr in((-.60,.372,.38),(-.84,.462,.482)): tube(g,[(r*math.sin(a),h+f,-.035+rr*math.cos(a)) for a in np.linspace(math.radians(22),math.radians(338),40)],.017,'gold',skirtW(h),6)
    for i in range(9):
        a=math.radians(40+i*35); P=[]
        for t in np.linspace(0,1,6): r=.30+.17*t; P.append((r*math.sin(a+.10*math.sin(t*7+i)),h-.33-.5*t,-.03+(r+.012)*math.cos(a+.10*math.sin(t*7+i))))
        tube(g,P,[.004,.010,.007,.010,.006,.002],'glow',skirtW(h),5)
    pauld(g,J,'L','gold',3,.125,'steel'); pauld(g,J,'R','gold',3,.125,'steel')
    for s in(1,-1):
        for k in range(2): X=s*(.33+.10*k); Y=h+.52-.10*k; loft(g,[(Y,X,0,.012,.012),(Y-.03,X,0,.035,.035),(Y-.10,X,0,.042,.042),(Y-.14,X,0,.062,.062)],'gold','chest',n=14,sub=2); tube(g,[(s*.22,h+.53,0),(X,Y+.01,0)],.008,'dark','chest',5)
    face(g,h,'black'); bellhelm(g,h-.03,1.42,'gold','head',eye='glow'); y=h+.57
    tube(g,[(.06,y+.50,.10),(.09,y+.40,.13),(.05,y+.31,.155),(.10,y+.22,.165),(.07,y+.12,.195)],[.003,.009,.007,.010,.004],'glow','head',5)
    for i in range(9): a=i*2*math.pi/9; r=.148; t=.20+.06*(i%2); tube(g,[(r*math.sin(a),y+.42,r*math.cos(a)),(r*1.5*math.sin(a),y+.42+t,r*1.5*math.cos(a))],[.018,.002],'dark','head',6)
    for s in(1,-1):
        for k in range(3): chain(g,[(s*(.10+.05*k),y+.08,-.15),(s*(.17+.05*k),h+.35,-.20-.03*k),(s*(.16+.06*k),h+.02-.12*k,-.24)],.012,'steel',lambda p:{'head':1.} if p[1]>h+.5 else {'chest':1.})
    ys=[h+.46-.14*i for i in range(10)]; loft(g,[(yy,0,-.05-.022*i,.23+.036*i,.15+.032*i) for i,yy in enumerate(ys)],'black',capeW(J),n=48,sub=2,arc=(112,248),fold=(12,.07,.8),hem=.2,seed=27)
    # Kloeppelhammer
    x,yy,z=J['weapon'][1]; o=np.array((x,yy,z)); tube(g,[o+(0,0,-.95),o+(0,0,1.0)],.024,'dark','weapon',9)
    for t in(-.93,-.4,.35,.8): tube(g,[o+(0,0,t-.035),o+(0,0,t+.035)],.036,'gold','weapon',10)
    ball(g,o+(0,0,1.2),(.21,.21,.24),'steel','weapon',20,12); tube(g,[o+(0,0,1.40),o+(0,0,1.52),o+(0,0,1.62)],[.09,.075,.01],'gold','weapon',12)
    for i in range(6): a=i*1.047; tube(g,[o+(.19*math.sin(a),.19*math.cos(a),1.05),o+(.225*math.sin(a),.225*math.cos(a),1.2),o+(.19*math.sin(a),.19*math.cos(a),1.35)],.017,'glow' if i%2 else 'gold','weapon',6)
    return J,g
DB=dict(E,chest=(18,0,0),armR=(-34,0,-14),foreR=(-50,0,0),handR=(38,0,0),armL=(-36,0,12),foreL=(-64,0,0))
def fclips():
    C=foe_clips(BB,True,True); K=C['over']; t0,_=K[2]; B=K[0][1]; ov=K[1][1]; sl=K[3][1]; S=[(0,B),(.7,ov)]
    for i in range(3): t=.7+.62*i; S+=[(t+.14,ov),(t+.27,sl),(t+.36,sl)]; S+=[(t+.62,ov)] if i<2 else [(t+.9,sl),(t+1.4,B)]
    C['pound']=S; return C
if __name__=='__main__':
    export('diver',*diver(),foe_clips(DB)); export('stoker',*stoker(),foe_clips(KB,True)); export('founder',*founder(),fclips())
