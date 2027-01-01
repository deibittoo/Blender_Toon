import bpy


class TOON_PT_panel(bpy.types.Panel):
    bl_label = "Toon Shader"
    bl_idname = "TOON_PT_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Toon"

    def draw(self, context):
        layout = self.layout
        s = context.scene

        layout.prop(s, "toon_base_color")
        layout.prop(s, "toon_custom_shadow")
        if s.toon_custom_shadow:
            layout.prop(s, "toon_shadow_color")

        layout.separator()

        col = layout.column(align=True)
        col.prop(s, "toon_outline")
        if s.toon_outline:
            col.prop(s, "toon_outline_color")
            col.prop(s, "toon_outline_thickness")

        layout.separator()
        layout.operator("toon.apply", icon='MATERIAL')


classes = (TOON_PT_panel,)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)