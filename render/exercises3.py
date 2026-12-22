# v4: corrected Bowflex set-ups, arcs instead of straight lines, true loops, and calisthenics.
import math, bpy
from mathutils import Vector, Matrix
import exercises as X, exercises2 as Y
from exercises import ex, EX, lerp, Rx, Ry, Rz, stand_feet, thumb_dir, shoulders, _BODY, DBMixin
from exercises2 import SIDES, gw, hold_db, bar_in_hands, floor_mat, squat_feet, squat_hips, quad_base, supine, hang, nv, DBs, BB
TAU=2*math.pi
def sm(a,b,x): x=max(0,min(1,(x-a)/(b-a))); return x*x*(3-2*x)
# dumbbells follow the real hand
DBMixin.update=lambda s,t,T,ctx:[hold_db(s.db[S],S,T,_BODY[0]) for S in 'LR'] if hasattr(s,'db') else None
for n in ('x_bbthrust','x_bbrdl','x_bbpress','x_bbfloor','x_bbrow','x_bbcurl','x_bench','x_deadlift','x_hipthrust','x_pullup','x_hang','b3','b5t'): EX[n].bar=True
def turn(P,y0,z0=0.0):
    """turn a pose around to face the machine (+y) and move it to y0"""
    R=Rz(math.pi); o=Vector((0,y0,z0)); f=lambda v:R@Vector(v)+o
    P=dict(P); P['pelvis_R']=R@P['pelvis_R']; P['pelvis_at']=f(P['pelvis_at'])
    for k in ('foot','hand'):
        d={}
        for S,h in P.get(k,{}).items():
            h=dict(h)
            if not h.get('space'):
                for q in ('at','grip'):
                    if q in h: h[q]=f(h[q])
                for q in ('fwd','up','pole','fing','palm','hang_dir'):
                    if q in h: h[q]=R@Vector(h[q])
            d[S]=h
        P[k]=d
    return P
def handle(st,S,T,B,pul):
    Tw=T['wrist.'+S]; R3=Tw.to_3x3(); g=Tw@B.L[S]['grip']; ax=thumb_dir(S,R3@B.L[S]['yh'],R3@B.L[S]['palm'])
    st.set(g,ax,(Vector(pul)-g).normalized())
class Bow:
    used='mid'; seat=True
    def build(s,ctx):
        import equip2; s.bf=equip2.Xtreme2SE(ctx['mm'],seat=s.seat)
        s.h={S:equip2.Stirrup('h'+S,ctx['mm']) for S in 'LR'}; s.c={S:equip2.Cable('c'+S,ctx['mm']['rubber']) for S in 'LR'}
    def update(s,t,T,ctx):
        B=_BODY[0]; P=getattr(s.bf,s.used)
        for S,sg in SIDES:
            pul=P[sg*(-1 if s.face else 1)]; handle(s.h[S],S,T,B,pul); bpy.context.view_layer.update(); s.c[S].set(s.h[S].ring(),pul)
        s.bf.bend(0.12+0.70*t,s.used)
    face=False
@ex('a2')
class ChestPress(Bow):
    title='Bowflex seated chest press'; prim=['chest']; sec=['triceps','front_delts']
    cam=((2.1,-2.5,1.65),(0,0.05,0.98),40); still=((1.75,-2.2,1.7),(0,0,1.0),42); still_t=0.6
    def P(s,t,B):
        feet={S:dict(at=(sg*0.24,-0.62,0.125),fwd=(sg*0.2,-1,0),up=(0,0,1),pole=(sg*0.25,-1,0.4)) for S,sg in SIDES}
        P=dict(pelvis_at=(0,-0.08,0.645),pelvis_R=Rx(-0.10),flex=-0.02,foot=feet,neck=0.1,clav={S:(0,lerp(0.16,-0.10,t)) for S in 'LR'})
        sh,_=shoulders(B,P); hands={}
        for S,sg in SIDES:
            a=lerp(sh[S]+Vector((sg*0.17,-0.20,-0.09)),sh[S]+Vector((-sg*0.05,-0.62,-0.05)),t)+Vector((sg*0.045*math.sin(math.pi*t),0,0))
            hands[S]=dict(grip=a,fing=lerp((-sg*0.1,-1,0.05),(-sg*0.12,-1,0.02),t),palm=(-sg*0.1,0,-1),pole=lerp((sg,0.35,-0.55),(sg,0.2,-0.7),t),curl=0.9)
        P['hand']=hands; return P
