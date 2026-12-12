"""Variant of Scene 02 addressing the two noted limitations, original untouched.

Changes vs boy_scene_02.blend:
- Pencil scaled up (radius x2.2, length x1.45) so it reads on camera.
- Rise more marked: frame 1 upper body lower (z 0.37 -> 0.30) with a
  stronger seated lean (10 -> 16 deg); frame 30 eased accordingly.
  Standing pose at frame 60 unchanged.
- Cycles samples 32 -> 8 (2026-12-11 speed test: visually
  indistinguishable for this flat stylised look, ~11.3 s/frame).
Renders variant previews of frames 1 and 60 and saves a separate .blend.
"""
import bpy
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))

pencil = bpy.data.objects["SM_Pencil"]
pencil.scale = (2.2, 2.2, 1.45)
# Re-angle so its length lies across the screen plane instead of pointing
# at the camera, and nudge it forward of the hand.
pencil.rotation_euler = (0, math.radians(68), math.radians(-12))
pencil.location = (0.30, -0.20, 0.16)

# Dark tip + pink eraser so it reads as a pencil, not a yellow stick.
# Pencil axis in upper-body local space after the Y rotation:
axis = (math.sin(math.radians(68)), 0, math.cos(math.radians(68)))
half = 0.18 * 1.45 / 2  # scaled half-length


def _mat(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)
    return m


upper_obj = bpy.data.objects["RIG_BoyUpper"]
for name, kind, offset, mat in (
        ("SM_PencilTip", 'cone', half + 0.022, _mat("M_PencilTip", (0.25, 0.18, 0.12))),
        ("SM_PencilEraser", 'cylinder', -(half + 0.012), _mat("M_PencilEraser", (0.9, 0.55, 0.6)))):
    if kind == 'cone':
        bpy.ops.mesh.primitive_cone_add(radius1=0.017, radius2=0.0, depth=0.045)
    else:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0175, depth=0.025)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    obj.parent = upper_obj
    obj.matrix_parent_inverse.identity()
    obj.location = tuple(pencil.location[i] + axis[i] * offset for i in range(3))
    obj.rotation_euler = pencil.rotation_euler

upper = bpy.data.objects["RIG_BoyUpper"]
for frame, z, lean_deg in ((1, 0.30, 16), (30, 0.46, 6), (60, 0.55, 0), (120, 0.55, 0)):
    upper.location = (0, 0, z)
    upper.rotation_euler = (math.radians(lean_deg), 0, 0)
    upper.keyframe_insert(data_path="location", frame=frame)
    upper.keyframe_insert(data_path="rotation_euler", frame=frame)

scene = bpy.context.scene
scene.cycles.samples = 8

for frame in (1, 60):
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(
        HERE, "renders", f"boy_variant_frame_{frame:04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"VARIANT_RENDER frame={frame} -> {scene.render.filepath}")

bpy.ops.wm.save_as_mainfile(
    filepath=os.path.join(HERE, "boy_scene_02_variant.blend"))
print("VARIANT_SAVED boy_scene_02_variant.blend")
