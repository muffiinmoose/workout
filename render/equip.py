import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix
from scene import mat
def M():
    return dict(
      rubber=mat('rubber',(0.025,0.025,0.028),0.55),
      chrome=mat('chrome',(0.8,0.8,0.82),0.18,1.0),
      frame=mat('frame',(0.05,0.052,0.058),0.35,0.6),
      vinyl=mat('vinyl',(0.02,0.02,0.022),0.4),
      strap=mat('strap',(0.03,0.03,0.032),0.8),
      ruck=mat('ruck',(0.11,0.12,0.085),0.75),
      ruck2=mat('ruck2',(0.03,0.032,0.03),0.8),
      grip=mat('grip',(0.12,0.12,0.13),0.7),
      matblue=mat('matb',(0.07,0.11,0.17),0.8),
      steel=mat('steel',(0.45,0.46,0.48),0.3,1.0),
      accent=mat('accent',(0.75,0.12,0.08),0.4))
def link(ob): bpy.context.collection.objects.link(ob); return ob
def setmat(ob,m):
    ob.data.materials.clear(); ob.data.materials.append(m); return ob
def smooth(ob):
    for p in ob.data.polygons: p.use_smooth=True
    return ob
def cyl(name,r,depth,m,verts=24,base=False):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=verts,radius1=r,radius2=r,depth=depth)
    if base: bmesh.ops.translate(bm,vec=(0,0,depth/2),verts=bm.verts)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob=link(bpy.data.objects.new(name,me)); setmat(ob,m)
    if verts>8: smooth(ob); ob.data.shade_auto_smooth() if hasattr(ob.data,'shade_auto_smooth') else None
    return ob
