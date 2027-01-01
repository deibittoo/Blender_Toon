import bpy
from .nodes import build_toon_material


class TOON_OT_apply(bpy.types.Operator):
    bl_idname = "toon.apply"
    bl_label = "Apply Toon Shader"
    bl_description = "Create a toon material and assign it to the active object"

    def execute(self, context):
        obj = context.active_object
        if not obj or obj.type != 'MESH':
            self.report({'ERROR'}, "Select a mesh object first")
            return {'CANCELLED'}

        s = context.scene
        mat = build_toon_material(
            base_color=s.toon_base_color,
            use_custom_shadow=s.toon_custom_shadow,
            shadow_color=s.toon_shadow_color,
            outline=s.toon_outline,
            outline_color=s.toon_outline_color,
            outline_thickness=s.toon_outline_thickness,
        )

        if not obj.data.materials:
            obj.data.materials.append(mat)
        else:
            obj.material_slots[obj.active_material_index].material = mat

        self.report({'INFO'}, "Toon shader applied")
        return {'FINISHED'}


classes = (TOON_OT_apply,)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)