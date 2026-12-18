# Mise en page du poster pour Canva

Version de référence : `poster/poster.pdf` (compilée depuis `poster.tex`). Ce fichier permet de reproduire ou
d'ajuster la mise en page dans Canva avec **les mêmes contenus et les mêmes chiffres**.

## Format
* A1 paysage : **841 × 594 mm** (Canva : « Taille personnalisée », 841 × 594 mm).
* Marges extérieures : 10 mm ; espacement entre colonnes : 10 mm ; entre blocs : 8 mm ; coins arrondis discrets.
* Trois colonnes : gauche **28 %**, centre **42 %**, droite **30 %** de la largeur utile.

## Palette
| Rôle | Couleur |
|---|---|
| Bandeau titre, titres de blocs | Bleu nuit `#142C3D` |
| Filets, sous-titre, étiquettes de nature des figures `[historique]` / `[synthétique]` | Or antique `#B39457` |
| Fond général | Beige parchemin `#F5F0E6` |
| Accent « profit », encadré « ce que nous ne présupposons pas », volet expérimental | Vert `#346B5B` |
| Accent « difficulté », tracé narratif de la carte | Rouge brique `#973E35` |
Corps des blocs : fond blanc, texte noir.

## Typographie (lisibilité à 2–3 m)
* Version LaTeX : corps **17 pt** (sur A1, équivalent du 25 pt usuel d'un poster A0), police Latin Modern.
* Titre « ALEXANDRE LE GRAND » : 84 pt, gras, beige parchemin sur bleu nuit. Sous-titre « Le conquérant optimal ? » :
  46 pt, or. Titres de blocs : ~30 pt. Corps : 17–20 pt ; légendes : ≥ 14 pt.
* Dans Canva, une police sans empattement pour le corps est possible ; garder une police à empattement pour le titre.

## Contenu par colonne (texte exact : voir `poster.tex`)
* **Gauche** : Contexte historique · Problématique et objectifs (+ encadré vert « ce que nous ne présupposons pas ») ·
  Les trois critères (P, D, C) · Sources des données · Méthodologie `assets/methodology_diagram.png`.
* **Centre** : Carte des épisodes documentés `assets/map_documented_episodes.png` (pleine largeur) · Modèle : graphe
  pondéré abstrait `assets/abstract_weighted_graph.png` (46 % de la largeur) à gauche, formulation (objectifs, flot,
  MTZ) à droite · Concepts de recherche opérationnelle (4 puces, dont la validation sur le graphe fictif).
* **Droite** : Comparaison des algorithmes (tableau) · Front de Pareto `assets/pareto_projections.png` · Sensibilité
  `assets/robustness_vs_uncertainty.png` · Conclusion et limites.

## Règles impératives
* Chaque figure garde son étiquette de nature : **[historique]** ou **[expérimental, synthétique]**.
* N'utiliser **que** les images du dossier `assets/` (figures réelles des notebooks) ; aucune image générée par IA,
  aucune carte non vérifiée.
* Les chiffres doivent être ceux de `results/key_numbers.json` (déjà reportés dans `poster.tex`) ; après toute
  modification des résultats, relancer `python tools/build_poster.py` plutôt que de corriger un chiffre à la main.
* Les équations peuvent être importées en image depuis `poster.pdf` (découpe) pour éviter les erreurs de saisie.
