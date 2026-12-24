"""
Destiny Video Engine — Kalachnikov Format Renderer Core
Provides all standard visual components, kinetic subtitles (62px), audio SFX synthesis,
and FFmpeg streaming encoder for 1080x1920 @ 30fps Shorts.
"""

import json
import subprocess
import sys
import wave
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 30

CRIMSON = (196, 21, 28)       # #C4151C
CRIMSON_PURE = (200, 22, 29)  # #C8161D
BLACK = (11, 11, 13)          # #0B0B0D
PURE_BLACK = (0, 0, 0)
WHITE = (245, 245, 245)       # #F5F5F5

ROOT = Path(__file__).resolve().parents[1]
FONT_ANTON = ROOT / "assets" / "fonts" / "Anton-Regular.ttf"
FONT_SANS = Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")
DESTINY_LOGO_PATH = ROOT / "assets" / "branding" / "destiny_logo.png"


def ease_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def font_anton(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_ANTON), size)


def font_sans(size: int) -> ImageFont.FreeTypeFont:
    for candidate in (
        FONT_SANS,
        Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
        Path("/Library/Fonts/Arial Bold.ttf"),
        FONT_ANTON,
    ):
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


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


def load_destiny_logo(size: int = 660, fallback_path: Path | None = None) -> Image.Image:
    path = DESTINY_LOGO_PATH if DESTINY_LOGO_PATH.exists() else fallback_path
    if path is None or not path.exists():
        raise FileNotFoundError("Destiny logo asset not found in assets/branding/destiny_logo.png")
    return Image.open(path).convert("RGB").resize((size, size), Image.Resampling.LANCZOS)


