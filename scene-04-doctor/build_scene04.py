"""Scene 04 — Friendly female doctor speaking warmly to mother and child.

Derived from Scene 03 (same boy, mother and room; earlier scenes untouched).
Brief (Williams, 2026-12-09, series list): a friendly female doctor speaking
warmly to the mother and child. 24 fps, frames 1-120 (5 s). Only still
previews rendered (frames 1 and 70); no full render started.
Run: blender -b ../scene-03-routine-board/routine_scene_03.blend --python build_scene04.py
"""
import bpy, bmesh, math, os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
scene = bpy.context.scene
scene.name = "SC_Doctor"
scene.cycles.samples = 8
scene.frame_start, scene.frame_end = 1, 120
scene.render.fps = 24

def clear_anim(obj):
    if obj and obj.animation_data:
        obj.animation_data_clear()

def mat(name, rgb, rough=0.7, emission=None, estr=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = estr
    return m

def add(name, kind, loc, scale=(1, 1, 1), rot=(0, 0, 0), material=None, parent=None, **kw):
    if kind == 'cube':
        bpy.ops.mesh.primitive_cube_add(size=2.0, location=loc)
    elif kind == 'sphere':
        scale = tuple(s * 2 for s in scale)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=32, ring_count=16, location=loc)
    elif kind == 'cylinder':
        bpy.ops.mesh.primitive_cylinder_add(radius=kw.get('radius', 0.1), depth=kw.get('depth', 1.0),
                                            vertices=24, location=loc)
    elif kind == 'cone':
        bpy.ops.mesh.primitive_cone_add(radius1=kw.get('radius', 0.25), radius2=kw.get('radius2', 0.18),
                                        depth=kw.get('depth', 0.5), vertices=24, location=loc)
    elif kind == 'torus':
        bpy.ops.mesh.primitive_torus_add(major_radius=kw.get('major', 0.06), minor_radius=kw.get('minor', 0.005),
                                         major_segments=32, minor_segments=8, location=loc)
    obj = bpy.context.active_object
    obj.name = name; obj.scale = scale; obj.rotation_euler = rot
    if material: obj.data.materials.append(material)
    if parent: obj.parent = parent
    bpy.ops.object.select_all(action='DESELECT')
    return obj

def limb(name, a, b, radius, material, parent=None):
    a, b = Vector(a), Vector(b)
    mid, direction = (a + b) / 2, b - a
    return add(name, 'cylinder', tuple(mid),
               rot=tuple(direction.to_track_quat('Z', 'Y').to_euler()),
               radius=radius, depth=direction.length, material=material, parent=parent)

# --- remove Scene 03 props (routine board, table, cup, pointing arm) ---
for o in list(bpy.data.objects):
    if o.name.startswith(("SM_Routine", "SM_Table", "SM_PencilCup",
                          "SM_MotherArmPoint", "SM_MotherHandPoint")):
        bpy.data.objects.remove(o, do_unlink=True)

# --- boy seated left, chair under him, listening with a gentle nod ---
boy = bpy.data.objects["RIG_Boy"]; clear_anim(boy)
boy.location = (-0.98, 0.10, 0.0)
for o in bpy.data.objects:
    if o.name.startswith("SM_Chair"):
        o.location.x -= 0.23
upper = bpy.data.objects["RIG_BoyUpper"]; clear_anim(upper)
foot = bpy.data.objects.get("RIG_Foot_R"); clear_anim(foot)
if foot: foot.rotation_euler = (0, 0, 0)
for frame, lean in ((1, 5), (40, 5), (58, 9), (76, 5), (94, 9), (120, 5)):
    upper.location = (0, 0, 0.40)
    upper.rotation_euler = (math.radians(lean), 0, math.radians(7))  # turned toward the doctor
    upper.keyframe_insert(data_path="location", frame=frame)
    upper.keyframe_insert(data_path="rotation_euler", frame=frame)

# --- mother standing beside the boy, turned toward the doctor ---
mother = bpy.data.objects["RIG_Mother"]; clear_anim(mother)
mother.location = (-0.28, 0.28, 0.0)
for frame, turn in ((1, -7), (60, -10), (120, -7)):
    mother.rotation_euler = (0, 0, math.radians(turn))
    mother.keyframe_insert(data_path="rotation_euler", frame=frame)
# restore her left arm (removed in Scene 03), resting down toward the boy
M_CARDIGAN = bpy.data.materials["M_CardiganGreen"]
M_MSKIN = bpy.data.materials["M_MotherSkin"]
limb("SM_MotherArm_L", (-0.50, 0.20, 1.30), (-0.66, 0.02, 0.92), 0.045, M_CARDIGAN)
add("SM_MotherSmile", 'sphere', (0, -0.10, 1.455), scale=(0.026, 0.010, 0.011), material=mat("M_MotherMouth", (0.45,0.20,0.18), 0.6), parent=mother)
add("SM_MotherHand_L", 'sphere', (-0.67, 0.0, 0.90), scale=(0.04, 0.04, 0.045), material=M_MSKIN)

