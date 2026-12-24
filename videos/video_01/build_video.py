#!/usr/bin/env python3
"""
Destiny Video Engine — Video 01 Renderer (Format Kalachnikov)
Renders 1080x1920 @ 30fps, 58.0s MP4 matching VISUAL_RULES.md and montage_plan.md.

Usage:
  python3 videos/video_01/build_video.py
  python3 videos/video_01/build_video.py --voice path/to/elevenlabs_voice.mp3
  python3 videos/video_01/build_video.py --no-subs --out videos/video_01/render/video_01_clean.mp4
"""

import argparse
import math
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 30
DURATION = 58.0
TOTAL_FRAMES = int(round(DURATION * FPS))

CRIMSON = (193, 21, 28)       # #C1151C matching generated crimson plates seamlessly
CRIMSON_PURE = (200, 22, 29)  # #C8161D
BLACK = (11, 11, 13)          # #0B0B0D
WHITE = (245, 245, 245)       # #F5F5F5
DARK_GRAY = (32, 32, 36)

ROOT = Path(__file__).resolve().parents[2]
VIDEO_DIR = Path(__file__).resolve().parent
ASSETS_DIR = VIDEO_DIR / "assets"
FONT_ANTON = ROOT / "assets" / "fonts" / "Anton-Regular.ttf"
FONT_SANS = Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")

# Subtitles synchronized to the 17 cuts (placed strictly in y = 1180..1380, above 25% bottom safe zone)
SUBTITLES = [
    (0.0, 2.0, "À l’UFC 220, Francis Ngannou"),
    (2.0, 5.0, "ferme favori à 64 % face au champion Stipe Miocic."),
    (5.0, 8.0, "Son bilan : quatre finitions d’affilée au 1er round,"),
    (8.0, 11.0, "dont Overeem en 1 minute 42."),
    (11.0, 13.5, "Le marché oublie pourtant l’UFC 116 :"),
    (13.5, 16.0, "Shane Carwin, 12-0, douze victoires au 1er round."),
    (16.0, 19.0, "Face à Brock Lesnar, son cardio lâche au 2e round :"),
    (19.0, 22.0, "soumission à 2 minutes 19."),
    (22.0, 24.0, "Le biais est mécanique."),
    (24.0, 28.0, "Les parieurs surpayent le KO rapide et sous-estiment l’endurance."),
    (28.0, 32.5, "Sur 523 combats UFC en 5 rounds, seuls 20 % finissent au 1er."),
    (32.5, 36.0, "42 % vont à la décision."),
    (36.0, 40.0, "À l’UFC 220, la décision payait 6,00 (16,7 % implicite)."),
    (40.0, 45.5, "Miocic survit au 1er round, place 6 takedowns et gagne 50-44."),
    (45.5, 49.5, "100 € sur les juges rapportaient 600 €."),
    (49.5, 53.5, "Le public paie toujours pour le frisson du 1er round."),
    (53.5, 58.0, "Données et grilles d’analyse sur Destiny, lien en bio."),
]

SFX_EVENTS = [
    (0.0, "thud"),
    (2.0, "tick"),
    (2.25, "tick"),
    (2.5, "tick"),
    (5.0, "whoosh"),
    (8.0, "click"),
    (11.0, "ping"),
    (13.5, "click"),
    (14.2, "slash"),
    (16.0, "click"),
    (17.2, "stamp"),
    (19.0, "thud"),
    (22.0, "sub"),
    (24.5, "tick"),
    (25.8, "tick"),
    (27.0, "tick"),
    (28.0, "whoosh"),
    (32.5, "click"),
    (36.0, "thud"),
    (40.0, "click"),
    (41.5, "tick"),
    (43.0, "tick"),
    (44.5, "tick"),
    (45.5, "tick"),
    (47.3, "stamp"),
    (49.5, "whoosh"),
    (53.5, "stamp"),
]


def ease_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def font_anton(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_ANTON), size)


def font_sans(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_SANS), size)


def load_asset(name: str) -> Image.Image:
    im = Image.open(ASSETS_DIR / name).convert("RGB")
    return im.resize((W, H), Image.Resampling.LANCZOS)


def zoom_and_slide(im: Image.Image, progress: float, zoom_end: float = 1.06, slide_x: int = 0, slide_y: int = 0) -> Image.Image:
    scale = 1.0 + (zoom_end - 1.0) * progress
    nw, nh = int(round(W * scale)), int(round(H * scale))
    scaled = im.resize((nw, nh), Image.Resampling.BICUBIC)
    left = (nw - W) // 2 - slide_x
    top = (nh - H) // 2 - slide_y
    left = max(0, min(nw - W, left))
    top = max(0, min(nh - H, top))
    return scaled.crop((left, top, left + W, top + H))


