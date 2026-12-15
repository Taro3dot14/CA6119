"""Winter Globe | A little snow rabbit at Christmas
Blender 4.2+ • Scripting > Open > Run Script, then File > Save As.
Creates a NEW scene without clearing any other scenes. The artwork, meshes,
UV maps, studio, and packed textures are all constructed locally. No add-ons.
Command line: blender -b -P WinterGlobe.py -- --save WinterGlobe.blend
Optional standalone export: python WinterGlobe.py  (requires only numpy).
"""
import sys, math, struct, json, zlib, os
from math import sin, cos, pi, radians, sqrt
from pathlib import Path
import numpy as np
try:
    import bpy
except ImportError:
    bpy = None

TAU = 2*pi
rng = np.random.default_rng(2412)
V = lambda p: np.asarray(p, dtype=float)
def unit(x):
    return x / np.maximum(1e-12,np.linalg.norm(x,axis=-1,keepdims=True))
def cross(a,b):
    return np.cross(a,b)
def turn(p, angle):
    co,si=cos(angle),sin(angle)
    return V(p) @ V([[co,si,0],[-si,co,0],[0,0,1]])
def color(h):
    s=V(list(bytes.fromhex(h)))/255.
    return np.where(s<.04045,s/12.92,((s+.055)/1.055)**2.4)

mats={}
textures={}
parts=[]
group='01  Turned walnut'
def mat(name,hexcode,rough=.50,metal=0,tex=None):
    mats[name]=(color(hexcode),rough,metal,tex)
    return name
snow=mat('Snow • fresh powder','fffbfa',.75)
ivory=mat('Porcelain snow','fff9f6',.56)
fur=mat('Hat • wool','fff7ea',.70)
red=mat('Cranberry','c53944',.57)
velvet=mat('Velvet ribbon','cd424b',.43)
eye=mat('Cocoa','402921',.32)
carrot=mat('Tangerine','ee8433',.48)
bark=mat('Cinnamon','87452b',.65)
gold=mat('Gilt','f6b954',.30,.68)
satin=mat('Champagne satin','ffdb95',.39,.13)
pine=[mat('Fir • '+str(i+1),c,.64) for i,c in enumerate(['39783f','39753c','427f45','488749','51904f','4e8a49'])]
glass=mat('Crystal • dome','f6fbff',.052)
base=mat('Walnut • Merry Christmas','ffffff',.48,0,'Walnut')
paper=[mat(n,'ffffff',.59,0,n) for n in ('Argyle','Holly dots','Candy stripe')]

# Shared indexed meshes. Rows follow the profile, columns encircle the part.
def mesh(name,m,p,f,uv=None,n=None):
    p=V(p).reshape(-1,3)
    f=np.asarray(f,np.int32).reshape(-1,3)
    if uv is None: uv=np.zeros((len(p),2))
    if n is None:
        a,b,c=p[f].transpose(1,0,2)
        fn=cross(b-a,c-a)
        n=np.zeros_like(p)
        for j in range(3): np.add.at(n,f[:,j],fn)
        n=unit(n)
    parts.append((group,name,m,p,np.asarray(n).reshape(-1,3),V(uv).reshape(-1,2),f))

def grid(name,m,points,wrap=True,cyclic=False,flip=False,uv=None,axis=False):
    p=V(points)
    r,k=p.shape[:2]
    i=np.arange(r*k).reshape(r,k)
    j=i[:-1,:-1].ravel()
    f=np.concatenate([np.stack([j,j+1,j+1+k],1),np.stack([j,j+1+k,j+k],1)])
    du=np.gradient(p,axis=1)
    dv=np.gradient(p,axis=0)
    if wrap: du[:,0]=du[:,-1]=p[:,1]-p[:,-2]
    if cyclic: dv[0]=dv[-1]=p[1]-p[-2]
    n=unit(cross(du,dv))
    if axis:
        n[0]=[0,0,-1]
        n[-1]=[0,0,1]
    if flip: n=-n; f=f[:,::-1]
    if uv is None: uv=np.stack(np.meshgrid(np.linspace(0,1,k),np.linspace(0,1,r)),axis=-1)
    mesh(name,m,p,f,uv,n)

def lathe(name,m,profile,org=(0,0,0),steps=64,closed=False,uv_height=None):
    t=np.linspace(-pi,pi,steps+1)
    profile=V(profile)
    rr=profile[:,0,None]
    z=profile[:,1,None]
    p=np.stack([rr*np.sin(t),-rr*np.cos(t),z+np.zeros_like(t)],axis=-1)
    uv=None
    if uv_height:
        uv=np.stack(np.meshgrid(t/TAU+.5,z[:,0]/uv_height),axis=-1)
    grid(name,m,p+org,cyclic=closed,uv=uv,axis=not closed)
    if m==glass:
        poles=p[:,:,2]>9.32
        radial=p-[0,0,4.43]
        direction=np.where(np.linalg.norm(radial,axis=2)>4.97,1.,-1.)
        parts[-1][4].reshape(p.shape)[poles]=(unit(radial)*direction[:,:,None])[poles]

