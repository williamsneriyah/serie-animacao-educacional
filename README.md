# Educational Animation Series — index

Stylised 3D educational clips for Williams, built as real Blender 5.3.0 scenes.
Each scene folder has its own README with files, contents, rebuild command and
known limitations. This index only tracks status and open decisions.

## Scenes built

| Scene | Folder | Status |
|---|---|---|
| 01 — Rotating brain | `scene-01-brain/` | First draft; still previews only (frames 1 and 120). An earlier rotating-brain version with video also exists in `~/workspace/your_files/rotating-brain/`. |
| 02 — Restless boy rises from the chair | `scene-02-boy-rises/` | Previews delivered to Williams on 2026-12-11; awaiting his decision. A variant with a more visible pencil and a more marked rise was prepared afterwards, plus an 8-sample speed test (full 120 frames ≈ 23 min in Cycles CPU, vs ≈ 65 min at 32 samples). |
| 03 — Mother points to the visual routine board | `scene-03-routine-board/` | First draft built 2026-12-11; still previews (frames 1 and 70) plus a 5 s motion preview (`renders/routine_preview_320x180.mp4`, same for the Scene 02 variant), shown to Williams on 2026-12-12; not yet approved or rendered in full. |
| 04 — Friendly female doctor speaking warmly to mother and child | `scene-04-doctor/` | First draft built 2026-12-12; still previews (frames 1 and 70) plus a 5 s motion preview (`renders/doctor_preview_320x180.mp4`); doctor speaks (mouth + gesturing hand), boy nods; not yet shown to Williams, approved or rendered in full. |

## Open decisions (Williams)

- Scene 02: render the variant, keep the original, or adjust further;
  full 120 frames / 5 s (≈ 23 min at 8 samples) or 48-frame / 2 s cut (≈ 9 min).
- Scene 03: approve to render, adjust (real routine pictograms instead of
  abstract dots, framing, colours), or hold until the Scene 02 decision.
- Scene 01: whether to render the full rotation once the look is approved.
- Scene 04: approve to render, adjust (doctor's look, framing, clinic set),
  or hold until the Scene 02/03 decisions.

## Requested but not yet built as Blender scenes

- Calm closing clip: boy in a yellow hoodie, hand in a green sleeve on his
  shoulder, "Williams Neriyah" text glowing into focus in the upper frame.

## Rendering constraint

Cycles on CPU is the practical renderer. EEVEE/Workbench were unblocked on
2026-12-11 (libegl installed with Williams's authorization; both rendered a
test cube), but EEVEE by software took ~136–168 s/frame on that cube versus
~1.7 s for Cycles at 16 samples, so it is not used for scene renders here.
Note: system packages may need reinstalling after a VM replacement.
