# Recette d'écriture (tirée de la vidéo de référence validée)

## Structure en 6 temps
1. **Un monde avec une règle étrange, dès la première phrase.** « Dans ce train, personne n'est descendu depuis quarante ans. »
2. **Le narrateur est le héros**, à la première personne, avec de petits détails sensoriels (odeur, bruit, chaleur).
3. **Il enfreint la règle par accident**, avec un moment d'action (une vitre explose, une branche casse)… et rien ne se passe.
4. **Il trouve des indices** et en tire une conclusion (objet intact, registre, photo, geste d'un personnage).
5. **Le moment de la décision → le VOTE A/B.** C'est ici que l'histoire s'arrête dans la vidéo principale.
6. **Deux fins**, chacune avec son propre retournement. La règle avait raison dans l'une et tort dans l'autre, mais pas pour la raison attendue. Aucune n'est « la bonne ». Chacune coûte quelque chose. La dernière phrase répond à la première.

## Contraintes
- Partie principale : environ 330 mots (2 min de texte, 1 min 30 environ une fois la voix accélérée). Fins : environ 140 mots.
- Phrases courtes. Une idée par plan. Un plan de 2 à 4 s.
- Chiffres écrits en toutes lettres pour la synthèse vocale (« vingt-trois heures douze »).
- Toujours des scènes avec des personnages (pas que des écrans ou des tableaux de bord).
- Indices plantés à l'avance, dans un tableau (moment, indice, ce qu'il veut dire).
- Rien dans la partie principale ne doit pousser vers A ou B.

## Format de fichier (`histoires/<nom>.md`)
- La vérité (ce que le spectateur découvre), les indices, les personnages (signe distinctif de chacun).
- `## PARTIE PRINCIPALE` : tableau `| # | Voix off (le héros) | Visuel |`. Le dernier plan est l'écran de vote, sans voix.
- `## FIN A — …` et `## FIN B — …` : même tableau, avec les numéros A1…, B1….
- Notes de production : durée, musique, bruitages.

`templates/voix_*.py` lit ce tableau (regex `^\| (\d+) \| voix \| visuel \|$`).

## Ce que l'utilisateur a rejeté (à éviter)
- Trop de personnages ou de votes (5 épisodes avec 5 votes : « trop compliqué »).
- Une histoire uniquement morale, sans action (« c'est nul, plus d'action »).
- Le dilemme du tramway pur. Il marche en commentaires, mais il est déjà vu.
