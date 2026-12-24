#!/usr/bin/env python3
"""
Destiny Video Engine — Video 02 Timeline (Format Kalachnikov)
Uses shared engine.kalachnikov components & assets synced to voix_video_02.mp3.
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

DURATION = 66.5

WHISPER_REPLACEMENTS = {
    "xg.": "xG.",
    "xg": "xG",
    "lutton.": "Luton.",
    "tiers": "tirs",
    "foulham,": "Fulham,",
    "foulham": "Fulham",
    "favoris": "favori",
    "64%.": "64 %.",
    "implicit.": "implicite.",
    "ultraford.": "Old Trafford.",
    "euros": "€",
    "euros.": "€.",
    "rapportait": "rapportaient",
    "code": "cote",
    "donnez": "Données",
}

SFX_EVENTS = [
    (0.00, "thud"),
    (3.75, "thud"),
    (5.40, "tick"), (5.72, "tick"), (6.05, "tick"),
    (7.45, "whoosh"),
    (11.85, "ping"),
    (15.04, "click"), (15.70, "stamp"),
    (17.05, "click"),
    (19.94, "whoosh"), (20.45, "stamp"),
    (21.50, "sub"),
    (23.75, "tick"), (24.75, "tick"), (25.65, "tick"),
    (26.68, "whoosh"),
    (30.85, "click"), (32.70, "tick"), (33.10, "tick"), (33.50, "tick"),
    (34.60, "whoosh"),
    (38.70, "click"), (39.35, "stamp"),
    (40.30, "whoosh"), (43.80, "tick"), (44.20, "tick"),
    (45.14, "thud"),
    (49.90, "click"), (51.20, "click"), (53.60, "click"),
    (55.20, "whoosh"), (56.20, "tick"), (57.00, "tick"), (57.65, "stamp"),
    (59.05, "whoosh"), (60.05, "stamp"),
    (62.35, "sub"),
]


def main() -> None:
    default_voice = AUDIO_DIR / "voix_video_02.mp3"
    parser = argparse.ArgumentParser()
    parser.add_argument("--voice", type=str, default=str(default_voice) if default_voice.exists() else None)
    parser.add_argument("--no-subs", action="store_true")
    parser.add_argument("--out", type=str, default=str(VIDEO_DIR / "render" / "video_02.mp4"))
    args = parser.parse_args()

    cut_garnacho = load_rgba_cutout(ASSETS_DIR / "cutout_01_garnacho_celebration.png", target_h=650)
    cut_ten_hag = load_rgba_cutout(ASSETS_DIR / "cutout_04_ten_hag_portrait.png", target_h=620)
    cut_iwobi = load_rgba_cutout(ASSETS_DIR / "cutout_06_iwobi_win.png", target_h=660)

    arch_westham = Image.open(ASSETS_DIR / "archive_02_manutd_westham_action.png").convert("RGB")
    arch_onana = Image.open(ASSETS_DIR / "archive_03_onana_ten_hag_pressure.png").convert("RGB")
    arch_fulham = Image.open(ASSETS_DIR / "archive_05_fulham_iwobi_goal.png").convert("RGB")

    v1_uk_map = load_rgb_asset(ASSETS_DIR / "v1_uk_map_trafford.jpg")
    v2_shotmap = load_rgb_asset(ASSETS_DIR / "v2_xg_shotmap.jpg")
    v3_trafford = load_rgb_asset(ASSETS_DIR / "v3_old_trafford_map.jpg")

    destiny_logo = load_destiny_logo(660, fallback_path=RAW_ASSETS_DIR / "destiny_logo.png")

    grain = make_grain(seed=83)
    plate_crimson = make_crimson_plate(grain)
    plate_d1 = make_crimson_plate(grain, divider_y=[335, 1105])
    plate_d2 = make_crimson_plate(grain, two_col=True)
    plate_d3 = make_crimson_plate(grain, seal_frame=True)
    plate_black = make_black_plate(grain)

    f_anton_180 = font_anton(180)
    f_anton_xl = font_anton(165)
    f_anton_lg = font_anton(128)
    f_anton_md = font_anton(88)
    f_sans_tag = font_sans(29)
    f_sans_sm = font_sans(25)
    f_stamp = font_anton(52)

    def render_frame(t: float) -> Image.Image:
        # Cut 01 (0.00 -> 3.75): "Le 4 février 2024, Manchester United bat West Ham"
        if t < 3.75:
            p = t / 3.75
            frame = plate_crimson.copy()
            draw_centered_text(ImageDraw.Draw(frame), "4 FÉV 2024", 315, f_anton_xl, BLACK)
            sx = int((1.0 - ease_out(min(1.0, p * 2.8))) * 150)
            paste_rgba_cutout(frame, cut_garnacho, W // 2, 1140, zoom_scale=1.0 + 0.06 * p, slide_x=sx)
            draw_white_box(frame, "MANCHESTER UNITED vs WEST HAM", 1125, f_sans_tag)
            return frame

        # Cut 02 (3.75 -> 7.45): "3 à 0, avec seulement 0,8 xG."
        if t < 7.45:
            p = (t - 3.75) / 3.70
            frame = plate_crimson.copy()
            if t < 5.35:
                draw_centered_text(ImageDraw.Draw(frame), "3 - 0", 310, f_anton_180, BLACK)
            else:
                val = 0.8 * ease_out(min(1.0, (t - 5.35) / 0.90))
                draw_centered_text(ImageDraw.Draw(frame), f"{val:.1f} xG".replace(".", ","), 310, f_anton_180, BLACK)
            paste_rgba_cutout(frame, cut_garnacho, W // 2, 1140, zoom_scale=1.03 + 0.05 * p)
            if t >= 5.35:
                draw_white_box(frame, "SCORE : 3 - 0 · RÉALITÉ : 0,8 xG", 1125, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)
            else:
                draw_white_box(frame, "OLD TRAFFORD · PREMIER LEAGUE", 1125, f_sans_tag)
            return frame

        # Cut 03 (7.45 -> 11.85): "En face, West Ham frappe 22 fois pour 1,4 xG."
        if t < 11.85:
            p = (t - 7.45) / 4.40
            frame = zoom_and_slide(plate_d1, p, 1.04)
            draw_centered_text(ImageDraw.Draw(frame), "ARCHIVE · OLD TRAFFORD", 375, f_sans_tag, BLACK)
            paste_framed_archive(frame, arch_westham, W // 2, 710, box_w=860, box_h=500, zoom_p=p)
            draw_white_box(frame, "WEST HAM : 22 TIRS · 1,4 xG", 1015, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)
            return frame

        # Cut 04 (11.85 -> 15.04): "Même mirage ensuite, 23 tirs subis à Aston Villa"
        if t < 15.04:
            p = (t - 11.85) / 3.19
            frame = place_cutout_plate(v1_uk_map, plate_black, p, base_scale=0.68, zoom_end=1.06, shift_y=-25)
            draw_centered_text(ImageDraw.Draw(frame), "FÉVRIER 2024", 295, f_anton_lg, WHITE)
            draw_white_box(frame, "ASTON VILLA : 23 TIRS · 2,65 xG", 1115, f_sans_tag, bg=BLACK, fg=WHITE, border=CRIMSON_PURE)
            return frame

        # Cut 05 (15.04 -> 17.05): "puis 22 à Luton."
        if t < 17.05:
            p = (t - 15.04) / 2.01
            frame = zoom_and_slide(plate_d1, p, 1.05)
            draw_centered_text(ImageDraw.Draw(frame), "LUTON TOWN", 450, f_anton_xl, BLACK)
            if t >= 15.65:
                sp = ease_out(min(1.0, (t - 15.65) / 0.2))
                draw_angled_stamp(frame, "22 TIRS SUBIS", W // 2, 745, f_stamp, angle=-7.0, scale=1.20 - 0.20 * sp)
            draw_white_box(frame, "18 FÉVRIER 2024 · 2,11 xG CONCÉDÉS", 1015, f_sans_sm)
            return frame

        # Cut 06 (17.05 -> 19.94): "67 tirs concédés en 3 matchs,"
        if t < 19.94:
            p = (t - 17.05) / 2.89
            frame = zoom_and_slide(plate_d1, p, 1.05)
            draw_centered_text(ImageDraw.Draw(frame), "ARCHIVE · PREMIER LEAGUE", 375, f_sans_tag, BLACK)
            paste_framed_archive(frame, arch_onana, W // 2, 710, box_w=860, box_h=500, zoom_p=p)
            draw_white_box(frame, "67 TIRS CONCÉDÉS EN 3 MATCHS", 1015, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)
            return frame

        # Cut 07 (19.94 -> 21.50): "mais 4 victoires d'affilée."
        if t < 21.50:
            p = (t - 19.94) / 1.56
            frame = plate_crimson.copy()
            draw_centered_text(ImageDraw.Draw(frame), "4 VICTOIRES", 300, f_anton_lg, BLACK)
            sy = int((1.0 - ease_out(min(1.0, p * 3.0))) * 70)
            paste_rgba_cutout(frame, cut_ten_hag, W // 2, 1125, zoom_scale=1.0 + 0.05 * p, slide_y=sy)
            if t >= 20.40:
                sp = ease_out(min(1.0, (t - 20.40) / 0.2))
                draw_angled_stamp(frame, "MIRAGE", W // 2, 920, f_stamp, angle=-8.0, scale=1.22 - 0.22 * sp)
            return frame

        # Cut 08 (21.50 -> 23.12): "Le biais est mécanique,"
        if t < 23.12:
            p = (t - 21.50) / 1.62
            frame = zoom_and_slide(plate_black, p, 1.06)
            draw_centered_text(ImageDraw.Draw(frame), "LE BIAIS ?", 595, f_anton_xl, WHITE)
            return frame

        # Cut 09 (23.12 -> 26.68): "le public surpaye le score final et ignore la qualité des tirs."
        if t < 26.68:
            p = (t - 23.12) / 3.56
            frame = place_cutout_plate(v2_shotmap, plate_black, p, base_scale=0.68, zoom_end=1.06, shift_y=-75)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "MÉCANIQUE DU MARCHÉ", 300, f_sans_tag, WHITE)
            if t >= 23.70:
                d.line([(395, 560), (255, 445)], fill=WHITE, width=3)
                draw_white_box_at(frame, "SCORE 3 - 0", 240, 420, f_sans_sm)
            if t >= 24.70:
                d.line([(685, 560), (800, 445)], fill=WHITE, width=3)
                draw_white_box_at(frame, "FINITION EXTRÊME", 805, 420, f_sans_sm)
            if t >= 25.60:
                d.line([(540, 825), (540, 915)], fill=WHITE, width=3)
                draw_white_box_at(frame, "QUALITÉ DES TIRS", W // 2, 945, f_sans_sm)
            draw_white_box(frame, "SCORE ≠ DOMINATION", 1100, f_sans_tag, bg=CRIMSON_PURE, fg=WHITE, border=WHITE)
            return frame

        # Cut 10 (26.68 -> 30.85): "Sur la durée, les xG prédisent mieux l'avenir que les buts bruts."
        if t < 30.85:
            p = (t - 26.68) / 4.17
            sx = int((1.0 - ease_out(min(1.0, p * 3.5))) * -90)
            frame = zoom_and_slide(plate_d2, p, 1.05, slide_x=sx)
            draw_white_box_at(frame, "BUTS BRUTS", 315, 455, f_sans_tag, bg=WHITE, fg=BLACK, pad_x=22)
            draw_white_box_at(frame, "BRUIT", 315, 635, f_anton_md, bg=CRIMSON_PURE, fg=BLACK, border=BLACK, pad_x=24)
            draw_white_box_at(frame, "xG (OPTA)", 765, 455, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE, pad_x=22)
            draw_white_box_at(frame, "SIGNAL", 765, 635, f_anton_md, bg=BLACK, fg=WHITE, border=WHITE, pad_x=24)
            draw_white_box(frame, "RÉGRESSION À LA MOYENNE", 940, f_sans_tag)
            return frame

        # Cut 11 (30.85 -> 34.60): "Sur la saison, United concède 667 tirs"
        if t < 34.60:
            p = (t - 30.85) / 3.75
            sx = int((1.0 - ease_out(min(1.0, p * 3.5))) * 90)
            frame = zoom_and_slide(plate_d2, p, 1.05, slide_x=sx)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "SAISON 2023-24 · OPTA", 400, f_sans_tag, BLACK)
            val = int(round(667 * ease_out(min(1.0, max(0.0, (t - 31.10) / 2.25)))))
            draw_centered_text(d, f"{val}", 525, f_anton_180, BLACK)
            draw_white_box(frame, "TIRS CONCÉDÉS (2E PIRE DE PL)", 835, f_sans_tag)
            return frame

        # Cut 12 (34.60 -> 38.70): "et 68,9 xG contre 56,5 créés"
        if t < 38.70:
            p = (t - 34.60) / 4.10
            frame = plate_crimson.copy()
            draw_centered_text(ImageDraw.Draw(frame), "-12,4 xG", 300, f_anton_xl, BLACK)
            paste_rgba_cutout(frame, cut_ten_hag, W // 2, 1110, zoom_scale=1.0 + 0.05 * p)
            draw_white_box(frame, "56,5 xG POUR · 68,9 xGA CONTRE", 930, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)
            return frame

        # Cut 13 (38.70 -> 40.30): "et finit huitième."
        if t < 40.30:
            p = (t - 38.70) / 1.60
            frame = zoom_and_slide(plate_d1, p, 1.05)
            draw_centered_text(ImageDraw.Draw(frame), "8E PLACE", 455, f_anton_xl, BLACK)
            if t >= 39.25:
                sp = ease_out(min(1.0, (t - 39.25) / 0.2))
                draw_angled_stamp(frame, "DIFF. DE BUTS : -1", W // 2, 755, f_stamp, angle=-8.0, scale=1.22 - 0.22 * sp)
            draw_white_box(frame, "PIRE CLASSEMENT EN PREMIER LEAGUE", 1015, f_sans_sm)
            return frame

        # Cut 14 (40.30 -> 45.14): "Le 24 février face à Fulham, United ferme favori à 64%."
        if t < 45.14:
            p = (t - 40.30) / 4.84
            frame = zoom_and_slide(plate_d1, p, 1.04)
            d = ImageDraw.Draw(frame)
            draw_centered_text(d, "24 FÉVRIER 2024 · OLD TRAFFORD", 400, f_sans_tag, BLACK)
            val = int(round(64 * ease_out(min(1.0, max(0.0, (t - 40.60) / 3.10)))))
            draw_centered_text(d, f"{val} %", 530, f_anton_180, BLACK)
            draw_white_box(frame, "MANCHESTER UNITED FAVORI (@ 1,56)", 865, f_sans_tag)
            return frame

        # Cut 15 (45.14 -> 49.90): "Fulham paye 5,50 soit 18,2 % implicite."
        if t < 49.90:
            p = (t - 45.14) / 4.76
            frame = place_cutout_plate(v3_trafford, plate_black, p, base_scale=0.68, zoom_end=1.06, shift_y=-95)
            draw_centered_text(ImageDraw.Draw(frame), "FULHAM @ 5,50", 295, f_anton_lg, WHITE)
            draw_white_box(frame, "18,2 % IMPLICITE · OLD TRAFFORD", 1085, f_sans_tag, bg=CRIMSON_PURE, fg=WHITE, border=WHITE)
            return frame

        # Cut 16 (49.90 -> 55.20): "Bassey marque, Iwobi conclut à la 97e minute : 2 à 1 à Old Trafford."
        if t < 55.20:
            p = (t - 49.90) / 5.30
            frame = zoom_and_slide(plate_d1, p, 1.05)
            draw_centered_text(ImageDraw.Draw(frame), "ARCHIVE · 24 FÉVRIER 2024", 350, f_sans_tag, BLACK)
            paste_framed_archive(frame, arch_fulham, W // 2, 635, box_w=820, box_h=440, zoom_p=p)
            if t >= 51.10:
                draw_white_box(frame, "BASSEY 65' · IWOBI 90+7'", 935, f_sans_tag)
            if t >= 53.50:
                draw_white_box(frame, "FULHAM 2 - 1 (1RE FOIS DEPUIS 2003)", 1030, f_sans_tag, bg=BLACK, fg=WHITE, border=WHITE)
            return frame

        # Cut 17 (55.20 -> 59.05): "100 € contre le mirage rapportaient 550 €."
        if t < 59.05:
            p = (t - 55.20) / 3.85
            frame = plate_crimson.copy()
            val = 100 + int(round(450 * ease_out(min(1.0, max(0.0, (t - 55.60) / 1.90)))))
            draw_centered_text(ImageDraw.Draw(frame), f"{val} €", 295, f_anton_xl, BLACK)
            paste_rgba_cutout(frame, cut_iwobi, W // 2, 1115, zoom_scale=1.0 + 0.06 * p)
            if t >= 57.60:
                sp = ease_out(min(1.0, (t - 57.60) / 0.2))
                draw_angled_stamp(frame, "+450 € NET", W // 2, 1100, f_stamp, angle=-8.0, scale=1.24 - 0.24 * sp)
            return frame

        # Cut 18 (59.05 -> 62.35): "Un 3-0 trompeur gonfle la cote du favori."
        if t < 62.35:
            p = (t - 59.05) / 3.30
            frame = zoom_and_slide(plate_d3, p, 1.05)
            draw_centered_text(ImageDraw.Draw(frame), "SURCOTÉ", 475, f_anton_xl, BLACK)
            if t >= 60.00:
                sp = ease_out(min(1.0, (t - 60.00) / 0.2))
                draw_angled_stamp(frame, "SCORE TROMPEUR", W // 2, 800, f_stamp, angle=-7.0, scale=1.18 - 0.18 * sp)
            return frame

        # Cut 19 (62.35 -> 66.50): "Données et grilles d'analyse sur Destiny, lien en bio."
        p = (t - 62.35) / 4.15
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
