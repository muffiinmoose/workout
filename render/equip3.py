import bpy, math
from mathutils import Vector, Matrix
from equip import cyl, box, tube, joinobs, _bake, link, setmat
from scene import mat
def mats3(mm):
    mm.setdefault('band',mat('band',(0.08,0.42,0.18),0.55)); mm.setdefault('pad',mat('pad',(0.03,0.03,0.035),0.45))
    mm.setdefault('iron',mat('iron',(0.06,0.065,0.07),0.4,0.7)); return mm
def flat_bench(mm,center=(0,0,0),length=1.2,height=0.44,rot=0.0):
    mats3(mm);P=[];c=Vector(center)
    pad=box('fb_pad',(0.30,length,0.09),mm['pad'],0.03); pad.location=(0,0,height-0.045); P.append(pad)
    fr=box('fb_frame',(0.08,length-0.16,0.06),mm['iron'],0.01); fr.location=(0,0,height-0.12); P.append(fr)
    for y in (-(length/2-0.14),(length/2-0.14)):
        l=box('fb_leg',(0.07,0.07,height-0.12),mm['iron'],0.01); l.location=(0,y,(height-0.12)/2); P.append(l)
        f=box('fb_foot',(0.42,0.07,0.05),mm['iron'],0.01); f.location=(0,y,0.025); P.append(f)
    _bake(P); ob=joinobs('fbench',P); ob.rotation_euler=(0,0,rot); ob.location=c; return ob
def rack(mm,y=0.0,width=1.2,hook=1.1,depth=0.6,height=2.1):
    mats3(mm);P=[]
    for sx in (-1,1):
        for dy in (0,depth):
            u=box('rk_up',(0.075,0.075,height),mm['iron'],0.008); u.location=(sx*width/2,y+dy,height/2); P.append(u)
        b=box('rk_base',(0.08,depth+0.3,0.06),mm['iron'],0.008); b.location=(sx*width/2,y+depth/2,0.03); P.append(b)
        j=box('rk_hook',(0.08,0.14,0.05),mm['steel'],0.008); j.location=(sx*width/2,y-0.07,hook); P.append(j)
        lip=box('rk_lip',(0.08,0.025,0.07),mm['steel'],0.005); lip.location=(sx*width/2,y-0.13,hook+0.04); P.append(lip)
    for dy in (0,depth):
        t=box('rk_top',(width+0.075,0.075,0.075),mm['iron'],0.008); t.location=(0,y+dy,height-0.02); P.append(t)
    _bake(P); return joinobs('rack',P)
def oly_bar(name,mm,L=2.2,plates=1):
    """Olympic bar with 45 lb plates, bar along local X"""
    mats3(mm);P=[]
    b=cyl(name+'_bar',0.0145,1.31,mm['chrome'],24); b.rotation_euler=(0,math.pi/2,0); P.append(b)
    for s in (-1,1):
        sl=cyl(name+'_sl',0.025,0.42,mm['chrome'],24); sl.rotation_euler=(0,math.pi/2,0); sl.location=(s*(0.655+0.21+0.03),0,0); P.append(sl)
        col=cyl(name+'_c',0.035,0.03,mm['chrome'],24); col.rotation_euler=(0,math.pi/2,0); col.location=(s*0.67,0,0); P.append(col)
        for k in range(plates):
            pl=cyl(name+'_pl',0.225,0.055,mm['rubber'],48); pl.rotation_euler=(0,math.pi/2,0); pl.location=(s*(0.72+k*0.06),0,0); P.append(pl)
            hub=cyl(name+'_hub',0.06,0.06,mm['iron'],24); hub.rotation_euler=(0,math.pi/2,0); hub.location=(s*(0.72+k*0.06),0,0); P.append(hub)
    _bake(P); return joinobs(name,P)
class Band:
    """elastic band as a tube; set() rebuilds the path"""
    def __init__(s,mm,closed=False,r=0.008):
        mats3(mm); s.closed=closed
        s.o=tube('band',[(0,0,0),(0,0,0.1),(0,0,0.2),(0,0,0.3)],r,mm['band'],closed)
        s.o.data.bevel_depth=r; s.o.data.bevel_resolution=3
    def set(s,pts):
        cu=s.o.data; sp=cu.splines[0]
        n=len(pts)
        if len(sp.points)!=n:
            cu.splines.clear(); sp=cu.splines.new('NURBS'); sp.points.add(n-1); sp.order_u=3; sp.use_cyclic_u=s.closed; sp.use_endpoint_u=not s.closed
        for p,c in zip(sp.points,pts): p.co=(*c,1)
def sag(a,b,amt=0.04,n=9,dirv=(0,0,-1)):
    a=Vector(a);b=Vector(b);d=Vector(dirv)
    return [tuple(a.lerp(b,i/(n-1))+d*amt*math.sin(math.pi*i/(n-1))) for i in range(n)]
def stadium(cL,cR,r=0.085,n=10):
    cL=Vector(cL);cR=Vector(cR);d=(cR-cL);d.z=0;d=d.normalized();fw=Vector((0,-1,0));fw=(fw-d*fw.dot(d)).normalized()
    pts=[]
    for i in range(n):
        th=-math.pi/2+math.pi*i/(n-1); pts.append(tuple(cR+(d*math.cos(th)+fw*math.sin(th))*r))
    for i in range(n):
        th=math.pi/2+math.pi*i/(n-1); pts.append(tuple(cL+(d*math.cos(th)+fw*math.sin(th))*r))
    return pts

def pullbar(mm,y,z,width=1.2):
    mats3(mm); b=cyl('pullbar',0.016,width,mm['steel'],24); b.rotation_euler=(0,math.pi/2,0); b.location=(0,y,z); return b
