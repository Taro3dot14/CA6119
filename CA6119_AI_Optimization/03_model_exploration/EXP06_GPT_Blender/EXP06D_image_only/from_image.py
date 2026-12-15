"""Single photograph study. All construction lengths are in image pixels.
Run with Blender --background --factory-startup --python-exit-code 1 -P from_image.py
"""
from pathlib import Path
from time import perf_counter
from math import pi, radians, sqrt, asin
from hashlib import sha256
from datetime import datetime, timezone
import json
import sys
import bpy
import bmesh
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'input' / 'input.png'
RAW = ROOT / 'raw_export'
VIEWS = ROOT / 'screenshots'
NOTES = ROOT / 'notes'
for folder in (RAW, VIEWS, NOTES):
    folder.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
started = perf_counter()
im = bpy.data.images.load(str(SOURCE))
w, h = im.size
assert w == h, 'The landmark windows assume the square reference framing'
data = np.empty(4*w*h, dtype='f')
im.pixels.foreach_get(data)
rgb = data.reshape(h, w, 4)[::-1, :, :3]*255
red, green, blue = rgb.transpose(2, 0, 1)
Y, X = np.ogrid[:h, :w]
brown = (red-green > 14) & (green-blue > 2) & (Y > h*.72)
fir = (green-red > 6) & (green-blue > 8)
yellow = (red-green > 12) & (green-blue > 19)
crimson = (red > green*1.6) & (red > 90)


def extent(mask, region):
    x0, y0, x1, y1 = (round(f*w) for f in region)
    rows, cols = np.where(mask[y0:y1, x0:x1])
    if not rows.size:
        raise ValueError(f'No matching pixels in {region}')
    return [int(v) for v in (cols.min()+x0, rows.min()+y0, cols.max()+x0, rows.max()+y0)]


