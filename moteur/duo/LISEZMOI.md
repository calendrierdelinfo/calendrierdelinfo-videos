# Duo Gustave & Biscotte (validé par Maréva le 17 déc. 2026)
Modèle : `videos/case14_duo_chat_de_noel.mp4`, script `cases/case14/script.json`, fiche `personnages.png`.

## Caractères (ne pas changer)
- **Gustave** (chat noir, yeux jaunes) : très sûr de lui, très « miaou », vantard, théâtral, râleur. Il exagère tout et déteste qu'on lui coupe la parole. 1 à 3 « Miaou ! » par vidéo.
- **Biscotte** (petite souris, oreilles géantes, lunettes énormes, tache lilas, boucle d'oreille étoile, debout sur sa pile de livres) : curieuse, précise, un peu naïve. Elle vérifie dans son livre, finit les phrases des autres, lâche des vérités gênantes. Elle rétablit toujours la vérité quand Gustave exagère.

## Fabriquer un épisode
1. Copier `moteur/duo/` dans un dossier de travail. `pip install --break-system-packages cairocffi numpy pillow` ; police Lilita One dans ~/.fonts.
2. `script.json` : liste de `[qui ("G"/"B"), texte affiché, texte pour la voix ou null, silence avant en s (négatif = coupe la parole)]`.
3. Voix (venv q : torch+torchaudio CPU, puis qwen-tts soundfile faster-whisper) avec `export MALLOC_ARENA_MAX=1` :
   `voix_gen.py script.json rep 0` puis `voix_tri.py script.json rep` ; refaire avec 1 puis 2 pour les répliques manquantes ; finir par `voix_tri.py script.json rep final`. JAMAIS voix_gen et voix_tri en même temps (mémoire). ~6 min par passe. Un mot étranger s'écrit phonétiquement dans le 3e champ (« Rékiavik »).
4. `assemble.py` (venv q, il faut aussi librosa) -> voix.wav + lines.json (mots calés).
5. `film.py` : réécrire les scènes sc*, la liste SC, HARD, titles() et les bruitages de music() pour l'histoire du jour. Garder actor/G/B, sous-titres (or = Gustave, rose = Biscotte), transitions, paillettes, musique.
6. `planche.py t1 t2 …` -> pl0.png… À REGARDER.
7. `film.py music`, `film.py part 0 M a.mp4` et `part M 99999 b.mp4` en parallèle, concat, puis `loudnorm=I=-14:TP=-1.5` (~1 min 30).

## Expressions
GN : calm joy happy surprised smug angry. GH (horreur) : calm worried scared mysterious. BI : calm happy surprised doubt shy ; wing 0..1 = bras levés ; book=True = lit ; pile=False = sans livres (gros plan) ; hat='bougie' = version horreur.

## Jours horreur : pixel art
`pixel_duo.py` : `pixelise(dessine)` rend une scène cairo 1080x1920 en vrai pixel art (palette HORREUR). Gustave = GH, Biscotte = BI(hat='bougie'). Voir `personnages_horreur.png`. Textes en police pixel (moteur/fonts).
