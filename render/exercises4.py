# calisthenics: nothing but the floor, a wall or a sturdy chair
import math, bpy
from mathutils import Vector, Matrix
from exercises import ex, EX, lerp, Rx, Ry, Rz, stand_feet, shoulders, _BODY
from exercises2 import SIDES, floor_mat, squat_feet, squat_hips, supine, hang, nv, CAM_SQ
from exercises3 import sm, TAU
class Free:
    def build(s,ctx): pass
    def update(s,t,T,ctx): pass
class Mat(Free):
    def build(s,ctx): floor_mat(ctx,(0,-0.25,0))
def push(t,B,w=0.31,top=0.665,low=0.25,hy=0.0,elb=0.7,turn=0.15,feetz=0.13,feety=0.55,neck=(-0.22,-0.30)):
    A=Vector((0,feety,feetz)); L=(B.H['upperarm01.L']-B.H['foot.L']).z; z=lerp(min(top,B.L['L']['a']+B.L['L']['b']+0.095),low,t)
    y0=A.y-L*math.cos(math.asin((min(top,0.66)-A.z)/L)); th=math.asin((z-A.z)/L); d=Vector((0,-math.cos(th),math.sin(th)))
    root=A+d*(B.H['spine05']-B.H['foot.L']).z
    feet={S:dict(at=(sg*0.11,A.y,A.z),fwd=(0,-0.55,-1),up=(0,1,-0.55),pole=(0,0,-1),toe=1.25) for S,sg in SIDES}
    hands={S:dict(grip=(sg*w,y0+hy,0.036),fing=(-sg*turn,-1,0),palm=(0,0,-1),pole=(sg*elb,1,0.4),curl=0.05,thumb=0.0) for S,sg in SIDES}
    return dict(pelvis_R=Rx(math.pi/2-th),pelvis_at=root,foot=feet,hand=hands,neck=lerp(neck[0],neck[1],t),clav={S:(0,lerp(-0.14,0.16,t)) for S in 'LR'},no_drop=True)
CPU=((1.9,-2.1,0.95),(0,-0.35,0.35),42)
@ex('x_pushup')
class PushUp(Mat):
    title='Push-up'; prim=['chest']; sec=['triceps','front_delts','abs']; cam=CPU; still=((1.6,-2.0,1.05),(0,-0.4,0.35),44); still_t=0.35
    def P(s,t,B): return push(t,B)
@ex('x_diamond')
class DiamondPushUp(Mat):
    title='Close-grip push-up'; prim=['triceps','chest']; sec=['front_delts','abs']; cam=CPU; still=((1.6,-2.0,1.05),(0,-0.4,0.35),44); still_t=0.35
    def P(s,t,B): return push(t,B,w=0.155,low=0.27,hy=0.06,elb=0.25,turn=0.25)
@ex('x_pike')
class PikePushUp(Mat):
    title='Pike push-up'; prim=['front_delts','side_delts']; sec=['triceps','traps','abs']; cam=((2.7,-1.3,1.0),(0,-0.05,0.5),42); still=((2.5,-1.5,1.05),(0,-0.05,0.5),42); still_t=0.0
    def build(s,ctx): floor_mat(ctx,(0,-0.05,0))
    def P(s,t,B):
        rs=(B.H['upperarm01.L'].z-B.H['spine05'].z); arm=B.L['L']['a']+B.L['L']['b']; hz=0.036
        a=lerp(math.radians(140),math.radians(133),t); hy=-0.62
        shz=lerp(hz+arm*0.93+0.05,hz+0.30,t); shy=lerp(hy+0.16,hy+0.03,t); d=Vector((0,math.sin(a),-math.cos(a)))   # torso points down and forward
        d=Vector((0,-math.sin(a),math.cos(a))); root=Vector((0,shy,shz))-d*rs
        feet={S:dict(at=(sg*0.11,0.62,0.135),fwd=(0,-0.62,-1),up=(0,1,-0.62),pole=(0,-1,0.1),toe=1.15) for S,sg in SIDES}
        hands={S:dict(grip=(sg*0.27,hy,hz),fing=(-sg*0.12,-1,0),palm=(0,0,-1),pole=(sg*0.8,0.8,0.3),curl=0.05,thumb=0.0) for S,sg in SIDES}
        return dict(pelvis_R=Rx(a),pelvis_at=root,foot=feet,hand=hands,neck=lerp(0.15,-0.05,t),clav={S:(lerp(0.30,0.12,t),0) for S in 'LR'},no_drop=True)
