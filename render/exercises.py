import math
from mathutils import Vector, Matrix
def ease(t): return 0.5-0.5*math.cos(math.pi*t)
def lerp(a,b,t):
    if isinstance(a,(int,float)): return a+(b-a)*t
    r=tuple(x+(y-x)*t for x,y in zip(a,b))
    return Vector(r) if isinstance(a,Vector) or isinstance(b,Vector) else r
def Rx(a): return Matrix.Rotation(a,3,'X')
def Ry(a): return Matrix.Rotation(a,3,'Y')
def Rz(a): return Matrix.Rotation(a,3,'Z')
EX={}
def ex(name): 
    def d(c): EX[name]=c; return c
    return d
# ---------------------------------------------------------------- A1 ruck squat
@ex('a1')
class RuckSquat:
    title='Ruck squat'; prim=['quads','glutes']; sec=['hamstrings','lower_back','abs','calves']
    cam=((2.3,-2.7,1.05),(0.0,0.05,0.88),52); still=((2.2,-2.4,1.0),(0,0.1,0.75),55); still_t=1.0
    def build(s,ctx):
        import ruck; s.r=ruck.build(ctx['mm'])
    def P(s,t,B):
        e=t; toe=math.radians(14)
        feet={S:dict(at=(sg*0.205,-0.0,0.083),fwd=(sg*math.sin(toe),-math.cos(toe),0),up=(0,0,1),pole=(sg*0.45,-1,0.0)) for S,sg in (('L',1),('R',-1))}
        hands={S:dict(space='chest',grip=(sg*0.150,-0.235,1.48),fing=(-sg,0.15,0),palm=(0,1,0),pole=(sg*0.6,0.2,-1),curl=0.95) for S,sg in (('L',1),('R',-1))}
        return dict(pelvis_at=lerp((0,-0.008,1.09),(0,0.215,0.575),e),pelvis_R=Rx(lerp(0.02,0.42,e)),flex=lerp(0.0,0.30,e),
                    neck=lerp(0.0,-0.55,e),foot=feet,hand=hands,clav={'L':(0.05,-0.05),'R':(0.05,-0.05)})
    def update(s,t,T,ctx):
        import ruck; ruck.update(s.r,T)
def stand_feet(B,w=0.17,toe=8):
    t=math.radians(toe)
    return {S:dict(at=(sg*w,-0.01,0.083),fwd=(sg*math.sin(t),-math.cos(t),0),up=(0,0,1),pole=(sg*0.15,-1,0)) for S,sg in (('L',1),('R',-1))}
def thumb_dir(S,fing,palm):
    f=Vector(fing).normalized(); p=Vector(palm); p=(p-f*p.dot(f)).normalized()
    return p.cross(f) if S=='L' else f.cross(p)
class DBMixin:
    def build(s,ctx):
        import equip; s.db={S:equip.dumbbell('db'+S,ctx['mm']) for S in 'LR'}
    def place_db(s,P):
        import equip
        for S in 'LR':
            h=P['hand'][S]; f=Vector(h['fing']).normalized(); p=Vector(h['palm']); p=(p-f*p.dot(f)).normalized()
            t=thumb_dir(S,f,p)
            equip.set_obj(s.db[S],Vector(h['grip']),t,p)
    def update(s,t,T,ctx): s.place_db(s._P)
@ex('a5')
class LateralRaise(DBMixin):
    title='Lateral raise'; prim=['side_delts']; sec=['front_delts','traps']
    cam=((1.1,-3.1,1.55),(0,0,1.2),48); still=((1.0,-2.6,1.7),(0,0,1.35),50); still_t=1.0
    def P(s,t,B):
        hands={}
        for S,sg in (('L',1),('R',-1)):
            g=lerp((sg*0.30,-0.10,0.97),(sg*0.855,-0.10,1.535),t)
            fing=lerp((0,-0.05,-1),(sg,-0.05,-0.12),t); palm=lerp((-sg,0.05,0),(0,0.06,-1),t)
            hands[S]=dict(grip=g,fing=fing,palm=palm,pole=lerp((sg,0.6,0),(0,1,0.25),t),curl=0.9)
        s._P=dict(foot=stand_feet(B),hand=hands,clav={'L':(lerp(0,0.12,t),0),'R':(lerp(0,0.12,t),0)},neck=0.05)
        return s._P
