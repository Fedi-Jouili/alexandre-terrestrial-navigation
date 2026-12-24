import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import charts, layout as L, theme  # noqa: E402
from dashboard.services import lab  # noqa: E402
from src.logistics import model as lm, networks as nw  # noqa: E402
from src.maps import carto  # noqa: E402

L.page_header("Modèles mathématiques de recherche opérationnelle",
              "Les modèles qui produisent les décisions du tableau de bord : M1 (itinéraire et date de départ), front "
              "multicritère, M2 (ravitaillement et dualité), M3 (dépôts et grand M)", natures=("demonstration",),
              question="M1 · M2 · M3")


@st.cache_data(show_spinner=False)
def resultats() -> dict:
    """Résultats recalculés à l'affichage sur les réseaux de référence (fichiers versionnés) : aucun chiffre écrit à la main."""
    sa = carto.trajectoires(nw.lire_fichier("NET-SAISON"), dict(mois=1))
    pa = carto.trajectoires(nw.lire_fichier("NET-PARETO"), dict(mois=1))
    d = nw.lire_fichier("NET-RESSOURCES")
    net, b = nw.vers_modele(d)
    ch = net.chemins()[0]
    sc = lm.Scenario(f=1.0)
    pl = lm.depots_pl(net, sc, b, ch)
    fr = lm.depots_front(net, sc, b, ch)
    return dict(saison=sa, pareto=pa, pl=pl, front_depots=fr, jours=pl["jours_arcs"], chemin=[a.leg_id for a in ch])


R = resultats()

st.markdown("#### Données communes : le graphe et ses paramètres (lus dans Neo4j)")
st.markdown("Un réseau est un graphe orienté $G=(V,A)$ d'origine $s$ et de destination $t$. L'arc $(i,j)$ a une longueur "
            "$d_{ij}$ et une durée en jours entiers qui dépend de la date de départ $t$ :")
st.latex(r"\tau_{ij}(t)=\left\lceil \frac{d_{ij}\,f}{v\;m_{ij}\;s_{ij}(t)} \right\rceil")
L.md_table([
    dict(symbole="d_ij, alt_ij", signification="longueur (km) et altitude de l'arc", **{"dans Neo4j": "NetLeg.km, NetLeg.alt"}),
    dict(symbole="v", signification="rythme de marche de la colonne (km/j)", **{"dans Neo4j": "NetVehicle.vitesse_km_j"}),
    dict(symbole="W̄, F̄", signification="autonomies en eau et en vivres (jours)", **{"dans Neo4j": "NetVehicle.autonomie_eau_j, .autonomie_vivres_j"}),
    dict(symbole="L_W, L_F", signification="étapes où l'on refait le plein d'eau, de vivres", **{"dans Neo4j": "NetNode.eau, NetNode.vivres"}),
    dict(symbole="Φ_ij", signification="mois de fermeture de l'arc", **{"dans Neo4j": "NetLeg -SUBJECT_TO {mois}-> NetConstraint {type: fermeture}"}),
    dict(symbole="s_ij(t)", signification="facteur de neige (vitesse × s les mois enneigés)", **{"dans Neo4j": "SUBJECT_TO -> NetConstraint {type: neige}"}),
    dict(symbole="f, m, H, ε", signification="détour, facteur de montagne, horizon, budget de jours sans eau", **{"dans Neo4j": "Network.horizon ; f, m, s, ε : paramètres du scénario"}),
])

onglets = st.tabs(["M1 — itinéraire (plus court chemin sous ressources)", "Front multicritère", "M2 — PL des dépôts et dualité",
                   "M3 — PLNE à grand M", "Modèle complémentaire (P/D/C)"])