def arms_front(B,P,t,z=-0.05):
    sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.045; h={}
    for S,sg in SIDES:
        a=lerp(0.10,1.50,t); d=Vector((-sg*0.10*t,-math.sin(a),-math.cos(a)+z*t)).normalized()
        h[S]=dict(grip=sh[S]+d*r,fing=d,palm=(-sg,0,0),pole=(sg*0.4,0.3,-1) if t>0.5 else (sg*0.3,1,-0.3),curl=0.3)
    # keep the elbow side steady through the whole move
    for S,sg in SIDES: h[S]['pole']=nv(lerp((sg*0.35,1,-0.2),(sg*0.55,0.2,-1),t))
    return h
@ex('x_bwsquat')
class AirSquat(Free):
    title='Bodyweight squat'; prim=['quads','glutes']; sec=['hamstrings','abs']; cam=CAM_SQ; still=((2.2,-2.4,1.0),(0,0.05,0.75),52); still_t=1.0
    def P(s,t,B):
        P=squat_hips(t); P['foot']=squat_feet(); P['clav']={S:(0.02,-0.03) for S in 'LR'}; P['hand']=arms_front(B,P,t); return P
@ex('x_jumpsquat')
class JumpSquat(Free):
    title='Squat jump'; prim=['quads','glutes','calves']; sec=['hamstrings','abs']; cycle=True; frames=30; dur=46; cam=((2.5,-3.0,1.15),(0,0.05,1.05),46); still=((2.3,-2.7,1.1),(0,0.05,1.0),48); still_t=0.60
    def P(s,ph,B):
        # sink, drive, float, land and absorb
        if ph<0.36: e=sm(0,0.34,ph)*0.80; h=0; pt=0
        elif ph<0.50: e=0.80*(1-sm(0.36,0.50,ph)); h=0; pt=sm(0.42,0.50,ph)
        elif ph<0.78: u=(ph-0.50)/0.28; e=0.10*sm(0.6,1,u); h=0.26*4*u*(1-u); pt=1-0.35*sm(0.7,1,u)
        else: u=(ph-0.78)/0.22; e=0.10+0.32*math.sin(math.pi*min(1,u*1.1))*(1-u*0.6)-0.10*u; h=0; pt=0.65*(1-sm(0,0.35,u))
        e=max(0,e); P=squat_hips(e); a=0.75*pt; lift=0.105*math.sin(a); feet=squat_feet(0.17,10)
        for S,sg in SIDES:
            f=feet[S]; c=math.cos(a); f['at']=(f['at'][0],f['at'][1]+0.02*pt,0.083+lift+h); f['fwd']=(f['fwd'][0]*c,f['fwd'][1]*c,-math.sin(a)); f['up']=(0,-math.sin(a),c); f['toe']=a*(1 if h<0.01 else max(0,1-h*12))
        P['foot']=feet; pa=Vector(P['pelvis_at']); pa.z+=h+lift*0.95; P['pelvis_at']=tuple(pa); P['no_drop']=True; P['clav']={S:(0.04*pt,0) for S in 'LR'}
        sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']-0.02; hands={}
        sw=lerp(0.1,-0.85,sm(0.05,0.34,ph)) if ph<0.36 else (lerp(-0.85,1.15,sm(0.36,0.58,ph)) if ph<0.62 else lerp(1.15,0.1,sm(0.62,0.98,ph)))
        for S,sg in SIDES:
            d=Vector((sg*0.14,-math.sin(sw),-math.cos(sw))).normalized(); hands[S]=dict(grip=sh[S]+d*r,fing=d,palm=(-sg,0,0),pole=(sg*0.3,math.cos(sw),-math.sin(sw)),curl=0.45)
        P['hand']=hands; return P
