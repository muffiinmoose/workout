# New library moves. Same conventions as exercises.py: figure faces -y, +x is the figure's left.
import math, bpy
from mathutils import Vector, Matrix
from exercises import ex, EX, lerp, ease, Rx, Ry, Rz, stand_feet, thumb_dir, shoulders, _BODY
def nv(*a): v=Vector(a if len(a)==3 else a[0]); return v.normalized()
def gw(S,T,B): return T['wrist.'+S]@B.L[S]['grip']
def hold_db(ob,S,T,B):
    import equip
    Tw=T['wrist.'+S]; g=Tw@B.L[S]['grip']; R3=Tw.to_3x3(); p=R3@B.L[S]['palm']; f=R3@B.L[S]['yh']
    equip.set_obj(ob,g,thumb_dir(S,f,p),p)
def bar_in_hands(bar,T,B,up=(0,0,1)):
    import equip
    gL=gw('L',T,B); gR=gw('R',T,B); equip.set_obj(bar,(gL+gR)/2,gL-gR,up)
def place_kb(kb,center,down):
    """kettlebell origin (handle top) at center, bell toward `down`"""
    z=-nv(down); x=Vector((1,0,0)); x=(x-z*x.dot(z)).normalized(); y=z.cross(x)
    kb.matrix_world=Matrix.LocRotScale(Vector(center),Matrix((x,y,z)).transposed().to_quaternion(),Vector((0.9,0.9,0.9)))
def mball(mm,r=0.11):
    import bmesh, equip
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=16,radius=r)
    me=bpy.data.meshes.new('mball'); bm.to_mesh(me); bm.free(); o=equip.link(bpy.data.objects.new('mball',me)); equip.setmat(o,mm['ball']); equip.smooth(o); return o
def mats(mm):
    from scene import mat
    mm.setdefault('ball',mat('ball',(0.12,0.16,0.30),0.6)); return mm
SIDES=(('L',1),('R',-1))
def squat_feet(w=0.205,toe=14):
    t=math.radians(toe)
    return {S:dict(at=(sg*w,0.0,0.083),fwd=(sg*math.sin(t),-math.cos(t),0),up=(0,0,1),pole=(sg*0.45,-1,0.0)) for S,sg in SIDES}
def squat_hips(e):
    return dict(pelvis_at=lerp((0,-0.008,1.09),(0,0.215,0.575),e),pelvis_R=Rx(lerp(0.02,0.42,e)),flex=lerp(0.0,0.30,e),neck=lerp(0.0,-0.5,e))
def hang(sg,hd,palm,fing=(0,0,-1),pole=None,reach=0.68):
    return dict(hang=reach,hang_dir=hd,fing=fing,palm=palm,pole=pole or (sg*0.25,1,0),curl=0.92)
def hinge_root(B,ang,knee=0.06,back=0.0):
    """pelvis placement for a hip hinge: hips stay over the mid-foot"""
    R=Rx(ang); off=B.H['upperleg01.L']-B.H['spine05']; off=Vector((0,off.y,off.z))
    hip=Vector((0,0.02+back,B.H['upperleg01.L'].z-knee))
    return dict(pelvis_R=R,pelvis_at=hip-R@off)
class DBs:
    def build(s,ctx): import equip; s.db={S:equip.dumbbell('db'+S,ctx['mm']) for S in 'LR'}
    def update(s,t,T,ctx):
        for S in 'LR': hold_db(s.db[S],S,T,_BODY[0])
class BB:
    def build(s,ctx): import equip; s.bar=equip.barbell('bb',ctx['mm'])
    def update(s,t,T,ctx): bar_in_hands(s.bar,T,_BODY[0])
def floor_mat(ctx,c=(0,0,0),**k): import equip2; equip2.mat_floor(ctx['mm'],c,**k)
CAM_SQ=((2.3,-2.7,1.05),(0.0,0.05,0.85),52)

# ---------------------------------------------------------------- lower body
@ex('x_goblet')
class GobletSquat:
    title='Kettlebell goblet squat'; prim=['quads','glutes']; sec=['hamstrings','abs','front_delts']
    cam=CAM_SQ; still=((2.2,-2.4,1.0),(0,0.1,0.75),55); still_t=1.0
    def build(s,ctx): import equip; s.kb=equip.kettlebell('kb',ctx['mm'])
    def P(s,t,B):
        P=squat_hips(t); P['foot']=squat_feet(); P['clav']={'L':(0.02,0.08),'R':(0.02,0.08)}
        P['hand']={S:dict(space='chest',grip=(sg*0.072,-0.25,1.425),fing=(-sg*0.25,-0.55,0.8),palm=(-sg,0.25,0),pole=(sg*0.35,0.1,-1),curl=0.95) for S,sg in SIDES}
        return P
    def update(s,t,T,ctx):
        Tc=T['spine01']; place_kb(s.kb,Tc@Vector((0,-0.25,1.50)),Tc.to_3x3()@Vector((0,0.05,-1)))
@ex('x_split')
class SplitSquat(DBs):
    title='Dumbbell split squat'; prim=['quads','glutes']; sec=['hamstrings','calves']
    cam=((2.9,-1.2,1.05),(0,0.0,0.75),48); still=((2.6,-1.6,1.05),(0,0.0,0.72),50); still_t=1.0
    def P(s,t,B):
        feet={'L':dict(at=(0.12,-0.40,0.083),fwd=(0.05,-1,0),up=(0,0,1),pole=(0.1,-1,0.15)),
              'R':dict(at=(-0.12,0.42,0.14),fwd=(0,-0.75,-0.65),up=(0,0.65,-0.75),pole=(0,-0.3,-1),toe=1.0)}
        P=dict(pelvis_at=lerp((0,-0.01,1.07),(0,0.0,0.60),t),pelvis_R=Rx(lerp(0.02,0.12,t)),flex=lerp(0,0.05,t),neck=0.02,foot=feet,
               hand={S:hang(sg,(sg*0.10,0.02,-1),(-sg,0,0),pole=(sg*0.2,1,0)) for S,sg in SIDES},clav={'L':(-0.05,0),'R':(-0.05,0)})
        return P
@ex('x_bridge')
class GluteBridge:
    title='Glute bridge'; prim=['glutes']; sec=['hamstrings','lower_back','abs']
    cam=((2.3,-1.3,0.85),(0,0.05,0.25),40); still=((2.0,-1.2,0.95),(0,0.05,0.28),42); still_t=1.0
    def build(s,ctx): floor_mat(ctx,(0,0.05,0))
    def P(s,t,B):
        return bridge_pose(t,B,hands={S:dict(grip=(sg*0.29,-0.02,0.033),fing=(sg*0.05,-1,0),palm=(0,0,-1),pole=(sg,0.2,0.5),curl=0.04,thumb=0.0) for S,sg in SIDES})
    def update(s,t,T,ctx): pass