def ball(name,m,org,scale,lean=0,k=32,r=18,power=1):
    a=np.linspace(0,TAU,k+1)
    b=np.linspace(-pi/2,pi/2,r+1)[:,None]
    w=np.maximum(.00005,np.cos(b))**power
    h=np.sign(b)*abs(np.sin(b))**power
    pts=np.stack([w*np.cos(a),w*np.sin(a),h+0*a],axis=-1)*scale
    if lean:
        c,s=cos(lean),sin(lean)
        pts=pts @ V([[c,0,-s],[0,1,0],[s,0,c]])
    grid(name,m,pts+org)

def spline(points,res=6,loop=False):
    q=V(points)
    if loop: q=np.concatenate([q[-1:],q,q[:2]])
    else: q=np.concatenate([q[:1],q,q[-1:]])
    t=np.arange(res)[:,None,None]/res
    a,b,c,d=q[:-3],q[1:-2],q[2:-1],q[3:]
    p=.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
    return np.concatenate([p.transpose(1,0,2).reshape(-1,q.shape[1]),c[-1:]])

def sweep(name,m,path,width,depth=None,guide=(0,1,0),seg=14,loop=False,power=1,caps=True):
    p=V(path)
    t=np.gradient(p,axis=0)
    if loop: t[-1]=t[0]=p[1]-p[-2]
    t=unit(t)
    u=unit(cross(t,guide))
    v=unit(cross(t,u))
    a=np.linspace(0,TAU,seg+1)[None,:,None]
    def sc(x): return np.sign(x)*np.abs(x)**power
    offsets=u[:,None]*sc(np.cos(a))*V(width).reshape(-1,1,1)
    offsets+=v[:,None]*sc(np.sin(a))*V(width if depth is None else depth).reshape(-1,1,1)
    pts=p[:,None]+offsets
    if caps and not loop:
        pts=np.concatenate([p[:1,None]+offsets[:1]*.001,pts,p[-1:,None]+offsets[-1:]*.001])
    grid(name,m,pts,cyclic=loop)

# A custom drawn, sloping copperplate inscription. Each path is in pen units.
def inscription():
    strokes={
    'M':(63,[[(-6,6),(0,0),(9,8),(18,33),(24,53),(23,62),(18,57),(13,43),(16,32),(25,40),(39,61),(35,39),(32,11),(32,5),(39,23),(54,52),(62,62),(57,42),(51,16),(52,3),(58,3),(65,10)]]),
    'e':(21,[[(0,8),(9,12),(16,19),(15,25),(9,24),(4,16),(4,6),(9,1),(15,2),(23,10)]]),
    'r':(20,[[(0,8),(6,21),(8,26),(6,23),(7,19),(14,22),(20,22),(14,17),(10,9),(10,2),(14,2),(22,10)]]),
    'y':(26,[[(0,9),(8,24),(5,13),(5,4),(9,2),(18,12),(24,24),(20,7),(14,-15),(7,-23),(0,-21),(2,-14),(18,-3),(30,9)]]),
    'C':(48,[[(36,33),(43,43),(44,56),(38,61),(27,60),(13,49),(6,32),(5,13),(10,3),(20,0),(34,6),(45,19)]]),
    'h':(27,[[(0,8),(14,37),(19,54),(18,57),(13,51),(7,28),(2,1),(8,15),(17,25),(22,24),(20,13),(18,4),(21,1),(29,10)]]),
    'i':(13,[[(0,8),(8,24),(5,11),(5,3),(9,2),(15,10)],[(11,34),(12,37)]]),
    's':(21,[[(0,8),(12,24),(17,27),(14,22),(13,17),(17,9),(15,3),(9,1),(4,5),(10,7),(18,7),(23,10)]]),
    't':(16,[[(0,9),(9,32),(14,45),(9,31),(5,10),(6,2),(11,3),(19,11)],[(-1,28),(20,30)]]),
    'm':(40,[[(0,8),(7,24),(3,1),(9,17),(17,24),(19,22),(15,2),(23,18),(30,24),(33,21),(30,8),(31,2),(35,3),(42,10)]]),
    'a':(25,[[(0,8),(8,21),(16,25),(20,21),(15,10),(8,2),(4,5),(6,17),(14,24),(20,22),(22,25),(18,8),(19,2),(26,10)]]),
    ' ':(19,[])}
    paths=[]
    pos=0
    for ch in 'Merry Christmas':
        adv,lines=strokes[ch]
        for line in lines:
            p=spline(line,58)
            p[:,0]+=pos+.32*p[:,1]
            paths.append(p)
        pos+=adv
    H,W=512,4096
    mask=np.zeros((H,W),np.float32)
    for path in paths:
        d=unit(np.gradient(path,axis=0))
        for (x,y),(_,dy) in zip(path,d):
            x=(x-pos*.5)*1.48+W/2
            y=(y+28)*2.86+74
            rad=2.15+1.5*max(0,-dy)
            i,j=int(y),int(x)
            yy,xx=np.ogrid[i-5:i+6,j-5:j+6]
            block=mask[i-5:i+6,j-5:j+6]
            np.maximum(block,np.clip(rad+.6-np.hypot(xx-x,yy-y),0,1),out=block)
    return mask