# --- the doctor, built in local space under her own rig ---
doctor = bpy.data.objects.new("RIG_Doctor", None)
scene.collection.objects.link(doctor)
doctor.location = (0.88, 0.18, 0.0)
doctor.rotation_euler = (0, 0, math.radians(9))  # turned toward mother and boy
for frame, bob in ((1, 0.0), (30, 0.012), (60, 0.0), (90, 0.012), (120, 0.0)):
    doctor.location = (0.88, 0.18, bob)
    doctor.keyframe_insert(data_path="location", frame=frame)

M_COAT   = mat("M_DoctorCoat", (0.97, 0.97, 0.95), 0.8)
M_TEAL   = mat("M_DoctorTeal", (0.10, 0.45, 0.48), 0.7)
M_DSKIN  = mat("M_DoctorSkin", (0.72, 0.48, 0.33), 0.65)
M_DHAIR  = mat("M_DoctorHair", (0.16, 0.09, 0.05), 0.75)
M_PANTS  = mat("M_DoctorPants", (0.16, 0.22, 0.30), 0.8)
M_DARK   = bpy.data.materials["M_Dark"]
M_METAL  = mat("M_StethoscopeMetal", (0.75, 0.78, 0.80), 0.35)
M_TUBE   = mat("M_StethoscopeTube", (0.12, 0.14, 0.18), 0.6)

# legs and shoes
for side, x in (("L", -0.09), ("R", 0.09)):
    add(f"SM_DoctorLeg_{side}", 'cylinder', (x, 0, 0.28), radius=0.065, depth=0.56,
        material=M_PANTS, parent=doctor)
    add(f"SM_DoctorShoe_{side}", 'cube', (x, -0.05, 0.04), scale=(0.06, 0.11, 0.04),
        material=M_DARK, parent=doctor)
# white coat: flared skirt + torso, teal top showing at the front
add("SM_DoctorCoatSkirt", 'cone', (0, 0, 0.68), radius=0.27, radius2=0.20, depth=0.52,
    material=M_COAT, parent=doctor)
add("SM_DoctorCoat", 'sphere', (0, 0, 1.06), scale=(0.23, 0.155, 0.32), material=M_COAT, parent=doctor)
add("SM_DoctorTop", 'cube', (0, -0.135, 1.16), scale=(0.055, 0.025, 0.17), material=M_TEAL, parent=doctor)
for side, x, rz in (("L", -0.105, 0.18), ("R", 0.105, -0.18)):
    add(f"SM_DoctorLapel_{side}", 'cube', (x, -0.145, 1.16), scale=(0.045, 0.015, 0.20),
        rot=(0, 0, rz), material=M_COAT, parent=doctor)
# ID badge
add("SM_DoctorBadge", 'cube', (0.14, -0.16, 1.12), scale=(0.035, 0.008, 0.05),
    material=mat("M_BadgeBlue", (0.2, 0.5, 0.85), 0.5), parent=doctor)
# stethoscope around the neck, chestpiece resting on the coat
add("SM_StethoscopeLoop", 'torus', (0, -0.10, 1.30), rot=(math.radians(72), 0, 0),
    major=0.105, minor=0.018, material=M_TUBE, parent=doctor)
limb("SM_StethoscopeTube", (-0.07, -0.16, 1.24), (-0.13, -0.18, 1.02), 0.011, M_TUBE, parent=doctor)
add("SM_StethoscopeChest", 'cylinder', (-0.135, -0.185, 0.99), rot=(math.radians(90), 0, 0),
    radius=0.045, depth=0.025, material=M_METAL, parent=doctor)
# head, hair with bun, face
add("SM_DoctorHead", 'sphere', (0, 0, 1.54), scale=(0.11, 0.10, 0.12), material=M_DSKIN, parent=doctor)
add("SM_DoctorHair", 'sphere', (0, 0.035, 1.60), scale=(0.12, 0.11, 0.095), material=M_DHAIR, parent=doctor)
add("SM_DoctorBun", 'sphere', (0.07, 0.09, 1.69), scale=(0.055, 0.055, 0.055), material=M_DHAIR, parent=doctor)
for side, x in (("L", -0.105), ("R", 0.105)):
    add(f"SM_DoctorHairSide_{side}", 'sphere', (x, 0.01, 1.50), scale=(0.035, 0.06, 0.11), material=M_DHAIR, parent=doctor)
for side, x in (("L", -0.04), ("R", 0.04)):
    add(f"SM_DoctorEye_{side}", 'sphere', (x, -0.095, 1.56), scale=(0.014, 0.010, 0.018),
        material=M_DARK, parent=doctor)
    add(f"SM_DoctorBrow_{side}", 'cube', (x, -0.10, 1.615), scale=(0.024, 0.006, 0.006),
        material=M_DHAIR, parent=doctor)
add("SM_DoctorNose", 'sphere', (0, -0.105, 1.52), scale=(0.015, 0.012, 0.018), material=M_DSKIN, parent=doctor)
mouth = add("SM_DoctorMouth", 'sphere', (0, -0.098, 1.465), scale=(0.028, 0.010, 0.012),
            material=mat("M_DoctorMouth", (0.45, 0.16, 0.14), 0.6), parent=doctor)
