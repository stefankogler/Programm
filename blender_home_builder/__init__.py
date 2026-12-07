bl_info = {
    "name": "Home Builder",
    "author": "Programm",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar (N) > Home Builder",
    "description": "Generate parametric houses: walls with window/door openings, floors, roof",
    "category": "Add Mesh",
}

import bpy
import bmesh
from bpy.props import (FloatProperty, IntProperty, EnumProperty, BoolProperty)
from bpy.types import Operator, Panel, PropertyGroup


# ---------------------------------------------------------------- geometry
def _grid_wall(bm, p0, p1, height, z0, openings):
    """Wall panel from p0 to p1 (xy tuples) with rectangular holes.
    openings: list of (center_t, width, sill, h) with center_t in metres along wall."""
    from mathutils import Vector
    a, b = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
    length = (b - a).length
    d = (b - a).normalized()
    xs, zs = {0.0, length}, {0.0, height}
    for c, w, s, h in openings:
        xs.update((c - w / 2, c + w / 2))
        zs.update((s, s + h))
    xs, zs = sorted(xs), sorted(zs)
    verts = {}

    def v(i, j):
        if (i, j) not in verts:
            pos = a + d * xs[i]
            verts[(i, j)] = bm.verts.new((pos.x, pos.y, z0 + zs[j]))
        return verts[(i, j)]

    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(abs(cx - c) < w / 2 and s < cz < s + h for c, w, s, h in openings):
                continue
            try:
                bm.faces.new((v(i, j), v(i + 1, j), v(i + 1, j + 1), v(i, j + 1)))
            except ValueError:
                pass


def _spread(length, count, width, margin=0.6):
    """Evenly spaced centres for `count` openings of `width` along `length`."""
    if count <= 0:
        return []
    usable = length - 2 * margin
    return [margin + usable * (k + 0.5) / count for k in range(count)]


