import bpy, math
from mathutils import Vector, Matrix
from equip import cyl, box, tube, link, setmat, place_between, set_obj, curve_strap
from scene import mat
def group(name):
    e=bpy.data.objects.new(name,None); link(e); return e
def parent(objs,e):
    bpy.context.view_layer.update()
    for o in objs:
        mw=o.matrix_world.copy(); o.parent=e; o.matrix_world=mw
class Cable:
    def __init__(s,name,m,r=0.0035):
        s.o=cyl(name,r,1.0,m,10,base=True)
    def set(s,p0,p1): place_between(s.o,p0,p1)
class Stirrup:
    """nylon stirrup handle: grip along local X (centre = origin), ring along +Z"""
    def __init__(s,name,mm):
        parts=[]
        g=cyl(name+'g',0.019,0.125,mm['grip'],20); g.rotation_euler=(0,math.pi/2,0); parts.append(g)
        for sx in (-1,1):
            parts.append(tube(name+'s',[(sx*0.07,0,0),(sx*0.065,0,0.04),(sx*0.02,0,0.085)],0.007,mm['strap']))
        r=bpy.data.objects.new(name+'r',None)
        ring=cyl(name+'ring',0.012,0.012,mm['steel'],16); ring.location=(0,0,0.095); parts.append(ring)
        s.parts=parts; s.e=group(name); parent(parts,s.e)
    def set(s,grip,axis,up):
        set_obj(s.e,grip,axis,Vector(up).cross(Vector(axis)))  # local X=axis, local Z≈up
        # ensure Z = up direction
        x=Vector(axis).normalized(); z=Vector(up); z=(z-x*z.dot(x)).normalized(); y=z.cross(x)
        R=Matrix((x,y,z)).transposed(); s.e.matrix_world=Matrix.LocRotScale(Vector(grip),R.to_quaternion(),Vector((1,1,1)))
    def ring(s): return s.e.matrix_world@Vector((0,0,0.1))
class Bowflex:
    def __init__(s,mm,bend_dir=(0,-1,0),seat_y=0.40,backrest=True):
        F=mm['frame']; P=[]
        def b(name,size,loc,m=F,bev=0.008):
            o=box(name,size,m,bev); o.location=loc; P.append(o); return o
        b('rail',(0.10,1.70,0.07),(0,0.23,0.035)); b('xf',(0.56,0.07,0.05),(0,-0.60,0.025)); b('xr',(0.62,0.09,0.05),(0,1.06,0.025))
        sy=s.seat_y=seat_y
        b('carriage',(0.16,0.22,0.06),(0,sy,0.10)); b('spost',(0.06,0.06,0.33),(0,sy,0.28))
        b('seat',(0.36,0.34,0.08),(0,sy,0.475),mm['vinyl'],0.032)
        if backrest:
            import math as _m
            b('bpost',(0.05,0.05,0.62),(0,sy+0.20,0.66),F,0.008).rotation_euler=(_m.radians(-8),0,0)
            b('back',(0.30,0.065,0.56),(0,sy+0.165,0.86),mm['vinyl'],0.03).rotation_euler=(_m.radians(-8),0,0)
        b('tower',(0.085,0.085,1.95),(0,1.06,0.975)); b('arm',(0.07,0.50,0.07),(0,0.84,1.93))
        b('pbox',(0.05,0.12,0.12),(0,0.62,1.88))
        w=cyl('pulley',0.045,0.022,mm['steel'],24); w.rotation_euler=(0,math.pi/2,0); w.location=(0,0.62,1.86); P.append(w)
        s.top=Vector((0,0.62,1.815))
        # low side pulleys (bench press) and front pulleys (row)
        s.side={}; s.front={}
        for sx in (-1,1):
            b('cparm',(0.06,0.06,1.0),(sx*0.36,0.86,0.62)); b('cpx',(0.38,0.06,0.06),(sx*0.19,0.86,1.12))
            w=cyl('pl',0.04,0.02,mm['steel'],20); w.rotation_euler=(0,math.pi/2,0); w.location=(sx*0.36,0.82,1.16); P.append(w)
            s.side[sx]=Vector((sx*0.36,0.80,1.15))
            w=cyl('pf',0.035,0.02,mm['steel'],20); w.rotation_euler=(0,math.pi/2,0); w.location=(sx*0.12,-0.60,0.12); P.append(w)
            b('pfh',(0.04,0.06,0.10),(sx*0.12,-0.60,0.07))
            s.front[sx]=Vector((sx*0.12,-0.63,0.15))
        b('footplate',(0.42,0.04,0.22),(0,-0.54,0.16),mm['rubber'],0.01)
        # power rods
        s.rods=[]
        for i,x in enumerate((-0.11,-0.065,-0.022,0.022,0.065,0.11)):
            y=1.17+(0.03 if i%2 else 0)
            r=tube('rod',[(x,y,0.07),(x,y,0.6),(x,y,1.15),(x,y,1.72)],0.0115,mm['rubber']); P.append(r); s.rods.append((r,x,y))
            c=cyl('cap',0.019,0.04,mm['steel'],16); c.location=(x,y,1.74); P.append(c); s.rods.append((c,x,y))
        b('rodbase',(0.32,0.12,0.1),(0,1.18,0.05))
        s.bend_dir=Vector(bend_dir); s.parts=P
    def bend(s,a):
        for o,x,y in s.rods:
            if o.type=='CURVE':
                sp=o.data.splines[0]
                for k,p in enumerate(sp.points):
                    z=p.co[2]; f=(z/1.72)**2
                    p.co=(x,y-a*0.22*f,z-a*0.02*f,1)
            else:
                o.location=(x,y-a*0.22,1.74-a*0.02)
