import bpy, math, json, statistics, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
height=float(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else .8
scene.frame_set(1);scene.frame_end=50;scene.render.fps=24
nx,ny=25,17
verts=[(-1+2*i/(nx-1),-.5+j/(ny-1),1.5-.025*math.sin(math.pi*j/(ny-1))) for j in range(ny) for i in range(nx)]
faces=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
me=bpy.data.meshes.new('regular quad cloth');me.from_pydata(verts,[],faces);me.update()
o=bpy.data.objects.new('fabric',me);scene.collection.objects.link(o)
bpy.context.view_layer.objects.active=o;o.select_set(True)
pinned=list(range(nx))+list(range((ny-1)*nx,ny*nx));vg=o.vertex_groups.new(name='Pin edges');vg.add(pinned,1,'REPLACE')
mod=o.modifiers.new('Cloth','CLOTH');mod.settings.vertex_group_mass=vg.name;mod.settings.quality=8;mod.settings.mass=.3;mod.settings.tension_stiffness=15;mod.settings.compression_stiffness=15;mod.settings.shear_stiffness=5;mod.settings.bending_stiffness=.4;mod.point_cache.frame_start=1;mod.point_cache.frame_end=50
# A simple stationary collision floor below the hanging cloth.
bpy.ops.mesh.primitive_plane_add(size=5,location=(0,0,height));floor=bpy.context.object;floor.name='collision ground';floor.modifiers.new('Collision','COLLISION')
mod.collision_settings.distance_min=.003
floor.collision.thickness_outer=.003
frames=[]
for f in range(1,51):
 scene.frame_set(f)
 if f in [1,10,20,30,40,50]:
  ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
  mesh=ev.to_mesh(); xyz=[v.co.copy() for v in mesh.vertices];ev.to_mesh_clear()
  pts=[xyz[i] for i in pinned]; center=xyz[(ny//2)*nx+nx//2]
  edges=[(i,(i+1)) for i in range(nx*ny) if i%nx<nx-1]+[(i,i+nx) for i in range(nx*(ny-1))]
  stretch=max(((xyz[a]-xyz[b]).length/(Vector(verts[a])-Vector(verts[b])).length-1) for a,b in edges)
  frames.append(dict(frame=f,center_z=center.z,min_z=min(v.z for v in xyz),pin_max_drift=max((xyz[i]-Vector(verts[i])).length for i in pinned),max_edge_extension=stretch))
print('CLOTH_RESULT',json.dumps(dict(collider_height=height,vertices=len(verts),faces=len(faces),pinned_vertices=len(pinned),frames=frames)))