def build_house(p):
    W, D, H = p.width, p.depth, p.floor_height
    hx, hy = W / 2, D / 2
    sides = [  # (start, end, length, side-name)
        ((-hx, -hy), (hx, -hy), W, "front"),
        ((hx, -hy), (hx, hy), D, "right"),
        ((hx, hy), (-hx, hy), W, "back"),
        ((-hx, hy), (-hx, -hy), D, "left"),
    ]
    objs = []

    # walls ---------------------------------------------------------
    bm = bmesh.new()
    for floor in range(p.floors):
        z0 = floor * H
        for p0, p1, length, name in sides:
            ops = []
            n = p.windows_x if name in ("front", "back") else p.windows_y
            for c in _spread(length, n, p.window_width):
                ops.append((c, p.window_width, p.window_sill, p.window_height))
            if name == "front" and floor == 0:
                ops = [o for o in ops if abs(o[0] - length / 2) > (p.window_width + p.door_width) / 2]
                if p.door:
                    ops.append((length / 2, p.door_width, 0.0, p.door_height))
            _grid_wall(bm, p0, p1, H, z0, ops)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    me = bpy.data.meshes.new("HouseWalls")
    bm.to_mesh(me)
    bm.free()
    walls = bpy.data.objects.new("House_Walls", me)
    mod = walls.modifiers.new("Thickness", 'SOLIDIFY')
    mod.thickness = p.wall_thickness
    mod.offset = -1  # grow inward
    objs.append(walls)

    # floor slabs ---------------------------------------------------
    bm = bmesh.new()
    for floor in range(p.floors):
        r = bmesh.ops.create_cube(bm, size=1.0)
        for vv in r["verts"]:
            vv.co.x *= W
            vv.co.y *= D
            vv.co.z = floor * H + vv.co.z * 0.2 - 0.1
    me = bpy.data.meshes.new("HouseFloors")
    bm.to_mesh(me)
    bm.free()
    objs.append(bpy.data.objects.new("House_Floors", me))

    # roof ----------------------------------------------------------
    top = p.floors * H
    o = p.roof_overhang
    bm = bmesh.new()
    rx, ry = hx + o, hy + o
    if p.roof == 'FLAT':
        r = bmesh.ops.create_cube(bm, size=1.0)
        for vv in r["verts"]:
            vv.co.x *= 2 * rx
            vv.co.y *= 2 * ry
            vv.co.z = top + 0.15 + vv.co.z * 0.3
    else:
        import math
        rise = rx * math.tan(math.radians(p.roof_pitch))  # ridge runs along Y
        pts = [(-rx, -ry, top), (rx, -ry, top), (0, -ry, top + rise),
               (-rx, ry, top), (rx, ry, top), (0, ry, top + rise)]
        vs = [bm.verts.new(q) for q in pts]
        for f in ((0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)):
            bm.faces.new([vs[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("HouseRoof")
    bm.to_mesh(me)
    bm.free()
    roof = bpy.data.objects.new("House_Roof", me)
    objs.append(roof)

    return objs


# ---------------------------------------------------------------- props
class HB_Props(PropertyGroup):
    width: FloatProperty(name="Width (X)", default=10.0, min=3.0, unit='LENGTH')
    depth: FloatProperty(name="Depth (Y)", default=8.0, min=3.0, unit='LENGTH')
    floors: IntProperty(name="Floors", default=2, min=1, max=10)
    floor_height: FloatProperty(name="Floor height", default=2.8, min=2.0, unit='LENGTH')
    wall_thickness: FloatProperty(name="Wall thickness", default=0.3, min=0.05, max=1.0, unit='LENGTH')
    windows_x: IntProperty(name="Windows front/back", default=3, min=0, max=10)
    windows_y: IntProperty(name="Windows sides", default=2, min=0, max=10)
    window_width: FloatProperty(name="Window width", default=1.2, min=0.3, unit='LENGTH')
    window_height: FloatProperty(name="Window height", default=1.3, min=0.3, unit='LENGTH')
    window_sill: FloatProperty(name="Window sill", default=0.9, min=0.0, unit='LENGTH')
    door: BoolProperty(name="Front door", default=True)
    door_width: FloatProperty(name="Door width", default=1.1, min=0.6, unit='LENGTH')
    door_height: FloatProperty(name="Door height", default=2.1, min=1.8, unit='LENGTH')
    roof: EnumProperty(name="Roof", items=[('GABLE', "Gable", ""), ('FLAT', "Flat", "")], default='GABLE')
    roof_pitch: FloatProperty(name="Pitch (deg)", default=35.0, min=5.0, max=70.0)
    roof_overhang: FloatProperty(name="Overhang", default=0.4, min=0.0, unit='LENGTH')


class HB_OT_build(Operator):
    bl_idname = "mesh.home_builder_build"
    bl_label = "Build House"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        p = context.scene.home_builder
        if p.window_height + p.window_sill > p.floor_height - 0.2:
            self.report({'ERROR'}, "Window sill + height exceeds floor height")
            return {'CANCELLED'}
        if p.door and p.door_height > p.floor_height - 0.2:
            self.report({'ERROR'}, "Door taller than floor")
            return {'CANCELLED'}
        coll = bpy.data.collections.new("House")
        context.scene.collection.children.link(coll)
        for ob in build_house(p):
            coll.objects.link(ob)
            ob.location = context.scene.cursor.location
        return {'FINISHED'}


class HB_PT_panel(Panel):
    bl_label = "Home Builder"
    bl_idname = "HB_PT_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Home Builder"

    def draw(self, context):
        p = context.scene.home_builder
        col = self.layout.column(align=True)
        for name in ("width", "depth", "floors", "floor_height", "wall_thickness"):
            col.prop(p, name)
        col.separator()
        for name in ("windows_x", "windows_y", "window_width", "window_height", "window_sill",
                     "door", "door_width", "door_height"):
            col.prop(p, name)
        col.separator()
        col.prop(p, "roof")
        if p.roof == 'GABLE':
            col.prop(p, "roof_pitch")
        col.prop(p, "roof_overhang")
        self.layout.operator("mesh.home_builder_build", icon='HOME')


classes = (HB_Props, HB_OT_build, HB_PT_panel)


def register():
    for c in classes:
        bpy.utils.register_class(c)
    bpy.types.Scene.home_builder = bpy.props.PointerProperty(type=HB_Props)


def unregister():
    del bpy.types.Scene.home_builder
    for c in reversed(classes):
        bpy.utils.unregister_class(c)


if __name__ == "__main__":
    register()