def artwork():
    # Periodic grain follows the axis of the turned base.
    mask=inscription()
    h,w=mask.shape
    x=np.arange(w)[None,:]*TAU/w
    y=np.arange(h)[:,None]/h
    phase=y+.037*np.sin(3*x+3*y)+.014*np.sin(8*x-5*y)+.006*np.cos(19*x+7*y)
    grain=np.zeros_like(mask)
    for count,stretch,amp in [(16,2,.086),(45,9,.099),(120,19,.127),(255,55,.116),(510,112,.097)]:
        k=core_rng.normal(size=(count,stretch))
        ax=phase*count
        ay=x/TAU*stretch
        ix,iy=np.floor(ax).astype(int),np.floor(ay).astype(int)
        def row(i):
            return (1-ay+iy)*k[i%count,iy%stretch]+(ay-iy)*k[i%count,(iy+1)%stretch]
        grain+=amp*((1-ax+ix)*row(ix)+(ax-ix)*row(ix+1))
    grain+=core_rng.normal(0,.039,grain.shape)
    grain+=.029*np.sin(phase*481+3*np.cos(x*14))
    edge=np.roll(mask,2,axis=0)-np.roll(mask,-2,axis=0)
    value=np.exp(grain*.69)*(.98-.58*mask+.31*edge)
    textures['Walnut']=np.clip(value[:,:,None]*[118,60,45],1,255).astype('uint8')
    textures['Carving']=np.repeat(np.uint8((1-mask)*224+15)[:,:,None],3,axis=2)
    y,x=np.mgrid[0:512,0:512]/512.
    def fill(key,c1,c2,v):
        textures[key]=np.uint8(V(c1)+(V(c2)-V(c1))*v[:,:,None])
    u,v=(x*5+y*4)%1,(x*5-y*4)%1
    fill('Argyle',[165,45,53],[237,111,108],.44*(u<.50)+.44*(v<.50)+.1*((u<.055)|(v<.055)))
    fill('Holly dots',[57,107,55],[210,224,157],np.clip((.122-np.hypot((x*6+(np.floor(y*5)%2)*.5)%1-.5,(y*5)%1-.5))*50,0,.94))
    fill('Candy stripe',[167,41,49],[222,90,92],.85*((x*9+y*8)%1<.53)+.15*((x*9-y*8)%1<.5))
core_rng=np.random.default_rng(1512)
artwork()


lathe('Plinth | turned walnut',base,[(.001,0),(5.26,0),(5.39,.014),(5.49,.047),(5.56,.111),(5.6,.20),
    (5.61,.33),(5.60,.55),(5.57,.8),(5.52,1.08),(5.44,1.35),(5.33,1.59),(5.20,1.81),
    (5.10,1.96),(5.04,2.006),(4.986,2.024),(4.94,2.015),(4.899,1.972),(4.88,1.91),(4.88,1.83),(.001,1.83)],steps=288,uv_height=2.04)
group='02  Snow garden'
angles=np.linspace(0,TAU,257)
def drift(r,a):
    x,y=r*np.cos(a),r*np.sin(a)
    return 2.909+(.022*np.sin(5*x+2*y)+.021*np.cos(3*y-2*x)+.015*np.cos(6*y-3*x)+.014*np.sin(10*x+6*y))*(r/4.8)**1.7+.08*np.exp(-((x+3)**2+(y-1)**2))
rows=[]
for radius,height,fall in [(.001,1.84,0),(4.735,1.84,0),(4.763,1.88,0),(4.77,1.94,0),(4.78,2.15,0),(4.784,2.53,0),(4.775,None,.13),(4.75,None,.065),(4.698,None,.023),(4.61,None,.003)]+[(r,None,0) for r in np.linspace(4.55,.001,55)]:
    a=angles
    r=radius+(.017*np.cos(29*a)+.012*np.sin(48*a))*(radius/4.85)**3
    z=drift(r,a)-fall if height is None else height+0*a
    rows.append(np.column_stack((r*np.cos(a),r*np.sin(a),z)))
grid('Rippling snowbank',snow,rows,axis=True)
for i,(x,y,s) in enumerate([(-.39,-1.42,.269),(.156,-1.75,.216),(-.86,-1.93,.215)]):
    ball('Snowball %02d'%(i+1),snow,(x,y,2.88+s),s,k=36)

