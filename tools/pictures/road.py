import sys,math,time;sys.path.insert(0,'/home/claude/r3d')
from lib import *
AZ,EL,OW,OH=27,46,404,336
C=dict(asph='#7d8794',mark='#ffffff',pave='#ece9e3',grass='#a9cf9a',base='#e7cfae',base2='#d3b48c',tree='#6fb07c',tree2='#8cc48f',trunk='#a87b55',wall='#fbf3e6',roof='#e4785c',roof2='#6d9ec4',
 me='#1f86ff',white='#f7f7f5',coral='#ee6a56',sand='#f3c566',glass='#22303d',bus='#ffc53d')
def P(x,y,z=0):return((x-180)*U,(150-y)*U,z*U)
def plate(x0,y0,x1,y1,r,z0,z1,h,bevel=.06,rough=.6):
    # r order: tl,tr,br,bl in picture terms
    if not isinstance(r,(list,tuple)):r=[r]*4
    tl,tr,br,bl=[q*U for q in r]
    a=P(x0,y1);b=P(x1,y0);return prism(rrect(a[0],a[1],b[0],b[1],[tr,tl,bl,br]),z0*U,z1*U,mat(h,rough),bevel=bevel)
_e=[0]
def flat(pts,z0,z1,h):
    _e[0]=(_e[0]+1)%60;return prism([P(*q)[:2] for q in pts],z0*U,z1*U+_e[0]*.0009,mat(h,.7))
