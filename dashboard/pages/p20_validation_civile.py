"""Annexe : validation du solveur géographique sur des trajets civils (protocole confirmatoire gelé, résultats inchangés)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from dashboard.components import layout as L  # noqa: E402
from dashboard.components.civil import afficher  # noqa: E402
from dashboard.services import cartographie as K  # noqa: E402

L.page_header("Validation du solveur sur des trajets civils",
              "Annexe : l'étude confirmatoire qui a validé le solveur géographique avant son emploi sur les tronçons "
              "d'Alexandre", natures=("confirmatoire",),
              question="Le solveur donne-t-il des résultats exacts et reproductibles sur une géographie réelle ?")
L.reading("Cette page n'est pas nécessaire pour comprendre les choix d'Alexandre. Elle conserve l'étude qui a servi à "
          "**valider le solveur** sur la géographie réelle, avec un protocole gelé avant les calculs : quatre trajets de "
          "caravane (Sardes → Suse, Suse → Persépolis, Éphèse → Sardes et un cas oriental exploratoire), quatre mois de "
          "départ et seize réglages. Les mêmes données Neo4j et le même solveur exact calculent ensuite le transport de "
          "l'armée d'Alexandre (page « Cartographie », premier onglet, et page « Les choix d'Alexandre »).",
          title="Pourquoi cette annexe")
afficher(K.historique()[0])
