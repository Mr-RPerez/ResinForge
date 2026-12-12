import bpy,os,sys
sys.path.insert(0,os.getcwd())
import resin_forge as rf
rf.register()
c=bpy.context
for gap in [15,20,25]:
    c.scene.rf_settings.gap=gap/100
    bpy.ops.mesh.primitive_cube_add(size=14,location=(0,0,0))
    bpy.ops.rf.cut()
    for i,obj in enumerate(sorted(c.selected_objects,key=lambda o:o.name)):
        if not i and gap!=15: continue
        target=os.path.abspath('kit/'+('socket_%s'%gap if i else 'pin_5mm')+'.stl')
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.ops.wm.stl_export(filepath=target,export_selected_objects=True)
        bpy.ops.wm.stl_import(filepath=target)
        assert abs(rf.volume(c.object)-rf.volume(obj))<.01
        pts=[v.co for v in c.object.data.vertices if abs(v.co.x)<4 and abs(v.co.y)<4]
        assert abs(max(v.x for v in pts)-(2.5+i*gap/100))<.001
        assert abs(max(v.z for v in pts)-(5+i*gap/100))<.001
        print('verified',target)