def dash(x0,y0,x1,y1,on=14,off=11,w=3.2):
    L=math.hypot(x1-x0,y1-y0);n=int((L+off)//(on+off));pad=(L-(n*(on+off)-off))/2;ux,uy=(x1-x0)/L,(y1-y0)/L
    for i in range(n):
        s=pad+i*(on+off);line(x0+ux*s,y0+uy*s,x0+ux*(s+on),y0+uy*(s+on),w)
def line(x0,y0,x1,y1,w=3.2):
    L=math.hypot(x1-x0,y1-y0);nx,ny=-(y1-y0)/L*w/2,(x1-x0)/L*w/2
    flat([(x0+nx,y0+ny),(x1+nx,y1+ny),(x1-nx,y1-ny),(x0-nx,y0-ny)],0,.35,C['mark'])
X0,X1,Y0,Y1=50,310,2,298
def slab(r=26):
    plate(X0,Y0,X1,Y1,r,-22,-12,C['base2'],.12);plate(X0,Y0,X1,Y1,r,-12,-5,C['base'],.1);plate(X0,Y0,X1,Y1,r,-5,0,C['asph'],.05,.8)
def block(x0,y0,x1,y1,r,inner):
    plate(x0,y0,x1,y1,r,0,3,C['pave'],.08)
    e=[X0,Y0,X1,Y1];g=9;a=[x0+(g if x0!=X0 else 3),y0+(g if y0!=Y0 else 3),x1-(g if x1!=X1 else 3),y1-(g if y1!=Y1 else 3)]
    plate(*a,[min(max(q-4,5),min(a[2]-a[0],a[3]-a[1])-7) for q in r],2.5,5,C['grass'],.1,.9)
def cross(lines=1):
    slab();R=26
    block(X0,Y0,130,60,[R,3,13,3],0);block(230,Y0,X1,60,[3,R,3,13],0);block(X0,160,130,Y1,[3,13,3,R],0);block(230,160,X1,Y1,[13,3,R,3],0)
    if lines:dash(180,4,180,56);dash(180,182,180,296);dash(54,110,122,110);dash(238,110,306,110)
def straight(mid='dash',a=130,b=230):
    slab();R=26;block(X0,Y0,a,Y1,[R,3,3,R],0);block(b,Y0,X1,Y1,[3,R,R,3],0)
    if mid=='dash':dash(180,4,180,296)
    elif mid:line(180,3,180,297)
def tree(x,y,s=1,k=0):
    m=mat(C['tree2'] if k else C['tree'],.85);e=empty(P(x,y,4));e.scale=(s,s,s);cyl((0,0,.5),.17,1.2,mat(C['trunk'],.8),e)
    sphere((0,0,1.75),1.05,m,e,(1,1,.95));sphere((.35,-.3,2.55),.72,m,e);sphere((-.5,.2,2.2),.7,m,e)
def house(x,y,w=52,d=46,h=17,k=0,rot=0):
    e=empty(P(x,y,4),rot);W,D,H=w*U/2,d*U/2,h*U;wall=mat(C['wall'],.8);prism(rrect(-W,-D,W,D,.05,2),0,H,wall,e,.05)
    rm=mat(C['roof2'] if k else C['roof'],.65);ov=.35;t=1.55
    prism([(-W,H),(W,H),(0,H+t)],-D+.05,D-.05,wall,e,0,'y')
    for s in(-1,1):prism([(s*(W+ov),H-ov*t/W),(s*(W+ov),H-ov*t/W+.34),(0,H+t+.34),(0,H+t)][::s],-D-ov,D+ov,rm,e,.06,'y')
    g=mat('#8fc3e8',.2)
    for wx in(-W*.5,W*.5):prism(rrect(wx-.42,H*.36,wx+.42,H*.82,.05,2),-D-.05,-D+.05,g,e,0,'y')
    prism(rrect(-.32,0,.32,H*.62,.05,2),-D-.05,-D+.05,mat('#b98058',.7),e,0,'y')
    for wy in(-D*.45,D*.45):prism(rrect(wy-.42,H*.36,wy+.42,H*.82,.05,2),W-.05,W+.05,g,e,0,'x')
def car(x,y,r=0,c='me',s=1.1,door=False):
    e=empty(P(x,y,0),-math.radians(r));e.scale=(s,s,s);p=mat(C[c],.32,0,.5,.6);gl=mat(C['glass'],.12,0,.6);W=1.22
    body=[(-2.5,.45),(-2.52,1.0),(-2.35,1.32),(-1.2,1.42),(1.1,1.38),(2.25,1.12),(2.5,.85),(2.5,.45)]
    prism(body[::-1],-W,W,p,e,.2,'x',5)
    cab=[(-2.05,1.3),(-1.45,2.12),(.35,2.12),(1.2,1.3)]
    prism(cab[::-1],-1.02,1.02,gl,e,.12,'x',4,.13)
    prism([(-1.5,2.08),(-1.38,2.26),(.22,2.26),(.42,2.08)][::-1],-.92,.92,p,e,.07,'x',3)
    for sx in(-1,1):
        prism([(-.62,1.3),(-.62,2.12),(-.4,2.12),(-.4,1.3)][::-1],sx*.93-.11,sx*.93+.11,p,e,.03,'x')
        for wy in(-1.5,1.5):
            cyl((sx*1.12,wy,.5),.5,.34,mat('#2b3138',.7),e,(0,math.pi/2,0),.08);cyl((sx*1.27,wy,.5),.26,.1,mat('#dfe4e8',.35),e,(0,math.pi/2,0),.03)
        o=sphere((sx*.82,2.36,.92),.24,mat('#fff6d8',.2,1.2),e,(1.25,.6,.75));sphere((sx*.86,-2.45,1.0),.22,mat('#ff3b3b',.3,.5),e,(1.2,.5,.8))
        sphere((sx*1.32,.85,1.42),.17,p,e,(1,.7,.8))
    prism(rrect(-.42,.55,.42,.78,.04,2),2.48,2.55,mat('#ffffff',.5),e,0,'y');prism(rrect(-.42,.6,.42,.83,.04,2),-2.57,-2.5,mat('#ffffff',.5),e,0,'y')
    if door:
        d=empty((-1.2,.75,0),-math.radians(62),e);prism([(0,.5),(0,1.36),(-1.5,1.4),(-1.5,.5)],-.06,.06,p,d,.03,'x');prism([(-.1,1.42),(-.35,2.02),(-1.35,2.02),(-1.42,1.42)],-.04,.04,gl,d,.02,'x')
def bus(x,y):
    e=empty(P(x,y,0));p=mat(C['bus'],.35,0,.5,.5);W,L=1.75,5.3
    prism(rrect(-W,-L,W,L,.45),.45,3.7,p,e,.22,seg=5);prism(rrect(-W-.03,-L-.03,W+.03,L+.03,.46),1.75,2.95,mat(C['glass'],.12,0,.6),e,.05)
    for sy in[-3.6+i*1.45 for i in range(6)]:
        for sx in(-1,1):prism(rrect(sx*W-.07,sy-.09,sx*W+.07,sy+.09,.02,2),1.75,2.95,p,e)
    prism(rrect(-.9,-3.4,.9,-1.2,.2),3.65,3.95,mat('#ffe19a',.5),e,.08);prism(rrect(-.9,.6,.9,2.8,.2),3.65,3.95,mat('#ffe19a',.5),e,.08)
    for sx in(-1,1):
        for wy in(-3.2,3.3):cyl((sx*1.66,wy,.58),.58,.34,mat('#2b3138',.7),e,(0,math.pi/2,0),.08);cyl((sx*1.82,wy,.58),.3,.08,mat('#dfe4e8',.4),e,(0,math.pi/2,0),.03)
        sphere((sx*1.3,-5.32,1.15),.24,mat('#ff3b3b',.3,.5),e,(1.2,.4,.9));sphere((sx*1.3,5.32,1.05),.26,mat('#fff6d8',.2,1.2),e,(1.2,.4,.8))
def ped(x,y,c='#8d6bd1',z=3,rot=0,s=1):
    e=empty(P(x,y,z),rot);e.scale=(s,s,s);m=mat(c,.7);cyl((-.22,0,.42),.2,.9,mat('#3f4c63',.8),e,bevel=.06);cyl((.22,0,.42),.2,.9,mat('#3f4c63',.8),e,bevel=.06)
    sphere((0,0,1.35),.55,m,e,(1,.8,1.15));sphere((0,0,2.3),.42,mat('#f1c29f',.7),e);sphere((0,-.05,2.45),.43,mat('#5a3a28',.8),e,(1,1,.75))
def octa(r):return[(r*math.cos(math.radians(22.5+45*i)),r*math.sin(math.radians(22.5+45*i))) for i in range(8)]
def sign(kind,x,y,z=5,s=1.0,h=2.6):
    e=empty(P(x,y,z));e.scale=(s,s,s);cyl((0,.12,h/2),.12,h,mat('#c3cad1',.35),e)
    f=empty((0,-.02,h+.9),0,e);f.rotation_euler=(-math.radians(14),0,math.radians(13));wh=mat('#ffffff',.45);bk=mat('#1d232a',.5);red=mat('#e0263c',.4)
    A=lambda pts,d,m,b=.03:prism(pts,-d,.0,m,f,b,'y')
    if kind=='stop':A(octa(2.35),.12,wh);A(octa(2.12),.2,red);text('STOP',1.42,wh,f,(0,-.22,-.02))
    if kind=='prio':
        D=lambda q:[(0,-q),(q,0),(0,q),(-q,0)];A(D(2.6),.12,wh,.06);A(D(1.75),.2,mat('#ffc21f',.4),.05)
    if kind=='yield':
        T=lambda q:[(0,-1.28*q),(1.1*q,.62*q),(-1.1*q,.62*q)];A(rpoly(T(2.35),.3),.14,red,.05);A(rpoly(T(1.45),.12),.2,wh)
    if kind=='park':A(rrect(-2.15,-2.15,2.15,2.15,.35),.1,wh,.05);A(rrect(-1.98,-1.98,1.98,1.98,.28),.17,mat('#1266c4',.4),.03);text('P',3.6,wh,f,(0,-.2,-.05))
    if kind=='bendl':
        D=lambda q,z:[(0,z-q),(q,z),(0,z+q),(-q,z)];A(D(2.45,2.35),.12,wh,.06);A(D(1.65,2.35),.2,mat('#ffc21f',.4),.05)
        A(rrect(-1.95,-3.55,1.95,.05,.22),.1,bk,.03);A(rrect(-1.78,-3.38,1.78,-.12,.16),.16,wh,.02);z=-1.75
        A(rrect(-.34,-3.1,.34,z+.34,.1),.24,bk,.01);A(rrect(-1.45,z-.34,.34,z+.34,.1),.25,bk,.01)
        A(rrect(-.11,z,.11,-.4,.02),.22,bk,0);A(rrect(0,z-.11,1.45,z+.11,.02),.22,bk,0)
    if kind in('zone','zend'):
        on=kind=='zone';c1=red if on else mat('#aab1b8',.5);t=bk if on else mat('#8f979f',.5);A(rrect(-2.05,-2.6,2.05,2.4,.3),.14,wh,.04)
        A(circ(1.5,48,0,.62),.2,c1);A(circ(1.08,48,0,.62),.26,wh);text('30',1.45,t,f,(0,-.29,.6));text('ZONE',1.0,t,f,(0,-.17,-1.72))
        if not on:A([(-1.95,-2.2),(-1.6,-2.45),(1.95,2.0),(1.6,2.25)],.34,bk,0)
    if kind=='v50':A(circ(2.2),.14,red,.05);A(circ(1.62),.22,wh);text('50',2.0,bk,f,(0,-.25,-.03))
    if kind=='v30':A(circ(2.2),.14,red,.05);A(circ(1.62),.22,wh);text('30',2.0,bk,f,(0,-.25,-.03))
    if kind=='zeb':
        A(rrect(-2.1,-2.1,2.1,2.1,.3),.14,mat('#1266c4',.4),.04);A([(-1.75,-1.6),(1.75,-1.6),(0,1.7)],.2,wh,.03)
        A(circ(.27,24,0,.55),.27,bk,0);A([(-.2,.2),(-.75,-1.4),(-.4,-1.4),(0,-.45),(.4,-1.4),(.75,-1.4),(.2,.2)][::-1],.27,bk,0)
    if kind=='halt':A(circ(2.2),.14,mat('#1c8a4d',.45),.05);A(circ(1.75),.2,mat('#ffd23a',.4));text('H',2.5,mat('#1c8a4d',.5),f,(0,-.23,-.03))
def tlight(x,y,green=True,z=5):
    e=empty(P(x,y,z));cyl((0,.1,1.6),.14,3.2,mat('#c3cad1',.35),e);f=empty((0,0,4.5),0,e);f.rotation_euler=(-math.radians(10),0,math.radians(13))
    prism(rrect(-.95,-2.2,.95,2.2,.45),-.35,.35,mat('#232b34',.45),f,.08,'y')
    for i,(on,off) in enumerate((('#ff4a4a','#5a3238'),('#ffc21f','#5a4d30'),('#2fe07e','#2a5a43'))):
        lit=(i==2 and green);prism(circ(.56,40,0,1.35-1.35*i),-.46,-.3,mat(on if lit else off,.35,2.2 if lit else 0),f,.05,'y')
def low():tree(252,284,.6);tree(294,268,.62,1)
AR=[(-.7,.17),(.18,.17),(-.12,.6),(.22,.6),(.7,0),(.22,-.6),(-.12,-.6),(.18,-.17),(-.7,-.17)]
def lights(mode,parent):
    f=parent;bk=mat('#232b34',.5);off='#39434e'
    def lens(cx,cz,col,lit,arrow=False,rr=.7):
        if arrow:
            prism(circ(rr,40,cx,cz),-.46,-.3,mat('#0f151b',.4),f,.04,'y');k=rr*.86
            prism([(cx+x*k,cz+z*k) for x,z in AR][::-1],-.52,-.42,mat(col if lit else off,.4,1.15 if lit else 0),f,0,'y')
        else:prism(circ(rr,40,cx,cz),-.48,-.3,mat(col if lit else off,.35,.95 if lit else 0),f,.06,'y')
        q=[math.radians(a) for a in range(10,171,10)];R=rr+.13
        prism([(cx+R*math.cos(a),cz+R*math.sin(a)) for a in q]+[(cx+(R-.1)*math.cos(a),cz+(R-.1)*math.sin(a)) for a in q[::-1]],-1.05,-.3,bk,f,.02,'y')
    if mode[:3]=='one':
        prism(rrect(-1.02,-1.02,1.02,1.02,.3),-.35,.35,bk,f,.08,'y');prism(circ(.78,40),-.46,-.3,mat('#0f151b',.4),f,.04,'y');on=mode=='one1'
        prism([(-x*.7,z*.7) for x,z in AR],-.52,-.42,mat('#2fe07e' if on else off,.4,1.3 if on else 0),f,0,'y')
        q=[math.radians(a) for a in range(10,171,10)];prism([(.9*math.cos(a),.9*math.sin(a)) for a in q]+[(.8*math.cos(a),.8*math.sin(a)) for a in q[::-1]],-1.05,-.3,bk,f,.02,'y');return
    ar=mode=='full'
    prism(rrect(-1,-2.75,1,2.75,.3),-.35,.35,bk,f,.08,'y')
    lens(0,1.8,'#ff3b3b',mode not in('full','green'),ar);lens(0,0,'#ffc21f',False,ar);lens(0,-1.8,'#2fe07e',mode in('full','green'),ar)
    if mode=='sign':
        prism(rrect(1.12,.82,3.12,2.82,.1),-.22,-.02,bk,f,.03,'y')
        for k,c,d in((1.34,'#ffffff',-.24),(1.04,'#17a35c',-.255)):
            P0=[(2.12+x*k,1.82+z*k*1.02) for x,z in AR];prism(P0[::-1],d,-.2,mat(c,.45),f,0,'y')
    if mode=='arrow':prism(rrect(1.12,-2.75,3.0,.92,.3),-.35,.35,bk,f,.08,'y');lens(2.06,0,'#ffc21f',False,False);lens(2.06,-1.8,'#2fe07e',True,True,.74)
def tl_big(x,y,mode,s=1.25):
    e=empty(P(x,y,4));e.scale=(s,s,s);cyl((0,.15,1.4),.17,2.8,mat('#c3cad1',.35),e);f=empty((0,0,5.4),0,e);f.rotation_euler=(-math.radians(8),0,math.radians(13));lights(mode,f)
def zoom(mode,w=420):
    reset();setup(w,round(w*1.1),3.5 if mode[:3]=='one' else 6.6,16,7,((0 if mode[:3]=='one' or mode=='full' else 1.0),0,0),48,-30,.85,2.4)
    f=empty();cyl((0,.55,-3),.3,12,mat('#aeb8c2',.4),f);lights(mode,f);render(f'/home/claude/r3d/out/tz_{mode}.png');print('tz',mode)
def rpoly(p,r,n=6):
    out=[];N=len(p)
    for i in range(N):
        a,b,c=Vector((*p[i-1],0)),Vector((*p[i],0)),Vector((*p[(i+1)%N],0));u=(a-b).normalized();v=(c-b).normalized();h=u.angle(v)/2;d=r/math.tan(h)
        s,e=b+u*d,b+v*d
        for j in range(n+1):
            q=j/n;m=s*(1-q)**2+b*2*q*(1-q)+e*q*q;out.append((m.x,m.y))
    return out
def face(kind,par,oz=0,s=1.0):
    f=empty((0,0,oz),0,par);f.scale=(s,s,s);wh=mat('#ffffff',.45);bk=mat('#1d232a',.5);red=mat('#e0202f',.4)
    A=lambda pts,d,m,b=.03:prism(pts,-d,.0,m,f,b,'y')
    up=lambda cx,cz,k:[(cx+z*k,cz+x*k*1.35) for x,z in AR];dn=lambda cx,cz,k:[(cx+z*k,cz-x*k*1.35) for x,z in AR]
    if kind=='r208':A(circ(2.2),.14,red,.05);A(circ(1.66),.2,wh);A(dn(-.62,0,.92),.25,bk,0);A(up(.62,0,.92),.25,red,0)
    if kind=='b308':A(rrect(-2.05,-2.05,2.05,2.05,.28),.12,wh,.05);A(rrect(-1.93,-1.93,1.93,1.93,.22),.18,mat('#1560a8',.4),.02);A(dn(-.85,0,1.15),.24,red,0);A(up(.85,0,1.15),.24,wh,0)
    if kind=='merge':
        A(rrect(-2.05,-2.75,2.05,2.75,.32),.1,wh,.04);A(rrect(-1.88,-2.58,1.88,2.58,.24),.14,bk,.01);A(rrect(-1.76,-2.46,1.76,2.46,.2),.18,wh,.01)
        A([(-.86,-2.0),(-.6,-2.0),(-.6,1.45),(-.86,1.45)],.24,bk,0);A([(-1.08,1.4),(-.38,1.4),(-.73,2.05)],.24,bk,0)
        A([(.62,-2.0),(.88,-2.0),(.88,.05),(.3,.66),(.12,.48),(.62,-.06)],.24,bk,0);A([(-.02,.92),(.1,.24),(.6,.75)],.24,bk,0)
    if kind in('ein','einr'):
        o=1.15 if kind=='einr' else 0;bl=mat('#1560a8',.4)
        S=lambda p:[(x,z+o) for x,z in p]
        A(S(rrect(-2.75,-.95,2.75,.95,.22)),.12,wh,.04);A(S(rrect(-2.62,-.82,2.62,.82,.17)),.18,bl,.02)
        A(S([(-2.35,-.42),(1.45,-.42),(1.45,-.7),(2.45,0),(1.45,.7),(1.45,.42),(-2.35,.42)]),.24,wh,0);text('Einbahnstraße',.56,bk,f,(-.3,-.26,o-.03))
    if kind in('rad','einr'):
        o=-1.15 if kind=='einr' else 0
        def T(p,q,w,d=.24):
            u=(Vector((*q,0))-Vector((*p,0))).normalized();n=(-u.y*w/2,u.x*w/2);A([(p[0]-n[0],p[1]-n[1]+o),(q[0]-n[0],q[1]-n[1]+o),(q[0]+n[0],q[1]+n[1]+o),(p[0]+n[0],p[1]+n[1]+o)],d,bk,0)
        A([(x,z+o) for x,z in rrect(-1.75,-1.15,1.75,1.15,.2)],.12,bk,.03);A([(x,z+o) for x,z in rrect(-1.65,-1.05,1.65,1.05,.16)],.17,wh,.01)
        for x in(-1.05,.2):A(circ(.42,32,x,-.25+o),.21,bk,0);A(circ(.32,32,x,-.25+o),.23,wh,0)
        for p,q in(((-1.05,-.25),(-.78,.32)),((-1.05,-.25),(-.45,-.25)),((-.45,-.25),(-.86,.42)),((-.45,-.25),(0,.32)),((-.8,.27),(0,.27)),((.2,-.25),(-.06,.55)),((-.1,.52),(.2,.52)),((-1.05,.42),(-.68,.42))):T(p,q,.09,.27)
        for x,g in((.92,1),(1.32,-1)):T((x,-.6*g),(x,.3*g),.11);A([(x+a*g,z*g+o) for a,z in((-.18,.2),(.18,.2),(0,.72))],.24,bk,0)
    if kind in('v20','r277'):A(circ(2.2),.14,red,.05);A(circ(1.62),.22,wh)
    if kind=='v20':text('20',2.0,bk,f,(0,-.25,-.03))
    if kind=='r277':
        B=lambda x0,z0,x1,z1,r=.03,d=.27,m=bk:A(rrect(x0,z0,x1,z1,r),d,m,0)
        A([(-1.4,-.3),(-.2,-.3),(-.2,.02),(-.4,.42),(-1.2,.42),(-1.4,.02)],.27,red,0);A([(-1.24,.04),(-.36,.04),(-.48,.33),(-1.12,.33)],.29,wh,0)
        B(-1.32,-.44,-1.08,-.28);B(-.52,-.44,-.28,-.28);B(.02,-.045,1.42,.045,.02)
        B(.68,.16,.76,.98);B(.34,.94,1.1,1.02,.03);B(.34,.86,.42,1.0);B(1.02,.86,1.1,1.0);B(.62,.62,.82,.7);A(circ(.1,20,.72,1.12),.27,bk,0)
        B(.63,-1.2,.81,-.5,.08);B(.34,-.36,1.1,-.27,.03);B(.34,-.44,.42,-.3);B(1.02,-.44,1.1,-.3);A(circ(.2,24,.72,-.5),.27,bk,0);A(circ(.1,20,.72,-.5),.3,wh,0);B(.52,-.94,.92,-.66,.1)
    if kind[:3]=='tri':
        T=lambda q:[(0,1.28*q),(-1.1*q,-.62*q),(1.1*q,-.62*q)];A(rpoly(T(2.3),.3),.14,red,.05);A(rpoly(T(1.5),.12),.2,wh)
        g=1 if kind=='tri_r' else -1;w=.13;st=-g*.32
        A(rrect(st-w,-.72,st+w,.78,.02,2),.25,bk,0)
        L=[(.2,.78),(.2,.12),(.52,-.24),(.52,-.72)];A([(g*(x-w),z) for x,z in L]+[(g*(x+w),z+(.05 if 0<i<3 else 0)) for i,(x,z) in list(enumerate(L))[::-1]],.25,bk,0)
def signs2(a,b,x,y,s=1.05):
    e=empty(P(x,y,4));e.scale=(s,s,s);f=empty((0,-.02,2.6),0,e);cyl((0,.16,.9),.13,7.4,mat('#c3cad1',.35),f);f.rotation_euler=(-math.radians(10),0,math.radians(13));face(b,f,0,.92);face(a,f,3.75,.92)
def signzoom(kind,w=440):
    reset();setup(w,w,6.2 if kind[:3]=='ein' else 5.9 if kind=='merge' else 5.1,14,6,((0,0,.3) if kind[:3]=='tri' else (0,0,0)),48,-30,.95,2.4);face(kind,None);render(f'/home/claude/r3d/out/sg_{kind}.png');print('sg',kind)
def bump(g):
    X=lambda x:x if g>0 else 360-x
    for q,z0,z1,h in((0,0,2.9,C['pave']),(8,2.4,4.3,C['grass'])):
        p=[(231.5 if q==0 else 227,33+q*1.7),(184+q,62+q*.6),(184+q,146-q*.6),(231.5 if q==0 else 227,175-q*1.7)];prism(rpoly([P(X(a),b)[:2] for a,b in p],.7 if q==0 else .5),z0*U,z1*U,mat(h,.8),bevel=.07)
    for y,k in((84,0),(122,1)):tree(X(208),y,.62,k)
    for y in(56,152):
        e=empty(P(X(192),y,3));cyl((0,0,.75),.2,1.5,mat('#ffffff',.5),e);cyl((0,0,.95),.215,.4,mat('#e0263c',.5),e)
def _nar(g,a,b):straight(None);dash(180,4,180,34);dash(180,176,180,296);deco_str(True,False);tree(286,30,1);tree(258,64,.7,1);tree(290,150,.8);tree(288,196,.65,1);tree(252,286,.6);bump(g);signs2(a,b,276,262)
def s_nar208():_nar(1,'tri_r','r208');car(156,32,180,'coral');car(205,232)
def s_nar308():_nar(-1,'tri_l','b308');car(155,30,180,'coral');car(205,240)
def deco_cross(br=False,bl=True):
    if br is False:low()
    tree(70,24,.95);tree(104,32,.72,1);house(274,27,46,34,14,1)
    if bl:house(86,232,48,52,16);tree(66,186,.8,1);tree(114,282,.72);tree(66,282,.7,1)
    if br:house(282,262,40,46,15,1);tree(292,190,.7)
def deco_str(l=True,r=True):
    if l:house(88,64,50,50,16);tree(108,122,.8);tree(74,142,1,1);house(86,214,48,56,16,1);tree(108,272,.75);tree(68,272,.8,1)
    if r:tree(286,30,1);tree(258,64,.7,1);house(278,246,44,46,15);tree(292,190,.75);tree(252,288,.65,1)
def s_zebra():
    straight();[flat([(x,98),(x+10,98),(x+10,142),(x,142)],0,.5,C['mark']) for x in(135,151,167,183,199,215)];deco_str(True,False);tree(286,30,1);tree(258,60,.7,1);tree(290,150,.8);tree(254,284,.65,1);tree(290,262,1);ped(246,118,rot=math.pi/2);sign('zeb',264,216,h=2.4);car(205,238)
def s_stop1():cross();flat([(183,176),(228,176),(228,184),(183,184)],0,.45,C['mark']);deco_cross();sign('stop',266,224);car(205,262)
def s_stop2():cross();deco_cross();sign('stop',266,224);car(205,262)
def s_stop3():
    cross();deco_cross(None,False);house(86,222,56,64,15);house(286,200,36,46,13,1);tree(66,280,.8);tree(110,282,.7,1);sign('stop',272,270);car(205,266)
def s_hatch():
    straight(None,86,274);import itertools
    poly=[(180,12),(212,84),(212,216),(180,288),(148,216),(148,84)]
    def ins(y):
        return 32 if 84<=y<=216 else 32*(y-12)/72 if y<84 else 32*(288-y)/72
    for i in range(18):
        y=26+i*15.5
        if y>276:break
        a=max(ins(y+9)-3,0);b=max(ins(y-9)-3,0);q=[(180-a,y+9+4),(180+b,y-9+4),(180+b,y-9-3.5),(180-a,y+9-3.5)]
        if 40<y<266:flat(q,0,.4,C['mark'])
    for p,q in zip(poly,poly[1:]+poly[:1]):line(*p,*q,4)
    for y,s,k in((40,.75,0),(90,.6,1),(150,.8,0),(215,.65,1),(262,.75,0)):tree(67,y,s,k);tree(293,300-y,s,1-k)
    car(117,90,180,'white');car(243,236)
def s_solid():
    straight('solid')
    for x in(155,205):
        line(x,96,x,66,4);flat([(x,52),(x+8,70),(x-8,70)],0,.35,C['mark'])
    deco_str();car(155,150,0,'white');car(205,238)
def teeth():[flat([(238,y-5),(238,y+5),(249,y)],0,.4,C['mark']) for y in(66,78,90,102)]
def teeth_n():[flat([(x-5,52),(x+5,52),(x,41)],0,.4,C['mark']) for x in(136,148,160,172)]
def arc(cx,cy,R,a0,a1,w,on,off):
    a=a0;step=math.degrees(on/R);gap=math.degrees(off/R);n=round((a1-a0+gap)/(step+gap));k=(a1-a0+gap)/(n*(step+gap))
    for i in range(n):
        s0=a0+i*(step+gap)*k;s1=s0+step*k;t=[math.radians(s0+(s1-s0)*j/8) for j in range(9)]
        flat([(cx+(R+w/2)*math.cos(q),cy-(R+w/2)*math.sin(q)) for q in t]+[(cx+(R-w/2)*math.cos(q),cy-(R-w/2)*math.sin(q)) for q in t[::-1]],0,.4,C['mark'])
def s_prio():cross();teeth();deco_cross();sign('prio',266,224);car(284,85,-90,'white');car(205,238)
def s_z30():cross(0);deco_cross();sign('zone',264,226);car(286,85,-90,'coral');car(205,256)
def cross2(vx,hy,hh):
    slab();R=26;a,b,c,d=vx,vx+100,hy,hy+hh
    block(X0,Y0,a,c,[R,3,13,3],0);block(b,Y0,X1,c,[3,R,3,13],0);block(X0,d,a,Y1,[3,13,3,R],0);block(b,d,X1,Y1,[13,3,R,3],0)
    m=vx+50;n=hy+hh/2
    if c>45:dash(m,4,m,c-4)
    dash(m,d+22,m,296);dash(54,n,a-8,n)
    if X1-b>60:dash(b+8,n,306,n)
def s_z30a():
    cross2(165,60,100);house(92,236,50,52,16);tree(144,190,.7);tree(144,276,.75,1);tree(64,190,.7,1);tree(76,24,.95);tree(112,30,.72,1);tree(146,26,.6);tree(290,28,.95,1)
    tree(280,196,.6);sign('zone',296,252);car(76,73,-90,'white',.9);car(125,73,-90,'sand',.9);car(240,238)
def s_z30b():
    cross2(130,32,90);house(86,176,48,52,16);house(86,250,44,40,14,1);tree(114,214,.6,1);tree(64,212,.7);tree(276,152,.85);tree(294,190,.65,1);tree(262,286,.6,1);sign('zone',282,264)
    car(217,186,0,'white',.9);car(217,236,0,'sand',.9);car(178,264)
def s_z30x():cross();deco_cross(False,False);house(76,262,40,42,13);tree(64,196,.7,1);tree(114,284,.65);sign('zend',120,220);sign('yield',264,232);car(205,238)
def s_z30x_a():sign('v50',302,214)
def lamp1(mode):
    e=empty(P(119,49,3));e.scale=(1.55,)*3;cyl((0,.15,1.2),.15,2.4,mat('#c3cad1',.35),e);f=empty((0,0,3.3),0,e);f.rotation_euler=(-math.radians(8),0,math.radians(28));lights(mode,f)
def s_left():
    cross();tree(68,26,.95);tree(94,18,.6,1);house(274,27,46,34,14,1);house(86,232,48,52,16);tree(66,186,.8,1);tree(114,282,.72);tree(66,282,.7,1);tree(296,268,.62,1);tree(246,286,.55)
    tl_big(270,240,'green',1.05);lamp1('one0');car(155,28,180,'white');car(200,132,-18)
def s_left_a():lamp1('one1')
def s_right():cross();deco_cross();sign('v50',296,216);car(205,238)
def s_rped():
    cross();dash(250,62,250,158,8,6,2.6);dash(280,62,280,158,8,6,2.6);deco_cross();tlight(262,234);ped(265,92,'#8d6bd1',0);ped(265,142,'#2ca58d',0,math.pi);car(205,238)
def s_jam():cross();deco_cross();tlight(262,234);car(205,32,0,'white');car(205,238);car(155,268,180,'sand')
def s_pturn():
    cross(0);dash(180,182,180,296);dash(54,110,122,110);dash(180,4,180,38);dash(254,110,306,110);teeth();teeth_n()
    arc(130,160,50,4,88,3.2,12,9);arc(130,160,100,1,89,5,13,8);deco_cross();sign('bendl',276,244,5,1.12,3.0);car(286,85,-90,'white');car(204,214,-7)
def _yroad(catch=False):
    slab();R=26
    if catch:
        for o in list(bpy.data.objects):
            if o.type=='MESH':o.is_shadow_catcher=True
        return
    block(X0,Y0,145,75,[R,3,13,3],0);block(215,Y0,X1,75,[3,R,3,13],0);block(X0,145,145,Y1,[3,13,3,R],0);block(215,145,X1,Y1,[13,3,R,3],0)
def s_yped():
    _yroad();house(86,262,50,46,14);tree(66,192,.6,1);tree(130,200,.6);tree(128,284,.7,1);house(86,28,44,34,14,1);tree(128,30,.75);tree(252,26,.9,1);house(282,28,38,34,13);house(272,240,46,54,16,1);tree(292,172,.6);tree(238,284,.65);tree(244,186,.6,1)
    ped(76,157,'#1fae62',3,-math.pi/2,1.45);car(197,196)
def s_yped_p():_yroad(True);ped(120,157,'#e8394f',1,math.pi,1.45)
def s_yped_c():_yroad(True);car(276,92,-90,'coral')
def s_gsign():_tl();tl_big(274,262,'sign',1.1);car(205,228);car(292,135,90,'white');ped(261,50,'#8d6bd1',3,0,1.3);car(84,135,90,'sand')
def s_garrow():_tl();flat([(118,113),(124,113),(124,157),(118,157)],0,.45,C['mark']);tl_big(274,262,'arrow',1.1);car(205,228);car(86,135,90,'sand');ped(261,50,'#8d6bd1',3,0,1.3)
def _dar(a,b,sx):
    straight(None,a,b);house(82,64,42,48,15);house(82,216,42,54,15,1);tree(a-14,122,.6);tree(68,140,.95,1);tree(a-14,276,.62);tree(66,274,.75,1)
    tree(286,30,1);tree(b+24,40,.7,1);tree(290,96,.8);tree(292,186,.7,1);tree(b+18,288,.55,1);sign('zone',sx,262)
def s_dar1():_dar(138,222,270);car(208,128,0,'white',.9);car(208,78,0,'sand',.9);car(158,38,180,'coral');car(196,232)
def s_dar2():_dar(118,242,284);car(229,128,0,'white',.9);car(229,78,0,'sand',.9);car(143,38,180,'coral');car(196,232)
def s_dar3():_dar(138,222,270);car(208,128,0,'white',.9);car(208,78,0,'sand',.9);car(158,104,180,'coral');car(196,240)
def s_dar4():_dar(138,222,270);plate(216,98,250,186,10,0,3.4,C['asph'],.03,.8);car(208,60,0,'white',.9);car(158,42,180,'coral');car(192,240)
def s_iki():
    slab();R=26;block(X0,Y0,X1,40,[R,R,3,3],0);block(X0,160,150,Y1,[3,13,3,R],0);block(230,160,X1,Y1,[13,3,R,3],0)
    for y in(80,120):dash(54,y,142,y);dash(238,y,306,y)
    dash(190,176,190,296)
    for x in(170,210):line(x+5,206,x+5,186,4);line(x+7,187,x-3,187,4);flat([(x-13,187),(x-2,179),(x-2,195)],0,.35,C['mark'])
    house(88,238,50,54,16);tree(66,186,.75,1);tree(134,190,.6);tree(134,284,.7,1);tree(66,284,.65);tree(74,20,.7);tree(150,20,.6,1);tree(226,20,.6);tree(290,20,.75,1);house(280,244,40,46,15,1);tree(256,188,.65);tree(292,190,.75,1);tree(252,286,.6,1)
    car(170,246);car(210,246,0,'coral')
def _merge():
    straight(None);dash(180,140,180,296);deco_str(True,False);tree(286,30,1);tree(258,70,.7,1);tree(290,140,.8);tree(292,196,.65,1);tree(254,288,.55)
    for q,z0,z1,h in((0,0,2.9,C['pave']),(7,2.4,4.3,C['grass'])):
        prism(rpoly([P(a,b)[:2] for a,b in((231.5-q*.6,5),(184+q,5),(184+q,82-q*.3),(231.5-q*.6,132-q*2.2))],.5),z0*U,z1*U,mat(h,.8),bevel=.07)
    tree(208,30,.62);tree(206,66,.55,1)
    for x,y in((190,92),(204,107),(218,122)):
        e=empty(P(x,y,2.9));cyl((0,0,.6),.18,1.2,mat('#ffffff',.5),e);cyl((0,0,.8),.195,.35,mat('#e0263c',.5),e)
    e=empty(P(278,250,4));cyl((0,.16,3),.14,6,mat('#c3cad1',.35),e);f=empty((0,-.02,5),0,e);f.rotation_euler=(-math.radians(10),0,math.radians(13));face('merge',f,0,.95)
def s_mer1():_merge();car(155,34,0,'white');car(155,264,0,'sand');car(205,232)
def s_mer2():_merge();car(155,34,0,'white');car(205,164,0,'coral');car(155,238)
def bike(x,y,r=0,s=1.35,z=3.2):
    e=empty(P(x,y,z),-math.radians(r));e.scale=(s,s,s);dk=mat('#2b3138',.6);fr=mat('#1fae62',.4);sk=mat('#f1c29f',.7);sh=mat('#ff9f1c',.7);tr=mat('#2f3d57',.8)
    for wy in(-.62,.62):
        bpy.ops.mesh.primitive_torus_add(major_radius=.4,minor_radius=.06,major_segments=40,minor_segments=12);o=bpy.context.object;o.parent=e;o.location=(0,wy,.46);o.rotation_euler=(0,math.pi/2,0);o.data.materials.append(dk)
    def rod(p,q,w,m):
        p,q=Vector(p),Vector(q);d=q-p;bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=16,radius1=w,radius2=w,depth=d.length);o=obj('r',bm,m,e);o.location=(p+q)/2;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();sphere(p,w,m,e);sphere(q,w,m,e)
    for p,q in(((0,-.62,.46),(0,-.22,1.0)),((0,-.62,.46),(0,0,.42)),((0,0,.42),(0,-.22,1.0)),((0,0,.42),(0,.45,1.0)),((0,-.22,1.0),(0,.45,1.0)),((0,.62,.46),(0,.42,1.16))):rod(p,q,.05,fr)
    rod((-.28,.4,1.18),(.28,.4,1.18),.05,dk);rod((-.13,-.2,1.12),(-.14,.12,.8),.12,tr);rod((-.14,.12,.8),(-.14,-.02,.36),.1,tr);rod((.13,-.2,1.12),(.14,.2,.95),.12,tr);rod((.14,.2,.95),(.14,.08,.56),.1,tr)
    rod((0,-.2,1.2),(0,.08,1.72),.24,sh);rod((-.24,.08,1.72),(-.26,.38,1.24),.08,sh);rod((.24,.08,1.72),(.26,.38,1.24),.08,sh);sphere((0,.18,2.1),.23,sk,e);sphere((0,.15,2.2),.26,mat('#1f86ff',.4),e,(.95,1.1,.75))