@ex('a6h')
class HammerCurl(DBMixin):
    title='Hammer curl'; prim=['biceps','forearms']; sec=['front_delts']
    cam=((1.9,-2.5,1.35),(0,-0.05,1.15),55); still=((1.5,-2.2,1.45),(0.05,-0.05,1.3),58); still_t=0.75
    def P(s,t,B):
        hands={}
        for S,sg in (('L',1),('R',-1)):
            el=Vector((sg*0.255,0.02,1.335)); ang=lerp(0.12,2.25,t)
            d=Vector((0,-math.sin(ang),-math.cos(ang)))
            g=el+d*0.385
            hands[S]=dict(grip=g,fing=d,palm=(-sg,0,0),pole=(sg*0.2,1,-0.2),curl=0.92)
        s._P=dict(foot=stand_feet(B),hand=hands,neck=0.08)
        return s._P
@ex('b5c')
class Curl(DBMixin):
    title='Dumbbell curl'; prim=['biceps']; sec=['forearms','front_delts']
    cam=((1.9,-2.5,1.35),(0,-0.05,1.15),55); still=((1.2,-2.4,1.45),(0.0,-0.05,1.3),58); still_t=0.75
    def P(s,t,B):
        hands={}
        for S,sg in (('L',1),('R',-1)):
            el=Vector((sg*0.255,0.02,1.335)); ang=lerp(0.12,2.3,t)
            d=Vector((0,-math.sin(ang),-math.cos(ang)))
            g=el+d*0.385+Vector((sg*0.02,0,0))
            palm=Vector((0,-math.cos(ang),math.sin(ang)))   # palm forward at bottom, toward shoulder at top
            palm=Vector(lerp((-sg*0.6,-0.8,0),tuple(palm),min(1,t*1.5)))
            hands[S]=dict(grip=g,fing=d,palm=palm,pole=(sg*0.2,1,-0.2),curl=0.92)
        s._P=dict(foot=stand_feet(B),hand=hands,neck=0.08)
        return s._P
def shoulders(B,P):
    """world shoulder joints for pose P without arms"""
    P2=dict(P); P2['hand']={}; T=B.pose(P2)
    return {S:(T['clavicle.'+S]@B.L[S]['sh']) for S in 'LR'},T
class BFX:
    def bow(s,ctx,**kw):
        import equip2; s.bf=equip2.Xtreme2SE(ctx['mm']); return s.bf
