#!/usr/bin/env python3
"""
Destiny Video Engine — Asset Preparation CLI & Library
1. Cuts out foreground subjects with rembg (u2net) and converts to high-contrast editorial duotone PNGs.
2. Converts raw archive photos into red/black (#C8161D / #0B0B0D) duotone plates.
3. Extracts millisecond word timestamps from ElevenLabs voiceover MP3/WAV via faster-whisper.

Usage:
  python3 -m engine.prepare_assets --video videos/video_02 --voice videos/video_02/audio/voix.mp3
"""

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageOps


def to_duotone_cutout(
    im_rgba: Image.Image,
    dark: tuple[int, int, int] = (11, 11, 13),
    light: tuple[int, int, int] = (236, 228, 228),
    contrast: float = 1.48,
) -> Image.Image:
    """Keeps transparent alpha while converting RGB into crisp high-contrast editorial monochrome."""
    _, _, _, alpha = im_rgba.split()
    gray = ImageOps.grayscale(im_rgba.convert("RGB"))
    gray = ImageEnhance.Contrast(gray).enhance(contrast)
    arr = np.array(gray, dtype=np.float32) / 255.0
    arr = np.clip((arr - 0.12) / 0.80, 0.0, 1.0)
    rgb = np.zeros((*arr.shape, 3), dtype=np.uint8)
    for c in range(3):
        rgb[:, :, c] = (dark[c] * (1.0 - arr) + light[c] * arr).astype(np.uint8)
    res = Image.fromarray(rgb, "RGB").convert("RGBA")
    res.putalpha(alpha)
    return res


def to_red_black_archive(
    im_rgb: Image.Image,
    dark: tuple[int, int, int] = (11, 11, 13),
    crimson: tuple[int, int, int] = (210, 26, 34),
    highlight: tuple[int, int, int] = (245, 215, 215),
    contrast: float = 1.50,
) -> Image.Image:
    """Converts a raw archive photo into crisp red/black duotone with subtle highlights."""
    gray = ImageOps.grayscale(im_rgb.convert("RGB"))
    gray = ImageEnhance.Contrast(gray).enhance(contrast)
    arr = np.array(gray, dtype=np.float32) / 255.0
    rgb = np.zeros((*arr.shape, 3), dtype=np.uint8)
    t1 = np.clip(arr / 0.78, 0.0, 1.0)
    t2 = np.clip((arr - 0.78) / 0.22, 0.0, 1.0)
    for c in range(3):
        base = dark[c] * (1.0 - t1) + crimson[c] * t1
        val = base * (1.0 - t2) + highlight[c] * t2
        rgb[:, :, c] = np.clip(val, 0, 255).astype(np.uint8)
    return Image.fromarray(rgb, "RGB")


def process_raw_images(raw_dir: Path, out_dir: Path, make_cutouts: bool = True, make_archives: bool = True) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    files = sorted(p for p in raw_dir.iterdir() if p.is_file() and p.suffix.lower() in exts)
    if not files:
        print(f"No raw images found in {raw_dir}")
        return

    session = None
    if make_cutouts:
        from rembg import new_session, remove  # noqa: WPS433

        session = new_session("u2net")

    for src in files:
        stem = src.stem
        im_rgb = Image.open(src).convert("RGB")
        if make_archives:
            arch_path = out_dir / f"archive_{stem}.png"
            to_red_black_archive(im_rgb).save(arch_path)
            print(f"Saved archive: {arch_path.name}")
        if make_cutouts:
            from rembg import remove  # noqa: WPS433

            im_rgba = Image.open(src).convert("RGBA")
            cut = remove(im_rgba, session=session)
            cut_path = out_dir / f"cutout_{stem}.png"
            to_duotone_cutout(cut).save(cut_path)
            print(f"Saved cutout: {cut_path.name}")


def transcribe_words(audio_path: Path, out_json: Path, language: str = "fr", model_size: str = "small") -> list[dict]:
    """Decodes audio via ffmpeg and runs faster-whisper for exact millisecond word timestamps."""
    from faster_whisper import WhisperModel

    tmp_f32 = Path("/tmp") / f"{audio_path.stem}_16k.f32"
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(audio_path), "-ar", "16000", "-ac", "1", "-f", "f32le", str(tmp_f32), "-loglevel", "error"],
        check=True,
    )
    audio = np.fromfile(tmp_f32, dtype=np.float32)
    tmp_f32.unlink(missing_ok=True)

    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio, language=language, word_timestamps=True, vad_filter=False)
    words = []
    for seg in segments:
        print(f"[{seg.start:5.2f} -> {seg.end:5.2f}] {seg.text.strip()}")
        if seg.words:
            for w in seg.words:
                words.append({"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(words)} words to {out_json}")
    return words


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare cutout/archive images and Whisper word timestamps.")
    parser.add_argument("--video", type=str, required=True, help="Video folder path (e.g. videos/video_02)")
    parser.add_argument("--voice", type=str, default=None, help="Optional voiceover MP3/WAV path")
    parser.add_argument("--no-cutouts", action="store_true", help="Skip rembg foreground cutouts")
    parser.add_argument("--no-archives", action="store_true", help="Skip red/black duotone archive frames")
    parser.add_argument("--model", type=str, default="small", help="faster-whisper model size")
    args = parser.parse_args()

    vdir = Path(args.video)
    raw_dir = vdir / "raw_assets"
    assets_dir = vdir / "assets"
    if raw_dir.exists():
        process_raw_images(raw_dir, assets_dir, make_cutouts=not args.no_cutouts, make_archives=not args.no_archives)

    if args.voice:
        transcribe_words(Path(args.voice), vdir / "audio" / "words.json", model_size=args.model)


if __name__ == "__main__":
    main()