def bridge_pose(t,B,hands,lift=0.48):
    ph=lift*t; d=Vector((0,math.cos(ph),-math.sin(ph)))
    rsh=(B.H['upperarm01.L'].z-B.H['spine05'].z)
    root=Vector((0,0.47,0.105))-d*rsh+Vector((0,0,0.0))
    root.z=0.118+rsh*math.sin(ph)
    feet={S:dict(at=(sg*0.16,-0.47,0.083),fwd=(sg*0.05,-1,0),up=(0,0,1),pole=(sg*0.15,-0.4,1)) for S,sg in SIDES}
    return dict(pelvis_R=Rx(-math.pi/2-ph),pelvis_at=root,flex=-0.03*t,neck=0.08+ph*0.85,foot=feet,hand=hands,no_drop=True)
@ex('x_bbthrust')
class BarbellBridge(BB):
    title='Barbell glute bridge'; prim=['glutes']; sec=['hamstrings','lower_back']
    cam=((2.3,-1.3,0.85),(0,0.05,0.28),40); still=((2.0,-1.2,0.95),(0,0.05,0.3),42); still_t=1.0
    def build(s,ctx): BB.build(s,ctx); floor_mat(ctx,(0,0.05,0))
    def P(s,t,B):
        hands={S:dict(space='pelvis',grip=(sg*0.27,-0.175,1.005),fing=(0,-0.35,-1),palm=(0,1,0.15),pole=(sg,-0.5,0.5),curl=0.92) for S,sg in SIDES}
        return bridge_pose(t,B,hands)
@ex('x_slrdl')
class SingleLegRDL(DBs):
    title='Single-leg dumbbell RDL'; prim=['hamstrings','glutes']; sec=['lower_back','abs']
    cam=((2.9,-0.7,1.15),(0,0.05,0.82),46); still=((2.6,-1.3,1.2),(0,0.05,0.8),46); still_t=1.0
    def P(s,t,B):
        a=lerp(0.02,1.22,t); R=Rx(a)
        off=B.H['upperleg01.L']-B.H['spine05']; hip=Vector((B.H['upperleg01.L'].x,0.03,B.H['upperleg01.L'].z-0.045))
        root=hip-R@off
        rk=B.L['R']; fr=rk['an']+Vector((0,0.10,0.02))
        feet={'L':dict(at=(B.H['foot.L'].x,0.0,0.083),fwd=(0.05,-1,0),up=(0,0,1),pole=(0.05,-1,0)),
              'R':dict(space='pelvis',at=tuple(fr),fwd=(0,-0.7,-0.7),up=(0,0.7,-0.7),pole=(0,-1,-0.05))}
        P=dict(pelvis_R=R,pelvis_at=root,flex=lerp(0,0.08,t),neck=lerp(0.04,-0.6,t),foot=feet,clav={'L':(-0.05,-0.05),'R':(-0.05,-0.05)},no_drop=True)
        P['hand']={S:hang(sg,lerp((sg*0.05,-0.15,-1),(sg*0.03,-0.05,-1),t),(-sg*0.5,0.85,0)) for S,sg in SIDES}
        return P
@ex('x_calf')
class CalfRaise(DBs):
    title='Standing calf raise'; prim=['calves']; sec=[]
    cam=((3.1,-2.3,1.05),(0,0,0.92),44); still=((2.9,-2.1,1.0),(0,0,0.9),44); still_t=1.0
    def P(s,t,B):
        a=lerp(0,0.62,t); fwd=(0,-math.cos(a),-math.sin(a)); up=(0,-math.sin(a),math.cos(a)); z=0.083+0.105*math.sin(a)
        feet={S:dict(at=(sg*0.13,-0.01+0.03*math.sin(a),z),fwd=fwd,up=up,pole=(sg*0.1,-1,0),toe=a) for S,sg in SIDES}
        P=dict(pelvis_at=B.H['spine05']+Vector((0,0.01,0.098*math.sin(a)-0.004)),foot=feet,neck=0.03,
               hand={S:hang(sg,(sg*0.12,0.03,-1),(-sg,0,0)) for S,sg in SIDES})
        return P
@ex('x_kick')
class DonkeyKick:
    title='Donkey kick'; prim=['glutes']; sec=['hamstrings','abs']
    cam=((2.7,-0.4,0.95),(0,0.25,0.5),40); still=((2.4,-1.0,1.05),(0,0.25,0.5),42); still_t=1.0
    def build(s,ctx): floor_mat(ctx,(0,0.05,0))
    def P(s,t,B):
        P=quad_base(B)
        hip=P['_hipR']; k=lerp(0,1,t)
        top=hip+Vector((0,0.50,0.42)); base=P['foot']['R']['at']
        a=Vector(base).lerp(top,k)
        P['foot']['R']=dict(at=tuple(a),fwd=(0,1,-0.1),up=(0,0.1,-1),pole=(0,lerp(-0.3,0.9,k),-1))
        P['pelvis_R']=Rx(math.pi/2-0.10)@Rz(0); P['side']=0.0; P['twist']=lerp(0,-0.06,t)
        return P
    def update(s,t,T,ctx): pass
def quad_base(B,rootz=0.56,rooty=0.22):
    eps=0.10; R=Rx(math.pi/2-eps); root=Vector((0,rooty,rootz))
    Tp=lambda v: root+R@(Vector(v)-B.H['spine05'])
    feet={}
    for S,sg in SIDES:
        h=Tp(B.L[S]['hip'])
        feet[S]=dict(at=(sg*0.12,h.y+0.47,0.095),fwd=(0,1,-0.12),up=(0,0.12,-1),pole=(0,-0.25,-1))
    shz=B.H['upperarm01.L']; s_=Tp(shz)
    hands={S:dict(grip=(sg*0.17,s_.y-0.02,0.036),fing=(sg*0.08,-1,0),palm=(0,0,-1),pole=(sg*0.3,1,0.2),curl=0.05,thumb=0.0) for S,sg in SIDES}
    return dict(pelvis_R=R,pelvis_at=root,foot=feet,hand=hands,neck=-0.05,_hipR=Tp(B.L['R']['hip']),_sh=s_,no_drop=True)
@ex('x_kbswing')
class KBSwing:
    title='Kettlebell swing'; prim=['glutes','hamstrings']; sec=['lower_back','abs','front_delts','forearms']
    cam=((2.8,-1.3,1.1),(0,-0.15,0.85),46); still=((2.5,-1.6,1.15),(0,-0.2,0.85),48); still_t=1.0
    def build(s,ctx): import equip; s.kb=equip.kettlebell('kb',ctx['mm'])
    def P(s,t,B):
        a=lerp(1.05,-0.03,t); P=hinge_root(B,a,knee=lerp(0.13,0.0,t),back=lerp(0.16,0.0,t))
        P.update(flex=lerp(0.05,-0.02,t),neck=lerp(-0.7,0.05,t),foot=squat_feet(0.22,15),clav={'L':(0.0,lerp(-0.1,0.12,t)),'R':(0.0,lerp(-0.1,0.12,t))})
        sh,T=shoulders(B,P); mid=(sh['L']+sh['R'])/2
        th=lerp(-0.45,1.52,t)   # arm angle from straight down, forward positive
        d=Vector((0,-math.sin(th),-math.cos(th))); reach=B.L['L']['a']+B.L['L']['b']+0.06
        c=mid+d*reach; s.c=c; s.d=d
        palm=Vector((0,-d.z,d.y))
        P['hand']={S:dict(grip=c+Vector((sg*0.045,0,0)),fing=d,palm=palm,pole=(sg*0.3,-d.y*-1,0.4),curl=0.95) for S,sg in SIDES}
        return P
    def update(s,t,T,ctx):
        B=_BODY[0]; c=(gw('L',T,B)+gw('R',T,B))/2; place_kb(s.kb,c+s.d*0.0,s.d)