class LatBar:
    def __init__(s,mm,L=1.0):
        P=[]
        b=cyl('lbar',0.014,L,mm['chrome'],16); b.rotation_euler=(0,math.pi/2,0); P.append(b)
        for sx in (-1,1):
            g=cyl('lg',0.019,0.16,mm['rubber'],16); g.rotation_euler=(0,math.pi/2,0); g.location=(sx*(L/2-0.11),0,0); P.append(g)
        r=cyl('lr',0.012,0.012,mm['steel'],16); r.location=(0,0,0.03); P.append(r)
        s.e=group('latbar'); parent(P,s.e)
    def set(s,center,up=(0,0,1)):
        s.e.matrix_world=Matrix.Translation(Vector(center))
    def ring(s): return s.e.matrix_world@Vector((0,0,0.035))
class TRX:
    def __init__(s,mm,anchor):
        s.anchor=Vector(anchor); s.main=curve_strap('trxm',[(0,0,0),(0,0,1)],mm['strap'],0.038,0.004)
        s.arms=[curve_strap('trxa',[(0,0,0),(0,0,1)],mm['strap'],0.026,0.004) for _ in range(2)]
        s.h=[Stirrup('trxh%d'%i,mm) for i in range(2)]
        s.cradle=[]
        for i in range(2):
            c=tube('cr',[(-0.065,0,0),(-0.06,0,-0.09),(0,0,-0.12),(0.06,0,-0.09),(0.065,0,0)],0.006,mm['strap']); c.parent=s.h[i].e; s.cradle.append(c)
        lk=box('trxlock',(0.05,0.03,0.08),mm['grip'],0.006); s.lock=lk
    def setline(s,ob,a,b):
        sp=ob.data.splines[0]; sp.points[0].co=(*a,1); sp.points[1].co=(*b,1)
    def set(s,grips,axes,split_frac=0.55):
        for i in range(2):
            up=(s.anchor-Vector(grips[i])).normalized()
            s.h[i].set(grips[i],axes[i],up)
        bpy.context.view_layer.update()
        r=[h.ring() for h in s.h]
        mid=(r[0]+r[1])/2; split=s.anchor+(mid-s.anchor)*split_frac
        s.setline(s.main,s.anchor,split); s.lock.location=split
        for i in range(2): s.setline(s.arms[i],split,s.h[i].ring())
def mat_floor(mm,center=(0,0,0),length=1.85,width=0.66,rot=0):
    o=box('mat',(width,length,0.012),mm['matblue'],0.006); o.location=(center[0],center[1],0.006); o.rotation_euler=(0,0,rot); return o
