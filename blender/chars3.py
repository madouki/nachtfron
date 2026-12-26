from chars2 import *
chars.MATS['stone']=((.21,.22,.25),0,.9)
def disc(g,o,r,mat,w,z=0,n=28,th=.01):  # Scheibe mit Normale +z
    o=np.array(o,float); V=[o+(0,0,z)]+[o+(r*math.sin(a),r*math.cos(a),z) for a in np.linspace(0,2*math.pi,n+1)[:-1]]
    g.add(V,[(0,1+(i+1)%n,1+i) for i in range(n)],mat,w=w,smooth=False)
def ringz(g,o,r,t,mat,w,n=28): o=np.array(o,float); tube(g,[o+(r*math.sin(a),r*math.cos(a),0) for a in np.linspace(0,2*math.pi,n+1)],t,mat,w,6,False)
def gearz(g,o,r,mat,w,teeth=12,th=.03,ax='z'):
    o=np.array(o,float); n=teeth*4; P=[]
    for i in range(n): q=r*(1.14 if i%4 in(1,2) else .94); a=2*math.pi*i/n; P.append((q*math.sin(a),q*math.cos(a)))
    f=(lambda u,v,z:(u,v,z)) if ax=='z' else (lambda u,v,z:(z,u,v)); I=[(p[0]*.66,p[1]*.66) for p in P]; V=[o+f(*p,z) for z in(th,-th) for p in P]+[o+f(*p,z) for z in(th,-th) for p in I]; F=[]
    for i in range(n): j=(i+1)%n; F+=[(i,n+i,n+j,j),(2*n+i,2*n+j,3*n+j,3*n+i),(i,j,2*n+j,2*n+i),(n+i,3*n+i,3*n+j,n+j)]
    g.add(V,F+[f[::-1] for f in F] if 0 else F,mat,w=w,smooth=False)
    for k in range(4): a=k*math.pi/2+.3; tube(g,[o+f(0,0,0),o+f(r*.7*math.sin(a),r*.7*math.cos(a),0)],th*.9,mat,w,5)
def cog():
    J,h=rig(1.02,1.1,.205); g=Geo(); T=torsoW(h)
    loft(g,[(h-.08,0,0,.11,.09),(h+.05,0,0,.062,.055),(h+.18,0,0,.075,.07),(h+.32,0,0,.15,.115),(h+.46,0,0,.165,.11),(h+.54,0,0,.06,.06)],'dark',T,n=20)
    for i in range(5):
        y=h+.10+.045*i; tube(g,[((.085+.012*i)*math.sin(a),y,(.075+.010*i)*math.cos(a)) for a in np.linspace(0,2*math.pi,21)],.008,'gold',T,5,False)
    loft(g,[(h+.30,0,0,.165,.128),(h+.40,0,0,.185,.135),(h+.49,0,0,.17,.115),(h+.54,0,0,.09,.075)],'gold','chest',n=26,cap=False)
    o=(0,h+.40,.15); disc(g,o,.105,'cloth2','chest'); ringz(g,o,.108,.013,'gold','chest')
    for i in range(12): a=i*math.pi/6; tube(g,[np.array(o)+(.082*math.sin(a),.082*math.cos(a),.004),np.array(o)+(.098*math.sin(a),.098*math.cos(a),.004)],.004,'black','chest',4)
    tube(g,[o,(.055,h+.455,.158)],.006,'blue','chest',4); tube(g,[o,(-.03,h+.35,.158)],.007,'blue','chest',4)
    gearz(g,(.07,h+.38,-.15),.13,'gold','chest',12,.018); gearz(g,(-.09,h+.24,-.13),.085,'steel',T,10,.016)
    loft(g,[(h+.06,0,0,.10,.085),(h-.06,0,0,.16,.135),(h-.24,0,-.01,.205,.185),(h-.40,0,-.01,.225,.205)],'steel',skirtW(h),n=40,arc=(26,334),fold=(8,.05,1),cap=False)
    limbs(g,J,h,1.1,'dark',('gold','gold'),'gold',.78,'gold'); pauld(g,J,'L','gold',2,.095,'steel'); pauld(g,J,'R','gold',2,.095,'steel')
    y=h+.60; tube(g,[(0,h+.5,0),(0,y+.02,0)],.03,'steel','neck',8); loft(g,[(y,0,0,.05,.05),(y+.03,0,0,.095,.10),(y+.05,0,0,.10,.105)],'gold','head',n=18,cap=False); ball(g,(0,y+.14,0),(.052,.075,.052),'blue','head',12,8)
    for i in range(6): a=i*math.pi/3; tube(g,[(.095*math.sin(a),y+.05,.10*math.cos(a)),(.105*math.sin(a),y+.15,.11*math.cos(a)),(.07*math.sin(a),y+.25,.075*math.cos(a))],.010,'gold','head',5)
    loft(g,[(y+.24,0,0,.09,.095),(y+.27,0,0,.085,.09),(y+.34,0,0,.03,.03),(y+.42,0,0,.004,.004)],'gold','head',n=16)
    x,yy,z=J['weapon'][1]; o=np.array((x,yy,z)); tube(g,[o+(0,0,-.75),o+(0,0,1.22)],.017,'dark','weapon',8); gearz(g,o+(0,.02,1.02),.17,'steel','weapon',10,.014,'x'); plate(g,[(1.18,.03),(1.28,.055),(1.55,0),(1.28,-.055),(1.18,-.03)],.014,'steel','weapon',o)
    for t in(-.72,.3,.78): tube(g,[o+(0,0,t-.025),o+(0,0,t+.025)],.026,'gold','weapon',8)
    return J,g