# Rounded five-pointed gold toppers with a sculpted cushion profile.
def star(x,y,z,R):
    q=[]
    for i in range(10):
        a=i*pi/5
        r=1 if i%2==0 else .57
        q.append(V([r*sin(a),r*cos(a)]))
    outline=[]
    for i,v in enumerate(q):
        u,w=q[i-1],q[(i+1)%10]
        for t in np.linspace(0,1,8):
            outline.append(v+.15*((1-t)**2*(u-v)+t*t*(w-v)))
    outline=V(outline+[outline[0]])
    p=[]
    for f,d in [(.0001,-.38),(.3,-.36),(.56,-.315),(.76,-.256),(.885,-.195),(.965,-.135),(1,-.056),(1,.056),(.965,.135),(.885,.195),(.76,.256),(.56,.315),(.3,.36),(.0001,.38)]:
        p.append(V([x,y,z])+R*np.column_stack((outline[:,0]*f,np.full(len(outline),d),outline[:,1]*f)))
    grid('Topper | five points',gold,p,flip=False)

def tree(x,y,s,seed):
    global group
    group='03  Fir • tall' if s==1 else '04  Fir • small'
    z0=2.908
    def pt(r,a,h): return V([x+s*r*sin(a),y-s*r*cos(a),z0+s*h])
    lathe('Trunk',bark,[(.001,0),(.17,0),(.15,.98),(.001,.99)],(x,y,z0-.06))
    tiers=[(.43,1.80,1.80,22),(1.245,1.405,2.51,20),(1.94,1.17,3.02,18),(2.546,.87,3.49,17),(3.042,.68,3.91,16)]
    for level,(low,R,top,num) in enumerate(tiers):
        spread=top-low
        origin=(x,y,z0+s*low)
        lathe('Tier %d • heart'%(level+1),pine[level],[(s*R*r,s*spread*h) for r,h in [(.0001,.13),(.61,.18),(.727,.193),(.76,.221),(.697,.308),(.51,.55),(.295,.86),(.26,.99),(.0001,1)]],origin)
        for i in range(num):
            a=TAU*(i+.15)/num+seed+level*.463
            dh=rng.uniform(-.038,.038)
            dr=rng.uniform(-.032,.022)
            w=R*sin(pi/num)*.934
            path=[]
            param=np.r_[np.linspace(0,.795,10),.838,.884,.925,.959,.98,.993,.99995]
            for t in param:
                path.append(pt(R*(.235+.765*t+dr*t*t),a,top-spread*(.82*t+.18*t*t)+dh*t))
            path=V(path)
            t=param
            widths=w*s*(.32+.70*t**.58)*np.sqrt(np.clip(1-(np.maximum(t-.847,0)/.153)**2,0,1))
            depths=s*min(.099,w*.76)*(.65+.43*t)*np.sqrt(np.clip(1-(np.maximum(t-.83,0)/.17)**2,0,1))
            sweep('Tier %d | bough %02d'%(level+1,i+1),pine[level],path,widths,depths,[0,0,1],seg=16,power=.67)
            if (i+level)%2==0 or rng.random()<.22:
                t=rng.uniform(.53,.88)
                r=R*(.235+.765*t+dr*t*t)
                h=top-spread*(.82*t+.18*t*t)+dh*t
                thick=min(.099,w*.76)*(.65+.43*t)
                rad=rng.uniform(.038,.062)/sqrt(s)
                pos=pt(r+(thick+rad*.68)*.76,a,h+(thick+rad*.68)*.648)
                ball('Gold bauble',gold,pos,s*rad,k=18,r=10)
    lathe('Crown',pine[5],[(r*s,h*s) for r,h in [(.001,3.60),(.226,3.59),(.307,3.626),(.342,3.703),(.322,3.802),(.234,4.013),(.14,4.28),(.045,4.58),(.001,4.60)]],(x,y,z0))
    for i in range(13):
        a=i*2.39
        h=3.687+.062*i
        ball('Crown • bead',gold,pt(.358-(h-3.68)*.358,a,h),s*rng.uniform(.043,.070),k=18,r=10)
    # Each coil follows the skirt of the branches and rises on the right.
    p=[]
    for a in np.linspace(-1.58,3*TAU+2.83,400):
        h=.984+.735*a/TAU+.058*sin(a+.5)
        radius=.38
        for low,R,top,_ in tiers:
            dh=top-low
            if low-.015<h<top:
                ratio=(top-h)/dh
                t=(sqrt(.82**2+.72*ratio)-.82)/.36
                radius=max(radius,min(R+.012,R*(.235+.765*t)+.107*sqrt(1+(.765*R/dh)**2)))
        radius=max(radius,np.interp(h,[.63,1.23,1.92,2.55,3.05,3.60],[1.78,1.436,1.166,.913,.725,.411]))
        p.append(pt(radius,a,h))
    p=np.array(p)
    radial=p[:,:2]-[x,y]
    rr=np.linalg.norm(radial,axis=1)
    for _ in range(42): rr[1:-1]=.25*(rr[:-2]+2*rr[1:-1]+rr[2:])
    p[:,:2]=[x,y]+unit(radial)*(rr[:,None]+.003)
    sweep('Fine gold garland',gold,p,.026*sqrt(s),guide=(0,0,1),seg=10)
    for v in (p[0],p[-1]): ball('Garland • end',gold,v,.041,k=16,r=10)
    star(x,y,z0+s*4.68,.315*s)
