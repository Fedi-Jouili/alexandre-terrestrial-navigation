import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import layout as L  # noqa: E402
from dashboard.services import data as D  # noqa: E402

L.page_header("Conclusions", "Réponses aux quatre questions et à la problématique",
              natures=("historique", "synthetique", "confirmatoire"))

try:
    e1, e2 = D.json_file("e1_summary"), D.json_file("e2_summary")
    mat = D.csv("availability", required=("statut",))
    cov = D.csv("coverage", required=("cout_segment_complet", "cout_partiel_n"))
    men = D.csv("mentions", required=("portee",))
    paired = D.csv("e1_paired", required=("significatif_holm",))
    n_max = int(D.csv("e2_instances", required=("n",), usecols=("block", "n", "density", "rho", "n_paths",
                                                               "I0_PE_aR1", "I0_PE_aR2", "I0_WS_aR1")).n.max())
except D.DataUnavailable as e:
    L.unavailable("Résultats", e)
    st.stop()

full = int((cov.cout_segment_complet != "non documenté").sum())
part = int(((cov.cout_segment_complet == "non documenté") & (cov.cout_partiel_n > 0)).sum())
rates = pd.DataFrame(e1["taux"])
nt = rates[(rates.strate == "non_triviales") & (rates.problem == "OP-C")].set_index("method").taux
lr = e2["LR_I0_principal"]

st.markdown("#### Réponses aux quatre questions")
st.markdown(
    f"**Q1 — Que documentent les sources ?** Le chemin suivi, très partiellement. Sur {len(men)} mentions chiffrées "
    f"d'Arrien lues une à une, {int((men.portee == 'segment_complet').sum())} seule mesure un segment complet ; le coût "
    f"complet n'est connu que pour {full} segment sur {len(cov)} ({part} n'ont que des portions) ; aucun itinéraire non "
    "suivi n'est chiffré.\n\n"
    f"**Q2 — Que veut dire « optimal » à trois critères ?** Être **efficace** (aucun autre chemin meilleur partout). "
    f"Être optimal pour une pondération est plus fort : {L.pct(1 - e2['part_efficaces_supportes'])} des chemins "
    "efficaces ne le sont pour aucune. Et même avec une information parfaite, les règles simples ratent souvent "
    + (f"l'optimum (OP-C non trivial : glouton {L.pct(nt.get('glouton'))}, recuit {L.pct(nt.get('recuit'))})." if len(nt) else "l'optimum.")
    + "\n\n"
    f"**Q3 — Quand un test est-il concluant ?** Quand on connaît beaucoup d'alternatives (≈ "
    f"{L.fr(e2['C_A_chemins_pour_alpha_005'], 0)} contre un tirage uniforme), des mesures à ±"
    f"{L.pct(e2['C_B_epsilon_max_80pct_necessaire'], 0)} près et au moins {e2['C_D_k_star_aire_le_10pct']} décisions "
    f"indépendantes. Même alors, l'efficacité ne distingue pas un optimisateur d'un décideur myope (LR "
    f"{L.fr(e2['H2c']['mediane'], 2)}) ; elle confirme mal mais **réfute** bien.\n\n"
    f"**Q4 — Ces conditions sont-elles réunies ?** Non : {int((mat.statut == 'disponible').sum())} condition disponible "
    f"sur {len(mat)} dans les sources lues.")

st.markdown("#### Réponse à la problématique")
L.note("La théorie des graphes et l'optimisation multicritère ne permettent de tester l'optimalité d'un itinéraire "
       "qu'à des conditions précises : l'ensemble des itinéraires possibles connu, des valeurs mesurées avec "
       "précision, plusieurs décisions indépendantes d'un décideur stable, et un modèle de décision fixé à l'avance. "
       "Les sources sur la campagne d'Alexandre ne satisfont aucune de ces conditions. L'hypothèse « l'itinéraire "
       "d'Alexandre résulte d'un compromis optimal entre valeur, difficulté et coût » n'est donc **ni confirmée ni "
       "réfutée : elle n'est pas testable avec les sources disponibles**. C'est un résultat sur l'information "
       "disponible, pas un jugement sur Alexandre.", "Réponse")

