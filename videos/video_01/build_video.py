#!/usr/bin/env python3
"""
Destiny Video Engine — Video 01 Timeline (Format Kalachnikov)
Uses shared engine.kalachnikov components & assets synced to voix_video_01.mp3.
"""

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.kalachnikov import (  # noqa: E402
    BLACK,
    CRIMSON_PURE,
    W,
    WHITE,
    draw_angled_stamp,
    draw_centered_text,
    draw_destiny_endcard,
    draw_white_box,
    draw_white_box_at,
    ease_out,
    encode_video,
    font_anton,
    font_sans,
    load_destiny_logo,
    load_rgb_asset,
    load_rgba_cutout,
    make_black_plate,
    make_crimson_plate,
    make_grain,
    paste_framed_archive,
    paste_rgba_cutout,
    place_cutout_plate,
    zoom_and_slide,
)

VIDEO_DIR = Path(__file__).resolve().parent
ASSETS_DIR = VIDEO_DIR / "assets"
RAW_ASSETS_DIR = VIDEO_DIR / "raw_assets"
AUDIO_DIR = VIDEO_DIR / "audio"

DURATION = 59.0

WHISPER_REPLACEMENTS = {
    "enghanou": "Ngannou",
    "miochic.": "Miocic.",
    "miochic": "Miocic",
    "favoris": "favori",
    "chaos": "KO",
    "implicit.": "implicite.",
    "rapportait": "rapportaient",
    "donnez": "Données",
}

SFX_EVENTS = [
    (0.0, "thud"), (2.26, "tick"), (2.55, "tick"), (2.85, "tick"),
    (3.85, "whoosh"), (6.50, "whoosh"), (10.05, "click"), (12.50, "ping"),
    (15.40, "click"), (16.65, "slash"), (19.00, "click"), (20.50, "stamp"),
    (22.25, "thud"), (24.30, "sub"), (27.50, "tick"), (28.90, "tick"),
    (29.70, "tick"), (30.30, "whoosh"), (35.45, "click"), (37.80, "thud"),
    (44.00, "click"), (46.30, "tick"), (47.80, "tick"), (49.25, "tick"),
    (51.14, "stamp"), (52.15, "whoosh"), (53.40, "stamp"), (55.20, "sub"),
]


