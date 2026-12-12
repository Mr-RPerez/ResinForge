import bpy,sys,os
sys.path.insert(0,os.getcwd())
import resin_forge as rf
rf.register()
c=bpy.context
bpy.ops.rf.sample()
src=c.object
assert bpy.ops.rf.cut()=={'FINISHED'}
assert src.hide_get()
pieces=c.selected_objects
for x,name in zip(sorted(pieces,key=lambda x:x.name),['A','B']):
 print(name,rf.volume(x),x.dimensions)
 bpy.ops.object.select_all(action='DESELECT')
 x.select_set(True)
 bpy.ops.wm.stl_export(filepath=os.path.abspath(name+'.stl'),export_selected_objects=True)
s=c.scene.rf_settings
s.tilt=True
c.scene.cursor.rotation_euler.x=.43
bpy.ops.mesh.primitive_uv_sphere_add(radius=19,location=(45,0,0))
assert bpy.ops.rf.cut()=={'FINISHED'}
print('OK')
s.depth=50
bpy.ops.rf.sample()
src=c.object
count=len(bpy.data.objects)
try: bpy.ops.rf.cut()
except RuntimeError: pass
assert len(bpy.data.objects)==count and not src.hide_get()
rf.unregister()
print("REVERSION OK")
