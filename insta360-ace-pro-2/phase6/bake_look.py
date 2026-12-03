#!/usr/bin/env python3
"""
Phase 6 - automatic look-baker for the Insta360 Ace Pro 2 (Windows-friendly).

Goal: get your chosen custom look onto every photo and video with NO manual
editing, while never touching the camera. You shoot FLAT (or I-Log) on the
camera, drop the files in a watched folder, and this bakes your .cube LUT into
a ready-to-post copy. It is the supported, fully reversible stand-in for an
in-camera custom profile until Insta360 exposes user LUTs.

It wraps ffmpeg (the same lut3d math the camera's hardware LUT would apply):
  * Video: re-encodes with -vf lut3d, copying audio. H.264/HEVC, high quality.
  * Photo (JPG/PNG): single-frame lut3d.
  * Originals are never modified; output goes to a sibling 'baked/' folder.
  * --watch mode polls the input folder and bakes new files as they land, so
    the workflow is "import from camera -> done", hands-off.

This does not contact the camera and writes nothing to it or to any SD card.

Setup (Surface): install ffmpeg (winget install Gyan.FFmpeg) and Python 3.12.
Usage:
    python bake_look.py --lut ..\\phase3\\luts\\ccd_flash.cube --in C:\\clips
    python bake_look.py --lut ..\\phase3\\luts\\kodak_warm_film.cube --in C:\\clips --watch
    python bake_look.py --lut <cube> --in <folder> --crf 16 --hevc
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

VIDEO_EXT = {".mp4", ".mov", ".mkv", ".m4v"}
PHOTO_EXT = {".jpg", ".jpeg", ".png", ".tif", ".tiff"}


def ffmpeg_bin() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        sys.exit("ffmpeg not found on PATH. Install it: winget install Gyan.FFmpeg")
    return exe


def bake_one(ff: str, src: Path, lut: Path, out: Path, crf: int, hevc: bool) -> bool:
    out.parent.mkdir(parents=True, exist_ok=True)
    # ffmpeg wants forward slashes inside the filter graph, even on Windows.
    lut_arg = lut.as_posix().replace(":", "\\:")
    vf = f"lut3d='{lut_arg}'"
    if src.suffix.lower() in VIDEO_EXT:
        vcodec = ["-c:v", "libx265" if hevc else "libx264",
                  "-crf", str(crf), "-preset", "medium",
                  "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart"]
    else:
        vcodec = ["-frames:v", "1"]
    cmd = [ff, "-y", "-i", str(src), "-vf", vf, *vcodec, str(out)]
    print(f"  baking {src.name} -> {out.name}")
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if r.returncode != 0:
        print(f"  ! ffmpeg failed on {src.name}:\n{r.stderr.decode(errors='replace')[-600:]}")
        return False
    return True


def targets(in_dir: Path):
    for p in sorted(in_dir.iterdir()):
        if p.is_file() and p.suffix.lower() in (VIDEO_EXT | PHOTO_EXT):
            yield p


def out_path(src: Path, in_dir: Path, lut: Path) -> Path:
    tag = lut.stem
    return in_dir / "baked" / f"{src.stem}__{tag}{src.suffix}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lut", required=True, type=Path, help="the .cube look to bake in")
    ap.add_argument("--in", dest="in_dir", required=True, type=Path, help="folder of camera files")
    ap.add_argument("--crf", type=int, default=18, help="video quality, lower=better (16-20 typical)")
    ap.add_argument("--hevc", action="store_true", help="HEVC/H.265 instead of H.264")
    ap.add_argument("--watch", action="store_true", help="keep running and bake new files as they arrive")
    args = ap.parse_args()

    ff = ffmpeg_bin()
    if not args.lut.is_file():
        sys.exit(f"LUT not found: {args.lut}")
    if not args.in_dir.is_dir():
        sys.exit(f"Input folder not found: {args.in_dir}")

    done: set[Path] = set()

    def pass_once() -> int:
        n = 0
        for src in targets(args.in_dir):
            dst = out_path(src, args.in_dir, args.lut)
            if src in done or dst.exists():
                done.add(src)
                continue
            if bake_one(ff, src, args.lut, dst, args.crf, args.hevc):
                done.add(src)
                n += 1
        return n

    print(f"look: {args.lut.stem}   input: {args.in_dir}   output: {args.in_dir / 'baked'}")
    made = pass_once()
    print(f"baked {made} file(s).")
    if not args.watch:
        return 0
    print("watching for new files (Ctrl+C to stop)...")
    try:
        while True:
            time.sleep(4)
            made = pass_once()
            if made:
                print(f"  +{made} new")
    except KeyboardInterrupt:
        print("\nstopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
