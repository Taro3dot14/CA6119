# Reconstruction from input.png. The working lengths below are estimated in image
# pixels. The projected deck ellipse suggests a view about 14 degrees above level.
# I assumed a turned round base, a nearly hemispherical crown over a short skirt,
# and continued the same branch, bow and wood details round the hidden sides.
import bpy
import bmesh
import random
import numpy as np
from math import sin, cos, pi, sqrt, atan2, exp, asin
from mathutils import Vector, Euler

rng = random.Random(38171)
U = 1.0/1120.0
tau = 2*pi
V = Vector
scene = bpy.context.scene

def group(name):
    global collection
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)

def rgb(s):
    s=s.strip('#')
    def lin(x):
        c=int(x,16)/255.0
        return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
    return tuple(lin(s[i:i+2]) for i in (0,2,4))+(1.,)

def node(m,typ,**kw):
    n=m.node_tree.nodes.new(typ)
    for key,val in kw.items():
        setattr(n,key,val)
    return n

def put(m,inp,v):
    if isinstance(v,bpy.types.NodeSocket):
        m.node_tree.links.new(v,inp)
    else:
        inp.default_value=v

def math(m,op,x,y=0.):
    n=node(m,'ShaderNodeMath',operation=op)
    put(m,n.inputs[0],x)
    put(m,n.inputs[1],y)
    return n.outputs[0]

def mix(m,x,y,f):
    n=node(m,'ShaderNodeMixRGB')
    put(m,n.inputs[0],f)
    put(m,n.inputs[1],x)
    put(m,n.inputs[2],y)
    return n.outputs[0]

def vec(m,x,y,z):
    n=node(m,'ShaderNodeCombineXYZ')
    for i,v in enumerate([x,y,z]):
        put(m,n.inputs[i],v)
    return n.outputs[0]

def noise(m,p,scale,detail=2.,rough=.55):
    n=node(m,'ShaderNodeTexNoise')
    put(m,n.inputs['Vector'],p)
    n.inputs['Scale'].default_value=scale
    n.inputs['Detail'].default_value=detail
    n.inputs['Roughness'].default_value=rough
    return n.outputs['Fac']

def ramp(m,x,stops):
    n=node(m,'ShaderNodeValToRGB')
    put(m,n.inputs[0],x)
    cr=n.color_ramp
    cr.elements.remove(cr.elements[1])
    for i,(a,c) in enumerate(stops):
        e=cr.elements.new(a) if i else cr.elements[0]
        e.position=a
        e.color=rgb(c)
    return n.outputs[0]

def bump(m,b,x,strength,depth):
    n=node(m,'ShaderNodeBump')
    put(m,n.inputs['Height'],x)
    n.inputs['Strength'].default_value=strength
    n.inputs['Distance'].default_value=depth*U
    put(m,b.inputs['Normal'],n.outputs[0])

def mat(name,c,rough=.55,metal=0.,spec=.32,micro=0.):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    m.diffuse_color=rgb(c)
    b.inputs['Base Color'].default_value=rgb(c)
    b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal
    b.inputs['Specular IOR Level'].default_value=spec
    if micro:
        p=node(m,'ShaderNodeTexCoord').outputs['Object']
        bump(m,b,noise(m,p,1000.,2.),micro,.24)
    return m

def bs(m):
    return m.node_tree.nodes.get('Principled BSDF')

def make(name,verts,faces,material,bevel=0,uv=False):
    me=bpy.data.meshes.new(name)
    me.from_pydata([(a*U,b*U,c*U) for a,b,c in verts],[],faces)
    me.update()
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bevel:
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel*U,segments=5,affect='EDGES',profile=.5)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    me.update()
    if uv:
        uvl=me.uv_layers.new(name="Wrapping")
        for face in me.polygons:
            for li in face.loop_indices:
                x,y,z=me.vertices[me.loops[li].vertex_index].co/U
                uvl.data[li].uv=(x,y) if abs(face.normal.z)>.6 else (x+y,z)
    for f in me.polygons:
        f.use_smooth=(not bevel or f.area<125*U*U)
    ob=bpy.data.objects.new(name,me)
    collection.objects.link(ob)
    me.materials.append(material)
    return ob