# speaking: mouth opens and closes gently through the clip
for i, frame in enumerate(range(1, 121, 6)):
    mouth.scale = (0.056, 0.020, 0.038 if i % 2 else 0.020)
    mouth.keyframe_insert(data_path="scale", frame=frame)
# gesturing arm (toward the family): open hand rising and settling as she speaks
shoulder = Vector((-0.21, -0.02, 1.30))
hand_low, hand_high = Vector((-0.44, -0.22, 0.98)), Vector((-0.50, -0.28, 1.14))
gesture_arm = limb("SM_DoctorArm_L", shoulder, hand_low, 0.045, M_COAT, parent=doctor)
gesture_hand = add("SM_DoctorHand_L", 'sphere', tuple(hand_low), scale=(0.04, 0.045, 0.04),
                   material=M_DSKIN, parent=doctor)
for frame, hp in ((1, hand_low), (35, hand_high), (65, hand_low.lerp(hand_high, 0.45)),
                  (95, hand_high), (120, hand_low.lerp(hand_high, 0.6))):
    mid, direction = (shoulder + hp) / 2, hp - shoulder
    gesture_arm.location = tuple(mid)
    gesture_arm.rotation_euler = tuple(direction.to_track_quat('Z', 'Y').to_euler())
    gesture_arm.keyframe_insert(data_path="location", frame=frame)
    gesture_arm.keyframe_insert(data_path="rotation_euler", frame=frame)
    gesture_hand.location = tuple(hp)
    gesture_hand.keyframe_insert(data_path="location", frame=frame)
# other arm down, holding a clipboard
limb("SM_DoctorArm_R", (0.21, -0.02, 1.30), (0.30, -0.16, 0.92), 0.045, M_COAT, parent=doctor)
add("SM_DoctorHand_R", 'sphere', (0.30, -0.17, 0.90), scale=(0.04, 0.04, 0.045), material=M_DSKIN, parent=doctor)
add("SM_Clipboard", 'cube', (0.33, -0.19, 0.78), scale=(0.105, 0.012, 0.145),
    rot=(math.radians(-8), 0, math.radians(-6)),
    material=mat("M_Clipboard", (0.55, 0.38, 0.22), 0.7), parent=doctor)
add("SM_ClipboardPaper", 'cube', (0.33, -0.205, 0.78), scale=(0.092, 0.006, 0.132),
    rot=(math.radians(-8), 0, math.radians(-6)),
    material=mat("M_Paper", (0.98, 0.98, 0.96), 0.9), parent=doctor)

# --- clinic cues on the back wall: poster with a teal cross, a plant ---
M_PANEL = mat("M_PosterPanel", (0.97, 0.98, 0.97), 0.85)
add("SM_ClinicPoster", 'cube', (0.25, 1.96, 1.78), scale=(0.34, 0.02, 0.26), material=M_PANEL)
add("SM_ClinicCrossV", 'cube', (0.25, 1.93, 1.82), scale=(0.05, 0.012, 0.15), material=M_TEAL)
add("SM_ClinicCrossH", 'cube', (0.25, 1.918, 1.82), scale=(0.15, 0.012, 0.05), material=M_TEAL)
add("SM_PlantPot", 'cone', (1.85, 1.55, 0.18), radius=0.16, radius2=0.20, depth=0.36,
    material=mat("M_PlantPot", (0.65, 0.35, 0.20), 0.8))
M_LEAF = mat("M_PlantLeaf", (0.20, 0.55, 0.28), 0.8)
for i, (x, y, z, s) in enumerate(((1.85, 1.55, 0.62, 0.20), (1.68, 1.50, 0.50, 0.14),
                                  (2.02, 1.52, 0.52, 0.15), (1.85, 1.48, 0.82, 0.13))):
    add(f"SM_PlantLeaf_{i+1:02d}", 'sphere', (x, y, z), scale=(s, s, s * 0.9), material=M_LEAF)

# --- camera: steady medium shot framing all three ---
cam = bpy.data.objects["CAM_Boy"]; clear_anim(cam)
cam.location = (-0.05, -3.55, 1.35)
focus = bpy.data.objects["TGT_Focus"]; focus.location = (-0.05, 0.0, 0.92)

bpy.context.view_layer.update()
for frame in (1, 70):
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(HERE, "renders", f"doctor_frame_{frame:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"SCENE04_RENDER frame={frame} -> {scene.render.filepath}")

blend = os.path.join(HERE, "doctor_scene_04.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
verts = tris = nonmanifold = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        verts += len(o.data.vertices)
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
        bm = bmesh.new(); bm.from_mesh(o.data)
        nonmanifold += sum(1 for e in bm.edges if not e.is_manifold); bm.free()
print("SCENE04_SUMMARY", {"objects": len(bpy.data.objects), "materials": len(bpy.data.materials),
      "verts": verts, "tris": tris, "nonmanifold_edges": nonmanifold, "blend": blend})
