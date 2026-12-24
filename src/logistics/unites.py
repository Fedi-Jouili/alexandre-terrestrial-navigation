"""Unités en marche de l'armée et leur rythme de marche (km par jour), chacune avec sa source.

Le « véhicule » des réseaux expérimentaux (nœud NetVehicle) est une colonne en marche : son rythme stocké dans Neo4j
est 30 km/j, la référence d'ORBIS pour une troupe en marche. Les autres unités en changent le rythme, jamais les
autonomies (eau, vivres), qui restent celles lues dans le graphe.

Sources :
- ORBIS (Scheidel 2015, références du projet) : 30 km/j pour les marcheurs, « armies on the march » comprises ;
  20 km/j pour des porteurs ou des mulets lourdement chargés ; 12 km/j pour des chars à bœufs (mêmes préréglages que
  src/retro/alexandre.py) ;
- cavalerie : Plutarque, Vie d'Alexandre 42 (trad. Perrin, 1919), observation vérifiée A112 : « in eleven days he rode
  thirty-three hundred furlongs » (poursuite de Darius, 330 av. J.-C.), soit 3 300 stades en 11 jours ; longueur du
  stade selon la métrologie du projet (600 pieds, pied attique à éginétique : 177,4 à 199,8 m), d'où 53 à 60 km/j.
  La borne basse est retenue. C'est une marche forcée exceptionnelle (« most of his horsemen gave out ») : un plafond
  pour la cavalerie, pas un rythme soutenable.
"""
from __future__ import annotations

from src.geodata.metrologie import STADE_PRINCIPAL

POURSUITE_STADES, POURSUITE_JOURS = 3300, 11          # Plut. Alex. 42 (observation vérifiée A112)
CAVALERIE_KMJ = tuple(round(POURSUITE_STADES * m / 1000 / POURSUITE_JOURS, 1) for m in STADE_PRINCIPAL)  # (53,2 ; 59,9)

# clé → (libellé, km/j, source courte)
UNITES = {
    "armee": ("Armée en marche (au pas de l'infanterie)", 30.0,
              "ORBIS (Scheidel 2015) : 30 km/j, armées en marche comprises ; valeur stockée dans le graphe"),
    "chargee": ("Armée chargée (bagages, bêtes de somme)", 20.0,
                "ORBIS (Scheidel 2015) : 20 km/j, porteurs ou mulets lourdement chargés"),
    "convoi": ("Convoi lourd (chariots à bœufs)", 12.0, "ORBIS (Scheidel 2015) : 12 km/j, chars à bœufs"),
    "cavalerie": ("Cavalerie en poursuite (marche forcée)", float(round(CAVALERIE_KMJ[0])),
                  f"Plutarque, Alex. 42 : 3 300 stades en 11 jours, soit {CAVALERIE_KMJ[0]:.0f} à {CAVALERIE_KMJ[1]:.0f} "
                  "km/j selon la longueur du stade ; borne basse retenue (marche exceptionnelle)"),
}


def libelle(cle: str) -> str:
    nom, kmj, _ = UNITES[cle]
    return f"{nom} · {kmj:.0f} km/j"


def rythme(cle: str) -> float:
    return UNITES[cle][1]


def source(cle: str) -> str:
    return UNITES[cle][2]