def loft(name,rows,material,cycle=False):
    n=len(rows[0])
    L=len(rows)
    faces=[]
    for i in range(L if cycle else L-1):
        a=i*n
        b=((i+1)%L)*n
        faces.extend((a+j,a+(j+1)%n,b+(j+1)%n,b+j) for j in range(n))
    if not cycle:
        faces.append(tuple(reversed(range(n))))
        faces.append(tuple(range((L-1)*n,L*n)))
    return make(name,[p for row in rows for p in row],faces,material)

def box(name,pos,dims,mat,bevel,rot=(0.,0.,0.),uv=False):
    x,y,z=[q*.5 for q in dims]
    verts=[(a,b,c) for c in [-z,z] for b in [-y,y] for a in [-x,x]]
    ob=make(name,verts,[(0,1,3,2),(4,6,7,5),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],mat,bevel,uv)
    ob.location=V(pos)*U
    ob.rotation_euler=rot
    return ob

def oval(name,pos,radii,mat,rot=(0.,0.,0.),n=36,k=22,shape=None):
    if isinstance(radii,(float,int)):
        radii=(radii,)*3
    rx,ry,rz=radii
    R=Euler(rot).to_matrix()
    rows=[]
    for j in range(k+1):
        a=(pi-.002)*(j/k-.5)
        s,c=sin(a),cos(a)
        row=[]
        for i in range(n):
            t=tau*i/n
            p=(c*cos(t),c*sin(t),s)
            if shape:
                p=shape(*p)
            row.append(V(pos)+R@V((rx*p[0],ry*p[1],rz*p[2])))
        rows.append(row)
    return loft(name,rows,mat)

def curve(pts,sub=6):
    ext=[pts[0]]+pts+[pts[-1]]
    out=[]
    for j in range(1,len(ext)-2):
        p,q,r,s=ext[j-1:j+3]
        for i in range(sub):
            t=i/sub
            out.append(tuple(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(-a+3*b-3*c+d))) for a,b,c,d in zip(p,q,r,s)))
    out.append(pts[-1])
    return out

def tube(name,pts,rad,mat,n=10):
    path=[V(q) for q in pts]
    rows=[]
    guide=V((0,0,1))
    for i,p in enumerate(path):
        t=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        if abs(t.dot(guide))>.998:
            guide=V((1,0,0)) if abs(t.x)<.98 else V((0,1,0))
        u=(guide-t.dot(guide)*t).normalized()
        v=t.cross(u)
        guide=u
        rows.append([p+rad*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n)])
    return loft(name,rows,mat)

def polar(r,a,z):
    return (r*sin(a),-r*cos(a),z)

snow=mat('Powder snow','FBF6F6',.8,0,.24,.24)
ivory=mat('White clay','FFF9F7',.62,0,.31,.09)
fluff=mat('Ivory fleece','FFF8F3',.71,0,.26,.2)
wine=mat('Cranberry felt','BB3B43',.72,0,.29,.16)
wine2=mat('Red felt folds','AB333A',.68,0,.25,.13)
eye=mat('Dark cocoa','473129',.4,0,.34)
orange=mat('Tangerine','E77B34',.49,0,.3)
pine=[mat('Evergreen %i'%i,c,.64,0,.25,.058) for i,c in enumerate(['467844','437841','497C47','467A45','4D814B','498348'])]
bark=mat('Trunks','654332',.8)
gold=mat('Brushed gold','F4B650',.28,.63,.46)
starM=mat('Gilded star','F6B854',.34,.51,.42)
thread=mat('Gold braid','F0AF45',.32,.59,.44)
cream=mat('Champagne ribbon','F6D492',.44,.13,.44)
cherry=mat('Cherry ribbon','C5474C',.48,.04,.4)
for m in (cream,cherry,wine,fluff):
    bs(m).inputs['Sheen Weight'].default_value=.16

