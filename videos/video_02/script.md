# Vidéo 02 — Script & Overlays

- **Sujet (Backlog #2)** : Foot : Le piège du score trompeur (gagner 3-0 avec 0,9 xG)
- **Cas réel vérifié** : Manchester United 3–0 West Ham United (4 février 2024, `0,8 xG` vs `1,4 xG`) → piège de marché contre Fulham le 24 février 2024 (`1–2` à Old Trafford, Fulham à `5,50`).
- **Format** : Kalachnikov (55–65 sec | ~130–160 mots) — Calé sur le standard visuel *Kalachnikov* (`#C8161D` / `#0B0B0D`, 17 micro-cuts de 2,0 à 4,3 s, titrage géant noir en fond, compteurs défilants, cartouches d'archive blancs/noirs, tampons inclinés `-8°`, rupture fond noir `#0B0B0D`, écran final `draw_destiny_endcard()`).
- **Durée cible** : 58,5 secondes
- **Nombre de mots (voix off)** : 149 mots
- **Ton** : Posé, analytique, froid, factuel. Zéro hystérie, zéro intro superflue.

---

## Texte brut propre (prêt à copier-coller dans ElevenLabs)

```text
Le 4 février 2024, Manchester United bat West Ham 3 à 0, avec seulement 0,8 xG.
En face, West Ham frappe 22 fois pour 1,4 xG.
Même mirage ensuite : 23 tirs subis à Aston Villa, puis 22 à Luton.
67 tirs concédés en trois matchs, mais quatre victoires d’affilée.
Le biais est mécanique.
Le public surpaye le score final et ignore la qualité des tirs.
Sur la durée, les xG prédisent mieux l’avenir que les buts bruts.
Sur la saison, United concède 667 tirs et 68,9 xG contre 56,5 créés, et finit huitième.
Le 24 février face à Fulham, United ferme favori à 64 %.
Fulham paye 5,50, soit 18,2 % implicite.
Bassey marque, Iwobi conclut à la 97e minute : 2 à 1 à Old Trafford.
100 € contre le mirage rapportaient 550 €.
Un 3 à 0 trompeur gonfle la cote du favori.
Données et grilles d’analyse sur Destiny, lien en bio.
```

---

## Script minuté

### [00:00 – 00:04.8] Hook (Stat choc + paradoxe)
> **Voix off :**
> Le 4 février 2024, Manchester United bat West Ham 3 à 0, avec seulement 0,8 xG.

- **Séquence visuelle & Overlays (Zone `300–1160 px`)** :
  - `[00:00.0–00:02.3]` Titre géant noir `3 - 0` + silhouette détourée (`cutout_01_garnacho_celebration.png`)
  - `[00:02.3–00:04.8]` Compteur défilant `0,0 → 0,8 xG` · étiquette blanche `MAN UTD 3-0 WEST HAM · 4 FÉV 2024`

---

### [00:04.8 – 00:18.3] Chronologie / Contexte express (3 faits clés)
> **Voix off :**
> En face, West Ham frappe 22 fois pour 1,4 xG.
> Même mirage ensuite : 23 tirs subis à Aston Villa, puis 22 à Luton.
> 67 tirs concédés en trois matchs, mais quatre victoires d’affilée.

- **Séquence visuelle & Overlays (Zone `300–1160 px`)** :
  - `[00:04.8–00:08.5]` Étiquette `ARCHIVE · OLD TRAFFORD` + cadre bichromie (`archive_02_manutd_westham_action.png`) + cartouche noir `WEST HAM : 22 TIRS · 1,4 xG`
  - `[00:08.5–00:11.8]` Carte vectorielle Angleterre sur `#0B0B0D` (`v1_uk_map_trafford.jpg`) + titre blanc `FÉVRIER 2024` + cartouche `VILLA 23 TIRS · LUTON 22 TIRS`
  - `[00:11.8–00:15.3]` Étiquette `ARCHIVE · PREMIER LEAGUE` + cadre bichromie (`archive_03_onana_ten_hag_pressure.png`) + cartouche noir `67 TIRS CONCÉDÉS EN 3 MATCHS`
  - `[00:15.3–00:18.3]` Titre géant noir `4 VICTOIRES` + détourage Ten Hag (`cutout_04_ten_hag_portrait.png`) + tampon incliné `-6°` `MIRAGE`

---

### [00:18.3 – 00:36.2] Le Secret (Biais de marché & avantage statistique)
> **Voix off :**
> Le biais est mécanique.
> Le public surpaye le score final et ignore la qualité des tirs.
> Sur la durée, les xG prédisent mieux l’avenir que les buts bruts.
> Sur la saison, United concède 667 tirs et 68,9 xG contre 56,5 créés, et finit huitième.

- **Séquence visuelle & Overlays (Zone `300–1160 px`)** :
  - `[00:18.3–00:20.3]` **Rupture fond noir `#0B0B0D`** · texte blanc géant `LE BIAIS ?`
  - `[00:20.3–00:24.5]` Schéma surface xG (`v2_xg_shotmap.jpg`) à étiquettes blanches (`SCORE 3-0` · `FINITION EXTRÊME` · `QUALITÉ DES TIRS`) + accent `#C8161D` `SCORE ≠ DOMINATION`
  - `[00:24.5–00:28.5]` Grille deux colonnes (`BUTS = BRUIT` vs `xG = SIGNAL`) + cartouche blanc `RÉGRESSION À LA MOYENNE`
  - `[00:28.5–00:32.3]` Tag `SAISON 2023-24 · OPTA` + compteur géant noir `0 → 667` + cartouche blanc `TIRS CONCÉDÉS (2E PIRE DE PL)`
  - `[00:32.3–00:36.2]` Titre géant noir `-12,4 xG` + détourage Ten Hag (`cutout_04_ten_hag_portrait.png`) + cartouche `56,5 xG POUR · 68,9 xGA CONTRE` + tampon `-8°` `8E PLACE (-1)`

---

### [00:36.2 – 00:51.0] Chute ironique & Leçon froide sur la probabilité
> **Voix off :**
> Le 24 février face à Fulham, United ferme favori à 64 %.
> Fulham paye 5,50, soit 18,2 % implicite.
> Bassey marque, Iwobi conclut à la 97e minute : 2 à 1 à Old Trafford.
> 100 € contre le mirage rapportaient 550 €.

- **Séquence visuelle & Overlays (Zone `300–1160 px`)** :
  - `[00:36.2–00:39.8]` Compteur géant noir `0 % → 64 %` + cartouche blanc `MAN UTD FAVORI · 24 FÉV 2024`
  - `[00:39.8–00:43.2]` Carte vectorielle Manchester / Old Trafford (`v3_old_trafford_map.jpg`) sur `#0B0B0D` + titre blanc `FULHAM @ 5,50` + cartouche rouge `18,2 % IMPLICITE · OLD TRAFFORD`
  - `[00:43.2–00:47.5]` Étiquette `ARCHIVE · 24 FÉV 2024` + cadre bichromie (`archive_05_fulham_iwobi_goal.png`) + cartouches `BASSEY 65' · IWOBI 90+7'` et `FULHAM 2 - 1 (1RE FOIS DEPUIS 2003)`
  - `[00:47.5–00:51.0]` Compteur rapide `100 € → 550 €` + silhouette détourée Iwobi (`cutout_06_iwobi_win.png`) + tampon incliné `-8°` `+450 € NET`

---

### [00:51.0 – 00:58.5] Clôture analytique & CTA
> **Voix off :**
> Un 3 à 0 trompeur gonfle la cote du favori.
> Données et grilles d’analyse sur Destiny, lien en bio.

- **Séquence visuelle & Overlays (Zone `300–1160 px`)** :
  - `[00:51.0–00:54.3]` Titre géant noir `SURCOTÉ` + tampon incliné `-7°` `SCORE TROMPEUR`
  - `[00:54.3–00:58.5]` Écran final officiel `draw_destiny_endcard()` sur `#000000` avec `destiny_logo.png` + filet `#C8161D` + pill `DONNÉES & GRILLES · LIEN EN BIO`

---

## Sources & Chiffres vérifiés
- **Manchester United 3–0 West Ham United (4 février 2024, Old Trafford)** — Buts de Rasmus Højlund (`23'`) et Alejandro Garnacho (`49'`, `84'`). Opta / FBref : Manchester United **`0,8 xG`** (`12` tirs, `5` cadrés) contre West Ham **`1,4 xG`** (`22` tirs, `3` cadrés). *(Modèle alternatif The xG Philosophy : `0,83` vs `1,84 xG`.)*
- **Série trompeuse de février 2024 (4 victoires consécutives en Premier League)** :
  - `1er février 2024` : Wolverhampton 3–4 Manchester United.
  - `4 février 2024` : Manchester United 3–0 West Ham (`22` tirs concédés).
  - `11 février 2024` : Aston Villa 1–2 Manchester United (`23` tirs concédés, `2,65 xG` pour Villa — Opta / The Independent).
  - `18 février 2024` : Luton Town 1–2 Manchester United (`22` tirs concédés, `2,11 xG` pour Luton — Opta).
  - Total sur West Ham + Aston Villa + Luton : **`67` tirs concédés** (`22 + 23 + 22`) en 3 matchs pour 3 victoires.
- **Bilan saison 2023–24 de Manchester United (Premier League)** — **`667` tirs concédés** (2e pire total de Premier League derrière Sheffield United, record du club depuis le début du suivi Opta en 2003 — Opta / Premier League). FBref / Opta : **`56,5` xG** créés (`57` buts marqués) contre **`68,9` xGA** concédés (`58` buts encaissés), soit un différentiel de **`-12,4` xG**. Classement final : **8e place** (`60` pts, différence de buts **`-1`**).
- **Manchester United 1–2 Fulham (24 février 2024, Old Trafford)** :
  - Cotes pré-match (consensus books / RotoBaller / TonyBet) : Manchester United favori autour de **`-180`** (cote décimale `~1,56`, **`64 %`** de probabilité implicite brute) ; victoire de Fulham autour de **`+450`** (cote décimale **`5,50`**, soit **`18,2 %`** implicite ; fourchette books `+425` à `+450` / `5,25` à `5,50`).
  - Déroulé : Calvin Bassey (`65'`), Harry Maguire (`89'`), Alex Iwobi (`90+7'`). Première victoire de Fulham à Old Trafford depuis octobre 2003 (`21` ans).
  - Gain théorique à `5,50` : `100 €` misés rapportent **`550 €`** (**`+450 €` net**).
- **Pouvoir prédictif des xG vs buts bruts** — Études de référence (Sander Ijtsma / *11tegen11*, Opta / Stats Perform, Pinnacle) : le différentiel d'xG présente une stabilité et une corrélation avec les résultats futurs nettement supérieures aux buts bruts, soumis à une forte variance court terme (régression vers la moyenne).