def s_velo():
    straight(None,120,230);dash(160,86,160,296);[flat([(x,40),(x+9,40),(x+9,74),(x,74)],0,.5,C['mark']) for x in(124,139,154,169,184,199,214)]
    red='#c9505c';flat([(204,84),(230,84),(230,162),(204,146)],0,.3,red)
    for i in range(6):flat([(199,86+i*11),(203,86+i*11),(203,92+i*11),(199,92+i*11)],0,.4,C['mark'])
    for i in range(9):
        y=160+i*11;x0=203 if y<222 else 203+(y-222)*.85
        if x0<222:flat([(x0,y),(229,y+5),(229,y+9),(x0,y+4)],0,.35,C['mark'])
    line(201,150,201,220,4);line(201,219,210,238,4);line(209.5,237,229,257,4);line(203,149,229,164,3)
    plate(240,176,254,295,3,2.6,5.3,red,.02,.9);prism([P(*q)[:2] for q in((231,150),(231,168),(240,184),(254,184),(254,176))],.24,.515,mat(red,.9))
    house(82,64,42,48,15);house(80,216,42,54,15,1);tree(106,124,.62);tree(68,140,.95,1);tree(106,276,.62);tree(66,274,.75,1);tree(286,30,1);tree(256,24,.7,1);tree(290,130,.9);tree(284,196,1,1);tree(286,262,.85)
    sign('zeb',264,96,s=.85);bike(247,238,z=5.2);car(181,240)
