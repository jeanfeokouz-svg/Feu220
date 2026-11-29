---
name: tiktok
description: Produit de bout en bout une vidéo TikTok verticale d'histoire interactive (narrateur à la première personne, personnages en blocs façon Roblox animés 100 % en code avec three.js, sous-titres mot par mot, vote A/B en commentaire), de l'idée à la description de publication. Utiliser quand l'utilisateur veut une vidéo TikTok « histoire », « storytime », « avec vote », « comme la vidéo de référence », une suite ou une fin d'une histoire déjà produite, ou dit « utilise le skill tiktok ».
---

# TikTok : histoire interactive en code

Exemple complet déjà produit : « Le train qui ne s'arrête jamais » (`histoires/le-train.md`, `video/train/`).
Les modèles de code sont dans `templates/`. Les détails techniques et les pièges sont dans `references/production.md`. La recette d'écriture est dans `references/ecriture.md`.

## Ce que l'utilisateur attend (validé)
- **Le format de la référence** : un seul narrateur, qui est le héros, à la première personne. Environ 4,2 à 4,4 mots par seconde. Une coupe toutes les 1,5 à 2 s. Un seul mot à l'écran à la fois, en gros au centre. Pas de fondu au début : l'accroche tombe dès la première image.
- **Du rythme** : il l'a dit clairement, « on se fait chier » sinon. Voix rapide, plans courts, musique qui pousse.
- **100 % code pour l'image**, sans IA générative pour l'image. Personnages en blocs (style validé : planche du train).
- **Une histoire simple mais captivante, avec une vraie décision à la fin.** Le vote A/B arrive au moment où le héros doit agir, et les deux fins ont chacune un retournement.
- **Avancer par étapes et faire valider chacune** : idées → histoire complète → planche de style → vidéo.

## Étapes

1. **Idées** (dans le chat) : 3 à 5 pitchs au format de `references/ecriture.md`. Chacun avec une règle étrange, un vote et des scènes avec des personnages, pas seulement des écrans. Donner son avis et recommander un pitch.
2. **Histoire complète** dans `histoires/<nom>.md` : un tableau plan par plan (n°, voix off, visuel), puis le vote, puis les fins A et B, plus les indices plantés. Compter les mots (environ 330 pour la partie principale) et vérifier la durée.
3. **Planche de style** : partir de `templates/planche.html` et `planche_render.js`. Rendre 6 images clés et les envoyer avant d'animer.
4. **Voix off** (voir `references/production.md`, section Voix) :
   - par défaut : Qwen3-TTS VoiceDesign pour concevoir la voix à partir d'une description, puis Qwen3-TTS Base pour cloner cette voix conçue sur chaque phrase (`voix_design.py`, `voix_clone.py`) ;
   - envoyer d'abord un extrait de 2 phrases à faire valider, car on ne peut pas écouter soi-même ;
   - accélérer avec `atempo` (environ 1,25), puis recaler avec Whisper (`build_voice.py`).
5. **Musique** : de préférence le son de la référence, ajouté par l'utilisateur sur TikTok à la version sans musique. Sinon, séparer la musique de la vidéo de référence avec Demucs (`mdx_extra`). En dernier recours, la musique synthétisée en code de `audio.py` (`MUSIQUE=code`).
6. **Scène et plans** : adapter `templates/scene.html`. Un `SH["id"]=(u,t,d)=>{…}` par plan, avec des caméras en coordonnées du train (`camL`) ou du monde (`camW`). La fonction `rhythm()` ajoute les coupes (zoom ×0,7, changement d'angle) et la caméra portée.
7. **Contrôle avant rendu** : `one.js` sur une image toutes les 1,2 s, assemblées en planche. Chercher les caméras dans un objet, les plans noirs et les personnages hors cadre. Corriger, puis seulement lancer le rendu complet.
8. **Rendu et montage** : `pipeline.sh` (4 processus de rendu, environ 1,2 s par image et par processus en 1080×1920). Puis sous-titres ASS, mixage, `loudnorm` à -14 LUFS, et deux sorties : `sortie/<nom>_musique.mp4` et `_sans_musique.mp4`.
9. **Vérifications finales** : `blackdetect` doit trouver 0 image noire. La durée doit être correcte. Faire transcrire la voix finale par Whisper et la comparer au script : mot ajouté, répété ou mal prononcé. Les sous-titres doivent venir du **texte du script**, jamais de la transcription Whisper.
10. **Publication** : proposer 2 ou 3 descriptions (accroche, question A/B, hashtags). Rappeler d'activer « Contenu généré par IA » (la voix est synthétique) et d'ajouter le son depuis TikTok. Ne promettre « la suite demain » que si l'utilisateur peut tenir ce rendez-vous.

## Règles
- **Ne jamais cloner la voix d'une vraie personne** (créateur de la référence ou autre). On conçoit une voix par description, puis on clone uniquement cette voix conçue.
- **La musique extraite d'une autre vidéo** : prévenir que « vu partout sur TikTok » ne veut pas dire « libre de droits ». Le plus sûr est d'ajouter le son depuis TikTok.
- **Pas de cascade dangereuse imitable** (toit de train, voie ferrée…) dans les histoires.
- **Être honnête sur ce qui n'a pas été vérifié** : on ne peut pas écouter le son, seulement le mesurer (Whisper, F0, LUFS).
- **Sauvegarder** le code sur la branche (sans `frames/`, `*.wav` ni `sortie/`) et envoyer les MP4 dans la conversation : le conteneur est temporaire.
