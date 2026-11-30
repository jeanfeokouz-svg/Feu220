# Reprise — vidéo du train (remontage v4)

## Où on en est (30 nov.)
- Dernière version envoyée : `sortie/le-train-v4_*.mp4` (1 min 12, voix 3, sans bandeau, plans élargis).
- Retour de l'utilisateur : **« c'est trop instable »**.

## À faire en premier demain
1. **Stabiliser l'image** dans `scene.html`, fonction `rhythm()` :
   - supprimer ou réduire fortement la caméra portée (`rotateX/Y/Z` avec les sinus) ;
   - réduire ou supprimer le zoom d'impact de 0,22 s à chaque coupe (`cam.fov*=1+0.07*...`) ;
   - envisager moins de coupes (CUT 1,6 s → 2,5 s) et des mouvements de caméra plus lents dans les `SH[...]` ;
   - le balancement du train (`trainAt(...,sway)`) peut aussi jouer.
2. Envoyer **un extrait de 10 s** à valider avant de relancer le rendu complet.
3. Ensuite : rendu (`pipeline_r2.sh` sans regénérer la voix : lancer seulement subs.py, audio_r.py, rendu, encodage).

## Fichiers à savoir
- Voix 3 finale : `voix_qwen/x_*.wav` (sauvegardés dans le dépôt). Prises retenues : 4 = graine 11, 23 = graine 23, 24 = graine 11, les autres graine 7.
- `musique_ref.wav` **n'est pas** dans le dépôt (musique tierce). Si l'environnement est neuf : la regénérer avec Demucs à partir de la vidéo de référence (que l'utilisateur devra renvoyer), ou publier la version sans musique avec le son ajouté sur TikTok.
- Outils à réinstaller si l'environnement est neuf : voir `.claude/skills/tiktok/references/production.md`.
- Statistiques de la partie 1 et script de la partie 2 : `histoires/le-train_partie2.md`.