st.markdown("#### Hypothèses")
E = e2["E2A"]
gee = {g["facteur"]: g for g in e1["E1B"]}
hyp = pd.DataFrame([
    dict(famille="E1-A", hypothèse=f"les heuristiques diffèrent ({len(paired)} comparaisons)",
         résultat=f"{int(paired.significatif_holm.sum())} / {len(paired)} significatives après Holm",
         verdict="confirmée" if paired.significatif_holm.any() else "non confirmée"),
    dict(famille="E1-B", hypothèse="effet de la taille n", résultat=f"OR {L.fr(gee['log2n']['OR'], 2)} par doublement",
         verdict="confirmée" if gee["log2n"]["p_holm"] < 0.05 and gee["log2n"]["OR"] < 1 else "non confirmée"),
    dict(famille="E1-B", hypothèse="effet de la corrélation ρ", résultat=f"p de Holm {L.fr(gee['rho']['p_holm'], 3)}",
         verdict="non concluante" if gee["rho"]["p_holm"] >= 0.05 else "confirmée"),
    dict(famille="E2-A", hypothèse="H2a : α dépend du nombre d'alternatives",
         résultat=f"coefficient {L.fr(E['H2a']['coef_logP']['coef'], 3)}", verdict="confirmée" if E["H2a"]["p_holm"] < 0.05 and E["H2a"]["coef_logP"]["coef"] < 0 else "non confirmée"),
    dict(famille="E2-A", hypothèse="H2a′ : idem à taille fixe", résultat=f"coefficient {L.fr(E['H2a_prime']['coef_logP']['coef'], 3)}",
         verdict="confirmée" if E["H2a_prime"]["p_holm"] < 0.05 and E["H2a_prime"]["coef_logP"]["coef"] < 0 else "non confirmée"),
    dict(famille="E2-A", hypothèse="H2b : le modèle de hasard compte", résultat=f"différence {L.fr(E['H2b']['diff_moyenne'], 3)}",
         verdict="confirmée" if E["H2b"]["p_holm"] < 0.05 and E["H2b"]["diff_moyenne"] < 0 else "non confirmée"),
    dict(famille="estimation", hypothèse="H2c : T-PE ne distingue pas optimisateur et myope",
         résultat=f"LR médian {L.fr(e2['H2c']['mediane'], 2)}", verdict="retenue" if e2["H2c"]["retenue"] else "non retenue"),
    dict(famille="estimation", hypothèse="H2d : T-WS rejette des choix d'un optimisateur à budgets",
         résultat=L.pct(e2["H2d"]["moyenne"]), verdict="retenue" if e2["H2d"]["retenue"] else "non retenue"),
])
st.dataframe(hyp, hide_index=True, width="stretch")
st.caption("Aucune hypothèse n'est réfutée au sens strict : la seule non confirmée (effet de ρ) est non concluante, son "
           "intervalle couvrant à la fois l'absence d'effet et des effets notables. Sources : summary.json d'E1 et d'E2.")

st.markdown("#### Contributions et limites")
c1, c2 = st.columns(2)
c1.markdown("**Contributions**\n"
            "- Les tests d'optimalité évalués comme des tests statistiques sur des graphes où la vérité est connue.\n"
            "- Les conditions d'un test concluant, chiffrées (C-A à C-D).\n"
            "- La Proposition 1 et ses corollaires, vérifiés numériquement ; le Corollaire 4 montre pourquoi, sans "
            "valeur ni difficulté, le test ne porte plus que sur le coût.\n"
            "- Un inventaire vérifié des sources, traçable dans Neo4j jusqu'au passage.\n"
            "- Une comparaison d'algorithmes conforme à un protocole gelé avant les calculs.")
c2.markdown("**Limites**\n"
            "- Instances synthétiques et décideurs simulés : d'autres modèles donneraient d'autres chiffres.\n"
            f"- Énumération exacte limitée à de petits graphes (n ≤ {n_max}).\n"
            "- Valeurs manquantes tirées au hasard et décisions supposées indépendantes : hypothèses favorables.\n"
            "- Sources en traduction ; Quinte-Curce absent ; verdicts de lecture à relire par l'équipe.\n"
            "- Une correction (A7) faite après la lecture des résultats, documentée, sans effet sur les conclusions.")
st.markdown("**Perspectives.** Un modèle nul « plus court chemin » pour isoler ce que le compromis ajoute au coût seul ; "
            "des scénarios de données manquantes structurées ; des décisions successives dépendantes ; la relecture et "
            "l'extension du corpus (Quinte-Curce).")

st.markdown("#### Bibliographie")
try:
    bib = D.bibliography()
    esc = lambda t: str(t).replace("*", "\\*").replace("_", "\\_")  # noqa: E731
    st.markdown("\n".join(
        f"- {esc(r.auteur)} ({r.annee or 's. d.'}). *{esc(r.titre)}*."
        + (f" DOI : [{r.doi}](https://doi.org/{r.doi})" if r.doi else "") for r in bib.itertuples()))
    st.caption(f"{len(bib)} références de references/references.bib (DOI vérifiés via Crossref lors de leur saisie). "
               "Les références méthodologiques vérifiées de DM2 sont listées au §19 d'Audit/10.")
except D.DataUnavailable as e:
    L.unavailable("Bibliographie", e)