group('01  Turned walnut pedestal')
wood=mat('Walnut with recessed script','753922',.49,.0,.29)
w=wood
p=node(w,'ShaderNodeTexCoord').outputs['Object']
x,y,z=node(w,'ShaderNodeSeparateXYZ').outputs[:]
sep=x.node
put(w,sep.inputs[0],p)
def mul(x,y): return math(w,'MULTIPLY',x,y)
def add(x,y): return math(w,'ADD',x,y)
grain=vec(w,mul(x,2.),mul(y,2.),mul(z,7.))
swirl=noise(w,grain,2.65,4.1,.54)
warp=add(z,mul(swirl,.016))
grain2=vec(w,mul(x,20.),mul(y,20.),mul(warp,620.))
fine=noise(w,grain2,1.2,3.6,.57)
latewood=noise(w,vec(w,mul(x,7),mul(y,7),mul(warp,186)),1.,4.5,.58)
veins=add(mul(fine,.74),mul(latewood,.26))
color=ramp(w,veins,[(.21,'351812'),(.35,'53251C'),(.45,'703322'),(.55,'85432C'),(.64,'995036'),(.8,'B37250')])
attr=node(w,'ShaderNodeAttribute',attribute_name='Engraved')
put(w,bs(w).inputs['Base Color'],mix(w,color,rgb('2D1008'),mul(attr.outputs['Fac'],.86)))
bump(w,bs(w),fine,.29,.43)

# The dark lettering is sampled only from the front of the supplied picture.
# A locally normalized luminance mask controls both carving depth and stain.
src=bpy.data.images.load(INPUT_PNG,check_existing=True)
W,H=src.size
pix=np.empty(W*H*4,dtype=np.float32)
src.pixels.foreach_get(pix)
red=pix.reshape(H,W,4)[::-1,:,0]
sub=red[np.round(np.arange(1020,1205)*H/1254).astype(int)[:,None],np.round(np.arange(310,910)*W/1254).astype(int)[None,:]].astype(np.float64)
def blur(A,r):
    a=np.pad(A,r,mode='edge')
    b=np.pad(a,((1,0),(1,0))).cumsum(0).cumsum(1)
    d=2*r+1
    return (b[d:,d:]-b[:-d,d:]-b[d:,:-d]+b[:-d,:-d])/(d*d)
baseline=.48*blur(sub,6)+.52*blur(sub,14)
mask=np.clip((.754-sub/(baseline+.0001))/.46,0.,1.)
mask=.77*mask+.23*blur(mask,1)
del red,pix
def engrave(x,y,z):
    if y>-350 or x<-278 or x>241 or z<24 or z>170:
        return 0.
    u=x+627-310
    v=1070-.96825*z-.25*y-1020
    if v<34 or v>=163:
        return 0.
    i,j=int(u),int(v)
    a,b=u-i,v-j
    return float((1-b)*((1-a)*mask[j,i]+a*mask[j,i+1])+b*((1-a)*mask[j+1,i]+a*mask[j+1,i+1]))

angles=[-.544+1.088*i/690 for i in range(690)]+[.544+(tau-1.088)*i/264 for i in range(264)]
profile=[(493,0),(509,.65),(520,2.1),(530,4.3),(539,7.2),(546,10.9),(551,15.3),(555,21)]
for k in range(181):
    z=22+k*(154/180)
    r=561-0.00231*(z-72)**2-0.0000054*(z-72)**3
    profile.append((r,z))
profile.extend(curve([(529.93,176.4),(525,183),(518,190),(511,196),(504,200.2),(498,201.5),(494,201.3),(491,199.6),(489,196),(488.4,191)],3))
profile.extend([(488,178),(486,174),(480,172),(465,172)])
rows=[]
for r,z in profile:
    row=[]
    for a in angles:
        x,y,_=polar(r,a,z)
        d=engrave(x,y,z)
        row.append(polar(r-3.15*d,a,z))
    rows.append(row)
