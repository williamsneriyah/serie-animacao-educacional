"""Scene 01 — Rotating stylised brain, series 'Williams Neriyah'.
Spec (from MEMORY.md / 2026-12-09 prompts): stylised 3D brain, slow rotation,
glowing blue + warm amber neural pulses travelling irregularly along pathways
in the prefrontal cortex, soft bokeh particles drifting in the background,
smooth lighting. Cycles CPU (EEVEE blocked here: libEGL.so.1 missing).
Metric, 1.0 scale. 24 fps, frames 1-240 (10 s), one full 360 deg turn.
"""
import bpy, math, random
from mathutils import Vector

random.seed(7)
BLENDER = bpy.app.version_string
OUT = "/home/hatch/workspace/projects/educational-animation-series/scene-01-brain"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 32
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 240
scene.world = bpy.data.worlds.new("World_Brain")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.015, 0.02, 0.045, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6

def coll(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

def principled(name, color, emission=None, e_strength=0.0, rough=0.55):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = e_strength
    return m

def link(obj, c):
    c.objects.link(obj)
    return obj

def smooth(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True

C_BRAIN = coll("Brain")
C_PULSE = coll("Pulses")
C_PART = coll("Particles")
C_LIGHT = coll("Lighting")

brain_mat = principled("M_Brain", (0.82, 0.48, 0.47), rough=0.6)
brain_mat.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.35
# Blender 5.3 Principled has no 'Subsurface Color' input; radius tint via base color.
gyrus_mat = principled("M_Gyrus", (0.88, 0.58, 0.55), rough=0.55)
pfc_mat = principled("M_Prefrontal", (0.75, 0.45, 0.55), emission=(0.15, 0.35, 1.0), e_strength=0.25, rough=0.5)

# --- Brain rig: empty at origin, rotates 0 -> 360 deg over 240 frames ---
rig = bpy.data.objects.new("Brain_Rig", None)
rig.empty_display_type = 'PLAIN_AXES'
scene.collection.objects.link(rig)
rig.rotation_euler = (0, 0, 0)
rig.keyframe_insert("rotation_euler", frame=1)
rig.rotation_euler = (0, 0, math.radians(360))
rig.keyframe_insert("rotation_euler", frame=240)
def set_interp(obj, mode):
    act = obj.animation_data.action
    for slot in act.slots:
        for layer in act.layers:
            for strip in layer.strips:
                for fc in strip.channelbag(slot).fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = mode
set_interp(rig, 'LINEAR')

def deform_brain(obj, amp=0.035):
    import math as _m
    for v in obj.data.vertices:
        n = v.normal
        p = v.co
        d = amp * (_m.sin(p.x*9.0) * _m.cos(p.y*7.0) + 0.5*_m.sin(p.z*11.0 + p.x*5.0))
        v.co = p + n * d

hemispheres = []
for side, x in (("L", -0.26), ("R", 0.26)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, location=(x, 0, 0.55))
    h = bpy.context.object
    h.name = f"SM_Brain_Hemisphere_{side}"
    h.scale = (0.52, 0.44, 0.40)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    deform_brain(h)
    h.data.materials.append(brain_mat)
    # move out of scene collection into Brain collection
    scene.collection.objects.unlink(h)
    link(h, C_BRAIN)
    h.parent = rig
    hemispheres.append(h)

# Brain stem (small, below centre)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=(0, 0.05, 0.18))
stem = bpy.context.object
stem.name = "SM_Brain_Stem"
stem.scale = (0.16, 0.14, 0.22)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
stem.data.materials.append(gyrus_mat)
scene.collection.objects.unlink(stem); link(stem, C_BRAIN); stem.parent = rig

# Gyri: flattened torus ridges laid across the top of each hemisphere
gyri = 0
for side_x in (-0.26, 0.26):
    for i in range(5):
        y = -0.28 + i * 0.14
        bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.045,
            major_segments=32, minor_segments=10,
            location=(side_x, y, 0.86 - abs(y)*0.25))
        g = bpy.context.object
        g.name = f"SM_Gyrus_{'L' if side_x < 0 else 'R'}_{i+1}"
        g.scale = (1.0, 1.35, 0.35)
        g.rotation_euler = (0, 0, math.radians(random.uniform(-25, 25)))
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        g.data.materials.append(gyrus_mat)
        scene.collection.objects.unlink(g); link(g, C_BRAIN); g.parent = rig
        gyri += 1

# Prefrontal cortex patch: front (+Y is front, camera sits at -Y looking +Y,
# so the patch faces the camera at the start of the turn) — a shallow cap.
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=(0, 0.38, 0.60))
pfc = bpy.context.object
pfc.name = "SM_Prefrontal_Cortex"
pfc.scale = (0.26, 0.09, 0.20)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
pfc.data.materials.append(pfc_mat)
scene.collection.objects.unlink(pfc); link(pfc, C_BRAIN); pfc.parent = rig

# --- Neural pathways: one Bezier curve across the prefrontal patch ---
curve_data = bpy.data.curves.new("Path_Prefrontal", 'CURVE')
curve_data.dimensions = '3D'
spline = curve_data.splines.new('BEZIER')
spline.bezier_points.add(3)
pts = [(-0.22, 0.44, 0.72), (-0.08, 0.50, 0.80), (0.10, 0.48, 0.78), (0.24, 0.40, 0.68)]
for bp, co in zip(spline.bezier_points, pts):
    bp.co = co
    bp.handle_left_type = bp.handle_right_type = 'AUTO'
