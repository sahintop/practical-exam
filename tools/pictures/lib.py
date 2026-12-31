import bpy,bmesh,math
from mathutils import Vector,Matrix
U=.1
def hexc(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
_m={}
def mat(h,rough=.5,emit=0,spec=.35,coat=0):
    k=(h,rough,emit,coat)
    if k in _m:return _m[k]
    m=bpy.data.materials.new(str(k));m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=hexc(h);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.15
    if emit:b.inputs['Emission Color'].default_value=hexc(h);b.inputs['Emission Strength'].default_value=emit
    _m[k]=m;return m
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);_m.clear()
def link(o,parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent:o.parent=parent
    return o
def obj(name,bm,m,parent=None,bevel=0,seg=3,smooth=True):
    me=bpy.data.meshes.new(name);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    if smooth:
        for p in me.polygons:p.use_smooth=True
    o=bpy.data.objects.new(name,me);o.data.materials.append(m);link(o,parent)
    if bevel:
        b=o.modifiers.new('b','BEVEL');b.width=bevel;b.segments=seg;b.limit_method='ANGLE';b.angle_limit=math.radians(35);b.harden_normals=True
    return o
def empty(loc=(0,0,0),rz=0,parent=None):
    e=bpy.data.objects.new('e',None);link(e,parent);e.location=loc;e.rotation_euler=(0,0,rz);return e
def prism(pts,z0,z1,m,parent=None,bevel=0,axis='z',seg=3,taper=None):
    """polygon pts (a,b) extruded; axis z: (a,b,z); axis y: (a,z,b)->profile in xz ; axis x: profile (y,z)"""
    bm=bmesh.new()
    def V(a,b,t):
        return {'z':(a,b,t),'y':(a,t,b),'x':(t,a,b)}[axis]
    lo=[bm.verts.new(V(a,b,z0)) for a,b in pts];hi=[bm.verts.new(V(a,b,z1)) for a,b in pts]
    bm.faces.new(lo);bm.faces.new(hi[::-1]);n=len(pts)
    for i in range(n):bm.faces.new((lo[i],lo[(i+1)%n],hi[(i+1)%n],hi[i]))
    if taper:
        zmax=max(b for a,b in pts);zmin=min(b for a,b in pts)
        for v in bm.verts:
            f=(v.co.z-zmin)/(zmax-zmin);v.co.x*=1-taper*f
    return obj('p',bm,m,parent,bevel,seg)
def rrect(x0,y0,x1,y1,r,n=8):
    if not isinstance(r,(list,tuple)):r=[r]*4
    P=[]
    for (cx,cy,a0),rr in zip(((x1,y1,0),(x0,y1,90),(x0,y0,180),(x1,y0,270)),r): # NE NW SW SE in y-up
        sx=-1 if cx==x1 else 1;sy=-1 if cy==y1 else 1
        if rr<=0:P.append((cx,cy));continue
        for i in range(n+1):
            t=math.radians(a0+90*i/n);P.append((cx+sx*rr+rr*math.cos(t),cy+sy*rr+rr*math.sin(t)))
    return P
def circ(r,n=48,cx=0,cy=0):return[(cx+r*math.cos(2*math.pi*i/n),cy+r*math.sin(2*math.pi*i/n)) for i in range(n)]
def sphere(loc,r,m,parent=None,sc=(1,1,1)):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=4,radius=r)
    o=obj('s',bm,m,parent);o.location=loc;o.scale=sc;return o
def cyl(loc,r,h,m,parent=None,rot=(0,0,0),bevel=.05):
    o=prism(circ(r,40),-h/2,h/2,m,parent,bevel);o.location=loc;o.rotation_euler=rot;return o
def text(s,size,m,parent,loc,rot=(math.pi/2,0,0),depth=.03):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=depth
    c.font=bpy.data.fonts.load('/home/claude/r3d/pj.ttf',check_existing=True)
    o=bpy.data.objects.new('t',c);c.materials.append(m);link(o,parent);o.location=loc;o.rotation_euler=rot;return o
def setup(w,h,ortho,az,el,center=(0,0,0),samples=48,sunaz=-60,world=.75,sun=3.0):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=samples;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.04;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=3;s.cycles.device='CPU'
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.film_transparent=True
    s.view_settings.view_transform='Khronos PBR Neutral';s.view_settings.look='None'
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
    W=bpy.data.worlds.new('w');s.world=W;W.use_nodes=True;bg=W.node_tree.nodes.get('Background') or W.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[0].default_value=hexc('#eaf2ff');bg.inputs[1].default_value=world
    L=bpy.data.lights.new('sun','SUN');L.energy=sun;L.angle=math.radians(14);L.color=(1,.955,.89);o=bpy.data.objects.new('sun',L);link(o)
    o.rotation_euler=(math.radians(42),0,math.radians(sunaz))
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=ortho;co=bpy.data.objects.new('c',c);link(co);s.camera=co
    a=math.radians(az);e=math.radians(el);d=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
    co.location=Vector(center)+d*120;c.clip_end=400;co.rotation_euler=(math.pi/2-e,0,a)
def render(path):
    bpy.context.scene.render.filepath=path;bpy.ops.render.render(write_still=True)