@ex('x_revlunge')
class ReverseLunge(Free):
    title='Reverse lunge'; prim=['quads','glutes']; sec=['hamstrings','calves','abs']; cycle=True; frames=40; dur=62; cam=((2.9,-1.4,1.05),(0,0.12,0.85),44); still=((2.7,-1.6,1.05),(0,0.12,0.78),46); still_t=0.24
    def P(s,ph,B):
        p=(ph*2)%1; bk='R' if ph<0.5 else 'L'
        st=sm(0.0,0.26,p)*(1-sm(0.66,0.96,p)); dn=sm(0.12,0.42,p)*(1-sm(0.52,0.82,p)); air=math.sin(math.pi*min(1,p/0.26))*0.07 if p<0.26 else (math.sin(math.pi*(p-0.66)/0.30)*0.08 if 0.66<p<0.96 else 0)
        feet={}
        for S,sg in SIDES:
            if S==bk:
                a=0.80*sm(0.1,0.7,st); feet[S]=dict(at=(sg*0.10,lerp(0.0,0.66,st),0.083+0.100*math.sin(a)+air),fwd=(0,-math.cos(a),-math.sin(a)),up=(0,-math.sin(a),math.cos(a)),pole=(sg*0.05,-1,-0.1*dn),toe=a)
            else: feet[S]=dict(at=(sg*0.10,0.0,0.083),fwd=(sg*0.05,-1,0),up=(0,0,1),pole=(sg*0.1,-1,0.1))
        z=lerp(1.085,0.60,dn)-0.02*st*(1-dn)
        P=dict(pelvis_at=(0,0.27*st+0.0,z),pelvis_R=Rx(lerp(0.02,0.14,dn)),flex=0.04*dn,neck=-0.05*dn,foot=feet,clav={S:(0,0) for S in 'LR'})
        P['hand']={S:dict(space='chest',grip=(sg*0.045,-0.27,1.40),fing=(-sg*0.35,-0.3,1),palm=(-sg,0,0.1),pole=(sg*0.6,0.2,-1),curl=0.7) for S,sg in SIDES}
        return P
@ex('x_dip')
class ChairDip(Free):
    title='Bench dip'; prim=['triceps']; sec=['chest','front_delts']; cam=((2.7,-1.5,1.05),(0,-0.05,0.5),42); still=((2.5,-1.6,1.1),(0,-0.05,0.5),42); still_t=1.0
    def build(s,ctx): import equip3; equip3.flat_bench(ctx['mm'],(0,0.32,0),height=0.45,rot=math.pi/2)
    def P(s,t,B):
        rs=(B.H['upperarm01.L'].z-B.H['spine05'].z); arm=B.L['L']['a']+B.L['L']['b']; hy,hz=0.20,0.486
        shz=lerp(hz+arm*0.985-0.01,hz+0.27,t); shy=lerp(hy-0.03,hy-0.11,t); a=lerp(-0.02,0.10,t); d=Vector((0,-math.sin(a),math.cos(a)))
        root=Vector((0,shy,shz))-d*rs
        feet={S:dict(at=(sg*0.12,-0.62,0.083),fwd=(sg*0.06,-1,0.0),up=(0,0,1),pole=(sg*0.15,-0.4,1)) for S,sg in SIDES}
        hands={S:dict(grip=(sg*0.23,hy,hz),fing=(-sg*0.05,-1,-0.25),palm=(0,0.15,-1),pole=(sg*0.12,1,0.25),curl=0.28,thumb=0.1,wr=(-5,80,16)) for S,sg in SIDES}
        return dict(pelvis_R=Rx(a),pelvis_at=root,foot=feet,hand=hands,neck=0.0,clav={S:(lerp(-0.08,0.10,t),0.10) for S in 'LR'},no_drop=True)
