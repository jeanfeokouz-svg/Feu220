# Production : technique et pièges

## Réseau de l'environnement (déjà autorisé dans l'environnement « Roblox »)
- `speech.platform.bing.com` : edge-tts (voix de secours).
- `huggingface.co`, `us.aws.cdn.hf.co` (et cdn-lfs*, xethub) : Whisper, Qwen3-TTS, Demucs.
- Toujours définir `HF_HUB_DISABLE_XET=1`, `SSL_CERT_FILE=/root/.ccr/ca-bundle.crt` et `REQUESTS_CA_BUNDLE=/root/.ccr/ca-bundle.crt`.

## Environnements Python (créer s'ils manquent)
- Système : `pip install edge-tts faster-whisper librosa numpy scipy fonttools brotli`.
- `/home/user/qtts` (venv) : `pip install qwen-tts`. Garder un venv séparé, car il modifie torch.
- `/home/user/dmx` (venv) : `pip install demucs soundfile torchaudio`. Poids `mdx_extra` : les 4 fichiers `.th` de `akhaliq/Demucs` sur Hugging Face, plus `mdx_extra.yaml` (copié depuis `demucs/remote/`), dans `/home/user/demucs_repo`. Commande : `python -m demucs.separate --repo /home/user/demucs_repo -n mdx_extra --two-stems vocals`.
- Node : `npm install three@0.170.0 @fontsource/fredoka@5.1.0`. Pour les sous-titres, convertir Fredoka woff2 en TTF avec fontTools ; le nom de famille est « Fredoka Light » (en gras).

## Voix
- **Qwen3-TTS VoiceDesign** (1.7B, CPU, environ 5 s de calcul par seconde d'audio). Description validée : « Voix masculine française, jeune homme d'une vingtaine d'années, narrateur d'une histoire mystérieuse sur TikTok. Voix jeune et médium, pas grave, timbre clair et chaleureux, diction naturelle et fluide, débit rapide et captivant, ton intrigué qui fait monter le suspense, aucun accent étranger. » Elle donne une F0 d'environ 130 Hz ; la référence est à environ 123 Hz.
- Ensuite **Qwen3-TTS Base** : `generate_voice_clone(ref_audio=extrait conçu, ref_text=…)` sur chaque phrase. Le timbre reste constant. Compter environ 45 s par phrase.
- Accélérer avec `atempo=1.25`, puis `build_voice.py`, qui mesure les mots avec Whisper et coupe les silences de début et de fin.
- Voix rejetées : edge `fr-FR-RemyMultilingualNeural` (anglicismes), edge `fr-FR-HenriNeural` (« trop robotique », surtout accéléré).
- edge-tts via le proxy : remplacer `certifi.where` par le bundle de `/root/.ccr` et passer `proxy=HTTPS_PROXY`.
- faster-whisper : lui passer un tableau numpy 16 kHz (bug de `av.open` avec un chemin de fichier).

## Sous-titres
- `subs.py` : ASS, un mot à la fois, `\pos(540,1215)`, Fredoka 128, contour 9, petite animation de zoom.
- **Les mots viennent du script**, alignés sur le minutage Whisper avec difflib (fusionner `l` + `'air`, `grand` + `-mère`). Whisper écrit « jeûne », « tâche », « restez », « 3000 » : ne jamais l'afficher tel quel.

## Scène three.js (`templates/scene.html`)
- `renderAt(t)` est déterministe. `timeline.json` donne le début et la durée de chaque plan.
- **Résolution** : `deviceScaleFactor: 2` dans Playwright **et** `?pr=2`, sinon la capture sort en 540×960.
- **Écran entièrement noir** : une géométrie sans normales avec un `MeshStandardMaterial` produit des NaN, et le bloom les étale sur toute l'image. Utiliser `MeshBasicMaterial` pour les éclats et les particules.
- **Personnages assis** : `sitPose` baisse le corps (`y += -2*s + .25`), sinon ils flottent.
- **Caméra dans un objet** (écran gris ou noir uni) : linge, plantes suspendues, couchettes, mannequins. Vérifier avec `one.js`.
- `Object3D.lookAt` prend une cible en **coordonnées du monde**.
- Caméra en vue de dessus (livre, page) : passer un vecteur `up` à `camL` (`[0,0,-1]`), sinon l'image tourne.
- Un texte dessiné sur canvas peut être redessiné à chaque image (soulignement animé : `drawPage(prog)`).
- Bébé et petits personnages : le visage sur la face +z. Allongé : `rotation.x = -π/2` et caméra du côté des pieds.

## Rythme (ce qui a fait passer la vidéo de « chiante » à validée)
- Voix : 4,1 à 4,4 mots par seconde, pauses de 0,06 à 0,1 s, +0,2 s avant les tournants.
- Coupes : `rhythm()` avec CUT = 1,6 s (zoom, angle, impact de zoom sur 0,22 s) et caméra portée légère. Mettre dans `NOCUT` les plans qui ont déjà des sous-plans.
- Un « whoosh » discret à chaque coupe (`coupes.json`).

## Son (`audio.py`)
- Bruitages en numpy : roulement, claquements cadencés par la vitesse, vent, verre, respiration, pages, grincement, levier, battements de cœur au vote.
- Abaisser automatiquement les bruitages et la musique quand la voix parle. Encodage final avec `loudnorm=I=-14:TP=-1.5`.
- `MUSIQUE=ref` (par défaut) utilise `musique_ref.wav` (musique séparée). `MUSIQUE=code` utilise la musique synthétisée (104 BPM, sections, roulement avant le vote).

## Vérifications
- `ffmpeg -vf blackdetect=d=0.03:pix_th=0.06` → 0.
- Planche de revue : `fps=1/2,scale=150:267,tile=11x4`.
- Whisper sur la vidéo finale et comparaison au script, phrase par phrase (ratio difflib < 0,9 → examiner).
- On ne peut pas écouter : le dire, et faire valider la voix et le mixage par l'utilisateur.