@ex('a3')
class SeatedRow(Bow):
    title='Bowflex seated row'; prim=['lats','mid_back']; sec=['biceps','rear_delts']; used='low'; seat=False; face=True
    cam=((2.9,-2.45,1.5),(0.08,-0.62,0.62),37); still=((2.6,-2.75,1.45),(0.05,-0.72,0.6),40); still_t=1.0
    def P(s,t,B):
        feet={S:dict(at=(sg*0.15,-0.70,0.115),fwd=(sg*0.12,-0.30,1),up=(0,1,0.30),pole=(sg*0.25,-0.2,1)) for S,sg in SIDES}
        q=sm(0,0.45,t)     # shoulder blades go first, then the arms
        P=dict(pelvis_at=(0,0,0.125),pelvis_R=Rx(lerp(0.10,-0.06,t)),flex=lerp(0.10,-0.06,t),foot=feet,neck=lerp(-0.05,0.08,t),
               clav={S:(lerp(0.03,-0.05,q),lerp(-0.20,0.24,q)) for S in 'LR'},no_drop=True)
        sh,_=shoulders(B,P); hands={}
        for S,sg in SIDES:
            pul=Vector((sg*0.30,-0.98,0.165)); d=(pul-sh[S]).normalized()
            g0=sh[S]+(Vector((sg*0.20,-0.98,0.42))-sh[S]).normalized()*0.655; g1=Vector((sg*0.235,-0.17,sh[S].z-0.27))
            g=lerp(g0,g1,t); f=(pul-Vector(g)).normalized()
            hands[S]=dict(grip=g,fing=(f.x*0.5,f.y,f.z*0.6),palm=(-sg,0,0),pole=(sg*0.22,1,-0.25),curl=0.92)
        P['hand']=hands; return turn(P,-1.53)
@ex('b3')
class Pulldown(Bow):
    title='Bowflex lat pulldown'; prim=['lats']; sec=['biceps','mid_back','rear_delts']; used='top'; face=True; bar=True
    cam=((1.9,-2.75,1.75),(0,-0.05,1.2),40); still=((1.6,-2.6,1.85),(0,-0.05,1.25),42); still_t=1.0
    def build(s,ctx):
        import equip2; s.bf=equip2.Xtreme2SE(ctx['mm']); s.lb=equip2.LatBar2(ctx['mm']); s.c=[equip2.Cable('c%d'%i,ctx['mm']['rubber']) for i in range(2)]
    def P(s,t,B):
        feet={S:dict(at=(sg*0.33,-0.10,0.083),fwd=(sg*0.35,-1,0),up=(0,0,1),pole=(sg*1.0,-0.75,0.35)) for S,sg in SIDES}
        q=sm(0,0.4,t)
        P=dict(pelvis_at=(0,0,0.648),pelvis_R=Rx(lerp(-0.08,-0.20,t)),flex=lerp(0.0,-0.10,t),foot=feet,neck=lerp(-0.02,0.10,t),
               clav={S:(lerp(0.36,-0.06,q),lerp(0,0.18,t)) for S in 'LR'},no_drop=True)
        sh,_=shoulders(B,P); m=(sh['L']+sh['R'])/2
        r=math.sqrt(max(0.05,(B.L['L']['a']+B.L['L']['b']+0.05)**2-0.35**2)); z0=min(1.76,m.z+r)
        s.b=Vector((0,lerp(m.y-0.12,m.y-0.235,t)-0.03*math.sin(math.pi*t),lerp(z0,m.z+0.075,t)))
        P['hand']={S:dict(grip=s.b+Vector((sg*0.53,0,-0.066)),fing=(sg*0.5,-0.05,0.87),palm=(0,-1,0),pole=lerp((sg,0.1,-0.4),(sg*0.55,0.45,-1),t),curl=0.92) for S,sg in SIDES}
        return turn(P,-0.20)
    def update(s,t,T,ctx):
        B=_BODY[0]; g=(gw('L',T,B)+gw('R',T,B))/2; c=g+Vector((0,0,0.066)); s.lb.set(c); bpy.context.view_layer.update()
        for i,sx in enumerate((1,-1)): s.c[i].set(s.lb.ring(sx),s.bf.top[sx])
        s.bf.bend(0.12+0.72*t,'top')
