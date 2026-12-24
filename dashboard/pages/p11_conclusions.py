import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L  # noqa: E402
from dashboard.services import data as D  # noqa: E402

L.page_header("Conclusions", "Réponse à la problématique, à partir des seuls résultats vérifiés",
              natures=("demonstration", "confirmatoire"))

try:
    F = D.json_file("final_summary")
    A, B, DY = F["abc"], F["banc"], F["dynamique"]
    ex = D.json_file("v3_manuels")
    mat = D.csv("avail_v2", required=("code", "statut"))
    e1, e2 = D.json_file("e1_summary"), D.json_file("e2_summary")
    paired = D.csv("e1_paired", required=("significatif_holm",))
except D.DataUnavailable as e:
    L.unavailable("Résultats", e)
    st.stop()

arr = {e: a for e, a, _ in DY["arrivees"]}


@st.cache_data(show_spinner=False)
def exemples() -> dict:
    """Fronts et sensibilité recalculés à l'affichage (étiquetage exact, réseaux de référence) : aucun chiffre écrit à la main."""
    from src.logistics import model as lm, networks as nw
    from src.maps import carto
    fp = carto.trajectoires(nw.lire_fichier("NET-PARETO"), dict(mois=1))["front"]
    fs = carto.trajectoires(nw.lire_fichier("NET-SAISON"), dict(mois=1))["front"]
    par = {}
    for m in range(1, 13):
        par.setdefault(carto.trajectoires(nw.lire_fichier("NET-SAISON"), dict(mois=m))["duree_min"]["arrivee"], []).append(lm.MOIS_FR[m - 1])
    sens = " ; ".join(f"{j} jours en {', '.join(ms)}" for j, ms in sorted(par.items(), reverse=True))
    return dict(pareto=len(fp), saison=[(f["arrivee"], f["deficit"], sum(j for _, j in f.get("attentes", []))) for f in fs], sens=sens)


X = exemples()
(s_a, s_d, _), (s_a2, s_d2, s_att2) = X["saison"][0], X["saison"][-1]
st.markdown("#### Problématique")
st.markdown("*Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle permet-il "
            "d'intégrer les contraintes de navigation terrestre et de comparer des scénarios de déplacement (réseaux "
            "abstraits, puis tronçons reconstitués de la campagne d'Alexandre) afin d'éclairer la prise de décision ?*")
L.note(f"Le couplage **intègre les contraintes de navigation de façon explicite, traçable et modifiable** : le graphe porte "
       "la colonne en marche, les étapes, les segments, les zones climatiques et les contraintes (SUBJECT_TO, APPLIES_TO) ; des "
       "requêtes Cypher en tirent les paramètres des modèles M1, M2 et M3 à chaque calcul. **Il éclaire la décision quand "
       f"l'information manque** : sans les contraintes du graphe, {A['A_irrealisables']} plans sur {A['A_faisables_annonces']} "
       "annoncés faisables sont en réalité irréalisables. **Il ne change pas l'optimum à information égale** : Neo4j et des "
       f"fichiers donnent les mêmes solutions ({A['solutions_B_egales_C']}/{A['cas']}). Sa valeur ajoutée est donc "
       "structurelle (contraintes typées et reliées, provenance, mise à jour sans code) plutôt que numérique ; elle est "
       "démontrée sur les réseaux abstraits et sur quatre tronçons documentés de la "
       "campagne d'Alexandre, dont les solutions sont calculées depuis Neo4j et réécrites dans Neo4j.", "Réponse")

st.markdown("#### Alexandre a-t-il choisi le meilleur trajet, selon le modèle ?")
try:
    from dashboard.services import alexandre as AX
    from src.logistics.model import MOIS_FR
    lignes = AX.synthese()
    L.md_table(AX.tableau(lignes))
    st.caption(AX.LEGENDE)
    L.reading(AX.conclusions(lignes) + " Ces verdicts valent **sous les hypothèses du modèle** (rythme de référence "
              "ORBIS, climat moderne, réseau reconstitué) ; le modèle ignore les objectifs militaires et politiques.",
              title="Réponse conditionnelle au modèle")
    rc, cp = AX.regle_cols(), AX.compromis()
    puces = []
    if rc and rc["refutee"]:
        duree = f"{rc['strict']['T']} j" if rc["strict"] else "aucun trajet"
        puces.append(f"- **Règle des cols testée** · {rc['troncon']['nom']}, départ en "
                     f"{MOIS_FR[rc['troncon']['mois'] - 1]} : avec des cols enneigés fermés, l'optimum donne {duree} "
                     f"contre {rc['rapporte']} rapportés : la règle stricte est réfutée ; le modèle retient par "
                     "hypothèse une neige qui ralentit la marche.")
    if cp and cp["n"] > 2 and cp["supportes"] < cp["n"]:
        puces.append(f"- **Compromis durée × jours secs** · {cp['troncon']['nom']}, départ en "
                     f"{MOIS_FR[cp['troncon']['mois'] - 1]} : {cp['supportes']} compromis sur {cp['n']} seulement "
                     "sont trouvés par une somme pondérée ; l'ε-contrainte atteint les "
                     f"{cp['n'] - cp['supportes']} autres.")
    if puces:
        st.markdown("**Deux constats du modèle** (recalculés depuis Neo4j)\n" + "\n".join(puces))
    st.caption("Étude complémentaire, en annexe : [toute la campagne, ordre des villes et détour côtier]"
               "(/ordre-conquetes) (meilleur ordre des villes d'Ilion à Babylone, phase par phase, et coût en jours de "
               "marche de la campagne par Tyr et l'Égypte).")
