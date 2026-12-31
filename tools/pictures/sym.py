import sys,math,time;sys.path.insert(0,'/home/claude/r3d')
from lib import *
from svgpathtools import parse_path,Line
K=.062;Z0=.75
G,B,O,R,W,D='#22c274','#2b8cff','#ffae17','#f0465a','#ffffff','#2d3742'
S1='#c3ccd6'
def pt(c):return((c.real-100)*K,(128-c.imag)*K+Z0)
def subs(d):
    for sp in parse_path(d).continuous_subpaths():
        P=[pt(sp[0].start)]
        for g in sp:
            if isinstance(g,Line):P.append(pt(g.end))
            else:P+=[pt(g.point(i/14)) for i in range(1,15)]
        Q=[P[0]]
        for p in P[1:]:
            if math.dist(p,Q[-1])>1e-3:Q.append(p)
        yield Q,math.dist(Q[0],Q[-1])<1e-2
def tube(Q,r,y,m,cyc=False):
    cu=bpy.data.curves.new('c','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=6;sp=cu.splines.new('POLY');sp.points.add(len(Q)-1)
    for a,q in zip(sp.points,Q):a.co=(q[0],y,q[1],1)
    sp.use_cyclic_u=cyc;sp.use_smooth=True;o=bpy.data.objects.new('c',cu);cu.materials.append(m);link(o)
def _dir(p,q):
    d=math.dist(p,q);return((q[0]-p[0])/d,(q[1]-p[1])/d)
def T(d,c,w=8,y=0,rough=.38):
    m=mat(c,rough,0,.5,.3);r=w*K/2
    for sub in parse_path(d).continuous_subpaths():
        runs=[]
        for g in sub:
            if abs(g.start-g.end)<1e-4:continue
            Q=[pt(g.start),pt(g.end)] if isinstance(g,Line) else [pt(g.point(i/20)) for i in range(21)]
            if runs:
                u,v=_dir(*runs[-1][-2:]),_dir(*Q[:2])
                if u[0]*v[0]+u[1]*v[1]>.93:runs[-1]+=Q[1:];continue
            runs.append(Q)
        for Q in runs:
            if len(runs)==1 and math.dist(Q[0],Q[-1])<1e-3 and len(Q)>20:tube(Q[:-1],r,y,m,True);continue
            tube(Q,r,y,m)
            for q in(Q[0],Q[-1]):sphere((q[0],y,q[1]),r,m)
def dot(x,y,r,c,yy=0):q=pt(complex(x,y));sphere((q[0],yy,q[1]),r*K,mat(c,.38,0,.5,.3))
def F(d,c,dep=1.0,y=0,bev=.14,rough=.38):
    for Q,cl in subs(d):
        if cl:Q=Q[:-1]
        prism(Q,y-dep/2,y+dep/2,mat(c,rough,0,.5,.3),None,bev,'y')
def Cc(x,y,r):return f"M{x-r} {y}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0z"
def base():
    cyl((0,0,-.55),7.1,.7,mat('#d3b48c',.6),bevel=.12);cyl((0,0,-.02),7.1,.42,mat('#e7cfae',.6),bevel=.1);cyl((0,0,.3),6.7,.35,mat('#fbfaf7',.6),bevel=.1)
lamp="M112 34C152 34 162 58 162 75S152 116 112 116C101 92 101 58 112 34z"
glass="M30 52Q100 14 170 52L148 124Q100 104 52 124z"
def windscreen(c=D):
    F(glass,'#bfe0f7',.35,.1,.08,.15);T(glass,c,9)
def y_tread():
    F("M18 128V54H50V100H86V54H114V100H150V54H182V128z",D,3.2,0,.22,.75);T("M68 14V88M54 74L68 90 82 74",O,9)
def tyre(crack=False):
    e=empty((0,0,4.75),math.radians(-28));rb=mat('#2b323b',.8);N=72
    prof=[(2.7,-1.2),(3.6,-1.45),(4.15,-1.3),(4.35,-1.0),(4.35,1.0),(4.15,1.3),(3.6,1.45),(2.7,1.2)]
    bm=bmesh.new();rows=[[bm.verts.new((r*math.cos(2*math.pi*i/N),y,r*math.sin(2*math.pi*i/N))) for r,y in prof] for i in range(N)]
    for i in range(N):
        for j in range(len(prof)):a,b=rows[i],rows[(i+1)%N];k=(j+1)%len(prof);bm.faces.new((a[j],a[k],b[k],b[j]))
    obj('t',bm,rb,e)
    for i in range(30):
        t=2*math.pi*i/30
        for yy,off in((-.68,0),(0,.5),(.68,0)):
            tt=t+off*2*math.pi/30;h=empty((4.38*math.cos(tt),yy,4.38*math.sin(tt)),0,e);h.rotation_euler=(0,-tt,0);prism(rrect(-.14,-.26,.14,.26,.05,2),-.36,.36,rb,h,.04)
    cyl((0,0,0),2.75,1.7,mat('#d9dfe5',.3),e,(math.pi/2,0,0),.12);cyl((0,-.75,0),2.2,.5,mat('#aeb8c2',.35),e,(math.pi/2,0,0),.1);cyl((0,-1.0,0),.75,.4,mat('#e9edf1',.3),e,(math.pi/2,0,0),.1)
    for i in range(5):
        a=2*math.pi*i/5+.3;h=empty((0,-.98,0),0,e);h.rotation_euler=(0,a,0);prism(rrect(.5,-.3,2.3,.3,.15,3),-.12,.12,mat('#e9edf1',.3),h,.06,'y')
def y_tyre():tyre()
def y_tpms():T("M60 122C34 90 40 50 56 30M140 122C166 90 160 50 144 30M58 122h84M100 44V80",O,10);dot(100,100,6.5,O)
def y_dip():
    T(Cc(38,40,15),O,9);T("M51 50L160 118",S1,8);T("M112 74L104 88M138 90L130 104",D,7);F("M168 58q20 26 0 40-20-14 0-40z",'#c98a1b',1.2)
def y_cool():T("M100 20V80M100 32h18M100 50h18M34 94q11-11 22 0t22 0M122 94q11 11 22 0t22 0M34 120q11-11 22 0t22 0 22 0 22 0 22 0 22 0",R,9);dot(100,90,13,R)
def y_tank():
    F("M52 48H148V126H52z",'#eef3f7',3.4,0,.4,.3);F("M50 86H150V128H50z",'#f2c14b',3.5,0,.4,.3);F("M80 28H120V48H80z",D,2.4,0,.3);T("M60 66H84M60 108H84",D,6,-1.85);F(Cc(120,86,16),W,.5,-1.8,.08);T("M120 78V88",R,5,-2.15);dot(120,94,3,R,-2.15)
def ring():T(Cc(100,75,38)+"M46 28Q16 75 46 122M154 28Q184 75 154 122",R,10)
def y_brk():ring();T("M100 54V78",R,9);dot(100,94,6,R)
def y_park():ring();T("M90 97V54h13q12 0 12 12t-12 12H90",R,9)
def y_wash():windscreen();T("M100 106V72M100 72Q97 48 76 54M100 72Q103 48 124 54",B,8,-.5);[dot(x,y,5,B,-.5) for x,y in((66,74),(134,74),(80,86),(120,86))]
def y_low():F(lamp,G,1.3,0,.25);T("M88 40L36 56M84 64L32 80M84 88L32 104M88 112L36 128",G,9)
def y_high():F(lamp,B,1.3,0,.25);T("M88 42H36M84 64H32M84 88H32M88 110H36",B,9)
def y_fog():
    F("M88 34C48 34 38 58 38 75S48 116 88 116C99 92 99 58 88 34z",O,1.3,0,.25);T("M112 46H166M116 75H170M112 104H166",O,9);T("M140 20Q154 34 140 48T140 76 140 104 140 130",O,9,-.55)
def y_stopl():
    F("M34 118V80L50 70H150L166 80V118z",'#e9edf1',2.6,0,.4,.3);F("M50 72L66 34H134L150 72z",D,2.2,.1,.3,.15);F("M68 32H132L136 40H64z",'#e9edf1',2.3,.1,.2,.3)
    F("M38 84H64V98H38zM136 84H162V98H136z",'#ff3347',.5,-1.35,.1);F("M88 42H112V48H88z",'#ff3347',.4,-1.1,.05);F("M84 90H116V104H84z",W,.4,-1.35,.05);F("M42 118H62V130H42zM138 118H158V130H138z",D,2,0,.2,.8)
def y_haz():T("M100 16L172 126H28z",R,11);T("M100 60L132 108H68z",R,9)
def y_warn():
    F("M100 10L176 126H24zM100 52L136 108H64z".split('zM')[0]+'z',R,.7,0,.12);F("M100 42L144 112H56z",W,.6,-.25,.1);F("M100 56L130 106H70z",'#ffd5da',.4,-.45,.06);F("M34 126H166V131H34z",S1,3.4,0,.1)
def y_dist():
    F("M44 62L74 112H14z",R,.6,0,.1);F("M44 80L58 105H30z",W,.5,-.2,.06)
    F("M112 104V84l14-6 12-22h34l10 22 6 4v22z",B,2.4,0,.35,.3);F("M134 78l9-17h12v17zM160 61h8l8 17h-16z",D,2.5,0,.1,.15);[F(Cc(x,104,9),D,2.7,0,.2,.8) for x in(130,172)]
    T("M52 126H140M62 118l-10 8 10 8M130 118l10 8-10 8",D,6,-1.2)
def y_defr():windscreen();T("M72 124q-10-14 0-28t0-28M62 80l10-12 10 12M100 120q-10-14 0-28t0-28M90 76l10-12 10 12M128 124q-10-14 0-28t0-28M118 80l10-12 10 12",O,8,-.5)
def y_horn():F("M62 28Q82 62 118 62H150V88H118Q82 88 62 122z",O,2.2,0,.4);F(Cc(162,75,16),D,2.4,0,.5);T("M44 48Q32 75 44 102M26 34Q8 75 26 116",D,8)
def y_head():
    F("M120 28h18q12 0 12 12v24q0 12-12 12h-18q-8 0-8-8V36q0-8 8-8z",D,3.6,0,.5,.6);T("M131 76V92",S1,6,-.8);T("M131 76V92",S1,6,.8);F("M116 90h26q14 0 14 14v26h-46V98q0-8 6-8z",D,4.4,0,.5,.6)
    e=sphere((-1.35,0,5.6),1.65,mat('#f1c29f',.7));sphere((-1.25,0,6.05),1.68,mat('#5a3a28',.8),None,(1.02,1.02,.8));F("M44 130q0-42 36-42 28 0 28 24v18z",B,3,0,.5,.6)
def y_wipe():windscreen();T("M108 114L62 48",D,8,-.55);T("M44 60L80 36",D,9,-.6);T("M92 40Q132 44 142 88M132 78l10 12 8-14",B,7,-.5)
def y_aid():
    F("M34 44H166V130H34z",G,3.6,0,.5,.45);T("M80 42V26h40V42",D,8);F("M90 58h20v18h18v20h-18v18H90V96H72V76h18z",W,.5,-1.9,.1)
def y_tuv():
    # rear number plate with the inspection sticker: month on top (9), year in the middle (27), 2027 is pink
    bk=mat('#12181f',.5);e=empty((0,0,0))
    prism(rrect(-5.5,.9,5.5,4.9,.45),0,.45,bk,e,.08,'y');prism(rrect(-5.32,1.08,5.32,4.72,.35),-.08,.1,mat('#ffffff',.4),e,.03,'y');prism(rrect(-5.32,1.08,-4.5,4.72,.3),-.12,.05,mat('#1c4fb5',.5),e,.02,'y')
    text('D',.7,mat('#ffffff',.5),e,(-4.9,-.14,1.65));text('B',2.2,bk,e,(-3.55,-.1,2.9));text('A1',2.2,bk,e,(4.05,-.1,2.9))
    c=(.15,-.75,3.3);p=mat('#f58bb5',.45)
    f=empty(c);prism(circ(2.62,72),0,.5,p,f,.08,'y');prism(circ(1.42,60),-.06,.1,mat('#fbc3da',.5),f,.03,'y')
    arc=[math.radians(180+q) for q in range(-15,16,3)];prism([(2.56*math.cos(t),2.56*math.sin(t)) for t in arc]+[(2.32*math.cos(t),2.32*math.sin(t)) for t in arc[::-1]],-.05,.1,bk,f,0,'y')
    text('27',1.75,bk,f,(0,-.09,0))
    for m in range(1,13):
        t=math.radians(30*(m-9));text(str(m),.92 if m==9 else .66,bk,f,(-1.93*math.sin(t),-.03,1.93*math.cos(t)),(math.pi/2,-t,0))
def y_vest():
    F("M70 18L44 34 34 62 50 70V130H97V62Q78 50 70 18zM130 18L156 34 166 62 150 70V130H103V62Q122 50 130 18z".split('zM')[0]+'z',O,1.6,0,.3,.6);F("M130 18L156 34 166 62 150 70V130H103V62Q122 50 130 18z",O,1.6,0,.3,.6)
    F("M50 80H97V90H50zM103 80H150V90H103zM50 104H97V114H50zM103 104H150V114H103z",'#eef3f7',.5,-.72,.06,.2);T("M100 66V128",D,4,-.5)
def y_ped():
    F("M58 76L142 92 134 126 50 110z",D,2.4,0,.35,.7);[T(f"M{70+i*18} {86+i*3.4}L{65+i*18} {106+i*3.4}",S1,4,-1.25) for i in range(4)];T("M118 86L140 14",S1,11,.4)
def y_lock():
    T(Cc(78,74,50),D,13);F(Cc(78,74,17),D,1.4,0,.25);T("M30 74H64M92 74H126M78 88V122",D,11);T("M138 92V78q0-16 16-16t16 16V92",S1,8,-.8);F("M126 90H182V132H126z",O,2,-.8,.3);F(Cc(154,108,6),D,.4,-1.9,.05)
def y_oil():
    F("M56 66H128L166 46 176 58 136 112H60z",R,2.4,0,.4);T("M60 88L34 74 30 58",R,9);T("M94 62V46M76 46h36",R,9);F("M184 76q18 24 0 36-18-12 0-36z",'#c98a1b',1.3)
def y_two():
    for x,c in((58,R),(142,O)):e=sphere(((x-100)*K,0,3.6),2.35,mat(c,.25,.25,.6,.6))
    cyl((-2.6,0,1.0),1.5,.9,mat(D,.6));cyl((2.6,0,1.0),1.5,.9,mat(D,.6))
# home icons
def h_questions():tyre()
def pre_sign(k):
    import road;return road
def h_scenes():
    F("M46 24H154V116H46z",W,.7,.2,.25,.5);F("M54 32H146V94H54z",'#a9d8fb',.3,-.2,.04,.6);F("M54 94V80L82 56 104 78 120 64 146 88V94z",'#6fb07c',.35,-.25,.04,.7);F(Cc(126,46,7),'#ffc53d',.35,-.25,.04)
    e=empty((3.2,-1.6,0));m=mat(R,.35,0,.5,.4);sphere((0,0,4.1),1.35,m,e);sphere((0,-1.0,4.15),.62,mat(W,.4),e)
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=48,radius1=.12,radius2=1.24,depth=2.9);o=obj('c',bm,m,e);o.location=(0,0,2.1)
def h_sign(kind):
    import road;road.sign(kind,180,150,4,1.75,1.6)
def run(k,w=960,samples=48):
    reset();setup(w,round(w*336/404),15.8,24,17,(0,0,3.5),samples,-35,.8,2.9);base()
    if k=='h_rules':h_sign('stop')
    elif k=='h_speed':h_sign('v30')
    elif k=='h_grund':h_sign('park')
    else:globals()[k]()
    t=time.time();render(f'/home/claude/r3d/out/{k}.png');print(k,round(time.time()-t,1),flush=True)
ALL=[k for k in list(globals()) if k.startswith('y_')]+['h_rules','h_questions','h_scenes','h_speed']
if __name__=='__main__':
    w,s=int(sys.argv[1]),int(sys.argv[2])
    for k in(sys.argv[3:] or ALL):
        try:run(k,w,s)
        except Exception as e:print('FAIL',k,repr(e))
