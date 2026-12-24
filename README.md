# Destiny Video Engine

Moteur de production automatisée de Shorts sportifs (**MMA, Football, Boxe**) au style éditorial rouge/noir Destiny.

## Architecture du dépôt
- `NARRATION_RULES.md` — Ton, structure et calibrage des formats (`Kalachnikov`, `Cylindrée`, `Glock`).
- `VISUAL_RULES.md` — Direction artistique rouge/noir, safe zones, templates et standard *Kalachnikov*.
- `BACKLOG.md` — Sujets à produire et suivi post-publication.
- `AGENTS.md` — Checklist de relecture automatique sur Pull Requests (`Antigravity PR Code Reviewer`).
- `assets/fonts/Anton-Regular.ttf` & `assets/branding/destiny_logo.png` — Police condensée et logo officiel.
- `engine/` — Moteur Python/FFmpeg partagé :
  - `engine/prepare_assets.py` : détourage automatique (`rembg`), traitement bichromie rouge/noir et alignement mot à mot (`faster-whisper`).
  - `engine/kalachnikov.py` : composants graphiques, compteurs, tampons `-8°`, sous-titres cinétiques `62 px`, mixage SFX + voix `-14 LUFS`, écran final Destiny.
- `videos/video_XX/` — Livrables et timeline dédiée par vidéo (`script.md`, `prompts.md`, `montage_plan.md`, `build_video.py`).

## Workflow One-Shot (Format *Kalachnikov*)

1. **Passe A — Script & Liste d'assets** :
   - Choisir le prochain sujet `[ ]` dans `BACKLOG.md`.
   - Rédiger `videos/video_XX/script.md` (texte prêt à coller dans ElevenLabs, chiffres 100 % vérifiés) et lister les images d'archives numérotées (`01_...`, `02_...`).
2. **Dépôt Drive** :
   - Générer la voix off **ElevenLabs** (`voix_video_XX.mp3`) dans le dossier Drive `DESTINY VISUAL TEMPLATE`.
   - Déposer les images numérotées dans le dossier Drive `images Destiny`.
3. **Passe B — Préparation & Rendu One-Shot** :
   ```bash
   # 1. Détourer les images + extraire les timecodes mot à mot (words.json)
   python3 -m engine.prepare_assets --video videos/video_XX --voice videos/video_XX/audio/voix_video_XX.mp3

   # 2. Encoder le Short 1080x1920 @ 30fps avec sous-titres cinétiques & SFX
   python3 videos/video_XX/build_video.py
   ```
4. **Livraison** :
   - Uploader `videos/video_XX/render/video_XX.mp4` dans le dossier Drive `rendu vidéo destiny`.
   - Cocher `[x]` dans `BACKLOG.md` et merger la PR sur `main`.