@ex('x_kbdl')
class KBSumoDeadlift:
    title='Kettlebell sumo deadlift'; prim=['glutes','quads','hamstrings']; sec=['lower_back','forearms']
    cam=((2.0,-2.6,1.05),(0,0,0.7),48); still=((1.9,-2.3,1.05),(0,0,0.65),50); still_t=0.0
    def build(s,ctx): import equip; s.kb=equip.kettlebell('kb',ctx['mm'])
    def P(s,t,B):
        e=1-t
        P=dict(pelvis_at=lerp((0,-0.01,1.08),(0,0.13,0.70),e),pelvis_R=Rx(lerp(0.0,0.72,e)),flex=lerp(0,0.06,e),neck=lerp(0.02,-0.45,e),
               foot=squat_feet(0.33,32),clav={'L':(-0.08,-0.04),'R':(-0.08,-0.04)})
        sh,T=shoulders(B,P); mid=(sh['L']+sh['R'])/2
        c=Vector((0,mid.y-0.02,0.0)); c.z=max(0.30,mid.z-(B.L['L']['a']+B.L['L']['b']+0.06)); s.c=c
        P['hand']={S:dict(grip=c+Vector((sg*0.045,0,0)),fing=(0,0,-1),palm=(0,1,0),pole=(sg*0.4,1,0),curl=0.95) for S,sg in SIDES}
        return P
    def update(s,t,T,ctx):
        B=_BODY[0]; place_kb(s.kb,(gw('L',T,B)+gw('R',T,B))/2,(0,0,-1))
@ex('x_bbsquat')
class BarbellSquat(BB):
    title='Barbell back squat'; prim=['quads','glutes']; sec=['hamstrings','lower_back','abs']
    cam=((2.3,-2.7,1.15),(0.0,0.05,0.9),52); still=((2.2,-2.4,1.15),(0,0.1,0.8),55); still_t=1.0
    def P(s,t,B):
        P=squat_hips(t); P['foot']=squat_feet(0.22,15); P['clav']={'L':(0.12,-0.12),'R':(0.12,-0.12)}
        z=B.H['upperarm01.L'].z+0.01
        P['hand']={S:dict(space='chest',grip=(sg*0.37,0.065,z),fing=(sg*0.25,0.25,1),palm=(0,-1,0.3),pole=(sg*0.25,0.75,-1),curl=0.95,wr=(-6,24,16)) for S,sg in SIDES}
        return P
@ex('x_bbrdl')
class BarbellRDL(BB):
    title='Barbell Romanian deadlift'; prim=['hamstrings','glutes']; sec=['lower_back','forearms']
    cam=((2.7,1.15,1.1),(0,0.0,0.85),44); still=((2.0,1.9,1.25),(0,0.1,0.85),45); still_t=1.0
    def P(s,t,B):
        P=dict(pelvis_at=lerp((0,-0.008,1.10),(0,0.20,1.02),t),pelvis_R=Rx(lerp(0.0,1.15,t)),flex=lerp(0,0.10,t),neck=lerp(0.05,-0.55,t),
               foot={S:dict(at=(sg*0.14,-0.01,0.083),fwd=(sg*0.08,-1,0),up=(0,0,1),pole=(sg*0.1,-1,0)) for S,sg in SIDES},
               clav={'L':(-0.05,-0.05),'R':(-0.05,-0.05)})
        P['hand']={S:hang(sg,lerp((-sg*0.02,-0.30,-1),(-sg*0.01,-0.02,-1),t),(0,1,0),pole=(sg,0.5,0)) for S,sg in SIDES}
        return P
# ---------------------------------------------------------------- push
@ex('x_kneepu')
class KneePushup:
    title='Knee push-up'; prim=['chest']; sec=['triceps','front_delts','abs']
    cam=((1.75,-2.0,0.9),(0,-0.3,0.3),42); still=((1.5,-1.9,1.0),(0,-0.35,0.35),45); still_t=0.0
    def build(s,ctx): floor_mat(ctx,(0,-0.2,0))
    def P(s,t,B):
        K=Vector((0,0.28,0.065)); la=B.L['L']['la']; rs=(B.H['upperarm01.L'].z-B.H['spine05'].z)
        L=la+rs; shz=lerp(0.60,0.24,t); th=math.asin((shz-K.z)/L); d=Vector((0,-math.cos(th),math.sin(th)))
        R=Rx(math.pi/2-th); root=K+d*la
        sh0=K+Vector((0,-math.cos(math.asin((0.60-K.z)/L)),0))*L
        feet={S:dict(at=(sg*0.10,0.62,0.30),fwd=(0,1,0.25),up=(0,0.25,-1),pole=(0,-0.2,-1)) for S,sg in SIDES}
        hands={S:dict(grip=(sg*0.30,sh0.y-0.03,0.036),fing=(-sg*0.15,-1,0),palm=(0,0,-1),pole=(sg*0.7,1,0.6),curl=0.05,thumb=0.0) for S,sg in SIDES}
        return dict(pelvis_R=R,pelvis_at=root,foot=feet,hand=hands,neck=lerp(-0.2,-0.3,t),clav={'L':(0,lerp(-0.12,0.15,t)),'R':(0,lerp(-0.12,0.15,t))},no_drop=True)
    def update(s,t,T,ctx): pass
@ex('x_stpress')
class StandingPress(DBs):
    title='Standing dumbbell shoulder press'; prim=['front_delts','side_delts']; sec=['triceps','traps','abs']
    cam=((1.7,-2.4,1.45),(0,0.05,1.25),46); still=((1.3,-2.1,1.6),(0,0.05,1.35),48); still_t=0.0
    def P(s,t,B):
        P=dict(foot=stand_feet(B,0.16),neck=0.02,clav={'L':(lerp(0.05,0.22,t),0),'R':(lerp(0.05,0.22,t),0)})
        sh,_=shoulders(B,P); hands={}
        for S,sg in SIDES:
            g=lerp(sh[S]+Vector((sg*0.20,-0.07,0.15)),sh[S]+Vector((-sg*0.05,-0.02,0.66)),t)
            hands[S]=dict(grip=g,fing=(0,-0.05,1),palm=(0,-1,0.0),pole=(sg,0.15,-0.5),curl=0.92)
        P['hand']=hands; return P
@ex('x_bbpress')
class BarbellPress(BB):
    title='Barbell overhead press'; prim=['front_delts','side_delts']; sec=['triceps','traps','abs']
    cam=((1.8,-2.4,1.5),(0,0.0,1.3),46); still=((1.5,-2.2,1.65),(0,0.0,1.4),48); still_t=0.0
    def P(s,t,B):
        P=dict(foot=stand_feet(B,0.16),neck=lerp(0.0,0.06,t),clav={'L':(lerp(0.02,0.25,t),lerp(0.08,0,t)),'R':(lerp(0.02,0.25,t),lerp(0.08,0,t))})
        sh,_=shoulders(B,P); hands={}
        for S,sg in SIDES:
            g=lerp(sh[S]+Vector((sg*0.06,-0.17,0.04)),sh[S]+Vector((sg*0.03,-0.03,0.64)),t)
            hands[S]=dict(grip=g,fing=lerp((0,-0.3,1),(0,0.05,1),t),palm=lerp((0,-1,0.45),(0,-0.3,1),t),pole=lerp((sg*0.3,-0.8,-1),(sg,0,-0.25),t),curl=0.92)
        P['hand']=hands; return P