ped=loft('Walnut  |  Merry Christmas',rows,wood)
att=ped.data.attributes.new('Engraved','FLOAT','POINT')
for i,vt in enumerate(ped.data.vertices):
    x,y,z=vt.co/U
    a=atan2(x,-y)
    if 22<=z<=176:
        radius=561-.00231*(z-72)**2-.0000054*(z-72)**3
        att.data[i].value=max(0,min(1,(radius-sqrt(x*x+y*y))/3.15))
    else:
        att.data[i].value=0.
del rows

group('02  Snow bed')
def hummock(x,y):
    r=sqrt(x*x+y*y)
    a=atan2(x,-y)
    f=(r/462)**3
    return (4*sin(.031*x+.018*y+.5)+3.4*sin(.042*y-.007*x)+2.2*cos(.051*x-.041*y)
           +1.2*sin(.095*x+.007*y)*cos(.062*y)+.8*cos(.083*y-.051*x)
           +f*(4.8*cos(8*a-.5)+3.6*sin(17*a)+2*cos(31*a)-1.8))
def bedrow(r,z,amp):
    row=[]
    for i in range(384):
        a=tau*i/384
        R=r+(r/466)**4*(1.8*sin(8*a)+2.5*cos(13*a)+sin(28*a))
        x,y,_=polar(R,a,0)
        row.append((x,y,z+amp*hummock(x,y)))
    return row
rows=[bedrow(459,172,0),bedrow(464,174,0),bedrow(466,179,0),bedrow(466,216,.42),bedrow(466,249,.88),bedrow(465,258,.96),bedrow(463,263,.99),bedrow(459,266,1),bedrow(453,267,1)]
for j in range(1,103):
    rows.append(bedrow(453-j*4.4,267.5,1))
loft('Soft rolling snow',rows,snow)

group('03  Winter rabbit')
def body_shape(x,y,z):
    fac=(1-.105*z+.044*z*z)*(1+.009*sin(6*x+4*y+7*z)+.005*sin(15*x-12*y+3*z))
    return x*fac,y*fac,z*(1.0-.045*z*z)
def head_shape(x,y,z):
    fac=1-.14*z+.026*z*z+.005*sin(8*x+4*y+7*z)
    return x*fac,y*fac,z
oval('Rabbit  |  lower snowball',(0,2,352),(101,88,94),ivory,n=92,k=56,shape=body_shape)
oval('Rabbit  |  face',(0,-1,454),(83,74,70),ivory,n=92,k=58,shape=head_shape)
for side in [-1,1]:
    oval('Long upright ear',(48*side,8,540),(23.2,22.5,57),ivory,(.04,side*.18,-.08*side),n=54,k=38,shape=lambda x,y,z:(x*(1+.10*z),y,z))
    oval('Chocolate bead',(33.5*side-3,-68.1,454-1.1*side),9.25,eye,n=40,k=25)
oval('Orange nose',(-2,-77.4,443),(9.1,10.8,9.35),orange,n=44,k=28)

# Broad flattened scarf with a small rolled hem.
def signedpower(x,p):
    return (1 if x>0 else -1)*abs(x)**p
rows=[]
for i in range(140):
    a=tau*i/140
    row=[]
    for j in range(28):
        b=tau*j/28
        h=signedpower(sin(b),.27)
        rr=76+9.4*signedpower(cos(b),.30)-3.5*h
        row.append((rr*sin(a),-rr*.92*cos(a),409+14.7*h-4*cos(a)+3.4*sin(2*a+.64)+1.2*sin(3*a)))
    rows.append(row)
loft('Scarf  |  soft wrapped collar',rows,wine,True)
box('Scarf  |  folded end',(41,-82,387),(20,11,55),wine2,3.8,(.21,-.115,.23))
box('Scarf  |  front end',(29,-89,399),(20,11,61),wine,3.6,(.13,.055,.2))
box('Scarf  |  tuck',(45,-74,409),(30,13,20),wine,3,(.12,-.56,.3))

