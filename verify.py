import bpy,sys,os,tempfile,math
sys.path.insert(0,os.path.dirname(__file__))
import resin_forge as rf
rf.register()
c=bpy.context
m=bpy.ops.mesh
s=c.scene.rf_settings
fails=[]
for case in ['cube','tilted','bust','torus','open','oversize','thin','scaled','empty_center','no_pin']:
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    s.cursor=s.tilt=False
    c.scene.cursor.location=(0,0,0)
    c.scene.cursor.rotation_euler=(0,0,0)
    s.pin=case!='no_pin'
    s.depth=50 if case=='oversize' else 5
    s.scale_mm=1000 if case=='scaled' else 1
    if case=='bust':
        m.primitive_monkey_add()
        ob=c.object
        ob.scale=(24,24,24)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        ob.data.remesh_voxel_size=.55
        bpy.ops.object.voxel_remesh()
        print('faces',len(ob.data.polygons))
    elif case=='tilted':
        m.primitive_ico_sphere_add(subdivisions=5,radius=18,location=(12,2,9))
        s.tilt=True
        c.scene.cursor.rotation_euler.x=.7
    elif case=='open': m.primitive_plane_add(size=30)
    elif case in ['torus','empty_center']:
        m.primitive_torus_add(major_radius=20,minor_radius=9)
        if case=='torus':
            c.scene.cursor.location=(20,0,0)
            s.cursor=True
    else:
        m.primitive_cube_add(size=30/s.scale_mm)
        if case=='thin':
            s.cursor=True
            c.scene.cursor.location=(0,0,9.75)
    src=c.object
    count=len(bpy.data.objects)
    reject=case in ['open','oversize','thin','empty_center']
    try:
        bpy.ops.rf.cut()
        assert not reject,'Unexpected acceptance'
        assert src.hide_get() and len(c.selected_objects)==2
        parts=sorted(c.selected_objects,key=lambda x:x.name)
        with tempfile.TemporaryDirectory() as folder:
            for i,x in enumerate(parts):
                path=os.path.join(folder,str(i)+'.stl')
                bpy.ops.object.select_all(action='DESELECT')
                x.select_set(True)
                bpy.ops.wm.stl_export(filepath=path,export_selected_objects=True,global_scale=s.scale_mm)
                bpy.ops.wm.stl_import(filepath=path)
                v=rf.volume(c.object)
                print(case,i,v,rf.volume(x)*s.scale_mm**3)
                assert abs(v-rf.volume(x)*s.scale_mm**3)<.001*v
                if case in ['cube','scaled']:
                    assert abs(v-[13598.017,13381.100][i])<.01
    except (RuntimeError,ValueError,AssertionError) as err:
        if not (reject and isinstance(err,RuntimeError) and len(bpy.data.objects)==count and not src.hide_get()):
            fails.append(case)
            print('FAIL',case,str(err))
            continue
    print('PASS',case)
rf.unregister()
assert not fails,fails