except RuntimeError as e:
    L.unavailable("Comparaison des tronçons d'Alexandre", e)

st.markdown("#### Ce que montrent les résultats")
L.md_table([
    dict(question="Neo4j donne-t-il les mêmes résultats que des fichiers ?",
         résultat=f"oui : données identiques {A['donnees_B_egales_C']}/{A['cas']}, solutions identiques {A['solutions_B_egales_C']}/{A['cas']}",
         lecture=f"le support ne change pas l'optimum ; l'extraction est plus lente ({A['extraction_s_cypher_mediane'] * 1000:.0f} ms "
                 f"contre {A['extraction_s_fichiers_mediane'] * 1000:.0f} ms, médianes)"),
    dict(question="Que se passe-t-il si des contraintes manquent ?",
         résultat=f"{A['A_irrealisables']} plans irréalisables sur {A['A_faisables_annonces']} ; {A['A_violations_total']} arcs fermés "
                  f"empruntés ; retard maximal {A['A_retard_max']} jours",
         lecture="l'information saisonnière portée par le graphe change la décision (surtout en janvier, quand les cols sont fermés)"),
    dict(question="Une modification dans la base change-t-elle la décision ?",
         résultat=f"NET-DYN : jour {arr.get('avant')} → jour {arr.get('après modification')} après une fermeture écrite dans Neo4j, "
                  f"jour {arr.get('après restauration')} après restauration",
         lecture="mise à jour dynamique sans modifier le code ; démontrable en direct (page Couplage)"),
    dict(question="Que montre l'optimisation multicritère ?",
         résultat=f"fronts exacts (arrivée, jours sans eau) par ε-contrainte : NET-PARETO {X['pareto']} points ; NET-SAISON "
                  f"(janvier) : jour {s_a} avec {s_d} jours sans eau, ou jour {s_a2} avec {s_d2}",
         lecture=f"plusieurs solutions sont efficaces : le choix dépend de la priorité du décideur ; un compromis efficace peut "
                 f"être déraisonnable ({s_a2 - s_a} jours de plus, dont {s_att2} d'attente, pour {s_d - s_d2} jours sans eau évités)"),
    dict(question="Que montre la comparaison des scénarios ?",
         résultat=f"NET-SAISON, durée minimale selon le mois de départ : {X['sens']}",
         lecture="la date de départ est une décision aussi importante que l'itinéraire"),
    dict(question="Les modèles sont-ils fiables ?",
         résultat=f"étiquetage = PLNE {B['accord_etiq_plne']}/{B['plne_resolus']} cas conclus ; = exploration exhaustive "
                  f"{B['accord_etiq_exhaustif']}/{B['exhaustif_execute']} ; dépôts : grand M = énumération "
                  f"{B['depots_grand_M_egal']}/{B['depots_faisables']}, dualité forte {B['depots_dualite_forte']}/{B['depots_faisables']}",
         lecture=f"exemples calculés à la main retrouvés (M1, M2 : {ex['M3']['glop']['cout']:.0f} jour·km, M3) ; aucun désaccord"),
])

c1, c2 = st.columns(2)
c1.markdown("**Valeur ajoutée de Neo4j (démontrée)**\n"
            "- Une seule source pour le solveur et le tableau de bord ; des contraintes **typées** et reliées aux arcs et à "
            "la colonne en marche.\n"
            "- Une **provenance** interrogeable : chaque valeur historique remonte à un passage de source.\n"
            "- Une **mise à jour** par requête, visible immédiatement dans les calculs.\n"
            "- Une séparation vérifiable des espaces historique et expérimental (aucune relation entre eux).")
