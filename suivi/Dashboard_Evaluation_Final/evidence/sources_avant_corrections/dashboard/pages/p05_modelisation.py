import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from dashboard.components import charts, layout as L, theme  # noqa: E402
from dashboard.services import lab  # noqa: E402

L.page_header("Modélisation mathématique", "Du récit au graphe, du graphe au programme linéaire en nombres entiers, "
              "et ce que veut dire « optimal » avec trois critères", natures=("demonstration",), question="Q2")

st.markdown("#### 1. Le graphe")
st.markdown("Un **graphe orienté** $G=(V,A)$ : les sommets $V$ sont des lieux ou étapes, les arcs $A$ des "
            "déplacements possibles. Chaque sommet $v$ porte une **valeur** $P_v$ et une **difficulté** $D_v$ ; "
            "chaque arc $a$ porte un **coût de déplacement** $C_a$. Un itinéraire est un **chemin élémentaire** de "
            "$s$ (départ) à $t$ (arrivée), sans repasser par un sommet.")

st.markdown("#### 2. Variables de décision et objectifs")
st.latex(r"x_{ij}=\begin{cases}1 & \text{si l'arc } (i,j) \text{ est emprunté}\\ 0 & \text{sinon}\end{cases}\qquad "
         r"y_v=\begin{cases}1 & \text{si le sommet } v \text{ est visité}\\ 0 & \text{sinon}\end{cases}")
st.latex(r"\max\ P=\sum_{v\in V}P_v\,y_v \qquad \min\ D=\sum_{v\in V}D_v\,y_v \qquad \min\ C=\sum_{(i,j)\in A}C_{ij}\,x_{ij}")
st.markdown("Trois objectifs **en conflit** : les lieux précieux sont souvent difficiles, et les visiter allonge le trajet.")

st.markdown("#### 3. Contraintes")
st.latex(r"\sum_{j}x_{sj}=1,\qquad \sum_{i}x_{it}=1,\qquad \sum_{i}x_{iv}=\sum_{j}x_{vj}=y_v\quad (v\neq s,t)")
st.markdown("**Conservation du flot** : on sort une fois de $s$, on entre une fois en $t$, et en tout autre sommet "
            "on entre autant qu'on sort (1 si le sommet est visité, 0 sinon).")
st.latex(r"u_i-u_j+1\le (n-1)\,(1-x_{ij})\qquad \forall (i,j)\in A,\ j\neq s")
st.markdown("**Contraintes MTZ (Miller–Tucker–Zemlin)** : $u_i$ est le rang de visite. Si l'arc $(i,j)$ est "
            "emprunté, $u_j\\ge u_i+1$ ; sinon, le terme $(n-1)$ — un **« grand M »** — rend la contrainte inactive. "
            "Elles interdisent les circuits détachés du chemin (sous-tours).")

st.markdown("#### 4. Cas particuliers étudiés")
st.dataframe(pd.DataFrame([
    dict(problème="Plus court chemin", formulation="min C (poids (0, 0, 1))",
         remarque="matrice totalement unimodulaire : le simplexe donne directement un chemin (notebook 14)"),
    dict(problème="OP-C (Orienteering)", formulation="max P  s.c.  C ≤ (1+β)·C(plus court chemin)",
         remarque="NP-difficile ; étudié par E1"),
    dict(problème="OP-CD (Orienteering à deux budgets)", formulation="max P  s.c.  C ≤ B_C,  D ≤ B_D",
         remarque="E1 ; c'est aussi le problème du décideur « à budgets » d'E2 (ε-contrainte)"),
    dict(problème="Somme pondérée", formulation="max w_P·P/r_P − w_D·D/r_D − w_C·C/r_C",
         remarque="décideur O-WS d'E2 ; normalisation r fixe"),
]), hide_index=True, width="stretch")
st.markdown("Ces problèmes sont des **programmes linéaires en nombres entiers (PLNE)**, résolus par séparation et "
            "évaluation (solveur HiGHS ; illustration pas à pas dans le notebook 14).")

st.markdown("#### 5. Dominance et efficacité de Pareto")
st.latex(r"q \succ p \iff P(q)\ge P(p),\ D(q)\le D(p),\ C(q)\le C(p)\ \text{ avec au moins une inégalité stricte}")
st.markdown("Un chemin est **efficace** (Pareto-optimal) si aucun autre ne le domine. *Exemple* : A = (P 10, D 6, C 8) "
            "et B = (10, 5, 8) : même valeur, même coût, B moins difficile, donc **B domine A**. Piège classique : "
            "« meilleur sur les trois critères à la fois » est trop exigeant ; B n'est pas meilleur en valeur, et "
            "pourtant il domine A.")

st.markdown("#### 6. Solutions supportées et non supportées — l'exemple jouet")
a = lab.analyse(list(lab.CATALOG)[0])
tab = pd.DataFrame([dict(chemin="-".join(map(str, a.paths[i])), P=a.F[i, 0], D=a.F[i, 1], C=a.F[i, 2])
                    for i in range(len(a.F))])
tab["efficace"] = [i in set(a.eff) for i in range(len(a.F))]
sup = {int(a.eff[k]): bool(a.supported[k]) for k in range(len(a.eff))}
area = {int(a.eff[k]): float(a.areas[k]) for k in range(len(a.eff))}
tab["supporté"] = [sup.get(i, False) for i in range(len(a.F))]
tab["aire de W(p)"] = [L.pct(area[i]) if i in area else "—" for i in range(len(a.F))]
c1, c2 = st.columns([1.05, 1])
with c1:
    st.dataframe(tab.sort_values("C"), hide_index=True, width="stretch")
    st.markdown("Un chemin efficace est **supporté** s'il est le meilleur pour au moins une pondération "
                "strictement positive $w=(w_P,w_D,w_C)$. Ici **0-2-3-4 est efficace mais non supporté** : le "
                "mélange à parts égales de 0-1-2-4 (7, 3, 9) et 0-1-2-3-4 (13, 8, 7) vaut (10 ; 5,5 ; 8), même "
                "valeur et même coût, moins difficile. Pour toute pondération, l'un des deux bat donc 0-2-3-4.")
with c2:
    regions = [dict(name="-".join(map(str, a.paths[int(a.eff[k])])), poly=a.polys[k], color=theme.SERIES[k % 7])
               for k in range(len(a.eff)) if a.areas[k] > 0]
    st.plotly_chart(charts.triangle_figure(regions, title="Régions W(p) dans le triangle des poids", height=430),
                    width="stretch")

st.markdown("#### 7. Optimisation directe et optimisation inverse")
st.markdown("- **Directe** : on connaît les poids $w$, on cherche le meilleur chemin.\n"
            "- **Inverse** : on **observe** un chemin choisi et l'on cherche les poids qui le rendent optimal. Leur "
            "ensemble est la **région compatible** $W(p)=\\{w\\in\\Delta : w\\cdot g(p)\\ge w\\cdot g(q)\\ \\forall q\\}$, "
            "un polygone du triangle des poids. Son **aire** mesure ce qu'une observation apprend des préférences : "
            "grande aire, peu d'information. C'est aussi l'**analyse de sensibilité** classique des coefficients de "
            "l'objectif, en dimension deux.")
L.limits("La région dépend de la normalisation r des critères (fixe dans E2). L'aire n'est une probabilité que si "
         "l'on suppose les poids tirés uniformément. Le modèle suppose des critères additifs (hypothèse H1), un seul "
         "décideur et un seul chemin : ces hypothèses ne sont pas vérifiables pour la campagne (page Testabilité).")