def box(name,size,m,bevel=0.01,seg=3):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0); bmesh.ops.scale(bm,vec=size,verts=bm.verts)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob=link(bpy.data.objects.new(name,me)); setmat(ob,m)
    if bevel>0:
        b=ob.modifiers.new('bev','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'
        smooth(ob)
        ws=ob.modifiers.new('wn','WEIGHTED_NORMAL'); 
    return ob
def place_between(ob,p0,p1,length_axis_scale=True):
    p0=Vector(p0);p1=Vector(p1); d=p1-p0
    q=d.to_track_quat('Z','Y'); ob.matrix_world=Matrix.LocRotScale(p0,q,Vector((1,1,max(d.length,1e-4))))
def joinobs(name,obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); obs[0].name=name; return obs[0]
def dumbbell(name,mm,head_r=0.062,head_len=0.085,handle=0.13):
    """handle along local X, origin at handle center"""
    parts=[]
    h=cyl(name+'_h',0.0165,handle+0.04,mm['chrome'],24); h.rotation_euler=(0,math.pi/2,0); parts.append(h)
    for s in (-1,1):
        hd=cyl(name+'_hd',head_r,head_len,mm['rubber'],6); hd.rotation_euler=(0,math.pi/2,0); hd.location=(s*(handle/2+head_len/2),0,0)
        b=hd.modifiers.new('bev','BEVEL'); b.width=0.006; b.segments=2
        cap=cyl(name+'_cap',0.026,0.006,mm['chrome'],24); cap.rotation_euler=(0,math.pi/2,0); cap.location=(s*(handle/2+head_len+0.002),0,0)
        parts+= [hd,cap]
    for o in parts: bpy.context.view_layer.objects.active=o
    bpy.context.view_layer.update()
    for o in parts:
        o.data.transform(o.matrix_basis); o.matrix_basis=Matrix.Identity(4)
        for md in o.modifiers: pass
    ob=joinobs(name,parts); return ob
def set_obj(ob,loc,xdir,ydir):
    """orient object local X along xdir, Y along ydir"""
    x=Vector(xdir).normalized(); y=Vector(ydir); y=(y-x*y.dot(x)).normalized(); z=x.cross(y)
    R=Matrix((x,y,z)).transposed(); ob.matrix_world=Matrix.LocRotScale(Vector(loc),R.to_quaternion(),Vector((1,1,1)))
def curve_strap(name,pts,m,w=0.045,t=0.006,closed=False):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'
    sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
    for p,c in zip(sp.points,pts): p.co=(*c,1)
    sp.order_u=3; sp.use_endpoint_u=True; sp.use_cyclic_u=closed
    ob=link(bpy.data.objects.new(name,cu)); setmat(ob,m)
    # rectangle profile via bevel object
    prof=bpy.data.curves.new(name+'_p','CURVE'); ps=prof.splines.new('POLY'); ps.points.add(3)
    for p,c in zip(ps.points,[(-w/2,-t/2,0,1),(w/2,-t/2,0,1),(w/2,t/2,0,1),(-w/2,t/2,0,1)]): p.co=c
    ps.use_cyclic_u=True; po=link(bpy.data.objects.new(name+'_p',prof)); po.hide_render=True
    cu.bevel_mode='OBJECT'; cu.bevel_object=po; cu.twist_mode='MINIMUM'; cu.resolution_u=16
    return ob
def tube(name,pts,r,m,closed=False):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'
    sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
    for p,c in zip(sp.points,pts): p.co=(*c,1)
    sp.order_u=min(3,len(pts)); sp.use_endpoint_u=True; sp.use_cyclic_u=closed
    cu.bevel_depth=r; cu.bevel_resolution=4; cu.resolution_u=12
    ob=link(bpy.data.objects.new(name,cu)); setmat(ob,m); return ob
def _bake(parts):
    bpy.context.view_layer.update()
    for o in parts:
        o.data.transform(o.matrix_basis); o.matrix_basis=Matrix.Identity(4)
def barbell(name,mm,L=1.16):
    """two dumbbells joined by the connector bar; bar along local X, origin at centre"""
    P=[]
    b=cyl(name+'_bar',0.0145,L,mm['chrome'],24); b.rotation_euler=(0,math.pi/2,0); P.append(b)
    for s in (-1,1):
        for k,(x,r,w) in enumerate(((0.43,0.095,0.026),(0.457,0.082,0.024),(0.482,0.07,0.022))):
            hd=cyl(name+'_pl',r,w,mm['rubber'],32); hd.rotation_euler=(0,math.pi/2,0); hd.location=(s*x,0,0); P.append(hd)
        for x in (0.405,0.505):
            c=cyl(name+'_col',0.024,0.022,mm['steel'],24); c.rotation_euler=(0,math.pi/2,0); c.location=(s*x,0,0); P.append(c)
        j=cyl(name+'_join',0.021,0.05,mm['steel'],24); j.rotation_euler=(0,math.pi/2,0); j.location=(s*0.17,0,0); P.append(j)
    _bake(P); return joinobs(name,P)
def kettlebell(name,mm):
    """kettlebell: origin at the top of the handle (where the hand grips), handle across local X, bell toward -Z"""
    P=[]
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=16,radius=0.092)
    me=bpy.data.meshes.new(name+'_b'); bm.to_mesh(me); bm.free(); s=link(bpy.data.objects.new(name+'_b',me)); setmat(s,mm['rubber']); smooth(s)
    s.scale=(1,1,0.94); s.location=(0,0,-0.215); P.append(s)
    base=cyl(name+'_ft',0.058,0.012,mm['rubber'],24); base.location=(0,0,-0.30); P.append(base)
    _bake(P); ob=joinobs(name,P)
    pts=[(-0.068,0,-0.16),(-0.075,0,-0.07)]+[(-0.07*math.cos(math.pi*i/8),0,-0.035+0.035*math.sin(math.pi*i/8)) for i in range(1,8)]+[(0.075,0,-0.07),(0.068,0,-0.16)]
    t=tube(name+'_hd',pts,0.013,mm['steel']); t.parent=ob
    ob.scale=(0.9,0.9,0.9)
    return ob
