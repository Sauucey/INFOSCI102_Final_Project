# Phase 6 — Engineering feasibility & roadmap: custom in-camera looks (Ace Pro 2)

Scope: the six questions you set, answered from evidence. Evidence tags:
**[V]** verified on your own firmware (read-only, SHA-256
`9b5b98…b7094`, unchanged by every scan) or on official docs/SDK; **[C]**
community-reported; **[H]** hypothesis. No camera modification is proposed
here, and nothing below defeats signing or secure boot.

---

## TL;DR

- **Truly custom color *baked in-camera*, phone-free: not supported today**, by
  any official feature, the SDK, or any reversible route. The only path that
  injects a custom look is a firmware reflash — forbidden by your rules and out
  of scope. **[V]**
- **But the camera is built the right way for it.** Each look is a separate,
  swappable data table (not compiled code), the ISP tuning is all data, and the
  update image is unsigned (CRC/MD5 only). If Insta360 exposed a user-LUT slot it
  would be a small change. **[V]**
- **What you can do now, safely:** (1) select the closest built-in look + manual
  WB/sharpness on-camera for phone-free shooting; (2) drive capture settings
  programmatically via the official Ace-series SDK (needs a controller device, so
  not phone-free); (3) bake your *exact* custom looks automatically with the
  included `bake_look.py`, which is the nearest thing to "no editing afterward."

---

## 1. Native capabilities — can looks/LUTs/curves be configured officially?

| Capability | On the Ace Pro 2? | Evidence |
|---|---|---|
| Select a built-in color profile/filter (now 18: Standard, Vivid, Flat, Leica Natural/Vivid/Eternal/B&W HC, Film/FI, Warm, Urban, Vintage, Orange&Teal, NC/NC2/CC/CC2 Film, Retro Neon, Vintage Vacation) | Yes, on-camera, phone-free | [V] manual + firmware v2.0.3 notes |
| I-Log flat profile for grading | Yes | [V] |
| Manual white balance (2000–10000K), EV, ISO, shutter | Yes, on-camera | [V] |
| Sharpness level | Yes (Auto defaults Medium; manual exists) | [V]/[C] |
| Saturation / contrast / tone-curve sliders in-camera | **No UI control** | [V] not in manual/specs |
| **Import a custom LUT / color matrix / tone curve into the camera** | **No** | [V] no official feature |
| Filter *strength*/intensity slider | **No** (filters are on/off) | [V] |
| Save a named custom preset slot | Not confirmed on Ace Pro 2 | [C] |

**Internals (why "no custom import" is a UI gap, not an architecture gap):** the
firmware stores **one 17,536-byte color-correction (CC) table per look** —
134-byte header + a 16×16×16 10-bit 3D lattice (≈4096 `uint32` entries) + a
1024-byte tail. That is exactly a 3D LUT. Contrast/saturation/sharpen/NR/WB live
in separate data tables (`adj_*`, `aiisp_tuning*`, `camera_params.json`). **The
look math is data, not locked code.** **[V]**

## 2. SDK possibilities

Insta360 publishes an official SDK program (apply at
`insta360.com/developer`). Findings from the current developer docs and SDK
READMEs: **[V]**

- **Ace series is covered by the Android SDK.** The docs state the X, ACE and GO
  series "share one API"; the ACE page says it uses "the same SDK as the X
  series … only the supported camera models differ." So an Android (or, per
  docs, planned iOS/Desktop) controller app can drive an Ace Pro 2.
- **What the SDK can set at capture** (Android `CameraCapture`): `colorMode` and
  `filterMode` (both `VideoGammaMode` — i.e. choose a *built-in* look),
  `iLogSwitch`, `whiteBalance`, `setSharpness`, `rawType`, plus exposure/ISO/
  shutter/EV. Allowed values are queried at runtime via `getSupported()`.
- **Desktop C++ SDK** exposes numeric `CaptureSettings`: Brightness (−256..256),
  Contrast (0..256), Saturation (0..256), Sharpness (0..6), WhiteBalance
  (Kelvin) — but its *listed* models are the 360/X cameras, **not** the Ace Pro
  2, so binding over USB is unverified and must be tested. **[V]/[H]**
- **No LUT / color-matrix / tone-curve / custom-profile API exists** in any SDK
  tier. The only file-write primitive (`UploadFile`, `updateFirware…`) is
  documented **for firmware only**. **[V]**
- **Transport:** BLE / Wi-Fi / USB (Android); USB-only (Desktop, "enterprise").
  A controller device is always required — **the SDK path is tethered, not
  phone-free.** **[V]**

**Net:** the SDK lets you *script* the built-in looks + WB + sharpness precisely
and repeatably, but cannot inject a custom color transform.

## 3. Firmware architecture (verified vs hypothesis)

- **[V]** Container = 4 sections: `[0]` ~20.3 MB boot/RTOS blob, `[1]`+`[2]`
  Ambarella ROMFS (code + all ISP/color tables), `[3]` device-tree. Integrity is
  **CRC32 per section + MD5 trailer — no cryptographic signature on the image.**
