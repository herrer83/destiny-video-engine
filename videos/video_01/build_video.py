#!/usr/bin/env python3
"""
Destiny Video Engine — Video 01 Renderer (Format Kalachnikov + Archive Cutouts + Kinetic Subtitles)
Renders 1080x1920 @ 30fps, 59.0s MP4 synced millisecond-for-millisecond to voix_video_01.mp3.

Usage:
  python3 videos/video_01/build_video.py
  python3 videos/video_01/build_video.py --voice path/to/elevenlabs_voice.mp3
  python3 videos/video_01/build_video.py --no-subs --out videos/video_01/render/video_01_nosubs.mp4
"""

import argparse
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 30
DURATION = 59.0
TOTAL_FRAMES = int(round(DURATION * FPS))

CRIMSON = (196, 21, 28)       # #C4151C
CRIMSON_PURE = (200, 22, 29)  # #C8161D
BLACK = (11, 11, 13)          # #0B0B0D
PURE_BLACK = (0, 0, 0)
WHITE = (245, 245, 245)       # #F5F5F5

ROOT = Path(__file__).resolve().parents[2]
VIDEO_DIR = Path(__file__).resolve().parent
ASSETS_DIR = VIDEO_DIR / "assets"
RAW_ASSETS_DIR = VIDEO_DIR / "raw_assets"
AUDIO_DIR = VIDEO_DIR / "audio"
FONT_ANTON = ROOT / "assets" / "fonts" / "Anton-Regular.ttf"
FONT_SANS = Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")

SFX_EVENTS = [
    (0.0, "thud"),
    (2.26, "tick"),
    (2.55, "tick"),
    (2.85, "tick"),
    (3.85, "whoosh"),
    (6.50, "whoosh"),
    (10.05, "click"),
    (12.50, "ping"),
    (15.40, "click"),
    (16.65, "slash"),
    (19.00, "click"),
    (20.50, "stamp"),
    (22.25, "thud"),
    (24.30, "sub"),
    (27.50, "tick"),
    (28.90, "tick"),
    (29.70, "tick"),
    (30.30, "whoosh"),
    (35.45, "click"),
    (37.80, "thud"),
    (44.00, "click"),
    (46.30, "tick"),
    (47.80, "tick"),
    (49.25, "tick"),
    (51.14, "stamp"),
    (52.15, "whoosh"),
    (53.40, "stamp"),
    (55.20, "sub"),
]


def ease_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def font_anton(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_ANTON), size)


def font_sans(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_SANS), size)


def load_rgb_asset(path: Path) -> Image.Image:
    return Image.open(path).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)


def load_rgba_cutout(path: Path, target_h: int) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    ratio = target_h / im.height
    nw = max(1, int(round(im.width * ratio)))
    return im.resize((nw, target_h), Image.Resampling.LANCZOS)


def build_kinetic_chunks():
    """Loads Whisper words.json, cleans French orthography, merges apostrophes/decimals, and groups into 2-4 word chunks."""
    words_path = AUDIO_DIR / "words.json"
    if not words_path.exists():
        return []
    raw = json.loads(words_path.read_text(encoding="utf-8"))

    # Merge apostrophes & decimal/percent splits first
    merged = []
    i = 0
    while i < len(raw):
        w = raw[i]["word"].strip()
        s = raw[i]["start"]
        e = raw[i]["end"]

        # Fix common Whisper tokens before merging
        if w.lower() == "enghanou":
            w = "Ngannou"
        elif w.lower() in ("miochic.", "miochic"):
            w = "Miocic." if w.endswith(".") else "Miocic"
        elif w.lower() == "favoris":
            w = "favori"
        elif w.lower() == "chaos":
            w = "KO"
        elif w.lower() == "implicit.":
            w = "implicite."
        elif w.lower() == "rapportait":
            w = "rapportaient"
        elif w.lower() == "donnez":
            w = "Données"

        # Merge "l" + "'UFC", "d" + "'affilée", "sous" + "mission", "sous" + "-estiment", "6" + ",00,", "16" + ",7" + "%"
        if i + 1 < len(raw):
            nxt = raw[i + 1]["word"].strip()
            if nxt.startswith("'") or nxt.startswith("-") or nxt.startswith(","):
                w = w + nxt
                e = raw[i + 1]["end"]
                i += 1
                # Also merge trailing % if present (e.g. 16,7 + %)
                if i + 1 < len(raw) and raw[i + 1]["word"].strip() in ("%", "%."):
                    w = w + " " + raw[i + 1]["word"].strip()
                    e = raw[i + 1]["end"]
                    i += 1
            elif w.lower() == "sous" and nxt.lower() == "mission":
                w = "soumission"
                e = raw[i + 1]["end"]
                i += 1
            elif nxt in ("%", "%.", "€", "€."):
                w = w + " " + nxt
                e = raw[i + 1]["end"]
                i += 1

        # Clean up spacing in "100€" -> "100 €"
        w = w.replace("€", " €").replace("  €", " €")
        merged.append({"word": w, "start": s, "end": e})
        i += 1

    # Group into punchy 2-3 word chunks (respecting sentence punctuation & pauses > 0.30s)
    chunks = []
    cur = []
    for tok in merged:
        if cur:
            gap = tok["start"] - cur[-1]["end"]
            prev_punct = cur[-1]["word"].endswith((".", ",", "?", "!"))
            total_chars = sum(len(x["word"]) + 1 for x in cur) + len(tok["word"])
            if len(cur) >= 3 or prev_punct or gap > 0.30 or total_chars > 22:
                chunks.append(cur)
                cur = []
        cur.append(tok)
    if cur:
        chunks.append(cur)

    # Compute chunk end bounds cleanly without gaps inside sentences
    result = []
    for idx, ch in enumerate(chunks):
        c_start = ch[0]["start"]
        c_end = ch[-1]["end"] + 0.14
        if idx + 1 < len(chunks):
            c_end = min(c_end, chunks[idx + 1][0]["start"])
        result.append({"start": c_start, "end": c_end, "words": ch})
    return result