def main() -> None:
    default_voice = AUDIO_DIR / "voix_video_01.mp3"
    parser = argparse.ArgumentParser()
    parser.add_argument("--voice", type=str, default=str(default_voice) if default_voice.exists() else None)
    parser.add_argument("--no-subs", action="store_true")
    parser.add_argument("--out", type=str, default=str(VIDEO_DIR / "render" / "video_01.mp4"))
    args = parser.parse_args()

    cut_ngannou = load_rgba_cutout(ASSETS_DIR / "cutout_01_ngannou.png", target_h=680)
    cut_carwin = load_rgba_cutout(ASSETS_DIR / "cutout_04_carwin.png", target_h=640)
    cut_miocic_win = load_rgba_cutout(ASSETS_DIR / "cutout_06_miocic_win.png", target_h=660)

    arch_ngannou_miocic = Image.open(ASSETS_DIR / "archive_02_ngannou_miocic.png").convert("RGB")
    arch_overeem = Image.open(ASSETS_DIR / "archive_03_overeem.png").convert("RGB")
    arch_carwin_lesnar = Image.open(ASSETS_DIR / "archive_05_carwin_lesnar.png").convert("RGB")
    arch_miocic_win = Image.open(ASSETS_DIR / "archive_06_miocic_win.png").convert("RGB")

    destiny_logo = load_destiny_logo(660, fallback_path=RAW_ASSETS_DIR / "destiny_logo.png")
    a2_glove = load_rgb_asset(ASSETS_DIR / "a2_glove.jpg")
    c1_vegas = load_rgb_asset(ASSETS_DIR / "c1_las_vegas.jpg")
    c2_octagon = load_rgb_asset(ASSETS_DIR / "c2_octagon.jpg")
    c3_boston = load_rgb_asset(ASSETS_DIR / "c3_boston.jpg")

    grain = make_grain()
    plate_crimson = make_crimson_plate(grain)
    plate_d1 = make_crimson_plate(grain, divider_y=[335, 1105])
    plate_d2 = make_crimson_plate(grain, two_col=True)
    plate_d3 = make_crimson_plate(grain, seal_frame=True)
    plate_black = make_black_plate(grain)

    f_anton_xl = font_anton(165)
    f_anton_180 = font_anton(180)
    f_anton_lg = font_anton(124)
    f_sans_tag = font_sans(29)
    f_sans_sm = font_sans(25)
    f_stamp = font_anton(52)

    def render_frame(t: float) -> Image.Image:
        if t < 2.26:
            p = t / 2.26
            frame = plate_crimson.copy()
            draw_centered_text(ImageDraw.Draw(frame), "UFC 220", 315, f_anton_xl, BLACK)
            sx = int((1.0 - ease_out(min(1.0, p * 2.8))) * 150)
            paste_rgba_cutout(frame, cut_ngannou, W // 2, 1140, zoom_scale=1.0 + 0.06 * p, slide_x=sx)
            return frame

        if t < 3.90:
            p = (t - 2.26) / 1.64
            frame = plate_crimson.copy()
            val = int(round(64 * ease_out(min(1.0, (t - 2.26) / 0.85))))
            draw_centered_text(ImageDraw.Draw(frame), f"{val} %", 310, f_anton_180, BLACK)
            paste_rgba_cutout(frame, cut_ngannou, W // 2, 1140, zoom_scale=1.03 + 0.05 * p)
            draw_white_box(frame, "FRANCIS NGANNOU · FAVORI", 1125, f_sans_tag)
            return frame

        if t < 6.45:
            p = (t - 3.90) / 2.55
            frame = zoom_and_slide(plate_d1, p, 1.04)
            draw_centered_text(ImageDraw.Draw(frame), "UFC 220 · BOSTON", 375, f_sans_tag, BLACK)
            paste_framed_archive(frame, arch_ngannou_miocic, W // 2, 710, box_w=860, box_h=500, zoom_p=p)
            draw_white_box(frame, "NGANNOU vs MIOCIC (CHAMPION)", 1015, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)
            return frame

        if t < 10.05:
            p = (t - 6.45) / 3.60
            sy = int((1.0 - ease_out(min(1.0, p * 3.0))) * 80)
            frame = place_cutout_plate(a2_glove, plate_crimson, p, base_scale=0.65, zoom_end=1.06, shift_y=-95, slide_y=sy)
            draw_centered_text(ImageDraw.Draw(frame), "4x R1", 295, f_anton_xl, BLACK)
            draw_white_box(frame, "MIHAJLOVIĆ · HAMILTON · ARLOVSKI", 1135, f_sans_sm)
            return frame

        if t < 12.50:
            p = (t - 10.05) / 2.45
            frame = zoom_and_slide(plate_d1, p, 1.05)
            draw_centered_text(ImageDraw.Draw(frame), "ARCHIVE · UFC 218", 375, f_sans_tag, BLACK)
            paste_framed_archive(frame, arch_overeem, W // 2, 710, box_w=860, box_h=500, zoom_p=p)
            draw_white_box(frame, "OVEREEM KO · 1:42", 1015, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)
            return frame

        if t < 15.40:
            p = (t - 12.50) / 2.90
            frame = place_cutout_plate(c1_vegas, plate_black, p, base_scale=0.76, zoom_end=1.06, shift_y=-45)
            draw_centered_text(ImageDraw.Draw(frame), "2010", 295, f_anton_xl, WHITE)
            draw_white_box(frame, "LAS VEGAS · UFC 116", 1115, f_sans_tag, bg=BLACK, fg=WHITE, border=CRIMSON_PURE)
            return frame

        if t < 19.00:
            p = (t - 15.40) / 3.60
            frame = plate_crimson.copy()
            draw_centered_text(ImageDraw.Draw(frame), "12 - 0", 300, f_anton_xl, BLACK)
            sy = int((1.0 - ease_out(min(1.0, p * 3.0))) * 80)
            paste_rgba_cutout(frame, cut_carwin, W // 2, 1115, zoom_scale=1.0 + 0.05 * p, slide_y=sy)
            if t >= 16.50:
                sp = ease_out(min(1.0, (t - 16.50) / 0.2))
                draw_angled_stamp(frame, "12x ROUND 1", W // 2, 1085, f_stamp, angle=-6.0, scale=1.18 - 0.18 * sp)
            return frame

        if t < 22.25:
            p = (t - 19.00) / 3.25
            frame = zoom_and_slide(plate_d1, p, 1.05)
            draw_centered_text(ImageDraw.Draw(frame), "ROUND 2", 455, f_anton_xl, BLACK)
            if t >= 20.45:
                sp = ease_out(min(1.0, (t - 20.45) / 0.2))
                draw_angled_stamp(frame, "CARDIO VIDE", W // 2, 745, f_stamp, angle=-8.0, scale=1.22 - 0.22 * sp)
            return frame

        if t < 24.30:
            p = (t - 22.25) / 2.05
            frame = zoom_and_slide(plate_d1, p, 1.05)
            draw_centered_text(ImageDraw.Draw(frame), "ARCHIVE · UFC 116", 375, f_sans_tag, BLACK)
            paste_framed_archive(frame, arch_carwin_lesnar, W // 2, 710, box_w=860, box_h=500, zoom_p=p)
            draw_white_box(frame, "BROCK LESNAR · SOUMISSION 2:19", 1015, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)
            return frame

        if t < 26.05:
            p = (t - 24.30) / 1.75
            frame = zoom_and_slide(plate_black, p, 1.06)
            draw_centered_text(ImageDraw.Draw(frame), "LE BIAIS ?", 595, f_anton_xl, WHITE)
            return frame

        if t < 30.30:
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
            return frame

        if t < 35.45:
            p = (t - 30.30) / 5.15
            sx = int((1.0 - ease_out(min(1.0, p * 3.5))) * -90)
            frame = zoom_and_slide(plate_d2, p, 1.05, slide_x=sx)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "523 COMBATS (5 ROUNDS)", 400, f_sans_tag, BLACK)
            val = int(round(20 * ease_out(min(1.0, (t - 32.80) / 0.9))))
            draw_centered_text(d, f"{val} %", 535, f_anton_xl, BLACK)
            draw_white_box(frame, "FINITIONS AU 1ER ROUND", 830, f_sans_tag)
            return frame

        if t < 37.80:
            p = (t - 35.45) / 2.35
            sx = int((1.0 - ease_out(min(1.0, p * 3.5))) * 90)
            frame = zoom_and_slide(plate_d2, p, 1.05, slide_x=sx)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "523 COMBATS (5 ROUNDS)", 400, f_sans_tag, BLACK)
            val = int(round(42 * ease_out(min(1.0, (t - 35.45) / 0.65))))
            draw_centered_text(d, f"{val} %", 535, f_anton_xl, BLACK)
            draw_white_box(frame, "VICTOIRES AUX JUGES (DÉCISION)", 830, f_sans_tag)
            return frame

        if t < 44.00:
            p = (t - 37.80) / 6.20
            frame = place_cutout_plate(c3_boston, plate_black, p, base_scale=0.76, zoom_end=1.06, shift_y=-45)
            draw_centered_text(ImageDraw.Draw(frame), "DÉCISION @ 6,00", 295, f_anton_lg, WHITE)
            draw_white_box(frame, "16,7 % IMPLICITE · BOSTON UFC 220", 1115, f_sans_tag, bg=CRIMSON_PURE, fg=WHITE, border=WHITE)
            return frame

        if t < 49.25:
            p = (t - 44.00) / 5.25
            frame = zoom_and_slide(plate_d1, p, 1.05)
            paste_framed_archive(frame, arch_miocic_win, W // 2, 620, box_w=820, box_h=450, zoom_p=p)
            if t >= 46.20:
                draw_white_box(frame, "6 TAKEDOWNS RÉUSSIS", 930, f_sans_tag)
            if t >= 47.60:
                draw_white_box(frame, "DÉCISION UNANIME : 50 - 44", 1030, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)
            return frame

        if t < 52.15:
            p = (t - 49.25) / 2.90
            frame = plate_crimson.copy()
            val = 100 + int(round(500 * ease_out(min(1.0, (t - 49.40) / 1.4))))
            draw_centered_text(ImageDraw.Draw(frame), f"{val} €", 295, f_anton_xl, BLACK)
            paste_rgba_cutout(frame, cut_miocic_win, W // 2, 1115, zoom_scale=1.0 + 0.06 * p)
            if t >= 51.10:
                sp = ease_out(min(1.0, (t - 51.10) / 0.2))
                draw_angled_stamp(frame, "+500 € NET", W // 2, 1125, f_stamp, angle=-8.0, scale=1.24 - 0.24 * sp)
            return frame

        if t < 55.20:
            p = (t - 52.15) / 3.05
            frame = zoom_and_slide(plate_d3, p, 1.05)
            draw_centered_text(ImageDraw.Draw(frame), "SURCOTÉ", 475, f_anton_xl, BLACK)
            if t >= 53.30:
                sp = ease_out(min(1.0, (t - 53.30) / 0.2))
                draw_angled_stamp(frame, "FINISSEUR R1", W // 2, 800, f_stamp, angle=-7.0, scale=1.18 - 0.18 * sp)
            return frame

        p = (t - 55.20) / 3.80
        return draw_destiny_endcard(destiny_logo, p, fnt_cta=f_sans_tag)

    encode_video(
        render_frame=render_frame,
        duration=DURATION,
        out_path=Path(args.out),
        sfx_events=SFX_EVENTS,
        voice_path=Path(args.voice) if args.voice else None,
        no_subs=args.no_subs,
        words_path=AUDIO_DIR / "words.json",
        replacements=WHISPER_REPLACEMENTS,
    )


if __name__ == "__main__":
    main()
