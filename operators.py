import os
import bpy
from .nodes import build_toon_material, get_or_create_toon_material


class TOON_OT_apply(bpy.types.Operator):
    bl_idname = "toon.apply"
    bl_label = "Apply Toon Shader"
    bl_description = "Create or update a toon material and assign it to the active object"

    def execute(self, context):
        obj = context.active_object
        if not obj or obj.type != 'MESH':
            self.report({'ERROR'}, "Select a mesh object first")
            return {'CANCELLED'}

        s = context.scene
        ramp_colors = [
            s.toon_ramp_1,
            s.toon_ramp_2,
            s.toon_ramp_3,
            s.toon_ramp_4,
            s.toon_ramp_5,
        ]

        # Load the image from the chosen file path, if one was given
        texture = None
        if s.toon_texture_path:
            path = bpy.path.abspath(s.toon_texture_path)
            if os.path.isfile(path):
                texture = bpy.data.images.load(path, check_existing=True)
            else:
                self.report({'WARNING'}, f"Texture file not found: {path}")

        mat = get_or_create_toon_material(obj)
        if len(obj.material_slots) == 0:
            obj.data.materials.append(mat)
        else:
            obj.material_slots[obj.active_material_index].material = mat

        build_toon_material(
            obj,
            mode=s.toon_mode,
            texture=texture,
            ramp_count=s.toon_ramp_count,
            ramp_colors=ramp_colors,
            outline=s.toon_outline,
            outline_mode=s.toon_outline_mode,
            outline_color=s.toon_outline_color,
            outline_thickness=s.toon_outline_thickness,
        )

        self.report({'INFO'}, "Toon shader applied")
        return {'FINISHED'}


classes = (TOON_OT_apply,)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)