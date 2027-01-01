import bpy
import colorsys


def derive_shadow(base):
    """Make a shadow color from the base: shift hue toward blue-purple, more saturated, darker."""
    h, s, v = colorsys.rgb_to_hsv(*base)

    # Move the hue partway toward blue-purple along the shortest path
    target = 0.66
    diff = (target - h + 0.5) % 1.0 - 0.5
    h = (h + diff * 0.3) % 1.0

    # Boost saturation a little
    s = min(1.0, max(s * 1.3, 0.35))

    # Darken the value
    v = v * 0.5 

    return colorsys.hsv_to_rgb(h, s, v)


def build_toon_material(base_color, use_custom_shadow, shadow_color, outline, outline_color, outline_thickness):
    """Create a new toon material and return it"""

    mat = bpy.data.materials.new(name="Toon_Material")
    mat.use_nodes = True
    tree = mat.node_tree
    nodes, links = tree.nodes, tree.links
    nodes.clear()

    def add(node_type, loc):
        n = nodes.new(node_type)
        n.location = loc
        return n

    out = add("ShaderNodeOutputMaterial", (1000, 0))
    diffuse = add("ShaderNodeBsdfDiffuse", (-700, 0))
    shader_rgb = add("ShaderNodeShaderToRGB", (-500, 0))
    sep = add("ShaderNodeSeparateColor", (-300, 0))
    sep.mode = "HSV"
    curve = add("ShaderNodeFloatCurve", (-100, -250))
    comb = add("ShaderNodeCombineColor", (150, 0))
    comb.mode = "HSV"

    # Diffuse stays white so the band mask only depends on light
    diffuse.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)

    # Float curve on the Value channel that creates the toon bands
    points = [
        (0.00, 0.00),
        (0.25, 0.03),
        (0.25, 0.40),
        (0.50, 0.40),
        (0.50, 0.85),
        (1.00, 1.00),
    ]
    c = curve.mapping.curves[0]

    c.points[0].location = points[0]
    c.points[1].location = points[-1]
    for x, y in points[1:-1]:
        c.points.new(x, y)

    for p in c.points:
        p.handle_type = 'VECTOR'

    curve.mapping.update()

    # Main toon chain
    links.new(diffuse.outputs["BSDF"], shader_rgb.inputs["Shader"])
    links.new(shader_rgb.outputs["Color"], sep.inputs["Color"])

    value_out = sep.outputs.get("Value", sep.outputs[2])
    hue_out = sep.outputs.get("Hue", sep.outputs[0])
    sat_out = sep.outputs.get("Saturation", sep.outputs[1])

    links.new(value_out, curve.inputs["Value"])
    links.new(curve.outputs["Value"], comb.inputs.get("Value", comb.inputs[2]))
    links.new(hue_out, comb.inputs.get("Hue", comb.inputs[0]))
    links.new(sat_out, comb.inputs.get("Saturation", comb.inputs[1]))

    final = comb.outputs["Color"]

    # Multiply the banded light by the base color (after the mask)
    tint = add("ShaderNodeMix", (350, 0))
    tint.data_type = "RGBA"
    tint.blend_type = "MULTIPLY"
    tint.clamp_factor = True
    tint.inputs[0].default_value = 1.0
    tint.inputs[7].default_value = (*base_color, 1.0)
    links.new(final, tint.inputs[6])
    final = tint.outputs[2]

    # Shadow color: the picker if Custom Shadow is on, otherwise the derived one
    if use_custom_shadow:
        chosen_shadow = tuple(shadow_color)
    else:
        chosen_shadow = derive_shadow(tuple(base_color))

    # Dark bands use the shadow color, lit bands keep the tinted light
    # greater = add("ShaderNodeMath", (170, -250))
    # greater.operation = "GREATER_THAN"
    # greater.inputs[1].default_value = 0.5

    shadow_mix = add("ShaderNodeMix", (550, -100))
    shadow_mix.data_type = "RGBA"
    shadow_mix.blend_type = "MIX"
    shadow_mix.clamp_factor = True
    shadow_mix.inputs[6].default_value = (*chosen_shadow, 1.0)

    links.new(curve.outputs["Value"], shadow_mix.inputs[0])
    # links.new(greater.outputs["Value"], shadow_mix.inputs[0])
    links.new(final, shadow_mix.inputs[7])
    final = shadow_mix.outputs[2]

    # Optional outline
    if outline:
        fresnel = add("ShaderNodeFresnel", (-100, 250))
        fresnel.inputs["IOR"].default_value = 0.96

        ramp = add("ShaderNodeValToRGB", (150, 250))
        ramp.color_ramp.interpolation = "CONSTANT"
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
        ramp.color_ramp.elements[1].position = 1.0 - outline_thickness
        ramp.color_ramp.elements[1].color = (1, 1, 1, 1)

        mix = add("ShaderNodeMix", (800, 0))
        mix.data_type = "RGBA"
        mix.blend_type = "MIX"
        mix.clamp_factor = True
        mix.inputs[7].default_value = (*outline_color, 1.0)

        links.new(fresnel.outputs["Factor"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], mix.inputs[0])
        links.new(final, mix.inputs[6])
        final = mix.outputs[2]

    links.new(final, out.inputs["Surface"])
    return mat