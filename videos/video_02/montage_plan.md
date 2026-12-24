# Vidéo 02 — Plan de Montage Kalachnikov (1080×1920 · 30 fps · 66,5 s)

## Spécifications techniques (Standard *Kalachnikov*)
- **Format** : Vertical `9:16` (`1080 × 1920 px`), 30 ips.
- **Cadence** : **19 micro-plans nerveux** (`1,56 s` à `5,30 s` par cut), synchronisés au mot près sur `audio/words.json` (extrait via `python3 -m engine.prepare_assets` depuis `voix_video_02.mp3`).
- **Safe zones** :
  - Haut réservé UI : `0 – 288 px` (15 %) — **aucun texte ni sujet critique**.
  - Zone utile titres/graphiques/archives : `300 – 1160 px`.
  - Zone sous-titres cinétiques (`draw_kinetic_subtitles`, `62 px` Anton) : `1220 – 1390 px`.
  - Bas réservé UI : `1440 – 1920 px` (25 %) — **aucun texte ni sous-titre bas**.
- **Codes visuels obligatoires (`engine.kalachnikov`)** :
  - **Fond dominant** : Rouge carmin `#C8161D` / `#C4151C` avec micro-grain ; **ruptures franches** sur noir mat `#0B0B0D` (`Cuts 04, 08, 09, 15`) et noir pur `#000000` sur l'écran final (`Cut 19`).
  - **Sujets isolés (`01`, `04`, `06`)** : détourés `rembg` (`cutout_*.png`) posés devant un titre géant noir `Anton` (`128–180 px`).
  - **Scènes d'archives (`02`, `03`, `05`)** : bichromie rouge/noir (`archive_*.png`) encadrées (`860×500` / `820×440 px`), étiquette `ARCHIVE` au-dessus et cartouche blanc/noir en dessous.
  - **Compteurs & tampons** : compteurs animés (`0,0 → 0,8 xG`, `0 → 667`, `0 % → 64 %`, `100 € → 550 €`) et tampons inclinés `-7°` à `-8°` (`draw_angled_stamp`).
  - **Écran final officiel** : `draw_destiny_endcard()` sur `#000000` avec `assets/branding/destiny_logo.png`.
- **Audio** : Voix off ElevenLabs (`voix_video_02.mp3`) normalisée à `-14 LUFS`, lit sub-bass + 38 SFX secs (`thud`, `tick`, `whoosh`, `click`, `ping`, `sub`, `stamp`) générés par `engine.kalachnikov`.

---

## Tableau de montage synchronisé sur `audio/words.json` (66,5 s)