- **[V]** The "signature-like" markers in the image are the Mozilla HTTPS CA
  store (`cacert.pem`) and RTOS library strings — **not** firmware signing.
- **[V]** Section 0 is a pure RT-Thread RTOS ("tetras"). The X5-style reversible
  **microSD boot hook is absent**: scans found RTOS-internal symbols
  (`svc_auto_run`, `open_rcS`) but **none** of the X5 card-overlay chain
  (`S99bootdone`, `bootup.sh`, `/tmp/SD0`, `instaAIP`, `/mnt/SCAM`). So the
  camera does not read replacement tables from the card at boot.
- **[C]** On the *original* Ace Pro (GoPrawn, nutsey, Nov 2023), the package is
  CAM / CAMBLD / MCU and "CAM and CAMBLD unpack/pack as normal Ambarella files."
  Same Ambarella CV5 family; consistent with the above.
- **[H]** Whether the **bootloader enforces secure boot** is unknown — the
  bootloader is not in the update file, and CV5 *supports* fused secure boot.
  This is the single fact that decides whether a modified image would boot, and
  it **cannot be learned without risking the camera.**

## 4. Non-destructive experiments (safe, in priority order)

1. **Already done (read-only):** container parse, ROMFS inventory, CC-table
   format decode, section-0 hook scan, signing check. **[V]**
2. **Apply for the SDK and connect read-only.** On your Surface/iPhone, connect
   an Ace Pro 2 and call `getSupported*()` / `GetCaptureSettings` to enumerate
   exactly which looks, WB values and sharpness levels the camera will accept
   programmatically. Pure read; reveals the real controllable surface. **[V]**
3. **SDK capture-set test (reversible).** Set `filterMode`, `whiteBalance`,
   `setSharpness` via the SDK, shoot, confirm it sticks — then clear. Nothing is
   written to flash; settings are runtime state. **[V]**
4. **Bit-identical CC authoring, offline.** Author a custom 17,536-byte CC table
   matching the verified format and validate it against the extracted tables —
   entirely on the laptop, never copied to the camera. Proves custom looks are
   expressible as data without any device risk. **[V]**

(Not viable: the X5 SD-overlay experiment — the hook does not exist here. **[V]**)

## 5. Alternative approaches (supported, reversible, working today)

| Approach | Gets you | Effort | In-camera? |
|---|---|---|---|
| **Closest built-in look + manual WB/sharpness**, set on-camera | ~80% of a target look, phone-free | none | Yes |
| **`phase6/bake_look.py`** — drop camera files in a watched folder, your `.cube` is baked into a ready-to-post copy automatically (ffmpeg `lut3d`, originals untouched) | **Exact** custom looks, hands-off | one-time setup | No (post, automated) |
| Shoot FLAT/I-Log + apply `.cube` in DaVinci/Premiere | Exact, full control | manual | No |
| Insta360 app LUT toggle | **Official LUTs only**, no custom `.cube`, no batch | n/a | No |

The baker is the practical answer to "without editing afterward": you still shoot
on the camera, but the look lands on every file with no per-clip work. Six looks
ship in `phase3/luts/`, including **`ccd_flash`** for the CCD-style flash
snapshot aesthetic. For the flash *light* itself: the Ace Pro 2 has **no native
flash or hotshoe** (the 2025–26 accessories are a pocket printer and the Xplorer
grip, not a flash), so CCD-style flash stills need an external on-camera LED/flash
paired with the `ccd_flash` look. **[V]**

## 6. Long-term: what would make true in-camera custom looks possible

Likeliest → least likely:

1. **Insta360 adds a user-LUT slot** (firmware feature). *Lowest effort for
   them* — the engine already loads looks as swappable CC tables; they'd add a
   menu entry + a file path. **Best long-term bet. Action: file the feature
   request** (the architecture evidence is the strongest argument). **[V]**
2. **SDK gains a `setColorTable`/LUT-upload call.** Would give tethered custom
   looks without firmware mods. Reasonable to request alongside (1). **[H]**
3. **A signed community firmware channel** (vendor-blessed). Possible because the
   image is unsigned, but needs a verified recovery/unbrick path to be safe —
   which does not exist today. **[H]**
4. **Reflash of a modified image** (DIY). Technically the CC table is just data,
   but gated on unknown secure-boot status with **no recovery** → stays
   out of scope and not recommended. **[V]/[H]**

## Recovery & risk (unchanged, firm)

| Action | Risk |
|---|---|
| Everything in this project | None — read-only on local copies; nothing written to camera/SD |
| Built-in look + SDK capture control + `bake_look.py` | None |
| Modified-firmware reflash | Unquantifiable; no verified recovery for this model → not recommended |

---

### Immediate next steps

1. Pick your base look; shoot a quick A/B of the built-in filters vs the 6
   project LUTs (`phase3/preview_contact_sheet.png`).
2. For exact looks with no manual editing: run `phase6/bake_look.py --watch` on
   the Surface against your import folder.
3. Highest-value legitimate test: apply for the SDK and enumerate the real
   programmable capture surface (step 4.2).
4. File the user-LUT feature request to Insta360 (draft on request).
