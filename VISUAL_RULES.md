# Prompt Visuel — Destiny (Style Éditorial Rouge/Noir)

## Objectif
Générer des plans fixes ou micro-animés (9:16, 1080x1920) pour des Shorts d'analyse sportive réelle / contrefactuelle (MMA, football, carrières), avec un minimum de tokens et une cohérence stricte.

## Direction artistique
- **Esthétique** : affiche éditoriale / propagande documentaire minimaliste.
- **Fond dominant** : aplats rouge vif/sombre (`#C8161D` à `#9E0E14`, *deep crimson red*) avec micro-grain discret ; alternance ponctuelle sur noir pur (`#0B0B0D`, *matte obsidian black*) pour les ruptures.
- **Sujets** : silhouettes noires franches, détourages d'athlètes/équipements/stades en contraste élevé, cartes géographiques simplifiées (noir/blanc/rouge), cadres d'archive recadrés en bichromie rouge/noir.
- **Typographie (si intégrée)** : sans-serif condensée ultra-grasse, majuscules serrées, alignement franc. Zéro effet néon, zéro dégradé, zéro 3D glossy.

## Mouvement & Safe Zones
- Mouvement uniquement via keyframe simple : zoom lent (`100% -> 106%`), slide latéral sec ou mask reveal.
- Safe zones UI : **15 % haut** et **25 % bas** strictement dégagés (réservés aux interfaces TikTok/Reels/Shorts).
- **Interdictions** : scènes 3D multi-personnages, particules complexes, fausses archives photoréalistes présentées comme réelles.

## Templates rapides par PLAN_TYPE (à copier-coller)

- **silhouette** :
  `Minimalist editorial poster, 9:16 vertical, solid deep crimson red background (#C8161D) with subtle film grain, stark solid black silhouette of [SUJET], razor-sharp high contrast cutout, brutalist documentary propaganda style, generous negative space at top 15% and bottom 25%, no text, no neon, no 3D.`

- **carte_zone** :
  `Minimalist vector map poster, 9:16 vertical, solid matte black background (#0B0B0D), simplified sharp geometric map of [SUJET/ZONE] in off-white and deep crimson red (#C8161D) highlight, subtle paper grain texture, clean empty margins top 15% and bottom 25%, flat graphic design, no text.`

- **archive_bichromie** :
  `High-contrast duotone editorial frame, 9:16 vertical, deep crimson red (#C8161D) and pitch black (#0B0B0D) halftone treatment of [SUJET], bold crisp geometric border, analog documentary print texture, flat 2D composition, clean safe zones top and bottom, no text, no gradients.`

- **tampon_date** :
  `Brutalist graphic poster background, 9:16 vertical, solid deep crimson red (#C8161D) with subtle distressed micro-grain, minimal crisp black horizontal divider rules and stark geometric stamp frame centered in the middle third, leave clean empty space for text overlay, flat 2D print aesthetic, no neon, no 3D.`

## Variables d'injection par vidéo
- `SUJET` : [ex. Cody Garbrandt vs Dominick Cruz / Remontada X]
- `CHIFFRE_CLÉ` : [ex. +420 € / 5 ROUNDS / 0,04 xG] (à poser de préférence en overlay au montage)
- `PLAN_TYPE` : [silhouette | carte_zone | archive_bichromie | tampon_date]

## Standard de production *Kalachnikov* (moteur `engine/`)
- **Cadence & micro-cuts** : **16 à 20 micro-plans** (`1,5 s` à `4,5 s` par cut), synchronisés au mot près sur `audio/words.json` (extrait via `faster-whisper` avec `python3 -m engine.prepare_assets`).
- **Traitement des images d'archives** :
  - **Sujets isolés (`01_...`, `04_...`, `06_...`)** : détourage `rembg` + conversion bichromie/contraste éditorial (`cutout_*.png`), posés sur fond `#C8161D` devant un titre géant noir `Anton` (`160–180 px`).
  - **Scènes d'archives (`02_...`, `03_...`, `05_...`)** : conversion bichromie rouge/noir (`archive_*.png`) dans un cadre noir net (`860×500 px`), avec étiquette `ARCHIVE` au-dessus et cartouche blanc/noir en dessous.
- **Grammaire graphique obligatoire** :
  - Compteurs numériques animés (`0 % → X %`, `100 € → 600 €`),
  - Titres barrés ou tampons inclinés `-8°` (`draw_angled_stamp`),
  - Rupture franche sur `#0B0B0D` au basculement analytique (`LE BIAIS ?` / `LE SECRET ?`) + schéma ou carte vectorielle ciblée,
  - **Écran final officiel** (`draw_destiny_endcard`) sur noir pur `#000000` avec `assets/branding/destiny_logo.png` (fondu bord `90 px` sans raccord), filet `#C8161D` et pill `DONNÉES & GRILLES · LIEN EN BIO`.
- **Sous-titres cinétiques** (`draw_kinetic_subtitles`) :
  - Police `Anton` **`62 px`**, majuscules, blocs de **2 à 3 mots** centrés dans `y = 1220–1390 px` (strictement au-dessus de la safe zone basse `1440–1920 px`).
  - Animation pop d'entrée (`1.15× → 1.00×` sur `0,11 s`) + **mot actif inversé** dans un cartouche blanc `#F5F5F5` bordé noir `#0B0B0D` (autres mots en blanc contour noir `8 px`).
- **Audio** : lit sub-bass + SFX secs (`thud`, `whoosh`, `click`, `tick`, `stamp`, `sub`, `ping`) générés par `engine.kalachnikov` et mixés sous la voix off **ElevenLabs** normalisée à `-14 LUFS`.

