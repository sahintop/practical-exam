import sys,math;sys.path.insert(0,'/home/claude/r3d')
from lib import *
import road
from bpy_extras.object_utils import world_to_camera_view as w2c
SL,SL2,CR,DK,LG='#46525f','#36414d','#f0ebe2','#262d36','#cfd6dd'
def w(X,Y):return X/U+180,150-Y/U
def scaled(fn,X,Y,s,*a,**k):
    old=set(bpy.data.objects);fn(*w(X,Y),*a,**k)
    for o in set(bpy.data.objects)-old:
        if o.type=='EMPTY' and o.parent is None:o.scale=(s,s,s);o.location=(X,Y,0)
def box(x0,x1,y0,y1,z0,z1,h,bev=.08,rough=.6,rot=None):
    o=prism(rrect(x0,y0,x1,y1,min(.12,(x1-x0)/3,(y1-y0)/3),3),z0,z1,mat(h,rough),None,bev);return o
def rod(a,b,r,h,rough=.45,r2=None):
    a,b=Vector(a),Vector(b);d=b-a;m=mat(h,rough);bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=32,radius1=r,radius2=r2 or r,depth=d.length)
    o=obj('r',bm,m);o.location=(a+b)/2;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();sphere(a,r,m);sphere(b,r2 or r,m);return o
def beam(a,b,wx,wy,h,rough=.7):
    a,b=Vector(a),Vector(b);d=b-a;o=prism(rrect(-wx/2,-wy/2,wx/2,wy/2,min(wx,wy)*.35,5),-d.length/2,d.length/2,mat(h,rough),None,.05)
    o.location=(a+b)/2;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def plane(x0,x1,y0,y1,z,h,rough=.9):prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z-.2,z,mat(h,rough))
def mirror(c,n,wd,ht,shell,stem=None):
    n=Vector(n).normalized();e=empty(c);e.rotation_euler=(-n).to_track_quat('Y','Z').to_euler()  # local -Y faces viewer
    prism(rrect(-wd/2,-ht/2,wd/2,ht/2,ht*.36),-.02,.5,mat(shell,.4,0,.5,.4),e,.12,'y',5)
    m=bpy.data.materials.get('MIR')
    if not m:
        m=bpy.data.materials.new('MIR');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.93,.96,1,1);b.inputs['Metallic'].default_value=1;b.inputs['Roughness'].default_value=.02
    prism(rrect(-wd/2+.14,-ht/2+.14,wd/2-.14,ht/2-.14,ht*.3),-.07,.0,m,e,0,'y')
PTS={}
def outside_lane():
    plane(-400,400,-500,1500,-.3,'#a9cf9a');plane(-54,19,-500,1500,0,'#7d8794',.8);plane(19,34,-500,1500,1.2,'#ece9e3')
    for y in range(-480,1400,90):plane(-18.2,-16.8,y,y+45,.25,'#ffffff')
    plane(17.0,18.2,-500,1500,.25,'#ffffff');plane(-53,-51.8,-500,1500,.25,'#ffffff')
    scaled(road.car,0,170,9.5,0,'white');scaled(road.car,-35,250,9.5,0,'sand');scaled(road.car,1,-75,9.5,0,'coral');scaled(road.car,-35,-60,9.5,0,'sand');None
    for X,Y,s,k in((50,105,13,0),(58,185,16,1),(50,300,17,0),(60,430,19,1),(-74,120,13,1),(-84,200,17,0),(-74,310,17,1),(-88,450,20,0),(48,-60,14,0),(-74,-90,15,1),(52,-150,17,1),(-70,-190,17,0)):scaled(road.tree,X,Y,s,1,k)
    for X,Y,k in((112,170,0),(118,280,1),(-140,250,0),(-140,390,1),(120,420,0)):scaled(road.house,X,Y,17,64,54,19,k)
