# AGENTS.md — Directives de Review Destiny Video Engine

Ce dépôt contient un moteur éditorial et vidéo de production de Shorts sportifs (**MMA, Football, Boxe**) pour **Destiny**, incluant le moteur Python partagé `engine/`.

**Langue de review :** réponds systématiquement en **français**, de façon concise, factuelle et structurée. N'applique pas de critères logiciels hors-sujet (OWASP, SOLID, Clean Code) aux fichiers Markdown éditoriaux.

---

## Checklist obligatoire pour toute PR vidéo (`videos/video_XX/`)

### 1. Structure des livrables
- [ ] Le dossier `videos/video_XX/` contient : `script.md`, `prompts.md`, `montage_plan.md` (et `build_video.py` + `assets/` + `audio/words.json` lors de la passe de rendu).
- [ ] Les binaires lourds (`*.mp4`, `*.mp3`, `raw_assets/`) restent exclus via `.gitignore`.

### 2. Narration (`NARRATION_RULES.md` & `BACKLOG.md`)
- [ ] **Ton** : voix posée, analytique, froide, factuelle. Zéro hystérie, zéro intro type *"Aujourd'hui on va parler de..."*.
- [ ] **Format & calibrage mots/durée** :
  - `Kalachnikov` : `55–65 sec` | `~130–160 mots` (Hook stat choc + paradoxe 0–3s, 3 faits/dates, secret/biais, chute froide, CTA sobre).
  - `Cylindrée` : `60–75 sec` | `~150–180 mots`.
  - `Glock` : `90–150 sec` | `~220–350 mots`.
- [ ] **Hook (0–3s)** : ancré sur un nom identifiable + anomalie chiffrée ou dette narrative.
- [ ] **Exactitude des chiffres** : aucun chiffre inventé (`[N/C]` si non vérifiable). Vérifier la cohérence mathématique entre cotes décimales/US, probabilités implicites et gains annoncés.
- [ ] **CTA** : réservé à la chute analytique (*Destiny / lien en bio*), sans pitch agressif.

### 3. Visuels & Standard *Kalachnikov* (`VISUAL_RULES.md`)
- [ ] **Format** : `9:16` (`1080×1920`, `30 fps`).
- [ ] **Palette stricte** : rouge carmin (`#C8161D` / `#C4151C`) et noir mat (`#0B0B0D` / `#000000` sur l'outro logo), zéro néon, zéro dégradé, zéro 3D glossy.
- [ ] **Safe zones** : **15 % haut** (`0–288 px`) et **25 % bas** (`1440–1920 px`) strictement dégagés. Titres/archives dans `300–1160 px`, sous-titres cinétiques dans `1220–1390 px`.
- [ ] **Rythme *Kalachnikov*** : `16–20` micro-cuts rythmés (`1,5–4,5 s` par cut), titres géants noirs `Anton` derrière les détourages `rembg`, archives en bichromie rouge/noir encadrées, compteurs défilants, tampons inclinés (`-8°`), rupture `#0B0B0D` sur le biais, et outro `draw_destiny_endcard()` avec [destiny_logo.png](assets/branding/destiny_logo.png).
- [ ] **Sous-titres cinétiques** : générés via `engine.kalachnikov.draw_kinetic_subtitles` (`62 px` Anton, blocs 2–3 mots, mot actif inversé blanc/noir, synchronisés sur `words.json`).

### 4. Moteur Python (`engine/` & `build_video.py`)
- [ ] Réutilisation des composants `engine.kalachnikov` et `engine.prepare_assets` (pas de duplication de helpers de rendu dans `videos/video_XX/build_video.py`).
- [ ] Cohérence exacte des timecodes de cuts avec `audio/words.json`.

### 5. Backlog (`BACKLOG.md`)
- [ ] Vérifier qu'aucune autre entrée du backlog n'a été altérée par erreur et que `[x]` n'est coché que pour le sujet validé de la PR.
