import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L, theme  # noqa: E402
from dashboard.services import data as D, logistics as S  # noqa: E402
from src.logistics import model as lm  # noqa: E402

L.page_header("Valeur ajoutée du couplage et validation des modèles",
              "Expérience A/B/C (protocole figé), mise à jour dynamique dans Neo4j, exemples calculés à la main et banc "
              "d'essai complémentaire — réseaux abstraits", natures=("demonstration", "confirmatoire"), question="validation")

try:
    S_ = D.json_file("final_summary")
    abc = D.csv("final_abc", required=("reseau", "mois", "B_egal_C", "donnees_B_egales_C", "A_faisable_annonce"))
    banc = D.csv("final_banc", required=("n", "faisable", "accord_etiq_plne", "ms_etiquetage", "ms_plne"))
    dep = D.csv("final_depots", required=("K", "faisable", "dualite_forte", "grand_M_egal_enumeration"))
    ex = D.json_file("v3_manuels")
except D.DataUnavailable as e:
    L.unavailable("Résultats de validation", e)
    st.stop()

A, Bc = S_["abc"], S_["banc"]
st.markdown("#### 1. Expérience A/B/C : ce que le graphe apporte à la décision")
L.md_table([dict(configuration="A", **{"le solveur reçoit": "topologie, distances, colonne en marche (rythme), ressources ; SANS contraintes saisonnières"},
                 source="fichiers JSON"),
            dict(configuration="B", **{"le solveur reçoit": "toutes les informations"}, source="fichiers JSON"),
            dict(configuration="C", **{"le solveur reçoit": "toutes les informations"}, source="Neo4j (Cypher)")])
c = st.columns(4)
L.kpi(c[0], f"{A['solutions_B_egales_C']}/{A['cas']}", "cas où B et C donnent la même solution (même solveur, mêmes données)")
L.kpi(c[1], f"{A['A_irrealisables']}/{A['A_faisables_annonces']}", "plans A irréalisables une fois rejoués sous les vraies contraintes")
L.kpi(c[2], f"{A['A_violations_total']}", "arcs fermés empruntés par les plans A")
L.kpi(c[3], f"{A['extraction_s_cypher_mediane'] * 1000:.0f} contre {A['extraction_s_fichiers_mediane'] * 1000:.0f} ms",
      "extraction médiane : Cypher contre fichier")
pm = pd.DataFrame(A["A_irrealisables_par_mois"])
xs = [lm.MOIS_FR[m - 1] for m in pm.mois]
perm_ = pm.get("dont_fermeture_permanente", pd.Series(0, index=pm.index))
fig = go.Figure([go.Bar(x=xs, y=perm_ / pm.cas, marker_color=theme.GRIS, name="fermeture permanente (NET-INCOMPATIBLE)"),
                 go.Bar(x=xs, y=(pm.irrealisables - perm_) / pm.cas, marker_color=theme.BRIQUE, name="contraintes saisonnières",
                        text=[f"{i}/{n}" for i, n in zip(pm.irrealisables, pm.cas)], textposition="outside")])
fig.update_layout(barmode="stack", height=300, yaxis=dict(title="part des plans A irréalisables", range=[0, 1.1]),
                  margin=dict(t=10), legend=dict(orientation="h", y=-0.2))
st.plotly_chart(fig, width="stretch")
hp = A.get("A_irrealisables_hors_fermeture_permanente_par_mois", {})
perm = sum(r.get("dont_fermeture_permanente", 0) for r in A["A_irrealisables_par_mois"])
L.reading(
    f"**Effet de l'information (A contre B)** : sans les contraintes saisonnières du graphe, {A['A_irrealisables']} plans sur "
    f"{A['A_faisables_annonces']} annoncés faisables sont en réalité irréalisables (retard maximal {A['A_retard_max']} jours). "
    f"{perm} d'entre eux viennent de NET-INCOMPATIBLE, dont la fermeture permanente est elle aussi ignorée par A (un plan "
    f"par mois) ; les autres partent tous en janvier ({hp.get('1', '?')}), aucun en avril, juillet ou octobre. "
    "**Effet du support (B contre C)** : avec les mêmes informations, Neo4j donne exactement les "
    f"mêmes données et les mêmes solutions ({A['solutions_B_egales_C']}/{A['cas']}) ; il ne change pas l'optimum et "
    "l'extraction est plus lente. Son apport est ailleurs : contraintes typées et reliées aux arcs et à la colonne en marche, "
    "provenance interrogeable, mise à jour sans modifier le code.", title="Lecture")