@ex('a2')
class BowflexChestPress(BFX):
    title='Bowflex seated chest press'; prim=['chest']; sec=['triceps','front_delts']
    cam=((1.8,-1.75,1.45),(0,-0.15,1.0),42); still=((1.35,-1.45,1.5),(0,-0.1,1.05),44); still_t=0.6
    def build(s,ctx):
        import equip2; s.bow(ctx); s.h=[equip2.Stirrup('h%d'%i,ctx['mm']) for i in range(2)]; s.c=[equip2.Cable('c%d'%i,ctx['mm']['rubber']) for i in range(2)]
    def P(s,t,B):
        feet={S:dict(at=(sg*0.24,-0.60,0.083),fwd=(sg*0.2,-1,0),up=(0,0,1),pole=(sg*0.25,-1,0.4)) for S,sg in (('L',1),('R',-1))}
        P=dict(pelvis_at=(0,-0.05,0.645),pelvis_R=Rx(-0.10),flex=-0.02,foot=feet,neck=0.1,clav={'L':(0,lerp(0.12,-0.12,t)),'R':(0,lerp(0.12,-0.12,t))})
        sh,_=shoulders(B,P); hands={}
        for S,sg in (('L',1),('R',-1)):
            g=lerp(sh[S]+Vector((sg*0.13,-0.21,-0.07)),sh[S]+Vector((-sg*0.06,-0.64,-0.06)),t)
            hands[S]=dict(grip=g,fing=lerp((-sg*0.45,-1,0.08),(-sg*0.12,-1,0.02),t),palm=(-sg*0.35,0,-1),pole=(sg,0.5,-0.5),curl=0.9)
        P['hand']=hands; s._P=P; s.t=t; return P
    def update(s,t,T,ctx):
        for i,(S,sg) in enumerate((('L',1),('R',-1))):
            h=s._P['hand'][S]; pul=s.bf.mid[sg]
            f=Vector(h['fing']).normalized(); p=Vector(h['palm']); p=(p-f*p.dot(f)).normalized(); ax=thumb_dir(S,f,p)
            s.h[i].set(h['grip'],ax,(pul-Vector(h['grip'])).normalized()); s.c[i].set(s.h[i].ring(),pul)
        s.bf.bend(0.25+0.45*s.t)
@ex('a3')
class BowflexRow(BFX):
    title='Bowflex seated row'; prim=['lats','mid_back']; sec=['biceps','rear_delts']
    cam=((2.35,-0.75,1.35),(0,-0.3,0.85),42); still=((1.7,-1.5,1.45),(0,-0.25,0.92),44); still_t=1.0
    def build(s,ctx):
        import equip2; s.bow(ctx); s.h=[equip2.Stirrup('h%d'%i,ctx['mm']) for i in range(2)]; s.c=[equip2.Cable('c%d'%i,ctx['mm']['rubber']) for i in range(2)]
    def P(s,t,B):
        feet={S:dict(at=(sg*0.27,-0.70,0.083),fwd=(sg*0.15,-1,0.1),up=(0,0,1),pole=(sg*0.4,-1,0.6)) for S,sg in (('L',1),('R',-1))}
        P=dict(pelvis_at=(0,-0.08,0.645),pelvis_R=Rx(lerp(0.22,-0.04,t)),flex=lerp(0.28,-0.04,t),foot=feet,neck=lerp(-0.2,0.05,t),
               clav={'L':(0,lerp(-0.18,0.22,t)),'R':(0,lerp(-0.18,0.22,t))})
        sh,_=shoulders(B,P); hands={}
        for S,sg in (('L',1),('R',-1)):
            g=lerp(sh[S]+Vector((sg*0.04,-0.60,-0.30)),Vector((sg*0.19,-0.25,0.97)),t)
            hands[S]=dict(grip=g,fing=lerp((sg*0.1,-1,-0.35),(-sg*0.1,-1,0),t),palm=(-sg,0,0),pole=(sg*0.25,1,-0.6),curl=0.92)
        P['hand']=hands; s._P=P; s.t=t; return P
    def update(s,t,T,ctx):
        for i,(S,sg) in enumerate((('L',1),('R',-1))):
            h=s._P['hand'][S]; pul=s.bf.low[sg]
            f=Vector(h['fing']).normalized(); p=Vector(h['palm']); p=(p-f*p.dot(f)).normalized(); ax=thumb_dir(S,f,p)
            s.h[i].set(h['grip'],ax,(pul-Vector(h['grip'])).normalized()); s.c[i].set(s.h[i].ring(),pul)
        s.bf.bend(0.25+0.45*s.t)