@ex('x_bbfloor')
class BarbellFloorPress(BB):
    title='Barbell floor press'; prim=['chest','triceps']; sec=['front_delts']
    cam=((2.0,-1.4,1.25),(0,0.25,0.3),40); still=((1.7,-1.0,1.35),(0,0.3,0.3),42); still_t=1.0
    def build(s,ctx): BB.build(s,ctx); floor_mat(ctx,(0,0.05,0))
    def P(s,t,B):
        P=bridge_pose(0,B,hands={}); sh,_=shoulders(B,P)
        hands={}
        for S,sg in SIDES:
            g=lerp(Vector((sh[S].x+sg*0.10,sh[S].y-0.14,0.36)),Vector((sh[S].x+sg*0.02,sh[S].y-0.07,sh[S].z+0.62)),t)
            hands[S]=dict(grip=g,fing=(0,0.25,1),palm=(0,-1,0.15),pole=lerp((sg,0.1,-0.7),(sg,0.2,-0.3),t),curl=0.92)
        P['hand']=hands; P['neck']=0.12; return P
@ex('x_kickback')
class Kickback(DBs):
    title='Dumbbell triceps kickback'; prim=['triceps']; sec=['rear_delts']
    cam=((2.7,-0.5,1.2),(0,0.0,0.95),44); still=((2.3,-1.2,1.3),(0,0,0.95),46); still_t=1.0
    def P(s,t,B):
        P=hinge_root(B,0.95,knee=0.08,back=0.06); P.update(flex=0.05,neck=-0.45,foot=squat_feet(0.15,6),clav={'L':(-0.05,0.12),'R':(-0.05,0.12)})
        sh,T=shoulders(B,P); root=T['root']@B.H['spine05']; mid=(sh['L']+sh['R'])/2; dn=(root-mid).normalized()
        ph=lerp(-0.42,1.0,t); hands={}
        for S,sg in SIDES:
            el=sh[S]+dn*(B.L[S]['a']-0.01)+Vector((sg*0.03,0,0.02))
            d=(Vector((0,0,-1))*(1-ph)+dn*ph).normalized()
            hands[S]=dict(grip=el+d*(B.L[S]['b']+0.075),fing=d,palm=(-sg,0,0),pole=(0,0.2,1),curl=0.92)
        P['hand']=hands; return P
# ---------------------------------------------------------------- pull
def row_hinge(B,t):
    P=hinge_root(B,0.92,knee=0.09,back=0.07); P.update(flex=0.06,neck=-0.5,foot=squat_feet(0.15,6),clav={'L':(0.0,lerp(-0.15,0.2,t)),'R':(0.0,lerp(-0.15,0.2,t))})
    return P
@ex('x_dbrow')
class BentRow(DBs):
    title='Bent-over dumbbell row'; prim=['lats','mid_back']; sec=['biceps','rear_delts','lower_back']
    cam=((2.5,-1.5,1.15),(0,-0.05,0.85),45); still=((2.4,-1.3,1.2),(0,0,0.85),46); still_t=1.0
    def P(s,t,B):
        P=row_hinge(B,t); sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.07; hands={}
        for S,sg in SIDES:
            g=lerp(sh[S]+Vector((sg*0.0,-0.03,-r)),sh[S]+Vector((sg*0.05,0.27,-0.30)),t)
            hands[S]=dict(grip=g,fing=(0,0.05,-1),palm=(-sg,0,0),pole=(sg*0.2,1,0.7),curl=0.92)
        P['hand']=hands; return P
@ex('x_bbrow')
class BarbellRow(BB):
    title='Bent-over barbell row'; prim=['lats','mid_back']; sec=['biceps','rear_delts','lower_back']
    cam=((2.5,-1.5,1.15),(0,-0.05,0.85),45); still=((2.4,-1.3,1.2),(0,0,0.85),46); still_t=1.0
    def P(s,t,B):
        P=row_hinge(B,t); sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.07; hands={}
        for S,sg in SIDES:
            g=lerp(sh[S]+Vector((sg*0.02,-0.04,-r)),sh[S]+Vector((sg*0.02,0.24,-0.33)),t)
            hands[S]=dict(grip=g,fing=(0,-0.2,-1),palm=(0,1,0.1),pole=(sg*0.5,1,0.5),curl=0.92)
        P['hand']=hands; return P
@ex('x_rdfly')
class ReverseFly(DBs):
    title='Bent-over reverse fly'; prim=['rear_delts','mid_back']; sec=['traps']
    cam=((0.9,-2.7,1.55),(0,0,0.85),45); still=((1.3,-2.4,1.6),(0,0,0.85),46); still_t=1.0
    def P(s,t,B):
        P=row_hinge(B,t); P['clav']={'L':(0.0,lerp(-0.12,0.18,t)),'R':(0.0,lerp(-0.12,0.18,t))}
        sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.03; hands={}
        for S,sg in SIDES:
            a=lerp(0.08,1.42,t); d=Vector((sg*math.sin(a),-0.12,-math.cos(a))).normalized()
            hands[S]=dict(grip=sh[S]+d*r,fing=d,palm=(-sg*math.cos(a),0,-math.sin(a)),pole=(0,0.6,1),curl=0.92)
        P['hand']=hands; return P
@ex('x_trxy')
class TRXY:
    title='TRX Y-raise'; prim=['rear_delts','side_delts']; sec=['mid_back','traps']
    cam=((2.9,1.95,1.4),(0,0.12,1.1),40); still=((1.9,1.9,1.5),(0,0.1,1.15),42); still_t=1.0
    def build(s,ctx):
        import equip2; s.trx=equip2.TRX(ctx['mm'],(0,-1.35,2.75))
    def P(s,t,B):
        th=lerp(0.48,0.30,t); R=Rx(-th)
        A=Vector((0,0.26,0.083)); rest_root=B.H['spine05']; rest_an=B.H['foot.L']*Vector((0,1,1))
        root=A+R@(rest_root-rest_an)
        feet={S:dict(at=(sg*0.14,0.26,0.083),fwd=(sg*0.1,-1,0.0),up=(0,0,1),pole=(sg*0.1,-1,0)) for S,sg in SIDES}
        P=dict(pelvis_R=R,pelvis_at=root,foot=feet,neck=lerp(-0.05,0.1,t),clav={'L':(lerp(0,0.25,t),lerp(-0.12,0.05,t)),'R':(lerp(0,0.25,t),lerp(-0.12,0.05,t))},no_drop=True)
        sh,_=shoulders(B,P); hands={}; s.g=[]
        anc=Vector((0,-1.35,2.75)); r=B.L['L']['a']+B.L['L']['b']+0.06
        for S,sg in SIDES:
            d0=(anc-sh[S]).normalized(); d1=Vector((sg*0.62,-0.42,0.66)).normalized()
            d=(d0*(1-t)+d1*t).normalized(); g=sh[S]+d*r
            hands[S]=dict(grip=g,fing=d,palm=(-sg*0.5*(1-t),-0.2,-1),pole=(sg*0.5,0.3,-1),curl=0.9); s.g.append(g)
        P['hand']=hands; s._P=P; return P
    def update(s,t,T,ctx):
        ax=[]
        for S,sg in SIDES:
            h=s._P['hand'][S]; f=Vector(h['fing']).normalized(); p=Vector(h['palm']); p=(p-f*p.dot(f)).normalized(); ax.append(thumb_dir(S,f,p))
        B=_BODY[0]; s.trx.set([gw('L',T,B),gw('R',T,B)],ax,0.45)
