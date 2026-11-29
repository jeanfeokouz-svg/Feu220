# Skills vidéo « en code » (sans IA générative)

Skills de tiers, copiés tels quels depuis GitHub. Chaque dossier garde son SKILL.md d'origine.
Les scripts de vérification partagés (`probe-mp4.sh`, `seek-shot.sh`, `contact-sheet.sh`) sont dans `.claude/scripts/`.

| Skill | Usage | Source | Licence |
|---|---|---|---|
| short-form-video, caption-animation | Shorts / Reels / TikTok, hooks, sous-titres animés | iart-ai/tiktok-video-skills | MIT |
| javascript-animation, soundtrack | Chaque image dessinée en JS (canvas), musique synthétisée en code | iart-ai/javascript-animation-skills | MIT |
| kinetic-typography | Texte animé | iart-ai/kinetic-typography-skills | MIT |
| explainer-video, whiteboard-animation, diagram-animation, isometric-animation | Vidéos explicatives | iart-ai/explainer-video-skills | MIT |
| ad-creative-video, launch-video | Pubs et lancements produit | iart-ai/ad-video-skills | MIT |
| cartoon-3d-short | Histoire courte cartoon 2D dans un monde 3D (three.js + Remotion), vertical 9:16 | mromidev/claude-animated-shorts | MIT |
| anything2explainer | Explainer long 16:9 (Remotion), très lourd (plusieurs agents, ~2 h) | Vincentwei1021/anything2explainer | **PolyForm Noncommercial** : usage commercial interdit sans l'accord de l'auteur |

| tiktok | Notre pipeline complet : histoire interactive → vidéo TikTok en code (three.js), voix Qwen3-TTS, musique, sous-titres, vote A/B | maison | — |

Notes
- `cartoon-3d-short` : les images de référence d'une chaîne tierce n'ont volontairement pas été copiées (`references/frames`, `sheets`, `reports`). Le SKILL.md y fait référence, ignore ces renvois.
- `anything2explainer` : horizontal uniquement (pas de 9:16) et licence non commerciale.
- Skills non revus ligne par ligne au-delà d'un contrôle de motifs suspects (aucun trouvé). Relis un skill avant de lui faire exécuter des scripts.