# Red cap curving over to the left.
rows=[]
for i in range(86):
    t=tau*i/86
    row=[]
    for j in range(24):
        a=tau*j/24
        r=41.8+6.3*cos(a)
        row.append((-1+r*cos(t),-25+.90*r*sin(t),517+7.3*sin(a)+6*sin(t)+2*cos(t)))
    rows.append(row)
loft('Cap  |  plush trim',rows,fluff,True)
rows=[]
for x,y,z,r,d,angle in curve([(0,-25,513,38,33,0),(0,-25,522,39,34,.02),(-2,-25,533,33,30,.29),(-10,-26,544,24,22,.6),(-22,-28,551,16,16,1.28),(-35,-30,551,13,13,1.9),(-49,-33,543,10,10,2.26),(-61,-38,530,6.5,7,2.52),(-71,-40,518,4,4,2.67)],6):
    row=[]
    for i in range(56):
        a=tau*i/56
        row.append((x+r*cos(a)*cos(angle),y+d*sin(a),z+r*cos(a)*sin(angle)+.14*d*sin(a)))
    rows.append(row)
loft('Cap  |  drooping crown',rows,wine)
oval('Cap  |  snow pompom',(-73.5,-42,517),13.5,fluff,n=44,k=28)
for i,(x,y,r) in enumerate([(-89,-144,21.5),(-39,-96,27.5),(16,-136,22.2)]):
    oval('Snowball %i'%(i+1),(x,y,266+r*.82),r,ivory,n=42,k=28,shape=lambda a,b,c:(a*(1+.013*b),b,c*(1+.014*a)))