@ex('x_bbcurl')
class BarbellCurl(BB):
    title='Barbell curl'; prim=['biceps']; sec=['forearms','front_delts']
    cam=((1.9,-2.5,1.35),(0,-0.05,1.15),55); still=((1.2,-2.4,1.45),(0.0,-0.05,1.3),58); still_t=0.75
    def P(s,t,B):
        P=dict(foot=stand_feet(B),neck=0.06); sh,_=shoulders(B,P); hands={}
        for S,sg in SIDES:
            el=sh[S]+Vector((sg*0.02,0.03,-(B.L[S]['a']-0.01)))
            ang=lerp(0.12,2.25,t); d=Vector((0,-math.sin(ang),-math.cos(ang)))
            hands[S]=dict(grip=el+d*(B.L[S]['b']+0.075),fing=d,palm=(0,-math.cos(ang),math.sin(ang)),pole=(sg*0.2,1,-0.2),curl=0.92)
        P['hand']=hands; return P
# ---------------------------------------------------------------- core
@ex('x_plank')
class Plank:
    title='Forearm plank'; prim=['abs']; sec=['obliques','front_delts','glutes','quads']
    cam=((1.9,-1.9,0.42),(0,-0.25,0.28),38); still=((1.6,-1.7,0.32),(0,-0.3,0.28),40); still_t=0.5
    orbit=0.45
    def build(s,ctx): floor_mat(ctx,(0,-0.3,0))
    def P(s,t,B):
        A=Vector((0,0.72,0.13)); shz=0.37; L=(B.H['upperarm01.L']-B.H['foot.L']).z
        th=math.asin((shz-A.z)/L); d=Vector((0,-math.cos(th),math.sin(th)))
        br=0.005*math.sin(t*math.pi*2)
        rl=(B.H['spine05']-B.H['foot.L']).z
        R=Rx(math.pi/2-th); root=A+d*rl+Vector((0,0,br))
        sy=A.y-L*math.cos(th)
        feet={S:dict(at=(sg*0.10,0.72,0.13),fwd=(0,-0.55,-1),up=(0,1,-0.55),pole=(0,0,-1),toe=1.2) for S,sg in SIDES}
        hands={S:dict(grip=(sg*0.08,sy-0.33,0.05),fing=(-sg*0.35,-1,0),palm=(-sg*0.6,0,-1),pole=(sg*0.15,0.3,-1),curl=0.85) for S,sg in SIDES}
        return dict(pelvis_R=R,pelvis_at=root,foot=feet,hand=hands,neck=-0.15,clav={'L':(0,-0.12),'R':(0,-0.12)},no_drop=True)
    def update(s,t,T,ctx): pass
@ex('x_sideplank')
class SidePlank:
    title='Side plank'; prim=['obliques']; sec=['abs','side_delts','glutes']
    cam=((0.35,-3.0,0.55),(0.05,0,0.38),40); still=((0.6,-2.8,0.7),(0.05,0,0.38),40); still_t=1.0
    def build(s,ctx): floor_mat(ctx,(0.05,0,0),length=0.66,width=1.85)
    def P(s,t,B):
        lift=lerp(-0.07,0.0,t)
        L=(B.H['upperarm01.L']-B.H['foot.L']).length; shz=0.36; az=0.075
        th=math.asin((shz-az)/L); a=math.pi/2-th; R=Ry(a)
        aL=Vector((0.05,B.H['foot.L'].y,B.H['foot.L'].z)); A=Vector((-0.78,0.0,az))
        root=A-R@(aL-B.H['spine05'])+Vector((0,0,lift*0.5))
        shL=root+R@(B.H['upperarm01.L']-B.H['spine05'])
        feet={S:dict(space='pelvis',at=(sg*0.05,B.L[S]['an'].y-0.02,B.L[S]['an'].z+0.005),fwd=(0,-1,0),up=(0,0,1),pole=(0,-1,0)) for S,sg in SIDES}
        hands={'L':dict(grip=(shL.x+0.03,shL.y-0.30,0.055),fing=(0.1,-1,0),palm=(0,0,-1),pole=(0.3,0.6,-1),curl=0.6),
               'R':dict(space='chest',grip=tuple(B.H['upperarm01.R']+Vector((-0.62,0,0.05))),fing=(-1,0,0.1),palm=(0,-1,0),pole=(0,1,0),curl=0.3)}
        return dict(pelvis_R=R,pelvis_at=root,side=lift*1.5,foot=feet,hand=hands,neck=0.0,no_drop=True)
    def update(s,t,T,ctx): pass
def supine(B):
    return dict(pelvis_R=Rx(-math.pi/2),pelvis_at=Vector((0,0.0,0.118)),no_drop=True)
@ex('x_deadbug')
class DeadBug:
    title='Dead bug'; prim=['abs']; sec=['obliques']
    cam=((2.2,-1.5,1.45),(0,0.05,0.35),40); still=((2.0,-1.2,1.5),(0,0.05,0.35),42); still_t=1.0
    def build(s,ctx): floor_mat(ctx,(0,0.05,0))
    def P(s,t,B):
        P=supine(B); P['neck']=0.12
        feet={}
        for S,sg in SIDES:
            hip=B.L[S]['hip']; ll=B.L[S]['la']+B.L[S]['lb']-0.01
            tab=hip+Vector((0,-0.48,-0.40)); ext=hip+Vector((0,-math.sin(0.22),-math.cos(0.22)))*ll
            k=t if S=='R' else 0.0
            feet[S]=dict(space='pelvis',at=tuple(tab.lerp(ext,k)),fwd=(0,-1,0.1),up=(0,0.1,1),pole=(0,-1,0.2))
        P['foot']=feet
        sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.04; hands={}
        for S,sg in SIDES:
            k=t if S=='L' else 0.0; a=lerp(0.0,1.42,k)
            d=Vector((sg*0.04,math.sin(a),math.cos(a))).normalized()
            hands[S]=dict(grip=sh[S]+d*r,fing=d,palm=(-sg,0,0),pole=(sg,0,-0.3),curl=0.5)
        P['hand']=hands; return P
    def update(s,t,T,ctx): pass