L.limits("Neo4j n'est pas un solveur : il fournit des données. Les configurations A, B et C utilisent le même solveur. "
         "Protocole figé avant le calcul (empreinte SHA-256 vérifiée). "
         f"Contrôle PLNE sur B : {A['etiquetage_egal_plne']} accords sur {A['plne_conclus']} cas conclus "
         f"({A['plne_optimal']} optimums, {A['plne_infaisable_prouve']} infaisabilités prouvées) ; "
         f"{A['plne_limite_atteinte']} cas non conclus dans la limite de 120 s, rapportés tels quels.")

st.markdown("#### 2. Mise à jour dynamique dans Neo4j (réseau isolé NET-DYN)")
dy = S_["dynamique"]
L.md_table([dict(étape=e, arrivée=f"jour {a}", itinéraire=" → ".join(arcs)) for e, a, arcs in dy["arrivees"]])
NOMS_CTRL = {"1_modification_enregistree": "modification enregistrée", "2_cypher_recupere": "Cypher la récupère",
             "3_modele_recoit": "le modèle la reçoit", "4_solveur_applique": "le solveur l'applique",
             "5_resultat_recalcule": "résultat recalculé", "7_provenance": "provenance enregistrée", "restauration": "restauration"}
st.caption("Contrôles : " + ", ".join(f"{NOMS_CTRL.get(k, k)} {'✔' if v else '✘'}" for k, v in dy["controles"].items()))
if L.exploring():
    b1, b2 = st.columns(2)
    if b1.button("Ajouter la fermeture de d1 dans Neo4j"):
        st.success(f"Fermeture ajoutée ; version du réseau : {S.modifier_dynamique(True)['version']}. Ouvrir la page "
                   "« Aide à la décision », réseau NET-DYN : l'itinéraire change.")
    if b2.button("Restaurer NET-DYN"):
        st.success(f"Restauré ; version : {S.modifier_dynamique(False)['version']}.")
else:
    st.caption("Démonstration en direct : en mode Exploration (barre latérale), deux boutons écrivent puis retirent une "
               "fermeture de l'arc d1 dans Neo4j ; la version du réseau compte les écritures (elle augmente aussi à la "
               "restauration).")

st.markdown("#### 3. Exemples calculés à la main (NET-SIMPLE, un arc enneigé, NET-RESSOURCES)")
m3 = ex["M3"]
L.md_table([
    dict(exemple="1. M1 : plus court chemin sous ressources (NET-SIMPLE)", calcul_manuel="(6 ; 2) par A, (7 ; 1) par B",
         solveurs=" ; ".join(f"({a} ; {b})" for a, b in ex["M1"]["front_etiquetage"]), accord="oui" if ex["M1"]["accord_front"] else "NON"),
    dict(exemple="2. M1 avec fenêtre saisonnière (attente) : un arc de 120 km enneigé pendant le premier mois (s = 0,1)",
         calcul_manuel="40 j sans attente (10 j sans vivres : infaisable) ; jour 34 après 30 j d'attente",
         solveurs=f"jour {ex['M2']['etiquetage']['arrivee']}", accord="oui" if ex["M2"]["accord"] else "NON"),
    dict(exemple="3. M2 : PL des dépôts et dual (NET-RESSOURCES)", calcul_manuel="11 250 jour·km ; duaux 300/750/750/750",
         solveurs=f"{L.fr(m3['glop']['cout'], 0)} ; dual {L.fr(m3['dual_explicite']['dual'], 0)}", accord="oui" if m3["accord"] else "NON"),
    dict(exemple="3 bis. M3 : PLNE à grand M (NET-RESSOURCES)", calcul_manuel="0 dépôt infaisable ; 1 → 15 750 ; 2 → 11 250",
         solveurs=" ; ".join(f"{x['max_depots']} → {L.fr(x['cout'], 0)}" if x["faisable"] else f"{x['max_depots']} → infaisable"
                             for x in m3["grand_M"]), accord="oui" if m3["accord_grand_M"] else "NON")])