# ------------------------------------------------------------------------------------------ M1
with onglets[0]:
    st.markdown("**Problème.** Choisir un itinéraire de $s$ à $t$ et les jours d'attente aux étapes pour **arriver le plus "
                "tôt possible**, puis faire **le moins de jours de marche sans eau**, sans jamais manquer de vivres, en "
                "respectant les fermetures saisonnières. C'est un plus court chemin sous contraintes de ressources "
                "dépendant du temps (RCSPP).")
    st.markdown("**Méthode 1 : étiquetage (programmation dynamique, exacte).** Une étiquette est un état $(i,t,w,f,\\delta)$ : "
                "étape, date, jours d'eau, jours de vivres, jours de marche sans eau. Par un arc ouvert au mois de $t$ "
                "($\\text{mois}(t)\\notin\\Phi_{ij}$), la transition est admissible si $f\\ge\\tau$ et "
                "$\\delta+(\\tau-w)^+\\le\\varepsilon$ ; alors :")
    st.latex(r"w'=\begin{cases}\bar W & j\in L_W\\ (w-\tau)^+ & \text{sinon}\end{cases}\qquad "
             r"f'=\begin{cases}\bar F & j\in L_F\\ f-\tau & \text{sinon}\end{cases}\qquad \delta'=\delta+(\tau-w)^+")
    st.markdown("Les étiquettes sont traitées par **date croissante** ; la première date où $t$ est atteinte est l'arrivée "
                "minimale, et l'on garde le déficit minimal à cette date (ordre lexicographique). L'**attente** d'un jour est "
                "un arc explicite. **Dominance** : à étape et date égales, $(w,f,\\delta)$ domine $(w',f',\\delta')$ si "
                "$w\\ge w'$, $f\\ge f'$ et $\\delta\\le\\delta'$.")
    with st.expander("Pourquoi l'étiquetage est exact (démonstration)"):
        st.markdown("Les transitions sont **monotones** : avoir davantage d'eau ou de vivres, et moins de déficit, n'interdit "
                    "aucune suite de décisions et n'aggrave aucun coût futur. Une étiquette dominée ne peut donc mener à "
                    "aucune solution meilleure que celle de l'étiquette qui la domine : la supprimer ne perd aucun optimum. "
                    "Comme la durée dépend de la saison (le temps n'est pas FIFO), l'attente doit être un arc explicite. "
                    "Le traitement par date croissante dans un réseau sans circuit (le temps augmente toujours) explore "
                    "tous les états non dominés jusqu'à l'horizon $H$ : si aucune étiquette n'atteint $t$, "
                    "**l'infaisabilité est démontrée**.")
    st.markdown("**Méthode 2 : PLNE sur le réseau espace-temps (contrôle indépendant, SCIP).** Nœuds $(i,t)$ ; arcs de marche "
                "ouverts au mois du départ et arcs d'attente. Variables : $x_a\\in\\{0,1\\}$ (arc emprunté), "
                "$W_v\\in[0,\\bar W]$, $F_v\\in[0,\\bar F]$, $\\Delta_v\\in[0,\\varepsilon]$ (ressources au nœud), $g_a\\ge0$ "
                "(jours sans eau sur l'arc).")
    st.latex(r"\min\ \sum_{a\to(t,\cdot)}\mathrm{date}(a)\,x_a+\frac{1}{H+2}\sum_{v=(t,\cdot)}\Delta_v")
    st.latex(r"\begin{aligned}&\textstyle\sum_{a\in\delta^+(s,0)}x_a=1,\quad \sum_{a\in\delta^-(v)}x_a=\sum_{a\in\delta^+(v)}x_a\ (v\ne s,t),"
             r"\quad \sum_{a\to(t,\cdot)}x_a=1\\"
             r"&F_u\ge c^F_a x_a,\qquad F_v\le F_u-c^F_a+M_F(1-x_a)\quad (v\notin L_F)\\"
             r"&g_a\ge c^W_a-W_u-M_W(1-x_a),\quad g_a\le c^W_a x_a,\quad W_v\le W_u-c^W_a+g_a+M_W(1-x_a)\quad (v\notin L_W)\\"
             r"&\Delta_v\ge \Delta_u+g_a-M_\Delta(1-x_a),\qquad M_W=\bar W+c_{\max},\ M_F=\bar F+c_{\max},\ M_\Delta=\min(\varepsilon,H)+c_{\max}"
             r"\end{aligned}")
    st.caption("Le poids 1/(H+2) < 1 rend l'objectif lexicographique : un jour d'arrivée de plus coûte toujours plus que "
               "tous les jours sans eau. Une fermeture retire l'arc du réseau espace-temps les mois concernés.")
    sa = R["saison"]
    f0, fn = sa["front"][0], sa["front"][-1]
    st.markdown(f"**Résultat (NET-SAISON, départ en janvier).** Durée minimale : **jour {f0['arrivee']}** par "
                f"{' → '.join(f0['arcs'])} ({f0['deficit']} jours sans eau) : le col est fermé de décembre à février. "
                f"Sans manque d'eau : jour {fn['arrivee']} par {' → '.join(fn['arcs'])}, après "
                f"{sum(j for _, j in fn.get('attentes', []))} jours d'attente.")
    L.reading("La solution de l'étiquetage est un optimum démontré ; la PLNE la confirme sur tous les cas qu'elle conclut "
              "(page Couplage). Sur les grands réseaux, la PLNE peut ne pas conclure dans la limite de temps : ce n'est "
              "jamais une preuve d'infaisabilité.", title="Interprétation")
    L.limits("Hypothèses : durées entières (on campe chaque soir), mois de 30 jours, rythme de marche constant (paramètre lu dans le graphe), ressources comptées en "
             "jours d'autonomie, contraintes connues à l'avance (déterministes). Réseaux abstraits de 4 à 20 nœuds.")

