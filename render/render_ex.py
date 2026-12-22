import sys; sys.path.insert(0,'/home/claude/r3d'); import fig
import bpy,sys,time,math,os; sys.path.insert(0,'/home/claude/r3d')
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
name=args[0]; mode=args[1] if len(args)>1 else 'preview'
bpy.ops.wm.open_mainfile(filepath=fig.p('char.blend'))
import scene, rig, muscles, equip, exercises
res,spp=(300,6) if mode=='preview' else (560,20)
co=scene.setup(res,spp); body=bpy.data.objects['body']; scene.body_material(body)
scene.set_hl(body,muscles.field(exercises.EX[name].prim),muscles.field(exercises.EX[name].sec))
ctx=dict(mm=equip.M()); E=exercises.EX[name](); E.build(ctx); B=rig.Body(); exercises._BODY[0]=B
out=f'{fig.OUT}/{name}'; os.makedirs(out,exist_ok=True)
import motion
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
HELD=('db','bb','ob','kb','mball','latbar2')
def orb(camspec,ph):
    loc,tg,lens=camspec
    if getattr(E,'orbit',0) and ph is not None:
        a=E.orbit*0.5*math.sin(2*math.pi*ph); v=Matrix.Rotation(a,3,'Z')@(Vector(loc)-Vector(tg)); loc=tuple(Vector(tg)+v)
    return loc,tg,lens
def setpose(t,prev=None):
    T=B.pose(motion.pose(E,name,t,B,prev)); E.update(t,T,ctx); return T
def fit(camspec,ts,ph=None):
    """nothing that matters is cut off: widen and re-centre so the body and what it holds stay in frame for the whole move"""
    sc=bpy.context.scene; scene.aim(co,*camspec); co.data.shift_x=co.data.shift_y=0; xs=[];ys=[]
    for t in ts:
        setpose(t); scene.aim(co,*orb(camspec,t if ph is None else ph)); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
        ev=body.evaluated_get(dg); me=ev.to_mesh(); pts=[ev.matrix_world@v.co for v in list(me.vertices)[::23]]; ev.to_mesh_clear()
        for o in bpy.data.objects:
            if o.type in('MESH','CURVE') and o.name.split('.')[0].rstrip('LR').split('_')[0] in HELD: pts+=[o.matrix_world@Vector(c) for c in o.bound_box]
        for p in pts:
            c=w2c(sc,co,p); xs.append(c.x); ys.append(c.y)
    x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys); k=min(1.0,0.90/max(x1-x0,y1-y0)); 
    big=[o for o in bpy.data.objects if o.name.startswith(('tower','post','rk_','rack'))]
    if not big: k=min(1.25,0.90/max(x1-x0,y1-y0))
    cx=(x0+x1)/2-0.5; cy=(y0+y1)/2-0.5
    if big:   # keep the machine in view, only move as far as needed
        k=min(1.0,k); mx=max(0,(x1-x0)*k/2+abs(cx)*k-0.46); my=max(0,(y1-y0)*k/2+abs(cy)*k-0.46); cx=math.copysign(min(abs(cx),mx/k),cx); cy=math.copysign(min(abs(cy),my/k),cy)
    return camspec[2]*k,cx*k,cy*k
def shot(t,camspec,fn,F,prev=None,ph=None):
    setpose(t,prev); loc,tg,_=orb(camspec,ph); scene.aim(co,loc,tg,F[0]); co.data.shift_x,co.data.shift_y=F[1],F[2]
    bpy.context.scene.render.filepath=fn; bpy.ops.render.render(write_still=True)
TL=motion.timeline(name,E); tt=[t for t,_ in TL]
if mode=='preview':
    n=int(args[2]) if len(args)>2 else 5; cyc=getattr(E,'cycle',False)
    F=fit(E.cam,tt[::3]+[1.0 if not cyc else 0.5])
    ts=[i/n for i in range(n)] if cyc else [i/(n-1) for i in range(n)]
    for i,t in enumerate(ts): shot(t,E.cam,f'{out}/p{i}.png',F,None,t)
    if '--still' in args: shot(E.still_t,E.still,f'{out}/pstill.png',fit(E.still,[E.still_t]))
else:
    import json
    F=fit(E.cam,tt[::2]+([1.0] if not getattr(E,'cycle',False) else []))
    lag=2
    for i,(t,d) in enumerate(TL): shot(t,E.cam,f'{out}/f{i:02d}.png',F,tt[(i-lag)%len(tt)],i/len(TL))
    json.dump([d for _,d in TL],open(f'{out}/dur.json','w'))
    bpy.context.scene.render.resolution_x=bpy.context.scene.render.resolution_y=900
    shot(E.still_t,E.still,f'{out}/still.png',fit(E.still,[E.still_t]))
