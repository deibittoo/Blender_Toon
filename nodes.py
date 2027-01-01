import bpy

def find_toon_slot(obj):
    """Return the slot index of the object's toon material, or None."""
    for i, m in enumerate(obj.data.materials):
        if m and m.get("is_toon_material"):
            return i
    return None

def find_outline_slot(obj):
    """Return the slot index of the object's outline material, or None."""
    for i, m in enumerate(obj.data.materials):
        if m and m.get("is_toon_outline"):
            return i
    return None

def get_or_create_toon_material(obj):
    """Reuse the object's toon material if it has one, else create a new one."""
    idx = find_toon_slot(obj)
    if idx is not None:
        return obj.data.materials[idx]

    mat = bpy.data.materials.new(name="Toon_Material")
    mat.use_nodes = True
    mat["is_toon_material"] = True
    return mat
def get_or_create_outline_material(outline_color):
    """Reuse the global Toon_Outline material if present, else create it."""
    mat = bpy.data.materials.get("Toon_Outline")
    if mat is None:
        mat = bpy.data.materials.new(name="Toon_Outline")
        mat.use_nodes = True
        mat["is_toon_outline"] = True

    tree = mat.node_tree
    nodes, links = tree.nodes, tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (300, 0)

    emit = nodes.new("ShaderNodeEmission")
    emit.location = (0, 0)
    emit.inputs["Color"].default_value = (*outline_color, 1.0)
    emit.inputs["Strength"].default_value = 1.0

    links.new(emit.outputs["Emission"], out.inputs["Surface"])

    mat.use_backface_culling = True
    if hasattr(mat, "shadow_method"):
        mat.shadow_method = 'NONE'

    return mat

def add_outline(links, nodes, add, final, outline_color, outline_thickness):
    """Fresnel-based outline inside the material."""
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

def setup_hull_outline(obj, toon_slot, outline_color, outline_thickness):
    """Ensure the outline material sits at (toon_slot + 1) and configure the
    Solidify modifier with the relative offset of 1. Deterministic layout:
    we always place the outline right after the toon material."""
    outline_mat = get_or_create_outline_material(outline_color)

    outline_slot = find_outline_slot(obj)
    target_slot = toon_slot + 1

    if outline_slot is None:
        # No outline material on the object yet: insert at target_slot.
        if target_slot < len(obj.data.materials):
            obj.data.materials[target_slot] = outline_mat
        else:
            obj.data.materials.append(outline_mat)
        outline_slot = target_slot
    elif outline_slot != target_slot:
        # Outline exists but is in the wrong slot. Move it next to toon by
        # swapping materials in the target slot.
        other = obj.data.materials[target_slot] if target_slot < len(obj.data.materials) else None
        if target_slot < len(obj.data.materials):
            obj.data.materials[target_slot] = outline_mat
            obj.data.materials[outline_slot] = other
        else:
            obj.data.materials.append(outline_mat)
            obj.data.materials[outline_slot] = None
        outline_slot = target_slot

    mod = obj.modifiers.get("Toon_Outline")
    if mod is None:
        mod = obj.modifiers.new(name="Toon_Outline", type='SOLIDIFY')

    mod.thickness = max(0.001, outline_thickness * 0.1)
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = True
    mod.use_rim_only = False
    mod.material_offset = 1

    if hasattr(obj, "visible_shadow"):
        obj.visible_shadow = True

    obj.data.update()


def remove_hull_outline(obj):
    """Remove the Solidify outline modifier if present."""
    mod = obj.modifiers.get("Toon_Outline")
    if mod is not None:
        obj.modifiers.remove(mod)

def build_toon_material(
    obj,
    mode,
    texture,
    ramp_count,
    ramp_colors,
    outline,
    outline_mode,
    outline_color,
    outline_thickness,
):
    """Create or update the toon material and return it"""

    mat = get_or_create_toon_material(obj)

    # enforcing the toon-mat at slot 0 cause i can :>
    toon_slot = find_toon_slot(obj)
    if toon_slot is None:
        if len(obj.data.materials) == 0:
            obj.data.materials.append(mat)
            toon_slot = 0
        else:
            obj.data.materials[0] = mat
            toon_slot = 0
    obj.active_material_index = toon_slot
    
    remove_hull_outline(obj)
    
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
    else: # classic
        # custom color for each band using color ramp
        n = max(2, min(5, ramp_count))
        used_colors = ramp_colors[:n]

        ramp = add("ShaderNodeValToRGB", (-200, 0))
        ramp.color_ramp.interpolation = "CONSTANT"
        elems = ramp.color_ramp.elements

        LIT_POS = 0.4
        positions = [0.0] + [LIT_POS * i / (n - 1) for i in range(1, n)]

        elems[0].position = positions[0]
        elems[0].color = (*used_colors[0], 1.0)
        elems[1].position = positions[-1]
        elems[1].color = (*used_colors[-1], 1.0)

        for i in range(1, n - 1):
            e = elems.new(positions[i])
            e.color = (*used_colors[i], 1.0)

        links.new(shader_rgb.outputs["Color"], ramp.inputs["Fac"])
        final = ramp.outputs["Color"]

    # Optional image texture
    if texture is not None:
        tex = add("ShaderNodeTexImage", (150, -300))
        tex.image = texture

        tex_mul = add("ShaderNodeMix", (400, -100))
        tex_mul.data_type = "RGBA"
        tex_mul.blend_type = "MULTIPLY"
        tex_mul.clamp_factor = True
        tex_mul.inputs[0].default_value = 1.0

        links.new(final, tex_mul.inputs[6])
        links.new(tex.outputs["Color"], tex_mul.inputs[7])
        final = tex_mul.outputs[2]
    
    # Optional outline
    if outline:
        if outline_mode == "FRESNEL":
            final = add_outline(links, nodes, add, final, outline_color, outline_thickness)
            remove_hull_outline(obj)
        else:
            setup_hull_outline(obj, toon_slot, outline_color, outline_thickness)
    
    links.new(final, out.inputs["Surface"])
    return mat