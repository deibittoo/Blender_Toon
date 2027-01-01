import bpy
from bpy.props import BoolProperty, FloatProperty, FloatVectorProperty

PROP_NAMES = (
    "toon_base_color",
    "toon_custom_shadow",
    "toon_shadow_color",
    "toon_outline",
    "toon_outline_color",
    "toon_outline_thickness",
)


def register():
    bpy.types.Scene.toon_base_color = FloatVectorProperty(
        name="Base Color",
        subtype='COLOR',
        size=3,
        min=0.0, max=1.0,
        default=(0.8, 0.2, 0.2),
    )
    bpy.types.Scene.toon_custom_shadow = BoolProperty(
        name="Custom Shadow",
        description="Tint the shadows with the Shadow Color",
        default=False,
    )
    bpy.types.Scene.toon_shadow_color = FloatVectorProperty(
        name="Shadow Color",
        subtype='COLOR',
        size=3,
        min=0.0, max=1.0,
        default=(0.45, 0.40, 0.60),
    )
    bpy.types.Scene.toon_outline = BoolProperty(
        name="Outline",
        default=True,
    )
    bpy.types.Scene.toon_outline_color = FloatVectorProperty(
        name="Outline Color",
        subtype='COLOR',
        size=3,
        min=0.0, max=1.0,
        default=(0.0, 0.0, 0.0),
    )
    bpy.types.Scene.toon_outline_thickness = FloatProperty(
        name="Outline Thickness",
        description="Higher value gives a thicker outline",
        min=0.0, max=1.0,
        default=0.1,
    )


def unregister():
    for attr in PROP_NAMES:
        if hasattr(bpy.types.Scene, attr):
            delattr(bpy.types.Scene, attr)