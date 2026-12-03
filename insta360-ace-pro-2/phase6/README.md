# Phase 6 — Roadmap + automated look-baker

- **`ROADMAP.md`** — engineering feasibility answer to the six-question brief
  (native features, SDK, firmware architecture, safe experiments, alternatives,
  long-term). Evidence-tagged [V]/[C]/[H]. No camera modification proposed.
- **`bake_look.py`** — bakes any `.cube` look into every photo/video
  automatically, so your custom look lands with no manual editing. Wraps ffmpeg
  `lut3d`; originals are never modified; nothing touches the camera or SD card.

## Use the baker (Windows / Surface)

```powershell
winget install Gyan.FFmpeg        # one time
# bake one folder:
python bake_look.py --lut ..\phase3\luts\ccd_flash.cube --in C:\clips
# hands-off: watch the import folder and bake new files as they arrive:
python bake_look.py --lut ..\phase3\luts\kodak_warm_film.cube --in C:\clips --watch
```

Output lands in `C:\clips\baked\`. Options: `--crf 16` (higher quality),
`--hevc` (H.265). Shoot **FLAT** or **I-Log** on the camera for the most room.

Looks available in `../phase3/luts/`: `kodak_warm_film`, `fuji_classic_neg`,
`cinematic_teal`, `warm_vintage`, `natural_muted`, `ccd_flash`. Regenerate or
tune them with `../phase3/generate_luts.py`; preview with `../phase3/preview.py`.