@ex('b5t')
class Pushdown(Pulldown):
    title='Triceps pushdown'; prim=['triceps']; sec=['forearms']; seat=False
    cam=((2.4,-1.8,1.55),(0.12,-0.12,1.08),37); still=((2.2,-1.9,1.65),(0.1,-0.15,1.1),39); still_t=1.0
    def build(s,ctx):
        import equip2; s.bf=equip2.Xtreme2SE(ctx['mm'],seat=False); s.lb=equip2.LatBar2(ctx['mm']); s.c=[equip2.Cable('c%d'%i,ctx['mm']['rubber']) for i in range(2)]
    def P(s,t,B):
        feet=stand_feet(B,0.14,6); P=dict(pelvis_at=B.H['spine05']+Vector((0,0.03,-0.012)),pelvis_R=Rx(0.13),flex=0.10,neck=-0.05,foot=feet,clav={S:(-0.06,0.05) for S in 'LR'})
        sh,_=shoulders(B,P); hands={}; ph=lerp(1.72,0.16,t)
        for S,sg in SIDES:
            el=sh[S]+Vector((sg*0.02,-0.03,-(B.L[S]['a']-0.01))); d=Vector((0,-math.sin(ph),-math.cos(ph)))
            g=el+d*(B.L[S]['b']+0.075); g.x=sg*0.17
            hands[S]=dict(grip=g,fing=d,palm=(0,math.cos(ph),-math.sin(ph)),pole=(sg*0.25,1,-0.2),curl=0.92)
        P['hand']=hands; return turn(P,-0.60,0.045)
    def update(s,t,T,ctx):
        B=_BODY[0]; c=(gw('L',T,B)+gw('R',T,B))/2; s.lb.set(c); bpy.context.view_layer.update()
        for i,sx in enumerate((1,-1)): s.c[i].set(s.lb.ring(sx),s.bf.top[sx])
        s.bf.bend(0.15+0.55*t,'top')
EX['x_bbcurl'].under=True
for n in ('b2','x_stpress','x_dbbench'): EX[n].bar=True   # dumbbells stay level: the elbow moves, not the wrist
# ---------------------------------------------------------------- arcs
def _latraise(s,t,B):
    cl=lerp(0.0,0.16,sm(0.25,1,t)); P=dict(foot=stand_feet(B),clav={S:(cl,0) for S in 'LR'},neck=0.05,flex=0.03)
    sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.055; hands={}
    for S,sg in SIDES:
        a=lerp(0.16,1.47,t); d=Vector((sg*math.sin(a),-0.20,-math.cos(a))).normalized()
        hands[S]=dict(grip=sh[S]+d*r,fing=d,palm=(-sg*math.cos(a),0,-math.sin(a)),pole=(sg*0.1,1,0.15),curl=0.9)
    P['hand']=hands; return P
EX['a5'].P=_latraise
def _rdfly(s,t,B):
    P=Y.row_hinge(B,t); P['clav']={S:(0.0,lerp(-0.14,0.20,t)) for S in 'LR'}
    sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.055; hands={}
    for S,sg in SIDES:
        a=lerp(0.08,1.42,t); d=Vector((sg*math.sin(a),-0.12,-math.cos(a))).normalized()
        hands[S]=dict(grip=sh[S]+d*r,fing=d,palm=(-sg*math.cos(a),0,-math.sin(a)),pole=(0,0.35,1),curl=0.92)
    P['hand']=hands; return P
EX['x_rdfly'].P=_rdfly
def _bandpull(s,t,B):
    P=dict(foot=stand_feet(B,0.14),neck=0.03,clav={S:(0.02,lerp(-0.12,0.18,t)) for S in 'LR'})
    sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.058; hands={}
    for S,sg in SIDES:
        a=lerp(-0.12,1.45,t); d=Vector((sg*math.sin(a),-math.cos(a),-0.04)).normalized()
        hands[S]=dict(grip=sh[S]+d*r,fing=d,palm=(0,0,-1),pole=(sg*0.5,0.4,-1),curl=0.9)
    P['hand']=hands; s.t=t; return P
EX['x_bandpull'].P=_bandpull
def _tricep(s,t,B):
    P=dict(foot=stand_feet(B),clav={S:(0.30,0) for S in 'LR'},neck=0.02,flex=-0.03)
    sh,_=shoulders(B,P); al=lerp(2.35,0.10,t); d=Vector((0,math.sin(al),math.cos(al))); b=Vector((0,math.cos(al),-math.sin(al)))
    em=(sh['L']+sh['R'])/2+Vector((0,-0.05,0.285)); c=em+d*(B.L['L']['b']+0.035); s.c=c; s.d_=d
    P['hand']={S:dict(grip=c+Vector((sg*0.028,0,0)),fing=b*0.75+Vector((-sg*0.65,0,0)),palm=d,pole=(sg*0.32,-1,0.5),curl=0.35,wr=(0,72,18),pron=(-400,400)) for S,sg in SIDES}
    return P