def place_cutout_plate(asset_img: Image.Image, bg_plate: Image.Image, progress: float, base_scale: float = 0.80, zoom_end: float = 1.06, shift_y: int = -150, slide_x: int = 0, slide_y: int = 0) -> Image.Image:
    """Scales and centers the 9:16 subject plate with feathered edges so zero composite seams appear."""
    frame = bg_plate.copy()
    scale = base_scale * (1.0 + (zoom_end - 1.0) * progress)
    nw, nh = int(round(W * scale)), int(round(H * scale))
    scaled = asset_img.resize((nw, nh), Image.Resampling.BICUBIC)
    # Smooth 48px edge feather mask so edges dissolve seamlessly into the grainy canvas
    feather = 48
    mx = np.ones(nw, dtype=np.float32)
    my = np.ones(nh, dtype=np.float32)
    ramp = np.linspace(0.0, 1.0, feather, dtype=np.float32)
    mx[:feather] = ramp
    mx[-feather:] = ramp[::-1]
    my[:feather] = ramp
    my[-feather:] = ramp[::-1]
    alpha = (np.outer(my, mx) * 255.0).astype(np.uint8)
    mask = Image.fromarray(alpha, mode="L")
    px = (W - nw) // 2 + slide_x
    py = (H - nh) // 2 + shift_y + slide_y
    frame.paste(scaled, (px, py), mask)
    return frame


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


def draw_subtitles(img: Image.Image, t_sec: float):
    active = None
    for s, e, txt in SUBTITLES:
        if s <= t_sec < e:
            active = txt
            break
    if not active:
        return
    fnt = font_sans(32)
    draw = ImageDraw.Draw(img)
    words = active.split()
    lines = []
    cur = ""
    for w in words:
        test = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), test, font=fnt)
        if bbox[2] - bbox[0] > 860 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = test
    if cur:
        lines.append(cur)

    line_h = 44
    total_h = len(lines) * line_h
    y_start = 1335 - total_h // 2
    for idx, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=fnt)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x = (W - tw) // 2
        y = y_start + idx * line_h
        draw.rectangle([x - 16, y - 6, x + tw + 16, y + th + 12], fill=BLACK)
        draw.text((x - bbox[0], y - bbox[1]), line, font=fnt, fill=WHITE)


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


def composite_silhouette_over_bg_text(asset_img: Image.Image, bg_plate: Image.Image, bg_text: str, text_y: int, text_size: int, zoom_p: float, base_scale: float = 0.78, shift_y: int = -110, slide_x: int = 0, slide_y: int = 0) -> Image.Image:
    frame = place_cutout_plate(asset_img, bg_plate, zoom_p, base_scale=base_scale, zoom_end=1.06, shift_y=shift_y, slide_x=slide_x, slide_y=slide_y)
    draw = ImageDraw.Draw(frame)
    draw_centered_text(draw, bg_text, text_y, font_anton(text_size), BLACK)
    return frame


