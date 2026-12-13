# Atelier SECAM · Atari 2600

Adapter **uniquement les couleurs** d’une cartouche PAL ou NTSC aux huit couleurs SECAM. La ROM conserve sa taille et son rythme. `SECAM60` désigne dans Stella la palette SECAM avec la cadence d’origine des deux jeux pris en charge.

## Premier lancement

**Aucune ROM n’est distribuée.** Placez vos propres fichiers dans `.komla-files/`, puis suivez les [étapes de construction](#reconstruire). Les exemples utilisent `Mogul-Maniac-1983-Amiga.a26` et `Surf-s-Up-1983-Amiga.a26`. Un seul fichier suffit. Le profil est sélectionné par empreinte SHA-256, indépendamment du nom.

## Valider les deux propositions

Ouvrir `out/index.html` dans un navigateur après avoir lancé `review`. La page générée est autonome, sans serveur.

1. Choisir le jeu puis une scène. Comparer l’original, l’original affiché en SECAM et la ROM corrigée. Cliquer sur un pixel pour retrouver son réglage. Les menus proposent les huit couleurs. Un réglage peut concerner plusieurs scènes.
2. Cocher « Valider cette scène » pour chaque image. Un changement de couleur annule les coches du jeu. Exporter le JSON avant de fermer la page, une fois par jeu.
3. Depuis la racine du dépôt, appliquer chaque fichier téléchargé :

```sh
python3 secam.py build .komla-files/Mogul-Maniac-1983-Amiga.a26 ~/Downloads/Mogul-validation.json
python3 secam.py build .komla-files/Surf-s-Up-1983-Amiga.a26 ~/Downloads/Surf-validation.json
```

Dans `out/`, les `.preview.a26` sont les propositions initiales. `build` écrit les versions validées sans `.preview` et un journal JSON des offsets, valeurs avant/après et empreintes. Pour jouer, forcer la palette dans Stella, par exemple :

```sh
stella -format SECAM60 "out/Mogul Maniac [SECAM60].preview.a26"
```

## Reconstruire

Python 3.10+, `curl`, `tar`, `make`, compilateur C++ (testé sur macOS Apple Silicon). `setup.py` télécharge et vérifie l’archive de Stella2014, puis compile une copie locale instrumentée pour la capture. L’interface vidéo de cette copie est réservée à `capture.py`.

```sh
python3 setup.py
python3 secam.py review .komla-files/*.a26
python3 -m unittest -v
```

Les ROM, les captures et le cœur compilé sont locaux et ignorés par Git. La revue remplace `out/index.html`. Les commandes OpenCode `/secam-review` et `/secam-build` acceptent respectivement les chemins des ROM et la paire ROM/JSON.

## Méthode et limites

Le TIA utilise les registres `COLUP0`, `COLUP1`, `COLUPF`, `COLUBK` ($06–$09). En SECAM, seuls les bits 1 à 3 sélectionnent la couleur. Par exemple, `$88` (bleu NTSC) donne `$08` (vert SECAM) ; le remplacer par `$82` sélectionne le bleu. Chaque patch conserve les autres bits, y compris le bit 0. La palette RVB est une représentation d’émulateur.

Les profils sont liés au SHA-256 de chaque dump. Les offsets sont des positions de fichier, y compris pour les deux banques de Surf’s Up. Les propositions privilégient les contrastes utiles : neige blanche, portes rouges et bleues, surfeur jaune sur mer bleue ou cyan. Les lettres de Mogul Maniac utilisent aussi des octets de programme comme couleurs : le patch laisse ces lectures intactes.

Chaque scénario rejoue les mêmes entrées depuis le démarrage. Des exécutions supplémentaires décalent les couleurs par groupe pour identifier les pixels touchés. Le navigateur utilise ces masques pour simuler les retouches. `build` rejoue la ROM modifiée, compare chaque pixel SECAM à la prédiction, vérifie les lignes de chaque image et l’identité de la revue. Les effets non linéaires peuvent faire échouer cette vérification. La couverture se limite aux scènes capturées ; « Toutes les zones » signale les groupes non observés.

## Ajouter une cartouche

1. `python3 secam.py inspect chemin/jeu.a26` donne l’empreinte, la cadence et des pistes `LDA #… / STA COLU…`. La cadence seule ne distingue pas PAL60 de NTSC. Confirmer la palette source avec la documentation de la version.
2. Vérifier au désassemblage les écritures TIA, remonter aux constantes ou tables, exclure les données partagées avec la logique. Dans `profiles.py`, ajouter un profil à `PROFILES` avec `standard="PAL"` ou `"NTSC"`. `group` prend une valeur cible paire de 0 à 14 et des offsets ou intervalles inclusifs d’un même indice. `gradient` sépare une table par indice. `shots` associe numéros d’image (dès 1) et libellés ; `keys` contient `[début, fin, bouton]` inclusifs (libretro : feu 0, reset 3, haut/bas/gauche/droite 4 à 7).
3. Relancer `review`, inspecter les écrans et tester les situations de jeu. Le test PAL utilise une petite ROM synthétique à 312 lignes. Les deux exemples commerciaux sont NTSC.

## Références

- [Tables TIA NTSC, PAL et SECAM](https://www.qotile.net/minidig/docs/tia_color.html) : 128, 104 et 8 couleurs distinctes.
- [Stella, PaletteHandler.cxx](https://github.com/stella-emu/stella/blob/b0778f7237c22c6beadfbbdaa306cafd5ae1e265/src/common/PaletteHandler.cxx) : `palettes.json` reprend les entrées paires des tables standard actives, avant réglages d’affichage, huit premières pour SECAM. © Bradford W. Mott, Stephen Anthony et l’équipe Stella, [GPL v2](https://github.com/stella-emu/stella/blob/b0778f7237c22c6beadfbbdaa306cafd5ae1e265/License.txt).
- [Stella, formats d’affichage](https://github.com/stella-emu/stella/blob/master/src/emucore/Console.cxx) et [identification des cartouches](https://github.com/stella-emu/stella/blob/master/src/emucore/DefProps.hxx).
- [Stella2014-libretro, version du moteur de capture](https://github.com/libretro/stella2014-libretro/tree/7d1361e407e63f29e52892655069e5fb4096e691).
