# Scene 01 — Rotating Brain (first draft, 2026-12-10)

Stylised 3D brain for Williams's educational animation series, built as a real
Blender file — until now the clips existed only as video prompts.

## Files
- `brain_scene_01.blend` — Blender 5.3.0 scene (248 KB)
- `build_brain_scene.py` — the bpy script that builds it from scratch (re-runnable)
- `renders/brain_frame1.png` — frame 1, prefrontal patch on the far side
- `renders/brain_frame120.png` — frame 120 (half-turn), patch facing camera,
  one blue pulse visible on it

## What is in the scene
- Metric, unit scale 1.0. 24 fps, frames 1–240 (10 s), one full 360° turn.
- `Brain_Rig` (empty) rotates 0° → 360° linearly over the 240 frames.
- Two hemispheres (`SM_Brain_Hemisphere_L/R`, ~1.05 × 0.91 × 0.86 m), lightly
  displaced, smooth-shaded, pink Principled material with subsurface weight 0.35.
- 10 torus gyri ridges, a brain stem, and a prefrontal-cortex patch
  (`SM_Prefrontal_Cortex`) on the front of the brain.
- 6 emissive pulses (3 blue, 3 amber, strength 6) travelling irregularly along
  a Bezier path across the prefrontal patch via Follow Path constraints.
- 40 small blue/amber bokeh particles drifting slowly in the background.
- 3 area lights (key / blue rim / warm fill), dark blue-grey world.
- Camera 50 mm, slow push-in from Y −4.4 m to −3.9 m, tracking the brain centre.
- 66 objects, 18,240 tris. Rendered in Cycles CPU, 640×360, 32 samples
  (EEVEE/Workbench still blocked here: `libEGL.so.1` missing — not retried,
  per Williams's standing instruction).

## How to use
Open `brain_scene_01.blend` in Blender 5.3 and press Play, or render the
full 10 s with:
`blender -b brain_scene_01.blend -a`
Rebuild from scratch with:
`blender -b --factory-startup --python build_brain_scene.py`

## Known limitations (honest first draft)
- The gyri read as flat stacked plates from the front; they need to be sunk
  deeper / varied in orientation to read as brain folds.
- The prefrontal patch is still a visible pale disc rather than an integrated
  region; its emissive tint is subtle except where a pulse sits on it.
- The two hemispheres read a little like two separate blobs from the side;
  the longitudinal fissure may be too deep.
- Only a still preview was rendered (frames 1 and 120), not the full 240-frame
  animation — that render is the obvious next step once the look is approved.