@ex('a4')
class RuckPushup:
    title='Push-up with ruck'; prim=['chest']; sec=['triceps','front_delts','abs']
    cam=((1.75,-2.0,0.95),(0,-0.45,0.35),42); still=((1.5,-1.9,1.1),(0,-0.5,0.4),45); still_t=0.0
    def build(s,ctx):
        import ruck, equip2; s.r=ruck.build(ctx['mm']); equip2.mat_floor(ctx['mm'],(0,-0.25,0))
    def P(s,t,B):
        A=Vector((0,0.55,0.13)); sh_z=lerp(0.665,0.25,t); L=1.54
        th=math.asin((sh_z-0.13)/L); d=Vector((0,-math.cos(th),math.sin(th)))
        R=Rx(math.pi/2-th); root=A+d*1.026
        feet={S:dict(at=(sg*0.12,0.55,0.13),fwd=(0,-0.55,-1),up=(0,1,-0.55),pole=(0,0,-1),toe=1.25) for S,sg in (('L',1),('R',-1))}
        hands={S:dict(grip=(sg*0.31,-0.93,0.036),fing=(-sg*0.15,-1,0),palm=(0,0,-1),pole=(sg*0.7,1,0.6),curl=0.05,thumb=0.0) for S,sg in (('L',1),('R',-1))}
        return dict(pelvis_R=R,pelvis_at=root,foot=feet,hand=hands,neck=lerp(-0.25,-0.35,t),clav={'L':(0,lerp(-0.12,0.15,t)),'R':(0,lerp(-0.12,0.15,t))})
    def update(s,t,T,ctx):
        import ruck; ruck.update(s.r,T)
@ex('a6t')
class OHTriceps(DBMixin):
    title='Overhead triceps extension'; prim=['triceps']; sec=['forearms']
    cam=((3.0,0.8,1.4),(0,0.05,1.2),33); still=((1.9,2.0,1.85),(0,0.05,1.55),38); still_t=0.35
    def build(s,ctx):
        import equip; s.d=equip.dumbbell('db',ctx['mm'],0.068,0.09,0.14)
    def P(s,t,B):
        P=dict(foot=stand_feet(B),clav={'L':(0.28,0),'R':(0.28,0)},neck=0.05)
        sh,_=shoulders(B,P)
        al=lerp(2.45,0.12,t)   # forearm angle from vertical (behind head)
        d=Vector((0,math.sin(al),math.cos(al)))
        em=(sh['L']+sh['R'])/2+Vector((0,-0.04,0.30))
        c=em+d*0.40; s.c=c; s.d_=d
        fng=Vector((0,-math.cos(al),math.sin(al)))
        hands={'L':dict(grip=c+d*0.03+Vector((0.012,0,0)),fing=fng,palm=(-1,0,0),pole=(0.25,-1,0.6),curl=0.95),
               'R':dict(grip=c-d*0.04+Vector((-0.012,0,0)),fing=fng,palm=(1,0,0),pole=(-0.25,-1,0.6),curl=0.95)}
        P['hand']=hands; return P
    def update(s,t,T,ctx):
        import equip; equip.set_obj(s.d,s.c,s.d_,(1,0,0))
@ex('a7')
class TRXPlank:
    title='TRX plank'; prim=['abs']; sec=['obliques','front_delts','quads']
    cam=((1.9,-1.9,0.42),(0,-0.05,0.38),38); still=((1.6,-1.7,0.30),(0,-0.15,0.36),40); still_t=0.5
    orbit=0.45
    def build(s,ctx):
        import equip2; equip2.mat_floor(ctx['mm'],(0,-0.35,0)); s.trx=equip2.TRX(ctx['mm'],(0,0.95,2.9))
    def P(s,t,B):
        A=Vector((0,0.78,0.47)); shz=0.39; L=1.54
        th=math.asin((shz-A.z)/L); d=Vector((0,-math.cos(th),math.sin(th)))
        br=0.006*math.sin(t*math.pi*2)
        R=Rx(math.pi/2-th); root=A+d*1.026+Vector((0,0,br))
        feet={S:dict(at=(sg*0.10,0.78,0.47),fwd=(0,0.35,-1),up=(0,-1,-0.35),pole=(0,0,-1)) for S,sg in (('L',1),('R',-1))}
        hands={S:dict(grip=(sg*0.07,-1.10,0.05),fing=(-sg*0.35,-1,0),palm=(-sg*0.6,0,-1),pole=(sg*0.15,0.3,-1),curl=0.85) for S,sg in (('L',1),('R',-1))}
        return dict(pelvis_R=R,pelvis_at=root,foot=feet,hand=hands,neck=-0.15,clav={'L':(0,-0.12),'R':(0,-0.12)})
    def update(s,t,T,ctx):
        g=[Vector((0.10,0.835,0.60)),Vector((-0.10,0.835,0.60))]
        s.trx.set(g,[(1,0,0),(1,0,0)],0.5)