tree(-2.265,1.19,1,.12)
tree(2.295,1.26,.857,.27)

group='05  Snow rabbit'
# Two soft superellipsoids, inset cocoa eyes and a little orange button nose.
Y=-.36
ball('Body',ivory,(0,Y,3.589),(1.015,.847,.827),k=72,r=44,power=.956)
ball('Head',ivory,(0,Y,4.659),(.84,.697,.603),k=72,r=44,power=.92)
for sign in (-1,1):
    ball(('Left' if sign==-1 else 'Right')+' ear',ivory,(sign*.487,Y+.13,5.532),(.235,.191,.546),sign*.127,k=44,r=30)
    ball('Chocolate button',eye,(sign*.333-.024,Y-.645,4.672),(.096,.070,.098),k=32)
ball('Candied orange',carrot,(-.024,Y-.704,4.567),(.094,.089,.099))
ball('Cotton tail',ivory,(0,Y+.785,3.343),.262)
# Scarf with a sloped, rounded rectangular cross section.
p=[]
for a in np.linspace(0,TAU,121):
    p.append([.753*sin(a),Y-.641*cos(a),4.185-.037*cos(a)+.039*sin(a-.6)])
sweep('Scarf • collar',red,p,.119,.154,[0,0,1],seg=24,loop=True,power=.39)
for i,pts in enumerate([[(.305,-1.034,4.176),(.362,-1.13,4.039),(.407,-1.18,3.801),(.45,-1.203,3.65)],[(.322,-1.064,4.211),(.314,-1.175,4.064),(.298,-1.24,3.884),(.29,-1.25,3.754)]]):
    sweep('Scarf • tail',red,spline(pts),.098,.041,[0,1,0],seg=20,power=.34)
ball('Scarf • knot',velvet,(.348,-1.089,4.177),(.165,.105,.132),-.29,power=.62)
# Santa hat bends continuously round the crown and down towards the pom-pom.
a=np.linspace(0,TAU,89)
p=np.stack([.426*np.sin(a),Y-.107-.382*np.cos(a),5.192-.103*np.cos(a)-.034*np.sin(a)],1)
sweep('Wool brim',fur,p,.078,.082,[0,0,1],seg=16,loop=True)
shape=spline([[.0,-.461,5.047,.409,.36],[.0,-.462,5.162,.413,.364],[-.043,-.464,5.29,.36,.32],[-.151,-.496,5.413,.26,.264],[-.289,-.536,5.494,.175,.197],[-.468,-.567,5.474,.123,.132],[-.624,-.593,5.367,.082,.084],[-.739,-.606,5.20,.048,.055]],8)
sweep('Santa hat • fold',red,shape[:,:3],shape[:,3],shape[:,4],guide=[0,1,0],seg=48)
ball('Pom-pom',snow,(-.741,-.601,5.151),.128)


def gift(index,x,y,size,twist,h,ribbon):
    global group
    group=['06  Gift • argyle','07  Gift • holly','08  Gift • candy'][index]
    def loc(p): return turn(V(p)*size,twist)+[x,y,2.855]
    def box(name,w,d,lo,hi):
        ctr=V([0,0,(lo+hi)*.5])
        half=V([w,d,hi-lo])*.5
        b=.047
        def side(j):
            t=half[j]
            return np.r_[np.linspace(-t,-t+b,6),np.linspace(t-b,t,6)]
        p,n,f,uv=[],[],[],[]
        for k in range(3):
            i,j=(k+1)%3,(k+2)%3
            if k==0: i,j=1,2
            if k==1: i,j=0,2
            for s in (-1,1):
                u,v=np.meshgrid(side(i),side(j))
                a=np.zeros((u.size,3)); a[:,i]=u.ravel(); a[:,j]=v.ravel(); a[:,k]=s*half[k]
                inner=np.clip(a,-half+b,half-b)
                norms=unit(a-inner)
                g=np.arange(len(a)).reshape(u.shape)[:-1,:-1].ravel()+len(p)
                for t in (np.stack([g,g+1,g+13],1),np.stack([g,g+13,g+12],1)):
                    f.extend(t if s*(-1 if k==1 else 1)>0 else t[:,::-1])
                p.extend(loc(inner+b*norms+ctr)); n.extend(turn(norms,twist))
                uv.extend((a+ctr)[:,[i,j]]+[.5,.0])
        mesh(name,paper[index],p,f,uv,n)
    box('Keepsake box',1.025,.95,0,h-.214)
    box('Lift-off lid',1.087,1.011,h-.264,h)
    def strip(name,pts,w,d,guide,loop=False):
        path=loc(spline(pts,8,loop))
        sweep(name,ribbon,path,w*size,d*size,turn(guide,twist),seg=16,power=.42,loop=loop)
    for s in (-1,1):
        # Hollow ribbon loops, swept with a broad face and thin edges.
        pts=[(.042,.0,.064),(.203,.028,.295),(.365,.05,.354),(.455,.035,.26),(.412,.008,.137),(.248,-.006,.074)]
        strip('Bow • loop',[(s*a,b,h+c) for a,b,c in pts],.036,.089,[0,1,0],True)
        pts=[(s*.046,-.021,h+.057),(s*.235,-.237,h+.04),(s*.362,-.452,h+.037),(s*.398,-.531,h-.007),(s*.424,-.558,h-.134),(s*.505,-.604,h-.309)]
        strip('Bow • draped end',pts,.078,.027,[.38*s,-.8,.71])
    strip('Satin • band',[(0,.536,h-.31),(0,.529,h-.046),(0,.49,h+.016),(0,.287,h+.03),(0,.15,h+.057),(0,.049,h+.102)],.094,.027,[0,1,1])
    ball('Bow • centre',ribbon,loc([0,-.059,h+.116]),V([.113,.133,.113])*size,power=.58)