@ex('x_superman')
class Superman(Free):
    title='Superman'; prim=['lower_back','glutes']; sec=['mid_back','rear_delts','hamstrings']; cam=((2.6,-1.5,0.95),(0,-0.1,0.2),42); still=((2.4,-1.6,1.0),(0,-0.1,0.22),42); still_t=1.0
    def build(s,ctx): floor_mat(ctx,(0,-0.05,0),length=2.3)
    def P(s,t,B):
        R=Rx(math.pi/2-0.05*t); root=Vector((0,0.05,0.125)); Tp=lambda v: root+R@(Vector(v)-B.H['spine05']); feet={}
        for S,sg in SIDES:
            hip=Tp(B.L[S]['hip']); ll=B.L[S]['la']+B.L[S]['lb']-0.006; a=lerp(-0.02,0.24,t); z=max(0.075,hip.z+ll*math.sin(a)) if t<0.3 else hip.z+ll*math.sin(a)
            an=hip+Vector((sg*0.05,ll*math.cos(a),0)); an.z=lerp(0.085,hip.z+ll*math.sin(0.24),t); feet[S]=dict(at=tuple(an),fwd=(0,0.75,-0.45+0.55*t),up=(0,-0.45+0.4*t,-0.9),pole=(0,0.1,-1))
        P=dict(pelvis_R=R,pelvis_at=root,flex=lerp(0.02,-0.42,t),neck=lerp(0.0,-0.10,t),foot=feet,clav={S:(0.28,0) for S in 'LR'},no_drop=True)
        sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.045
        P['hand']={S:dict(grip=sh[S]+Vector((sg*0.16,-1,lerp(-0.09,0.22,t))).normalized()*r,fing=(sg*0.10,-1,lerp(-0.02,0.2,t)),palm=(-sg*0.35,0,-1),pole=(sg,0,0.5),curl=0.2,thumb=0.1) for S,sg in SIDES}
        return P
@ex('x_hollow')
class HollowHold(Free):
    title='Hollow hold'; prim=['abs']; sec=['obliques','quads']; orbit=0.4; cam=((2.5,-1.6,0.95),(0,0.0,0.3),42); still=((2.3,-1.6,1.0),(0,0.0,0.3),42); still_t=0.5
    def build(s,ctx): floor_mat(ctx,(0,0.05,0))
    def P(s,t,B):
        br=0.012*math.sin(TAU*t); P=supine(B); P['flex']=0.42+br; P['neck']=0.22; P['flex_dist']=[0.12,0.2,0.24,0.24,0.2]; feet={}
        for S,sg in SIDES:
            hip=B.L[S]['hip']; ll=B.L[S]['la']+B.L[S]['lb']-0.006; a=0.32+br
            feet[S]=dict(space='pelvis',at=tuple(hip+Vector((-sg*0.05,-math.sin(a),-math.cos(a)))*ll),fwd=(0,-0.6,-0.8),up=(0,-0.8,0.6),pole=(0,-1,0))
        P['foot']=feet; P['clav']={S:(0.25,0) for S in 'LR'}; sh,T=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.045; up=T['spine01'].to_3x3()@Vector((0,0.0,1)); hands={}
        for S,sg in SIDES:
            d=(up+Vector((sg*0.10,0,0.28))).normalized(); hands[S]=dict(grip=sh[S]+d*r,fing=d,palm=(-sg,0,0),pole=(sg,0,-0.6),curl=0.2,thumb=0.1)
        P['hand']=hands; return P
@ex('x_wallsit')
class WallSit(Free):
    title='Wall sit'; prim=['quads']; sec=['glutes','calves']; orbit=0.35; cam=((2.5,-2.2,1.05),(0,-0.05,0.7),44); still=((2.3,-2.2,1.1),(0,-0.05,0.7),44); still_t=0.5
    def build(s,ctx):
        import equip; from scene import mat; w=equip.box('wall',(1.5,0.05,1.9),mat('wall',(0.70,0.73,0.77),0.8),0.005); w.location=(0,0.185,0.95)
    def P(s,t,B):
        br=0.010*math.sin(TAU*t)
        P=dict(pelvis_at=(0,0.02,0.56),pelvis_R=Rx(-0.01),flex=-0.02+br,neck=0.02,clav={S:(0.01+br,0) for S in 'LR'},no_drop=True,
               foot={S:dict(at=(sg*0.14,-0.44,0.083),fwd=(sg*0.08,-1,0),up=(0,0,1),pole=(sg*0.12,-1,0.4)) for S,sg in SIDES})
        P['hand']={S:dict(space='pelvis',grip=(sg*0.15,-0.30,1.20),fing=(-sg*0.1,-1,-0.12),palm=(0,0,-1),pole=(sg,0.8,0.0),curl=0.14,thumb=0.1,wr=(-10,35,14)) for S,sg in SIDES}
        return P