@ex('b1')
class RDL(DBMixin):
    title='Dumbbell Romanian deadlift'; prim=['hamstrings','glutes']; sec=['lower_back','forearms']
    cam=((2.7,1.15,1.1),(0,0.0,0.85),44); still=((2.0,1.9,1.25),(0,0.1,0.85),45); still_t=1.0
    def P(s,t,B):
        P=dict(pelvis_at=lerp((0,-0.008,1.10),(0,0.20,1.02),t),pelvis_R=Rx(lerp(0.0,1.18,t)),flex=lerp(0,0.12,t),neck=lerp(0.05,-0.55,t),
               foot={S:dict(at=(sg*0.13,-0.01,0.083),fwd=(sg*0.08,-1,0),up=(0,0,1),pole=(sg*0.1,-1,0)) for S,sg in (('L',1),('R',-1))},
               clav={'L':(-0.05,-0.05),'R':(-0.05,-0.05)})
        hands={S:dict(hang=0.70,hang_dir=lerp((-sg*0.16,-0.32,-1),(-sg*0.08,-0.02,-1),t),fing=(0,0,-1),palm=(0,1,0),pole=(sg,0.5,0),curl=0.92) for S,sg in (('L',1),('R',-1))}
        P['hand']=hands; s._P=P; return P
    def update(s,t,T,ctx):
        import equip
        for S in 'LR':
            L=s.B.L[S] if hasattr(s,'B') else None
        Bd=bpy_body()
        for S in 'LR':
            Tw=T['wrist.'+S]; g=Tw@Bd.L[S]['grip']; R3=Tw.to_3x3()
            p=R3@Bd.L[S]['palm']; f=R3@Bd.L[S]['yh']; ax=thumb_dir(S,f,p)
            equip.set_obj(s.db[S],g,ax,p)
_BODY=[None]
def bpy_body():
    return _BODY[0]
@ex('b2')
class SeatedPress(DBMixin):
    title='Seated dumbbell overhead press'; prim=['front_delts','side_delts']; sec=['triceps','traps']
    cam=((1.7,-2.3,1.35),(0,0.05,1.12),46); still=((1.3,-2.0,1.5),(0,0.05,1.25),48); still_t=0.0
    def build(s,ctx):
        DBMixin.build(s,ctx); import equip2; equip2.utility_bench(ctx['mm'])
    def P(s,t,B):
        feet={S:dict(at=(sg*0.27,-0.50,0.083),fwd=(sg*0.25,-1,0),up=(0,0,1),pole=(sg*0.3,-1,0.3)) for S,sg in (('L',1),('R',-1))}
        P=dict(pelvis_at=(0,0.05,0.595),pelvis_R=Rx(-0.08),flex=-0.04,foot=feet,neck=0.02,clav={'L':(lerp(0.05,0.22,t),0),'R':(lerp(0.05,0.22,t),0)})
        sh,_=shoulders(B,P); hands={}
        for S,sg in (('L',1),('R',-1)):
            g=lerp(sh[S]+Vector((sg*0.20,-0.07,0.15)),sh[S]+Vector((-sg*0.05,-0.02,0.66)),t)
            hands[S]=dict(grip=g,fing=(0,-0.05,1),palm=(0,-1,0.0),pole=(sg,0.15,-0.5),curl=0.92)
        P['hand']=hands; s._P=P; return P