def s_give():straight();deco_str();car(210,112,0,'sand');car(155,42,180,'coral');car(205,238)
def s_look():straight();deco_str();car(210,126,0,'sand');car(205,238)
def s_door():straight();deco_str();car(218,116,0,'sand',1.1,True);car(166,238)
def s_osol():straight('solid');deco_str();car(210,126,0,'sand');car(205,238)
def _halt():tree(286,30,1);tree(258,40,.7,1);house(278,250,44,44,16);tree(290,170,.8)
def s_bout():
    straight();plate(226,72,252,236,9,0,3.4,C['asph'],.03,.8);deco_str(True,False);_halt();sign('halt',292,140);bus(228,152);car(205,268)
def s_bhaz():straight();deco_str(True,False);_halt();sign('halt',292,140);bus(208,135);ped(244,96,'#8d6bd1',3,-math.pi/2);ped(248,168,'#2ca58d',3,-math.pi/2);car(205,262)
def s_bno():straight();deco_str(True,False);_halt();sign('halt',292,140);bus(208,135);car(205,262)
def s_bau():
    straight();deco_str(True,False);tree(286,30,1);tree(256,54,.7,1);tree(290,110,.85);tree(290,190,.7,1);tree(254,288,.55)
    plate(216,26,232,176,3,3.0,3.5,'#b98d5e',.02,.95)
    for x,y,k in((224,64,1.0),(225,92,.72)):
        e=empty(P(x,y,3.4));sphere((0,0,0),1.0*k,mat('#a9794a',.95),e,(1,1.15,.75))
    for y in(28,58,88,118,148,178):
        e=empty(P(212 if y<170 else 222,y,3.2));e.scale=(1.35,)*3;cyl((0,0,.08),.34,.16,mat('#3a424b',.7),e);cyl((0,0,.85),.17,1.5,mat('#ffffff',.5),e)
        for z in(.5,1.05):cyl((0,0,z),.185,.3,mat('#e0263c',.5),e)
    signs2('v20','r277',272,254);car(155,60,180,'white');bike(194,136);car(194,244)
