import sys; sys.path.insert(0,'/home/claude/r3d'); import fig
import bpy, numpy as np, math
from mathutils import Vector, Matrix
import equip
co=np.load(fig.p('rest.npy'))
_nrm=None
def normals():
    global _nrm
    if _nrm is None:
        me=bpy.data.objects['body'].data; n=np.zeros(len(me.vertices)*3,dtype=np.float32); me.vertices.foreach_get('normal',n); _nrm=n.reshape(-1,3)
    return _nrm
def proj(p,off=0.012):
    p=np.array(p); d=((co-p)**2).sum(1); i=d.argmin(); return tuple(co[i]+normals()[i]*off)
def build(mm):
    objs=[]
    pack=equip.box('pack',(0.31,0.15,0.42),mm['ruck'],0.045,4); pack.location=(0,0.158,1.395); pack.rotation_euler=(-0.14,0,0)
    sub=pack.modifiers.new('sub','SUBSURF'); sub.levels=1; sub.render_levels=2
    objs.append(pack)
    # top grab handle and a compression strap across the pack back
    from mathutils import Euler
    PM=Matrix.LocRotScale(Vector((0,0.158,1.395)),Euler((-0.14,0,0)),Vector((1,1,1)))
    L=lambda pts:[tuple(PM@Vector(p)) for p in pts]
    objs.append(equip.tube('grab',L([(-0.06,0.02,0.2),(-0.05,0.02,0.24),(0.05,0.02,0.24),(0.06,0.02,0.2)]),0.008,mm['ruck2']))
    for z in (-0.07,0.09):
        objs.append(equip.curve_strap('comp',L([(-0.157,0.0,z),(-0.14,0.074,z),(0.0,0.079,z),(0.14,0.074,z),(0.157,0.0,z)]),mm['ruck2'],0.025,0.004))
    for s in (1,-1):
        pts=[(0.075*s,0.115,1.60),proj((0.09*s,0.03,1.75),0.014),proj((0.115*s,-0.12,1.64),0.012),proj((0.14*s,-0.18,1.52)),
             proj((0.165*s,-0.15,1.42)),proj((0.19*s,-0.05,1.37),0.016),(0.155*s,0.10,1.27),(0.14*s,0.12,1.24)]
        objs.append(equip.curve_strap(f'strap{s}',pts,mm['ruck2'],0.05,0.008))
    a=proj((0.11,-0.19,1.55),0.02); b=proj((-0.11,-0.19,1.55),0.02); m=proj((0,-0.17,1.55),0.035)
    objs.append(equip.curve_strap('sternum',[a,m,b],mm['ruck2'],0.022,0.004))
    bpy.context.view_layer.update()
    for o in objs: o['rest']=[list(r) for r in o.matrix_world]
    return objs
def update(objs,T):
    Tc=T['spine01']
    for o in objs:
        R=Matrix(o['rest']); o.matrix_world=Tc@R