def zoom_and_slide(im: Image.Image, progress: float, zoom_end: float = 1.06, slide_x: int = 0, slide_y: int = 0) -> Image.Image:
    scale = 1.0 + (zoom_end - 1.0) * progress
    nw, nh = int(round(W * scale)), int(round(H * scale))
    scaled = im.resize((nw, nh), Image.Resampling.BICUBIC)
    left = (nw - W) // 2 - slide_x
    top = (nh - H) // 2 - slide_y
    left = max(0, min(nw - W, left))
    top = max(0, min(nh - H, top))
    return scaled.crop((left, top, left + W, top + H))


def place_cutout_plate(asset_img: Image.Image, bg_plate: Image.Image, progress: float, base_scale: float = 0.78, zoom_end: float = 1.06, shift_y: int = -40, slide_x: int = 0, slide_y: int = 0) -> Image.Image:
    frame = bg_plate.copy()
    scale = base_scale * (1.0 + (zoom_end - 1.0) * progress)
    nw, nh = int(round(W * scale)), int(round(H * scale))
    scaled = asset_img.resize((nw, nh), Image.Resampling.BICUBIC)
    feather = 48
    mx = np.ones(nw, dtype=np.float32)
    my = np.ones(nh, dtype=np.float32)
    ramp = np.linspace(0.0, 1.0, feather, dtype=np.float32)
    mx[:feather] = ramp
    mx[-feather:] = ramp[::-1]
    my[:feather] = ramp
    my[-feather:] = ramp[::-1]
    mask = Image.fromarray((np.outer(my, mx) * 255.0).astype(np.uint8), mode="L")
    px = (W - nw) // 2 + slide_x
    py = (H - nh) // 2 + shift_y + slide_y
    frame.paste(scaled, (px, py), mask)
    return frame


def paste_rgba_cutout(frame: Image.Image, cutout: Image.Image, cx: int, bottom_y: int, zoom_scale: float = 1.0, slide_x: int = 0, slide_y: int = 0):
    if abs(zoom_scale - 1.0) > 1e-3:
        nw = max(1, int(round(cutout.width * zoom_scale)))
        nh = max(1, int(round(cutout.height * zoom_scale)))
        im = cutout.resize((nw, nh), Image.Resampling.BICUBIC)
    else:
        im = cutout
    px = cx - im.width // 2 + slide_x
    py = bottom_y - im.height + slide_y
    frame.paste(im, (px, py), im)


