bl_info = {
    "name": "Toon Shader",
    "author": "Nguyen Nam Phuong",
    "version": (1, 0, 2),
    "blender": (5, 1, 0),
    "location": "View3D > Sidebar(N) > Toon",
    "description": "Apply a toon shader with optional outline to active object",
    "category": "Material",
}

from . import properties, operators, ui

modules = (properties, operators, ui)


def register():
    for mod in modules:
        mod.register()


def unregister():
    for mod in reversed(modules):
        mod.unregister()