def utility_bench(mm,loc=(0,0,0)):
    P=[]
    def b(name,size,l,m=mm['frame'],bev=0.008,rot=(0,0,0)):
        o=box(name,size,m,bev); o.location=l; o.rotation_euler=rot; P.append(o); return o
    b('ub_seat',(0.30,0.36,0.07),(0,-0.02,0.46),mm['vinyl'],0.025)
    b('ub_back',(0.27,0.07,0.78),(0,0.24,0.86),mm['vinyl'],0.025,(math.radians(-10),0,0))
    b('ub_rail',(0.07,1.0,0.06),(0,0.1,0.03)); b('ub_post',(0.06,0.06,0.42),(0,-0.02,0.22))
    b('ub_strut',(0.05,0.05,0.62),(0,0.33,0.36),rot=(math.radians(-15),0,0))
    b('ub_xf',(0.42,0.06,0.05),(0,-0.38,0.025)); b('ub_xr',(0.42,0.06,0.05),(0,0.58,0.025))
    e=group('ubench'); parent(P,e); e.location=loc; return e

class Xtreme2SE:
    """Bowflex Xtreme 2 SE. Seat faces -y. Rods stand in a rod box behind the tower and fan out to BOTH sides in a V;
    the cables pull the rod tips down toward pulleys on the rear feet (checked against photos of the machine)."""
    L=1.34; N=5
    def __init__(s,mm,seat=True):
        F=mm['frame']; G=mat('gray',(0.42,0.43,0.45),0.4,0.5); RED=mat('red',(0.62,0.04,0.05),0.45); P=[]; s.mm=mm
        def b(name,size,loc,m=F,bev=0.008,rot=(0,0,0)):
            o=box(name,size,m,bev); o.location=loc; o.rotation_euler=rot; P.append(o); return o
        def pul(loc,r=0.045,ax='y'):
            w=cyl('pl',r,0.024,F,24); w.rotation_euler=(math.pi/2,0,0) if ax=='y' else (0,math.pi/2,0); w.location=loc; P.append(w)
            h=cyl('plh',r*0.35,0.03,mm['steel'],16); h.rotation_euler=w.rotation_euler; h.location=loc; P.append(h)
        # base: platform, spine, front and rear feet
        b('plate',(0.62,0.40,0.045),(0,-0.62,0.0225),mm['rubber'],0.012)
        b('spine',(0.08,1.30,0.06),(0,-0.08,0.045),G); b('front',(0.78,0.06,0.05),(0,-0.40,0.03)); b('rear',(0.80,0.07,0.05),(0,0.50,0.03))
        # tower
        b('post',(0.10,0.13,2.10),(0,0.24,1.06),G); b('posttop',(0.10,0.17,0.09),(0,0.20,2.09),G); b('postbase',(0.26,0.26,0.05),(0,0.26,0.05))
        s.top={}
        P.append(tube('topbar',[(-0.66,0.10,2.02),(-0.4,0.14,2.12),(0,0.20,2.15),(0.4,0.14,2.12),(0.66,0.10,2.02)],0.036,F))
        for sx in (-1,1):
            c=cyl('tcap',0.030,0.04,RED,16); c.rotation_euler=(0,math.pi/2,0); c.location=(sx*0.67,0.10,2.015); P.append(c)
            b('tph',(0.02,0.02,0.10),(sx*0.50,0.10,2.02)); pul((sx*0.50,0.10,1.94),0.05); s.top[sx]=Vector((sx*0.50,0.10,1.89))
        # centre cross bar: grey arms that rise from the tower and turn outward
        s.mid={}
        for sx in (-1,1):
            P.append(tube('arm',[(sx*0.05,0.24,0.62),(sx*0.10,0.23,0.95),(sx*0.13,0.22,1.10),(sx*0.24,0.21,1.13),(sx*0.62,0.20,1.13)],0.028,G))
            c=cyl('acap',0.034,0.05,F,16); c.rotation_euler=(0,math.pi/2,0); c.location=(sx*0.63,0.20,1.13); P.append(c)
            pul((sx*0.50,0.18,1.05),0.045,'x'); b('ph2',(0.03,0.03,0.07),(sx*0.50,0.19,1.09)); s.mid[sx]=Vector((sx*0.50,0.15,1.04))
        # backrest
        b('back',(0.32,0.075,0.66),(0,0.10,0.97),mm['vinyl'],0.035); b('stripe',(0.10,0.012,0.26),(0,0.060,0.82),RED,0.004)
        b('rail',(0.07,0.07,0.42),(0,-0.12,0.27),G)
        if seat:
            b('seat',(0.36,0.38,0.085),(0,-0.14,0.505),mm['vinyl'],0.035)
        else:
            b('railtop',(0.09,0.12,0.03),(0,-0.12,0.485),G)
        # squat pulleys, low on each side of the seat rail
        s.low={}
        for sx in (-1,1):
            b('lph',(0.05,0.08,0.10),(sx*0.30,-0.40,0.08)); pul((sx*0.30,-0.44,0.14),0.045,'x'); s.low[sx]=Vector((sx*0.30,-0.475,0.165))
            pul((sx*0.34,0.50,0.115),0.045); s.__dict__.setdefault('rear',{})[sx]=Vector((sx*0.345,0.50,0.15))
        # power rods: five a side, all in the rod box behind the tower
        b('rodbox',(0.20,0.14,0.12),(0,0.44,0.08),F,0.015)
        s.rods=[]
        for sx in (-1,1):
            for i in range(s.N):
                r=tube('rod',[(0,0,0.1*k) for k in range(9)],0.0105+0.0007*i,mm['rubber']); P.append(r)
                c=cyl('cap',0.0165,0.04,mm['rubber'],16); P.append(c); s.rods.append((r,c,sx,i))
        s.rc={sx:Cable('rc%d'%sx,mm['rubber']) for sx in (-1,1)}; s.fc={}
        s.parts=P; s.bend(0.0)
    def curve(s,sx,i,a):
        th0=0.10+0.02*i; th1=0.16+0.95*a; n=24; x=sx*(0.022+0.013*i); y=0.44+0.012*(i%2); z=0.10; pts=[(x,y,z)]; ds=(s.L-0.02*i)/n
        for k in range(n):
            u=(k+0.5)/n; th=th0+th1*(1-(1-u)**2); x+=sx*math.sin(th)*ds; z+=math.cos(th)*ds; pts.append((x,y,z))
        return pts,th0+th1
    def bend(s,a,used=None):
        """a 0..1: how far the cables are pulled. used: which pulley set the cable runs to ('top','mid','low')"""
        tips={}
        for r,c,sx,i in s.rods:
            pts,th=s.curve(sx,i,a); sp=r.data.splines[0]
            for k,p in enumerate(sp.points): p.co=(*pts[k*3],1)
            c.matrix_world=Matrix.LocRotScale(Vector(pts[-1]),Vector((sx*math.sin(th),0,math.cos(th))).to_track_quat('Z','Y'),Vector((1,1,1)))
            if i==s.N-1: tips[sx]=Vector(pts[-2])
        for sx in (-1,1):
            s.rc[sx].set(tips[sx],s.rear[sx])
            if used:
                if sx not in s.fc: s.fc[sx]=Cable('fc%d'%sx,s.mm['rubber'])
                s.fc[sx].set(s.rear[sx],{'top':s.top,'mid':s.mid,'low':s.low}[used][sx]+Vector((0,0.03,0)))
class LatBar2:
    """bar with angled ends; origin = centre; ends drop down. grip(sx,w) gives grip point"""
    def __init__(s,mm):
        P=[]
        P.append(tube('lb',[(-0.62,0,-0.12),(-0.42,0,0),(0,0,0),(0.42,0,0),(0.62,0,-0.12)],0.015,mm['chrome']))
        for sx in (-1,1):
            g=tube('lbg',[(sx*0.47,0,-0.03),(sx*0.62,0,-0.12)],0.02,mm['rubber']); P.append(g)
            r=cyl('lbr',0.012,0.014,mm['steel'],14); r.location=(sx*0.40,0,0.03); P.append(r)
        s.e=group('latbar2'); parent(P,s.e)
    def set(s,center): s.e.matrix_world=Matrix.Translation(Vector(center))
    def ring(s,sx): return s.e.matrix_world@Vector((sx*0.40,0,0.04))
    def grip(s,sx): return s.e.matrix_world@Vector((sx*0.545,0,-0.075))
