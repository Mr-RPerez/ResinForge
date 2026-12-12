# SPDX-License-Identifier: GPL-3.0-or-later
bl_info = {"name":"3D Collectors Team | Resin Forge","author":"3D Collectors Team",
 "version":(0,1,1),"blender":(4,3,0),"category":"Mesh","location":"Vista 3D > N > Resin Forge"}
import bpy, bmesh, math
from mathutils import Vector
from bpy.props import FloatProperty, BoolProperty, PointerProperty

class RFSettings(bpy.types.PropertyGroup):
    cursor: BoolProperty(name="Centro en cursor 3D",default=False)
    tilt: BoolProperty(name="Orientar con giro del cursor",default=False)
    pin: BoolProperty(name="Crear espiga y alojamiento",default=True)
    diameter: FloatProperty(name="Diámetro (mm)",min=.5,default=5)
    depth: FloatProperty(name="Largo (mm)",min=.5,default=5)
    gap: FloatProperty(name="Holgura por lado (mm)",min=.01,default=.2,precision=3)
    scale_mm: FloatProperty(name="mm por unidad Blender",min=.001,default=1,precision=3)

def volume(obj):
    bm=bmesh.new()
    try:
        bm.from_mesh(obj.data)
        if not bm.faces or any(not e.is_contiguous for e in bm.edges):
            raise ValueError("Malla abierta o normales inconsistentes. Revisa el modelo o cambia el corte.")
        v=bm.calc_volume(signed=True)
        if v<=0: raise ValueError("Volumen inválido. Revisa normales y posición del corte.")
        return v
    finally: bm.free()

def remove(obj):
    mesh=obj.data
    bpy.data.objects.remove(obj,do_unlink=True)
    if not mesh.users: bpy.data.meshes.remove(mesh)

class RFTest(bpy.types.Operator):
    bl_idname="rf.sample"
    bl_label="Crear muestra de 30 mm"
    bl_options={'REGISTER','UNDO'}
    def execute(self,c):
        s=c.scene.rf_settings
        bpy.ops.mesh.primitive_cube_add(size=30/s.scale_mm,location=c.scene.cursor.location)
        c.object.name="RF • Muestra"
        return {'FINISHED'}

