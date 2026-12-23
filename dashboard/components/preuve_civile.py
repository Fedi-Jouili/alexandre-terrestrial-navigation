"""Détail à la demande, indépendant de la carte et du formulaire de résolution."""
from __future__ import annotations

import logging

import streamlit as st

from dashboard.services import graph
from dashboard.services.provenance_civile import PreuveInvalide, provenance
from src.logistics.model import MOIS_FR


def nombre(valeur, decimales=2):
    return f"{valeur:.{decimales}f}".replace(".", ",")


@st.fragment
def afficher_preuve(vues, tableau):
    admissibles = {tag: v for tag, v in zip("AB", vues) if v["choix"]}
    if not admissibles or not st.toggle("Expliquer le coût d’une étape", key="preuve_civile"):
        return
    options = [(tag, i) for tag, v in admissibles.items() for i in range(len(v["choix"]["arcs"]))]

    def nom(option):
        tag, i = option
        v = admissibles[tag]
        p = v["choix"]
        return f"{tag} · {v['code']} · étape {i + 1} · {p['arcs'][i]} · départ J{p['departs'][i]}"

    tag, i = st.selectbox("Étape du parcours retenu", options, format_func=nom,
                          key="etape_civile_detail")
    vue = admissibles[tag]
    direct = "segments" in vue["choix"]
    try:
        detail = provenance(vue, graph.client() if direct else None)
    except PreuveInvalide as exc:
        st.warning(f"Détail indisponible. {exc}")
        return
    except Exception as exc:
        # Ne divulguer ni la configuration de connexion ni le texte d'une exception réseau.
        logging.getLogger(__name__).warning("Provenance civile indisponible (%s)", type(exc).__name__)
        st.warning("Détail indisponible. Vérifier la connexion et les archives de cette version.")
        return

    a = detail[i]
    st.text(f"{a['origine']} → {a['destination']} · {a['de']} → {a['vers']}")
    st.caption(("Étapes et climat lus dans Neo4j" if direct else "Étapes et climat extraits des entrées archivées")
               + f" · Profils du graphe fin {vue['code']} · Gel {vue['param']['gel'][:12]}…")
    if a["heures_absentes"]:
        st.caption("Heures absentes de Neo4j pour cette étape. Durée horaire reconstituée à partir des "
                   "profils archivés du même gel et contrôlée contre les jours enregistrés.")
    st.write(f"Départ J{a['depart']} après {a['attente']} j d’attente · arrivée J{a['arrivee']} · "
             f"{a['duree']} j de marche · {nombre(a['exposition']/100)} j d’exposition.")
    st.write(f"**Marche.** {nombre(a['heures'], 4)} h ÷ 7 h/j = {nombre(a['heures']/7, 4)} j, "
             f"soit une durée nominale de {a['jours']} j après arrondi au plus proche, avec un minimum d’un jour.")
    st.write(f"**Neige au départ en {MOIS_FR[a['mois']-1]}.** POWER · {a['cell']} · "
             f"{nombre(a['neige'], 4)} mm/j pour un seuil de {nombre(vue['seuil'])} mm/j. "
             f"Altitude maximale {a['alt']} m, seuil du col {vue['col']} m. "
             f"Passage ouvert. Vitesse × {nombre(a['vitesse'])}, durée arrondie au jour supérieur.")
    st.write(f"**Exposition.** {a['duree']} j × {nombre(100*a['sec'], 4)} % de longueur en climat sec "
             f"(WorldClim) = {nombre(a['exposition']/100)} j après arrondi au centième. "
             "L’attente ne contribue pas à l’exposition.")
    st.caption("Chaque durée de segment est le temps à pied divisé par 0,75 puis par le facteur de voie, "
               "augmenté du temps de gué. Le calcul utilise les valeurs avant arrondi d’affichage.")
    tableau(f"{tag} · Étape {i + 1} · Segments dans l’ordre du parcours",
            ("Ordre", "Identifiant", "km", "À pied (h)", "Facteur de voie", "Gué (h)", "Total (h)"),
            [(j, x["uid"], nombre(x["km"], 3), nombre(x["pied"], 4), nombre(x["phi"]),
              nombre(x["gue"]), nombre(x["heures"], 4)) for j, x in enumerate(a["segments"], 1)],
            largeur_min=39)
    tableau("Origine et statut des segments",
            ("Ordre", "Identifiant", "Origine", "Destination", "Classe", "Statut", "Source"),
            [(j, x["uid"], x["de"], x["vers"], x["classe"], x["statut"], x["source"])
             for j, x in enumerate(a["segments"], 1)], largeur_min=55)
    p = vue["choix"]
    st.caption(f"Les {len(detail)} étapes du trajet {tag} retrouvent l’arrivée J{p['T']}, "
               f"{p['attente']} j d’attente et {nombre(p['E']/100)} j d’exposition.")