| Cut | Timing exact | Durée | Asset & Fond | Phrase repère (Voix off) | Titre / Overlay (`300–1160 px`) | Mouvement & Transition | SFX |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **01** | `00:00.00 – 00:03.75` | `3.75 s` | `cutout_01_garnacho_celebration` (`#C8161D`) | *« Le 4 février 2024, Manchester United bat West Ham »* | Titre géant `#0B0B0D` : **`4 FÉV 2024`** + cartouche `MANCHESTER UNITED vs WEST HAM` | Slide latéral sec du détourage + zoom `100 % → 106 %`. | `thud` (`0.00`) |
| **02** | `00:03.75 – 00:07.45` | `3.70 s` | `cutout_01_garnacho_celebration` (`#C8161D`) | *« 3 à 0, avec seulement 0,8 xG. »* | Titre **`3 - 0`** puis compteur **`0,0 → 0,8 xG`** (`5.35`) + cartouche noir `SCORE : 3 - 0 · RÉALITÉ : 0,8 xG` | Compteur rapide (`0.9 s`) + zoom `103 % → 108 %`. | `thud` (`3.75`) + triple `tick` (`5.40`) |
| **03** | `00:07.45 – 00:11.85` | `4.40 s` | `archive_02_manutd_westham_action` (`#C8161D`) | *« En face, West Ham frappe 22 fois pour 1,4 xG. »* | Tag `ARCHIVE · OLD TRAFFORD` + cadre bichromie `860×500` + cartouche noir `WEST HAM : 22 TIRS · 1,4 xG` | Zoom lent `100 % → 104 %`. | `whoosh` (`7.45`) |
| **04** | `00:11.85 – 00:15.04` | `3.19 s` | `v1_uk_map_trafford` (**`#0B0B0D`**) | *« Même mirage ensuite : 23 tirs subis à Aston Villa »* | Titre `#F5F5F5` **`FÉVRIER 2024`** + cartouche noir bordé `#C8161D` `ASTON VILLA : 23 TIRS · 2,65 xG` | Zoom lent `100 % → 106 %` sur la carte Angleterre. | `ping` (`11.85`) |
| **05** | `00:15.04 – 00:17.05` | `2.01 s` | `plate_d1` (`#C8161D`) | *« puis 22 à Luton. »* | Titre géant `#0B0B0D` **`LUTON TOWN`** + tampon `-7°` **`22 TIRS SUBIS`** + cartouche `18 FÉVRIER 2024 · 2,11 xG CONCÉDÉS` | Claquage tampon (`15.65`) + zoom `100 % → 105 %`. | `click` (`15.04`) + `stamp` (`15.70`) |
| **06** | `00:17.05 – 00:19.94` | `2.89 s` | `archive_03_onana_ten_hag_pressure` (`#C8161D`) | *« 67 tirs concédés en trois matchs, »* | Tag `ARCHIVE · PREMIER LEAGUE` + cadre bichromie `860×500` + cartouche noir `67 TIRS CONCÉDÉS EN 3 MATCHS` | Zoom lent `100 % → 105 %`. | `click` (`17.05`) |
| **07** | `00:19.94 – 00:21.50` | `1.56 s` | `cutout_04_ten_hag_portrait` (`#C8161D`) | *« mais quatre victoires d’affilée. »* | Titre géant `#0B0B0D` **`4 VICTOIRES`** + détourage Ten Hag + tampon `-8°` **`MIRAGE`** | Slide vertical sec + claquage tampon (`20.40`). | `whoosh` (`19.94`) + `stamp` (`20.45`) |
| **08** | `00:21.50 – 00:23.12` | `1.62 s` | **Aplat `#0B0B0D`** (Rupture sèche) | *« Le biais est mécanique. »* | Titre `#F5F5F5` centré **`LE BIAIS ?`** | Cut franc sur noir mat + zoom `100 % → 106 %`. | `sub` (`21.50`) |
| **09** | `00:23.12 – 00:26.68` | `3.56 s` | `v2_xg_shotmap` (**`#0B0B0D`**) | *« Le public surpaye le score final et ignore la qualité des tirs. »* | Schéma surface xG + 3 étiquettes (`SCORE 3 - 0`, `FINITION EXTRÊME`, `QUALITÉ DES TIRS`) + accent `#C8161D` **`SCORE ≠ DOMINATION`** | Apparition séquentielle des 3 étiquettes + zoom `100 % → 106 %`. | Triple `tick` (`23.75`, `24.75`, `25.65`) |
| **10** | `00:26.68 – 00:30.85` | `4.17 s` | `plate_d2` (`#C8161D`) | *« Sur la durée, les xG prédisent mieux l’avenir que les buts bruts. »* | Comparatif 2 colonnes `BUTS BRUTS` (`BRUIT`) vs `xG (OPTA)` (`SIGNAL`) + cartouche `RÉGRESSION À LA MOYENNE` | Slide latéral sec + zoom `100 % → 105 %`. | `whoosh` (`26.68`) |
| **11** | `00:30.85 – 00:34.60` | `3.75 s` | `plate_d2` (`#C8161D`) | *« Sur la saison, United concède 667 tirs »* | Tag `SAISON 2023-24 · OPTA` + compteur géant **`0 → 667`** + cartouche `TIRS CONCÉDÉS (2E PIRE DE PL)` | Compteur fluide (`31.10–33.35`) + slide latéral sec. | `click` (`30.85`) + triple `tick` |
| **12** | `00:34.60 – 00:38.70` | `4.10 s` | `cutout_04_ten_hag_portrait` (`#C8161D`) | *« et 68,9 xG contre 56,5 créés, »* | Titre géant `#0B0B0D` **`-12,4 xG`** + détourage Ten Hag + cartouche noir `56,5 xG POUR · 68,9 xGA CONTRE` | Zoom `100 % → 105 %`. | `whoosh` (`34.60`) |
| **13** | `00:38.70 – 00:40.30` | `1.60 s` | `plate_d1` (`#C8161D`) | *« et finit huitième. »* | Titre géant `#0B0B0D` **`8E PLACE`** + tampon `-8°` **`DIFF. DE BUTS : -1`** + cartouche `PIRE CLASSEMENT EN PREMIER LEAGUE` | Claquage tampon (`39.25`) + zoom `100 % → 105 %`. | `click` (`38.70`) + `stamp` (`39.35`) |
| **14** | `00:40.30 – 00:45.14` | `4.84 s` | `plate_d1` (`#C8161D`) | *« Le 24 février face à Fulham, United ferme favori à 64 %. »* | Tag `24 FÉVRIER 2024 · OLD TRAFFORD` + compteur géant **`0 % → 64 %`** + cartouche `MANCHESTER UNITED FAVORI (@ 1,56)` | Compteur fluide (`40.60–43.70`) + zoom `100 % → 104 %`. | `whoosh` (`40.30`) + double `tick` |
| **15** | `00:45.14 – 00:49.90` | `4.76 s` | `v3_old_trafford_map` (**`#0B0B0D`**) | *« Fulham paye 5,50, soit 18,2 % implicite. »* | Titre `#F5F5F5` **`FULHAM @ 5,50`** + cartouche `#C8161D` **`18,2 % IMPLICITE · OLD TRAFFORD`** | Zoom `100 % → 106 %` sur la cible Old Trafford. | `thud` (`45.14`) |
| **16** | `00:49.90 – 00:55.20` | `5.30 s` | `archive_05_fulham_iwobi_goal` (`#C8161D`) | *« Bassey marque, Iwobi conclut à la 97e minute : 2 à 1 à Old Trafford. »* | Tag `ARCHIVE · 24 FÉVRIER 2024` + cadre bichromie `820×440` + cartouches `BASSEY 65' · IWOBI 90+7'` / **`FULHAM 2 - 1 (1RE FOIS DEPUIS 2003)`** | Apparition séquentielle des deux cartouches + zoom `100 % → 105 %`. | Triple `click` (`49.90`, `51.20`, `53.60`) |
| **17** | `00:55.20 – 00:59.05` | `3.85 s` | `cutout_06_iwobi_win` (`#C8161D`) | *« 100 € contre le mirage rapportaient 550 €. »* | Compteur `#0B0B0D` **`100 € → 550 €`** + silhouette Iwobi + tampon `-8°` **`+450 € NET`** | Compteur rapide + claquage tampon (`57.60`). | `whoosh` + double `tick` + `stamp` |
| **18** | `00:59.05 – 01:02.35` | `3.30 s` | `plate_d3` (`#C8161D`) | *« Un 3 à 0 trompeur gonfle la cote du favori. »* | Titre géant `#0B0B0D` **`SURCOTÉ`** + tampon `-7°` **`SCORE TROMPEUR`** | Zoom `100 % → 105 %` + claquage tampon (`60.00`). | `whoosh` (`59.05`) + `stamp` (`60.05`) |
| **19** | `01:02.35 – 01:06.50` | `4.15 s` | **`draw_destiny_endcard()`** (`#000000`) | *« Données et grilles d’analyse sur Destiny, lien en bio. »* | Logo officiel **`DESTINY`** (`destiny_logo.png`, fondu `90 px`) + filet `#C8161D` + pill **`DONNÉES & GRILLES · LIEN EN BIO`** | Zoom lent `100 % → 106 %` sur le logo. Cut sec final. | `sub` (`62.35`) |

---

## Checklist pré-export
- [x] Alignement des 19 timecodes de `videos/video_02/build_video.py` au mot près sur `videos/video_02/audio/words.json`.
- [x] Corrections Whisper appliquées (`Luton`, `tirs`, `Fulham`, `favori`, `64 %`, `implicite`, `Bassey marque`, `Old Trafford`, `€`, `rapportaient`, `cote`, `Données`).
- [x] Safe zones `y = 0–288 px` et `y = 1440–1920 px` strictement dégagées, sous-titres cinétiques `62 px` dans `1220–1390 px`.
- [x] Rendu sans raccord du logo `destiny_logo.png` sur `#000000` et mixage voix `-14 LUFS` + SFX vérifiés.