def garg():
    J,h=rig(.92,1.22,.245,cape=False); g=Geo(); T=torsoW(h)
    loft(g,[(h-.1,0,0,.15,.12),(h+.06,0,.01,.125,.11),(h+.2,0,.015,.17,.145),(h+.36,0,.01,.225,.165),(h+.48,0,-.02,.20,.13),(h+.57,0,-.02,.09,.09)],'stone',T,n=22)
    for i in range(3): tube(g,[((.10+.02*i)*math.sin(a),h+.14+.07*i-.02*math.cos(a),(.135+.012*i)*math.cos(a*.6)) for a in np.linspace(-1.2,1.2,7)],.016,'stone',T,5)
    limbs(g,J,h,1.22,'stone',('stone','stone'),'stone',1.22)
    y=h+.70; loft(g,[(y+.13,0,-.02,.03,.04),(y+.09,0,0,.085,.10),(y,0,.02,.095,.125),(y-.07,0,.05,.075,.115),(y-.12,0,.06,.03,.06)],'stone','head',n=18); loft(g,[(h+.68,0,.0,.07,.08),(h+.52,0,-.01,.10,.10)],'stone','neck',n=12)
    tube(g,[(0,y+.02,.12),(0,y-.02,.21),(0,y-.08,.235)],[.05,.04,.008],'stone','head',8)
    for s in(1,-1):
        ball(g,(s*.045,y+.045,.118),(.02,.010,.012),'blue','head',8,5); tube(g,[(s*.055,y+.09,-.0),(s*.11,y+.20,-.05),(s*.10,y+.31,-.14)],[.032,.022,.004],'stone','head',7); tube(g,[(s*.085,y+.02,.0),(s*.17,y+.06,-.05)],[.03,.004],'stone','head',6)
        R=np.array((s*.09,h+.44,-.13)); E=[(s*.42,h+.98,-.34),(s*.98,h+.80,-.52),(s*.86,h+.36,-.48),(s*.62,h+.14,-.42),(s*.34,h+.02,-.30)]; L=[R]+[np.array(e) for e in E]
        V=[]; F=[]
        for a,b in zip(L[1:],L[2:]):
            i=len(V); m=(a+b)/2*.86+R*.14; V+=[R,a,m,b]; F+=[(i,i+1,i+2),(i,i+2,i+3),(i+2,i+1,i),(i+3,i+2,i)]
        g.add(V,F,'black',w='chest',smooth=False)
        for e in L[1:]: tube(g,[R,(R+e)/2+(0,.03,0),e],[.035,.024,.006],'stone','chest',6)
    tube(g,[(0,h-.02,-.10),(0,h-.22,-.30),(.06,h-.42,-.52),(.16,h-.40,-.74),(.20,h-.30,-.86)],[.055,.045,.034,.022,.006],'stone','hips',8)
    loft(g,[(h+.02,0,0,.158,.13),(h-.18,0,0,.18,.155),(h-.36,0,0,.19,.17)],'rag',skirtW(h),n=30,arc=(-32,32),fold=(7,.05,1),hem=.12,cap=False)
    for bone,sg in(('weapon',-1),('handL',1)):
        x,yy,z=J['weapon'][1]; o=np.array((sg*abs(x),yy,z))
        for k in(-1,0,1): tube(g,[o+(k*.035,-.01,.02),o+(k*.05,.0,.18),o+(k*.055,-.07,.33)],[.02,.016,.002],'dark',bone,6)
    return J,g
