"""Cloth draping with Blender's solver (bpy) over a MakeHuman body."""
import bpy, numpy as np
def _mesh(name,V,F):
    m=bpy.data.meshes.new(name);m.from_pydata(np.c_[V[:,0],-V[:,2],V[:,1]].tolist(),[],[list(map(int,f)) for f in F]);m.update()
    o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o
def drape(V,F,pin,colliders,frames=40,mass=.25,stiff=15,bend=.4,quality=6,gravity=1.,thick=.004,self_col=False,shrink=0,friction=8,air=1.5,pressure=None):
    """V,F cloth (y-up metres); pin weights 0..1; colliders [(V,F)]"""
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    for i,(cv,cf) in enumerate(colliders):
        o=_mesh(f'col{i}',cv,cf);md=o.modifiers.new('c','COLLISION');o.collision.thickness_outer=thick;o.collision.cloth_friction=friction;o.collision.damping=.8
    c=_mesh('cloth',V,F);g=c.vertex_groups.new(name='pin')
    for w in np.unique(np.round(pin,2)):
        if w>0:g.add(np.nonzero(np.round(pin,2)==w)[0].tolist(),float(w),'REPLACE')
    md=c.modifiers.new('cl','CLOTH');s=md.settings;s.quality=quality;s.mass=mass;s.air_damping=air
    s.tension_stiffness=s.compression_stiffness=stiff;s.shear_stiffness=stiff*.4;s.bending_stiffness=bend
    s.tension_damping=s.compression_damping=8;s.shear_damping=8;s.bending_damping=1.
    s.vertex_group_mass='pin';s.shrink_min=shrink;s.effector_weights.gravity=gravity
    k=md.collision_settings;k.collision_quality=3;k.distance_min=thick;k.use_self_collision=self_col;k.self_distance_min=.004
    md.point_cache.frame_start=1;md.point_cache.frame_end=frames;sc.frame_end=frames
    for f in range(1,frames+1):sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();m=c.evaluated_get(dg).to_mesh();n=len(m.vertices);a=np.empty(n*3);m.vertices.foreach_get('co',a);a=a.reshape(-1,3)
    return np.c_[a[:,0],a[:,2],-a[:,1]]
