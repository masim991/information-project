import bpy
print("VER", bpy.app.version_string)
p = bpy.context.preferences.addons['cycles'].preferences
for t in ('OPTIX','CUDA','HIP','ONEAPI','METAL'):
    try:
        p.compute_device_type = t
        p.get_devices()
        devs = [(d.name, d.type) for d in p.devices if d.type == t]
        print("DEV", t, devs)
    except Exception as e:
        print("DEV", t, "ERR", e)
import numpy; print("NP", numpy.__version__)