@ex('x_highknee')
class HighKnees(Free):
    title='High knees'; prim=['quads','abs']; sec=['calves','glutes']; cycle=True; frames=20; dur=42; cam=((2.5,-2.4,1.15),(0,0,0.95),46); still=((2.4,-2.3,1.2),(0,0,0.95),46); still_t=0.25
    def P(s,ph,B):
        feet={}; hop=0.045*abs(math.sin(TAU*ph))
        for S,sg in SIDES:
            p=(ph+(0 if S=='L' else 0.5))%1; k=max(0,math.sin(TAU*p)); k=k**1.35; pf=0.45*sm(0.05,0.35,1-k)*(1 if k>0.02 else 0.4)
            at=Vector((sg*0.10,0.0,0.105)).lerp(Vector((sg*0.11,-0.20,0.60)),k); a=lerp(0.30,0.18,k)
            feet[S]=dict(at=tuple(at),fwd=(sg*0.05,-math.cos(a),-math.sin(a)),up=(0,-math.sin(a),math.cos(a)),pole=(sg*0.08,-1,0.25),toe=0.30*(1-k))
        w=math.sin(TAU*ph); P=dict(pelvis_at=B.H['spine05']+Vector((0,0.01,-0.03+hop)),pelvis_R=Rx(-0.03)@Rz(-0.08*w),twist=0.20*w,flex=0.05,neck=0.0,neck_turn=-0.10*w,foot=feet,clav={S:(0,0) for S in 'LR'},no_drop=True)
        sh,_=shoulders(B,P); hands={}
        for S,sg in SIDES:
            q=(-w if S=='L' else w); th=0.55*q; el=sh[S]+Vector((sg*0.06,-math.sin(th),-math.cos(th))).normalized()*B.L[S]['a']; fa=th+1.62; d=Vector((-sg*0.12,-math.sin(fa),-math.cos(fa))).normalized()
            hands[S]=dict(grip=el+d*(B.L[S]['b']+0.07),fing=d,palm=(-sg,0,0),pole=nv((sg*0.15,1,-0.4)),curl=0.6)
        P['hand']=hands; return P
@ex('x_legraise')
class LegRaise(Free):
    title='Lying leg raise'; prim=['abs']; sec=['obliques','quads']; cam=((2.4,-1.3,1.15),(0,-0.05,0.4),40); still=((2.2,-1.3,1.2),(0,-0.05,0.4),42); still_t=0.55
    def build(s,ctx): floor_mat(ctx,(0,0.05,0))
    def P(s,t,B):
        P=supine(B); P['neck']=0.12; P['flex']=0.05; feet={}
        for S,sg in SIDES:
            hip=B.L[S]['hip']; ll=B.L[S]['la']+B.L[S]['lb']-0.010; a=lerp(0.07,1.50,t); feet[S]=dict(space='pelvis',at=tuple(hip+Vector((-sg*0.05,-math.sin(a),-math.cos(a)))*ll),fwd=(0,-math.sin(a)-0.75*math.cos(a),-math.cos(a)*0.65+0.75*math.sin(a)),up=(0,-0.65*math.cos(a)+0.6*math.sin(a)*0,1*math.sin(a)+0.75*math.cos(a)),pole=(0,-math.cos(a),math.sin(a)))
            u=Vector((0,-math.sin(a),-math.cos(a))); n=Vector((0,-math.cos(a),math.sin(a))); fw=(u*0.55+n*0.85).normalized(); upv=(n*0.55-u*0.85).normalized(); feet[S]['fwd']=tuple(fw); feet[S]['up']=tuple(upv)
        P['foot']=feet
        P['hand']={S:dict(grip=(sg*0.27,-0.05,0.032),fing=(sg*0.08,-1,0),palm=(0,0,-1),pole=(sg,0,0.2),curl=0.04,thumb=0.0) for S,sg in SIDES}
        return P
