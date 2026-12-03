# Insta360 Ace Pro 2 — Custom Colour / Film-Simulation Project

Investigative project: can this camera be given persistent, in-camera film
simulations like a Fujifilm body, safely and reversibly? **Research and offline
prototyping only. No modification of the camera is performed or recommended yet.**

## Safety posture
- No modified firmware is ever written to the camera or SD card.
- Official firmware is analyzed **read-only**, on local copies, with hash checks.
- Firmware replacement is treated as last resort and currently **not recommended**
  (see Phase 1 §7, §11).

## Contents
| Path | What |
|---|---|
| `PHASE1_RESEARCH.md` | Verified findings on hardware, firmware, colour pipeline, routes, risks |
| `phase2/analyze_firmware.py` | Read-only firmware inspector (container, sections, colour/LUT inventory, signature evidence) |
| `phase2/README.md` | Windows setup + how to read the results |
| `phase3/generate_luts.py` | Generates the five `.cube` film-sim LUTs |
| `phase3/preview.py` | Side-by-side look comparison tool |
| `phase4/PHASE4_FINDINGS.md` | Feasibility evidence from the real firmware |
| `phase5/PHASE5_REPORT.md` | Final recommendation and supported workflow |
| `phase6/ROADMAP.md` | Engineering feasibility roadmap (native/SDK/firmware/alternatives/long-term) |
| `phase6/bake_look.py` | Auto-bakes any `.cube` look into every photo/video (no manual editing; camera untouched) |
| `phase3/luts/` | The six generated LUTs incl. `ccd_flash` (load today in app/Studio/Premiere/DaVinci, or via the baker) |

## Status
- Phase 1 (research): done.
- Phase 2 (offline analysis): done — firmware parsed read-only on Windows.
- Phase 3 (offline PoC): done — six LUTs + preview delivered.
- Phase 4 (feasibility): done. Looks are internal colour tables; no microSD
  hook exists on this model; firmware reflash is the only in-camera route.
- Phase 5 (report): done. **Recommendation: do not modify the camera.**
- Phase 6 (roadmap + automation): done. Feasibility answer to the six-question
  brief + a working automated look-baker. See `phase6/ROADMAP.md`.

## Bottom line
Custom looks *baked in-camera, phone-free* are **not** officially/SDK/reversibly
possible on this model (only a forbidden firmware reflash would do it). The
camera's architecture would support it trivially if Insta360 exposed a user-LUT
slot. Working today, camera-safe: pick the closest built-in look on-camera, and
use `phase6/bake_look.py` to apply your exact custom looks automatically.
