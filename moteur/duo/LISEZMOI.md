# Duo Gustave & Pimousse (validé par Maréva le 17 déc. 2026)
Modèle : `videos/case14_gustave_pimousse.mp4`, script `cases/case14/script.json`, fiche `personnages.png`.

## Caractères (donnés par Maréva le 17 déc. 2026, ne pas changer)
### Gustave (chat noir, yeux jaunes)
- Très sûr de lui, très « miaou », pense toujours avoir raison, vantard, râleur, déteste qu'on lui coupe la parole.
- Aime l'argent, aime mener (le leader du duo), très galant (surtout avec Pimousse).
- Vicieux et coquin, très taquin, adore faire des bêtises, des blagues, provoquer, et finit dans des situations absurdes.
- Plein de surprises, mais mystérieux (il laisse entendre qu'il en sait plus qu'il ne dit).
- Énergique, impulsif, très sarcastique ; agit avant de réfléchir ; déteste s'ennuyer.
- Parfois arrogant, immature et maladroit, mais intelligent, créatif et débrouillard.
- Derrière l'insolence : très attachant et profondément loyal envers ses proches (un petit moment tendre de temps en temps).
- VOIX : il ne crie JAMAIS (demande de Maréva). Son énergie passe par ce qu'il dit, ses gestes et ses gags, pas par le volume. Répliques finies par « . » ou « … ». 1 à 3 « Miaou. » par vidéo.
### Pimousse (petite souris gris lilas, oreilles géantes, ~60 % de la taille de Gustave)
- Voit toujours le bon côté des choses : douce, optimiste, très gentille, affectueuse, enthousiaste, empathique.
- Naïve, sensible, innocente ; toujours prête à aider ; évite les conflits et cherche à faire plaisir.
- Mais étonnamment courageuse et déterminée quand il faut protéger ceux qu'elle aime (bon ressort pour les histoires d'horreur).
- Elle reste la curieuse du duo : elle vérifie dans son livre et donne les vrais faits, avec gentillesse ; ses vérités gênantes sur Gustave sont innocentes, jamais méchantes.
- Noël : `PI(...)` bonnet et cape framboise, grelot. Horreur : `PI(..., tenue='horreur')`.
### Le duo
Gustave mène et fait des bêtises, Pimousse le suit avec enthousiasme, le recadre en douceur et le rassure quand il a peur. Ils se coupent la parole, se taquinent, mais on sent qu'ils s'adorent.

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
Voix choisie par Maréva le 18 déc. (« voix 15, posé et taquin ») : voix naturelle de jeune homme, hauteur médiane ~120-170 Hz, débit calme, jamais modifiée après coup (pas de changement de hauteur : effet robot). Si une réplique sonne criée ou plus forte que les autres, la refaire.
