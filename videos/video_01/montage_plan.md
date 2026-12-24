# Vidéo 01 — Plan de Montage (1080×1920 · 30 fps · 58 s)

## Spécifications techniques
- **Format** : Vertical `9:16` (`1080 × 1920 px`), 30 ips.
- **Safe zones** :
  - Haut réservé UI : `0 – 288 px` (15 %) — **aucun texte ni sujet critique**.
  - Zone utile centrale : `288 – 1440 px` (tous les overlays et sujets).
  - Bas réservé UI : `1440 – 1920 px` (25 %) — **aucun texte ni sous-titre bas**.
- **Typographie overlays** : Sans-serif condensée ultra-grasse (ex. *Anton*, *Bebas Neue* ou *Impact* serrée), majuscules, blanc `#F5F5F5` ou noir `#0B0B0D` selon fond, zéro ombre portée, zéro néon, zéro dégradé.
- **Audio** : Voix off posée/froide (`-14 LUFS`), nappe sub-bass minimaliste discrète (`-26 LUFS`), impacts secs/tampons sur les transitions de plan (`-18 LUFS`).

---

## Tableau de montage par phrase repère

| Plan | Timing | Durée | `PLAN_TYPE` & Fond | Phrase repère (Voix off) | Overlay texte (Zone centrale) | Mouvement & Transition | SFX |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **01** | `00:00.0 – 00:05.0` | `5.0 s` | `silhouette` (`#C8161D`) | *« À l’UFC 220, Francis Ngannou ferme favori à 64 % face au champion Stipe Miocic. »* | `UFC 220`<br>**`NGANNOU 64 %`**<br>`vs MIOCIC` | Zoom lent `100 % → 106 %`. Cut sec en sortie. | Impact sourd sec à `00:00.0` |
| **02** | `00:05.0 – 00:11.0` | `6.0 s` | `archive_bichromie` (`#C8161D`/`#0B0B0D`) | *« Son bilan avant le choc : quatre finitions d’affilée au premier round, dont Overeem en 1 minute 42. »* | `4x FINITIONS R1`<br>**`OVEREEM : 1:42`** | Slide latéral sec (`0.2 s`) à l'entrée + zoom `100 % → 104 %`. | Whoosh papier sec à `00:05.0` |
| **03** | `00:11.0 – 00:16.0` | `5.0 s` | `tampon_date` (`#C8161D`) | *« Le marché oublie pourtant l’UFC 116 : Shane Carwin, 12-0, douze victoires au premier round. »* | `UFC 116 · 2010`<br>**`SHANE CARWIN`**<br>`12-0 (12x R1)` | Mask reveal vertical du tampon + zoom `100 % → 105 %`. | Tampon encre sec à `00:11.0` |
| **04** | `00:16.0 – 00:22.0` | `6.0 s` | `archive_bichromie` (`#C8161D`/`#0B0B0D`) | *« Face à Brock Lesnar, son cardio lâche au deuxième round : soumission à 2 minutes 19. »* | `ROUND 2 — 2:19`<br>**`SOUMISSION`** | Dezoom lent `106 % → 100 %`. Cut franc sur le beat. | Tick horloge / gong étouffé à `00:16.0` |
| **05** | `00:22.0 – 00:28.0` | `6.0 s` | `carte_zone` (**Rupture `#0B0B0D`**) | *« Le biais est mécanique. Les parieurs surpayent l’image du KO rapide et sous-estiment l’endurance. »* | `BIAIS DE RÉCENCE`<br>**`HIGHLIGHT ≠ COTE`** | Mask reveal horizontal gauche → droite + zoom `100 % → 105 %`. | Basse sub courte à `00:22.0` (rupture) |
| **06** | `00:28.0 – 00:36.0` | `8.0 s` | `tampon_date` (`#C8161D`) | *« Sur 5 347 combats UFC, seuls 20 % des chocs en cinq rounds finissent au premier. 42 % vont à la décision. »* | `5 347 COMBATS UFC`<br>**`20 % R1`** vs **`42 % DÉCISION`** | Slide latéral sec + apparition `42 % DÉCISION` à `00:33.5`. | Double clic mécanique à `00:28.0` et `00:33.5` |
| **07** | `00:36.0 – 00:44.0` | `8.0 s` | `carte_zone` (**Rupture `#0B0B0D`**) | *« À l’UFC 220, la décision payait 6,00, soit 16,7 % implicite. Miocic survit au premier round, place 6 takedowns et gagne 50-44. »* | `DÉCISION @ 6,00 (16,7 %)`<br>**`6 TAKEDOWNS · 50-44`** | Zoom lent `100 % → 106 %`. Second bloc texte à `00:40.0`. | Impact grave à `00:36.0` + clic sec à `00:40.0` |
| **08** | `00:44.0 – 00:51.0` | `7.0 s` | `silhouette` (`#C8161D`) | *« 100 € sur les juges rapportaient 600 €. »* | **`100 € → 600 €`**<br>`+500 € NET` | Mask reveal sec + zoom lent `100 % → 106 %`. | Caisse / validation sèche sobre à `00:44.5` |
| **09** | `00:51.0 – 00:58.0` | `7.0 s` | `tampon_date` (`#C8161D`) | *« Le public paie toujours pour le frisson du premier round. Données et grilles d’analyse sur Destiny, lien en bio. »* | **`DESTINY`**<br>`DONNÉES & GRILLES`<br>`LIEN EN BIO` | Zoom lent `100 % → 104 %`. Fondu au noir `#0B0B0D` sur les `0.5 s` finales. | Tampon final à `00:51.0`, extinction sub à `00:57.5` |

---

## Checklist pré-export
- [ ] Vérifier visuellement les guides `y = 288 px` et `y = 1440 px` (zéro texte/logo dans les safe zones).
- [ ] Vérifier l'alternance chromatique rouge (`#C8161D`) / noir (`#0B0B0D`) aux ruptures (`Plan 05` et `Plan 07`).
- [ ] Vérifier qu'aucun effet néon, ombre portée ou dégradé n'est appliqué sur la typographie.
- [ ] Sous-titres dynamiques (si ajoutés) centrés entre `y = 1180 px` et `y = 1380 px` (au-dessus de la barre basse 25 %).
