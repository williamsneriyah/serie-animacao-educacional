"""Scene 03 — Mother points to a card on the visual routine board.

Derived from Scene 02 variant (same boy/mother/room, original untouched).
Brief (Williams, 2026-12-09): "steady medium shot, the mother gently points
to one card on the visual routine board on the table while the boy smiles
attentively and nods, soft natural daylight, calm and supportive movement."
24 fps, frames 1-120. Only still previews rendered (frames 1 and 70).
Run: blender -b ../scene-02-boy-rises/boy_scene_02_variant.blend --python build_scene03.py
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
scene = bpy.context.scene
scene.name = "SC_RoutineBoard"
scene.cycles.samples = 8

def clear_anim(obj):
    if obj and obj.animation_data:
        obj.animation_data_clear()

def mat(name, rgb, rough=0.7, emission=None, estr=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = estr
    return m

def add(name, kind, loc, scale=(1,1,1), rot=(0,0,0), material=None, **kw):
    if kind == 'cube':
        bpy.ops.mesh.primitive_cube_add(size=2.0, location=loc)
    elif kind == 'sphere':
        scale = tuple(s*2 for s in scale)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, segments=32, ring_count=16, location=loc)
    elif kind == 'cylinder':
        bpy.ops.mesh.primitive_cylinder_add(radius=kw.get('radius',0.1), depth=kw.get('depth',1.0), vertices=24, location=loc)
    elif kind == 'torus':
        bpy.ops.mesh.primitive_torus_add(major_radius=kw.get('major',0.06), minor_radius=kw.get('minor',0.005),
                                         major_segments=32, minor_segments=8, location=loc)
    obj = bpy.context.active_object
    obj.name = name; obj.scale = scale; obj.rotation_euler = rot
    if material: obj.data.materials.append(material)
    bpy.ops.object.select_all(action='DESELECT')
    return obj

# --- remove Scene 02-specific props ---
for name in ("SM_Pencil","SM_PencilTip","SM_PencilEraser",
             "SM_MotionLine_01","SM_MotionLine_02","SM_MotionLine_03","SM_Notebook"):
    o = bpy.data.objects.get(name)
    if o: bpy.data.objects.remove(o, do_unlink=True)

# --- table to centre-front; chair under the boy ---
for o in bpy.data.objects:
    if o.name.startswith(("SM_Table","SM_PencilCup")):
        o.location.x += 1.15; o.location.y -= 0.20
    if o.name.startswith("SM_Chair"):
        o.location.x -= 0.75; o.location.y -= 0.05

cup = bpy.data.objects.get('SM_PencilCup')
if cup: cup.location = (0.68,-0.78,0.78)

# --- boy seated left of table, smiling (smile already in model), nodding ---
boy = bpy.data.objects["RIG_Boy"]; clear_anim(boy)
boy.location = (-0.75, 0.10, 0.0)
upper = bpy.data.objects["RIG_BoyUpper"]; clear_anim(upper)
foot = bpy.data.objects.get("RIG_Foot_R"); clear_anim(foot)
if foot: foot.rotation_euler = (0,0,0)
# nod: gentle upper-body pitch, frames 45-95, calm
for frame, lean in ((1,6),(45,6),(60,11),(75,6),(90,11),(105,6),(120,6)):
    upper.location = (0,0,0.40)
    upper.rotation_euler = (math.radians(lean),0,math.radians(-4))  # turned slightly toward mother/board
    upper.keyframe_insert(data_path="location", frame=frame)
    upper.keyframe_insert(data_path="rotation_euler", frame=frame)

# --- mother standing right of table, pointing at the board ---
mother = bpy.data.objects["RIG_Mother"]; clear_anim(mother)
mother.location = (1.0, 0.30, 0.0)
mother.rotation_euler = (0,0,math.radians(12))  # turned toward boy/board

# pointing arm: rebuild mother's left arm (screen-left, toward board) in world space
arm = bpy.data.objects.get("SM_MotherArm_L")
if arm: bpy.data.objects.remove(arm, do_unlink=True)
M_CARDIGAN = bpy.data.materials["M_CardiganGreen"]
M_SKIN = bpy.data.materials["M_MotherSkin"]
shoulder = Vector((0.78, 0.22, 1.28))
hand_far  = Vector((0.52, -0.30, 1.05))   # reaching, before the tap
hand_near = Vector((0.44, -0.42, 1.00))   # fingertip at the highlighted card

def pose_arm(hand_pos):
    mid = (shoulder + hand_pos) / 2
    direction = hand_pos - shoulder
    length = direction.length
    return mid, direction.to_track_quat('Z','Y').to_euler(), length

mid, rot, length = pose_arm(hand_far)
point_arm = add("SM_MotherArmPoint", 'cylinder', tuple(mid), rot=tuple(rot),
                radius=0.045, depth=length, material=M_CARDIGAN)
point_hand = add("SM_MotherHandPoint", 'sphere', tuple(hand_far),
                 scale=(0.04,0.05,0.04), material=M_SKIN)
# gentle point/tap: reach in frames 1-40, small tap at 55, hold
for frame, hp in ((1,hand_far),(40,hand_near),(55,hand_far.lerp(hand_near,0.6)),
                  (70,hand_near),(120,hand_near)):
    mid, rot, _ = pose_arm(hp)
    point_arm.location = tuple(mid); point_arm.rotation_euler = tuple(rot)
    point_arm.keyframe_insert(data_path="location", frame=frame)
    point_arm.keyframe_insert(data_path="rotation_euler", frame=frame)
    point_hand.location = tuple(hp)
    point_hand.keyframe_insert(data_path="location", frame=frame)

# --- visual routine board on the table: frame, panel, 6 cards, 1 highlighted ---
M_FRAME = mat("M_BoardFrame", (0.45,0.30,0.16), 0.65)
M_PANEL = mat("M_BoardPanel", (0.97,0.96,0.92), 0.85)
tilt = math.radians(-12)
board_c = Vector((0.12,-0.55,0.92))
add("SM_RoutineBoardFrame",'cube',tuple(board_c),scale=(0.34,0.02,0.24),rot=(tilt,0,0),material=M_FRAME)
add("SM_RoutineBoardPanel",'cube',tuple(board_c+Vector((0,-0.025,0))),scale=(0.31,0.012,0.21),rot=(tilt,0,0),material=M_PANEL)
# easel leg
add("SM_RoutineBoardLeg",'cube',(0.12,-0.38,0.78),scale=(0.03,0.02,0.16),rot=(math.radians(25),0,0),material=M_FRAME)
card_colors = [(0.85,0.55,0.05),(0.15,0.45,0.75),(0.25,0.65,0.30),
               (0.85,0.35,0.35),(0.45,0.35,0.75),(0.85,0.65,0.20)]
for i, rgb in enumerate(card_colors):
    col, row = i % 3, i // 3
    # local offsets on the tilted panel; highlighted card = top-right (index 2),
    # nearest the mother's fingertip
    lx = -0.19 + col*0.19
    lz = 0.105 - row*0.21
    pos = board_c + Vector((lx, -0.045 + math.sin(-tilt)*lz, math.cos(tilt)*lz))
    highlighted = (i == 2)
    m = mat(f"M_Card{i+1}", rgb, 0.6,
            emission=rgb if highlighted else None, estr=0.55 if highlighted else 0.0)
    add(f"SM_RoutineCard_{i+1:02d}",'cube',tuple(pos),scale=(0.072,0.008,0.082),
        rot=(tilt,0,0),material=m)
    # simple white icon dot on each card
    add(f"SM_RoutineCardIcon_{i+1:02d}",'sphere',tuple(pos+Vector((0,-0.012,0.02))),
        scale=(0.035,0.01,0.035),material=M_PANEL)
# ring around highlighted card
hl = board_c + Vector((0.19, -0.06 + math.sin(-tilt)*0.105, math.cos(tilt)*0.105))
add("SM_RoutineCardHighlight",'torus',tuple(hl),rot=(math.radians(90)+tilt,0,0),
    major=0.095, minor=0.008, material=mat("M_Highlight",(1,0.85,0.2),0.4,emission=(1,0.8,0.15),estr=1.2))

# --- camera: steady medium shot (per brief), no push-in ---
cam = bpy.data.objects["CAM_Boy"]; clear_anim(cam)
cam.location = (0.05,-3.3,1.35)
focus = bpy.data.objects["TGT_Focus"]; focus.location = (0.05,-0.1,0.85)

bpy.context.view_layer.update()
for frame in (1,70):
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(HERE,"renders",f"routine_frame_{frame:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"SCENE03_RENDER frame={frame} -> {scene.render.filepath}")

blend = os.path.join(HERE,"routine_scene_03.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
verts = tris = nonmanifold = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        verts += len(o.data.vertices)
        tris += sum(len(p.vertices)-2 for p in o.data.polygons)
        bm = bmesh.new(); bm.from_mesh(o.data)
        nonmanifold += sum(1 for e in bm.edges if not e.is_manifold); bm.free()
print("SCENE03_SUMMARY", {"objects":len(bpy.data.objects),"materials":len(bpy.data.materials),
      "verts":verts,"tris":tris,"nonmanifold_edges":nonmanifold,"blend":blend})