left, _, right, bottom = extent(brown, (0, .73, 1, 1))
cx = (left+right)/2
base_r = (right-left)/2
# Estimate the tilt from the visible lower half-ellipse of a circular foot.
cols = np.arange(left+4, right-3)
lower = h-1-np.argmax(brown[::-1, cols], axis=0)
depth = np.sqrt(base_r**2-(cols-cx)**2)
band = (depth > .55*base_r) & (depth < .92*base_r)
slope = float(np.median((bottom-lower[band])/(base_r-depth[band])))
vertical = sqrt(1-slope**2)
ground_row = bottom-slope*base_r
# Fit a circle to the first dark horizontal edge against the pale backdrop.
xs = np.arange(int(.15*w), int(.85*w))
threshold = np.median(green[:h//12])-20
ys = np.argmax(green[:, xs] < threshold, axis=0)
design = np.column_stack([2*xs, 2*ys, np.ones_like(xs)])
gx, gy, k = np.linalg.lstsq(design, xs**2+ys**2, rcond=None)[0]
glass_r = float(sqrt(k+gx**2+gy**2))
crown = int(np.min(ys))
rim_col = int(cx)
wood_top = int(.72*h)+int(np.argmax(brown[int(.72*h):, rim_col]))
# Trace front snow lip as the strongest intensity decline above the wood.
profile = green[:, int(.385*w):int(.53*w)].mean(axis=1)
dy = profile[:-5]-profile[5:]
lower_search = int(.705*h)
snow_edge = lower_search + int(dy[lower_search:wood_top-int(.04*h)].argmax())+2
rim_r = cx - extent(green < threshold, (0, .63, .19, .66))[0]
snow_r = rim_r*.968
seat_z = (ground_row-wood_top+slope*rim_r)/vertical
snow_row = snow_edge-snow_r*slope
snow_z = (ground_row-snow_row)/vertical
equator_z = (ground_row-crown-glass_r)/vertical
# Image-space boxes around distinct features picked from the front view.
stars = [extent(yellow, window) for window in [(.28,.21,.35,.268),(.65,.25,.72,.312)]]
eyes = [extent(red < 123, region) for region in [(.453,.5,.486,.529),(.51,.5,.54,.529)]]
nose = extent((red-green>40) & (green>75), (.486,.51,.513,.536))
ears = [extent(red > 211, region) for region in [(.437,.37,.483,.42),(.52,.37,.561,.42)]]
hat = extent(crimson, (.438,.415,.542,.47))
gift_bounds = [extent(crimson, (.23,.598,.38,.69)),
               extent(fir, (.634,.606,.747,.688)),
               extent(crimson, (.565,.648,.66,.725))]
landmarks = dict(image_side=w, base_x=[left,right], bottom=bottom, wood_front=wood_top,
                 snow_front=snow_edge, dome_top=crown, circle_xy=[gx,gy], radius=glass_r,
                 rim_radius=rim_r, tilt_deg=np.degrees(asin(slope)), star_boxes=stars,
                 eye_boxes=eyes, nose=nose, ears=ears, hat=hat, gifts=gift_bounds)
print(landmarks, flush=True)
print('fitted elevations',seat_z,snow_z,equator_z, flush=True)

def center(box):
    return (box[0]+box[2])/2, (box[1]+box[3])/2


def sample(x, y, gain=1):
    srgb = rgb[int(y)-2:int(y)+3, int(x)-2:int(x)+3].mean(axis=(0,1))/255
    return np.clip(((srgb+.055)/1.055)**2.4 * gain, 0, 1)


def paint(key, color, metal=0, rough=.5):
    m = bpy.data.materials.new(key)
    m.diffuse_color = (*color,1)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = m.diffuse_color
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    return m


def patterned(key, first, second, kind):
    m = paint(key, first)
    nt = m.node_tree
    add, connect = nt.nodes.new, nt.links.new
    texture = add('ShaderNodeTex'+kind)
    texture.inputs['Scale'].default_value = {'Checker':8,'Wave':2,'Voronoi':8}[kind]
    coord = add('ShaderNodeTexCoord')
    rot = add('ShaderNodeVectorRotate')
    rot.inputs['Axis'].default_value = (1, 1, 0)
    rot.inputs['Angle'].default_value = .81
    connect(coord.outputs['Generated'],rot.inputs[0])
    connect(rot.outputs[0],texture.inputs[0])
    ramp = add('ShaderNodeValToRGB')
    for elem, value, c in zip(ramp.color_ramp.elements,
                              (.16,.19) if kind=='Voronoi' else (.47,.51), (first,second)):
        elem.position, elem.color = value, (*c,1)
    connect(texture.outputs['Distance' if kind=='Voronoi' else 'Fac'], ramp.inputs[0])
    connect(ramp.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    for i,node in enumerate([ramp,texture,rot,coord]):
        node.location = (-340-i*280,220)
    return m


pine = paint('Spruce',sample(408,540,.85))
snow = paint('Snow',sample(528,880,1.18))
ivory = paint('Porcelain',sample(620,623,1.12))
ruby = paint('Red',sample(605,555,.97))
ink = paint('Eyes',sample(*center(eyes[0]),.7),rough=.28)
carrot = paint('Nose',sample(*center(nose)))
gold = paint('Gold',sample(*center(stars[0]),1.24),.66,.26)
silk = paint('Silk',sample(383,737),.14,.37)
bark = paint('Bark',sample(cx,1040,.65))
wood = paint('Front_projection',sample(cx,1040))
nt = wood.node_tree
tex = nt.nodes.new('ShaderNodeTexImage')
tex.image = im
tex.location = (-420,320)
nt.links.new(tex.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
paper = [patterned('Argyle',sample(328,815,.76),sample(328,815,1.68),'Checker'),
         patterned('Dots',sample(380,736),sample(860,820,.96),'Voronoi'),
         patterned('Stripes',sample(756,864,.6),sample(756,864,1.44),'Wave')]

# A single visible shell. The hidden wall profile cannot be recovered from this view.
glass = paint('Clear_shell',(.79,.84,.94),rough=.05)
glass.diffuse_color = (.86,.91,1,.09)
glass.surface_render_method = 'BLENDED'
nt = glass.node_tree
add = nt.nodes.new
facing = add('ShaderNodeLayerWeight')
facing.location = (-830,520)
curve = add('ShaderNodeValToRGB')
curve.location = (-600,520)
nt.links.new(facing.outputs['Facing'],curve.inputs[0])
curve.color_ramp.elements[0].color = (.009,.009,.009,1)
curve.color_ramp.elements[1].color = (.92,.92,.92,1)
for pos, v in ((.55,.018),(.77,.12),(.89,.46)):
    curve.color_ramp.elements.new(pos).color = (v,v,v,1)
clear = add('ShaderNodeBsdfTransparent')
clear.inputs[0].default_value = (.99,.995,1,1)
clear.location = (-510,220)
reflection = add('ShaderNodeBsdfAnisotropic')
reflection.location = (-510,0)
reflection.inputs['Roughness'].default_value = .065
mix = add('ShaderNodeMixShader')
mix.location = (-200,500)
for index, node in enumerate([curve,clear,reflection]):
    nt.links.new(node.outputs[0],mix.inputs[index])
nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs[0])


class Part:
    """Batch parametric patches into one editable mesh per visible item."""
    def __init__(self, name):
        self.name = name
        self.points, self.faces, self.slots, self.colors = [], [], [], []

    def grid(self, xyz, color, close=True):
        xyz = np.asarray(xyz)
        rows, cols, _ = xyz.shape
        offset = len(self.points)
        self.points.extend(xyz.reshape(-1,3).tolist())
        if color not in self.colors:
            self.colors.append(color)
        idx = np.arange(rows*cols).reshape(rows,cols)+offset
        if close:
            idx = np.column_stack((idx,idx[:,0]))
        quads = np.stack((idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]),axis=-1).reshape(-1,4)
        self.faces.extend(quads.tolist())
        self.slots.extend([self.colors.index(color)]*len(quads))

    def revolve(self, outline, color, at=(0,0,0), n=96, sculpt=None):
        r,z = np.array(outline,dtype=float).T[:,:,None]
        a = np.arange(n)*2*pi/n
        if sculpt:
            r,z = sculpt(r,z,a)
        self.grid(np.stack(np.broadcast_arrays(r*np.cos(a),r*np.sin(a),z),axis=-1)+at,color)

    def sphere(self, at, size, color, lean=0, n=32):
        t = np.linspace(-pi/2,pi/2,n//2+1)[:,None]
        a = np.arange(n)*2*pi/n
        x = size[0]*np.cos(t)*np.cos(a)
        y = size[1]*np.cos(t)*np.sin(a)
        z = size[2]*np.sin(t)
        c,s = np.cos(lean),np.sin(lean)
        self.grid(np.stack([x*c+z*s,y,z*c-x*s],axis=-1)+at,color)

    def sweep(self, points, width, height, axis, color, n=12):
        p = np.asarray(points)
        tangent = np.gradient(p,axis=0)
        tangent /= np.linalg.norm(tangent,axis=1)[:,None]
        normal = np.cross(tangent,axis)
        normal /= np.linalg.norm(normal,axis=1)[:,None]
        across = np.cross(normal,tangent)
        t = 2*pi*np.arange(n)/n
        a = np.asarray(width).reshape(-1,1,1)*np.cos(t)[None,:,None]
        b = np.asarray(height).reshape(-1,1,1)*np.sin(t)[None,:,None]
        path = p[:,None,:]+across[:,None,:]*a+normal[:,None,:]*b
        if not np.allclose(p[0],p[-1]):
            path = np.concatenate([np.full_like(path[:1],p[0]),path,np.full_like(path[:1],p[-1])])
        self.grid(path,color)

    def finish(self, offset=(0,0,0), yaw=0):
        mesh = bpy.data.meshes.new(self.name)
        verts = np.asarray(self.points)
        c,s = np.cos(yaw),np.sin(yaw)
        verts = verts @ np.array([[c,s,0],[-s,c,0],[0,0,1]])+offset
        assert np.isfinite(verts).all()
        mesh.from_pydata((verts/w).tolist(),[],self.faces)
        for color in self.colors:
            mesh.materials.append(color)
        mesh.polygons.foreach_set('material_index',np.array(self.slots,dtype=np.int32))
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
        for face in bm.faces:
            face.smooth = True
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(self.name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        return obj


def build_shell():
    shell = Part('Dome')
    z = np.linspace(seat_z,equator_z,28)
    r = rim_r+(glass_r-rim_r)*np.sin(np.linspace(0,pi/2,28))**2
    a = np.linspace(0,pi/2,88)[1:]
    outline = list(zip(r,z))+list(zip(glass_r*np.cos(a),equator_z+glass_r*np.sin(a)))
    shell.revolve(outline,glass,n=240)
    return shell.finish()


def build_base():
    base = Part('Pedestal')
    outline = [(0,0),(.946,0),(.974,.018),(.992,.068),(1,.18),(1,.36),
               (.992,.53),(.976,.69),(.949,.85),(.917,.955),(.888,1),(0,1)]
    base.revolve([(base_r*r,z*seat_z) for r,z in outline],wood,n=320)
    obj = base.finish()
    # Project the central front lettering once. Repeat only a plain side strip on the rear.
    mesh = obj.data
    uv = mesh.uv_layers.new(name='Source')
    for face in mesh.polygons:
        side = 1 if face.center.x>0 else -1
        for i in face.loop_indices:
            x,y,z = mesh.vertices[mesh.loops[i].vertex_index].co*w
            angle = abs(np.arctan2(x,-y))
            u = np.sin(angle) if angle<1 else .7+.142*np.cos((angle-1)*5)
            tx = cx+side*base_r*u
            hi = wood_top-slope*rim_r*.87*(1-np.sqrt(max(0,1-(u/.89)**2)))+6
            lo = bottom-slope*base_r*(1-np.sqrt(max(0,1-u*u)))-6
            ty = lo+(hi-lo)*z/seat_z
            uv.data[i].uv = (tx/w,1-ty/h)
    return obj


def build_snow():
    part = Part('Snowfield')
    outline = [(0,seat_z),(snow_r,seat_z),(snow_r,snow_z-18),(snow_r-4,snow_z-6)]
    outline.extend((r,snow_z) for r in np.linspace(snow_r-12,0,62))
    def drifts(r,z,a):
        x,y = r*np.cos(a),r*np.sin(a)
        relief = 5*np.sin(x/26)*np.cos(y/24)+4*np.sin((x-y)/45)+2*np.sin(13*a)*r/snow_r
        return r,z+np.where(z>seat_z,relief,0)
    part.revolve(outline,snow,n=200,sculpt=drifts)
    for px,py,r in [(538,820,21),(588,801,27),(642,816,22)]:
        part.sphere((px-cx,(snow_row-py-r*vertical)/slope,snow_z+r*.66),(r,)*3,snow)
    return part.finish()


def build_tree(index):
    box = stars[index]
    x, star_y = center(box)
    radius = (box[2]-box[0])*.53
    # Lower branch tips and the ground contact are visually estimated in image space.
    feet = [747,744][index]
    depth = (snow_row-feet)/slope
    high = (feet-star_y)/vertical
    edge = [224,1007][index]
    spread = abs(edge-x)
    part = Part(['Pine_Left','Pine_Right'][index])
    part.revolve([(0,-7),(.18*spread,-7),(.18*spread,.36*high),(0,.36*high)],bark)
    # Each tier has a scalloped lower edge and gradually smooths towards the trunk.
    sizes = [(0.064,1),(.24,.836),(.388,.682),(.525,.55),(.65,.38),(.785,.204)]
    rng = np.random.default_rng(73+index)
    for level,(foot,fraction) in enumerate(sizes):
        lobes = [20,19,17,16,15,0][level]
        r = spread*fraction
        z = high*foot
        def fringe(rad,v,a):
            groove = ((1+np.cos(a*lobes+level))*.5)**2.1 if lobes else 0
            tip = np.maximum(0,1-(v-z)/(.172*high))**1.7
            return rad-std*tip*groove,v+high*.075*tip*groove
        std = .116*spread
        profile = [(0,.13),(.57,.042),(.88,.008),(.962,0),(.995,.009),
                   (1,.026),(.967,.053),(.87,.099),(.71,.16),(.48,.217),(0,.242)]
        if level == 4:
            profile = [(u,v*.72) for u,v in profile]
        if not lobes:
            profile = [(0,.008),(.8,0),(.98,.009),(1,.027),(.37,.151),(.16,.195),(0,.20)]
        part.revolve([(r*u,z+high*v) for u,v in profile],pine,n=180,sculpt=fringe)
        for j in range(lobes or 6):
            if lobes and rng.uniform()<.19:
                continue
            a = ((2*j+1)*pi-level)/(lobes or 6)
            v = rng.uniform(.018,.078 if lobes else .14)
            dist = r*np.interp(v,[v0 for _,v0 in profile[3:]],[u for u,_ in profile[3:]])
            bead = rng.uniform(.010,.015)*high
            part.sphere((dist*np.cos(a),dist*np.sin(a),z+v*high),(bead,)*3,gold,n=16)
    t = np.linspace(0,1,480)
    a = 2*pi*3.2*t+1.1
    ring_r = spread*np.interp(t,[0,.18,.39,.59,.8,1],[.966,.848,.73,.593,.43,.29])
    garland = np.column_stack((ring_r*np.cos(a),ring_r*np.sin(a),high*(.153+.625*t)))
    part.sweep(garland,2.7,2.7,(0,0,1),gold)
    for point in garland[::34]:
        inner = point*[.68,.68,1]
        part.sweep([point,inner],1.8,1.8,(0,0,1),gold,n=8)
    # Convex front and rear facets of the five-point topper.
    a = np.arange(10)*pi/5
    outline = np.where(np.arange(10)%2,.61,1)*radius
    cross = [(0,.47),(.82,.29),(1,.08),(1,-.08),(.82,-.29),(0,-.47)]
    part.grid([np.column_stack((outline*q*np.sin(a),np.full(10,v*radius),
                               high+outline*q*np.cos(a))) for q,v in cross[::-1]],gold)
    return part.finish((x-cx,depth,snow_z))


def build_rabbit():
    part = Part('Rabbit')
    x = center(nose)[0]
    foot = 798
    depth = (snow_row-foot)/slope
    span = (center(eyes[1])[0]-center(eyes[0])[0])
    top = (foot-min(e[1] for e in ears))/vertical
    part.sphere((0,0,.228*top),(1.53*span,1.22*span,.245*top),ivory,n=64)
    head_z = .55*top
    part.sphere((0,0,head_z),(1.255*span,span,.215*top),ivory,n=64)
    for i,ear in enumerate(ears):
        ex,_ = center(ear)
        part.sphere(((ex-x)*.92,17,.821*top),(.34*span,.355*span,.18*top),
                    ivory,[-.18,.18][i],40)
    for box,material in zip(eyes+[nose],[ink,ink,carrot]):
        px,py = center(box)
        r = (box[2]-box[0])*.54
        dx = px-x
        z = (foot-py+span*slope*.93)/vertical
        front = span*sqrt(max(.1,1-(dx/(1.255*span))**2-((z-head_z)/(.215*top))**2))
        part.sphere((dx,-front,z),(r,r*.84,r),material)
    a = np.linspace(0,2*pi,98)
    collar = np.column_stack((span*1.07*np.cos(a),span*.97*np.sin(a),
                              top*.394+8*np.cos(2*a-.4)))
    part.sweep(collar,17,14,(0,0,1),ruby,n=28)
    for ox,lean,length in [(33,-3,56),(43,5,64)]:
        part.sweep([(ox,-67,125),(ox,-73,108),(ox+lean,-81,125-length)],
                   10,5,(1,0,0),ruby)
    part.sphere((36,-72,120),(13,10,13),ruby)
    brim_r = (hat[2]-hat[0])*.403
    brim_z = .706*top
    part.sweep(np.column_stack((brim_r*np.cos(a),-18+brim_r*.95*np.sin(a),
                                brim_z-6*np.cos(a))),7,7,(0,0,1),ivory,n=22)
    t = np.linspace(0,1,46)
    path = np.column_stack((-span*t**1.64,-18-26*t,brim_z+31*np.sin(t*pi)-7*t))
    widths = brim_r*(1-t)**1.31+3
    part.sweep(path,widths,widths,(0,1,0),ruby,n=48)
    part.sphere(path[-1],(13,)*3,snow)
    return part.finish((x-cx,depth,snow_z))


def build_parcel(i):
    part = Part(['Parcel_Left','Parcel_Right','Parcel_Front'][i])
    box = gift_bounds[i]
    px,_ = center(box)
    yaw = radians([-34,31,-21][i])
    side = (box[2]-box[0])/(abs(np.sin(yaw))+np.cos(yaw))
    y = box[3]-.5*(box[2]-box[0])*slope
    height = (y-box[1]-.5*(box[2]-box[0])*slope)/vertical
    depth = (snow_row-y)/slope
    bow = ruby if i==1 else silk
    def parcel(half,low,high):
        # Round the corners in plan and roll the edges at the lid.
        a = np.linspace(0,pi/2,8)
        corners = []
        for j in range(4):
            mid = j*pi/2+pi/4
            corner = np.array([np.cos(mid),np.sin(mid)])*sqrt(2)*(half-4)
            arc = a+j*pi/2
            corners.extend(corner+4*np.column_stack((np.cos(arc),np.sin(arc))))
        rows = []
        for k,z in [(0,low),(.965,low),(.992,low+1),(1,low+2),(1,high-2),
                    (.992,high-1),(.965,high),(0,high)]:
            rows.append([(x*k,y*k,z) for x,y in corners])
        part.grid(rows,paper[i])
    parcel(.477*side,-6,.68*height)
    parcel(.5*side,.655*height,height)
    t = np.linspace(0,2*pi,56)
    for sign in (-1,1):
        loop = np.column_stack((sign*(.244-.196*np.cos(t)),.045*np.sin(t),
                                .133-.112*np.cos(t)+.122*np.sin(t)))
        part.sweep(loop*side+[0,0,height],side*.075,side*.033,(0,1,0),bow,n=16)
        tail = np.array([[0,0,.07],[.14,-.17,.042],[.235,-.44,.032],[.26,-.5,0],
                         [.274,-.524,-.067],[.282,-.54,-.23],[.344,-.6,-.333]])
        tail[:,0] *= sign
        part.sweep(tail*side+[0,0,height],side*.078,side*.024,(1,0,0),bow,n=16)
    part.sphere((0,0,height+.105*side),(.109*side,.13*side,.149*side),bow)
    return part.finish((px-cx,depth,snow_z),yaw)


dome = build_shell()
objects = [dome,build_base(),build_snow(),build_tree(0),build_tree(1),build_rabbit()]
objects.extend(build_parcel(i) for i in range(len(gift_bounds)))
for obj in objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = dome
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS')
bpy.context.view_layer.update()
build_seconds = perf_counter()-started


scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.render.resolution_x = scene.render.resolution_y = w
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
prefs = bpy.context.preferences.addons['cycles'].preferences
if 'OPTIX' in [opt[0] for opt in prefs.get_device_types(bpy.context)]:
    prefs.compute_device_type = 'OPTIX'
    prefs.refresh_devices()
    for device in prefs.devices:
        device.use = device.type == 'OPTIX'
        if device.use:
            scene.cycles.device = 'GPU'
scene.world = bpy.data.worlds.new('Grey studio')
scene.world.use_nodes = True
world = scene.world.node_tree
path = world.nodes.new('ShaderNodeLightPath')
switch = world.nodes.new('ShaderNodeMixRGB')
switch.inputs[1].default_value = (.306,.31,.34,1)
switch.inputs[2].default_value = (.79,.79,.82,1)
world.links.new(path.outputs['Is Camera Ray'],switch.inputs[0])
world.links.new(switch.outputs[0],world.nodes['Background'].inputs[0])
for pos,energy,side,tint in [((-.87,-1.5,1.7),48,.92,(1,.91,.82)),
                             ((1.6,-.9,.91),26,.7,(.87,.9,1)),
                             ((-.3,.95,1.78),34,.8,(1,.93,.87))]:
    lamp = bpy.data.lights.new('Softbox','AREA')
    lamp.energy,lamp.size,lamp.color = energy,side,tint
    obj = bpy.data.objects.new('Softbox',lamp)
    scene.collection.objects.link(obj)
    obj.location = pos
    obj.rotation_euler = (Vector((0,0,.36))-obj.location).to_track_quat('-Z','Y').to_euler()
camera = bpy.data.objects.new('Orthographic',bpy.data.cameras.new('Lens'))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.type = 'ORTHO'
camera.data.clip_start = .001


def frame(azimuth,elevation,span,target):
    camera.data.ortho_scale = span
    camera.rotation_euler = (pi/2-elevation,0,azimuth)
    camera.location = Vector(target)+camera.rotation_euler.to_matrix()@Vector((0,0,2.6))
    bpy.context.view_layer.update()


frame(0,asin(slope),1,(0,0,(ground_row-h/2)/(vertical*w)))
if '--preview' in sys.argv:
    scene.render.resolution_percentage = 60
    scene.cycles.samples = 8
    for label,angle in [('preview',0),('check',117)]:
        if angle:
            frame(radians(angle),radians(27),1.02,(0,0,.34))
            dome.hide_render = True
        scene.render.filepath = str(VIEWS/(label+'.png'))
        bpy.ops.render.render(write_still=True)

def save_run():
    script = Path(__file__)
    config = dict(experiment='EXP06D',author='GPT-6.3 Astra',blender=bpy.app.version_string,
                  input='input/input.png',input_sha256=sha256(SOURCE.read_bytes()).hexdigest(),
                  script_sha256=sha256(script.read_bytes()).hexdigest(),
                  method='Single image + fitted landmarks + procedural geometry',
                  units='one unit per image width',camera='orthographic',
                  bead_seeds=[73,74],samples=scene.cycles.samples,
                  render_device=scene.cycles.device,landmarks=landmarks)
    text = json.dumps(config,indent=2)
    (NOTES/'settings.json').write_text(text,encoding='utf8')
    bpy.data.texts.new('settings.json').write(text)
    scene.unit_settings.system = 'NONE'
    scene.render.filepath = '//../screenshots/matched.png'
    dome.display_type = 'WIRE'
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.region_3d.view_perspective = 'CAMERA'
            space.overlay.show_overlays = False
            space.shading.color_type = 'MATERIAL'
    bpy.context.preferences.filepaths.save_version = 0
    export_start = perf_counter()
    bpy.ops.wm.obj_export(filepath=str(RAW/'EXP06D_raw.obj'),export_selected_objects=True,
                          forward_axis='NEGATIVE_Z',up_axis='Y',path_mode='RELATIVE')
    im.pack()
    im.filepath = '//../input/input.png'
    bpy.ops.wm.save_as_mainfile(filepath=str(RAW/'EXP06D_raw.blend'),compress=True,relative_remap=False)
    export_seconds = perf_counter()-export_start
    render_start = perf_counter()
    for label,angle,tilt,span,z in [('matched',0,0,1,0),('front',0,0,1,.37),
                                    ('oblique',34,20,1.08,.36),('back',180,0,1,.37),
                                    ('right',90,0,1,.37),('top',0,90,1,.37),
                                    ('interior',-14,25,.86,.43),('solid',22,18,.94,.41)]:
        if label != 'matched':
            frame(radians(angle),radians(tilt),span,(0,0,z))
        dome.hide_render = label in ('interior','solid')
        if label == 'solid':
            bpy.context.view_layer.material_override = paint('Clay',(.55,.55,.55))
        scene.render.filepath = str(VIEWS/(label+'.png'))
        bpy.ops.render.render(write_still=True)
    durations = dict(finished_utc=datetime.now(timezone.utc).isoformat(),
                     build_seconds=round(build_seconds,3),export_seconds=round(export_seconds,3),
                     render_seconds=round(perf_counter()-render_start,3))
    (NOTES/'timings.json').write_text(json.dumps(durations,indent=2),encoding='utf8')


if '--preview' not in sys.argv:
    save_run()

