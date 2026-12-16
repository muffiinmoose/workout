import bpy, math
from mathutils import Vector
def mat(name,color,rough=0.5,metal=0.0,spec=0.5):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*color,1)
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    return m
def setup(res=640, samples=32):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
    sc.cycles.samples=samples; sc.cycles.use_denoising=True
    try: sc.cycles.denoiser='OPENIMAGEDENOISE'
    except: pass
    sc.cycles.max_bounces=4; sc.cycles.diffuse_bounces=2; sc.cycles.glossy_bounces=2; sc.cycles.transmission_bounces=0; sc.cycles.transparent_max_bounces=2
    sc.render.resolution_x=res; sc.render.resolution_y=res; sc.render.film_transparent=True
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(0.62,0.66,0.72,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.25
    # floor shadow catcher
    bpy.ops.mesh.primitive_plane_add(size=30); fl=bpy.context.object; fl.name='floor'; fl.is_shadow_catcher=True
    def area(name,loc,energy,size,color=(1,1,1)):
        l=bpy.data.lights.new(name,'AREA'); l.energy=energy; l.size=size; l.color=color
        o=bpy.data.objects.new(name,l); bpy.context.collection.objects.link(o); o.location=loc
        d=Vector((0,0,1.0))-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); return o
    area('key',(3.0,-3.5,4.2),260,2.5,(1,0.97,0.93))
    area('fill',(-4,-2.5,2.2),90,3.5,(0.9,0.95,1))
    area('rim',(-1.5,4,3.5),260,1.5,(0.95,0.97,1))
    cam=bpy.data.cameras.new('cam'); cam.lens=60; co=bpy.data.objects.new('cam',cam); bpy.context.collection.objects.link(co); sc.camera=co
    return co
def aim(co,loc,target,lens=None):
    co.location=loc; d=Vector(target)-Vector(loc); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    if lens: co.data.lens=lens
def body_material(ob, skin=(0.42,0.46,0.52), shorts=(0.035,0.04,0.05), prim=(0.86,0.16,0.12), sec=(0.98,0.55,0.16), low=None, top=None):
    import fig; FEM=fig.F=='f'
    if low is None: low=0.75 if FEM else 0.80
    if top is None: top=1.115 if FEM else 1.165
    import numpy as np
    m=bpy.data.materials.new('skin'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; Lk=nt.links.new
    b=N['Principled BSDF']; b.inputs['Roughness'].default_value=0.45; b.inputs['Coat Weight'].default_value=0.1
    def ramp(inp,a,bb):
        r=N.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs['From Min'].default_value=a; r.inputs['From Max'].default_value=bb
        Lk(inp,r.inputs['Value']); return r.outputs['Result']
    def mul(x,y,op='MULTIPLY'):
        n=N.new('ShaderNodeMath'); n.operation=op; Lk(x,n.inputs[0]);
        if isinstance(y,float): n.inputs[1].default_value=y
        else: Lk(y,n.inputs[1])
        return n.outputs[0]
    def mix(fac,a,bb):
        n=N.new('ShaderNodeMix'); n.data_type='RGBA'
        Lk(fac,n.inputs['Factor'])
        for k,v in (('A',a),('B',bb)):
            if isinstance(v,tuple): n.inputs[k].default_value=(*v,1)
            else: Lk(v,n.inputs[k])
        return n.outputs['Result']
    rest=N.new('ShaderNodeAttribute'); rest.attribute_name='rest'; rest.attribute_type='GEOMETRY'
    sep=N.new('ShaderNodeSeparateXYZ'); Lk(rest.outputs['Vector'],sep.inputs[0])
    hl=N.new('ShaderNodeAttribute'); hl.attribute_name='hl'; hl.attribute_type='GEOMETRY'
    sc=N.new('ShaderNodeSeparateColor'); Lk(hl.outputs['Color'],sc.inputs[0])
    mp=ramp(sc.outputs['Red'],-0.012,0.012); ms=ramp(sc.outputs['Green'],-0.012,0.012)
    sh=mul(ramp(sep.outputs['Z'],low-0.002,low+0.002), mul(ramp(sep.outputs['Z'],top-0.002,top+0.002),1.0,'SUBTRACT'),'MULTIPLY')
    # 1-x: use subtract with swapped
    inv=N.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1.0; Lk(ramp(sep.outputs['Z'],top-0.002,top+0.002),inv.inputs[1])
    shm=mul(ramp(sep.outputs['Z'],low-0.002,low+0.002),inv.outputs[0])
    ax=N.new('ShaderNodeMath'); ax.operation='ABSOLUTE'; Lk(sep.outputs['X'],ax.inputs[0])
    inv2=N.new('ShaderNodeMath'); inv2.operation='SUBTRACT'; inv2.inputs[0].default_value=1.0; Lk(ramp(ax.outputs[0],0.27,0.29),inv2.inputs[1])
    shm=mul(shm,inv2.outputs[0])
    if FEM:
        inv3=N.new('ShaderNodeMath'); inv3.operation='SUBTRACT'; inv3.inputs[0].default_value=1.0; Lk(ramp(sep.outputs['Z'],1.543,1.548),inv3.inputs[1])
        inv4=N.new('ShaderNodeMath'); inv4.operation='SUBTRACT'; inv4.inputs[0].default_value=1.0; Lk(ramp(ax.outputs[0],0.183,0.19),inv4.inputs[1])
        bra=mul(mul(ramp(sep.outputs['Z'],1.352,1.357),inv3.outputs[0]),inv4.outputs[0])
        shm=mul(shm,bra,'MAXIMUM')
    c=mix(shm,skin,shorts); 
    ms2=mul(ms,0.92); mp2=mul(mp,0.95)
    c=mix(ms2,c,sec); c=mix(mp2,c,prim)
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=0.04; ao.samples=8
    aof=ramp(ao.outputs['AO'],0.0,1.0)
    dark=mix(aof,(0.55,0.55,0.55),(1,1,1))
    cm=N.new('ShaderNodeMix'); cm.data_type='RGBA'; cm.blend_type='MULTIPLY'; cm.inputs['Factor'].default_value=1.0
    Lk(c,cm.inputs['A']); Lk(dark,cm.inputs['B'])
    Lk(cm.outputs['Result'],b.inputs['Base Color'])
    rr=N.new('ShaderNodeMapRange'); Lk(shm,rr.inputs['Value']); rr.inputs['To Min'].default_value=0.45; rr.inputs['To Max'].default_value=0.75
    Lk(rr.outputs['Result'],b.inputs['Roughness'])
    ob.data.materials.clear(); ob.data.materials.append(m)
    if 'hl' not in ob.data.color_attributes: ob.data.color_attributes.new('hl','FLOAT_COLOR','POINT')
    z=np.full(len(ob.data.vertices)*4,-1.0,dtype=np.float32)
    ob.data.color_attributes['hl'].data.foreach_set('color',z)
    return m
def set_hl(ob,prim,sec):
    import numpy as np
    n=len(ob.data.vertices); a=np.zeros((n,4),dtype=np.float32); a[:,0]=prim; a[:,1]=sec; a[:,3]=1
    ob.data.color_attributes['hl'].data.foreach_set('color',a.ravel())