def warden():
    J,h=rig(1.2,1.22,.225); g=Geo(); T=torsoW(h)
    loft(g,[(h-.1,0,0,.165,.13),(h+.06,0,0,.125,.10),(h+.22,0,.005,.15,.115),(h+.38,0,.01,.19,.135),(h+.49,0,0,.18,.115),(h+.58,0,-.01,.075,.075)],'black',T,n=28)
    loft(g,[(h+.12,0,.01,.14,.112),(h+.26,0,.014,.165,.13),(h+.40,0,.018,.20,.148),(h+.50,0,.004,.18,.125)],'steel',T,n=24,arc=(-105,105))
    o=np.array((0,h+.34,.158)); disc(g,o,.088,'cloth2',T); ringz(g,o,.092,.011,'gold',T); tube(g,[o,o+(.045,.05,.008)],.005,'blue',T,4); tube(g,[o,o+(-.02,-.045,.008)],.006,'blue',T,4)
    loft(g,[(h+.09,0,0,.145,.115),(h-.08,0,-.005,.20,.17),(h-.42,0,-.02,.275,.26),(h-.80,0,-.035,.35,.35),(h-1.06,0,-.045,.42,.43)],'black',skirtW(h),n=64,sub=4,arc=(20,340),fold=(12,.075,1.2),hem=.10,seed=41)
    loft(g,[(h+.05,0,0,.15,.12),(h-.24,0,0,.19,.175),(h-.62,0,0,.225,.215)],'cloth2',skirtW(h),n=40,arc=(-24,24),fold=(8,.035,1),hem=.05)
    for i in range(4): yy=h-.05-.15*i; ringz(g,(0,yy,.150+.022*i),.028,.006,'gold',skirtW(h),12)
    limbs(g,J,h,1.22,'black',('steel','steel'),'steel',1.02,'gold'); pauld(g,J,'L','steel',4,.12,'gold'); pauld(g,J,'R','steel',4,.12,'gold')
    face(g,h,'bone'); y=h+.74
    loft(g,[(h+.83,0,.012,.066,.09),(h+.75,0,.016,.076,.10),(h+.66,0,.026,.06,.088),(h+.58,0,.04,.022,.05)],'bone','head',n=16,arc=(-75,75)); ball(g,(0,y+.035,.115),(.030,.030,.012),'blue','head',12,6); ringz(g,(0,y+.035,.118),.036,.006,'gold','head',16)
    H=[(h+.56,0,-.02,.14,.12),(h+.64,0,-.02,.115,.12),(h+.74,0,-.015,.118,.14),(h+.84,0,-.02,.105,.132),(h+.95,0,-.05,.055,.085),(h+1.02,0,-.10,.01,.02)]
    loft(g,H,'black','head',n=28,sub=4,arc=(46,314),fold=(7,.03))
    c=np.array((0,h+.80,-.17)); ringz(g,c,.40,.016,'gold','chest',40); ringz(g,c,.31,.009,'gold','chest',36)   # Zifferblatt als Heiligenschein
    for i in range(12):
        a=i*math.pi/6; d=np.array((math.sin(a),math.cos(a),0)); tube(g,[c+d*.315,c+d*.395],.012 if i%3 else .020,'gold' if i%3 else 'blue','chest',5)
        if i%3==0: tube(g,[c+d*.41,c+d*.56],[.022,.002],'gold','chest',6)
    tube(g,[c+(0,0,.012),c+(.19,.21,.012)],[.012,.003],'blue','chest',5); tube(g,[c+(0,0,.012),c+(-.16,.07,.012)],[.014,.004],'blue','chest',5)
    ys=[h+.50-.145*i for i in range(11)]; loft(g,[(yy,0,-.05-.022*i,.225+.030*i,.145+.028*i) for i,yy in enumerate(ys)],'cloth',capeW(J),n=50,sub=2,arc=(108,252),fold=(13,.06,.8),hem=.16,seed=47)
    # Uhrzeiger als Glefe
    x,yy,z=J['weapon'][1]; o=np.array((x,yy,z)); tube(g,[o+(0,0,-.95),o+(0,0,.8),o+(0,0,1.55)],[.024,.021,.013],'dark','weapon',9)
    tube(g,[o+(0,.115*math.sin(a),-.98+.115*math.cos(a)) for a in np.linspace(0,2*math.pi,21)],.017,'gold','weapon',6,False)
    for s in(1,-1): tube(g,[o+(0,0,.72),o+(0,s*.19,.92),o+(0,s*.15,1.12),o+(0,s*.03,1.08)],[.018,.022,.016,.006],'gold','weapon',7)
    plate(g,[(.98,0),(1.16,.10),(1.34,.055),(1.92,0),(1.34,-.055),(1.16,-.10)],.018,'steel','weapon',o); tube(g,[o+(.017,0,1.12),o+(.012,0,1.7)],.005,'blue','weapon',4); tube(g,[o+(-.017,0,1.12),o+(-.012,0,1.7)],.005,'blue','weapon',4)
    return J,g
GB=dict(E,spine=(22,0,0),chest=(20,0,0),head=(-34,0,0),armR=(-30,0,-26),foreR=(-58,0,0),handR=(20,0,0),armL=(-30,0,26),foreL=(-58,0,0),thighL=(-34,0,8),shinL=(48,0,0),thighR=(-14,0,-8),shinR=(40,0,0),loc=(0,-.12,0))
def gclips(): C=foe_clips(GB,False,True); [C.pop(k) for k in('spin','roar','cast','combo')]; return C
if __name__=='__main__':
    N=sys.argv[1:] or ['cog','garg','warden']
    if 'cog' in N: export('cog',*cog(),foe_clips(KB))
    if 'garg' in N: export('garg',*garg(),gclips())
    if 'warden' in N: export('warden',*warden(),foe_clips(BB,True,True))
