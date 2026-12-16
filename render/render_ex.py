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
def shot(t,camspec,fn,orbit_t=None):
    T=B.pose(E.P(t,B)); E.update(t,T,ctx)
    loc,tg,lens=camspec
    if getattr(E,'orbit',0) and orbit_t is not None:
        import math
        from mathutils import Vector, Matrix
        a=E.orbit*(orbit_t-0.5); v=Vector(loc)-Vector(tg); v=Matrix.Rotation(a,3,'Z')@v; loc=tuple(Vector(tg)+v)
    scene.aim(co,loc,tg,lens); bpy.context.scene.render.filepath=fn; bpy.ops.render.render(write_still=True)
if mode=='preview':
    ts=[float(x) for x in args[2].split(',')] if len(args)>2 else [0,0.5,1]
    for i,t in enumerate(ts): shot(exercises.ease(t),E.cam,f'{out}/p{i}.png',exercises.ease(t))
    shot(E.still_t,E.still,f'{out}/pstill.png')
else:
    n=int(args[2]) if len(args)>2 else 12
    for i in range(n): shot(exercises.ease(i/(n-1)),E.cam,f'{out}/f{i:02d}.png',exercises.ease(i/(n-1)))
    bpy.context.scene.render.resolution_x=bpy.context.scene.render.resolution_y=900
    shot(E.still_t,E.still,f'{out}/still.png')