# ------------------------------------------------------------------------------------------ front
with onglets[1]:
    st.markdown("**Problème.** Deux objectifs en conflit : arriver tôt et faire peu de jours sans eau. Une solution est "
                "**efficace** (Pareto-optimale) si aucune autre n'est au moins aussi bonne sur les deux critères et "
                "strictement meilleure sur l'un.")
    st.markdown("**Méthode : ε-contrainte exacte.** On résout M1 avec $\\delta\\le\\varepsilon$, puis on resserre "
                "$\\varepsilon\\leftarrow\\delta^*-1$ jusqu'à l'infaisabilité ou $\\delta^*=0$.")
    st.latex(r"\min\ \text{arrivée}\quad\text{s.c.}\quad \text{jours sans eau}\le\varepsilon,\qquad "
             r"\varepsilon\leftarrow\delta^*-1")
    st.markdown("Pour deux objectifs **entiers**, avec départage lexicographique, chaque itération donne un point non dominé "
                "et aucun n'est sauté : le front obtenu est **complet**.")
    pa = R["pareto"]["front"]
    L.md_table([dict(point=i + 1, arrivée=f"jour {f['arrivee']}", **{"jours sans eau": f["deficit"]}, itinéraire=" → ".join(f["arcs"]))
                for i, f in enumerate(pa)])
    st.caption("NET-PARETO, départ en janvier : front recalculé à l'affichage.")
    with st.expander("Cinq critères, solutions supportées et non supportées"):
        st.markdown("Sans attente, chaque itinéraire est évalué sur cinq critères à minimiser : durée, jours sans eau, "
                    "ressources pour 1 000 hommes et pour 1 000 animaux, difficulté. L'efficacité de Pareto est calculée "
                    "**parmi les itinéraires admissibles seulement** (aucun arc fermé, aucun jour sans vivres, arrivée dans "
                    "l'horizon). Une solution efficace est **supportée** si elle optimise une somme pondérée à poids "
                    "strictement positifs (test par programme linéaire sur les poids) ; une somme pondérée n'atteint jamais "
                    "les solutions non supportées, d'où l'intérêt de l'ε-contrainte.")
    L.limits("Le front décrit des compromis, pas une préférence : un point efficace peut être déraisonnable (par exemple, "
             "attendre deux mois pour éviter deux jours sans eau). La décision finale dépend de la priorité du décideur.")

# ------------------------------------------------------------------------------------------ M2
with onglets[2]:
    st.markdown("**Problème.** Sur un itinéraire **fixé** que seule l'autonomie en vivres rend infaisable, pré-positionner des "
                "vivres dans des dépôts au moindre coût. Ensembles : étapes $k=0,\\dots,K-1$ de l'itinéraire. Paramètres : "
                "$\\tau_k$ jours de besoin sur l'arc qui suit l'étape $k$, capacité $F$, coût $c_k$ (distance de la base au "
                "dépôt $k$, en km). Variables : $q_k$ livraison au dépôt $k$, $y_k$ stock au départ de $k$, $r_k$ "
                "ravitaillement gratuit si l'étape fournit des vivres.")
    st.latex(r"\min\ \sum_k c_k q_k\quad\text{s.c.}\quad y_{k-1}+q_k+r_k-y_k=\tau_{k-1}\ (u_k),\qquad y_k\le F\ (v_k\le 0),"
             r"\qquad y_k\ge \tau_k\ (w_k\ge 0),\qquad q,r,y\ge 0")
    st.markdown("**Dual** (écrit explicitement et résolu séparément ; dualité forte et écarts complémentaires vérifiés) :")
    st.latex(r"\max\ \sum_k\tau_{k-1}u_k+F\sum_k v_k+\sum_k\tau_k w_k\quad\text{s.c.}\quad -u_k+u_{k+1}+v_k+w_k\le 0,\qquad u_k\le c_k")
    pl = R["pl"]
    if pl["statut"] != "optimal":
        st.warning(f"Résolution du modèle de stock · {pl['statut']}")
        st.stop()
    st.markdown(f"**Résultat (NET-RESSOURCES, itinéraire {' → '.join(R['chemin'])}).** Besoins par arc : "
                f"{', '.join(f'{t:g}' for t in R['jours'])} jours ({sum(R['jours']):g} au total) pour {pl['capacite']} jours "
                f"emportés. Livraisons optimales : " + ", ".join(f"**{x:g} j** en {n}" for n, x in pl["livraisons"].items())
                + f" ; coût minimal **{L.fr(pl['cout'], 0)} jour·km**.")
    L.md_table([dict(arc=a, **{"valeur marginale u_{k+1} + w_k (jour·km)": L.fr(x, 0)}) for a, x in pl["duaux_besoin"].items()])
    L.reading("La valeur duale d'un arc dit combien coûterait un jour de besoin de plus sur cet arc : 300 sur le premier "
              "(on livre un jour de plus en A, à 300 km), 750 ensuite (en B, à 750 km). Elle indique où un jour de marche "
              "coûte le plus cher en ravitaillement. Valeurs confirmées par différences finies.", title="Interprétation")
    L.limits("Itinéraire fixé ; coûts linéaires (jour × km) ; capacité en jours de vivres, faute de charge documentée des "
             "bêtes ; le PL est dégénéré : plusieurs jeux de duaux sont possibles selon la formulation, la valeur marginale "
             "affichée est celle confirmée par différences finies.")