def outside_ped(var):
    plane(-400,400,-500,1500,-.3,'#a9cf9a');plane(-54,40,-500,1500,0,'#7d8794',.8);plane(40,58,-500,1500,1.2,'#ece9e3');plane(-72,-54,-500,1500,1.2,'#ece9e3')
    for y in range(-480,1400,90):plane(-17.8,-16.4,y,y+45,.25,'#ffffff')
    scaled(road.car,27,80,9.5,0,'sand',1,True);scaled(road.car,1,-78,9.5,0,'coral');scaled(road.car,27,142,9.5,0,'white');scaled(road.car,27,214,9.5,0,'me');scaled(road.car,-36,330,9.5,180,'white')
    for X,Y,q,k in((72,120,14,0),(76,215,17,1),(74,320,17,0),(80,450,20,1),(-84,130,14,1),(-90,215,17,0),(-86,330,18,1),(-92,460,20,0)):scaled(road.tree,X,Y,q,1,k)
    for X,Y,k in((124,170,1),(128,290,0),(-140,190,0),(-142,320,1),(130,430,1)):scaled(road.house,X,Y,17,64,54,19,k)
    person(9.5,57,math.radians(-9),True) if var=='see' else person(9.5,57,math.radians(118))
def person(X,Y,rz,wave=False):
    e=empty((X,Y,.1),rz);sh=mat('#ee5a4a',.7);tr=mat('#2f3d57',.8);sk=mat('#f1c29f',.65);hr=mat('#4a2f22',.85);bk=mat('#1d232a',.5)
    for x in(-1.25,1.25):
        o=prism(rrect(-.95,-1.05,.95,1.05,.8),.6,7.6,tr,e,.3);o.location=(x,0,0);sphere((x,-.5,.65),1.05,bk,e,(.95,1.5,.65))
    sphere((0,0,8.0),2.3,tr,e,(1,.72,.6));o=prism(rrect(-2.35,-1.35,2.35,1.35,1.2),7.8,13.1,sh,e,.9,seg=6);sphere((0,0,12.6),2.3,sh,e,(1.05,.66,.55))
    def limb(a,b,rr,m):
        a,b=Vector(a),Vector(b);d=b-a;bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=rr,radius2=rr,depth=d.length);q=obj('l',bm,m,e);q.location=(a+b)/2;q.rotation_euler=d.to_track_quat('Z','Y').to_euler();sphere(a,rr,m,e);sphere(b,rr,m,e)
    limb((-2.7,0,12.4),(-4.4,-.5,13.4),.72,sh) if wave else limb((-2.7,0,12.4),(-3.3,-.2,9.6),.72,sh)
    if wave:limb((-4.4,-.5,13.4),(-4.8,-.8,16.6),.6,sk);sphere((-4.85,-.85,17.3),.9,sk,e,(.9,.5,1.1))
    else:limb((-3.3,-.2,9.6),(-3.0,-.9,7.3),.6,sk)
    if wave:limb((2.7,0,12.4),(3.3,-.2,9.6),.72,sh);limb((3.3,-.2,9.6),(3.0,-.9,7.3),.6,sk)
    else:limb((2.7,0,12.4),(3.2,-1.2,10.0),.72,sh);limb((3.2,-1.2,10.0),(2.6,-3.4,9.6),.6,sk)
    limb((0,0,13),(0,0,14.4),.75,sk);sphere((0,0,15.9),1.75,sk,e,(.93,.95,1.05));sphere((0,.35,16.35),1.86,hr,e,(.97,.97,.95))
    for x in(-.62,.62):sphere((x,-1.62,15.95),.24,bk,e)
    sphere((0,-1.78,15.45),.24,sk,e)
