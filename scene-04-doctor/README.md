# Scene 04 — Friendly female doctor speaking warmly to mother and child (first draft, 2026-12-12)

Derived from Scene 03 (same boy, mother and room; earlier scenes untouched).
Brief (Williams, 2026-12-09, series list): a friendly female doctor speaking
warmly to the mother and child.

## Files
- `doctor_scene_04.blend` — Blender 5.3.0 scene (283 KB)
- `build_scene04.py` — rebuild: `blender -b ../scene-03-routine-board/routine_scene_03.blend --python build_scene04.py`
- `renders/doctor_frame_0001.png` — frame 1, doctor's gesturing hand low
- `renders/doctor_frame_0070.png` — frame 70, hand raised mid-explanation
- `renders/doctor_preview_320x180.mp4` — 5 s motion preview (40 frames at
  8 fps, every 3rd frame, Cycles 8 samples, 320×180; frames in
  `renders/preview/`). Preview only, not a full render.

## What is in the scene
- 24 fps, frames 1–120 (5 s), Cycles CPU 640×360, 8 samples.
- Doctor on the right: white coat over a teal top, stethoscope, ID badge,
  clipboard in her left hand, hair in a bun. She speaks through the clip —
  mouth opening and closing every 6 frames, gesturing hand rising and
  settling (frames 1–120), gentle body bob.
- Mother standing beside the seated boy on the left, both turned toward the
  doctor; the boy nods gently (frames 40–120), the mother shifts her turn
  slightly as she listens.
- Clinic cues: teal-cross poster on the back wall, potted plant in the corner.
- 103 objects, 45 materials, 20,069 vertices, 39,782 tris, 0 non-manifold edges.

## Known limitations (honest first draft)
- Same primitive/stylised characters as Scenes 02–03; faces are minimal and
  the speaking mouth is a simple scaling shape, not lip-sync.
- The room still reads more like the family room of Scenes 02–03 than a
  clinic; only the poster and plant signal the setting.
- Only frames 1 and 70 rendered at full size, plus the low-res motion
  preview. Full 120 frames at 8 samples ≈ 23 min (based on the Scene 02
  speed test, ~11 s/frame); 48-frame cut ≈ 9 min. No full render started.
- Awaiting Williams's choice: approve to render, adjust (doctor's look,
  framing, clinic set), or hold until the Scene 02/03 decisions.