# ------------------------------------------------------------------------------------------ M3
with onglets[3]:
    st.markdown("**Problème.** Limiter le **nombre de dépôts ouverts** : M2 avec des variables binaires d'ouverture.")
    st.latex(r"z_k\in\{0,1\},\qquad q_k\le F\,z_k\ \ (\text{grand }M=F),\qquad \sum_k z_k\le K'")
    st.markdown("**Pourquoi $M=F$ ?** Une livraison ne peut dépasser la capacité moins le stock d'arrivée ($q_k\\le F-a_k\\le F$) : "
                "la constante est **valide**, et **serrée** (atteinte quand le convoi arrive sans stock). Un $M$ trop grand "
                "affaiblirait la relaxation linéaire et ralentirait la résolution.")
    L.md_table([dict(**{"dépôts autorisés K'": x["max_depots"]}, **{"coût minimal (jour·km)": L.fr(x["cout"], 0) if x["statut"] == "optimal" else x["statut"]},
                     **{"dépôts ouverts": ", ".join(x.get("depots", [])) or "—"}) for x in R["front_depots"]])
    st.caption("NET-RESSOURCES : résolu par SCIP à l'affichage ; résultats identiques à l'énumération des ensembles de dépôts "
               "(banc d'essai : 32 cas sur 32).")
    L.reading("Avec un seul dépôt, le ravitaillement coûte plus cher que la solution du PL ; dès deux dépôts, le coût du PL "
              "est atteint : un troisième dépôt n'apporte rien. C'est l'arbitrage nombre de dépôts / coût.", title="Interprétation")

# ------------------------------------------------------------------------------------------ P/D/C
with onglets[4]:
    st.markdown("Modèle de la **question complémentaire** (testabilité historique, expériences E1 et E2) : chemin "
                "tri-objectif sur un graphe abstrait, valeur $P$ des sommets, difficulté $D$, coût $C$ des arcs.")
    st.latex(r"x_{ij}=\begin{cases}1 & \text{si l'arc } (i,j) \text{ est emprunté}\\ 0 & \text{sinon}\end{cases}\qquad "
             r"\max\ P=\sum_{v}P_v\,y_v,\quad \min\ D=\sum_{v}D_v\,y_v,\quad \min\ C=\sum_{(i,j)}C_{ij}\,x_{ij}")
    st.latex(r"\sum_{j}x_{sj}=1,\quad \sum_{i}x_{it}=1,\quad \sum_{i}x_{iv}=\sum_{j}x_{vj}=y_v\ (v\neq s,t),\quad "
             r"u_i-u_j+1\le (n-1)(1-x_{ij})\ \ (\text{MTZ})")
    a = lab.analyse(list(lab.CATALOG)[0])
    tab = pd.DataFrame([dict(chemin="-".join(map(str, a.paths[i])), P=a.F[i, 0], D=a.F[i, 1], C=a.F[i, 2])
                        for i in range(len(a.F))])
    tab["efficace"] = [i in set(a.eff) for i in range(len(a.F))]
    sup = {int(a.eff[k]): bool(a.supported[k]) for k in range(len(a.eff))}
    tab["supporté"] = [sup.get(i, False) for i in range(len(a.F))]
    c1, c2 = st.columns([1.05, 1])
    with c1:
        st.dataframe(tab.sort_values("C"), hide_index=True, width="stretch")
        st.caption("Graphe jouet : 0-2-3-4 est efficace mais non supporté (aucune somme pondérée ne le choisit).")
    with c2:
        regions = [dict(name="-".join(map(str, a.paths[int(a.eff[k])])), poly=a.polys[k], color=theme.SERIES[k % 7])
                   for k in range(len(a.eff)) if a.areas[k] > 0]
        st.plotly_chart(charts.triangle_figure(regions, title="Régions W(p) dans le triangle des poids", height=380),
                        width="stretch")
    st.caption("Démonstrations interactives : pages « Optimisation multicritère (laboratoire) » et « Sensibilité et incertitude ».")