def build(cam=(0,-6,11.9),var=None):
    # outside
    if var:outside_ped(var)
    else:outside_lane()
    global OUT;OUT=set(bpy.data.objects)
    # dashboard
    prof=[(9.6,8.3),(6.6,8.75),(5.5,8.55),(5.0,7.9),(5.1,6.7),(5.7,5.4),(6.0,2.0),(9.6,2.0)]
    prism(prof[::-1],-7.7,7.7,mat(SL,.65),None,.22,'x',5)
    prism([(5.03,7.55),(4.78,7.4),(4.82,6.95),(5.12,6.8)],-7.6,7.6,mat('#e2c9a4',.6),None,.05,'x')
    # hood and cluster
    e=empty((-3.6,5.0,8.35));e.rotation_euler=(math.radians(-14),0,0)
    prism(rrect(-2.05,-.85,2.05,.95,.55),-.25,1.6,mat(SL2,.6),e,.16,'y',5);prism(rrect(-1.8,-.66,1.8,.74,.4),-.32,-.2,mat('#10161d',.25),e,.02,'y')
    for sx in(-1,1):
        prism(circ(.5,40,sx*1.12,.02),-.37,-.3,mat('#5db1ff',.4,.7),e,0,'y');prism(circ(.42,40,sx*1.12,.02),-.4,-.33,mat('#10161d',.3),e,0,'y')
        prism([(sx*1.12-.03,.0),(sx*1.12+.03,.0),(sx*1.12+.24,.3),(sx*1.12+.19,.33)],-.43,-.36,mat('#ffffff',.4,.8),e,0,'y')
    # centre screen, vents
    e=empty((.55,4.75,8.0));e.rotation_euler=(math.radians(-12),0,0);prism(rrect(-1.75,-.95,1.75,.95,.22),-.1,.35,mat(SL2,.4),e,.06,'y')
    prism(rrect(-1.6,-.8,1.6,.8,.14),-.15,-.08,mat('#dcefff',.4,.35),e,0,'y')
    prism([(-.35,-.8),(.05,-.8),(.3,-.1),(.15,.8),(-.2,.8),(-.05,-.05)],-.19,-.13,mat('#1f86ff',.4,.4),e,0,'y')
    prism([(-1.6,.1),(-.12,-.1),(-.1,.1),(-1.6,.32)],-.18,-.12,mat('#ffffff',.4,.5),e,0,'y');prism([(.3,-.1),(1.6,.15),(1.6,.36),(.24,.1)],-.18,-.12,mat('#ffffff',.4,.5),e,0,'y')
    for vx in(3.4,5.9,-6.5):
        e=empty((vx,5.0,8.05));e.rotation_euler=(math.radians(-10),0,0);prism(rrect(-.85,-.36,.85,.36,.2),-.08,.3,mat(SL2,.5),e,.05,'y')
        for q in(-.17,0,.17):prism(rrect(-.7,q-.04,.7,q+.04,.03,2),-.14,-.05,mat('#8794a1',.5),e,0,'y')
    prism(rrect(2.6,3.6,6.9,6.3,.35),4.98,5.6,mat(SL,.65),None,.1,'y')
    # centre console, gear knob
    prism([(5.6,5.6),(5.6,2),(-4,2),(-4,4.0),(2.2,4.3)],-1.3,1.6+.3,mat(SL2,.65),None,.2,'x',4);rod((.3,2.0,4.3),(.3,1.8,5.6),.12,LG);sphere((.3,1.78,5.95),.46,mat(DK,.45,0,.5,.4))
    # wheel
    W=Vector((-3.6,2.7,7.35));e=empty(W);e.rotation_euler=(math.radians(-24),0,0)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.95,minor_radius=.21,major_segments=96,minor_segments=24);t=bpy.context.object;t.parent=e;t.rotation_euler=(math.pi/2,0,0);t.data.materials.append(mat(DK,.5,0,.5,.2))
    for p in t.data.polygons:p.use_smooth=True
    prism(rrect(-.75,-.58,.75,.5,.32),-.25,.3,mat(SL2,.5),e,.12,'y',5);prism(circ(.24,40),-.32,-.2,mat(LG,.3),e,.03,'y')
    for pts in([(-1.9,-.2),(-.6,-.3),(-.6,.25),(-1.9,.18)],[(.6,-.3),(1.9,-.2),(1.9,.18),(.6,.25)],[(-.28,-1.85),(.28,-1.85),(.34,-.45),(-.34,-.45)]):prism(pts,-.1,.12,mat(SL2,.5),e,.06,'y')
    rod((-3.6,2.9,7.2),(-3.6,5.2,6.6),.42,SL2)
    # turn stalk (left of the wheel)
    rod((-4.0,3.5,7.7),(-6.35,3.0,8.35),.13,DK,.4,.17);rod((-6.0,3.08,8.25),(-6.55,2.96,8.4),.21,'#e9edf1',.35)
    # doors, sills, pillars, header, roof
    for s in(-1,1):
        X=s*7.75
        prism([(8.4,8.4),(8.4,1.5),(-9,1.5),(-9,8.0),(3,8.15)],X-.3,X+.3,mat(CR,.75),None,.14,'x',4);prism([(6.6,7.2),(6.4,6.2),(-9,5.9),(-9,6.9)],X-s*.42-.14,X-s*.42+.14,mat(SL,.7),None,.08,'x')
        beam((s*7.7,8.9,8.1),(s*6.75,3.2,15.5),.62,.5,CR);beam((s*6.75,3.3,15.55),(s*6.75,-8,15.8),.6,.5,CR)
    beam((-6.9,3.2,15.6),(6.9,3.2,15.6),.7,.55,CR);prism(rrect(-6.9,-9,6.9,3.3,.4),15.75,16.0,mat('#f3eee6',.8,.32),None,.1)
    for s in(-1,1):
        e=empty((s*3.5,2.75,15.25));e.rotation_euler=(math.radians(66),0,0);prism(rrect(-2.3,-.75,2.3,.75,.3),-.09,.09,mat('#e3ddd2',.8),e,.06,'z')
    # mirrors
    cam=Vector(cam);M=Vector((0.15,3.7,14.0))
    def nrm(p,out):return((cam-p).normalized()+Vector(out).normalized()).normalized()
    rod((0.1,3.6,15.3),(0.15,3.95,14.3),.13,DK);mirror(M,nrm(M,(0,-1,-.075)),4.1,1.25,DK)
    for s in(-1,1):
        p=Vector((s*9.0,5.7,9.35));mirror(p,nrm(p,(s*.20,-1,-.05)),2.3,1.65,'#1f86ff');rod((s*7.9,6.6,8.6),(s*8.5,6.1,8.8),.25,'#1f86ff')
        PTS['mL' if s<0 else 'mR']=p
    PTS.update(mI=M,stalk=Vector((-6.3,3.0,8.3)),hub=W,cluster=Vector((-3.6,4.6,8.4)),pillar=Vector((-7.75,2,8.2)))