def paste_framed_archive(frame: Image.Image, archive_im: Image.Image, cx: int, cy: int, box_w: int = 860, box_h: int = 500, zoom_p: float = 0.0, border_col=BLACK, border_w: int = 10):
    """Places a real photo converted to red/black duotone inside a crisp rectangular frame with gentle zoom."""
    scale = 1.0 + 0.07 * zoom_p
    iw, ih = archive_im.size
    # Cover crop to box_w x box_h
    ratio = max(box_w / iw, box_h / ih) * scale
    rw, rh = int(round(iw * ratio)), int(round(ih * ratio))
    resized = archive_im.resize((rw, rh), Image.Resampling.BICUBIC)
    left = max(0, (rw - box_w) // 2)
    top = max(0, (rh - box_h) // 2)
    cropped = resized.crop((left, top, left + box_w, top + box_h))
    x0 = cx - box_w // 2
    y0 = cy - box_h // 2
    d = ImageDraw.Draw(frame)
    d.rectangle([x0 - border_w, y0 - border_w, x0 + box_w + border_w, y0 + box_h + border_w], fill=border_col)
    frame.paste(cropped, (x0, y0))


def draw_centered_text(draw: ImageDraw.ImageDraw, text: str, y: int, fnt: ImageFont.FreeTypeFont, fill: tuple, max_width: int = 940):
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    if tw > max_width:
        scale = max_width / tw
        fnt = ImageFont.truetype(fnt.path, max(16, int(fnt.size * scale)))
        bbox = draw.textbbox((0, 0), text, font=fnt)
        tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (W - tw) // 2 - bbox[0]
    draw.text((x, y - bbox[1]), text, font=fnt, fill=fill)
    return tw, th


def draw_white_box_at(img: Image.Image, text: str, cx: int, cy: int, fnt: ImageFont.FreeTypeFont, bg=WHITE, fg=BLACK, border=BLACK, pad_x=26, pad_y=13, border_w=4):
    draw = ImageDraw.Draw(img)
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    bw, bh = tw + 2 * pad_x, th + 2 * pad_y
    x0, y0 = cx - bw // 2, cy - bh // 2
    draw.rectangle([x0, y0, x0 + bw, y0 + bh], fill=bg, outline=border, width=border_w)
    draw.text((x0 + pad_x - bbox[0], y0 + pad_y - bbox[1]), text, font=fnt, fill=fg)


def draw_white_box(img: Image.Image, text: str, cy: int, fnt: ImageFont.FreeTypeFont, bg=WHITE, fg=BLACK, border=BLACK, pad_x=26, pad_y=13, border_w=4):
    draw_white_box_at(img, text, W // 2, cy, fnt, bg=bg, fg=fg, border=border, pad_x=pad_x, pad_y=pad_y, border_w=border_w)


def draw_angled_stamp(img: Image.Image, text: str, cx: int, cy: int, fnt: ImageFont.FreeTypeFont, angle: float = -8.0, scale: float = 1.0, bg=BLACK, fg=WHITE, border=WHITE):
    tmp_draw = ImageDraw.Draw(img)
    bbox = tmp_draw.textbbox((0, 0), text, font=fnt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 34, 18
    bw, bh = tw + 2 * pad_x, th + 2 * pad_y
    stamp = Image.new("RGBA", (bw + 20, bh + 20), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rectangle([10, 10, 10 + bw, 10 + bh], fill=bg + (255,), outline=border + (255,), width=5)
    sd.rectangle([17, 17, 3 + bw, 3 + bh], outline=border + (255,), width=2)
    sd.text((10 + pad_x - bbox[0], 10 + pad_y - bbox[1]), text, font=fnt, fill=fg + (255,))
    if abs(scale - 1.0) > 1e-3:
        stamp = stamp.resize((max(1, int(stamp.width * scale)), max(1, int(stamp.height * scale))), Image.Resampling.BICUBIC)
    rot = stamp.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    img.paste(rot, (cx - rot.width // 2, cy - rot.height // 2), rot)


def draw_kinetic_subtitles(img: Image.Image, t_sec: float, chunks: list):
    """Big (62px) animated word-by-word kinetic subtitles strictly inside y = 1220..1390."""
    active = None
    for ch in chunks:
        if ch["start"] <= t_sec <= ch["end"]:
            active = ch
            break
    if not active:
        return

    # Chunk pop-in animation (0.0 -> 0.11s): scale bounce + upward slide
    dt = max(0.0, t_sec - active["start"])
    pop_p = ease_out(min(1.0, dt / 0.11))
    chunk_scale = 1.15 - 0.15 * pop_p
    y_offset = int((1.0 - pop_p) * 16)

    base_size = int(round(62 * chunk_scale))
    fnt_norm = font_anton(base_size)
    fnt_active = font_anton(int(round(base_size * 1.12)))

    words = active["words"]
    # Measure word widths & wrap if > 920px
    tmp = ImageDraw.Draw(img)
    space_w = 18

    rendered_tokens = []
    for tok in words:
        txt = tok["word"].upper()
        is_now = (tok["start"] - 0.03) <= t_sec <= (tok["end"] + 0.04)
        fnt = fnt_active if is_now else fnt_norm
        bbox = tmp.textbbox((0, 0), txt, font=fnt)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        rendered_tokens.append({"txt": txt, "now": is_now, "fnt": fnt, "bbox": bbox, "tw": tw, "th": th})

    # Split into 1 or 2 lines if total width exceeds 920px
    lines = []
    cur_line = []
    cur_w = 0
    for rt in rendered_tokens:
        add_w = rt["tw"] + (space_w if cur_line else 0)
        if cur_line and cur_w + add_w > 920:
            lines.append(cur_line)
            cur_line = [rt]
            cur_w = rt["tw"]
        else:
            cur_line.append(rt)
            cur_w += add_w
    if cur_line:
        lines.append(cur_line)

    line_h = 84
    total_h = len(lines) * line_h
    y_center_band = 1300 + y_offset
    y_start = y_center_band - total_h // 2

    for li, line in enumerate(lines):
        total_lw = sum(rt["tw"] for rt in line) + space_w * (len(line) - 1)
        x = (W - total_lw) // 2
        cy = y_start + li * line_h + line_h // 2
        for rt in line:
            bbox = rt["bbox"]
            tw, th = rt["tw"], rt["th"]
            tx = x - bbox[0]
            ty = cy - th // 2 - bbox[1]
            if rt["now"]:
                # Active spoken word: punchy inverted white/black or crimson/black pill + slight lift
                pill_pad_x, pill_pad_y = 14, 8
                px0 = x - pill_pad_x
                py0 = cy - th // 2 - pill_pad_y - 4
                px1 = x + tw + pill_pad_x
                py1 = cy + th // 2 + pill_pad_y - 4
                tmp.rectangle([px0, py0, px1, py1], fill=WHITE, outline=BLACK, width=5)
                tmp.text((tx, ty - 4), rt["txt"], font=rt["fnt"], fill=BLACK)
            else:
                # Non-active word: bold white with heavy crisp black stroke
                tmp.text((tx, ty), rt["txt"], font=rt["fnt"], fill=WHITE, stroke_width=8, stroke_fill=BLACK)
            x += tw + space_w


def make_grain(seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    g = rng.integers(-6, 7, size=(H // 2, W // 2, 1), dtype=np.int16)
    return np.repeat(np.repeat(g, 2, axis=0), 2, axis=1)


def make_crimson_plate(grain: np.ndarray, divider_y=None, two_col: bool = False, seal_frame: bool = False) -> Image.Image:
    base = np.full((H, W, 3), CRIMSON, dtype=np.int16)
    base = np.clip(base + grain, 0, 255).astype(np.uint8)
    img = Image.fromarray(base, "RGB")
    draw = ImageDraw.Draw(img)
    if divider_y:
        for yy in divider_y:
            draw.line([(90, yy), (W - 90, yy)], fill=BLACK, width=5)
    if two_col:
        draw.rectangle([90, 350, W - 90, 1080], outline=BLACK, width=5)
        draw.line([(W // 2, 350), (W // 2, 1080)], fill=BLACK, width=4)
    if seal_frame:
        draw.rectangle([90, 340, W - 90, 352], fill=BLACK)
        draw.rectangle([90, 1080, W - 90, 1092], fill=BLACK)
    return img


def render_audio_wav(out_wav: Path):
    sr = 48000
    n_samples = int(DURATION * sr)
    audio = np.zeros((n_samples, 2), dtype=np.float32)

    t = np.arange(n_samples) / sr
    beat_phase = np.mod(t, 0.5)
    pulse_env = np.exp(-beat_phase * 14.0)
    sub_bed = 0.032 * np.sin(2 * np.pi * 55.0 * t) * (0.4 + 0.6 * pulse_env)
    audio[:, 0] += sub_bed
    audio[:, 1] += sub_bed

    rng = np.random.default_rng(123)
    for t_ev, kind in SFX_EVENTS:
        idx = int(t_ev * sr)
        if kind == "thud":
            dur = int(0.28 * sr)
            tt = np.arange(dur) / sr
            sig = 0.36 * np.sin(2 * np.pi * (85.0 * np.exp(-tt * 8.0) + 38.0) * tt) * np.exp(-tt * 12.0)
        elif kind == "sub":
            dur = int(0.45 * sr)
            tt = np.arange(dur) / sr
            sig = 0.40 * np.sin(2 * np.pi * 46.0 * tt) * np.exp(-tt * 5.0)
        elif kind == "stamp":
            dur = int(0.18 * sr)
            tt = np.arange(dur) / sr
            noise = rng.normal(0, 1, dur) * np.exp(-tt * 35.0)
            body = np.sin(2 * np.pi * 110.0 * tt) * np.exp(-tt * 22.0)
            sig = 0.32 * (0.55 * body + 0.45 * noise)
        elif kind == "whoosh":
            dur = int(0.22 * sr)
            tt = np.arange(dur) / sr
            env = np.sin(np.pi * tt / 0.22) ** 1.5
            noise = rng.normal(0, 1, dur)
            kernel = np.ones(18) / 18.0
            sig = 0.22 * np.convolve(noise, kernel, mode="same") * env
        elif kind == "slash":
            dur = int(0.14 * sr)
            tt = np.arange(dur) / sr
            sig = 0.24 * rng.normal(0, 1, dur) * np.exp(-tt * 32.0)
        elif kind == "ping":
            dur = int(0.30 * sr)
            tt = np.arange(dur) / sr
            sig = 0.18 * np.sin(2 * np.pi * 880.0 * tt) * np.exp(-tt * 12.0)
        elif kind == "click":
            dur = int(0.05 * sr)
            tt = np.arange(dur) / sr
            sig = 0.26 * np.sin(2 * np.pi * 1400.0 * tt) * np.exp(-tt * 80.0)
        else:
            dur = int(0.03 * sr)
            tt = np.arange(dur) / sr
            sig = 0.16 * np.sin(2 * np.pi * 1900.0 * tt) * np.exp(-tt * 110.0)

        end = min(n_samples, idx + len(sig))
        seg = sig[: end - idx]
        audio[idx:end, 0] += seg
        audio[idx:end, 1] += seg

    audio = np.clip(audio, -0.95, 0.95)
    pcm = (audio * 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def main():
    default_voice = AUDIO_DIR / "voix_video_01.mp3"
    parser = argparse.ArgumentParser()
    parser.add_argument("--voice", type=str, default=str(default_voice) if default_voice.exists() else None, help="Voiceover MP3/WAV path")
    parser.add_argument("--no-subs", action="store_true", help="Disable burned-in subtitles")
    parser.add_argument("--out", type=str, default=str(VIDEO_DIR / "render" / "video_01.mp4"))
    args = parser.parse_args()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wav_path = out_path.parent / "sfx_bed.wav"

    print("Loading real cutouts, archives, maps, and Destiny logo...")
    # Cutouts (RGBA transparent)
    cut_ngannou = load_rgba_cutout(ASSETS_DIR / "cutout_01_ngannou.png", target_h=680)
    cut_carwin = load_rgba_cutout(ASSETS_DIR / "cutout_04_carwin.png", target_h=640)
    cut_miocic_win = load_rgba_cutout(ASSETS_DIR / "cutout_06_miocic_win.png", target_h=660)

    # Real red/black duotone archives (RGB)
    arch_ngannou_miocic = Image.open(ASSETS_DIR / "archive_02_ngannou_miocic.png").convert("RGB")
    arch_overeem = Image.open(ASSETS_DIR / "archive_03_overeem.png").convert("RGB")
    arch_carwin_lesnar = Image.open(ASSETS_DIR / "archive_05_carwin_lesnar.png").convert("RGB")
    arch_miocic_win = Image.open(ASSETS_DIR / "archive_06_miocic_win.png").convert("RGB")

    # Destiny logo (original square on pure black for seamless dark end-card)
    destiny_logo = Image.open(RAW_ASSETS_DIR / "destiny_logo.png").convert("RGB").resize((660, 660), Image.Resampling.LANCZOS)

    # Vector assets & generated glove cutout
    a2_glove = load_rgb_asset(ASSETS_DIR / "a2_glove.jpg")
    c1_vegas = load_rgb_asset(ASSETS_DIR / "c1_las_vegas.jpg")
    c2_octagon = load_rgb_asset(ASSETS_DIR / "c2_octagon.jpg")
    c3_boston = load_rgb_asset(ASSETS_DIR / "c3_boston.jpg")

    grain = make_grain()
    plate_crimson = make_crimson_plate(grain)
    plate_d1 = make_crimson_plate(grain, divider_y=[335, 1105])
    plate_d2 = make_crimson_plate(grain, two_col=True)
    plate_d3 = make_crimson_plate(grain, seal_frame=True)
    plate_black = Image.fromarray(np.clip(np.full((H, W, 3), BLACK, dtype=np.int16) + grain, 0, 255).astype(np.uint8), "RGB")
    plate_pure_black = Image.new("RGB", (W, H), PURE_BLACK)

    chunks = build_kinetic_chunks()
    print(f"Loaded {len(chunks)} kinetic subtitle chunks.")

    print("Synthesizing editorial SFX bed...")
    render_audio_wav(wav_path)

    if args.voice:
        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
            "-i", str(wav_path),
            "-i", args.voice,
            "-filter_complex", "[1:a]volume=0.38[sfx];[2:a]loudnorm=I=-14:TP=-1.5:LRA=7[vox];[sfx][vox]amix=inputs=2:duration=first:dropout_transition=2[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-t", str(DURATION),
            str(out_path),
        ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
            "-i", str(wav_path),
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-t", str(DURATION),
            str(out_path),
        ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    f_anton_xl = font_anton(165)
    f_anton_lg = font_anton(124)
    f_sans_tag = font_sans(29)
    f_sans_sm = font_sans(25)
    f_stamp = font_anton(52)

    print(f"Rendering {TOTAL_FRAMES} frames ({DURATION}s @ {FPS}fps)...")
    for frame_idx in range(TOTAL_FRAMES):
        t = frame_idx / FPS

        # Cut 01 (0.00 - 2.26): 01_ngannou cutout + giant UFC 220 behind
        if t < 2.26:
            p = t / 2.26
            frame = plate_crimson.copy()
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "UFC 220", 315, f_anton_xl, BLACK)
            sx = int((1.0 - ease_out(min(1.0, p * 2.8))) * 150)
            paste_rgba_cutout(frame, cut_ngannou, W // 2, 1140, zoom_scale=1.0 + 0.06 * p, slide_x=sx)

        # Cut 02 (2.26 - 3.90): 01_ngannou cutout + rolling 0% -> 64%
        elif t < 3.90:
            p = (t - 2.26) / 1.64
            frame = plate_crimson.copy()
            d = ImageDraw.Draw(frame)
            val = int(round(64 * ease_out(min(1.0, (t - 2.26) / 0.85))))
            draw_centered_text(d, f"{val} %", 310, font_anton(180), BLACK)
            paste_rgba_cutout(frame, cut_ngannou, W // 2, 1140, zoom_scale=1.03 + 0.05 * p)
            draw_white_box(frame, "FRANCIS NGANNOU · FAVORI", 1125, f_sans_tag)

        # Cut 03 (3.90 - 6.45): 02_ngannou_vs_miocic archive frame ("face au champion Stipe Miocic")
        elif t < 6.45:
            p = (t - 3.90) / 2.55
            frame = zoom_and_slide(plate_d1, p, 1.04)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "UFC 220 · BOSTON", 375, f_sans_tag, BLACK)
            paste_framed_archive(frame, arch_ngannou_miocic, W // 2, 710, box_w=860, box_h=500, zoom_p=p)
            draw_white_box(frame, "NGANNOU vs MIOCIC (CHAMPION)", 1015, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 04 (6.45 - 10.05): 4x R1 glove ("Son bilan avant le choc : 4 finitions d'affilée au 1er round")
        elif t < 10.05:
            p = (t - 6.45) / 3.60
            sy = int((1.0 - ease_out(min(1.0, p * 3.0))) * 80)
            frame = place_cutout_plate(a2_glove, plate_crimson, p, base_scale=0.65, zoom_end=1.06, shift_y=-95, slide_y=sy)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "4x R1", 295, f_anton_xl, BLACK)
            draw_white_box(frame, "MIHAJLOVIĆ · HAMILTON · ARLOVSKI", 1135, f_sans_sm)

        # Cut 05 (10.05 - 12.50): 03_ngannou_vs_overeem archive frame ("dont Overeem en 1 minute 42")
        elif t < 12.50:
            p = (t - 10.05) / 2.45
            frame = zoom_and_slide(plate_d1, p, 1.05)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "ARCHIVE · UFC 218", 375, f_sans_tag, BLACK)
            paste_framed_archive(frame, arch_overeem, W // 2, 710, box_w=860, box_h=500, zoom_p=p)
            draw_white_box(frame, "OVEREEM KO · 1:42", 1015, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 06 (12.50 - 15.40): Las Vegas map ("Le marché oublie pourtant l'UFC 116")
        elif t < 15.40:
            p = (t - 12.50) / 2.90
            frame = place_cutout_plate(c1_vegas, plate_black, p, base_scale=0.76, zoom_end=1.06, shift_y=-45)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "2010", 295, f_anton_xl, WHITE)
            draw_white_box(frame, "LAS VEGAS · UFC 116", 1115, f_sans_tag, bg=BLACK, fg=WHITE, border=CRIMSON_PURE)

        # Cut 07 (15.40 - 19.00): 04_shane_carwin cutout + giant 12-0 + strikethrough INVAINCU
        elif t < 19.00:
            p = (t - 15.40) / 3.60
            frame = plate_crimson.copy()
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "12 - 0", 300, f_anton_xl, BLACK)
            sy = int((1.0 - ease_out(min(1.0, p * 3.0))) * 80)
            paste_rgba_cutout(frame, cut_carwin, W // 2, 1115, zoom_scale=1.0 + 0.05 * p, slide_y=sy)
            if t >= 16.50:
                sp = ease_out(min(1.0, (t - 16.50) / 0.2))
                draw_angled_stamp(frame, "12x ROUND 1", W // 2, 1085, f_stamp, angle=-6.0, scale=1.18 - 0.18 * sp, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 08 (19.00 - 22.25): ROUND 2 + CARDIO VIDE stamp ("Face à Brock Lesnar, son cardio lâche au 2e round")
        elif t < 22.25:
            p = (t - 19.00) / 3.25
            frame = zoom_and_slide(plate_d1, p, 1.05)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "ROUND 2", 455, f_anton_xl, BLACK)
            if t >= 20.45:
                sp = ease_out(min(1.0, (t - 20.45) / 0.2))
                draw_angled_stamp(frame, "CARDIO VIDE", W // 2, 745, f_stamp, angle=-8.0, scale=1.22 - 0.22 * sp, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 09 (22.25 - 24.30): 05_carwin_lesnar archive frame ("soumission à 2 minutes 19")
        elif t < 24.30:
            p = (t - 22.25) / 2.05
            frame = zoom_and_slide(plate_d1, p, 1.05)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "ARCHIVE · UFC 116", 375, f_sans_tag, BLACK)
            paste_framed_archive(frame, arch_carwin_lesnar, W // 2, 710, box_w=860, box_h=500, zoom_p=p)
            draw_white_box(frame, "BROCK LESNAR · SOUMISSION 2:19", 1015, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 10 (24.30 - 26.05): Hard #0B0B0D rupture ("Le biais est mécanique.")
        elif t < 26.05:
            p = (t - 24.30) / 1.75
            frame = zoom_and_slide(plate_black, p, 1.06)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "LE BIAIS ?", 595, f_anton_xl, WHITE)

        # Cut 11 (26.05 - 30.30): Octagon tactical schema ("Les parieurs surpayent l'image du KO rapide et sous-estiment l'endurance.")
        elif t < 30.30:
            p = (t - 26.05) / 4.25
            frame = place_cutout_plate(c2_octagon, plate_black, p, base_scale=0.74, zoom_end=1.06, shift_y=-55)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "MÉCANIQUE DU MARCHÉ", 300, f_sans_tag, WHITE)
            if t >= 26.80:
                d.line([(360, 540), (240, 440)], fill=WHITE, width=3)
                draw_white_box_at(frame, "HYPE KO R1", 230, 415, f_sans_sm)
            if t >= 28.40:
                d.line([(720, 540), (830, 440)], fill=WHITE, width=3)
                draw_white_box_at(frame, "CARDIO R2+", 845, 415, f_sans_sm)
            if t >= 29.30:
                d.line([(540, 860), (540, 945)], fill=WHITE, width=3)
                draw_white_box_at(frame, "LUTTE & CONTRÔLE", W // 2, 975, f_sans_sm)
            draw_white_box(frame, "HIGHLIGHT ≠ COTE", 1110, f_sans_tag, bg=CRIMSON_PURE, fg=WHITE, border=WHITE)

        # Cut 12 (30.30 - 35.45): 523 combats / 20% ("Sur 523 combats UFC en 5 rounds, seuls 20% finissent au 1er.")
        elif t < 35.45:
            p = (t - 30.30) / 5.15
            sx = int((1.0 - ease_out(min(1.0, p * 3.5))) * -90)
            frame = zoom_and_slide(plate_d2, p, 1.05, slide_x=sx)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "523 COMBATS (5 ROUNDS)", 400, f_sans_tag, BLACK)
            val = int(round(20 * ease_out(min(1.0, (t - 32.80) / 0.9))))
            draw_centered_text(d, f"{val} %", 535, f_anton_xl, BLACK)
            draw_white_box(frame, "FINITIONS AU 1ER ROUND", 830, f_sans_tag)

        # Cut 13 (35.45 - 37.80): 42% ("42% vont à la décision.")
        elif t < 37.80:
            p = (t - 35.45) / 2.35
            sx = int((1.0 - ease_out(min(1.0, p * 3.5))) * 90)
            frame = zoom_and_slide(plate_d2, p, 1.05, slide_x=sx)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "523 COMBATS (5 ROUNDS)", 400, f_sans_tag, BLACK)
            val = int(round(42 * ease_out(min(1.0, (t - 35.45) / 0.65))))
            draw_centered_text(d, f"{val} %", 535, f_anton_xl, BLACK)
            draw_white_box(frame, "VICTOIRES AUX JUGES (DÉCISION)", 830, f_sans_tag)

        # Cut 14 (37.80 - 44.00): Boston map ("À l'UFC 220, la décision payait 6,00, soit 16,7% implicite.")
        elif t < 44.00:
            p = (t - 37.80) / 6.20
            frame = place_cutout_plate(c3_boston, plate_black, p, base_scale=0.76, zoom_end=1.06, shift_y=-45)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "DÉCISION @ 6,00", 295, f_anton_lg, WHITE)
            draw_white_box(frame, "16,7 % IMPLICITE · BOSTON UFC 220", 1115, f_sans_tag, bg=CRIMSON_PURE, fg=WHITE, border=WHITE)

        # Cut 15 (44.00 - 49.25): 06_miocic_win archive + scorecard ("Miocic survit au 1er round, place 6 takedowns et gagne 50 à 44.")
        elif t < 49.25:
            p = (t - 44.00) / 5.25
            frame = zoom_and_slide(plate_d1, p, 1.05)
            paste_framed_archive(frame, arch_miocic_win, W // 2, 620, box_w=820, box_h=450, zoom_p=p)
            if t >= 46.20:
                draw_white_box(frame, "6 TAKEDOWNS RÉUSSIS", 930, f_sans_tag)
            if t >= 47.60:
                draw_white_box(frame, "DÉCISION UNANIME : 50 - 44", 1030, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 16 (49.25 - 52.15): 06_miocic_win cutout + rolling 100€ -> 600€ + +500€ NET stamp
        elif t < 52.15:
            p = (t - 49.25) / 2.90
            frame = plate_crimson.copy()
            d = ImageDraw.Draw(frame)
            val = 100 + int(round(500 * ease_out(min(1.0, (t - 49.40) / 1.4))))
            draw_centered_text(d, f"{val} €", 295, f_anton_xl, BLACK)
            paste_rgba_cutout(frame, cut_miocic_win, W // 2, 1115, zoom_scale=1.0 + 0.06 * p)
            if t >= 51.10:
                sp = ease_out(min(1.0, (t - 51.10) / 0.2))
                draw_angled_stamp(frame, "+500 € NET", W // 2, 1125, f_stamp, angle=-8.0, scale=1.24 - 0.24 * sp, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 17 (52.15 - 55.20): SURCOTÉ + FINISSEUR R1 stamp ("Le public paie toujours pour le frisson du 1er round.")
        elif t < 55.20:
            p = (t - 52.15) / 3.05
            frame = zoom_and_slide(plate_d3, p, 1.05)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "SURCOTÉ", 475, f_anton_xl, BLACK)
            if t >= 53.30:
                sp = ease_out(min(1.0, (t - 53.30) / 0.2))
                draw_angled_stamp(frame, "FINISSEUR R1", W // 2, 800, f_stamp, angle=-7.0, scale=1.18 - 0.18 * sp, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 18 (55.20 - 59.00): Real Destiny logo on pure black end-card ("Données et grilles d'analyse sur Destiny, lien en bio.")
        else:
            p = (t - 55.20) / 3.80
            frame = plate_pure_black.copy()
            scale = 1.0 + 0.06 * p
            lw = int(round(destiny_logo.width * scale))
            lh = int(round(destiny_logo.height * scale))
            logo_scaled = destiny_logo.resize((lw, lh), Image.Resampling.BICUBIC)
            feather = 90
            mx = np.ones(lw, dtype=np.float32)
            my = np.ones(lh, dtype=np.float32)
            ramp = np.linspace(0.0, 1.0, feather, dtype=np.float32)
            mx[:feather] = ramp
            mx[-feather:] = ramp[::-1]
            my[:feather] = ramp
            my[-feather:] = ramp[::-1]
            lmask = Image.fromarray((np.outer(my, mx) * 255.0).astype(np.uint8), mode="L")
            frame.paste(logo_scaled, ((W - lw) // 2, 340 - (lh - destiny_logo.height) // 2), lmask)
            d = ImageDraw.Draw(frame)
            d.rectangle([160, 1020, W - 160, 1026], fill=CRIMSON_PURE)
            draw_white_box(frame, "DONNÉES & GRILLES · LIEN EN BIO", 1100, f_sans_tag, bg=CRIMSON_PURE, fg=WHITE, border=WHITE)

        if not args.no_subs:
            draw_kinetic_subtitles(frame, t, chunks)

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        sys.exit(f"ffmpeg failed with exit code {ret}")
    if wav_path.exists():
        wav_path.unlink()
    print(f"Done! Video written to {out_path}")


if __name__ == "__main__":
    main()