class RFCut(bpy.types.Operator):
    bl_idname="rf.cut"
    bl_label="Separar en dos piezas"
    bl_options={'REGISTER','UNDO'}
    @classmethod
    def poll(cls,c):
        return c.mode=='OBJECT' and c.object and c.object.type=='MESH' and c.object.select_get()
    def execute(self,c):
        src=c.object
        s=c.scene.rf_settings
        mm=s.scale_mm
        r,d,g=s.diameter/2,s.depth,s.gap
        cur=c.scene.cursor
        rot=cur.matrix.to_quaternion() if s.tilt else Vector((0,0,1)).rotation_difference(Vector((0,0,1)))
        n=rot @ Vector((0,0,1))
        made=[]
        def boolean(obj,tool,kind):
            c.view_layer.objects.active=obj
            m=obj.modifiers.new("Resin Forge",'BOOLEAN')
            m.operation=kind
            m.solver='EXACT'
            m.object=tool
            bpy.ops.object.modifier_apply(modifier=m.name)
            bm=bmesh.new()
            try:
                bm.from_mesh(obj.data)
                bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
                bmesh.ops.triangulate(bm,faces=list(bm.faces))
                bm.to_mesh(obj.data)
                obj.data.update()
            finally: bm.free()
            made.remove(tool)
            remove(tool)
        try:
            ev=src.evaluated_get(c.evaluated_depsgraph_get())
            mesh=bpy.data.meshes.new_from_object(ev)
            a=bpy.data.objects.new(src.name+" • A",mesh)
            made.append(a)
            c.collection.objects.link(a)
            mesh.transform(ev.matrix_world)
            from mathutils import Matrix
            mesh.transform(Matrix.Scale(mm,4))
            if ev.matrix_world.to_3x3().determinant()<0: mesh.flip_normals()
            mesh.update()
            tmp=bmesh.new()
            tmp.from_mesh(mesh)
            bmesh.ops.triangulate(tmp,faces=[f for f in tmp.faces if len(f.verts)>3 and any(abs((v.co-f.verts[0].co).dot(f.normal))>.0001 for v in f.verts)],quad_method='FIXED')
            tmp.to_mesh(mesh)
            tmp.free()
            mesh.update()
            v=volume(a)
            c.view_layer.update()
            center=sum((Vector(x) for x in a.bound_box),Vector())/8
            p=cur.location*mm if s.cursor else center
            L=2*((center-p).length+a.dimensions.length)
            b=bpy.data.objects.new(src.name+" • B",mesh.copy())
            made.append(b)
            c.collection.objects.link(b)
            for piece,sign in [(a,-1),(b,1)]:
                bpy.ops.mesh.primitive_cube_add(size=L,location=p+sign*n*L/2,rotation=rot.to_euler())
                tool=c.object
                made.append(tool)
                boolean(piece,tool,'INTERSECT')
            va,vb=volume(a),volume(b)
            if abs(va+vb-v)>v*.001: raise ValueError("Corte inconsistente. Revisa la malla.")
            if s.pin:
                from mathutils.bvhtree import BVHTree
                for side,axis,minimum in [(a,-n,1.0),(b,n,d+g+1.0)]:
                    tree=BVHTree.FromPolygons([v.co for v in side.data.vertices],[f.vertices[:] for f in side.data.polygons])
                    for j in range(33):
                        angle=j*math.pi/16
                        radius=r+g if j<32 else 0
                        start=p+axis*.001+rot @ Vector((radius*math.cos(angle),radius*math.sin(angle),0))
                        hit,normal,idx,length=tree.ray_cast(start,axis)
                        if hit is None or normal.dot(axis)<=0 or length+.001<minimum:
                            raise ValueError("Falta material para el encaje y 1 mm de fondo. Reubica el corte.")
                for piece,R,H,kind,old,sign in [(a,r,d,'UNION',va,1),(b,r+g,d+g,'DIFFERENCE',vb,-1)]:
                    overlap=min(d*.1,r*.1)
                    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=R,depth=H+overlap,
                        location=p+n*((H-overlap)/2),rotation=rot.to_euler())
                    tool=c.object
                    made.append(tool)
                    boolean(piece,tool,kind)
                    expected=32*math.sin(math.pi/32)*R*R*H
                    if abs(sign*(volume(piece)-old)-expected)>expected*.015:
                        raise ValueError("El encaje no cabe. Mueve el cursor o reduce diámetro y largo.")
            bpy.ops.object.select_all(action='DESELECT')
            for piece in (a,b):
                piece.select_set(True)
                piece["rf_mm"]=mm
                piece.data.transform(Matrix.Scale(1/mm,4))
            c.view_layer.objects.active=a
            c.view_layer.update()
            src.hide_set(True)
            self.report({'INFO'},"A y B en posición de montaje. Original oculto en la vista.")
            return {'FINISHED'}
        except Exception as e:
            for obj in reversed(made): remove(obj)
            src.select_set(True)
            c.view_layer.objects.active=src
            self.report({'ERROR'},str(e))
            return {'CANCELLED'}

class RFPanel(bpy.types.Panel):
    bl_label="3D Collectors Team • 0.1.1"
    bl_idname="RF_PT_main"
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category="Resin Forge"
    def draw(self,c):
        l=self.layout
        s=c.scene.rf_settings
        if c.mode!='OBJECT':
            l.label(text="Cambia a modo Objeto")
            return
        l.prop(s,"scale_mm")
        if c.object and c.object.type=='MESH':
            l.label(text="XYZ   "+" × ".join("%.2f"%(x*s.scale_mm) for x in c.object.dimensions)+" mm")
        l.operator("rf.sample")
        box=l.box()
        box.label(text="Plano horizontal por el centro")
        box.prop(s,"cursor")
        box.prop(s,"tilt")
        box.prop(s,"pin")
        if s.pin:
            for k in ("diameter","depth","gap"): box.prop(s,k)
        l.operator("rf.cut",icon='MOD_BOOLEAN')
        l.label(text="Original oculto • Ctrl Z para volver")

classes=(RFSettings,RFTest,RFCut,RFPanel)
def register():
    for cls in classes: bpy.utils.register_class(cls)
    bpy.types.Scene.rf_settings=PointerProperty(type=RFSettings)
def unregister():
    del bpy.types.Scene.rf_settings
    for cls in reversed(classes): bpy.utils.unregister_class(cls)
if __name__=="__main__": register()