# Bell-shaped courses have rounded scallops, with the grooves running up into the next tier.
def course(label,origin,s,R,Z,H,count,ph,material):
    X,Y,B=origin
    ns=count*24
    patterns=[(rng.uniform(.95,1.05),rng.uniform(-.041,.041),rng.uniform(-.027,.027)) for i in range(count)]
    rows=[]
    profile=[]
    for j in range(21):
        t=j/20.
        profile.append((.225+.744*t**1.06,H*(1-t)+.057*R*t,t,0.))
    for j in range(1,12):
        b=j*pi/11
        profile.append((.969+.046*(sin(b)*.82+(cos(b)-1)*.57),R*(.057+.046*(-.57*sin(b)+.82*(cos(b)-1))),1.,b/pi))
    profile.extend([(.84,.009*R,.9,1.),(.68,.064*R,.61,1.),(.5,.132*R,.37,1.),(.23,.20*R,.07,1.)])
    for rf,h,t,under in profile:
        row=[]
        for j in range(ns):
            a=tau*j/ns+ph
            idx=((j+12)//24)%count
            amp,dr,dz=patterns[idx]
            u=abs(((j+12)%24-12)/12)
            # round distal edge with a much sharper split at the central vein between tips
            cut=.37*(1-sqrt(max(0.,1-u**2)))+.63*u**5
            crease=(1-cos(pi*u))*.5
            var=cos(pi*u*.5)**2
            r=R*(rf + t*t*(dr*var+.014*sin(5*a+.72)) - .035*crease*t**2 - .151*cut*t**3*amp)
            z=Z+h+R*((dz*var+.012*cos(4*a))*t*t+.277*cut*t**3*amp-.012*crease*t**2)
            a+=.026*t*sin(3*a+ph)+.016*t*t*sin(7*a)
            row.append((X+s*r*sin(a),Y-s*r*cos(a),B+s*z))
        rows.append(row)
    loft(label,rows,material)

def star(origin,s,z0,angle):
    x,y,z=origin
    # Rounded five point contour, with a pillowed front and back.
    base=[]
    for i in range(10):
        a=tau*i/10
        r=31 if i%2==0 else 16.4
        base.append(V((sin(a)*r,cos(a)*r)))
    outline=[]
    for i,q in enumerate(base):
        u=.115 if i%2==0 else .206
        prev=q.lerp(base[(i-1)%10],u)
        after=q.lerp(base[(i+1)%10],u)
        for j in range(7):
            t=j/7
            outline.append((1-t)**2*prev+2*t*(1-t)*q+t*t*after)
        for t in [0.,.2,.4,.6,.8]:
            nxt=base[(i+1)%10]
            outline.append(after.lerp(nxt.lerp(q,.206 if i%2==0 else .115),t))
    rows=[]
    for j in range(37):
        a=(j/36-.5)*(pi-.008)
        row=[]
        for point in outline:
            l=point.length
            # vales and points approach a round curve near the center
            r=cos(a)*(20+(l-20)*cos(a)**2)
            X,Z=point*(r/l)
            Y=10.2*sin(a)*(1-.24*cos(a)**5)
            row.append((x+s*(X*cos(angle)-Y*sin(angle)),y+s*(X*sin(angle)+Y*cos(angle)),z+s*(z0+Z)))
        rows.append(row)
    loft('Five-pointed star',rows,starM)

def fir(label,X,Y,B,s,turn,bauble,starangle):
    group(label)
    origin=(X,Y,B)
    rows=[]
    for r,z in [(27,-5),(28,4),(24,104)]:
        rows.append([(X+s*r*sin(tau*i/44),Y-s*r*cos(tau*i/44),B+s*z) for i in range(44)])
    loft('Little trunk',rows,bark)
    # Lowest point, bounding radius and height of each flared layer.
    tiers=[(175,51,174,18),(138,135,145,19),(116,199,129,20),(85,259,105,19),(66,308,89,20)]
    for i,(r,h,height,n) in enumerate(tiers):
        course('Boughs  %02d'%(i+1),origin,s,r,h,height,n,turn+.11*i+.025*sin(i*5),pine[i])
    rows=[]
    for r,z in curve([(4,382),(24,383),(31,385),(33.4,390),(32,398),(23,420),(15,441),(7,467),(4,476),(.2,480)],4):
        rows.append([(X+s*r*sin(tau*i/64),Y-s*r*cos(tau*i/64),B+s*z) for i in range(64)])
    loft('Spire',rows,pine[-1])
    star(origin,s,479,starangle)
    guide=[(-2.45,142,121),(-1.67,153,125),(-.86,151,128),(0,147,133),(.75,146,146),(1.55,141,163),(2.6,128,183),(3.4,122,196),(4.65,111,209),(5.33,110,215),(6.28,104,227),(7.12,98,241),(7.85,89,260),(8.84,79,279),(9.42,73,288),(10.99,64,307),(11.71,62,317),(12.57,56,329),(13.56,49,343),(14.14,42,357),(14.9,31,373),(15.64,30,384)]
    path=[]
    for a,r,h in curve(guide,18):
        a+=.055*turn
        path.append((X+s*r*sin(a),Y-s*r*cos(a),B+s*h))
    tube('Winding gold cord',path,2.26*s,thread,12)
    # Freely scattered small gold balls, following each tier's slope.
    for i,(r,h,height,n) in enumerate(tiers):
        K=[16,16,15,12,10][i]
        for j in range(K):
            a=tau*(j+.22+rng.uniform(-.23,.23))/K+turn*.37+.22*i
            t=rng.uniform(.725,.97)
            if i==0: t=rng.uniform(.79,.964)
            m=round((a-turn-.11*i-.025*sin(i*5))*n/tau)
            a=turn+.11*i+.025*sin(i*5)+tau*(m+rng.uniform(-.28,.28))/n
            a+=.026*t*sin(3*a+turn+.11*i)+.016*t*t*sin(7*a)
            size=bauble*rng.uniform(.73,1.23)
            radius=s*r*(.225+.744*t**1.06+.014*sin(5*a+.72)*t*t)+size*.69
            Z=B+s*(h+height*(1-t)+.057*r*t)+size*.39
            oval('Gilded berry',(X+radius*sin(a),Y-radius*cos(a),Z),size,gold,n=20,k=12)
    for j in range(13):
        a=(j*2.4+turn)
        h=390+j*6.18
        size=rng.uniform(.83,1.22)*bauble
        rr=s*(33.8-(h-390)*.366)+.72*size
        oval('Gilded berry',(X+rr*sin(a),Y-rr*cos(a),B+s*h),size,gold,n=22,k=14)

fir('04  Tall fir',-227,143,267,1.,.055,4.42,.13)
fir('05  Small fir',228,143,269,.866,.31,6.18,-.39)

def paper(which):
    cols=[('B94443','81262B'),('43653C','C6B974'),('B84144','853033')][which]
    m=mat(['Harlequin paper','Green and gold paper','Striped paper'][which],cols[0],.62,.0,.24,.095)
    uv=node(m,'ShaderNodeTexCoord').outputs['UV']
    q=node(m,'ShaderNodeSeparateXYZ')
    put(m,q.inputs[0],uv)
    x,y=q.outputs[0],q.outputs[1]
    def M(a,b):return math(m,'MULTIPLY',a,b)
    def A(a,b):return math(m,'ADD',a,b)
    def S(a):return math(m,'SINE',a)
    if which==0:
        x=M(x,pi/11.65)
        y=M(y,pi/20.5)
        s1=math(m,'GREATER_THAN',S(A(x,y)),0.)
        s2=math(m,'GREATER_THAN',S(A(x,M(y,-1))),0.)
        c1=mix(m,rgb('84272B'),rgb('BA4946'),s1)
        c2=mix(m,rgb('B54441'),rgb('D65B59'),s1)
        c=mix(m,c1,c2,s2)
        line=math(m,'LESS_THAN',math(m,'ABSOLUTE',S(A(x,y))),.055)
        c=mix(m,c,rgb('802B2D'),M(line,.31))
    elif which==1:
        u=M(x,tau/17)
        v=M(y,tau/15)
        fac=math(m,'GREATER_THAN',M(S(u),S(v)),.73)
        c=mix(m,rgb(cols[0]),rgb(cols[1]),fac)
    else:
        fac=math(m,'GREATER_THAN',S(A(M(x,tau/16.25),M(y,tau/13.8))),.16)
        c=mix(m,rgb(cols[0]),rgb(cols[1]),fac)
    put(m,bs(m).inputs['Base Color'],c)
    return m

def ribbon(label,path,width,thick,material,axis,notch=0):
    pts=[V(q) for q in curve(path,7)]
    rows=[]
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        w=V(axis)
        w=(w-t.dot(w)*t).normalized()
        n=t.cross(w)
        row=[]
        for j in range(24):
            a=tau*j/24
            f=signedpower(cos(a),.46)
            g=signedpower(sin(a),.58)
            row.append(p+w*(.5*width*f)+n*(.5*thick*g+width*.048*(1-f*f))-t*(notch*(i/(len(pts)-1))**13*(1-abs(f))))
        rows.append(row)
    loft(label,rows,material)

def present(label,x,y,z,s,rot,style,bowturn):
    group(label)
    material=paper(style)
    satin=cherry if style==1 else cream
    box('Wrapped gift',(x,y,z+30*s),(97*s,97*s,60*s),material,3*s,(0,0,rot),True)
    box('Snug lid',(x,y,z+69*s),(103*s,103*s,29*s),material,3.7*s,(0,0,rot),True)
    top=z+83.5*s
    def P(q,a):
        u,v,h=q
        return (x+s*(u*cos(a)-v*sin(a)),y+s*(v*cos(a)+u*sin(a)),top+s*h)
    for i in range(4):
        a=rot+i*pi/2
        front=sin(a)<0
        path=[(0,0,2.5),(30,0,2.5),(46,0,2.4),(51,0,1)]
        if front:
            path.extend([(54,0,-3),(56,1,-11),(60,3,-23),(66,5,-32)])
        else:
            path.extend([(54,0,-3),(54,0,-14),(54,0,-25)])
        ribbon('Ribbon tail',[P(q,a) for q in path],16*s,3*s,satin,(-sin(a),cos(a),0),5*s if front else 1*s)
    a=bowturn
    for d in (-1,1):
        path=[(4*d,1,8),(19*d,1,9),(34*d,2,11),(44*d,2,17),(46*d,2,26),(41*d,1,34),(32*d,0,36),(22*d,-1,32),(13*d,-1,24),(5*d,0,11)]
        ribbon('Bow loop',[P(q,a) for q in path],16*s,5.7*s,satin,(-sin(a),cos(a),0))
    # Raised middle fold seen above the two large loops.
    path=[(0,-7,9),(0,-4,27),(0,2,41),(0,10,43),(0,18,34),(0,21,21),(0,15,10),(0,6,8)]
    ribbon('Bow fold',[P(q,a) for q in path],18*s,5.2*s,satin,(cos(a),sin(a),0))
    box('Ribbon knot',P((0,-6,16),a),(20*s,19*s,27*s),satin,4.6*s,(.03,0,a))

present('06  Large gift',-243,-111,260,1.,.772,0,.0)
present('07  Green gift',228,-101,261,.854,.702,1,-.14)
present('08  Little gift',148,-214,260,.742,.567,2,-.28)

group('09  Glass')
# Thin polished shell. Use clear, undeviated transmission to keep the little
# figures readable through both walls, with a grazing reflection on the glass.
glass=bpy.data.materials.new('Clear blown glass')
glass.use_nodes=True
glass.diffuse_color=(.93,.96,1.,.085)
if hasattr(glass,'surface_render_method'):
    glass.surface_render_method='DITHERED'
glass.node_tree.nodes.clear()
out=node(glass,'ShaderNodeOutputMaterial')
geo=node(glass,'ShaderNodeNewGeometry')
dot=node(glass,'ShaderNodeVectorMath',operation='DOT_PRODUCT')
put(glass,dot.inputs[0],geo.outputs['Normal'])
put(glass,dot.inputs[1],geo.outputs['Incoming'])
facing=math(glass,'ABSOLUTE',dot.outputs['Value'])
falloff=math(glass,'SUBTRACT',1.,facing)
edge=math(glass,'POWER',falloff,3.9)
outer=math(glass,'SUBTRACT',1.,geo.outputs['Backfacing'])
visible=math(glass,'SUBTRACT',1.,node(glass,'ShaderNodeLightPath').outputs['Is Shadow Ray'])
active=math(glass,'MULTIPLY',visible,outer)
factor=math(glass,'MULTIPLY',active,math(glass,'ADD',.016,math(glass,'MULTIPLY',.51,edge)))
tran=node(glass,'ShaderNodeBsdfTransparent')
tint=math(glass,'MULTIPLY',active,math(glass,'POWER',falloff,5.))
put(glass,tran.inputs[0],mix(glass,(1.,1.,1.,1.),(.34,.325,.32,1.),tint))
ref=node(glass,'ShaderNodeBsdfAnisotropic')
ref.inputs['Color'].default_value=(.96,.96,.96,1.)
ref.inputs['Roughness'].default_value=.067
mx=node(glass,'ShaderNodeMixShader')
put(glass,mx.inputs[0],factor)
put(glass,mx.inputs[1],tran.outputs[0])
put(glass,mx.inputs[2],ref.outputs[0])
put(glass,out.inputs['Surface'],mx.outputs[0])

side=[(478,172),(480,173),(481.5,176),(482.1,182),(483,197),(485,225),(487.5,255),(490.6,291),(494,330),(497.2,366),(499.2,402),(500,440)]
side=curve(side,4)
profile=side+[(500*cos(i*pi/192),440+500*sin(i*pi/192)) for i in range(1,96)]
profile.extend([(1.,939.999),(.5,939.999),(.5,934.6),(1.,934.6)])
profile.extend([(494.6*cos(i*pi/192),440+494.6*sin(i*pi/192)) for i in range(95,0,-1)])
profile.extend([(r-5.4,z) for r,z in reversed(side)])
rows=[[polar(r,tau*j/320,z) for j in range(320)] for r,z in profile]
# Close the bottom lip and fill the two very small pole caps separately.
rows=rows[len(side)+97:]+rows[:len(side)+97]
loft('Clear dome  |  double wall',rows,glass)
