# AGENTS.md — Directives de Review Destiny Video Engine

Ce dépôt contient un moteur éditorial de production de Shorts sportifs (**MMA, Football, Boxe**) pour **Destiny**, et non du code applicatif classique.

**Langue de review :** réponds systématiquement en **français**, de façon concise, factuelle et structurée. N'applique pas de critères logiciels hors-sujet (OWASP, SOLID, Clean Code) aux fichiers Markdown éditoriaux.

---

## Checklist obligatoire pour toute PR vidéo (`videos/video_XX/`)

### 1. Structure des livrables
- [ ] Le dossier `videos/video_XX/` contient bien les 3 fichiers requis : `script.md`, `prompts.md` et `montage_plan.md`.

### 2. Narration (`NARRATION_RULES.md` & `BACKLOG.md`)
- [ ] **Ton** : voix posée, analytique, froide, factuelle. Zéro hystérie, zéro intro type *"Aujourd'hui on va parler de..."*.
- [ ] **Format & calibrage mots/durée** :
  - `Kalachnikov` : `55–65 sec` | `~130–160 mots` (Hook stat choc + paradoxe 0–3s, 3 faits/dates, secret/biais, chute froide, CTA sobre).
  - `Cylindrée` : `60–75 sec` | `~150–180 mots`.
  - `Glock` : `90–150 sec` | `~220–350 mots`.
- [ ] **Hook (0–3s)** : ancré sur un nom identifiable + anomalie chiffrée ou dette narrative.
- [ ] **Exactitude des chiffres** : aucun chiffre inventé (`[N/C]` si non vérifiable). Vérifier la cohérence mathématique entre cotes décimales/US, probabilités implicites et gains annoncés.
- [ ] **CTA** : réservé à la chute analytique (*Destiny / lien en bio*), sans pitch agressif.

### 3. Visuels (`VISUAL_RULES.md`)
- [ ] **Format** : `9:16` (`1080×1920`).
- [ ] **Palette stricte** : rouge carmin profond (`#C8161D` à `#9E0E14`) et noir mat (`#0B0B0D`), zéro néon, zéro dégradé, zéro 3D glossy, zéro scène 3D multi-personnages.
- [ ] **Safe zones** : **15 % haut** (`0–288 px`) et **25 % bas** (`1440–1920 px`) explicitement dégagés dans les prompts et le montage.
- [ ] **PLAN_TYPE** : utilisation exclusive des 4 templates (`silhouette`, `carte_zone`, `archive_bichromie`, `tampon_date`) fidèles à `VISUAL_RULES.md`.

### 4. Plan de montage (`montage_plan.md`)
- [ ] Alignement exact des phrases repères avec `script.md` et cohérence de la durée cumulée.
- [ ] Overlays placés dans la zone centrale utile (`288–1440 px`).
- [ ] Mouvements limités aux keyframes simples : zoom lent (`100% -> 106%`), slide latéral sec ou mask reveal.

### 5. Backlog (`BACKLOG.md`)
- [ ] Vérifier qu'aucune autre entrée du backlog n'a été altérée par erreur et que `[x]` n'est coché que pour le sujet validé de la PR.