gift(0,-2.435,-1.977,1.075,radians(-24),.796,satin)
gift(1,2.295,-1.962,.901,radians(32),.919,velvet)
gift(2,1.49,-3.019,.787,radians(23),.761,satin)

group='09  Crystal bell'
profile=[(4.813,1.882),(4.845,1.882),(4.855,1.91),(4.87,2.21),(4.917,2.96),(4.982,4.0)]
profile.extend((5*cos(a),4.43+5*sin(a)) for a in np.linspace(-.077,pi*.5-.000001,84))
profile.extend((4.936*cos(a),4.43+4.936*sin(a)) for a in np.linspace(pi*.5-.000001,-.077,84))
profile.extend([(4.918,4.0),(4.853,2.96),(4.806,2.21),(4.791,1.91),profile[0]])
lathe('Blown glass | double wall',glass,profile,steps=256,closed=True)

def packed():
    # Keep each decorative family editable while batching repeated ornaments.
    families={}
    for grp,name,m,p,n,uv,f in parts:
        if 'bough' in name: name=name.split(' |')[0]+' • boughs'
        if 'bead' in name or 'bauble' in name: name='Gold baubles'
        key=(grp,name,m)
        families.setdefault(key,[]).append((p,n,uv,f))
    for key,items in families.items():
        offset=0
        idx=[]
        for p,n,uv,f in items:
            idx.append(f+offset)
            offset+=len(p)
        p,n,uv=[np.concatenate(q) for q in list(zip(*items))[:3]]
        yield (*key,p,n,uv,np.concatenate(idx))



def png(arr):
    # UV origin in this script is the bottom left.
    be=lambda i:struct.pack('>I',i)
    def chunk(k,data):
        return be(len(data))+k+data+be(zlib.crc32(k+data)&0xffffffff)
    h,w=arr.shape[:2]
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',be(w)+be(h)+bytes([8,2,0,0,0]))+
            chunk(b'IDAT',zlib.compress(b''.join(b'\0'+row.tobytes() for row in arr[::-1]),6))+chunk(b'IEND',b''))

def groups():
    by={}
    for g,name,m,p,n,u,f in packed():
        by.setdefault(g,[]).append((name,m,p,n,u,f))
    for g,objects in by.items():
        lo=np.min([part[2].min(axis=0) for part in objects],axis=0)
        hi=np.max([part[2].max(axis=0) for part in objects],axis=0)
        yield g,V([*(.5*(lo+hi))[:2],lo[2]]),objects