@ex('x_birddog')
class BirdDog:
    title='Bird dog'; prim=['abs','lower_back']; sec=['glutes','rear_delts']
    cam=((2.7,-0.6,1.05),(0,0.1,0.5),40); still=((2.3,-1.4,1.15),(0,0.1,0.5),42); still_t=1.0
    def build(s,ctx): floor_mat(ctx,(0,0.05,0))
    def P(s,t,B):
        P=quad_base(B); hip=P['_hipR']; ll=B.L['R']['la']+B.L['R']['lb']-0.01
        top=hip+Vector((0,ll*0.995,0.04)); a=Vector(P['foot']['R']['at']).lerp(top,t)
        P['foot']['R']=dict(at=tuple(a),fwd=(0,lerp(1,0.15,t),lerp(-0.12,-1,t)),up=(0,lerp(0.12,-1,t),lerp(-1,-0.1,t)),pole=(0,lerp(-0.25,0.1,t),-1))
        sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.05
        g0=Vector(P['hand']['L']['grip']); g1=sh['L']+Vector((0.04,-r,0.02))
        P['hand']['L']=dict(grip=g0.lerp(g1,t),fing=(0.05,-1,lerp(0,0.02,t)),palm=(lerp(0,-1,t),0,lerp(-1,-0.05,t)),pole=(0.3,lerp(1,0.2,t),lerp(0.2,1,t)),curl=lerp(0.05,0.35,t),thumb=0.0)
        return P
    def update(s,t,T,ctx): pass
@ex('x_climber')
class Climber:
    title='Mountain climber'; prim=['abs','quads']; sec=['front_delts','obliques','glutes']
    cam=((1.9,-1.8,0.95),(0,-0.3,0.4),42); still=((1.7,-1.8,1.05),(0,-0.35,0.42),44); still_t=1.0
    def build(s,ctx): floor_mat(ctx,(0,-0.2,0))
    def P(s,t,B):
        A=Vector((0,0.55,0.13)); sh_z=0.665-0.04*t; L=(B.H['upperarm01.L']-B.H['foot.L']).z
        th=math.asin((sh_z-A.z)/L); d=Vector((0,-math.cos(th),math.sin(th)))
        rl=(B.H['spine05']-B.H['foot.L']).z
        R=Rx(math.pi/2-th); root=A+d*rl+Vector((0,0,0.03*t)); sy=A.y-L*math.cos(th)
        feet={'L':dict(at=(0.12,0.55,0.13),fwd=(0,-0.55,-1),up=(0,1,-0.55),pole=(0,0,-1),toe=1.25)}
        rk=Vector((-0.12,0.55,0.13)).lerp(Vector((-0.12,-0.20,0.30)),t)
        feet['R']=dict(at=tuple(rk),fwd=(0,lerp(-0.55,-0.25,t),-1),up=(0,1,lerp(-0.55,-0.25,t)),pole=(0,lerp(0,-1,t),-1),toe=lerp(1.25,0.3,t))
        hands={S:dict(grip=(sg*0.31,sy-0.0,0.036),fing=(-sg*0.15,-1,0),palm=(0,0,-1),pole=(sg*0.7,1,0.6),curl=0.05,thumb=0.0) for S,sg in SIDES}
        return dict(pelvis_R=R,pelvis_at=root,foot=feet,hand=hands,neck=-0.25,flex=0.08*t,clav={'L':(0,-0.12),'R':(0,-0.12)},no_drop=True)
    def update(s,t,T,ctx): pass
@ex('x_twist')
class RussianTwist:
    title='Russian twist'; prim=['obliques','abs']; sec=[]
    cam=((1.0,-2.5,1.25),(0,0,0.45),40); still=((0.8,-2.4,1.3),(0,0,0.45),42); still_t=1.0
    def build(s,ctx): mats(ctx['mm']); s.ball=mball(ctx['mm']); floor_mat(ctx,(0,0,0))
    def P(s,t,B):
        tw=lerp(-0.6,0.6,t)
        feet={S:dict(at=(sg*0.15,-0.48,0.09),fwd=(sg*0.1,-1,0.15),up=(0,0.15,1),pole=(sg*0.2,-0.4,1)) for S,sg in SIDES}
        hands={S:dict(space='chest',grip=(sg*0.125,-0.34,1.32),fing=(-sg*0.3,-1,0.4),palm=(-sg,0.1,0),pole=(sg*0.5,0.3,-1),curl=0.8) for S,sg in SIDES}
        return dict(pelvis_R=Rx(-0.78),pelvis_at=(0,0.02,0.135),flex=0.12,twist=tw,neck=0.28,neck_turn=tw*0.35,foot=feet,hand=hands,no_drop=True)
    def update(s,t,T,ctx):
        s.ball.location=T['spine01']@Vector((0,-0.36,1.32))
# ---------------------------------------------------------------- conditioning
@ex('x_wallball')
class WallBall:
    title='Med ball squat and throw'; prim=['quads','glutes','front_delts']; sec=['triceps','abs','calves']
    cam=((2.5,-3.1,1.35),(0,0.05,1.2),52); still=((2.2,-2.5,1.2),(0,0.1,0.9),55); still_t=0.0
    def build(s,ctx): mats(ctx['mm']); s.ball=mball(ctx['mm'])
    def P(s,t,B):
        e=1-t; P=squat_hips(e*0.92); P['foot']=squat_feet(0.2,14)
        P['clav']={'L':(lerp(0.0,0.25,t),0.05),'R':(lerp(0.0,0.25,t),0.05)}
        sh,T=shoulders(B,P); mid=(sh['L']+sh['R'])/2
        c0=T['spine01']@Vector((0,-0.33,1.40)); c1=mid+Vector((0,-0.10,0.60))
        c=c0.lerp(c1,t)+Vector((0,-0.08*math.sin(math.pi*t),0)); s.c=c
        P['hand']={S:dict(grip=c+Vector((sg*0.135,0.02,-0.03)),fing=lerp((0,-0.4,1),(0,-0.1,1),t),palm=(-sg,0,0.25),pole=lerp((sg*0.5,0.1,-1),(sg*0.9,-0.25,-0.8),t),curl=0.55) for S,sg in SIDES}
        return P
    def update(s,t,T,ctx): s.ball.location=s.c
@ex('x_jj')
class JumpingJack:
    title='Jumping jacks'; prim=['calves','side_delts']; sec=['quads','glutes']
    cam=((0.9,-3.2,1.2),(0,0,1.0),44); still=((0.9,-3.0,1.25),(0,0,1.0),44); still_t=1.0
    def P(s,t,B):
        w=lerp(0.12,0.40,t); a=math.radians(lerp(6,8,t))
        feet={S:dict(at=(sg*w,-0.01,0.083),fwd=(sg*math.sin(a+0.2*t),-math.cos(a),0),up=(0,0,1),pole=(sg*0.3,-1,0)) for S,sg in SIDES}
        P=dict(pelvis_at=B.H['spine05']+Vector((0,0,-0.035*t)),foot=feet,neck=0.02,clav={'L':(lerp(0,0.3,t),0),'R':(lerp(0,0.3,t),0)})
        sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.05; hands={}
        for S,sg in SIDES:
            an=lerp(0.18,2.75,t); d=Vector((sg*math.sin(an),-0.06,-math.cos(an))).normalized()
            hands[S]=dict(grip=sh[S]+d*r,fing=d,palm=(-sg*math.cos(an),-0.3,-math.sin(an)),pole=(0,1,0),curl=0.35)
        P['hand']=hands; return P
    def build(s,ctx): pass
    def update(s,t,T,ctx): pass