EX['a6t'].P=_tricep
def _tri_up(s,t,T,ctx):
    import equip; B=_BODY[0]; c=(gw('L',T,B)+gw('R',T,B))/2; equip.set_obj(s.d,c-s.d_*0.055,s.d_,(1,0,0))
EX['a6t'].update=_tri_up
def _trx_up(s,t,T,ctx):
    B=_BODY[0]; ax=[]
    for S,sg in SIDES:
        R3=T['wrist.'+S].to_3x3(); ax.append(thumb_dir(S,R3@B.L[S]['yh'],R3@B.L[S]['palm']))
    s.trx.set([gw('L',T,B),gw('R',T,B)],ax,0.45)
EX['b4'].update=_trx_up; EX['x_trxy'].update=_trx_up
# hands over a pull-up bar: palms forward, knuckles up
def _pullhands(t,sup=False,w=0.30):
    h={}
    for S,sg in SIDES:
        h[S]=dict(grip=(sg*w,-0.03,2.43),under=sup,fing=(0,-0.1,1),palm=(0,1,0) if sup else (0,-1,0),pole=lerp((sg*0.25,-1,0.0),(sg*0.25,-0.35,-1),t) if sup else lerp((sg,0.1,-0.1),(sg*0.8,0.2,-1),t),curl=0.95)
    return h
_op=EX['x_pullup'].P
def _drop(P,B,k):
    # arms really straight at the bottom: lower the body until the shoulder is a full arm length from the bar
    sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.080; dx=0.30-abs(sh['L'].x); need=2.43-math.sqrt(max(0.01,r*r-dx*dx-(sh['L'].y+0.03)**2))
    P['pelvis_at']=Vector(P['pelvis_at'])+Vector((0,0,(need-sh['L'].z)*k)); return P
def _pull(s,t,B):
    P=_op(s,t,B); P['clav']={S:(lerp(0.40,0.02,sm(0,0.45,t)),lerp(0.05,0.18,t)) for S in 'LR'}; P=_drop(P,B,1-sm(0,1,t)); P['hand']=_pullhands(t); return P
EX['x_pullup'].P=_pull
_oh=EX['x_hang'].P
def _hang(s,t,B):
    P=_oh(s,t,B); P['clav']={S:(0.40,0.05) for S in 'LR'}; P=_drop(P,B,1.0); P['hand']=_pullhands(0.0); P['pelvis_R']=Rx(0.06+0.02*math.sin(t*TAU)); return P
EX['x_hang'].P=_hang
@ex('x_chinup')
class ChinUp:
    title='Chin-up'; prim=['lats','biceps']; sec=['mid_back','forearms','abs']; bar=True
    cam=EX['x_pullup'].cam; still=EX['x_pullup'].still; still_t=1.0; build=EX['x_pullup'].build; update=EX['x_pullup'].update
    def P(s,t,B): P=_pull(s,t,B); P['hand']=_pullhands(t,True,0.20); return P
# ---------------------------------------------------------------- true loops
@ex('x_carry')
class Carry(DBs):
    title='Farmer carry'; prim=['forearms','traps']; sec=['abs','glutes','calves']; cycle=True; frames=24; dur=52
    cam=((2.5,-2.4,1.1),(0,0,0.9),46); still=((2.3,-2.3,1.15),(0,0,0.9),46); still_t=0.0
    def P(s,ph,B): return walk(ph,B,arms='carry')
