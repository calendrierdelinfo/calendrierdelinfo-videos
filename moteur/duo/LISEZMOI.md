# Duo Gustave & Pimousse (validé par Maréva le 17 déc. 2026)
Modèle : `videos/case14_gustave_pimousse.mp4`, script `cases/case14/script.json`, fiche `personnages.png`.

## Caractères (ne pas changer)
- **Gustave** (chat noir, yeux jaunes) : très sûr de lui, très « miaou », vantard, ironique, râleur. Il exagère tout et déteste qu'on lui coupe la parole. **Il ne crie JAMAIS** (demande de Maréva) : voix posée, nonchalante, humour pince-sans-rire. Ses répliques finissent par « . » ou « … », pas par « ! ». 1 à 3 « Miaou. » par vidéo.
- **Pimousse** (petite souris gris lilas, oreilles géantes, d'après les planches de Maréva ; environ 60 % de la taille de Gustave, toujours plus petite que lui) : curieuse, précise, un peu naïve. Elle vérifie dans son livre, finit les phrases des autres, lâche des vérités gênantes et rétablit toujours les vrais faits.
  - Noël : `PI(...)`, bonnet et cape framboise à fourrure blanche, noeud et grelot.
  - Horreur : `PI(..., tenue='horreur')`, grand chapeau de sorcière et cape déchirée, noeud violet à tête de mort, air blasé.
- L'ancienne Biscotte (biscotte.py) n'est PLUS utilisée : le fichier reste seulement pour ses couleurs et outils.

## Fabriquer un épisode
1. Copier `moteur/duo/` dans un dossier de travail. `pip install --break-system-packages cairocffi numpy pillow` ; police Lilita One dans ~/.fonts.
2. `script.json` : liste de `[qui ("G"/"B"), texte affiché, texte pour la voix ou null, silence avant en s (négatif = coupe la parole)]`.
3. Voix (venv q : torch+torchaudio CPU, puis qwen-tts soundfile faster-whisper) avec `export MALLOC_ARENA_MAX=1` :
   `voix_gen.py script.json rep 0` puis `voix_tri.py script.json rep` ; refaire avec 1 puis 2 pour les répliques manquantes ; finir par `voix_tri.py script.json rep final`. JAMAIS voix_gen et voix_tri en même temps (mémoire). ~6 min par passe. Un mot étranger s'écrit phonétiquement dans le 3e champ (« Rékiavik »).
4. `assemble.py` (venv q, il faut aussi librosa) -> voix.wav + lines.json (mots calés).
5. `film.py` : réécrire les scènes sc*, la liste SC, HARD, titles() et les bruitages de music() pour l'histoire du jour. Garder actor/G/B, sous-titres (or = Gustave, rose = Pimousse), transitions, paillettes, musique.
6. `planche.py t1 t2 …` -> pl0.png… À REGARDER.
7. `film.py music`, `film.py part 0 M a.mp4` et `part M 99999 b.mp4` en parallèle, concat, puis `loudnorm=I=-14:TP=-1.5` (~1 min 30).

## Expressions
GN : calm joy happy surprised smug angry. GH (horreur) : calm worried scared mysterious. PI : calm happy surprised doubt shy angry ; wing 0..1 = pattes levées ; book=True = lit ; tenue='noel'|'horreur'. Même échelle s que Gustave en plan large ; s=11.5 pour un gros plan seule.

## Jours horreur : pixel art
`pixel_duo.py` : `pixelise(dessine)` rend une scène cairo 1080x1920 en vrai pixel art (palette HORREUR). Gustave = GH, Pimousse = PI(tenue='horreur'). Voir `personnages_horreur.png`. Textes en police pixel (moteur/fonts).

## Contrôle de la voix de Gustave
Hauteur médiane ~200-270 Hz, débit calme. Si une réplique sonne criée ou plus forte que les autres, la refaire.