# ---------------------------------------------------------------- rack, bench and bands
def bench_lie(B,bz=0.44,shy=0.50):
    """supine on a flat bench running along y; shoulders at y=shy"""
    rs=(B.H['upperarm01.L'].z-B.H['spine05'].z)
    root=Vector((0,shy-rs,bz+0.115))
    feet={S:dict(at=(sg*0.36,root.y-0.40,0.083),fwd=(sg*0.25,-1,0),up=(0,0,1),pole=(sg*0.6,-0.4,1)) for S,sg in SIDES}
    return dict(pelvis_R=Rx(-math.pi/2),pelvis_at=root,flex=0.0,neck=0.06,foot=feet,no_drop=True)
@ex('x_bench')
class BenchPress:
    title='Barbell bench press'; prim=['chest']; sec=['triceps','front_delts']
    cam=((2.3,-1.3,1.55),(0,0.25,0.75),42); still=((2.1,-1.0,1.6),(0,0.3,0.75),44); still_t=1.0
    def build(s,ctx):
        import equip3; s.bar=equip3.oly_bar('ob',ctx['mm']); equip3.flat_bench(ctx['mm'],(0,0.30,0)); equip3.rack(ctx['mm'],y=0.78,hook=1.12)
    def P(s,t,B):
        P=bench_lie(B); P['clav']={'L':(0,lerp(-0.12,0.08,t)),'R':(0,lerp(-0.12,0.08,t))}
        sh,_=shoulders(B,P); hands={}
        for S,sg in SIDES:
            g=lerp(Vector((sh[S].x+sg*0.19,sh[S].y-0.13,sh[S].z+0.13)),Vector((sh[S].x+sg*0.13,sh[S].y-0.05,sh[S].z+0.63)),t)
            hands[S]=dict(grip=g,fing=(0,0.25,1),palm=(0,-1,0.15),pole=lerp((sg,0.25,-0.6),(sg,0.2,-0.3),t),curl=0.92)
        P['hand']=hands; return P
    def update(s,t,T,ctx): bar_in_hands(s.bar,T,_BODY[0])
@ex('x_dbbench')
class DBBench(DBs):
    title='Dumbbell bench press'; prim=['chest']; sec=['triceps','front_delts']
    cam=((2.3,-1.3,1.55),(0,0.25,0.75),42); still=((2.1,-1.0,1.6),(0,0.3,0.75),44); still_t=0.0
    def build(s,ctx):
        DBs.build(s,ctx); import equip3; equip3.flat_bench(ctx['mm'],(0,0.30,0))
    def P(s,t,B):
        P=bench_lie(B); P['clav']={'L':(0,lerp(-0.12,0.08,t)),'R':(0,lerp(-0.12,0.08,t))}
        sh,_=shoulders(B,P); hands={}
        for S,sg in SIDES:
            g=lerp(Vector((sh[S].x+sg*0.17,sh[S].y-0.09,sh[S].z+0.12)),Vector((sh[S].x+sg*0.03,sh[S].y-0.05,sh[S].z+0.64)),t)
            hands[S]=dict(grip=g,fing=(0,0.25,1),palm=(0,-1,0.15),pole=lerp((sg,0.2,-0.6),(sg,0.2,-0.3),t),curl=0.92)
        P['hand']=hands; return P
@ex('x_deadlift')
class Deadlift:
    title='Barbell deadlift'; prim=['glutes','hamstrings','lower_back']; sec=['quads','forearms','traps']
    cam=((2.8,-1.2,1.05),(0,0,0.7),46); still=((2.5,-1.6,1.1),(0,0,0.68),48); still_t=0.0
    def build(s,ctx): import equip3; s.bar=equip3.oly_bar('ob',ctx['mm'])
    def P(s,t,B):
        reach=B.L['L']['a']+B.L['L']['b']+0.07
        feet={S:dict(at=(sg*0.15,0.0,0.083),fwd=(sg*0.12,-1,0),up=(0,0,1),pole=(sg*0.3,-1,0)) for S,sg in SIDES}
        # find a hip height where straight arms just reach the bar on the floor
        best=None
        for z in [0.62+0.02*i for i in range(14)]:
            Pb=dict(pelvis_at=(0,0.13,z),pelvis_R=Rx(0.95),flex=0.04,foot=feet)
            sh,_=shoulders(B,Pb);g=((sh['L']+sh['R'])/2).z-reach
            if g<=0.235:best=z
        z0=best or 0.70
        P=dict(pelvis_at=lerp((0,0.13,z0),(0,-0.008,B.H['spine05'].z-0.005),t),pelvis_R=Rx(lerp(0.95,-0.02,t)),flex=lerp(0.04,0.0,t),neck=lerp(-0.45,0.04,t),foot=feet,
               clav={'L':(-0.06,-0.04),'R':(-0.06,-0.04)})
        sh,_=shoulders(B,P);hands={}
        for S,sg in SIDES:
            g=sh[S]+Vector((0,-0.02,-reach)); g.x=sg*0.24; g.y=lerp(-0.03,-0.07,t); g.z=max(g.z,0.225)
            hands[S]=dict(grip=g,fing=(0,0,-1),palm=(0,1,0),pole=(sg*0.6,1,0),curl=0.95)
        P['hand']=hands; return P
    def update(s,t,T,ctx): bar_in_hands(s.bar,T,_BODY[0])
@ex('x_hipthrust')
class HipThrust:
    title='Barbell hip thrust'; prim=['glutes']; sec=['hamstrings','quads']
    cam=((3.0,-0.5,0.95),(0,0.05,0.42),40); still=((2.7,-0.9,1.0),(0,0.05,0.45),42); still_t=1.0
    def build(s,ctx):
        import equip3; s.bar=equip3.oly_bar('ob',ctx['mm']); equip3.flat_bench(ctx['mm'],(0,0.52,0),rot=math.pi/2)
    def P(s,t,B):
        rs=(B.H['upperarm01.L'].z-B.H['spine05'].z); shp=Vector((0,0.40,0.50))
        ph=lerp(0.62,0.0,t); d=Vector((0,math.cos(ph),math.sin(ph)))
        root=shp-d*(rs-0.04)
        feet={S:dict(at=(sg*0.20,-0.30,0.083),fwd=(sg*0.12,-1,0),up=(0,0,1),pole=(sg*0.25,-0.5,1)) for S,sg in SIDES}
        hands={S:dict(space='pelvis',grip=(sg*0.30,-0.19,1.0),fing=(0,-0.35,-1),palm=(0,1,0.15),pole=(sg,-0.5,0.5),curl=0.92) for S,sg in SIDES}
        return dict(pelvis_R=Rx(-math.pi/2+ph),pelvis_at=root,flex=lerp(0.10,0.0,t),neck=lerp(0.35,0.55,t),foot=feet,hand=hands,no_drop=True)
    def update(s,t,T,ctx): bar_in_hands(s.bar,T,_BODY[0])