st.markdown("#### 4. Banc d'essai complémentaire (exactitude et taille)")
c = st.columns(4)
L.kpi(c[0], f"{Bc['accord_etiq_plne']}/{Bc['plne_resolus']}",
      f"étiquetage = PLNE sur les cas conclus en 120 s ({Bc['plne_limite_atteinte']} non conclus)")
L.kpi(c[1], f"{Bc['accord_etiq_exhaustif']}/{Bc['exhaustif_execute']}", "étiquetage = exploration exhaustive (cas sous le plafond de 400 000 états)")
L.kpi(c[2], f"{Bc['depots_grand_M_egal']}/{Bc['depots_faisables']}", "grand M = énumération (chaînes de 4 à 12 arcs)")
L.kpi(c[3], f"{Bc['depots_dualite_forte']}/{Bc['depots_faisables']}", "PL : dualité forte et écarts complémentaires")
g = banc.groupby("n")
fig = go.Figure()
for col, lab, color in (("ms_etiquetage", "étiquetage", theme.VERT), ("ms_plne", "PLNE (SCIP)", theme.NUIT)):
    fig.add_trace(go.Scatter(x=g[col].median().index, y=g[col].median().values, mode="lines+markers", name=lab,
                             line=dict(color=color)))
fig.update_layout(height=280, xaxis_title="nœuds du réseau", yaxis=dict(type="log", title="temps médian (ms)"),
                  margin=dict(t=10), legend=dict(orientation="h", y=-0.3))
st.plotly_chart(fig, width="stretch")
L.source(f"{Bc['rcspp_cas']} cas ({Bc['rcspp_faisables']} faisables) ; exploration exhaustive exécutée sur "
         f"{Bc['exhaustif_execute']} cas, plafonnée sur {Bc['exhaustif_plafond']} (au-delà de 400 000 états : non exécutée, "
         f"jamais comptée comme accord). L'étiquetage est confirmé par au moins une méthode dans "
         f"{Bc.get('verifies_par_plne_ou_exhaustif', '?')} cas sur {Bc['rcspp_cas']}, sans aucun désaccord ; il est beaucoup "
         "plus rapide. Le temps de la PLNE ne croît pas avec le nombre de nœuds. Les temps ont été mesurés sur une machine "
         "chargée : ils sont indicatifs.")
try:
    Cm = D.json_file("final_complement")
    with st.expander("Vérification complémentaire des cas non conclus (hors protocole)"):
        st.markdown(f"{Cm['cas']} cas repris après l'expérience ({Cm['cas_abc']} de l'expérience A/B/C, {Cm['cas_banc']} du "
                    f"banc) : exploration exhaustive jusqu'à {format(Cm['plafond_exhaustif'], ',').replace(',', chr(0x202F))} états et PLNE avec une limite de "
                    f"{Cm['limite_plne_s']} s. Étiquetage confirmé dans **{Cm['confirmes_par_au_moins_une_methode']}** cas, "
                    f"**{Cm['desaccords']}** désaccord ; PLNE conclue dans {Cm['plne_conclus']} cas, dont "
                    f"{Cm['plne_conclus_sous_120_s']} en moins de 120 s. Ces résultats ne modifient pas ceux du protocole.")
except D.DataUnavailable:
    pass
if L.exploring():
    st.dataframe(banc, hide_index=True, width="stretch")
    st.dataframe(abc, hide_index=True, width="stretch")
