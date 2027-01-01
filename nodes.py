import bpy
import colorsys


def derive_shadow(base, strength):
    """Make a shadow color from the base: shift hue toward blue-purple, more saturated, darker."""
    h, s, v = colorsys.rgb_to_hsv(*base)

    # Move the hue partway toward blue-purple along the shortest path
    target = 0.66
    diff = (target - h + 0.5) % 1.0 - 0.5
    h = (h + diff * 0.3) % 1.0

    # Boost saturation a little
    s = min(1.0, max(s * 1.3, 0.35))

    # Darken the value
    v = v * strength

    return colorsys.hsv_to_rgb(h, s, v)

def get_or_create_toon_material():
    """Reuse an existing Toon_Material if present, otherwise create a new one."""
    mat = bpy.data.materials.get("Toon_Material")
    if mat is None:
        mat = bpy.data.materials.new(name="Toon_Material")
    mat.use_nodes = True
    mat["is_toon_material"] = True
    return mat

def add_outline(links, nodes, add, final, outline_color, outline_thickness):
    """Add outline"""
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
    return mix.outputs[2]
    
def build_toon_material(
    mode,
    base_color,
    shadow_strength,
    ramp_count,
    ramp_colors,
    outline,
    outline_color,
    outline_thickness,
):
    """Create or update the toon material and return it"""

    mat = get_or_create_toon_material()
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

    # Diffuse stays white so the band mask only depends on light
    diffuse.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    links.new(diffuse.outputs["BSDF"], shader_rgb.inputs["Shader"])
    
    if mode == "REACTIVE":
        # reacts to light color, auto-derived shadow
        sep = add("ShaderNodeSeparateColor", (-300, 0))
        sep.mode = "HSV"
        curve = add("ShaderNodeFloatCurve", (-100, -250))
        comb = add("ShaderNodeCombineColor", (150, 0))
        comb.mode = "HSV"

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

        links.new(shader_rgb.outputs["Color"], sep.inputs["Color"])

        value_out = sep.outputs.get("Value", sep.outputs[2])
        hue_out = sep.outputs.get("Hue", sep.outputs[0])
        sat_out = sep.outputs.get("Saturation", sep.outputs[1])

        links.new(value_out, curve.inputs["Value"])
        links.new(curve.outputs["Value"], comb.inputs.get("Value", comb.inputs[2]))
        links.new(hue_out, comb.inputs.get("Hue", comb.inputs[0]))
        links.new(sat_out, comb.inputs.get("Saturation", comb.inputs[1]))

        final = comb.outputs["Color"]

        tint = add("ShaderNodeMix", (350, 0))
        tint.data_type = "RGBA"
        tint.blend_type = "MULTIPLY"
        tint.clamp_factor = True
        tint.inputs[0].default_value = 1.0
        tint.inputs[7].default_value = (*base_color, 1.0)
        links.new(final, tint.inputs[6])
        final = tint.outputs[2]

        chosen_shadow = derive_shadow(tuple(base_color), shadow_strength)

        shadow_mix = add("ShaderNodeMix", (550, -100))
        shadow_mix.data_type = "RGBA"
        shadow_mix.blend_type = "MIX"
        shadow_mix.clamp_factor = True
        shadow_mix.inputs[6].default_value = (*chosen_shadow, 1.0)

        links.new(curve.outputs["Value"], shadow_mix.inputs[0])
        links.new(final, shadow_mix.inputs[7])
        final = shadow_mix.outputs[2]
    else: # classic
        # custom color for each band using color ramp
        n = max(2, min(5, ramp_count))
        used_colors = ramp_colors[:n]

        ramp = add("ShaderNodeValToRGB", (-200, 0))
        ramp.color_ramp.interpolation = "CONSTANT"
        elems = ramp.color_ramp.elements

        positions = [i / (n-1) for i in range(n)]

        elems[0].position = positions[0]
        elems[0].color = (*used_colors[0], 1.0)
        elems[1].position = positions[-1]
        elems[1].color = (*used_colors[-1], 1.0)

        for i in range(1, n - 1):
            e = elems.new(positions[i])
            e.color = (*used_colors[i], 1.0)

        links.new(shader_rgb.outputs["Color"], ramp.inputs["Fac"])
        final = ramp.outputs["Color"]

    # Optional outline
    if outline:
        final = add_outline(links, nodes, add, final, outline_color, outline_thickness)

    links.new(final, out.inputs["Surface"])
    return mat