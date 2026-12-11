import bpy
for s in bpy.data.scenes:
    print("== scene:", s.name, "active=", s.name == bpy.context.scene.name, "count=", len(s.objects))
    for o in s.objects:
        print("   ", o.name, o.type, "hr=", o.hide_render)