def render_audio_wav(out_wav: Path):
    sr = 48000
    n_samples = int(DURATION * sr)
    audio = np.zeros((n_samples, 2), dtype=np.float32)

    t = np.arange(n_samples) / sr
    beat_phase = np.mod(t, 0.5)
    pulse_env = np.exp(-beat_phase * 14.0)
    sub_bed = 0.035 * np.sin(2 * np.pi * 55.0 * t) * (0.4 + 0.6 * pulse_env)
    audio[:, 0] += sub_bed
    audio[:, 1] += sub_bed

    rng = np.random.default_rng(123)
    for t_ev, kind in SFX_EVENTS:
        idx = int(t_ev * sr)
        if kind == "thud":
            dur = int(0.28 * sr)
            tt = np.arange(dur) / sr
            sig = 0.38 * np.sin(2 * np.pi * (85.0 * np.exp(-tt * 8.0) + 38.0) * tt) * np.exp(-tt * 12.0)
        elif kind == "sub":
            dur = int(0.45 * sr)
            tt = np.arange(dur) / sr
            sig = 0.42 * np.sin(2 * np.pi * 46.0 * tt) * np.exp(-tt * 5.0)
        elif kind == "stamp":
            dur = int(0.18 * sr)
            tt = np.arange(dur) / sr
            noise = rng.normal(0, 1, dur) * np.exp(-tt * 35.0)
            body = np.sin(2 * np.pi * 110.0 * tt) * np.exp(-tt * 22.0)
            sig = 0.34 * (0.55 * body + 0.45 * noise)
        elif kind == "whoosh":
            dur = int(0.22 * sr)
            tt = np.arange(dur) / sr
            env = np.sin(np.pi * tt / 0.22) ** 1.5
            noise = rng.normal(0, 1, dur)
            kernel = np.ones(18) / 18.0
            sig = 0.24 * np.convolve(noise, kernel, mode="same") * env
        elif kind == "slash":
            dur = int(0.14 * sr)
            tt = np.arange(dur) / sr
            sig = 0.26 * rng.normal(0, 1, dur) * np.exp(-tt * 32.0)
        elif kind == "ping":
            dur = int(0.30 * sr)
            tt = np.arange(dur) / sr
            sig = 0.20 * np.sin(2 * np.pi * 880.0 * tt) * np.exp(-tt * 12.0)
        elif kind == "click":
            dur = int(0.05 * sr)
            tt = np.arange(dur) / sr
            sig = 0.28 * np.sin(2 * np.pi * 1400.0 * tt) * np.exp(-tt * 80.0)
        else:
            dur = int(0.03 * sr)
            tt = np.arange(dur) / sr
            sig = 0.18 * np.sin(2 * np.pi * 1900.0 * tt) * np.exp(-tt * 110.0)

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
    parser = argparse.ArgumentParser()
    parser.add_argument("--voice", type=str, default=None, help="Optional ElevenLabs voiceover MP3/WAV path")
    parser.add_argument("--no-subs", action="store_true", help="Disable burned-in subtitles")
    parser.add_argument("--out", type=str, default=str(VIDEO_DIR / "render" / "video_01.mp4"))
    args = parser.parse_args()

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wav_path = out_path.parent / "sfx_bed.wav"

    print("Loading assets and fonts...")
    assets = {
        "a1": load_asset("a1_striker.jpg"),
        "a2": load_asset("a2_glove.jpg"),
        "a3": load_asset("a3_champion.jpg"),
        "b1": load_asset("b1_uppercut.jpg"),
        "b2": load_asset("b2_exhausted.jpg"),
        "c1": load_asset("c1_las_vegas.jpg"),
        "c2": load_asset("c2_octagon.jpg"),
        "c3": load_asset("c3_boston.jpg"),
    }
    grain = make_grain()
    plate_crimson = make_crimson_plate(grain)
    plate_d1 = make_crimson_plate(grain, divider_y=[350, 1080])
    plate_d2 = make_crimson_plate(grain, two_col=True)
    plate_d3 = make_crimson_plate(grain, seal_frame=True)
    plate_black = Image.fromarray(np.clip(np.full((H, W, 3), BLACK, dtype=np.int16) + grain, 0, 255).astype(np.uint8), "RGB")

    print("Synthesizing editorial SFX bed...")
    render_audio_wav(wav_path)

    if args.voice:
        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS), "-i", "-",
            "-i", str(wav_path),
            "-i", args.voice,
            "-filter_complex", "[1:a]volume=0.45[sfx];[2:a]loudnorm=I=-14:TP=-1.5:LRA=7[vox];[sfx][vox]amix=inputs=2:duration=first:dropout_transition=2[aout]",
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

    f_anton_xl = font_anton(160)
    f_anton_lg = font_anton(124)
    f_sans_tag = font_sans(29)
    f_sans_sm = font_sans(25)
    f_stamp = font_anton(52)

    print(f"Rendering {TOTAL_FRAMES} frames ({DURATION}s @ {FPS}fps)...")
    for frame_idx in range(TOTAL_FRAMES):
        t = frame_idx / FPS

        # Cut 01: 0.0 - 2.0
        if t < 2.0:
            p = (t - 0.0) / 2.0
            sx = int((1.0 - ease_out(min(1.0, p * 3.0))) * 120)
            frame = composite_silhouette_over_bg_text(assets["a1"], plate_crimson, "UFC 220", 295, 160, p, base_scale=0.66, shift_y=-110, slide_x=sx)

        # Cut 02: 2.0 - 5.0
        elif t < 5.0:
            p = (t - 2.0) / 3.0
            val = int(round(64 * ease_out(min(1.0, (t - 2.0) / 0.8))))
            frame = composite_silhouette_over_bg_text(assets["a1"], plate_crimson, f"{val} %", 295, 165, p, base_scale=0.66, shift_y=-110)
            draw_white_box(frame, "NGANNOU FAVORI  vs  MIOCIC (CHAMPION)", 1185, f_sans_tag)

        # Cut 03: 5.0 - 8.0
        elif t < 8.0:
            p = (t - 5.0) / 3.0
            sy = int((1.0 - ease_out(min(1.0, p * 3.2))) * 80)
            frame = composite_silhouette_over_bg_text(assets["a2"], plate_crimson, "4x R1", 295, 165, p, base_scale=0.74, shift_y=-45, slide_y=sy)
            draw_white_box(frame, "MIHAJLOVIĆ · HAMILTON · ARLOVSKI", 1165, f_sans_sm)

        # Cut 04: 8.0 - 11.0
        elif t < 11.0:
            p = (t - 8.0) / 3.0
            frame = place_cutout_plate(assets["b1"], plate_crimson, p, base_scale=0.76, zoom_end=1.05, shift_y=-65)
            draw_white_box(frame, "ARCHIVE · UFC 218", 355, f_sans_sm, bg=BLACK, fg=WHITE, border=WHITE)
            draw_white_box(frame, "OVEREEM KO · 1:42", 1150, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 05: 11.0 - 13.5
        elif t < 13.5:
            p = (t - 11.0) / 2.5
            frame = place_cutout_plate(assets["c1"], plate_black, p, base_scale=0.78, zoom_end=1.06, shift_y=-40)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "2010", 295, f_anton_xl, WHITE)
            draw_white_box(frame, "LAS VEGAS · UFC 116", 1175, f_sans_tag, bg=BLACK, fg=WHITE, border=CRIMSON_PURE)

        # Cut 06: 13.5 - 16.0
        elif t < 16.0:
            p = (t - 13.5) / 2.5
            frame = zoom_and_slide(plate_d1, p, 1.04)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "UFC 116 · PROFIL", 410, f_sans_tag, BLACK)
            draw_centered_text(d, "INVAINCU", 545, f_anton_xl, BLACK)
            strike_p = ease_out(min(1.0, max(0.0, (t - 14.1) / 0.35)))
            if strike_p > 0:
                x_end = 190 + int(700 * strike_p)
                d.rectangle([190, 622, x_end, 644], fill=CRIMSON_PURE, outline=BLACK, width=3)
            draw_white_box(frame, "SHANE CARWIN · 12-0 (12x R1)", 835, f_sans_tag)

        # Cut 07: 16.0 - 19.0
        elif t < 19.0:
            p = (t - 16.0) / 3.0
            frame = zoom_and_slide(plate_d1, p, 1.05)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "ROUND 2", 455, f_anton_xl, BLACK)
            if t >= 17.2:
                sp = ease_out(min(1.0, (t - 17.2) / 0.2))
                sc = 1.22 - 0.22 * sp
                draw_angled_stamp(frame, "CARDIO VIDE", W // 2, 745, f_stamp, angle=-8.0, scale=sc, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 08: 19.0 - 22.0
        elif t < 22.0:
            p = (t - 19.0) / 3.0
            frame = place_cutout_plate(assets["b2"], plate_crimson, p, base_scale=0.76, zoom_end=1.05, shift_y=-65)
            draw_white_box(frame, "ARCHIVE · UFC 116", 355, f_sans_sm, bg=BLACK, fg=WHITE, border=WHITE)
            draw_white_box(frame, "BROCK LESNAR · SOUMISSION 2:19", 1150, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 09: 22.0 - 24.0
        elif t < 24.0:
            p = (t - 22.0) / 2.0
            frame = zoom_and_slide(plate_black, p, 1.06)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "LE BIAIS ?", 610, f_anton_xl, WHITE)

        # Cut 10: 24.0 - 28.0
        elif t < 28.0:
            p = (t - 24.0) / 4.0
            frame = place_cutout_plate(assets["c2"], plate_black, p, base_scale=0.76, zoom_end=1.06, shift_y=-45)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "MÉCANIQUE DU MARCHÉ", 310, f_sans_tag, WHITE)
            if t >= 24.4:
                d.line([(360, 560), (240, 455)], fill=WHITE, width=3)
                draw_white_box_at(frame, "HYPE KO R1", 230, 430, f_sans_sm)
            if t >= 25.5:
                d.line([(720, 560), (830, 455)], fill=WHITE, width=3)
                draw_white_box_at(frame, "CARDIO R2+", 845, 430, f_sans_sm)
            if t >= 26.6:
                d.line([(540, 880), (540, 965)], fill=WHITE, width=3)
                draw_white_box_at(frame, "LUTTE & CONTRÔLE", W // 2, 995, f_sans_sm)
            draw_white_box(frame, "HIGHLIGHT ≠ COTE", 1155, f_sans_tag, bg=CRIMSON_PURE, fg=WHITE, border=WHITE)

        # Cut 11: 28.0 - 32.5
        elif t < 32.5:
            p = (t - 28.0) / 4.5
            sx = int((1.0 - ease_out(min(1.0, p * 3.5))) * -90)
            frame = zoom_and_slide(plate_d2, p, 1.05, slide_x=sx)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "523 COMBATS (5 ROUNDS)", 400, f_sans_tag, BLACK)
            val = int(round(20 * ease_out(min(1.0, (t - 28.2) / 0.8))))
            draw_centered_text(d, f"{val} %", 535, f_anton_xl, BLACK)
            draw_white_box(frame, "FINITIONS AU 1ER ROUND", 830, f_sans_tag)

        # Cut 12: 32.5 - 36.0
        elif t < 36.0:
            p = (t - 32.5) / 3.5
            sx = int((1.0 - ease_out(min(1.0, p * 3.5))) * 90)
            frame = zoom_and_slide(plate_d2, p, 1.05, slide_x=sx)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "523 COMBATS (5 ROUNDS)", 400, f_sans_tag, BLACK)
            val = int(round(42 * ease_out(min(1.0, (t - 32.6) / 0.8))))
            draw_centered_text(d, f"{val} %", 535, f_anton_xl, BLACK)
            draw_white_box(frame, "VICTOIRES AUX JUGES (DÉCISION)", 830, f_sans_tag)

        # Cut 13: 36.0 - 40.0
        elif t < 40.0:
            p = (t - 36.0) / 4.0
            frame = place_cutout_plate(assets["c3"], plate_black, p, base_scale=0.78, zoom_end=1.06, shift_y=-40)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "DÉCISION @ 6,00", 295, f_anton_lg, WHITE)
            draw_white_box(frame, "16,7 % IMPLICITE · BOSTON UFC 220", 1170, f_sans_tag, bg=CRIMSON_PURE, fg=WHITE, border=WHITE)

        # Cut 14: 40.0 - 45.5
        elif t < 45.5:
            p = (t - 40.0) / 5.5
            frame = zoom_and_slide(plate_d1, p, 1.05)
            draw_white_box(frame, "UFC 220 · 20 JANVIER 2018", 415, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)
            if t >= 40.4:
                draw_white_box(frame, "6 TAKEDOWNS RÉUSSIS", 565, f_sans_tag)
            if t >= 42.0:
                draw_white_box(frame, "200 FRAPPES CONTRE 33", 715, f_sans_tag)
            if t >= 43.5:
                draw_white_box(frame, "DÉCISION UNANIME : 50 - 44", 865, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 15: 45.5 - 49.5
        elif t < 49.5:
            p = (t - 45.5) / 4.0
            val = 100 + int(round(500 * ease_out(min(1.0, (t - 45.5) / 1.1))))
            frame = composite_silhouette_over_bg_text(assets["a3"], plate_crimson, f"{val} €", 295, 160, p, base_scale=0.60, shift_y=-25)
            if t >= 47.3:
                sp = ease_out(min(1.0, (t - 47.3) / 0.2))
                sc = 1.25 - 0.25 * sp
                draw_angled_stamp(frame, "+500 € NET", W // 2, 1170, f_stamp, angle=-8.0, scale=sc, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 16: 49.5 - 53.5
        elif t < 53.5:
            p = (t - 49.5) / 4.0
            frame = zoom_and_slide(plate_d3, p, 1.05)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "SURCOTÉ", 495, f_anton_xl, BLACK)
            if t >= 50.8:
                sp = ease_out(min(1.0, (t - 50.8) / 0.2))
                draw_angled_stamp(frame, "FINISSEUR R1", W // 2, 815, f_stamp, angle=-7.0, scale=1.18 - 0.18 * sp, bg=BLACK, fg=WHITE, border=WHITE)

        # Cut 17: 53.5 - 58.0
        else:
            p = (t - 53.5) / 4.5
            frame = zoom_and_slide(plate_d3, p, 1.05)
            d = ImageDraw.Draw(frame)
            d.ellipse([W // 2 - 46, 400, W // 2 + 46, 492], outline=BLACK, width=6)
            d.ellipse([W // 2 - 14, 432, W // 2 + 14, 460], fill=BLACK)
            draw_centered_text(d, "DESTINY", 535, f_anton_xl, BLACK)
            draw_white_box(frame, "DONNÉES & GRILLES · LIEN EN BIO", 825, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)

        if not args.no_subs:
            draw_subtitles(frame, t)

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
