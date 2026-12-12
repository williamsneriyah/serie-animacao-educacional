"""Scene 02 — Restless boy rises from the chair (first draft, 2026-12-10).
Stylised 3D, Blender 5.3 headless. Follows Williams's original clip brief:
boy rises restless from the chair holding a pencil, tapping his sneaker foot
rhythmically on the wooden floor with subtle motion lines while looking ahead,
mother watching calmly in the background, warm natural light, slight dynamic
camera movement. Reference: workspace/user/files/1000709370_2_j1iq.png
Boy: yellow hoodie, cream shirt, blue jeans, brown sneakers. Mother: green
cardigan, in the doorway at the back right. 24 fps, frames 1-120 (5 s).
Only still previews are rendered here; the full 120-frame render is the
next step once the look is approved (Cycles CPU ~15 s/frame at 640x360).
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

random.seed(7)
OUT = "/home/hatch/workspace/projects/educational-animation-series/scene-02-boy-rises"
BLEND = OUT + "/boy_scene_02.blend"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "SC_BoyRises"
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'METERS'
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 120
scene.render.resolution_x = 640
scene.render.resolution_y = 360
scene.render.resolution_percentage = 100
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 32
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.1
scene.cycles.use_denoising = True
scene.cycles.denoiser = 'OPENIMAGEDENOISE'
try:
    scene.view_settings.view_transform = 'AgX'
except TypeError:
    pass
scene.view_settings.look = 'None'

def iter_fcurves(action):
    for layer in action.layers:
        for strip in layer.strips:
            for slot in action.slots:
                cb = strip.channelbag(slot)
                for fc in cb.fcurves:
                    yield fc

def linear_action(obj):
    if obj.animation_data and obj.animation_data.action:
        for fc in iter_fcurves(obj.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c
COL_ROOM = collection("Room")
COL_BOY = collection("Boy")
COL_MOTHER = collection("Mother")
COL_PROPS = collection("Props")
COL_LIGHTS = collection("Lights")
COL_CAM = collection("Camera")

def principled(name, color, roughness=0.6, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None:
        try:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        except Exception:
            pass
    return mat

M_SKIN = principled("M_Skin", (0.96, 0.78, 0.62), 0.55)
M_HAIR = principled("M_HairBrown", (0.32, 0.18, 0.08), 0.6)
M_HOODIE = principled("M_HoodieYellow", (0.95, 0.72, 0.10), 0.75)
M_SHIRT = principled("M_ShirtCream", (0.96, 0.92, 0.78), 0.8)
M_JEANS = principled("M_JeansBlue", (0.20, 0.35, 0.60), 0.7)
M_SNEAKER = principled("M_SneakerBrown", (0.55, 0.32, 0.12), 0.6)
M_SNEAKER_WHITE = principled("M_SneakerWhite", (0.95, 0.93, 0.88), 0.5)
M_PENCIL = principled("M_PencilYellow", (0.95, 0.70, 0.15), 0.5)
M_MOTHER_SKIN = principled("M_MotherSkin", (0.94, 0.76, 0.60), 0.55)
M_CARDIGAN = principled("M_CardiganGreen", (0.45, 0.62, 0.45), 0.8)
M_MOTHER_JEANS = principled("M_MotherJeans", (0.25, 0.35, 0.55), 0.7)
M_WOOD = principled("M_WoodFloor", (0.72, 0.52, 0.30), 0.65)
M_WOOD_DARK = principled("M_WoodDark", (0.45, 0.30, 0.16), 0.65)
M_WALL = principled("M_WallCream", (0.93, 0.88, 0.78), 0.9)
M_PAPER = principled("M_PaperWhite", (0.97, 0.96, 0.92), 0.85)
M_WINDOW = principled("M_WindowLight", (1.0, 0.95, 0.80), 0.4,
                      emission=(1.0, 0.92, 0.70), emission_strength=2.0)
M_MOTION = principled("M_MotionLine", (1.0, 1.0, 1.0), 0.3,
                      emission=(1.0, 1.0, 1.0), emission_strength=1.5)
M_DARK = principled("M_Dark", (0.08, 0.06, 0.05), 0.5)

def add(name, kind, coll, loc, scale=(1, 1, 1), rot=(0, 0, 0), mat=None, **kw):
    if kind == 'cube':
        # size 2.0 so that `scale` is the half-extent, as written below
        bpy.ops.mesh.primitive_cube_add(size=kw.get('size', 2.0), location=loc)
    elif kind == 'sphere':
        # sphere base radius is 0.5, so doubling `scale` makes it the diameter
        scale = tuple(s * 2.0 for s in scale)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=kw.get('radius', 0.5),
                                             segments=kw.get('segments', 32),
                                             ring_count=kw.get('rings', 16), location=loc)
    elif kind == 'cylinder':
        bpy.ops.mesh.primitive_cylinder_add(radius=kw.get('radius', 0.1),
                                            depth=kw.get('depth', 1.0),
                                            vertices=kw.get('vertices', 24), location=loc)
    elif kind == 'cone':
        bpy.ops.mesh.primitive_cone_add(radius1=kw.get('radius1', 0.1),
                                        radius2=kw.get('radius2', 0.0),
                                        depth=kw.get('depth', 0.3), location=loc)
    elif kind == 'torus':
        bpy.ops.mesh.primitive_torus_add(major_radius=kw.get('major', 0.06),
                                         minor_radius=kw.get('minor', 0.005),
                                         major_segments=24, minor_segments=8, location=loc)
    elif kind == 'plane':
        bpy.ops.mesh.primitive_plane_add(size=kw.get('size', 1.0), location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.rotation_euler = rot
    coll.objects.link(obj)
    # primitive ops link to the scene collection; unlink there to keep it tidy
    try:
        scene.collection.objects.unlink(obj)
    except Exception:
        pass
    if mat is not None:
        obj.data.materials.append(mat)
    bpy.ops.object.select_all(action='DESELECT')
    return obj

def parent(child, par):
    # Child locations below are written in the parent's local space, so the
    # parent inverse must be identity — using the parent's world inverse
    # (as in the first draft) cancelled the rig offset and put the mother
    # at the boy's position.
    child.parent = par
    child.matrix_parent_inverse = Matrix.Identity(4)

# ---------- room: wooden floor, cream walls, window, doorway ----------
floor = add("SM_Floor", 'cube', COL_ROOM, (0, 0, -0.05), scale=(3.2, 2.6, 0.05), mat=M_WOOD)
back_wall = add("SM_WallBack", 'cube', COL_ROOM, (0, 2.0, 1.4), scale=(3.2, 0.05, 1.4), mat=M_WALL)
left_wall = add("SM_WallLeft", 'cube', COL_ROOM, (-3.1, 0, 1.4), scale=(0.05, 2.6, 1.4), mat=M_WALL)
# window on the back wall, left side, warm daylight through it
add("SM_WindowGlow", 'cube', COL_ROOM, (-1.9, 1.94, 1.7), scale=(0.65, 0.03, 0.55), mat=M_WINDOW)
add("SM_WindowFrameTop", 'cube', COL_ROOM, (-1.9, 1.93, 2.25), scale=(0.65, 0.03, 0.05), mat=M_WOOD_DARK)
add("SM_WindowFrameBottom", 'cube', COL_ROOM, (-1.9, 1.93, 1.15), scale=(0.65, 0.03, 0.05), mat=M_WOOD_DARK)
add("SM_WindowFrameL", 'cube', COL_ROOM, (-2.5, 1.93, 1.7), scale=(0.05, 0.03, 0.55), mat=M_WOOD_DARK)
add("SM_WindowFrameR", 'cube', COL_ROOM, (-1.3, 1.93, 1.7), scale=(0.05, 0.03, 0.55), mat=M_WOOD_DARK)
add("SM_WindowFrameMid", 'cube', COL_ROOM, (-1.9, 1.93, 1.7), scale=(0.03, 0.03, 0.55), mat=M_WOOD_DARK)
# doorway, back right, where the mother stands
add("SM_DoorFrameL", 'cube', COL_ROOM, (1.15, 1.95, 1.0), scale=(0.05, 0.04, 1.0), mat=M_WOOD_DARK)
add("SM_DoorFrameR", 'cube', COL_ROOM, (2.15, 1.95, 1.0), scale=(0.05, 0.04, 1.0), mat=M_WOOD_DARK)
add("SM_DoorFrameTop", 'cube', COL_ROOM, (1.65, 1.95, 2.0), scale=(0.55, 0.04, 0.05), mat=M_WOOD_DARK)

# ---------- table + chair (props) ----------
add("SM_TableTop", 'cube', COL_PROPS, (-1.15, -0.35, 0.68), scale=(0.75, 0.45, 0.03), mat=M_WOOD_DARK)
for dx, dy in ((-0.65, -0.35), (0.65, -0.35), (-0.65, 0.35), (0.65, 0.35)):
    add(f"SM_TableLeg_{dx:+.0f}_{dy:+.0f}", 'cube', COL_PROPS,
        (-1.15 + dx * 0.9, -0.35 + dy * 0.9, 0.34), scale=(0.03, 0.03, 0.34), mat=M_WOOD_DARK)
add("SM_Notebook", 'cube', COL_PROPS, (-1.15, -0.35, 0.72), scale=(0.22, 0.16, 0.008), mat=M_PAPER)
add("SM_PencilCup", 'cylinder', COL_PROPS, (-1.7, -0.55, 0.78), radius=0.05, depth=0.12, mat=principled("M_CupBlue", (0.25, 0.5, 0.6), 0.6))
add("SM_ChairSeat", 'cube', COL_PROPS, (0.0, 0.38, 0.45), scale=(0.22, 0.20, 0.025), mat=M_WOOD_DARK)
add("SM_ChairBack", 'cube', COL_PROPS, (0.0, 0.56, 0.72), scale=(0.22, 0.025, 0.28), mat=M_WOOD_DARK)
for dx in (-0.18, 0.18):
    for dy in (-0.16, 0.16):
        add(f"SM_ChairLeg_{dx:+.2f}_{dy:+.2f}", 'cube', COL_PROPS,
            (dx, 0.38 + dy, 0.22), scale=(0.02, 0.02, 0.22), mat=M_WOOD_DARK)

# ---------- boy: upper body rises, legs stay, right foot taps ----------
boy_rig = bpy.data.objects.new("RIG_Boy", None)
scene.collection.objects.link(boy_rig)
upper = bpy.data.objects.new("RIG_BoyUpper", None)
scene.collection.objects.link(upper)
upper.parent = boy_rig
upper.location = (0, 0, 0.55)

# legs (static, feet on the floor)
leg_l = add("SM_BoyLeg_L", 'cylinder', COL_BOY, (-0.09, 0.0, 0.32), radius=0.055, depth=0.55, mat=M_JEANS)
leg_r = add("SM_BoyLeg_R", 'cylinder', COL_BOY, (0.09, 0.0, 0.32), radius=0.055, depth=0.55, mat=M_JEANS)
for leg in (leg_l, leg_r):
    parent(leg, boy_rig)
# left sneaker, planted
shoe_l = add("SM_BoyShoe_L", 'sphere', COL_BOY, (-0.09, -0.06, 0.045), scale=(0.055, 0.11, 0.04), mat=M_SNEAKER)
parent(shoe_l, boy_rig)
toe_l = add("SM_BoyShoeToe_L", 'sphere', COL_BOY, (-0.09, -0.14, 0.035), scale=(0.05, 0.04, 0.03), mat=M_SNEAKER_WHITE)
parent(toe_l, boy_rig)
# right foot: pivot at the ankle so it can tap
foot_pivot = bpy.data.objects.new("RIG_Foot_R", None)
scene.collection.objects.link(foot_pivot)
foot_pivot.location = (0.09, 0.0, 0.10)
parent(foot_pivot, boy_rig)
shoe_r = add("SM_BoyShoe_R", 'sphere', COL_BOY, (0.09, -0.06, 0.045), scale=(0.055, 0.11, 0.04), mat=M_SNEAKER)
parent(shoe_r, foot_pivot)
shoe_r.location = (0.0, -0.06, -0.055)  # relative to the pivot
toe_r = add("SM_BoyShoeToe_R", 'sphere', COL_BOY, (0.09, -0.14, 0.035), scale=(0.05, 0.04, 0.03), mat=M_SNEAKER_WHITE)
parent(toe_r, foot_pivot)
toe_r.location = (0.0, -0.14, -0.065)

# torso / hoodie, shirt, arms, head — children of the upper rig
torso = add("SM_BoyTorso", 'sphere', COL_BOY, (0, 0, 0.78), scale=(0.19, 0.13, 0.24), mat=M_HOODIE)
parent(torso, upper); torso.location = (0, 0, 0.23)
shirt = add("SM_BoyShirt", 'sphere', COL_BOY, (0, -0.10, 0.78), scale=(0.13, 0.03, 0.18), mat=M_SHIRT)
parent(shirt, upper); shirt.location = (0, -0.10, 0.23)
hood = add("SM_BoyHood", 'torus', COL_BOY, (0, 0.02, 1.0), major=0.14, minor=0.04, rot=(math.radians(90), 0, 0), mat=M_HOODIE)
parent(hood, upper); hood.location = (0, 0.02, 0.45)
arm_l = add("SM_BoyArm_L", 'cylinder', COL_BOY, (-0.22, -0.05, 0.80), radius=0.045, depth=0.34,
            rot=(0, 0, math.radians(25)), mat=M_HOODIE)
parent(arm_l, upper); arm_l.location = (-0.22, -0.05, 0.25)
hand_l = add("SM_BoyHand_L", 'sphere', COL_BOY, (-0.28, -0.10, 0.66), scale=(0.04, 0.04, 0.04), mat=M_SKIN)
parent(hand_l, upper); hand_l.location = (-0.28, -0.10, 0.11)
arm_r = add("SM_BoyArm_R", 'cylinder', COL_BOY, (0.22, -0.08, 0.80), radius=0.045, depth=0.34,
            rot=(math.radians(20), 0, math.radians(-30)), mat=M_HOODIE)
parent(arm_r, upper); arm_r.location = (0.22, -0.08, 0.25)
hand_r = add("SM_BoyHand_R", 'sphere', COL_BOY, (0.28, -0.16, 0.68), scale=(0.04, 0.04, 0.04), mat=M_SKIN)
parent(hand_r, upper); hand_r.location = (0.28, -0.16, 0.13)
pencil = add("SM_Pencil", 'cylinder', COL_BOY, (0.28, -0.18, 0.70), radius=0.008, depth=0.18,
             rot=(math.radians(50), 0, math.radians(20)), mat=M_PENCIL)
parent(pencil, upper); pencil.location = (0.28, -0.18, 0.15)
head = add("SM_BoyHead", 'sphere', COL_BOY, (0, 0, 1.08), scale=(0.115, 0.105, 0.12), mat=M_SKIN)
parent(head, upper); head.location = (0, 0, 0.53)
hair = add("SM_BoyHair", 'sphere', COL_BOY, (0, 0.01, 1.14), scale=(0.12, 0.11, 0.07), mat=M_HAIR)
parent(hair, upper); hair.location = (0, 0.01, 0.59)
tuft = add("SM_BoyHairTuft", 'cone', COL_BOY, (0.05, 0.0, 1.22), radius1=0.03, radius2=0.0, depth=0.08,
           rot=(0, 0, math.radians(-25)), mat=M_HAIR)
parent(tuft, upper); tuft.location = (0.05, 0.0, 0.67)
# face toward -Y (camera side): eyes, brows, nose, smile
for sx in (-1, 1):
    eye = add(f"SM_BoyEye_{'L' if sx < 0 else 'R'}", 'sphere', COL_BOY,
              (sx * 0.042, -0.10, 1.10), scale=(0.016, 0.012, 0.020), mat=M_DARK)
    parent(eye, upper); eye.location = (sx * 0.042, -0.10, 0.55)
    brow = add(f"SM_BoyBrow_{'L' if sx < 0 else 'R'}", 'cube', COL_BOY,
               (sx * 0.042, -0.10, 1.145), scale=(0.025, 0.006, 0.006), mat=M_HAIR)
    parent(brow, upper); brow.location = (sx * 0.042, -0.10, 0.595)
nose = add("SM_BoyNose", 'sphere', COL_BOY, (0, -0.11, 1.07), scale=(0.015, 0.012, 0.018), mat=M_SKIN)
parent(nose, upper); nose.location = (0, -0.11, 0.52)
smile = add("SM_BoySmile", 'torus', COL_BOY, (0, -0.105, 1.03), major=0.05, minor=0.008,
            rot=(0, 0, math.radians(180)), mat=M_DARK)
parent(smile, upper); smile.location = (0, -0.105, 0.48)

# motion lines by the tapping foot (subtle, white, emissive)
motion = []
for i, (mx, mz) in enumerate(((0.28, 0.10), (0.33, 0.14), (0.38, 0.10))):
    m = add(f"SM_MotionLine_{i+1:02d}", 'torus', COL_BOY, (mx, -0.28, mz),
            major=0.05, minor=0.004, rot=(0, math.radians(90), 0), mat=M_MOTION)
    parent(m, boy_rig)
    m.location = (mx, -0.28, mz)
    motion.append(m)

# ---------- mother: calm, in the doorway, back right ----------
mother_rig = bpy.data.objects.new("RIG_Mother", None)
scene.collection.objects.link(mother_rig)
mother_rig.location = (1.65, 1.55, 0.0)
m_body = add("SM_MotherTorso", 'sphere', COL_MOTHER, (1.65, 1.55, 1.05), scale=(0.22, 0.15, 0.32), mat=M_CARDIGAN)
parent(m_body, mother_rig); m_body.location = (0, 0, 1.05)
m_skirt = add("SM_MotherSkirt", 'cylinder', COL_MOTHER, (1.65, 1.55, 0.55), radius=0.16, depth=0.75, mat=M_MOTHER_JEANS)
parent(m_skirt, mother_rig); m_skirt.location = (0, 0, 0.55)
# legs + shoes below the skirt so she stands on the floor, not floats
for sx in (-1, 1):
    m_leg = add(f"SM_MotherLeg_{'L' if sx < 0 else 'R'}", 'cylinder', COL_MOTHER,
                (1.65 + sx * 0.07, 1.55, 0.175), radius=0.055, depth=0.35, mat=M_MOTHER_JEANS)
    parent(m_leg, mother_rig); m_leg.location = (sx * 0.07, 0, 0.175)
    m_shoe = add(f"SM_MotherShoe_{'L' if sx < 0 else 'R'}", 'sphere', COL_MOTHER,
                 (1.65 + sx * 0.07, 1.49, 0.045), scale=(0.06, 0.11, 0.04), mat=M_DARK)
    parent(m_shoe, mother_rig); m_shoe.location = (sx * 0.07, -0.06, 0.045)
m_head = add("SM_MotherHead", 'sphere', COL_MOTHER, (1.65, 1.55, 1.52), scale=(0.11, 0.10, 0.12), mat=M_MOTHER_SKIN)
parent(m_head, mother_rig); m_head.location = (0, 0, 1.52)
m_hair = add("SM_MotherHair", 'sphere', COL_MOTHER, (1.65, 1.56, 1.58), scale=(0.12, 0.11, 0.08), mat=M_HAIR)
parent(m_hair, mother_rig); m_hair.location = (0, 0.01, 1.58)
for sx in (-1, 1):
    e = add(f"SM_MotherEye_{'L' if sx < 0 else 'R'}", 'sphere', COL_MOTHER,
            (1.65 + sx * 0.04, 1.45, 1.54), scale=(0.014, 0.010, 0.018), mat=M_DARK)
    parent(e, mother_rig); e.location = (sx * 0.04, -0.10, 1.54)
m_arm_l = add("SM_MotherArm_L", 'cylinder', COL_MOTHER, (1.45, 1.50, 1.05), radius=0.045, depth=0.42,
              rot=(math.radians(10), 0, math.radians(35)), mat=M_CARDIGAN)
parent(m_arm_l, mother_rig); m_arm_l.location = (-0.20, -0.05, 1.05)
m_arm_r = add("SM_MotherArm_R", 'cylinder', COL_MOTHER, (1.85, 1.50, 1.05), radius=0.045, depth=0.42,
              rot=(math.radians(10), 0, math.radians(-35)), mat=M_CARDIGAN)
parent(m_arm_r, mother_rig); m_arm_r.location = (0.20, -0.05, 1.05)

# ---------- animation ----------
# boy rises: upper body lifts from a seated lean to standing, frames 1-60
upper.location = (0, 0, 0.37)
upper.rotation_euler = (math.radians(10), 0, 0)
upper.keyframe_insert(data_path="location", frame=1)
upper.keyframe_insert(data_path="rotation_euler", frame=1)
upper.location = (0, 0, 0.50)
upper.rotation_euler = (math.radians(3), 0, 0)
upper.keyframe_insert(data_path="location", frame=30)
upper.keyframe_insert(data_path="rotation_euler", frame=30)
upper.location = (0, 0, 0.55)
upper.rotation_euler = (0, 0, 0)
upper.keyframe_insert(data_path="location", frame=60)
upper.keyframe_insert(data_path="rotation_euler", frame=60)
upper.keyframe_insert(data_path="location", frame=120)
upper.keyframe_insert(data_path="rotation_euler", frame=120)
linear_action(upper)
# right foot taps rhythmically: heel/toe rock every 12 frames
for f, ang in ((1, -12), (13, 8), (25, -12), (37, 8), (49, -12), (61, 8),
               (73, -12), (85, 8), (97, -12), (109, 8), (120, -6)):
    foot_pivot.rotation_euler = (math.radians(ang), 0, 0)
    foot_pivot.keyframe_insert(data_path="rotation_euler", frame=f)
# motion lines pulse with the tap
for f, s in ((1, 0.8), (13, 1.15), (25, 0.8), (37, 1.15), (49, 0.8), (61, 1.15),
             (73, 0.8), (85, 1.15), (97, 0.8), (109, 1.15), (120, 0.9)):
    for m in motion:
        m.scale = (s, s, s)
        m.keyframe_insert(data_path="scale", frame=f)
# mother shifts posture slightly, calmly
mother_rig.location = (1.65, 1.55, 0.0)
mother_rig.keyframe_insert(data_path="location", frame=1)
mother_rig.location = (1.60, 1.52, 0.0)
mother_rig.keyframe_insert(data_path="location", frame=60)
mother_rig.location = (1.63, 1.54, 0.0)
mother_rig.keyframe_insert(data_path="location", frame=120)
linear_action(mother_rig)

# ---------- lights: warm natural light through the window ----------
def area_light(name, loc, energy, size, color=(1.0, 1.0, 1.0)):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = energy
    data.shape = 'DISK'
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    COL_LIGHTS.objects.link(obj)
    obj.location = loc
    return obj
key = area_light("LT_KeyWindow", (-2.0, 0.5, 2.2), 800, 2.0, (1.0, 0.90, 0.75))
fill = area_light("LT_Fill", (1.5, -2.5, 1.5), 300, 2.5, (0.85, 0.88, 1.0))
rim = area_light("LT_Rim", (0.5, 2.5, 1.8), 500, 1.5, (1.0, 0.85, 0.65))
sun_data = bpy.data.lights.new("LT_Sun", 'SUN')
sun_data.energy = 2.0
sun_data.color = (1.0, 0.90, 0.75)
sun = bpy.data.objects.new("LT_Sun", sun_data)
COL_LIGHTS.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(30))

world = bpy.data.worlds.new("W_WarmRoom")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs["Color"].default_value = (0.10, 0.08, 0.06, 1.0)
bg.inputs["Strength"].default_value = 0.6
scene.world = world

# ---------- camera: slight dynamic movement, slow push-in ----------
cam_data = bpy.data.cameras.new("CAM_Boy")
cam_data.lens = 35
cam_data.dof.use_dof = True
cam_data.dof.aperture_fstop = 2.8
cam = bpy.data.objects.new("CAM_Boy", cam_data)
COL_CAM.objects.link(cam)
scene.camera = cam
focus = bpy.data.objects.new("TGT_Focus", None)
scene.collection.objects.link(focus)
focus.location = (0.0, 0.0, 0.75)
cam_data.dof.focus_object = focus
track = cam.constraints.new('TRACK_TO')
track.target = focus
track.track_axis = 'TRACK_NEGATIVE_Z'
track.up_axis = 'UP_Y'
cam.location = (0.35, -3.4, 1.35)
cam.keyframe_insert(data_path="location", frame=1)
cam.location = (0.0, -3.1, 1.25)
cam.keyframe_insert(data_path="location", frame=60)
cam.location = (-0.25, -2.9, 1.20)
cam.keyframe_insert(data_path="location", frame=120)
linear_action(cam)

bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=BLEND)

def mesh_stats(obj):
    me = obj.data
    return {"verts": len(me.vertices), "faces": len(me.polygons),
            "tris": sum(len(p.vertices) - 2 for p in me.polygons)}
total_tris = total_verts = 0
nonmanifold = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        s = mesh_stats(o)
        total_tris += s["tris"]
        total_verts += s["verts"]
        bm = bmesh.new()
        bm.from_mesh(o.data)
        nonmanifold += sum(1 for e in bm.edges if not e.is_manifold)
        bm.free()
print("BOY_SUMMARY", {
    "blender": bpy.app.version_string,
    "objects": len(bpy.data.objects),
    "materials": len(bpy.data.materials),
    "total_verts": total_verts,
    "total_tris": total_tris,
    "nonmanifold_edges": nonmanifold,
    "blend": BLEND,
})
print("SAVED", BLEND)