def write_glb(path):
    """Independent, embedded binary glTF output. Local coordinates are Y up."""
    doc={'asset':{'version':'2.0','generator':'Winter Globe | Python'},
         'scene':0,'scenes':[{'name':'Winter Globe','nodes':[]}],
         'extensionsUsed':['KHR_materials_transmission','KHR_materials_ior'],
         'accessors':[],'bufferViews':[],'materials':[],'meshes':[],'nodes':[],
         'textures':[],'images':[]}
    buf=bytearray()
    def put(key,value):
        i=len(doc[key]); doc[key].append(value)
        return i
    def view(data,target=None):
        buf.extend(bytes(-len(buf)%4))
        obj={'buffer':0,'byteOffset':len(buf),'byteLength':len(data)}
        if target: obj['target']=target
        buf.extend(data)
        return put('bufferViews',obj)
    def accessor(a,kind,indices=False):
        a=np.ascontiguousarray(a,dtype='<u4' if indices else '<f4')
        entry={'bufferView':view(a.tobytes(),34963 if indices else 34962),
               'componentType':5125 if indices else 5126,'type':kind,'count':len(a)}
        if kind=='VEC3':
            entry.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        return put('accessors',entry)
    mindex={}
    for key,(c,r,met,tex) in mats.items():
        pm={'baseColorFactor':[*c,1.0],'roughnessFactor':r,'metallicFactor':met}
        material={'name':key,'pbrMetallicRoughness':pm}
        if tex:
            im=put('images',{'name':tex,'mimeType':'image/png','bufferView':view(png(textures[tex]))})
            pm['baseColorTexture']={'index':put('textures',{'source':im})}
        if key==glass:
            material.update(alphaMode='BLEND',doubleSided=False,extensions={
                'KHR_materials_transmission':{'transmissionFactor':.97},
                'KHR_materials_ior':{'ior':1.44}})
            pm['baseColorFactor']=[.974,.987,1,.125]
        mindex[key]=put('materials',material)
    def yup(a):return a[..., [0,2,1]]*V([1,1,-1])
    # Overall width approximately 16 cm. Preserve local pivots for transforms.
    scale=.16/11.22
    for g,origin,objs in groups():
        parent={'name':g,'translation':(yup(origin)*scale).tolist(),'children':[]}
        doc['scenes'][0]['nodes'].append(put('nodes',parent))
        for name,m,p,n,uv,f in objs:
            pivot=.5*(p.min(0)+p.max(0))
            attr={'POSITION':accessor(yup(p-pivot)*scale,'VEC3'),'NORMAL':accessor(yup(n),'VEC3')}
            if mats[m][3]:
                attr['TEXCOORD_0']=accessor(uv*[1,-1]+[0,1],'VEC2')
            primitive={'attributes':attr,'indices':accessor(f.ravel(),'SCALAR',True),'material':mindex[m]}
            index=put('meshes',{'name':name,'primitives':[primitive]})
            parent['children'].append(put('nodes',{'mesh':index,'name':name,'translation':(yup(pivot-origin)*scale).tolist()}))
    buf.extend(bytes(-len(buf)%4))
    doc['buffers']=[{'byteLength':len(buf)}]
    header=json.dumps(doc,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    header+=b' '*(-len(header)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(buf)+len(header),len(header),b'JSON'))
        fp.write(header)
        fp.write(struct.pack('<I4s',len(buf),b'BIN\0'))
        fp.write(buf)


