"""Réseau géographique et scénarios de transport CIVIL dans l'espace historique de la campagne d'Alexandre.

Volet distinct des réseaux abstraits (src/logistics/networks.py) et des données historiques (src/maps) :
- relief.py   : modèle numérique de terrain GMTED2010, surface de coût (fonction de Tobler), corridors de moindre coût ;
- reseau.py   : lieux attestés (Pleiades), liaisons documentées (Barrington Atlas via AWMC), connexions Pleiades,
                corridors hypothétiques ; graphe d'étapes pour les modèles ;
- modele.py   : adaptation aux modèles M1–M3 existants (étiquetage, PLNE, ε-contrainte), Dijkstra en temps continu.

Toute liaison porte sa classe (documentée, attestée à période incertaine, hypothétique) ; toute valeur porte son statut
(attestée, observée moderne, estimée, hypothèse). Les résultats décrivent des scénarios civils sous hypothèses : ils ne
prouvent rien sur les déplacements réels d'Alexandre.
"""
