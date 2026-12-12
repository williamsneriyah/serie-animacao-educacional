# Scene 02 — Restless boy rises from the chair (first draft, 2026-12-10)

Stylised 3D scene for Williams's educational animation series, built as a real
Blender file from his original clip brief: the boy rises restless from the
chair holding a pencil, tapping his sneaker foot rhythmically on the wooden
floor with subtle motion lines while looking ahead, mother watching calmly in
the background, warm natural light, slight dynamic camera movement.
Reference image: `workspace/user/files/1000709370_2_j1iq.png`

## Files
- `boy_scene_02.blend` — Blender 5.3.0 scene (197 KB)
- `build_boy_scene.py` — the bpy script that builds it from scratch (re-runnable)
- `renders/boy_frame_0001.png` — frame 1, boy still low / leaning, starting to rise
- `renders/boy_frame_0060.png` — frame 60, boy standing, mid-tap

## What is in the scene
- Metric, unit scale 1.0. 24 fps, frames 1–120 (5 s).
- Boy (~1.2 m): yellow hoodie, cream shirt, blue jeans, brown sneakers with
  white toes, brown hair with a tuft, holding a yellow pencil in his right hand.
- `RIG_BoyUpper` lifts the torso/head/arms from a seated lean (frame 1) to
  standing (frame 60, held to 120). `RIG_Foot_R` rocks the right sneaker
  heel/toe every 12 frames; three white motion lines by the tapping foot pulse
  with the tap.
- Mother (~1.65 m): green cardigan, blue jeans, in the doorway at the back
  right; she shifts posture slightly (frames 1–60–120) and watches calmly.
- Room: wooden floor, cream walls, window with warm daylight at the back left,
  wooden table with an open notebook and a pencil cup, wooden chair behind the boy.
- Camera 35 mm, slight dynamic move with a slow push-in from (0.35, −3.4, 1.35)
  to (−0.25, −2.9, 1.20), tracking the boy. Warm key/fill/rim area lights + sun.
- 73 objects, 19 materials, 11,369 vertices, 22,506 tris. QA: 0 non-manifold edges.
  (Updated 2026-12-10 ~20:45 UTC: mother now has jeans legs and dark shoes
  reaching the floor — she no longer floats in the doorway; frame 60
  re-rendered to verify.)
  Rendered in Cycles CPU, 640×360, 32 samples (EEVEE still blocked here:
  `libEGL.so.1` missing — not retried, per Williams's standing instruction).

## How to use
Open `boy_scene_02.blend` in Blender 5.3 and press Play, or render the
full 5 s with:
`blender -b boy_scene_02.blend -a`
Rebuild from scratch with:
`blender -b --factory-startup --python build_boy_scene.py`

## Known limitations (honest first draft)
- The boy is deliberately primitive/stylised: arms hang straight, the pencil
  is small in his hand, and the rise reads as the upper body lifting rather
  than knees unfolding.
- The rise between frame 1 and frame 60 is subtle in the stills; the foot tap
  and motion lines carry most of the movement.
- Only still previews were rendered (frames 1 and 60), not the full 120-frame
  animation. Each frame took ~33 s in Cycles CPU here, so the full 5 s would
  take about 65 minutes; a 48-frame / 2 s cut would take about 26 minutes.
- Speed test 2026-12-11: frame 60 re-rendered at 8 samples (OIDN denoising
  already on) took 11.3 s vs 33.6 s at 32 samples, with mean absolute pixel
  difference 0.71/255 vs the 32-sample preview and only 0.53% of pixels
  differing by more than 10 — visually indistinguishable for this flat
  stylised look. At 8 samples the full 120 frames would take ~23 minutes and
  a 48-frame cut ~9 minutes. Test image:
  `renders/boy_frame_0060_8samples_test.png`. The .blend itself still has
  32 samples saved; render with samples overridden to 8 if approved.
- Variant 2026-12-11 (`boy_scene_02_variant.blend`, built by
  `make_variant.py`, original untouched): pencil scaled up, re-angled
  across the screen plane and given a dark tip + pink eraser so it reads
  on camera; rise more marked (frame 1 upper body z 0.37→0.30, lean
  10°→16°, standing pose unchanged); Cycles samples set to 8.
  Previews: `renders/boy_variant_frame_0001.png` and
  `renders/boy_variant_frame_0060.png` (~11 s/frame to render).
  Awaiting Williams's choice: render the variant, keep the original,
  or adjust further. Full 120 frames at 8 samples ≈ 23 min;
  48-frame cut ≈ 9 min.
- First build had a parenting bug (mother rendered at the boy's position);
  fixed by setting `matrix_parent_inverse` to identity for local-space
  children, and re-verified in the frame-60 render. The window glow was also
  changed from a flat plane to a thin box so it stands vertical on the wall.
- Motion preview 2026-12-11: `renders/boy_variant_preview_320x180.mp4`
  (5 s, 40 frames at 8 fps, every 3rd frame, Cycles 8 samples, 320x180;
  frame sequence in `renders/preview_variant/`). Rise and pencil read
  clearly in motion. This is a preview only, not the full render.
- EEVEE/Workbench test 2026-12-11 (after Williams authorized installing
  libegl1/libegl-mesa0): Workbench rendered a test cube in 0.76 s, but
  EEVEE took 135-168 s/frame by software (no GPU) vs 1.73 s for Cycles
  on the same cube, so EEVEE is not viable here. Note: at a later check
  on 2026-12-11 23:43 UTC, `libEGL.so.1` was missing again in this
  environment, so the system packages may not persist and may need
  reinstalling (with Williams's approval) before Workbench previews.