def _einp(k,z):
    e=empty(P(122,250,4));e.scale=(1.12,)*3;f=empty((0,0,0),0,e);f.rotation_euler=(-math.radians(8),0,math.radians(20))
    if k=='ein':cyl((0,.16,2.6),.13,5.6,mat('#c3cad1',.35),f)
    face(k,f,z,.88)
def s_ein():
    _yroad();dash(54,110,138,110);dash(222,110,306,110);tree(66,180,.7,1);tree(108,178,.55);tree(66,232,.85);tree(76,284,.65,1);house(88,28,46,36,14,1);tree(128,34,.7);tree(66,58,.55,1);tree(250,28,.85,1);house(284,32,36,36,13);tree(242,176,.65,1);tree(290,178,.75);tree(252,284,.6)
    _einp('ein',5.0);car(78,127,90,'sand')
def s_ein_c():_yroad(True);car(180,214)
def s_ein_b():_yroad(True);_einp('rad',2.9);bike(156,168,180,z=0)
def s_kat():
    slab();R=26
    block(X0,Y0,130,36,[R,3,9,3],0);block(230,Y0,X1,36,[3,R,3,9],0);block(X0,88,130,Y1,[3,11,3,R],0);block(230,88,X1,136,[11,3,3,9],0);block(230,186,X1,Y1,[9,3,R,3],0)
    dash(54,62,122,62);dash(238,62,306,62);dash(180,104,180,200);line(180,204,180,296);dash(238,161,306,161)
    flat([(183,95),(228,95),(228,103),(183,103)],0,.45,C['mark'])
    for k in range(5):flat([(184+k*9.4,199),(190+k*9.4,199),(190+k*9.4,206),(184+k*9.4,206)],0,.45,C['mark'])
    house(86,126,48,46,15);tree(110,168,.7);tree(70,170,.8,1);house(86,218,46,50,16,1);tree(112,266,.7);tree(70,272,.75,1)
    house(284,240,38,44,14);tree(250,206,.55,1);tree(252,280,.65);tree(292,206,.6);tree(292,108,.7,1)
    tl_big(250,115,'red',.95);car(284,148,-90,'sand',1.0);car(205,245)