def build_blender():
    """Construct the editable scene in Blender using bpy."""
    import tempfile
    from mathutils import Vector
    scene=bpy.data.scenes.new('Winter Globe')
    if bpy.context.window is not None:
        bpy.context.window.scene=scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=.16/11.22
    scene.unit_settings.length_unit='CENTIMETERS'
    scene.render.engine='CYCLES'
    scene.cycles.samples=96
    scene.cycles.use_denoising=True
    scene.cycles.transparent_max_bounces=16
    scene.cycles.max_bounces=8
    scene.render.resolution_x=scene.render.resolution_y=1440
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.film_transparent=False
    scene.render.filepath='//WinterGlobe.png'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.exposure=0.0
    world=bpy.data.worlds.new('Soft pearl studio')
    scene.world=world
    world.use_nodes=True
    nodes=world.node_tree.nodes
    link=world.node_tree.links.new
    bg=next(node for node in nodes if node.type=='BACKGROUND')
    bg.inputs[0].default_value=(.83,.86,.95,1)
    bg.inputs[1].default_value=.47
    card=nodes.new('ShaderNodeBackground')
    card.inputs[0].default_value=(1.06,1.04,1.09,1)
    card.location=(-60,-180)
    mix=nodes.new('ShaderNodeMixShader')
    mix.location=(205,30)
    ray=nodes.new('ShaderNodeLightPath')
    ray.location=(-420,300)
    link(ray.outputs['Is Camera Ray'],mix.inputs[0])
    link(bg.outputs[0],mix.inputs[1])
    link(card.outputs[0],mix.inputs[2])
    output=next(node for node in nodes if node.type=='OUTPUT_WORLD')
    output.location=(450,30)
    link(mix.outputs[0],output.inputs[0])

    images={}
    with tempfile.TemporaryDirectory() as temp:
        for key,img in textures.items():
            path=Path(temp)/(key+'.png')
            path.write_bytes(png(img))
            im=bpy.data.images.load(str(path),check_existing=False)
            if key=='Carving': im.colorspace_settings.name='Non-Color'
            im.pack()
            im.filepath_raw='//'+path.name
            images[key]=im

    library={}
    for name,(c,rough,met,tex) in mats.items():
        material=bpy.data.materials.new(name)
        library[name]=material
        material.use_nodes=True
        material.diffuse_color=(*c,1.0)
        material.roughness=rough
        material.metallic=met
        nodes=material.node_tree.nodes
        link=material.node_tree.links.new
        bs=next(node for node in nodes if node.type=='BSDF_PRINCIPLED')
        bs.location=(0,40)
        bs.inputs['Base Color'].default_value=(*c,1.0)
        bs.inputs['Metallic'].default_value=met
        bs.inputs['Roughness'].default_value=rough
        out=next(node for node in nodes if node.type=='OUTPUT_MATERIAL')
        out.location=(405,40)
        if tex:
            ink=nodes.new('ShaderNodeTexImage')
            ink.location=(-640,260)
            ink.image=images[tex]
            link(ink.outputs['Color'],bs.inputs['Base Color'])
            material.diffuse_color=(*color({'Walnut':'763d2c','Argyle':'b94751','Candy stripe':'bd3746','Holly dots':'426938'}[tex]),1)
        if name==base:
            relief=nodes.new('ShaderNodeTexImage')
            relief.image=images['Carving']
            relief.location=(-640,-110)
            bump=nodes.new('ShaderNodeBump')
            bump.location=(-300,-145)
            bump.inputs['Strength'].default_value=.72
            bump.inputs['Distance'].default_value=.022
            link(relief.outputs['Color'],bump.inputs['Height'])
            link(bump.outputs[0],bs.inputs['Normal'])
        if name==glass:
            # Use a thin optical wall: clear sight through the centre, stronger
            # studio reflections at grazing angles, no opaque dome shadow.
            bs.inputs['Base Color'].default_value=(.968,.98,1,1)
            bs.inputs['Metallic'].default_value=1
            bs.inputs['Roughness'].default_value=.055
            bs.location=(-320,-200)
            tr=nodes.new('ShaderNodeBsdfTransparent')
            tr.location=(-330,60)
            fs=nodes.new('ShaderNodeFresnel')
            fs.inputs['IOR'].default_value=1.24
            fs.location=(-605,310)
            mix=nodes.new('ShaderNodeMixShader')
            mix.location=(75,65)
            link(fs.outputs[0],mix.inputs[0])
            link(tr.outputs[0],mix.inputs[1])
            link(bs.outputs[0],mix.inputs[2])
            link(mix.outputs[0],out.inputs[0])
            material.diffuse_color=(.81,.93,1,.07)
    for grp,origin,objs in groups():
        coll=bpy.data.collections.new(grp)
        scene.collection.children.link(coll)
        control=bpy.data.objects.new(grp,None)
        coll.objects.link(control)
        control.location=origin.tolist()
        control.empty_display_type='PLAIN_AXES'
        control.empty_display_size=.22
        for name,m,p,n,u,f in objs:
            pivot=.5*(p.max(0)+p.min(0))
            data=bpy.data.meshes.new(name)
            data.from_pydata((p-pivot).tolist(),[],f.tolist())
            data.update()
            data.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=np.bool_))
            if mats[m][3]:
                layer=data.uv_layers.new(name='Artwork')
                layer.uv.foreach_set('vector',np.ascontiguousarray(u[f.ravel()],dtype=np.float32).ravel())
            data.normals_split_custom_set_from_vertices(n.tolist())
            data.materials.append(library[m])
            ob=bpy.data.objects.new(name,data)
            coll.objects.link(ob)
            ob.parent=control
            ob.location=(pivot-origin).tolist()
            if m==glass:
                ob.visible_shadow=False
                ob.display_type='WIRE'
                ob.show_wire=False
                ob.hide_select=True
    studio=bpy.data.collections.new('10  Portrait studio')
    scene.collection.children.link(studio)
    def place(obj,pos,aim):
        studio.objects.link(obj)
        obj.location=pos
        obj.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    target=(0,0,4.643)
    cam=bpy.data.cameras.new('Front • orthographic')
    cam.type='ORTHO'
    cam.ortho_scale=12.54
    cam.clip_end=200
    camera=bpy.data.objects.new('Product portrait',cam)
    place(camera,(0,-24,4.643+24*.258199),target)
    scene.camera=camera
    def light(label,pos,size,height,power,tint):
        lamp=bpy.data.lights.new(label,'AREA')
        lamp.energy=power
        lamp.color=tint
        lamp.shape='RECTANGLE'
        lamp.size=size
        lamp.size_y=height
        ob=bpy.data.objects.new(label,lamp)
        place(ob,pos,(0,0,4.1))
    light('Key • silk',(-7,-7,13),6,8,1050,(1,.925,.86))
    light('Fill • cool',(7,-5,10),5,7,685,(.88,.925,1))
    light('Crown • warm',(-2,4,13),5,4,875,(1,.94,.86))
    light('Strip • left',(-7,5,7),.63,6,260,(1,.98,.97))
    light('Strip • right',(7,5.5,7),.68,6,240,(.94,.975,1))
    if bpy.context.window is not None:
        bpy.context.view_layer.update()
        for area in bpy.context.window.screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=6
                space.overlay.show_overlays=False
                space.shading.type='SOLID'
                space.shading.color_type='MATERIAL'
    scene['Notes']='Use F12 for the glass and printed paper. The dome is wireframe in solid view. Move a parent empty to reposition a group.'
    return scene

if __name__=='__main__':
    if bpy is not None:
        build_blender()
        args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
        if '--save' in args:
            dest=os.path.abspath(args[args.index('--save')+1])
            if os.path.exists(dest): raise FileExistsError(dest)
            bpy.ops.wm.save_as_mainfile(filepath=dest,compress=True)
    else:
        dest=Path(__file__).resolve().with_suffix('.glb')
        write_glb(dest)
        print('Wrote',dest)