def run(wd,smp,var=None):
    C=(-2.9,-3.6,12.1) if var else (0,-6,11.9)
    reset();setup(wd,round(wd*336/404),10,0,0,(0,0,0),smp,-35,.85,2.6);build(C,var)
    s=bpy.context.scene;c=s.camera;c.data.type='PERSP';c.data.sensor_fit='HORIZONTAL';c.data.angle=math.radians(64 if var else 90);c.location=C
    c.rotation_euler=(math.radians(84 if var else 86),0,math.radians(-6 if var else 0));c.data.clip_end=3000;c.data.clip_start=.05
    s.cycles.max_bounces=6
    fl=bpy.data.lights.new('f','AREA');fl.energy=260;fl.size=9;fl.color=(1,.97,.92);o=bpy.data.objects.new('f',fl);link(o);o.location=(0,-7,14.8);o.rotation_euler=(math.radians(62),0,0)
    for q in set(bpy.data.objects)-OUT:q.visible_glossy=False
    bpy.data.objects['sun'].visible_glossy=False
    bpy.context.view_layer.update()
    def F(x,y,z=0):v=w2c(s,c,Vector((x,y,z)));return round(v.x*404,1),round((1-v.y)*336,1)
    if var:
        print('PT head',F(9.5,57,17),F(9.5,57,1));print('PT strip',[F(*q) for q in((-9,38),(9,38),(9,54),(-9,54))])
        P=[(-1.5,41),(-6,49),(-10,58),(-11,70),(-10.5,86),(-9,106)]
        for (x0,y0),(x1,y1) in zip(P,P[1:]+[(-7,130)]):
            a=math.atan2(x1-x0,y1-y0)*.6;k=1+(y0-41)*.018;R=lambda u,v:(x0+u*math.cos(a)+v*k*math.sin(a),y0-u*math.sin(a)+v*k*math.cos(a))
            print('PT chev',[F(*R(*q)) for q in((-6,0),(0,3.5),(6,0),(6,3),(0,6.5),(-6,3))])
    n='cabin' if not var else 'cab_'+var;render('/home/claude/r3d/out/%s.png'%n)
if __name__=='__main__':run(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else None)