@ex('x_slbridge')
class SLBridge(Free):
    title='Single-leg glute bridge'; prim=['glutes']; sec=['hamstrings','abs','lower_back']; cam=((2.4,-1.4,0.95),(0,0.0,0.35),40); still=((2.2,-1.4,1.0),(0,0.0,0.36),42); still_t=1.0
    def build(s,ctx): floor_mat(ctx,(0,0.05,0))
    def P(s,t,B):
        from exercises2 import bridge_pose
        P=bridge_pose(t,B,hands={S:dict(grip=(sg*0.29,-0.02,0.033),fing=(sg*0.05,-1,0),palm=(0,0,-1),pole=(sg,0.2,0.5),curl=0.04,thumb=0.0) for S,sg in SIDES},lift=0.46)
        R=P['pelvis_R']; hip=P['pelvis_at']+R@(B.L['R']['hip']-B.H['spine05']); kn=(P['pelvis_at']+R@(B.L['L']['hip']-B.H['spine05'])); 
        # the free leg stays in line with the working thigh
        ang=lerp(0.72,0.50,t); d=Vector((0,-math.cos(ang),math.sin(ang))); ll=B.L['R']['la']+B.L['R']['lb']-0.012; n=Vector((0,math.sin(ang),math.cos(ang)))
        P['foot']['R']=dict(at=tuple(hip+d*ll),fwd=tuple((n*0.9+d*0.35).normalized()),up=tuple((n*0.35-d*0.9).normalized()),pole=tuple(n)); P['foot']['L']['at']=(0.10,-0.47,0.083); return P
def mix(A,C,k):
    """blend two poses given in world space"""
    P=dict(A); qa=A['pelvis_R'].to_quaternion(); qc=C['pelvis_R'].to_quaternion(); P['pelvis_R']=qa.slerp(qc,k).to_matrix(); P['pelvis_at']=Vector(A['pelvis_at']).lerp(Vector(C['pelvis_at']),k)
    for f in ('flex','neck'): P[f]=lerp(A.get(f,0),C.get(f,0),k)
    P['clav']={S:lerp(A['clav'][S],C['clav'][S],k) for S in 'LR'}; P['no_drop']=True
    for g,ks in (('foot',('at',)),('hand',('grip',))):
        P[g]={}
        for S in 'LR':
            a,c=A[g][S],C[g][S]; h={}
            for q in ('at','grip'):
                if q in a: h[q]=tuple(Vector(a[q]).lerp(Vector(c[q]),k))
            for q in ('fwd','up','pole','fing','palm'):
                if q in a: h[q]=tuple(nv(a[q]).slerp(nv(c[q]),k)) if nv(a[q]).dot(nv(c[q]))>-0.98 else c[q]
            for q in ('toe','curl','thumb'):
                if q in a or q in c: h[q]=lerp(a.get(q,0.0),c.get(q,0.0),k)
            P[g][S]=h
    return P
