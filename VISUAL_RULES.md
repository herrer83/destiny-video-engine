# Prompt Visuel — Destiny (Style Éditorial Rouge/Noir)

## Objectif
Générer des plans fixes ou micro-animés (9:16, 1080x1920) pour des Shorts d'analyse sportive réelle / contrefactuelle (MMA, football, carrières), avec un minimum de tokens et une cohérence stricte.

## Direction artistique
- Esthétique : affiche éditoriale / propagande documentaire minimaliste, inspirée de `video_1.mp4`.
- Fond dominant : aplats rouge vif/sombre (`#C8161D` à `#9E0E14`) avec micro-grain discret ; alternance ponctuelle sur noir pur (`#0B0B0D`) pour les ruptures.
- Sujets : silhouettes noires franches, détourages d'athlètes/équipements/stades en contraste élevé, cartes géographiques simplifiées (noir/blanc/rouge), tampons ou cadres d'archive recadrés en bichromie rouge/noir.
- Typographie intégrée (si générée) : sans-serif condensée ultra-grasse, majuscules serrées, alignement franc, zéro effet néon, zéro dégradé arc-en-ciel, zéro 3D glossy.

## Mouvement & Règles anti-tokens
- Pas de génération vidéo longue complexe : privilégier des images clés nettes + zoom lent (`100% -> 106%`), slide latéral sec ou mask reveal.
- Garder les 15 % hauts et 25 % bas dégagés (safe zones UI).
- Interdiction : scènes 3D multi-personnages, particules complexes, fausses archives photoréalistes présentées comme réelles.

## Variables d'injection par vidéo
- SUJET : [ex. Cody Garbrandt vs Dominick Cruz / Remontada X]
- CHIFFRE_CLÉ : [ex. +420 € / 5 ROUNDS / 0,04 xG]
- PLAN_TYPE : [silhouette | carte_zone | archive_bichromie | tampon_date]
