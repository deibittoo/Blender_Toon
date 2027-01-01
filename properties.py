import bpy
from bpy.props import BoolProperty, FloatProperty, FloatVectorProperty, EnumProperty, IntProperty

PROP_NAMES = (
    "toon_mode",
    "toon_base_color",
    "toon_shadow_strength",
    "toon_ramp_count",
    "toon_ramp_1",
    "toon_ramp_2",
    "toon_ramp_3",
    "toon_ramp_4",
    "toon_ramp_5",
    "toon_outline",
    "toon_outline_mode",
    "toon_outline_color",
    "toon_outline_thickness",
)

def register():
    bpy.types.Scene.toon_mode = EnumProperty(
        name="Mode",
        description="Toon shading mode",
        items=[
            ('REACTIVE', "Reactive (Light Color)", "React to light color, auto-derived shadow"),
            ('CLASSIC', "Classic (ColorRamp)", "Fixed color bands using custom ramp colors"),
        ],
        default='REACTIVE',
    )
    bpy.types.Scene.toon_base_color = FloatVectorProperty(
        name="Base Color",
        subtype='COLOR',
        size=3,
        min=0.0, max=1.0,
        default=(0.8, 0.2, 0.2),
    )
    bpy.types.Scene.toon_shadow_strength = FloatProperty(
        name="Shadow Strength",
        description="How dark the derived shadow is (lower = darker)",
        min=0.1, max=0.9,
        default=0.5,
    )
    bpy.types.Scene.toon_ramp_count = IntProperty(
        name="Color Stops",
        description="Number of bands (2-5)",
        min=2, max=5,
        default=3
    )
    bpy.types.Scene.toon_ramp_1 = FloatVectorProperty(
        name="Stop 1",
        subtype='COLOR', size=3, min=0.0, max=1.0,
        default=(0.20, 0.15, 0.35),
    )
    bpy.types.Scene.toon_ramp_2 = FloatVectorProperty(
        name="Stop 2",
        subtype='COLOR', size=3, min=0.0, max=1.0,
        default=(0.55, 0.35, 0.40),
    )
    bpy.types.Scene.toon_ramp_3 = FloatVectorProperty(
        name="Stop 3",
        subtype='COLOR', size=3, min=0.0, max=1.0,
        default=(0.85, 0.60, 0.55),
    )
    bpy.types.Scene.toon_ramp_4 = FloatVectorProperty(
        name="Stop 4",
        subtype='COLOR', size=3, min=0.0, max=1.0,
        default=(1.00, 0.85, 0.75),
    )
    bpy.types.Scene.toon_ramp_5 = FloatVectorProperty(
        name="Stop 5",
        subtype='COLOR', size=3, min=0.0, max=1.0,
        default=(1.00, 0.95, 0.90),
    )
    bpy.types.Scene.toon_outline = BoolProperty(
        name="Outline",
        default=True,
    )
    bpy.types.Scene.toon_outline_mode = EnumProperty(
        name="Outline Mode",
        description="How the outline is generated",
        items=[
            ('FRESNEL', "Fresnel (Node)", "Fresnel-based outline inside the material"),
            ('HULL', "Backface Culling (Solidify)", "Inverted hull using Solidify + unlit outline material"),
        ],
        default='FRESNEL',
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
        min=0.0, max=0.99,
        default=0.1,
    )

def unregister():
    for attr in PROP_NAMES:
        if hasattr(bpy.types.Scene, attr):
            delattr(bpy.types.Scene, attr)