@ex('x_burpee')
class Burpee(Free):
    title='Burpee'; prim=['quads','chest','abs']; sec=['front_delts','triceps','glutes','calves']; cycle=True; frames=56; dur=56; cam=((3.0,-2.3,1.2),(0,0.15,0.9),44); still=((2.0,-2.1,1.0),(0,0.2,0.4),44); still_t=0.40
    def key(s,B):
        arm=B.L['L']['a']+B.L['L']['b']; dz=B.H['spine05'].z; hy=-0.42
        def feet(y,z,a,toe,lift=0): return {S:dict(at=(sg*0.13,y,z+lift),fwd=(sg*0.05*math.cos(a),-math.cos(a),-math.sin(a)),up=(0,-math.sin(a),math.cos(a)),pole=(sg*0.2,-1,0.1),toe=toe) for S,sg in SIDES}
        down={S:dict(grip=(sg*0.25,hy,0.036),fing=(-sg*0.1,-1,0),palm=(0,0,-1),pole=(sg*0.6,1,0.3),curl=0.05,thumb=0.0) for S,sg in SIDES}
        def air(P,sw,out=0.12):
            sh,_=shoulders(B,P); P['hand']={S:dict(grip=sh[S]+Vector((sg*out,-math.sin(sw),-math.cos(sw))).normalized()*(arm+0.03),fing=(sg*out,-math.sin(sw),-math.cos(sw)),palm=(-sg,0,0.0),pole=lerp((sg*0.6,1,0.1),(sg*1.0,-0.15,-0.25),sm(0.2,2.4,sw)),curl=0.3,thumb=0.2) for S,sg in SIDES}; return P
        c={S:(0,0) for S in 'LR'}
        stand=air(dict(pelvis_R=Rx(0.0),pelvis_at=(0,-0.008,dz-0.012),flex=0.0,neck=0.0,clav=c,foot=feet(0,0.083,0,0)),0.05)
        a=0.55; crouch=dict(pelvis_R=Rx(0.95),pelvis_at=(0,0.13,0.44),flex=0.35,neck=-0.5,clav=c,foot=feet(0.0,0.083+0.105*math.sin(a),a,a),hand=down)
        def plank(shz,ft=0.95):
            L=(B.H['upperarm01.L']-B.H['foot.L']).z; ay=hy+0.02+L*math.cos(math.asin((0.62-0.13)/L)); th=math.asin((shz-0.13)/L); d=Vector((0,-math.cos(th),math.sin(th))); root=Vector((0,ay,0.13))+d*(dz-B.H['foot.L'].z)
            return dict(pelvis_R=Rx(math.pi/2-th),pelvis_at=root,flex=0.0,neck=-0.25,clav={S:(0,lerp(0.15,-0.12,sm(0.25,0.6,shz))) for S in 'LR'},foot={S:dict(at=(sg*0.11,ay,0.13),fwd=(0,-0.55,-1),up=(0,1,-0.55),pole=(0,-0.15,-1),toe=1.25) for S,sg in SIDES},hand=down)
        t=0.9; lift=0.105*math.sin(t)
        toes=air(dict(pelvis_R=Rx(-0.03),pelvis_at=(0,-0.02,dz+lift*0.93),flex=-0.04,neck=0.05,clav={S:(0.25,0) for S in 'LR'},foot=feet(0,0.083+lift,t,t)),2.6)
        fly=air(dict(pelvis_R=Rx(-0.03),pelvis_at=(0,-0.02,dz+lift*0.93+0.20),flex=-0.06,neck=0.08,clav={S:(0.36,0) for S in 'LR'},foot=feet(0,0.083+lift+0.20,t,0.15)),2.95)
        toes2=air(dict(pelvis_R=Rx(0.05),pelvis_at=(0,0.0,dz+lift*0.80),flex=0.0,neck=0.0,clav={S:(0.12,0) for S in 'LR'},foot=feet(0,0.083+lift*0.9,t*0.9,t*0.7)),1.95)
        land=air(dict(pelvis_R=Rx(0.30),pelvis_at=(0,0.10,0.86),flex=0.10,neck=-0.15,clav=c,foot=feet(0,0.083,0,0)),0.9)
        return [(0.0,stand),(0.14,crouch),(0.27,plank(0.62)),(0.38,plank(0.25)),(0.48,plank(0.62)),(0.59,crouch),(0.70,toes),(0.77,fly),(0.84,toes2),(0.92,land),(1.0,stand)]
    def P(s,ph,B):
        if not hasattr(s,'K') or s.KB is not B: s.K=s.key(B); s.KB=B
        for (a,A),(b,C) in zip(s.K,s.K[1:]):
            if a<=ph<=b:
                u=(ph-a)/(b-a); k=u*u*(3-2*u)
                P=mix(A,C,k)
                if (a,b) in ((0.14,0.27),(0.48,0.59)):   # feet hop back and forward
                    for S in 'LR': f=P['foot'][S]; f['at']=(f['at'][0],f['at'][1],f['at'][2]+0.10*math.sin(math.pi*u))
                    P['pelvis_at']=Vector(P['pelvis_at'])+Vector((0,0,0.12*math.sin(math.pi*u)))
                return P
        return s.K[0][1]
