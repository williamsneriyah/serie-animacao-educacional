# Scene 03 — Mother points to the visual routine board (first draft, 2026-12-11)

Derived from the Scene 02 variant (same boy, mother and room; Scene 02 files
untouched). Brief (Williams, 2026-12-09): steady medium shot, mother gently
points to one card on the visual routine board on the table, boy smiles
attentively and nods, soft natural daylight, calm supportive movement.
Reference image: `workspace/user/files/1000709373_3_zrva.png`

## Files
- `routine_scene_03.blend` — Blender 5.3.0 scene (231 KB)
- `build_scene03.py` — rebuild: `blender -b ../scene-02-boy-rises/boy_scene_02_variant.blend --python build_scene03.py`
- `renders/routine_frame_0001.png` — frame 1, mother reaching toward the board
- `renders/routine_frame_0070.png` — frame 70, fingertip at the highlighted card, boy mid-nod

## What is in the scene
- 24 fps, frames 1–120 (5 s), Cycles CPU 640×360, 8 samples.
- Routine board on the table: framed panel, 6 coloured cards, top-right card
  highlighted with a glowing ring; mother's arm reaches in (frames 1–40),
  small tap (55), holds at the card.
- Boy seated left, smiling, gentle nod frames 45–105; steady camera
  (no push-in, per brief).
- 85 objects, 30 materials, 14,439 vertices, 28,590 tris, 0 non-manifold edges.

## Known limitations (honest first draft)
- Cards carry abstract white dots, not real routine pictograms yet.
- Boy's torso is partly behind the table; nod is an upper-body pitch.
- Mother's fingertip is partly occluded by the board edge in stills.
- Only frames 1 and 70 rendered. Full 120 frames at 8 samples ≈ 23 min
  (based on the Scene 02 speed test, ~11 s/frame); 48-frame cut ≈ 9 min.
- Awaiting Williams's choice: approve to render, adjust (pictograms,
  framing, colours), or hold until Scene 02's variant decision.
- Motion preview 2026-12-11: `renders/routine_preview_320x180.mp4`
  (5 s, 40 frames at 8 fps, every 3rd frame, Cycles 8 samples, 320x180;
  frame sequence in `renders/preview/`). Preview only, not full render.