path_obj = bpy.data.objects.new("Path_Prefrontal", curve_data)
link(path_obj, C_PULSE)
path_obj.parent = rig

# Pulses: small emissive spheres following the path, irregular offsets/speeds
blue_mat = principled("M_Pulse_Blue", (0.1, 0.3, 1.0), emission=(0.2, 0.5, 1.0), e_strength=6.0, rough=0.3)
amber_mat = principled("M_Pulse_Amber", (1.0, 0.55, 0.15), emission=(1.0, 0.55, 0.15), e_strength=6.0, rough=0.3)
pulses = []
for i in range(6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, location=(0, 0, 0))
    p = bpy.context.object
    p.name = f"SM_Pulse_{'Blue' if i % 2 == 0 else 'Amber'}_{i//2 + 1}"
    p.scale = (0.05, 0.05, 0.05)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    p.data.materials.append(blue_mat if i % 2 == 0 else amber_mat)
    scene.collection.objects.unlink(p); link(p, C_PULSE)
    con = p.constraints.new('FOLLOW_PATH')
    con.target = path_obj
    con.use_curve_follow = True
    # irregular travel: staggered start offsets, keyframed offset_factor
    start = i * 0.16
    con.offset_factor = start
    con.keyframe_insert("offset_factor", frame=1)
    con.offset_factor = start + 0.85
    con.keyframe_insert("offset_factor", frame=240)
    set_interp(p, 'BEZIER')
    pulses.append(p)

# --- Bokeh particles: 40 small faint spheres drifting slowly behind/around ---
part_mats = [
    principled("M_Bokeh_Blue", (0.2, 0.4, 1.0), emission=(0.3, 0.5, 1.0), e_strength=1.2, rough=0.4),
    principled("M_Bokeh_Amber", (1.0, 0.6, 0.2), emission=(1.0, 0.6, 0.2), e_strength=1.2, rough=0.4),
]
particles = []
for i in range(40):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.008, 0.025),
        location=(random.uniform(-1.6, 1.6), random.uniform(-1.2, 1.2), random.uniform(-0.2, 1.4)))
    pt = bpy.context.object
    pt.name = f"SM_Bokeh_{i+1:02d}"
    pt.data.materials.append(part_mats[i % 2])
    scene.collection.objects.unlink(pt); link(pt, C_PART)
    x0, y0, z0 = pt.location
    pt.keyframe_insert("location", frame=1)
    pt.location = (x0 + random.uniform(-0.15, 0.15), y0 + random.uniform(-0.1, 0.1), z0 + random.uniform(0.05, 0.25))
    pt.keyframe_insert("location", frame=240)
    particles.append(pt)

# Smooth-shade every mesh (stylised look needs smooth normals, not faceted)
for _o in bpy.data.objects:
    if _o.type == 'MESH':
        smooth(_o)

# --- Lighting: soft key + rim + fill, smooth look ---
def area(name, loc, rot, energy, color=(1, 1, 1), size=2.0):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = energy; d.color = color; d.shape = 'DISK'; d.size = size
    o = bpy.data.objects.new(name, d)
    o.location = loc; o.rotation_euler = rot
    link(o, C_LIGHT)
    return o
area("Light_Key", (2.0, -2.5, 2.5), (math.radians(60), 0, math.radians(35)), 300)
area("Light_Rim_Blue", (-2.5, 1.5, 1.5), (math.radians(70), 0, math.radians(-140)), 180, color=(0.5, 0.65, 1.0))
area("Light_Fill", (0, -1.0, -1.5), (math.radians(-30), 0, 0), 80, color=(1.0, 0.85, 0.7))

# --- Camera: slow push-in from -3.4 to -2.9 on Y ---
cam_data = bpy.data.cameras.new("Camera_Brain")
cam_data.lens = 50
cam = bpy.data.objects.new("Camera_Brain", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = (0, -4.4, 1.0)
cam.keyframe_insert("location", frame=1)
cam.location = (0, -3.9, 0.95)
cam.keyframe_insert("location", frame=240)
target = bpy.data.objects.new("Brain_Target", None)
target.location = (0, 0, 0.55)
scene.collection.objects.link(target)
target.parent = rig
# track-to brain centre
con = cam.constraints.new('TRACK_TO')
con.target = target
con.track_axis = 'TRACK_NEGATIVE_Z'
con.up_axis = 'UP_Y'

bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/brain_scene_01.blend")
print("BLENDER", BLENDER)
print("SAVED", f"{OUT}/brain_scene_01.blend")
print("OBJECTS", len(bpy.data.objects), "HEMISPHERES", len(hemispheres),
      "GYRI", gyri, "PULSES", len(pulses), "PARTICLES", len(particles))
print("TRIS", sum(len(o.data.polygons) * 2 if hasattr(o.data, 'polygons') else 0 for o in bpy.data.objects if o.type == 'MESH'))
print("DIMS_HEMISPHERE", tuple(round(v, 3) for v in hemispheres[0].dimensions))