def s_bped():
    cross(0);dash(171,182,171,296);dash(171,4,171,56);dash(54,110,122,110);dash(290,110,309,110)
    flat([(211,2),(229.5,2),(229.5,298),(211,298)],0,.3,'#c9505c')
    line(210,172,210,297,2.6);line(210,3,210,48,2.6);dash(210,52,210,168,8,6,2.6);dash(230.5,62,230.5,158,8,6,2.6)
    for x in(250,278):dash(x,62,x,158,8,6,2.6)
    tree(70,24,.95);tree(104,32,.72,1);house(86,232,48,52,16);tree(66,186,.8,1);tree(114,282,.72);tree(66,282,.7,1);house(280,28,42,34,14,1);tree(250,204,.7,1);house(280,246,44,48,15);tree(252,282,.65)
    ped(264,96,'#8d6bd1',0,0,1.45);car(187,176,20)
def s_schutz():
    straight(None,120,240);dash(176,4,176,296);dash(216,4,216,296,9,8,3)
    house(82,64,42,48,15);house(80,216,42,54,15,1);tree(106,124,.62);tree(68,140,.95,1);tree(106,276,.62);tree(66,274,.75,1);tree(286,30,1);tree(262,64,.7,1);house(282,246,38,46,15);tree(290,140,.85);tree(264,186,.65,1)
    bike(228,44,0,1.35,0);car(160,112,180,'coral',1.3);car(196,238)
def s_hero():
    cross();deco_cross();sign('prio',266,224);car(155,214,180,'white');car(284,85,-90,'coral');car(205,238);car(92,135,90,'sand')
def run(k,w=960,samples=48):
    reset();setup(w,round(w*OH/OW),OW*U,AZ,EL,(0,0,0),samples);globals()['s_'+k]();t=time.time();render(f'/home/claude/r3d/out/{k}.png');print(k,round(time.time()-t,1),flush=True)
if __name__=='__main__':
    a=sys.argv[1:];w,s=int(a[0]),int(a[1])
    for k in a[2:]:
        if k.startswith('tz_'):zoom(k[3:])
        elif k.startswith('sg_'):signzoom(k[3:])
        else:run(k,w,s)