@ex('b3')
class LatPulldown(BFX):
    title='Bowflex lat pulldown'; prim=['lats']; sec=['biceps','mid_back','rear_delts']
    cam=((1.75,-1.75,1.6),(0,-0.1,1.3),42); still=((1.3,-1.5,1.6),(0,-0.1,1.25),44); still_t=1.0
    def build(s,ctx):
        import equip2; s.bow(ctx); s.bar=equip2.LatBar2(ctx['mm']); s.c=[equip2.Cable('c%d'%i,ctx['mm']['rubber']) for i in range(2)]
    def P(s,t,B):
        feet={S:dict(at=(sg*0.25,-0.60,0.083),fwd=(sg*0.15,-1,0),up=(0,0,1),pole=(sg*0.3,-1,0.2)) for S,sg in (('L',1),('R',-1))}
        P=dict(pelvis_at=(0,-0.05,0.645),pelvis_R=Rx(lerp(-0.06,-0.14,t)),flex=lerp(-0.02,-0.06,t),neck=lerp(-0.25,-0.05,t),foot=feet,
               clav={'L':(lerp(0.3,-0.05,t),lerp(0,0.15,t)),'R':(lerp(0.3,-0.05,t),lerp(0,0.15,t))})
        sh,_=shoulders(B,P)
        mid=(sh['L']+sh['R'])/2
        s.bc=Vector((0,lerp(mid.y-0.02,mid.y-0.27,t),lerp(mid.z+0.66,mid.z+0.14,t)))
        hands={}
        for S,sg in (('L',1),('R',-1)):
            g=s.bc+Vector((sg*0.545,0,-0.075))
            hands[S]=dict(grip=g,fing=lerp((sg*0.35,-0.05,1),(sg*0.5,-0.3,1),t),palm=(0,-1,0),pole=(sg,0.3,-0.6),curl=0.92)
        P['hand']=hands; s.t=t; return P
    def update(s,t,T,ctx):
        s.bar.set(s.bc)
        for i,sx in enumerate((1,-1)): s.c[i].set(s.bar.ring(sx),s.bf.top[sx])
        s.bf.bend(0.25+0.45*s.t)
@ex('b4')
class TRXRow:
    title='TRX row'; prim=['mid_back','lats']; sec=['biceps','rear_delts']
    cam=((2.9,1.95,1.4),(0,0.12,1.0),40); still=((1.9,1.9,1.5),(0,0.1,1.05),42); still_t=1.0
    def build(s,ctx):
        import equip2; s.trx=equip2.TRX(ctx['mm'],(0,-1.35,2.75))
    def P(s,t,B):
        th=lerp(0.62,0.30,t); R=Rx(-th)
        A=Vector((0,0.30,0.083)); rest_root=Vector((0,-0.008,1.109)); rest_an=Vector((0,-0.013,0.083))
        root=A+R@(rest_root-rest_an)
        feet={S:dict(at=(sg*0.14,0.30,0.083),fwd=(sg*0.1,-1,0.0),up=(0,0,1),pole=(sg*0.1,-1,0)) for S,sg in (('L',1),('R',-1))}
        P=dict(pelvis_R=R,pelvis_at=root,foot=feet,neck=-0.05,clav={'L':(0,lerp(-0.15,0.22,t)),'R':(0,lerp(-0.15,0.22,t))})
        sh,_=shoulders(B,P); hands={}; s.g=[]
        anc=Vector((0,-1.35,2.75))
        for S,sg in (('L',1),('R',-1)):
            d=(anc-sh[S]).normalized()
            g=lerp(sh[S]+d*0.665+Vector((-sg*0.06,0,0)),sh[S]+d*0.25+Vector((sg*0.06,0,-0.08)),t)
            hands[S]=dict(grip=g,fing=d,palm=(-sg,0,0),pole=(sg*0.35,1,-0.4),curl=0.92); s.g.append(g)
        P['hand']=hands; s._P=P; return P
    def update(s,t,T,ctx):
        ax=[]
        for S,sg in (('L',1),('R',-1)):
            h=s._P['hand'][S]; f=Vector(h['fing']).normalized(); p=Vector(h['palm']); p=(p-f*p.dot(f)).normalized(); ax.append(thumb_dir(S,f,p))
        s.trx.set(s.g,ax,0.45)
