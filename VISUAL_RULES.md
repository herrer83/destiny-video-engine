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