def make_grain(seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    g = rng.integers(-6, 7, size=(H // 2, W // 2, 1), dtype=np.int16)
    return np.repeat(np.repeat(g, 2, axis=0), 2, axis=1)


def make_crimson_plate(
    grain: np.ndarray,
    divider_y: list[int] | None = None,
    two_col: bool = False,
    seal_frame: bool = False,
) -> Image.Image:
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


def make_black_plate(grain: np.ndarray) -> Image.Image:
    base = np.clip(np.full((H, W, 3), BLACK, dtype=np.int16) + grain, 0, 255).astype(np.uint8)
    return Image.fromarray(base, "RGB")


def zoom_and_slide(
    im: Image.Image,
    progress: float,
    zoom_end: float = 1.06,
    slide_x: int = 0,
    slide_y: int = 0,
) -> Image.Image:
    scale = 1.0 + (zoom_end - 1.0) * progress
    nw, nh = int(round(W * scale)), int(round(H * scale))
    scaled = im.resize((nw, nh), Image.Resampling.BICUBIC)
    left = max(0, min(nw - W, (nw - W) // 2 - slide_x))
    top = max(0, min(nh - H, (nh - H) // 2 - slide_y))
    return scaled.crop((left, top, left + W, top + H))


def place_cutout_plate(
    asset_img: Image.Image,
    bg_plate: Image.Image,
    progress: float,
    base_scale: float = 0.78,
    zoom_end: float = 1.06,
    shift_y: int = -40,
    slide_x: int = 0,
    slide_y: int = 0,
    feather: int = 48,
) -> Image.Image:
    frame = bg_plate.copy()
    scale = base_scale * (1.0 + (zoom_end - 1.0) * progress)
    nw, nh = int(round(W * scale)), int(round(H * scale))
    scaled = asset_img.resize((nw, nh), Image.Resampling.BICUBIC)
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


def paste_rgba_cutout(
    frame: Image.Image,
    cutout: Image.Image,
    cx: int,
    bottom_y: int,
    zoom_scale: float = 1.0,
    slide_x: int = 0,
    slide_y: int = 0,
) -> None:
    if abs(zoom_scale - 1.0) > 1e-3:
        nw = max(1, int(round(cutout.width * zoom_scale)))
        nh = max(1, int(round(cutout.height * zoom_scale)))
        im = cutout.resize((nw, nh), Image.Resampling.BICUBIC)
    else:
        im = cutout
    px = cx - im.width // 2 + slide_x
    py = bottom_y - im.height + slide_y
    frame.paste(im, (px, py), im)


def paste_framed_archive(
    frame: Image.Image,
    archive_im: Image.Image,
    cx: int,
    cy: int,
    box_w: int = 860,
    box_h: int = 500,
    zoom_p: float = 0.0,
    border_col: tuple[int, int, int] = BLACK,
    border_w: int = 10,
) -> None:
    scale = 1.0 + 0.07 * zoom_p
    iw, ih = archive_im.size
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


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    y: int,
    fnt: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    max_width: int = 940,
) -> tuple[int, int]:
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


def draw_white_box_at(
    img: Image.Image,
    text: str,
    cx: int,
    cy: int,
    fnt: ImageFont.FreeTypeFont,
    bg: tuple[int, int, int] = WHITE,
    fg: tuple[int, int, int] = BLACK,
    border: tuple[int, int, int] = BLACK,
    pad_x: int = 26,
    pad_y: int = 13,
    border_w: int = 4,
) -> None:
    draw = ImageDraw.Draw(img)
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    bw, bh = tw + 2 * pad_x, th + 2 * pad_y
    x0, y0 = cx - bw // 2, cy - bh // 2
    draw.rectangle([x0, y0, x0 + bw, y0 + bh], fill=bg, outline=border, width=border_w)
    draw.text((x0 + pad_x - bbox[0], y0 + pad_y - bbox[1]), text, font=fnt, fill=fg)


def draw_white_box(
    img: Image.Image,
    text: str,
    cy: int,
    fnt: ImageFont.FreeTypeFont,
    bg: tuple[int, int, int] = WHITE,
    fg: tuple[int, int, int] = BLACK,
    border: tuple[int, int, int] = BLACK,
    pad_x: int = 26,
    pad_y: int = 13,
    border_w: int = 4,
) -> None:
    draw_white_box_at(img, text, W // 2, cy, fnt, bg=bg, fg=fg, border=border, pad_x=pad_x, pad_y=pad_y, border_w=border_w)


def draw_angled_stamp(
    img: Image.Image,
    text: str,
    cx: int,
    cy: int,
    fnt: ImageFont.FreeTypeFont,
    angle: float = -8.0,
    scale: float = 1.0,
    bg: tuple[int, int, int] = BLACK,
    fg: tuple[int, int, int] = WHITE,
    border: tuple[int, int, int] = WHITE,
) -> None:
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


def draw_destiny_endcard(
    logo: Image.Image,
    progress: float,
    cta_text: str = "DONNÉES & GRILLES · LIEN EN BIO",
    fnt_cta: ImageFont.FreeTypeFont | None = None,
) -> Image.Image:
    """Official Kalachnikov pure-black Destiny logo end-card with feathered borderless blend."""
    if fnt_cta is None:
        fnt_cta = font_sans(29)
    frame = Image.new("RGB", (W, H), PURE_BLACK)
    scale = 1.0 + 0.06 * progress
    lw = int(round(logo.width * scale))
    lh = int(round(logo.height * scale))
    logo_scaled = logo.resize((lw, lh), Image.Resampling.BICUBIC)
    feather = 90
    mx = np.ones(lw, dtype=np.float32)
    my = np.ones(lh, dtype=np.float32)
    ramp = np.linspace(0.0, 1.0, feather, dtype=np.float32)
    mx[:feather] = ramp
    mx[-feather:] = ramp[::-1]
    my[:feather] = ramp
    my[-feather:] = ramp[::-1]
    lmask = Image.fromarray((np.outer(my, mx) * 255.0).astype(np.uint8), mode="L")
    frame.paste(logo_scaled, ((W - lw) // 2, 340 - (lh - logo.height) // 2), lmask)
    d = ImageDraw.Draw(frame)
    d.rectangle([160, 1020, W - 160, 1026], fill=CRIMSON_PURE)
    draw_white_box(frame, cta_text, 1100, fnt_cta, bg=CRIMSON_PURE, fg=WHITE, border=WHITE)
    return frame


def build_kinetic_chunks(
    words_path: Path,
    replacements: dict[str, str] | None = None,
) -> list[dict]:
    """Builds 2-3 word kinetic subtitle chunks from Whisper words.json."""
    if not words_path.exists():
        return []
    raw = json.loads(words_path.read_text(encoding="utf-8"))
    rep_map = {k.lower(): v for k, v in (replacements or {}).items()}

    merged = []
    i = 0
    while i < len(raw):
        w = raw[i]["word"].strip()
        s = raw[i]["start"]
        e = raw[i]["end"]
        if w.lower() in rep_map:
            w = rep_map[w.lower()]

        if i + 1 < len(raw):
            nxt = raw[i + 1]["word"].strip()
            if nxt.startswith("'") or nxt.startswith("-") or nxt.startswith(","):
                w = w + nxt
                e = raw[i + 1]["end"]
                i += 1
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

        w = w.replace("€", " €").replace("  €", " €")
        merged.append({"word": w, "start": s, "end": e})
        i += 1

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

    result = []
    for idx, ch in enumerate(chunks):
        c_start = ch[0]["start"]
        c_end = ch[-1]["end"] + 0.14
        if idx + 1 < len(chunks):
            c_end = min(c_end, chunks[idx + 1][0]["start"])
        result.append({"start": c_start, "end": c_end, "words": ch})
    return result


def draw_kinetic_subtitles(img: Image.Image, t_sec: float, chunks: list[dict]) -> None:
    """Renders 62px Anton kinetic subtitles with pop-in scale and inverted active-word pill inside y=1220..1390."""
    active = None
    for ch in chunks:
        if ch["start"] <= t_sec <= ch["end"]:
            active = ch
            break
    if not active:
        return

    dt = max(0.0, t_sec - active["start"])
    pop_p = ease_out(min(1.0, dt / 0.11))
    chunk_scale = 1.15 - 0.15 * pop_p
    y_offset = int((1.0 - pop_p) * 16)

    base_size = int(round(62 * chunk_scale))
    fnt_norm = font_anton(base_size)
    fnt_active = font_anton(int(round(base_size * 1.12)))

    words = active["words"]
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
    y_start = (1300 + y_offset) - total_h // 2

    for line in lines:
        total_lw = sum(rt["tw"] for rt in line) + space_w * (len(line) - 1)
        x = (W - total_lw) // 2
        cy = y_start + line_h // 2
        y_start += line_h
        for rt in line:
            bbox = rt["bbox"]
            tw, th = rt["tw"], rt["th"]
            tx = x - bbox[0]
            ty = cy - th // 2 - bbox[1]
            if rt["now"]:
                pill_pad_x, pill_pad_y = 14, 8
                px0 = x - pill_pad_x
                py0 = cy - th // 2 - pill_pad_y - 4
                px1 = x + tw + pill_pad_x
                py1 = cy + th // 2 + pill_pad_y - 4
                tmp.rectangle([px0, py0, px1, py1], fill=WHITE, outline=BLACK, width=5)
                tmp.text((tx, ty - 4), rt["txt"], font=rt["fnt"], fill=BLACK)
            else:
                tmp.text((tx, ty), rt["txt"], font=rt["fnt"], fill=WHITE, stroke_width=8, stroke_fill=BLACK)
            x += tw + space_w


def render_sfx_wav(sfx_events: list[tuple[float, str]], duration: float, out_wav: Path) -> None:
    sr = 48000
    n_samples = int(duration * sr)
    audio = np.zeros((n_samples, 2), dtype=np.float32)

    t = np.arange(n_samples) / sr
    beat_phase = np.mod(t, 0.5)
    pulse_env = np.exp(-beat_phase * 14.0)
    sub_bed = 0.032 * np.sin(2 * np.pi * 55.0 * t) * (0.4 + 0.6 * pulse_env)
    audio[:, 0] += sub_bed
    audio[:, 1] += sub_bed

    rng = np.random.default_rng(123)
    for t_ev, kind in sfx_events:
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


def encode_video(
    render_frame: Callable[[float], Image.Image],
    duration: float,
    out_path: Path,
    sfx_events: list[tuple[float, str]],
    voice_path: Path | None = None,
    no_subs: bool = False,
    words_path: Path | None = None,
    replacements: dict[str, str] | None = None,
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wav_path = out_path.parent / "sfx_bed.wav"
    total_frames = int(round(duration * FPS))

    chunks = build_kinetic_chunks(words_path, replacements=replacements) if (words_path and not no_subs) else []
    print(f"Synthesizing SFX bed ({len(sfx_events)} events) | Subtitles: {len(chunks)} chunks")
    render_sfx_wav(sfx_events, duration, wav_path)

    if voice_path and voice_path.exists():
        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
            "-i", str(wav_path),
            "-i", str(voice_path),
            "-filter_complex", "[1:a]volume=0.38[sfx];[2:a]loudnorm=I=-14:TP=-1.5:LRA=7[vox];[sfx][vox]amix=inputs=2:duration=first:dropout_transition=2[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-t", str(duration),
            str(out_path),
        ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
            "-i", str(wav_path),
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-t", str(duration),
            str(out_path),
        ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    print(f"Rendering {total_frames} frames ({duration}s @ {FPS}fps)...")
    for frame_idx in range(total_frames):
        t = frame_idx / FPS
        frame = render_frame(t)
        if chunks:
            draw_kinetic_subtitles(frame, t, chunks)
        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    ret = proc.wait()
    wav_path.unlink(missing_ok=True)
    if ret != 0:
        sys.exit(f"ffmpeg failed with exit code {ret}")
    print(f"Done! Video written to {out_path}")
