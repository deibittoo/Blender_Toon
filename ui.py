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

        layout.prop(s, "toon_mode")

        layout.separator()

        if s.toon_mode == "REACTIVE":
            layout.prop(s, "toon_base_color")
            layout.prop(s, "toon_shadow_strength")
        else:
            layout.prop(s, "toon_ramp_count")

            col = layout.column(align=True)
            # shows shadow -> lit
            # additional colors in between based on the count
            # hardcoded af lmao
            if s.toon_ramp_count == 2:
                col.prop(s, "toon_ramp_1")
                col.prop(s, "toon_ramp_2")
            elif s.toon_ramp_count == 3:
                col.prop(s, "toon_ramp_1")
                col.prop(s, "toon_ramp_2")
                col.prop(s, "toon_ramp_3")
            elif s.toon_ramp_count == 4:
                col.prop(s, "toon_ramp_1")
                col.prop(s, "toon_ramp_2")
                col.prop(s, "toon_ramp_3")
                col.prop(s, "toon_ramp_4")
            elif s.toon_ramp_count == 5:
                col.prop(s, "toon_ramp_1")
                col.prop(s, "toon_ramp_2")
                col.prop(s, "toon_ramp_3")
                col.prop(s, "toon_ramp_4")
                col.prop(s, "toon_ramp_5")
        layout.separator()

        # Outline section
        col = layout.column(align=True)
        col.prop(s, "toon_outline")
        if s.toon_outline:
            col.prop(s, "toon_outline_mode")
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