def walk(ph,B,arms,stride=0.27,lift=0.10):
    feet={}
    for S,sg in SIDES:
        p=(ph+(0 if S=='L' else 0.5))%1
        if p<0.60: u=p/0.60; y=lerp(-stride,stride,u); z=0.083; a=lerp(-0.22,0,sm(0,0.18,u))+0.75*sm(0.70,1,u); toe=0.75*sm(0.70,1,u); z+=0.105*math.sin(max(0,a))
        else: u=(p-0.60)/0.40; e=u*u*(3-2*u); y=lerp(stride,-stride,e); a=lerp(0.75,-0.22,sm(0,0.75,u)); toe=0.75*(1-sm(0,0.35,u)); z=0.083+0.105*0.68*(1-sm(0,0.6,u))+lift*math.sin(math.pi*u)
        feet[S]=dict(at=(sg*0.095,y,z),fwd=(sg*0.06,-math.cos(a),-math.sin(a)),up=(0,-math.sin(a),math.cos(a)),pole=(sg*0.08,-1,0.05),toe=toe)
    w=math.cos(TAU*ph)
    P=dict(pelvis_at=B.H['spine05']+Vector((0.022*math.sin(TAU*(ph-0.05)),0,-0.035+0.016*math.cos(2*TAU*(ph-0.30)))),pelvis_R=Rx(0.03)@Rz(0.07*w),twist=-0.14*w,side=0.025*math.sin(TAU*ph),foot=feet,neck=0.02,neck_turn=0.07*w,clav={S:(-0.10,0) for S in 'LR'},no_drop=True)
    P['hand']={S:hang(sg,(sg*0.16,0.02+0.05*sg*w,-1),(-sg,0,0)) for S,sg in SIDES}
    return P
@ex('x_bandwalk')
class BandWalk2(EX['x_bandwalk']):
    title='Lateral band walk'; cycle=True; frames=28; dur=62; still_t=0.25
    def P(s,ph,B):
        # step out with one foot, follow with the other, then back the other way
        def side(p):
            lead=sm(0.0,0.42,p); foll=sm(0.52,0.94,p); return lead,foll,math.sin(math.pi*max(0,min(1,p/0.42))),math.sin(math.pi*max(0,min(1,(p-0.52)/0.42)))
        W=0.24
        if ph<0.5: a,b,la,lb=side(ph*2); xL=0.17+W*a; xR=-0.17+W*b; lL,lR=la,lb
        else: a,b,la,lb=side(ph*2-1); xR=-0.17+W*(1-a); xL=0.17+W*(1-b); lL,lR=lb,la
        feet={'L':dict(at=(xL-W/2,0,0.083+0.05*lL),fwd=(0.12,-1,0),up=(0,0,1),pole=(0.45,-1,0)),'R':dict(at=(xR-W/2,0,0.083+0.05*lR),fwd=(-0.12,-1,0),up=(0,0,1),pole=(-0.45,-1,0))}
        c=(xL+xR)/2-W/2; P=dict(pelvis_at=(c*0.95,0.10,0.90),pelvis_R=Rx(0.30),flex=0.10,neck=-0.25,side=0.04*(lR-lL),foot=feet,clav={S:(0,0) for S in 'LR'})
        P['hand']={S:dict(space='chest',grip=(sg*0.045,-0.27,1.38),fing=(-sg*0.35,-0.35,1),palm=(-sg,0,0.1),pole=(sg*0.6,0.2,-1),curl=0.75) for S,sg in SIDES}
        return P
@ex('x_climber')
class Climber2(EX['x_climber']):
    title='Mountain climber'; cycle=True; frames=22; dur=50; still_t=0.25
    def P(s,ph,B):
        A=Vector((0,0.55,0.13)); k1=0.5-0.5*math.tanh(2.1*math.cos(TAU*ph))/math.tanh(2.1); bob=abs(math.sin(TAU*ph))
        L=(B.H['upperarm01.L']-B.H['foot.L']).z; th=math.asin((0.66-A.z)/L); d=Vector((0,-math.cos(th),math.sin(th)))
        rl=(B.H['spine05']-B.H['foot.L']).z; sy=A.y-L*math.cos(th); feet={}
        root=A+d*rl+Vector((0,0,0.050+0.035*bob))
        for S,sg in SIDES:
            k=k1 if S=='R' else 1-k1; fwdk=(ph if S=='R' else ph+0.5)%1; up=0.07*max(0,math.sin(TAU*fwdk)) if fwdk<0.5 else 0.035*math.sin(TAU*(fwdk-0.5))
            at=Vector((sg*0.12,0.55,0.13)).lerp(Vector((sg*0.13,-0.20,0.20)),k)+Vector((0,0,up))
            q=sm(0.0,0.5,k); feet[S]=dict(at=tuple(at),fwd=(0,lerp(-0.55,-0.30,q),-1),up=(0,1,lerp(-0.55,-0.30,q)),pole=(sg*0.1,lerp(-0.2,-1,q),lerp(-1,-0.4,q)),toe=lerp(1.25,0.5,q))
        hands={S:dict(grip=(sg*0.24,sy,0.036),fing=(-sg*0.1,-1,0),palm=(0,0,-1),pole=(sg*0.4,1,0.3),curl=0.05,thumb=0.0) for S,sg in SIDES}
        return dict(pelvis_R=Rx(math.pi/2-th)@Rz(0.05*math.sin(TAU*ph)),pelvis_at=root,foot=feet,hand=hands,neck=-0.28,flex=0.10,clav={S:(0,-0.14) for S in 'LR'},no_drop=True)