@ex('b5t')
class Pushdown(BFX):
    title='Triceps pushdown'; prim=['triceps']; sec=['forearms']
    cam=((1.7,-2.05,1.6),(0,-0.45,1.2),44); still=((1.55,-2.0,1.75),(0,-0.5,1.25),44); still_t=1.0
    def build(s,ctx):
        import equip2; s.bow(ctx); s.bar=equip2.LatBar2(ctx['mm']); s.c=[equip2.Cable('c%d'%i,ctx['mm']['rubber']) for i in range(2)]
    def P(s,t,B):
        R=Rz(math.pi)@Rx(0.16)
        feet={S:dict(at=(-sg*0.16,-0.74,0.083),fwd=(-sg*0.08,1,0),up=(0,0,1),pole=(-sg*0.1,1,0)) for S,sg in (('L',1),('R',-1))}
        P=dict(pelvis_at=(0,-0.75,1.095),pelvis_R=R,flex=0.12,neck=0.1,foot=feet,clav={'L':(-0.05,0.05),'R':(-0.05,0.05)})
        sh,_=shoulders(B,P); hands={}
        ph=lerp(1.55,0.12,t); s.t=t; gs=[]
        for S,sg in (('L',1),('R',-1)):
            el=sh[S]+Vector((sg*0.03,0.08,-0.29))
            d=Vector((0,math.sin(ph),-math.cos(ph)))
            g=el+d*0.37; g.x=-sg*0.11; gs.append(g)
            palm=Vector((0,-math.cos(ph),-math.sin(ph)))
            hands[S]=dict(grip=g,fing=d,palm=palm,pole=(-sg*0.15,-1,-0.3),curl=0.92)
        s.bc=(gs[0]+gs[1])/2
        P['hand']=hands; return P
    def update(s,t,T,ctx):
        s.bar.set(s.bc)
        for i,sx in enumerate((1,-1)): s.c[i].set(s.bar.ring(sx),s.bf.top[sx])
        s.bf.bend(0.25+0.4*s.t)
@ex('b7')
class ReverseCrunch:
    title='Reverse crunch'; prim=['abs']; sec=['obliques']
    cam=((2.4,-0.7,1.4),(0,0.0,0.32),38); still=((1.5,-0.5,1.55),(0,0.08,0.32),42); still_t=1.0
    def build(s,ctx):
        import equip2; equip2.mat_floor(ctx['mm'],(0,0.1,0))
    def P(s,t,B):
        g=lerp(0.0,0.75,t)
        R=Rx(-math.pi/2-g); root=Vector((0,0.0+0.03*t,0.118+0.05*t))
        hip=Vector((0.121,0.004,1.102))
        feet={}
        for S,sg in (('L',1),('R',-1)):
            kn=Vector((sg*0.13,-0.51,1.10)); an=kn+Vector((0,0.13,-0.495))
            feet[S]=dict(space='pelvis',at=an,fwd=(0,-1,-0.2),up=(0,0.2,1),pole=(0,-1,0))
        hands={S:dict(grip=(sg*0.27,-0.02,0.032),fing=(sg*0.1,-1,0),palm=(0,0,-1),pole=(sg,0,0.2),curl=0.04,thumb=0.0) for S,sg in (('L',1),('R',-1))}
        return dict(pelvis_R=R,pelvis_at=root,flex=g*1.05,flex_dist=[0.4,0.3,0.18,0.08,0.04],neck=0.25-0.1*t,foot=feet,hand=hands)
    def update(s,t,T,ctx): pass
import exercises2
import exercises3, exercises4
