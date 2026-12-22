import bpy,sys,math,os; sys.path.insert(0,'/home/claude/r3d'); import fig
from mathutils import Vector, Quaternion
bpy.ops.wm.open_mainfile(filepath=fig.p('char.blend'))
import scene, rig, equip, exercises, motion
scene.setup(64,1); B=rig.Body(); exercises._BODY[0]=B
d=math.degrees
def twist(R,ax):
    q=R.to_quaternion(); v=Vector((q.x,q.y,q.z)); p=ax*v.dot(ax)
    a=2*math.atan2(p.length*(1 if v.dot(ax)>=0 else -1),q.w); return d((a+math.pi)%(2*math.pi)-math.pi)
names=[a for a in sys.argv[1:]] or list(exercises.EX)
def measure(T,S):
    L=B.L[S]; el=T['lowerarm01.'+S]@L['el']; wr=T['wrist.'+S]@L['wr']; sh=T['upperarm01.'+S]@L['sh']
    f=(wr-el).normalized(); u=(el-sh).normalized(); Rh=T['wrist.'+S].to_3x3(); y=Rh@L['yh']; p=Rh@L['palm']; th=p.cross(y) if S=='L' else y.cross(p)
    ext=d(math.atan2(f.dot(p),f.dot(y))); dev=d(math.asin(max(-1,min(1,f.dot(th)))))
    # pronation: angle of thumb about forearm, from the elbow hinge
    n=u.cross(f); n=n.normalized() if n.length>1e-3 else Vector((1,0,0))
    q=f.cross(n); pp=p-f*p.dot(f); pr=d(math.atan2(pp.dot(n)*(1 if S=='L' else -1),pp.dot(q)))
    return round(ext),round(dev),round(pr),round(d(u.angle(f)))
if __name__=='__main__':
  for name in names:
    for o in list(bpy.data.objects):
        if o.name not in ('body','rig','cam','key','fill','rim','floor'): bpy.data.objects.remove(o,do_unlink=True)
    E=exercises.EX[name](); mm=equip.M(); E.build(dict(mm=mm)); r={'L':[],'R':[]}
    for t in (0,.25,.5,.75,1):
        P=motion.pose(E,name,t,B); T=B.pose(P)
        for S in 'LR': r[S].append(measure(T,S))
    print(f'{name:11s} L',*r['L'], '' if all(abs(x-y)<6 for A,C in zip(r['L'],r['R']) for x,y in zip(A[:2]+A[3:],C[:2]+C[3:])) else ' R '+str(r['R']))