c2.markdown("**Limites scientifiques**\n"
            f"- Réseaux **abstraits** et petits (4 à 20 nœuds) ; la PLNE ne conclut pas toujours en 120 s ({A['plne_limite_atteinte']} "
            f"cas sur {A['cas']}) ; l'étiquetage reste exact.\n"
            "- Contraintes physiques et saisonnières, pas des règles juridiques ; rythme de marche fixé par hypothèse "
            "(paramètre, pas variable de décision) ; ressources en jours d'autonomie.\n"
            "- Climat **moderne** (NASA POWER 2001–2025, WorldClim), pas antique ; épisodes historiques **descriptifs** ; "
            "comparaison des tronçons **conditionnelle** au rythme de référence et au réseau reconstitué.\n"
            "- L'apport propre de Neo4j est structurel ; il n'est pas mesuré par un gain numérique.")
st.markdown("**Perspectives.** Des réseaux plus grands et une heuristique pour la PLNE ; la vitesse comme variable de "
            "décision (arbitrage vitesse / consommation) ; des contraintes réglementaires typées dans le graphe ; des "
            "scénarios climatiques incertains (robustesse).")

# ------------------------------------------------------------------------------------------ contribution complémentaire
st.markdown("#### Contribution complémentaire : testabilité de l'itinéraire historique")
cnt = mat.statut.value_counts()
st.markdown(f"Sur des graphes où la vérité est connue, l'expérience E2 a mesuré à quelles conditions un test d'optimalité "
            f"est concluant ; la matrice v2 confronte ces conditions aux sources : sur {len(mat)} conditions, "
            f"{int(cnt.get('Documenté', 0))} documentée(s), {int(cnt.get('Partiellement documenté', 0))} partiellement, "
            f"{int(cnt.get('Non identifiable', 0))} non identifiable(s) (dont l'ensemble des alternatives et la valeur des lieux), "
            f"{int(cnt.get('Hypothèse non vérifiable', 0))} hypothèse(s) non vérifiable(s). **L'optimalité de l'itinéraire "
            "d'Alexandre n'est ni confirmée ni réfutée** : c'est un résultat sur l'information disponible. C'est pourquoi la "
            "comparaison des tronçons, plus haut, est formulée sous les hypothèses du modèle : elle mesure l'écart à un "
            "optimum calculé, pas l'optimalité absolue d'un choix historique.")
with st.expander("Hypothèses testées dans les études complémentaires (E1, E2)", expanded=False):
    E = e2["E2A"]
    gee = {g["facteur"]: g for g in e1["E1B"]}
    hyp = pd.DataFrame([
        dict(famille="E1-A", hypothèse=f"les heuristiques diffèrent ({len(paired)} comparaisons)",
             résultat=f"{int(paired.significatif_holm.sum())} / {len(paired)} significatives après Holm",
             verdict="confirmée" if paired.significatif_holm.any() else "non confirmée"),
        dict(famille="E1-B", hypothèse="effet de la taille n", résultat=f"OR {L.fr(gee['log2n']['OR'], 2)} par doublement",
             verdict="confirmée" if gee["log2n"]["p_holm"] < 0.05 and gee["log2n"]["OR"] < 1 else "non confirmée"),
        dict(famille="E2-A", hypothèse="H2a : α dépend du nombre d'alternatives",
             résultat=f"coefficient {L.fr(E['H2a']['coef_logP']['coef'], 3)}",
             verdict="confirmée" if E["H2a"]["p_holm"] < 0.05 and E["H2a"]["coef_logP"]["coef"] < 0 else "non confirmée"),
        dict(famille="estimation", hypothèse="H2c : T-PE ne distingue pas optimisateur et myope",
             résultat=f"LR médian {L.fr(e2['H2c']['mediane'], 2)}", verdict="retenue" if e2["H2c"]["retenue"] else "non retenue"),
    ])
    st.dataframe(hyp, hide_index=True, width="stretch")
    st.caption("Détail : pages « Résultats expérimentaux (E1) », « Optimisation inverse (E2) » et « Testabilité historique ».")

st.markdown("#### Bibliographie")
try:
    bib = D.bibliography()
    esc = lambda t: str(t).replace("*", "\\*").replace("_", "\\_")  # noqa: E731
    st.markdown("\n".join(
        f"- {esc(r.auteur)} ({r.annee or 's. d.'}). *{esc(r.titre)}*."
        + (f" DOI : [{r.doi}](https://doi.org/{r.doi})" if r.doi else "") for r in bib.itertuples()))
    st.caption(f"{len(bib)} références bibliographiques (DOI vérifiés via Crossref lors de leur saisie).")
except D.DataUnavailable as e:
    L.unavailable("Bibliographie", e)
