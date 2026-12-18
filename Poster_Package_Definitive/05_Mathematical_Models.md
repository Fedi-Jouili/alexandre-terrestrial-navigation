# 5. Modèles (formulations complètes : `formulations/formulations.tex` et `.pdf`)

**M1 — plus court chemin sous contraintes de ressources** (réseau espace-temps, fermetures saisonnières, attente).
- Étiquette $(i,t,w,f,\delta)$. Transition admissible si l'arc est ouvert, $f\ge\tau$ et $\delta+(\tau-w)^+\le\varepsilon$.
- Dominance à $(i,t)$ égal : $w\ge w'$, $f\ge f'$ et $\delta\le\delta'$.
- PLNE : flot unitaire $x_a\in\{0,1\}$, ressources $W,F,\Delta$ ; $M_W=\bar W+c_{\max}$ et $M_F=\bar F+c_{\max}$ sont
  les plus petites constantes communes à tous les arcs ; $M_\Delta=\min(\varepsilon,H)+c_{\max}$ est valide sans être minimale.

**M2 — programmation linéaire et dualité** (dépôts).
- Primal : $\min\sum c_kq_k$ s.c. $y_{k-1}+q_k+r_k-y_k=\tau_{k-1}$, $y_k\le F$, $y_k\ge\tau_k$.
- Dual : $\max\sum\tau_{k-1}u_k+F\sum v_k+\sum\tau_kw_k$ s.c. $-u_k+u_{k+1}+v_k+w_k\le0$, $u_k\le c_k$.
- Valeur marginale d'un jour de besoin : $u_{k+1}+w_k$.

**M3 — PLNE et grand M.** $q_k\le F z_k$ avec $z_k\in\{0,1\}$ et $\sum z_k\le K'$ ; $M=F$ est valide
($q_k\le F-a_k\le F$) et atteint quand le convoi arrive sans stock.

*Clés du fichier `tables/exemples_manuels.json`* : « M1 » est l'exemple du réseau simple (modèle M1), « M2 » l'exemple
de fenêtre saisonnière (modèle M1 avec attente), « M3 » l'exemple des dépôts (modèles M2 et M3).

**Multicritère.** Pareto sur cinq critères, ε-contrainte, somme pondérée normalisée, test « supportée » par PL,
Proposition 1 (efficacité possible ou nécessaire). La somme pondérée n'atteint pas les points non supportés.