def alt(ph):
    """one side out and back, then the other: returns side, 0..1 extension"""
    p=(ph*2)%1; k=sm(0.04,0.42,p) if p<0.52 else 1-sm(0.52,0.98,p); return ('A' if ph<0.5 else 'B'),k
@ex('x_deadbug')
class DeadBug2(EX['x_deadbug']):
    title='Dead bug'; cycle=True; frames=46; dur=62; still_t=0.24
    def P(s,ph,B):
        P=supine(B); P['neck']=0.12; w,k=alt(ph); feet={}; hands={}
        for S,sg in SIDES:
            kf=k if (S=='R')==(w=='A') else 0; hip=B.L[S]['hip']; ll=B.L[S]['la']+B.L[S]['lb']-0.02
            a=lerp(math.pi/2,0.16,kf); ka=lerp(1.45,0.06,kf)   # hip angle, knee angle: straighten along an arc
            kn=hip+Vector((0,-math.sin(a),-math.cos(a)))*B.L[S]['la']; an=kn+Vector((0,-math.sin(a-ka),-math.cos(a-ka)))*B.L[S]['lb']
            feet[S]=dict(space='pelvis',at=tuple(an),fwd=(0,-1,0.1),up=(0,0.1,1),pole=(0,-1,0.2))
        P['foot']=feet; sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.055
        for S,sg in SIDES:
            ka=k if (S=='L')==(w=='A') else 0; a=lerp(0.0,1.40,ka); d=Vector((sg*0.05,math.sin(a),math.cos(a))).normalized()
            hands[S]=dict(grip=sh[S]+d*r,fing=d,palm=(-sg,0,0),pole=(sg,0,-0.3),curl=0.35)
        P['hand']=hands; return P
@ex('x_birddog')
class BirdDog2(EX['x_birddog']):
    title='Bird dog'; cycle=True; frames=50; dur=62; still_t=0.24
    def P(s,ph,B):
        P=quad_base(B); w,k=alt(ph); R=P['pelvis_R']; root=P['pelvis_at']; Tp=lambda v: root+R@(Vector(v)-B.H['spine05'])
        leg,arm=('R','L') if w=='A' else ('L','R')
        for S,sg in SIDES:
            if S==leg:
                hip=Tp(B.L[S]['hip']); la,lb=B.L[S]['la'],B.L[S]['lb']; b0=Vector(P['foot'][S]['at'])
                a=lerp(0.0,1.60,k); ka=lerp(1.45,0.05,sm(0.1,1,k)); kn=hip+Vector((0,math.sin(a),-math.cos(a)))*la; an=kn+Vector((0,math.sin(a+ka),-math.cos(a+ka)))*lb
                at=b0.lerp(an,sm(0,0.25,k)); z=lerp(-0.12,-1,k)
                P['foot'][S]=dict(at=tuple(at),fwd=(0,lerp(1,0.25,k),z),up=(0,lerp(0.12,-1,k),lerp(-1,-0.25,k)),pole=(0,lerp(-0.25,-0.05,k),-1))
        P['side']=0.0; P['neck']=lerp(-0.05,-0.12,k); sh,_=shoulders(B,P); r=B.L['L']['a']+B.L['L']['b']+0.05
        for S,sg in SIDES:
            if S==arm:
                g0=Vector(P['hand'][S]['grip']); r0=(g0-sh[S]).length; a=lerp(0.0,1.60,k); d=Vector((sg*0.08*k,-math.sin(a),-math.cos(a))).normalized()
                g=g0.lerp(sh[S]+d*lerp(r0-0.03*math.sin(math.pi*k),r,k),sm(0,0.2,k)); q=sm(0.05,0.6,k)
                P['hand'][S]=dict(grip=g,fing=nv(lerp((sg*0.08,-1,0),tuple(d),q)),palm=nv(lerp((0,0,-1),(-sg,0,-0.15),q)),pole=(sg*0.6,0.3,0.3),curl=lerp(0.05,0.22,q),thumb=0.0,wr=(-8,lerp(84,12,q),14),pron=(-400,400))
        return P