@ex('x_bandpull')
class BandPullApart:
    title='Band pull-apart'; prim=['rear_delts','mid_back']; sec=['traps']
    cam=((1.0,-3.0,1.55),(0,0,1.25),44); still=((1.3,-2.6,1.65),(0,0,1.3),44); still_t=1.0
    def build(s,ctx): import equip3; s.band=equip3.Band(ctx['mm'],r=0.009)
    def P(s,t,B):
        P=dict(foot=stand_feet(B,0.14),neck=0.03,clav={'L':(0.02,lerp(-0.12,0.18,t)),'R':(0.02,lerp(-0.12,0.18,t))})
        sh,_=shoulders(B,P);r=B.L['L']['a']+B.L['L']['b']+0.04;hands={}
        for S,sg in SIDES:
            a=lerp(0.12,1.45,t);d=Vector((sg*math.sin(a),-math.cos(a),-0.03)).normalized()
            hands[S]=dict(grip=sh[S]+d*r+Vector((-sg*0.18*(1-t),0,0)),fing=d,palm=(0,0,-1),pole=(sg*0.2,0,-1),curl=0.9)
        P['hand']=hands; s.t=t; return P
    def update(s,t,T,ctx):
        import equip3; B=_BODY[0]; a=gw('L',T,B); b=gw('R',T,B)
        s.band.set(equip3.sag(a,b,0.05*(1-t)+0.005,9,(0,0.3,-1)))
@ex('x_bandwalk')
class BandWalk:
    title='Lateral band walk'; prim=['glutes']; sec=['quads','abs']
    cam=((0.9,-3.0,0.95),(0.1,0,0.7),44); still=((1.2,-2.7,1.0),(0.1,0,0.7),44); still_t=0.5
    def build(s,ctx): import equip3; s.band=equip3.Band(ctx['mm'],closed=True,r=0.011)
    def P(s,t,B):
        lw=lerp(0.15,0.36,t);lift=0.06*math.sin(math.pi*t)
        feet={'L':dict(at=(lw,0.0,0.083+lift),fwd=(0.1,-1,0),up=(0,0,1),pole=(0.4,-1,0)),'R':dict(at=(-0.15,0.0,0.083),fwd=(-0.1,-1,0),up=(0,0,1),pole=(-0.4,-1,0))}
        P=dict(pelvis_at=(lerp(0,0.10,t),0.07,0.92),pelvis_R=Rx(0.28),flex=0.12,neck=-0.25,side=lerp(0,0.03,t),foot=feet,clav={'L':(0,0),'R':(0,0)})
        P['hand']={S:dict(space='chest',grip=(sg*0.05,-0.26,1.36),fing=(-sg*0.3,-0.4,1),palm=(-sg,0,0),pole=(sg*0.6,0.2,-1),curl=0.75) for S,sg in SIDES}
        return P
    def update(s,t,T,ctx):
        import equip3; B=_BODY[0];c={}
        for S in 'LR':
            h=T['upperleg01.'+S]@B.L[S]['hip'];k=T['lowerleg01.'+S]@B.L[S]['kn'];c[S]=h.lerp(k,0.78)
        z=(c['L'].z+c['R'].z)/2;c['L'].z=c['R'].z=z
        s.band.set(equip3.stadium(c['R'],c['L'],0.072))

# ---------------------------------------------------------------- grip and hanging (climbing, rucking)
def hang_pose(B,t,bz,top):
    """hanging from a bar at height bz over y=0; top 0..1 = how far the pull goes"""
    reach=B.L['L']['a']+B.L['L']['b']+0.06
    rs=(B.H['upperarm01.L'].z-B.H['spine05'].z)
    shz=bz-reach*(1-top)-0.10*top
    root=Vector((0,0.06+0.05*top,shz-rs))
    feet={S:dict(space='pelvis',at=tuple(B.L[S]['hip']+Vector((sg*0.02,0.30,-0.52))),fwd=(0,-0.4,-1),up=(0,1,-0.4),pole=(0,-1,0)) for S,sg in SIDES}
    return dict(pelvis_R=Rx(0.06),pelvis_at=root,flex=-0.05,neck=lerp(0.15,0.25,top),foot=feet,clav={'L':(lerp(0.32,0.05,top),lerp(0.05,0.18,top)),'R':(lerp(0.32,0.05,top),lerp(0.05,0.18,top))},no_drop=True)
@ex('x_pullup')
class PullUp:
    title='Pull-up'; prim=['lats']; sec=['biceps','mid_back','forearms','abs']
    cam=((2.3,-2.2,1.6),(0,0.05,1.45),46); still=((2.0,-2.2,1.75),(0,0.05,1.55),48); still_t=1.0
    def build(s,ctx):
        import equip3; equip3.rack(ctx['mm'],y=-0.03,hook=1.25,height=2.45); s.z=2.43
    def P(s,t,B):
        P=hang_pose(B,t,2.43,t); hands={}
        for S,sg in SIDES: hands[S]=dict(grip=(sg*0.30,-0.03,2.43),fing=(0,-0.3,-1) if t<0 else (0,-0.35,-1),palm=(0,-1,0.2),pole=lerp((sg,0.2,0.0),(sg*0.6,0.4,-1),t),curl=0.95)
        P['hand']=hands; return P
    def update(s,t,T,ctx): pass
@ex('x_hang')
class DeadHang:
    title='Dead hang'; prim=['forearms','lats']; sec=['abs','side_delts']
    cam=((2.3,-2.2,1.6),(0,0.05,1.45),46); still=((2.0,-2.2,1.75),(0,0.05,1.55),48); still_t=0.5
    orbit=0.35
    def build(s,ctx):
        import equip3; equip3.rack(ctx['mm'],y=-0.03,hook=1.25,height=2.45)
    def P(s,t,B):
        P=hang_pose(B,t,2.43,0.0); P['pelvis_at']=P['pelvis_at']+Vector((0,0.015*math.sin(t*math.pi*2),0))
        P['hand']={S:dict(grip=(sg*0.30,-0.03,2.43),fing=(0,-0.35,-1),palm=(0,-1,0.2),pole=(sg,0.2,0.0),curl=0.95) for S,sg in SIDES}
        return P
    def update(s,t,T,ctx): pass
@ex('x_carry')
class FarmerCarry(DBs):
    title='Farmer carry'; prim=['forearms','traps']; sec=['abs','glutes','calves']
    cam=((2.4,-2.4,1.1),(0,0,0.9),48); still=((2.2,-2.3,1.15),(0,0,0.9),48); still_t=0.0
    def P(s,t,B):
        feet={}
        for S,sg in SIDES:
            k=(1-t) if S=='L' else t; lift=0.16*k
            feet[S]=dict(at=(sg*0.13,-0.02-0.08*k,0.083+lift),fwd=(sg*0.06,-1,-0.25*k),up=(0,-0.25*k,1),pole=(sg*0.1,-1,0.2))
        P=dict(pelvis_at=B.H['spine05']+Vector((0,0.0,-0.02)),pelvis_R=Rx(0.03),side=lerp(-0.03,0.03,t),foot=feet,neck=0.03,clav={'L':(-0.12,0),'R':(-0.12,0)})
        P['hand']={S:hang(sg,(sg*0.16,0.02,-1),(-sg,0,0)) for S,sg in SIDES}
        return P
