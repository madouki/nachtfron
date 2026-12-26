from chars3 import *
def ringer():
    J,h=rig(.94,1.34,.30,cape=False); g=Geo(); T=torsoW(h)
    loft(g,[(h-.1,0,.0,.20,.17),(h+.06,0,.03,.235,.215),(h+.2,0,.02,.255,.225),(h+.36,0,-.02,.30,.225),(h+.48,0,-.05,.285,.19),(h+.57,0,-.06,.15,.13)],'skin',T,n=30)
    ball(g,(-.03,h+.42,-.17),(.235,.225,.175),'skin','chest',18,10)                       # Buckel
    for i in range(5): y=h+.24+i*.082; tube(g,[(-.03-.03+.0*i,y,-.335+.02*abs(i-2)),(-.03,y+.02,-.365+.022*abs(i-2)),(0,y,-.335+.02*abs(i-2))],.018,'bone','chest',5)
    # Lederzeug und Ketten
    loft(g,[(h+.10,0,.03,.250,.232),(h-.02,0,.02,.245,.225)],'leather','hips',n=30,sub=1,cap=False); ringz(g,(0,h+.04,.262),.045,.012,'gold','hips',16)
    loft(g,[(h+.0,0,.01,.235,.205),(h-.22,0,.01,.265,.245),(h-.50,0,0,.29,.27)],'rag',skirtW(h),n=46,arc=(14,346),fold=(11,.08,1),hem=.17,seed=61); loft(g,[(h+.02,0,.03,.235,.215),(h-.40,0,.03,.25,.25)],'leather',skirtW(h),n=22,arc=(-26,26),fold=(5,.02,1),hem=.05)
    chain(g,[(-.27,h+.47,.06),(-.12,h+.34,.235),(.08,h+.20,.262),(.25,h+.10,.12)],.017,'dark',T); chain(g,[(.27,h+.47,.06),(.12,h+.36,.225),(-.06,h+.24,.255),(-.25,h+.12,.12)],.017,'dark',T)
    chain(g,[(-.24,h+.52,-.14),(-.04,h+.40,-.36),(.20,h+.20,-.24)],.017,'dark','chest')
    limbs(g,J,h,1.34,'skin',('rag','leather'),'leather',1.62)
    for s in 'LR':
        x,_,_=J['fore'+s][1]; y0=J['fore'+s][1][1]; y1=J['hand'+s][1][1]
        for k in range(7): t=k/6; y=y0-.06+(y1-y0+.13)*t; r=.094-.022*t; tube(g,[(x+r*math.sin(a),y+.012*math.sin(a),r*1.04*math.cos(a)) for a in np.linspace(0,2*math.pi,13)],.014,'dark','fore'+s,5,False)
    pauld(g,J,'R','dark',3,.165,'gold')
    # kleine Glocken am Guertel
    for i,a in enumerate((-1.25,-.85,.85,1.25,2.2,-2.2)):
        X,Z=.255*math.sin(a),.02+.235*math.cos(a); y=h-.06-.03*(i%2); loft(g,[(y,X,Z,.010,.010),(y-.02,X,Z,.030,.030),(y-.07,X,Z,.036,.036),(y-.095,X,Z,.052,.052)],'gold','hips',n=12,sub=2); tube(g,[(X,y+.07,Z*.96),(X,y,Z)],.006,'dark','hips',4)
    # Geborstene Glocke ueber Kopf und Schultern
    loft(g,[(h+.66,0,.0,.07,.07),(h+.5,0,-.02,.11,.11)],'skin','neck',n=12)
    P=[(-.03,.300),(.0,.312),(.04,.292),(.16,.232),(.30,.212),(.42,.196),(.50,.150),(.545,.07),(.555,.01)]; yb=h+.50
    loft(g,[(yb+a,0,.02,r,r*1.05) for a,r in P],'gold','head',n=34,sub=3,cap=False); loft(g,[(yb+a,0,.02,r*.93,r*.98) for a,r in P[:-1]],'black','head',n=22,sub=1,cap=False,flip=True)
    for t,r in((.055,.292),(.085,.274),(.36,.210)): tube(g,[(r*math.sin(a),yb+t,.02+r*1.05*math.cos(a)) for a in np.linspace(0,2*math.pi,33)],.0105,'gold','head',6,False)
    tube(g,[(0,yb+.54,.02),(0,yb+.62,.02)],.034,'gold','head',7); tube(g,[(.075*math.sin(a),yb+.65+.075*math.cos(a),.02) for a in np.linspace(0,2*math.pi,15)],.022,'gold','head',6,False)
    f=lambda y,a:(np.interp(y,[q[0] for q in P],[q[1] for q in P])*math.sin(a),yb+y,.02+1.05*np.interp(y,[q[0] for q in P],[q[1] for q in P])*math.cos(a))
    cr_=[(-.028,.20),(.05,.10),(.12,.19),(.20,.03),(.28,.12),(.37,-.02),(.45,.06)]
    def out(p,k): c=np.array((0,p[1],.02)); return c+(np.array(p)-c)*k
    tube(g,[out(f(y,a),1.004) for y,a in cr_],[.030,.026,.028,.021,.018,.011,.003],'black','head',6); tube(g,[out(f(y,a),1.05) for y,a in cr_],[.012,.010,.012,.009,.008,.005,.001],'glow','head',5)
    for y0,a0,y1,a1 in((.05,.10,.09,-.16),(.20,.03,.17,-.20),(.28,.12,.33,.30)): tube(g,[out(f(y0,a0),1.004),out(f(y1,a1),1.004)],[.015,.003],'black','head',5)
    for s in(1,-1): tube(g,[out(f(.225+.012*k,s*(.30+.07*k)),1.006) for k in(0,1,2,3)],[.004,.017,.017,.004],'black','head',6); tube(g,[out(f(.232+.012*k,s*(.35+.05*k)),1.05) for k in(0,1,2)],[.002,.007,.002],'glow','head',5)
    # Kloeppel als Keule
    x,yy,z=J['weapon'][1]; o=np.array((x,yy,z)); tube(g,[o+(0,0,-.70),o+(0,0,-.1),o+(0,0,.7),o+(0,0,1.12)],[.030,.026,.032,.055],'dark','weapon',10)
    tube(g,[o+(0,.10*math.sin(a),-.79+.10*math.cos(a)) for a in np.linspace(0,2*math.pi,17)],.026,'dark','weapon',7,False)
    loft(g,[(1.05,0,0,.055,.055),(1.18,0,0,.13,.13),(1.34,0,0,.205,.205),(1.48,0,0,.215,.215),(1.62,0,0,.15,.15),(1.72,0,0,.075,.075),(1.80,0,0,.02,.02)],'steel','weapon',axis='z',n=22) if False else None
    ball(g,o+(0,0,1.38),(.205,.205,.255),'steel','weapon',20,12); tube(g,[o+(0,0,1.58),o+(0,0,1.76),o+(0,0,1.84)],[.085,.06,.012],'steel','weapon',10)
    for t,r in((1.30,.206),(1.46,.200)): tube(g,[o+(r*math.sin(a),r*math.cos(a),t) for a in np.linspace(0,2*math.pi,25)],.016,'gold','weapon',6,False)
    for k in range(9): t=-.34+.05*k; tube(g,[o+(.036*math.sin(a),.036*math.cos(a),t+.02*a/6.3) for a in np.linspace(0,2*math.pi,9)],.010,'leather','weapon',4,False)
    chain(g,[o+(0,-.03,1.06),o+(.05,-.17,.75),o+(.02,-.15,.35),o+(0,-.03,.1)],.015,'dark','weapon')
    return J,g
RB=dict(hips=(6,-10,0),spine=(18,-5,0),chest=(16,-6,0),head=(-26,16,0),armR=(-34,0,-22),foreR=(-44,0,0),handR=(26,0,0),armL=(-34,0,20),foreL=(-54,0,0),thighL=(-30,0,8),shinL=(38,0,0),footL=(-8,0,0),thighR=(-2,0,-8),shinR=(32,0,0),footR=(-20,0,0),loc=(0,-.10,0))
if __name__=='__main__': export('ringer',*ringer(),foe_clips(RB,True,True))
