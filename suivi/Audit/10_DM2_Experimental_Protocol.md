# 10 — DM2 : protocole expérimental (version 1.0, GELÉE le 2026-12-11)

> **Statut.** Les sous-décisions DM2.1–DM2.9 ont été validées définitivement par l'utilisateur le 2026-12-11.
> Cette version 1.0 est **gelée** avant toute exécution confirmatoire.
>
> - **Où se trouvent les précisions du gel** : le §20 réunit les précautions demandées lors de la validation et
>   les ajustements d'implémentation décidés avant les exécutions.
> - **Copies et empreintes** : les copies figées et leurs empreintes SHA-256 sont listées au §21.
> - **Modifications ultérieures** : toute modification après le gel est un **amendement** daté, consigné au §19.
> - **Sections 0 à 19** : leur texte est celui de la v0.2, validée. Le §20 le précise ; il ne le remplace pas.
>
> **Pilote ou confirmatoire.** Les chiffres marqués *[pilote]* viennent de calculs exploratoires faits hors du
> projet (scripts du répertoire temporaire de session, graines < 1000). Ils servent **uniquement** à la conception :
> calibrage, faisabilité, tailles d'échantillon. Ce ne sont pas des résultats et ils ne seront pas réutilisés dans
> les analyses confirmatoires. Le pilote de calibrage de E1 n'a exécuté **aucune heuristique**.
>
> La version 0.1 est conservée dans le journal (§19) ; ses changements sont listés.

## Sommaire

0. Correction préalable
1. Questions et rôle des expériences
2. Fondements mathématiques
3. Résultat sur les intervalles (Proposition 1, corollaires 1 à 6)
4. Optimisation inverse, région compatible et identifiabilité
5. Typologie des incertitudes
6. Proposition 2 : la dégénérescence de la pondération égale
7. E1 : comparaison d'algorithmes (secondaire)
8. E2 : testabilité (principale)
9. Principes statistiques communs
10. Lien entre E2 et l'histoire : matrice de disponibilité
11. Règles d'exclusion et critères de validation
12. Validation indépendante
13. Pilote, confirmatoire, graines, gel et amendements
14. Archivage de la v1
15. Conclusions v1 et leur traitement
16. Fichiers, dépendances, calcul
17. Limites, incompatibilités et alternatives
18. Sous-décisions DM2.1 à DM2.9
19. Journal des versions
20. Précisions du gel (v1.0)
21. Empreintes au gel

---

## 0. Correction préalable

Dans un message précédent, j'ai écrit qu'un chemin est Pareto-optimal si « aucune alternative n'est meilleure sur
les trois critères à la fois ». **C'est faux** : cette phrase définit l'efficacité **faible**. La définition correcte
est en D1–D2 ci-dessous. Le protocole v0.1 (C1) était déjà correct.

---

## 1. Questions et rôle des expériences

| Sous-question (DM1) | Apport du protocole |
|---|---|
| Q1 : que documentent les sources ? | §10 : structure de la matrice de disponibilité (remplie en DM4) |
| Q2 : que signifie « optimal » à trois critères ? | §2–§4, Propositions 1 et 2 ; E1 en complément |
| Q3 : quand un test est-il concluant ? | **E2** : taux de base, puissance, rapports de vraisemblance, identifiabilité, effet de l'information |
| Q4 : les conditions sont-elles réunies ? | §10 : confrontation des conditions issues d'E2 à la matrice de disponibilité |

E1 est **secondaire** : il évalue les outils de calcul. E2 est la **contribution principale**. Les deux portent sur
des instances **abstraites, synthétiques**. Aucune valeur n'est attribuée à une ville réelle.

---

## 2. Fondements mathématiques

### 2.1 Cadre

- G = (V, A) est un graphe orienté, avec une source s et une destination t.
- 𝒫 est l'ensemble (fini) des chemins élémentaires de s à t. On note V(p) les sommets intermédiaires de p et A(p)
  ses arcs.
- Paramètres : un profit P_i ≥ 0 et une difficulté D_i ≥ 0 sur les sommets, un coût C_a ≥ 0 sur les arcs. On a
  P_s = D_s = P_t = D_t = 0.
- Critères : P(p) = Σ_{i∈V(p)} P_i (à maximiser), D(p) = Σ_{i∈V(p)} D_i et C(p) = Σ_{a∈A(p)} C_a (à minimiser).
- Gains normalisés (tous à maximiser) : g(p) = (P(p)/r_P, −D(p)/r_D, −C(p)/r_C), où r > 0 est un vecteur
  d'échelles **fixé** (voir §4.4).
- Δ = {w ∈ ℝ³ : w ≥ 0, Σ w_k = 1} est le simplexe des poids, et Δ° son intérieur (w > 0).

### 2.2 Exemple jouet (vérifiable à la main)

Arcs et coûts : (0,1) : 2, (0,2) : 4, (1,2) : 1, (1,3) : 5, (2,3) : 2, (2,4) : 6, (3,4) : 2, (1,4) : 9.
P = (0, 3, 4, 6, 0) et D = (0, 2, 1, 5, 0) pour les sommets 0 à 4 ; s = 0, t = 4.

| Chemin | P | D | C | Statut | Région W (aire en % du simplexe) |
|---|---|---|---|---|---|
| 0-2-4 | 4 | 1 | 10 | efficace, supporté | 21,3 % |
| 0-1-2-4 | 7 | 3 | 9 | efficace, supporté | 5,5 % |
| 0-2-3-4 | 10 | 6 | 8 | **efficace, non supporté** | vide |
| 0-1-2-3-4 | 13 | 8 | 7 | efficace, supporté | 73,2 % |
| 0-1-4 | 3 | 2 | 11 | dominé par 0-2-4 | vide |
| 0-1-3-4 | 9 | 7 | 9 | dominé par 0-2-3-4 | vide |

Les aires sont calculées avec les étendues de l'ensemble efficace, r = (9, 7, 3), et leur somme vaut 100 %.

- Figure : `Audit/figures/dm2_toy_weight_triangle.png`.
- *Vérification manuelle du cas non supporté :* le milieu de 0-1-2-4 et 0-1-2-3-4 vaut (10 ; 5,5 ; 8). Il a le
  même P et le même C que 0-2-3-4, et un D plus faible. Pour tout w > 0, w·g(0-2-3-4) est donc strictement
  inférieur à ½ w·g(0-1-2-4) + ½ w·g(0-1-2-3-4), lui-même au plus égal au maximum des deux. Ce chemin n'est
  optimal pour aucune pondération strictement positive.

### 2.3 Définitions

| # | Notion | Définition | Exemple simple |
|---|---|---|---|
| D1 | **Dominance** | q domine p (q ≻ p) si P(q) ≥ P(p), D(q) ≤ D(p) et C(q) ≤ C(p), **avec au moins une inégalité stricte**. Autrement dit : au moins aussi bon sur tous les critères et strictement meilleur sur au moins un. | 0-2-4 (4, 1, 10) domine 0-1-4 (3, 2, 11). |
| D1′ | Dominance stricte | q est strictement meilleur sur **les trois** critères. | a = (10, 6, 8) et b = (10, 5, 8) : b domine a, mais pas strictement. |
| D2 | **Efficacité** (Pareto-optimalité) | p ∈ E si aucun q ∈ 𝒫 ne domine p (D1). p est **faiblement efficace** si aucun q ne le domine strictement (D1′). On a E ⊆ faiblement efficaces. | a ci-dessus est faiblement efficace mais pas efficace. |
| D3 | **Solution supportée** | p est supporté s'il existe w ∈ Δ° tel que w·g(p) ≥ w·g(q) pour tout q. Toute solution supportée est efficace (Geoffrion, 1968 ; Ehrgott, 2005). Les éléments de E qui ne sont pas supportés sont **non supportés**. | 0-2-3-4 (§2.2). |
| D4 | **Optimisation directe** | Les paramètres et les préférences étant donnés, trouver p* ∈ argmax. | Problèmes OP-C et OP-CD (E1). |
| D5 | **Optimisation inverse** | Une solution p̂ étant observée, trouver les préférences (ici les poids w) qui la rendent optimale (Ahuja et Orlin, 2001 ; synthèse : Chan, Mahmood et Zhu, 2025). On calcule ici l'**ensemble complet** de ces poids, et non un seul vecteur de correction minimale. | W(p), §4. |
| D6 | **Préférences compatibles** | W(p) = {w ∈ Δ : w·(g(p) − g(q)) ≥ 0 ∀q ∈ 𝒫}. | Voir §4. |
| D7 | **Identifiabilité** | Les poids sont **identifiés** par une observation O si W(O) est un point, **partiellement identifiés** si W(O) ⊊ Δ, **non identifiés** si W(O) = Δ. Indicateurs : l'aire relative a(O) et le diamètre de W(O). | 1 décision : 7,1 % ; 2 décisions : 0,9 % (figure §4.5). |
| D8 | **Rationalité limitée** | Décideur qui ne compare pas toutes les alternatives : ici une règle séquentielle myope, sans anticipation (Simon, 1955). | Décideur M-MYOPE (§8.3). |
| D9 | **Efficacité possible ou nécessaire** | Θ est l'ensemble des valeurs possibles des paramètres. p est **possiblement efficace** s'il existe θ ∈ Θ avec p ∈ E(θ), et **nécessairement efficace** si p ∈ E(θ) pour tout θ ∈ Θ (Bitran, 1980 ; Inuiguchi et Sakawa, 1996). | Jouet à ±20 % : les 4 chemins efficaces sont nécessairement efficaces ; les 2 dominés sont seulement possiblement efficaces. |
| D10 | **Robustesse d'une conclusion** | Une conclusion est robuste vis-à-vis d'un ensemble de variantes déclarées (valeurs des paramètres, modèle de hasard, normalisation, bornes) si elle reste vraie pour **toutes** ces variantes. Cadre général : optimisation discrète robuste (Kouvelis et Yu, 1997 ; Kasperski, 2008). | « Nécessairement efficace » est robuste vis-à-vis de Θ. |
| D11 | **Test mathématique ou test comportemental** | Un test mathématique (« p est-il efficace dans le modèle M ? ») a une réponse déterministe, sans taux d'erreur. Un test comportemental (« p a-t-il été produit par un optimisateur ? ») se juge par ses taux d'erreur α et β face à des modèles de décision explicites (§8.4). | Un chemin tiré au hasard peut être efficace. |

---

## 3. Résultat sur les intervalles

### 3.1 Énoncé

**Hypothèses.**
- **H1 (additivité)** : chaque critère est la somme des paramètres des éléments utilisés.
- **H2 (séparation)** : chaque paramètre intervient dans un seul critère, avec un sens connu.
- **H3 (rectangularité)** : Θ = Π_e [l_e, h_e], sans lien entre les paramètres.
- **H4 (ensemble admissible fixe)** : 𝒫 ne dépend pas de θ.
- **H5 (normalisation fixe)**, pour les énoncés sur W seulement : r ne dépend pas de θ.

**Scénarios extrêmes.**
- θ⁺(p) est le scénario favorable à p : P haut et D bas sur V(p), P bas et D haut ailleurs ; C bas sur A(p) et haut
  ailleurs.
- θ⁻(p) est le scénario défavorable à p : l'inverse.

**Proposition 1.** Sous H1–H4 :
- (i) p est possiblement efficace ⇔ p ∈ E(θ⁺(p)) ;
- (ii) p est nécessairement efficace ⇔ p ∈ E(θ⁻(p)).

### 3.2 Preuve

On note Adv_k(q, p; θ) l'avantage de q sur p pour le critère k, positif quand q est meilleur :
P(q) − P(p), D(p) − D(q) ou C(p) − C(q).

**Lemme 1 (annulation).**
Adv_k(q, p; θ) = Σ_{e ∈ E_k(q)∖E_k(p)} ± θ_e − Σ_{e ∈ E_k(p)∖E_k(q)} ± θ_e.

Les éléments communs à p et q s'annulent, et ceux qui n'appartiennent à aucun des deux n'interviennent pas. Cela
découle directement de H1–H2.

**Lemme 2 (extrémalité simultanée).** Pour tout θ ∈ Θ, tout rival q et tout critère k :
Adv_k(q, p; θ⁺(p)) ≤ Adv_k(q, p; θ) ≤ Adv_k(q, p; θ⁻(p)).

*Preuve.* Par le Lemme 1, l'avantage de q croît avec les paramètres « bons pour q » des éléments de q∖p et décroît
avec ceux de p∖q. θ⁻(p) donne à **tous** les éléments hors de p la valeur favorable au rival, et à tous ceux de p la
valeur défavorable à p. Il atteint donc le maximum pour tout q et tout k à la fois, puisqu'il ne dépend pas de q ;
θ⁺(p) atteint de même le minimum. Les deux scénarios appartiennent à Θ par H3 (ce sont des sommets de la boîte). ∎

**Preuve de (ii).**
- (⇒) θ⁻(p) appartient à Θ.
- (⇐) Supposons qu'il existe θ et q avec q ≻_θ p : Adv_k(q, p; θ) ≥ 0 pour tout k, avec une inégalité stricte.
  Par le Lemme 2, les mêmes inégalités valent en θ⁻(p), y compris la stricte. Donc q ≻ p en θ⁻(p), ce qui contredit
  p ∈ E(θ⁻(p)).

**Preuve de (i).**
- (⇐) θ⁺(p) appartient à Θ.
- (⇒) Si p ∈ E(θ) et que q domine p en θ⁺(p), le Lemme 2 transporte la dominance à θ, ce qui est contradictoire. ∎

### 3.3 Corollaires

| # | Énoncé | Preuve (idée) | Vérification *[pilote]* |
|---|---|---|---|
| **Cor. 1 — dépendances** | Si le vrai ensemble Θ′ est inclus dans la boîte Θ (paramètres liés), les verdicts « nécessairement efficace » et « nécessairement dominé » obtenus sur Θ restent **vrais** pour Θ′. En revanche, « possiblement efficace » peut être trop généreux et « non nécessaire » trop prudent. | Une propriété vraie pour tout θ ∈ Θ l'est pour tout θ ∈ Θ′ ⊆ Θ. | contre-exemples (a) et (b) |
| **Cor. 2 — arcs incertains** | Certains arcs peuvent exister ou non (H4 levée), et p n'utilise que des arcs certains. Alors p est possiblement efficace ⇔ p ∈ E en θ⁺(p) **sans** les arcs incertains ; p est nécessairement efficace ⇔ p ∈ E en θ⁻(p) **avec** tous ces arcs. | Avoir moins de rivaux ne peut qu'aider p ; les ensembles de rivaux sont emboîtés et indépendants des paramètres. | 4 925 tests, 0 violation |
| **Cor. 3 — poids (H5)** | W(p; θ⁻(p)) ⊆ W(p; θ) ⊆ W(p; θ⁺(p)) pour tout θ. Donc W⁻ = ∩_θ W = W(θ⁻) et W⁺ = ∪_θ W = W(θ⁺) (convexe). « Nécessairement supporté » prend le même sens qu'on lise ∀θ ∃w > 0 ou ∃w > 0 ∀θ, et équivaut à W(θ⁻) ∩ Δ° ≠ ∅. | Lemme 2 multiplié par w ≥ 0, avec r fixe. | 197 000 points, 0 violation |
| **Cor. 4 — ignorance totale de P et D** | Seul P_i, D_i ∈ [0, M] est connu (M > 0 quelconque) ; C est exact. (a) p est possiblement efficace ⇔ aucun q avec V(q) = V(p) n'a C(q) < C(p). (b) p est nécessairement efficace ⇔ pour tout q ≠ p, C(q) > C(p), ou V(q) = V(p) et C(q) ≥ C(p). **Ni l'un ni l'autre ne dépend de M.** | On applique θ±(p) : tout rival qui contient un sommet hors de p ou omet un sommet de p devient incomparable (θ⁺) ou dominant si son coût est au plus égal (θ⁻). | 1 506 tests, 0 désaccord ; 58 % de chemins possiblement efficaces, 3 % nécessairement |
| **Cor. 5 — ignorance partielle non bornée** | Une partie des sommets a P et D manquants dans [0, M], les autres paramètres sont connus ou bornés. Il existe un seuil fini M* (au plus la somme des grandeurs connues) au-delà duquel les verdicts **ne dépendent plus de M**. | Chaque Adv_k vaut a + b·M avec b entier et \|a\| ≤ M*. Pour M > M*, son signe est fixé par (b, a). | 20 instances, 2 423 chemins : 0 désaccord au-delà du seuil ; avec M = 10, 2 verdicts diffèrent de la limite |
| **Cor. 6 — biais commun d'échelle** | Si tous les coûts sont multipliés par un même facteur inconnu λ > 0 (par exemple une conversion d'unité commune), les verdicts de dominance, d'efficacité et de « supporté » ne changent pas. L'aire de W change. | C(q) ≤ C(p) ⇔ λC(q) ≤ λC(p). Pour W, la transformation projective du §4.4 s'applique. | contre-exemple (b) : la boîte se trompe, le traitement exact non |

### 3.4 Cas particuliers

- **ε = 0** : on retrouve l'efficacité ordinaire.
- **Un seul critère** (coût) : on retrouve la caractérisation classique des chemins possiblement ou nécessairement
  optimaux à données par intervalles, par scénarios extrêmes.
- **Boîte dégénérée sur un sous-ensemble de paramètres** : seuls les paramètres incertains basculent.

### 3.5 Contre-exemples quand une hypothèse tombe (vérifiés numériquement)

| Hypothèse levée | Construction | Ce qui échoue |
|---|---|---|
| (a) H2/H3 : paramètres liés | P_a = D_a = x ∈ [1, 3] ; un rival b de valeurs (3, 1) ; coûts égaux. | La boîte séparée dit « p possiblement efficace », alors que b domine p pour tout x. |
| (b) H3 : biais commun | C = λc, λ ∈ [0,8 ; 1,2] ; c(p) = 10, c(q) = 9 ; P et D égaux. | La boîte dit « p possible » (faux) et « q non nécessaire » (alors que q est nécessairement efficace). Le traitement exact est donné par le Cor. 6. |
| (c) H5 : normalisation dépendant des paramètres | A (P = 10, C = 10), B (9, 5), Z (P_Z ∈ [0, 8], C = 20), avec r = étendue sur **toutes** les alternatives. | Le scénario « favorable » P_Z = 0 donne W(A) = [0,769 ; 1], plus **petit** que W(A) = [0,4 ; 1] obtenu avec P_Z = 8. L'efficacité de Pareto, elle, n'est pas touchée. |

**Conséquence pour le protocole :** E2 utilise une normalisation **fixe** (§4.4), pour que H5 soit garantie.

### 3.6 Place dans la littérature

La Proposition 1 est une **adaptation** au cadre tri-critère des chemins de résultats classiques :
- caractérisations par scénarios extrêmes en optimisation combinatoire à données par intervalles (Yaman, Karaşan et
  Pınar, 2001 ; Kasperski et Zieliński, 2006, 2007 ; Kasperski, 2008) ;
- efficacité possible et nécessaire en programmation multiobjectif à intervalles (Bitran, 1980 ; Inuiguchi et Sakawa,
  1996).

**Elle ne sera pas présentée comme un théorème nouveau.**

Limite de vérification : pour ces références, seules les **métadonnées** (Crossref ou OpenAlex) ont été vérifiées,
pas le texte intégral. La formulation exacte de leurs énoncés n'est donc pas citée.

### 3.7 Vérifications *[pilote]*

| Vérification | Résultat |
|---|---|
| Proposition 1 contre des réalisations tirées dans la boîte (870 chemins, n = 9, ±30 %) | 348 000 comparaisons, 0 violation. Ces comparaisons **complètent** la preuve, elles ne la remplacent pas. |
| Jouet à ±20 % : les 2^14 sommets de la boîte plus 3 000 points intérieurs | 0 désaccord |
| Figure des régions W⁺ ⊇ W ⊇ W⁻ du chemin 0-1-2-3-4 | 87,5 / 73,2 / 28,1 % (`Audit/figures/dm2_toy_possible_necessary_regions.png`) |

---

## 4. Optimisation inverse, région compatible et identifiabilité

### 4.1 Géométrie

- W(p) est l'intersection de Δ avec |𝒫| − 1 demi-espaces fermés w·(g(p) − g(q)) ≥ 0. C'est un **polygone convexe**
  du triangle, éventuellement vide.
- Seules les contraintes venant des chemins **efficaces** sont nécessaires : si q″ ≻ q, la contrainte de q″
  implique celle de q pour w ≥ 0.
- Calcul exact : découpage successif du triangle (Sutherland–Hodgman), puis aire par la formule du lacet.
- Le test « supporté » est fait par programme linéaire : max z s.c. w·(g(p) − g(q)) ≥ 0 pour tout q ∈ E, w_k ≥ z,
  Σw = 1. Le chemin est supporté si z* > 10⁻⁹.

### 4.2 Les quatre formes de W(p)

| Forme | Signification | Exemple vérifiable à la main |
|---|---|---|
| vide | non supporté, ou dominé | 0-2-3-4 dans le jouet |
| point | p n'est optimal que pour **un seul** compromis | g = (1,0,0), (0,1,0), (0,0,1) et c = (⅓,⅓,⅓) : W(c) = {(⅓,⅓,⅓)} |
| segment | une direction des préférences est identifiée, pas l'autre | g(a) = (1,0,0), g(b) = (0,1,0), c = (½,½,0) : W(c) = {w₁ = w₂} ∩ Δ |
| aire > 0 | compatible avec un ensemble ouvert de compromis | 0-1-2-3-4 : 73,2 % |

Deux remarques :
- **Aire nulle ne veut pas dire non supporté** : un segment qui traverse Δ° est supporté.
- Un chemin dominé peut avoir un W non vide **sur le bord** de Δ (poids nul sur le critère où il est battu). C'est
  pourquoi le test utilise Δ°.

### 4.3 Solutions non supportées

Pour un p efficace non supporté, aucune pondération linéaire ne rationalise le choix. Cela **n'exclut pas** un
comportement optimisateur : un optimisateur sous budgets (O-EPS) peut choisir p.

Mesure continue complémentaire, l'écart d'optimalité minimal :
δ_W(p) = min_{w∈Δ} max_{q∈E} w·(g(q) − g(p)) ≥ 0, qui vaut 0 si et seulement si W(p) ≠ ∅.
C'est la forme « approchée » de l'optimisation inverse.

### 4.4 Normalisation

**Résultat.** Changer r en r′ revient à appliquer à Δ la transformation
φ(w)_k = (w_k r_k / r′_k) / Σ_j (w_j r_j / r′_j).

En effet, les inégalités sont homogènes en w : w·g_r(p) ≥ w·g_r(q) ⇔ φ(w)·g_{r′}(p) ≥ φ(w)·g_{r′}(q).

φ est une bijection **projective** de Δ sur lui-même. Elle envoie les droites sur des droites, l'intérieur sur
l'intérieur et les faces sur les faces.

| Propriété | Dépend de la normalisation ? |
|---|---|
| vacuité de W(p) | **non** |
| dimension de W(p) (point, segment, surface) | **non** |
| caractère supporté de p | **non** |
| inclusions entre régions | **non** |
| aire, diamètre, δ_W | **oui** |

**Règle adoptée (E2).** Normalisation fixe par cellule : r_cell est la médiane, sur 30 instances pilote (graines
900–929) de la cellule, des étendues idéal–nadir de l'ensemble efficace. Ces constantes sont calculées **avant** le
gel et publiées en annexe du protocole gelé.

Pourquoi cette règle :
- (i) H5 est garantie dans tous les scénarios d'incertitude (contre-exemple (c)) ;
- (ii) l'observateur n'utilise pas les vraies valeurs, qu'il ne connaît pas ;
- (iii) l'hypothèse de stabilité des préférences entre décisions d'une même cellule a un sens, parce que les unités
  sont communes.

Analyse de sensibilité : l'étendue idéal–nadir propre à chaque instance (I0 seulement).

### 4.5 Plusieurs décisions

- **H-STAB (stabilité des préférences)** : le même w, dans les mêmes unités r_cell, gouverne les k décisions.
  C'est une **hypothèse** : une seule décision ne permet pas de la vérifier.
- Sous H-STAB et I0, les poids compatibles forment W_k = ∩_j W(p_j), qui contient toujours le vrai w. Si W_k est
  vide, alors H-STAB ou le modèle de somme pondérée est **réfuté** pour cette suite de décisions.
- Figure `Audit/figures/dm2_two_decisions_intersection.png` *[pilote]* :
  - aires de 7,1 % et 9,3 % pour les deux décisions, 0,9 % pour l'intersection ;
  - le w simulé est bien dans l'intersection (vérifié) ;
  - l'intersection est **étroite mais longue** : l'aire seule cache qu'une direction reste peu identifiée. Le
    **diamètre** est donc ajouté comme indicateur.

**Indépendance statistique ou conditionnelle.**
- Indépendance statistique : P(X ∩ Y) = P(X) P(Y).
- Indépendance conditionnelle à Z : P(X ∩ Y | Z) = P(X | Z) P(Y | Z).
- L'une n'implique pas l'autre.

Pour O-WS, les choix dans k situations sont conditionnellement indépendants sachant w (ils sont même déterminés par
w). Ils sont en revanche **dépendants marginalement**, car w est commun. Donc β_k = ∫ Π_j 1[T(p_j(w)) = 1] dπ(w),
qui est **différent** de Π β_j. Pour R1 et R2, les tirages dans des situations distinctes sont indépendants : α_k = Π α_j.

Dans une campagne réelle, les situations elles-mêmes sont liées : la fin d'une étape est le départ de la suivante,
et l'information du décideur évolue. Le cas de k situations indépendantes d'E2 est une **idéalisation favorable**
(§17).

### 4.6 Erreurs de mesure et données manquantes

Avec r fixe, le Cor. 3 donne W⁻(p) ⊆ W(p) ⊆ W⁺(p). Pour k décisions, on utilise ∩_j W⁺_j (compatibilité possible)
et ∩_j W⁻_j (compatibilité nécessaire). C'est légitime parce que les paramètres de situations différentes sont
distincts.

### 4.7 L'aire comme indicateur d'identifiabilité

**Justification.**
- a(O) ∈ [0, 1] est la part des compromis encore compatibles avec ce qu'on a observé.
- Elle vaut 1 pour une observation sans information.
- Elle décroît quand les décisions s'accumulent (intersection).
- Elle est nulle si et seulement si W est de dimension inférieure à 2.

**Limites.**
- Elle dépend de la normalisation (§4.4) et du choix de la mesure uniforme sur Δ.
- Elle ignore la forme : d'où le diamètre en indicateur secondaire.

**Lecture probabiliste, uniquement conditionnelle.** Il faut **à la fois** adopter le modèle O-WS **et** l'a priori
w ~ Dirichlet(1, 1, 1). Alors a(p) est la probabilité que O-WS choisisse p, et l'a posteriori de w est uniforme sur
W(p).

**a(p) n'est pas une probabilité sur les préférences réelles du décideur.**

---

## 5. Typologie des incertitudes

| Type | Définition | Traitement dans E2 | Traitement dans Q4 | Interdit |
|---|---|---|---|---|
| Incertitude bornée | valeur inconnue, dans un intervalle justifié | I1, Proposition 1 | intervalle seulement si une source le justifie | inventer les bornes |
| Donnée complètement inconnue | aucune borne justifiée | I2-∞ et I3 (Cor. 4–5) : verdicts **indépendants** de toute borne | idem | imposer une borne arbitraire ; compter comme zéro |
| Donnée manquante | la valeur existe mais n'est pas dans les sources | I2 (fraction m de sommets) | « non documenté » ≠ « nul » ≠ « absent historiquement » | imputer zéro ou une moyenne |
| Erreur de mesure | valeur observée = valeur vraie + erreur | I1 : boîte construite autour de la valeur **observée**, ε pris comme hypothèse | idem | supposer la boîte centrée sur la vérité |
| Divergence entre sources | deux valeurs différentes | scénarios discrets, un par source ; l'enveloppe ne sert que de borne prudente (Cor. 1) | idem | moyenner ; convertir en probabilités sans justification |
| Incertitude sur les préférences | w inconnu | ensemble W, sans a priori ; aire et diamètre | idem | lire l'aire comme une probabilité sur les vraies préférences |
| Incertitude de modèle | modèle de décision, critères, graphe | 5 décideurs ; T-PE (peu dépendant du modèle) et T-WS (propre au modèle) ; conclusions énoncées modèle par modèle | le graphe des alternatives est-il connu ? | conclure hors du modèle |
| Dépendance entre paramètres | liens inconnus | aucune indépendance probabiliste supposée : la boîte est un **ensemble** ; Cor. 1 (prudence) et Cor. 6 (biais commun exact) | idem | présenter l'indépendance comme un fait historique |

Les bornes des expériences abstraites (ε, κ, le domaine [1, 10] de I2-b, la loi des erreurs) sont des **hypothèses
expérimentales**, déclarées comme telles.

---

## 6. Proposition 2 : la dégénérescence de la pondération égale

**Énoncé.** Si P_i et D_i ont la même loi, la même échelle et des poids égaux, alors la contribution nette d'un
sommet, (P_i − D_i)/s, est d'espérance nulle, et son écart-type est proportionnel à (1 − c). Le détour a un coût
positif. L'optimum tend donc vers le plus court chemin quand c augmente.

La preuve formelle reste **à rédiger**.

*[pilote]* Part des optima égaux au plus court chemin :

| Normalisation | n = 10 (ρ ≈ 0 / 0,7 / 0,92) | n = 12 (ρ ≈ 0 / 0,7 / 0,92) |
|---|---|---|
| ΣP / ΣD / n·C̄ | 47 / 67 / 80 % | 30 / 57 / 63 % |
| idéal–nadir | 57 / 77 / 80 % | 40 / 60 / 73 % |

Le phénomène est structurel. WS-eq est **retiré du classement** des algorithmes et conservé comme résultat pour Q2.

---

## 7. E1 : comparaison d'algorithmes (secondaire)

### 7.1 Question et hypothèses

**Question.** Sur OP-C et OP-CD, quelles méthodes atteignent l'optimum, à quel coût, et quels facteurs font la
difficulté ?

**Famille E1-A (confirmatoire, Holm sur 6 tests).** Pour chaque problème, le taux d'optimum attendu diffère-t-il
entre deux heuristiques ? Les paires sont glouton–recherche locale, glouton–recuit et recherche locale–recuit.

**Famille E1-B (confirmatoire, Holm sur 5 tests).** Effets principaux de log₂ n, de la densité, de ρ, de β et du
problème sur la réussite (GEE).

**Hypothèses secondaires (exploratoires) :**
- variabilité du recuit entre graines ;
- interaction ρ × problème (ρ ne devrait pas jouer sur OP-C, qui n'utilise pas D) ;
- temps de calcul ;
- rôle de la trivialité ;
- loi exponentielle.

### 7.2 Problèmes, faisabilité et non-trivialité

**Définitions.**
- **OP-C** : max P(p) s.c. C(p) ≤ B_C = (1 + β)·C(pcc). Le plus court chemin pcc en C est calculé par Dijkstra ; en
  cas d'égalité, on retient la plus petite suite de sommets.
- **OP-CD** : on ajoute D(p) ≤ B_D. B_D est fixé par la règle soumise en DM2.4 (voir ci-dessous).

**Faisabilité (preuve).**
- C(pcc) ≤ (1 + β) C(pcc) dès que β ≥ 0.
- D(pcc) ≤ B_D pour les deux règles.
- Le plus court chemin est donc toujours admissible. *[pilote]* : 48/48 instances.

**Activité de la contrainte D.** La contrainte est active si et seulement si D* > D(pcc), où D* est la difficulté de
l'optimum OP-C. Si D* ≤ D(pcc), OP-CD se réduit à OP-C. Ce cas est **signalé**, pas exclu. *[pilote]* : la
contrainte est active dans 91,7 % des cas.

**Règle de B_D, choisie avant l'expérience au vu du calibrage *[pilote]*, 48 instances, aucune heuristique :**

| Règle | OP-CD trivial | n = 10 | n = 30 | n = 60 | Temps PLNE max |
|---|---|---|---|---|---|
| v0.1 : max(D(pcc), D*/2) | 31,2 % | 62–75 % | 0–25 % | 0–25 % | 13,6 s |
| **proposée : (D(pcc) + D*)/2** | 20,8 % | 50–75 % | 0 % | 0 % | 26,8 s |

**Critère de trivialité, défini maintenant.** Un couple (instance, problème) est **trivial** si la valeur optimale
prouvée par la PLNE est égale à P(pcc) à 10⁻⁹ près. Dans ce cas, le glouton, qui part du plus court chemin, est
optimal mécaniquement.

**Toutes les instances sont conservées :**
- analyse principale sur **toutes** les instances ;
- analyse secondaire stratifiée, triviales et non triviales ;
- **aucun retrait** fondé sur les résultats des heuristiques.

*[pilote]* OP-C est trivial dans 8,3 % des cas, uniquement à n = 10 (50 % à β = 0,5). Le nombre médian de sommets de
l'optimum est de 5 / 9 / 8,5, contre 3 / 4 / 4 pour le plus court chemin.

**PLNE.**
- Objectif P **sans terme de départage**, car le départage 10⁻⁴ de la v1 peut en principe sacrifier du profit.
  *[pilote]* : aucun cas sur 32 instances.
- gapRel = gapAbs = 10⁻⁹, threads = 1, limite de 60 s.
- *[pilote]* : 96/96 statuts « Optimal ». Le temps maximal était de 8,5 s pendant qu'un autre calcul tournait en
  parallèle.

### 7.3 Générateur

| Paramètre | Rôle |
|---|---|
| c | **coefficient de mélange** : D = c·P + (1 − c)·U |
| ρ | **corrélation de population** visée ; c = ρ/(ρ + √(1 − ρ²)) pour la loi uniforme. Pour la loi exponentielle, c = ρσ_U/(σ_P√(1 − ρ²) + ρσ_U), avec σ_P = 3 et σ_U = √6,75. |
| r_emp | **corrélation empirique** sur les n − 2 sommets intermédiaires, enregistrée pour chaque instance |

*[pilote]* Écart-type de r_emp (ρ = 0,5) : 0,357 (n = 8), 0,297 (n = 10), 0,179 (n = 20), 0,095 (n = 60). Pour ρ = 0,5
à n = 10, l'intervalle 5–95 % va de −0,10 à 0,86.

À petite taille, le facteur ρ est donc une manipulation **faible**. r_emp est utilisé en covariable dans une analyse
**secondaire** ; l'analyse principale reste fondée sur le plan (ρ).

En v1, la « corrélation 0,7 » était en fait c = 0,7, soit ρ ≈ 0,92 (N-01).

### 7.4 Plan et tailles

**Bloc principal.** n ∈ {10, 15, 20, 30, 40, 60} × densité {0,15 ; 0,3} × ρ {0 ; 0,5 ; 0,9} × β {0,5 ; 1} × 10
répétitions = **720 instances**, soit 1 440 couples (instance, problème).

**Bloc de robustesse.** n = 20, loi exponentielle : 2 × 3 × 2 × 10 = 120 instances.

**Équilibre.** Le plan factoriel complet rend les facteurs **orthogonaux**. Les covariables réalisées (r_emp, nombre
d'arcs, trivialité) sont publiées, mais pas ajustées dans le modèle principal : ce sont des médiateurs possibles.

**Justification de 720 instances.**
- L'unité est l'instance.
- Puissance *[pilote, simulation]* du test de McNemar exact au seuil le plus strict de Holm (0,05/6), pour un écart
  de 5 points :
  - 0,78 avec des discordances de 10 % contre 5 % ;
  - 0,91 avec 8 % contre 3 % ;
  - 1,00 avec 15 % contre 5 % ;
  - à N = 240, seulement 0,21 à 0,79.
- Les cellules de 10 instances sont **descriptives** : la demi-largeur de l'intervalle de Wilson peut atteindre
  ±0,3.
- Les effets de taille passent par la régression sur l'ensemble des instances, et non par des tests taille par
  taille.

### 7.5 Équité et reproductibilité

- **Méthodes** : PLNE ; glouton ; recherche locale ; recuit avec **10 graines par instance**, graine = 100 × graine
  d'instance + r.
- **Paramètres figés** à leurs valeurs v1 : 3 000 itérations, T₀ = 0,5, α = 0,998, score normalisé par ΣP. Aucun
  réglage sur les instances confirmatoires.
- **Conditions d'exécution** : exécution séquentielle dans un seul processus, threads = 1, un passage de chauffe non
  chronométré.
- **Mesures de temps** : perf_counter (temps réel) et process_time (temps processeur). Pour la PLNE, la
  construction du modèle et la résolution sont chronométrées séparément.
- **Graines confirmatoires** : 1 000 000 + k, dans l'ordre documenté du plan. Elles sont disjointes des graines
  pilote (< 1000).
- **Sauvegarde et reprise** :
  - une ligne écrite et vidée sur disque par exécution ;
  - à la reprise, les exécutions déjà présentes sont sautées ;
  - l'empreinte de la configuration doit être identique.
- **Traçabilité** : versions logicielles, matériel, SHA-256 des fichiers source au lancement.
- **Contrôle de reproduction** : 5 % des instances, tirées au hasard, sont rejouées dans une copie propre ; les
  solutions doivent être identiques (les temps ne sont pas comparés).

**Matériel** : 12th Gen Intel Core i7-12650H (16 processeurs logiques), 15,7 Go de mémoire, Windows 11 Pro
10.0.26300.

**Logiciel** : Python 3.14.2, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2, matplotlib 3.11.2, PuLP 4.3.1, HiGHS (highspy)
1.16.1, shapely 2.2.0, networkx 3.7. statsmodels est **absent** (DM2.9).

### 7.6 Mesures

**Principale** : optimum atteint, c'est-à-dire chemin admissible et P ≥ P* − 10⁻⁶·max(1, P*). Pour le recuit, c'est
la part des 10 exécutions qui atteignent l'optimum.

**Secondaires** :
- écart relatif ;
- temps ;
- meilleur des 10 recuits ;
- écart-type entre graines ;
- trivialité ;
- activité de la contrainte D ;
- nombre de sommets de l'optimum ;
- r_emp.

### 7.7 Analyse

1. Taux par méthode et problème, avec intervalles de Wilson ; pour le recuit, bootstrap par instance.
2. **E1-A** : test de permutation apparié par signes (Pitman, 1937) sur les différences par instance. Pour deux
   méthodes binaires, il **coïncide** avec le test de McNemar exact (McNemar, 1947). Tests bilatéraux, correction de
   Holm (1979).
   - Taille d'effet : différence moyenne appariée, avec IC bootstrap sur 10 000 rééchantillonnages d'instances.
   - Effet minimal d'intérêt : ±0,05. On ne conclut à « pas de différence pertinente » que si l'IC à 95 % est
     entièrement compris dans (−0,05 ; 0,05).
3. **E1-B** : GEE logistique (Liang et Zeger, 1986), une ligne par exécution, grappe = instance, corrélation de
   travail échangeable (indépendance en sensibilité), erreurs-types robustes, rapports de cotes avec IC.
4. Écarts : médianes et IC bootstrap par instance.
5. Stratification par trivialité (secondaire).

---

## 8. E2 : testabilité (principale)

### 8.1 Questions et hypothèses

**Questions.**
- E2-Q1 : quels sont les taux de base sous le hasard ?
- E2-Q2 : les tests séparent-ils les modèles de décision ?
- E2-Q3 : quelle identifiabilité des poids ?
- E2-Q4 : quel est l'effet de l'information disponible ?
- E2-Q5 : quel est l'effet de la structure (taille, alternatives, densité, ρ) ?
- E2-Q6 : que changent plusieurs décisions ?

**Famille E2-A (confirmatoire, Holm sur 3 tests, bilatéraux).**
- **H2a** : le coefficient de log|𝒫| dans le logit fractionnaire de α_R1(T-PE, I0) est non nul (bloc principal).
- **H2a′** : à taille fixe et à longueur de chemin fixe (bloc en couches), le même coefficient est non nul.
- **H2b** : la moyenne appariée de α_R1 − α_R2 (T-PE, I0) est non nulle.

**Hypothèses d'estimation, avec seuils déclarés et IC simultanés à 97,5 %.**
- **H2c** : T-PE sépare mal l'optimisation globale de l'optimisation myope. Retenue si la borne supérieure de l'IC
  de la médiane de LR(O-WS contre M-MYOPE) est inférieure à 3, seuil de « preuve négligeable » de Kass et Raftery
  (1995).
- **H2d** : T-WS rejette une part non négligeable des choix d'O-EPS. Retenue si la borne inférieure de l'IC de
  1 − β_EPS(T-WS) dépasse 0,05.

**Correction de la v0.1.** H2e (l'aire décroît avec k) et H2f (sous I3, presque tout est possible) sont des
**conséquences mathématiques** : une intersection ne peut pas être plus grande, et le Cor. 4 décrit I3. Ce ne sont
donc plus des hypothèses à tester. Elles deviennent des **grandeurs à estimer** (k*, parts sous I3).

### 8.2 Instances et tailles

| Bloc | Plan | Instances | Rôle |
|---|---|---|---|
| Principal | géométrique ; n {8, 10, 12, 14} × d {0,2 ; 0,35 ; 0,5}, sauf (14 ; 0,5) × ρ {0 ; 0,5 ; 0,9} × **30** | 990 | effets conjoints |
| En couches | 16 sommets intermédiaires en 4 couches de 4 ; probabilité d'arc entre couches q {0,3 ; 0,5 ; 0,75 ; 1}, réparée pour que chaque sommet ait un arc entrant et un sortant ; ρ {0 ; 0,5 ; 0,9} × 30 | 360 | faire varier \|𝒫\| (au plus 256) **à taille fixe et à longueur fixe** : tout chemin visite 4 sommets |
| Robustesse | n = 12, d = 0,35, loi exponentielle, 3 ρ × 30 | 90 | loi des paramètres |

**Changement par rapport à la v0.1.** La v0.1 proposait 2×6, 3×4, 4×3 et 6×2. Ce dispositif a été abandonné, parce
que le nombre de chemins W^L n'y est pas monotone (36, 64, 81, 64) et que la longueur L varie en même temps.

**Justification de 30 répétitions.**
- *[pilote]* L'écart-type de α_R1 entre instances d'une cellule va jusqu'à 0,247.
- Pour une demi-largeur d'IC de 0,10 au plus, il faut m ≥ (1,96 × 0,25 / 0,10)² ≈ 24 ; on retient 30.
- 30 est aussi divisible en groupes de k = 2. Les instances qui restent quand k = 4 ou 8 sont déclarées non
  utilisées pour ce k.

**Énumération.**
- *[pilote, graines 900–929]* Maximum observé : 167 206 chemins pour n = 14, d = 0,35 (médiane 49 544), et 146 808
  pour n = 12, d = 0,5. Aucune instance n'atteint la limite de 2 × 10⁶.
- Toute instance confirmatoire qui la dépasserait serait **conservée et signalée**, son nombre publié.
- L'ensemble efficace est calculé par filtrage après tri, en O(|𝒫|·|E|).

**Échantillonnage.** Sous I1–I3, si |𝒫| > 5 000, α est estimé sur 2 000 chemins tirés selon le modèle nul. L'erreur
de Monte-Carlo est alors au plus de 0,011. Sous I0, α est toujours **exact**.

### 8.3 Décideurs simulés

| Code | Comportement | Hypothèses | Paramètres (lois) | Mécanisme | Égalités | Biais | Justification |
|---|---|---|---|---|---|---|---|
| O-WS | optimisation compensatoire globale | information complète ; utilité additive ; w fixe ; unités r_cell | w ~ Dirichlet(1,1,1), uniforme sur Δ (hypothèse expérimentale) | argmax w·g(p) | probabilité nulle ; sinon plus petite suite de sommets | ne choisit jamais un chemin non supporté ou dominé ; favorise les grandes régions W | Geoffrion (1968) ; base de l'optimisation inverse. Probabilités de choix **exactes** = aires |
| O-EPS | optimisation sous budgets | information complète ; budgets exogènes | b_D ~ U[D_min^E, D_max^E] et b_C ~ U[C_min^E, C_max^E] indépendants, retirés tant qu'aucun chemin n'est admissible (taux d'acceptation publié) ; 1 000 tirages | max P, puis min D, puis min C, puis plus petit indice | lexicographique, ce qui donne un choix efficace | peut choisir un chemin non supporté ; dépend de la loi des budgets | méthode ε-contrainte (Haimes et al., 1971 ; Ehrgott, 2005) |
| M-MYOPE | rationalité limitée, séquentielle | connaît seulement les successeurs immédiats et l'accessibilité de t | w ~ Dirichlet(1,1,1), r_cell ; 1 000 tirages | en u, avec l'ensemble S déjà visité : candidats K(u, S) = {v ∉ S : (u, v) ∈ A, t accessible depuis v dans G − S}, t compris ; on choisit le max de w_P P_v/r_P − w_D D_v/r_D − w_C C_uv/r_C | plus petit indice | peut choisir un chemin dominé ; aucune anticipation des coûts futurs | Simon (1955) ; même utilité que O-WS, appliquée localement |
| R1 | hasard sur les alternatives | aucun critère | — | uniforme sur 𝒫 | — | sur-pondère les chemins longs, plus nombreux | modèle nul classique pour la puissance des tests de rationalité (Becker, 1962 ; Bronars, 1987) |
| R2 | voyageur au hasard, pas à pas | aucun critère | — | uniforme sur K(u, S) ; π(p) = Π 1/\|K\| exact, > 0 pour tout p | — | favorise les chemins courts et peu ramifiés | modèle nul séquentiel ; la comparaison M-MYOPE contre R2 isole l'usage local des critères |

**Règle.** Un résultat qui ne tient que sous R1, ou que sous R2, est signalé comme tel.

**Stabilité sur k décisions :**
- O-WS et M-MYOPE gardent le même w ;
- O-EPS garde les mêmes quantiles de budget (u_D, u_C) ∈ [0, 1]², ramenés aux étendues de chaque instance.

### 8.4 Tests appliqués

| Test | Nature | Sous I0 | Sous I1–I3 |
|---|---|---|---|
| T-PE | mathématique : p ∈ E ? | oui ou non | trois verdicts : **N** (nécessairement efficace), **P** (seulement possiblement), **D** (nécessairement dominé). Deux tests binaires : T-PE-nec (N) et T-PE-pos (N ou P). |
| T-WS | mathématique : W(p) ∩ Δ° ≠ ∅ ? | programme linéaire | T-WS-nec avec W(θ⁻), T-WS-pos avec W(θ⁺) (Cor. 3) |
| δ_W | score continu | programme linéaire | — (secondaire, courbes ROC et aire sous la courbe) |

**Un test mathématique ne devient une preuve comportementale qu'à travers α, β et LR.** Ces quantités dépendent des
modèles nuls et alternatifs choisis. Être non dominé ne prouve pas un comportement optimisateur.

### 8.5 Information de l'observateur

| Code | Information | Mécanisme (hypothèses expérimentales) |
|---|---|---|
| I0 | exacte | — |
| I1 | erreur de mesure | valeur observée θ̂ = θ(1 + ε v), v ~ U[−1, 1], tiré une seule fois et réutilisé pour tous les ε (nombres aléatoires communs) ; boîte [θ̂/(1 + ε), θ̂/(1 − ε)], qui contient θ ; ε ∈ {0,05 ; 0,1 ; 0,2 ; 0,3 ; 0,5} ; s'applique à P, D et C |
| I2-∞ (**principal**) | P et D manquants sur une fraction m ∈ {0,25 ; 0,5 ; 0,75 ; 1} des sommets, **sans borne** (Cor. 5) | sommets manquants tirés au hasard, de façon emboîtée en m. Ce caractère aléatoire (MCAR) est une hypothèse : dans les sources, les manques ne le sont pas (§17). |
| I2-b (secondaire) | idem, mais bornés par [1, 10] | hypothèse « l'observateur connaît le domaine » |
| I3 | P et D entièrement inconnus (Cor. 4) ; C connu seulement par une borne basse | L_a = C_a / (1 + (κ − 1) z_a), z_a ~ U[0, 1] ; boîte [L_a, κ L_a] ; κ ∈ {1 ; 1,25 ; 1,5 ; 2}. κ = 1 donne exactement le Cor. 4. |
| Variante probabiliste | bruit uniforme comme en v1 | **seulement** pour la comparaison avec la v1 (N-02) |

### 8.6 Mesures

**Principales :**
- α_R1 et α_R2 de T-PE et T-WS (I0) ;
- LR_i (O-WS, O-EPS et M-MYOPE contre R1 et R2) ;
- β_EPS(T-WS) ;
- aire de W pour les choix d'O-WS ;
- sous I1–I3 : répartition des verdicts N / P / D pour O-WS et R1, en fonction de ε, m et κ.

**Secondaires :**
- aire sous la courbe ROC de δ_W ;
- diamètre de W ;
- k décisions : aire de ∩W, LR_k, part des intersections vides pour M-MYOPE et O-EPS (détection d'incohérence) ;
- variantes I2-b et probabiliste ;
- normalisation propre à chaque instance ;
- bloc de robustesse.

### 8.7 Analyse

- **Unité** : l'instance (le groupe pour k > 1). Les 1 000 tirages Monte-Carlo d'une instance ne sont **pas** des
  observations : ils ne règlent que la précision de β_i.
- **Rapport de vraisemblance.**
  - α_i = P(T = 1 | modèle nul, instance i) et β_i = P(T = 1 | modèle M, instance i). Les probabilités portent sur
    l'aléa du décideur (w, budgets ou tirage) et sur celui de l'observation (I1), **à instance fixée**.
  - LR_i = β_i/α_i est le facteur de Bayes de l'observation binaire « T = 1 » (Kass et Raftery, 1995). Il suppose
    que l'observateur connaît l'instance et son scénario d'information, et que le chemin observé vient de l'un des
    deux modèles.
  - On publie aussi (1 − β_i)/(1 − α_i), la valeur probante d'un échec du test.
- **α = 0.**
  - Calcul exact : tout chemin a une probabilité positive sous R1 et R2. Donc α_i = 0 ⇒ aucun chemin ne passe ⇒
    β_i = 0. LR vaut 0/0 : le test est **non informatif** dans cette instance, ce qui est compté à part.
  - Estimation par Monte-Carlo avec α̂_i = 0 : borne de Clopper–Pearson unilatérale à 95 %, soit 1 − 0,05^{1/2000}
    ≈ 0,0015, et LR_i ≥ β_i/α_sup.
  - On ne fait **jamais de moyenne** de valeurs infinies.
- **Résumés par cellule** : médiane de LR_i, et parts de LR_i ≥ 3, ≥ 20 et ≥ 150 (catégories de Kass et Raftery),
  avec intervalles de Wilson.
- **Régressions.** Logit fractionnaire (Papke et Wooldridge, 1996), une ligne par instance, erreurs-types robustes.
  Les données à plusieurs lignes par instance (modèles, ε) passent par une GEE groupée par instance.
- **Confusion entre taille et nombre d'alternatives.**
  - (i) Le bloc en couches sépare les deux par construction.
  - (ii) Le bloc principal inclut à la fois n et log|𝒫|, avec leur corrélation et le facteur d'inflation de la
    variance publiés.
  - (iii) La longueur moyenne des chemins est publiée.
  - (iv) |E| est traité comme médiateur.

### 8.8 Conditions minimales (sortie de E2, entrée de Q4)

| Condition | Définition (convention déclarée) |
|---|---|
| C-A alternatives | plus petit log\|𝒫\| tel que le α_R1 prédit par la régression soit ≤ 0,05, et de même pour R2 |
| C-B précision | plus grand ε pour lequel au moins 80 % des choix d'O-WS sont jugés N |
| C-C données manquantes | plus grand m pour lequel la médiane de LR(T-PE-nec ; O-WS contre R1) reste ≥ 3 |
| C-D décisions | plus petit k* tel que l'aire médiane de ∩W soit ≤ 10 % |

Les courbes complètes sont publiées, pour que d'autres seuils puissent être appliqués.

---

## 9. Principes statistiques communs

- **Unité statistique** : l'instance. Les répétitions internes (10 recuits, tirages Monte-Carlo) sont résumées par
  instance ou modélisées comme des grappes. On évite ainsi la pseudo-réplication (Hurlbert, 1984).
- **Intervalles** : Wilson (1927) pour les proportions ; Clopper–Pearson (1934) pour les comptes nuls ; bootstrap
  par instance pour les autres quantités.
- **Tailles d'effet** systématiques : différences appariées, rapports de cotes, LR.
- **Multiplicité** : Holm à l'intérieur de familles déclarées ici. Tout le reste est **exploratoire** et étiqueté
  comme tel.
- **Lecture des résultats** :
  - une absence de significativité n'est pas une absence d'effet : on n'affirme une équivalence que par l'IC et
    l'effet minimal d'intérêt ;
  - significatif ne veut pas dire important : on lit la taille d'effet.
- **Les résultats défavorables sont publiés** au même niveau que les autres.

---

## 10. Lien entre E2 et l'histoire : matrice de disponibilité

**Structure**, à remplir en DM4 :
- **Lignes** : les conditions issues d'E2 et des hypothèses H1–H5 :
  - graphe des alternatives ;
  - P et D par lieu ;
  - C par segment ;
  - bornes ;
  - nombre de décisions indépendantes ;
  - modèle de décision ;
  - stabilité des préférences ;
  - additivité ;
  - normalisation.
- **Colonnes**, une seule par case : disponible / manquant / incertain (borné **par une source**) / contradictoire /
  non identifiable / non vérifiable mathématiquement.
- **Contenu de chaque case** : la référence au passage (Arrien, Diodore, Plutarque ; Quinte-Curce s'il est obtenu).
  Chaque observation est vérifiée sur le texte.

**Règles.**
- On distingue occurrence, observation, redondance, contestation, estimation, manque et imprécision.
- Une absence n'est **jamais** convertie en zéro.
- Une relation entre deux lieux n'est **jamais** traitée comme la preuve d'une route.
- La provenance est tracée dans Neo4j : (:Observation)-[:SOURCED_FROM]->(:Passage) (DM5).
- **Aucun** score de ville, **aucun** itinéraire alternatif, **aucun** classement de cibles.

---

## 11. Règles d'exclusion et critères de validation

### 11.1 Exclusions

- **PLNE non prouvée optimale en 60 s** : le couple est exclu du calcul des taux, mais compté et publié par cellule.
  Si plus de 5 % d'une cellule est touchée, on relance ces cas avec une limite de 600 s et on publie les deux
  analyses.
- **Heuristique qui renvoie un chemin inadmissible** : échec, pas exclusion.
- **Plantage** : une seule relance. Sinon, l'incident est noté comme un **écart au protocole**. Toute correction de
  code est consignée au §19.
- **Instance au-delà de la limite d'énumération** : conservée et signalée.
- **Aucune exclusion** fondée sur la trivialité ou sur les résultats.

### 11.2 Critères de validation, conditions préalables à l'analyse

- Tous les tests de §12 passent.
- La PLNE est validée contre l'énumération pour n ≤ 12 : 100 % d'accord.
- La moyenne de r_emp est conforme à ρ, avec une tolérance de 3 erreurs-types de Monte-Carlo.
- Les probabilités π de R2 somment à 1 à 10⁻⁹ près.
- Les aires des W sur les choix d'O-WS somment à 1 à 10⁻⁶ près.

---

## 12. Validation indépendante

| Élément | Vérification |
|---|---|
| Proposition 1 et corollaires | tests automatiques : sommets et points intérieurs de la boîte (instances jouets) |
| R2 | somme égale à 1 ; comparaison avec 10⁵ marches simulées |
| Aire de W | calcul exact contre une grille fine et contre le programme linéaire |
| Cor. 5 | stabilité des verdicts pour M = M* + 1, 10M* et 1000M* |
| E1 | PLNE contre énumération ; rejeu de 5 % des instances dans une copie propre |
| Statistiques | recalcul de chaque modèle par une seconde méthode (scipy ou sandwich manuel) |
| Pilote | les taux de base 61,0 / 17,0 / 3,1 % (déjà recoupés avec `front_quality_raw.csv`) sont reproduits avec le nouveau code |

---

## 13. Pilote, confirmatoire, graines, gel et amendements

- **Graines pilote utilisées** : 0–29 et 100–119 (fondations), 900–929 (calibrage). Graines rng des scripts : 0, 900
  et 901.
- **Graines confirmatoires** : E1 à partir de 1 000 000, E2 à partir de 2 000 000 ; tests d'implémentation sur les
  graines pilote seulement.
- **Gel** : après validation définitive, cette version devient la v1.0. Elle est copiée sans changement de fond dans
  `experiments/PROTOCOL_v2.md` et dans `Audit/archive/10_DM2_Experimental_Protocol_v1.0_<date>.md`. Les SHA-256 sont
  consignés dans `Audit/08_Correction_Tracking.md`, avec l'annexe des constantes r_cell.
- **Amendements** : toute modification après le gel est inscrite au §19 avec sa date, sa raison, et l'indication
  « avant » ou « après » consultation de résultats confirmatoires. Une analyse modifiée après consultation devient
  **exploratoire**. Le protocole n'est jamais modifié dans le but d'obtenir des résultats plus favorables.

---

## 14. Archivage de la v1 (à exécuter après la validation)

`results/archive_v1/` contiendra :
- tous les résultats v1, y compris les fichiers `*_quick`, signalés comme **périmés** (P3-02) ;
- les configurations ;
- un instantané de `src/`, `experiments/` et `tools/build_nb*.py` ;
- un manifeste SHA-256 ;
- un `README` de provenance ;
- le tableau des conclusions (§15).

**Copie, sans suppression ni réécriture.** La v2 écrit uniquement dans `results/v2/`.

---

## 15. Conclusions v1 et leur traitement

| Conclusion v1 | Statut prévu (fixé après la v2) |
|---|---|
| « Recuit > recherche locale > glouton » | re-testée par problème (E1-A) |
| « Le taux baisse avec la taille » | re-testée (E1-B) |
| « Les heuristiques réussissent mieux avec corrélation » | re-testée avec ρ ; l'explication par le « paysage » est **abandonnée** dès maintenant (P1-03) |
| « PLNE optimale 240/240 » | re-vérifiée |
| couverture ε 40,2 % / somme pondérée 17,2 % | grille indépendante ; décomposition théorie / grille |
| sensibilité 93,7 → 48,0 % | recalculée sans la pondération dégénérée |

Chaque conclusion recevra l'un des statuts : initiale, **maintenue**, **révisée** ou **abandonnée**, avec sa
justification.

---

## 16. Fichiers, dépendances, calcul

- **Code** :
  - `instance.py` : ρ, loi exponentielle corrigée, graphes en couches ; l'ancienne interface est conservée.
  - `exact.py` : départage désactivable, paramètre threads.
  - nouveau `testability.py`.
  - `experiments/run_e1.py` et `experiments/run_e2.py`, avec reprise après interruption.
- **Dépendance** : statsmodels, version figée.
- **Calcul estimé** :
  - E1 ≈ 3 h, dont 14 400 exécutions de recuit ; PLNE < 30 s *[pilote]*.
  - E2 ≈ 2 à 4 h, dominé par I1–I3 sur les instances de plus de 10⁵ chemins.

---

## 17. Limites, incompatibilités et alternatives

| Point | Explication | Alternative retenue |
|---|---|---|
| Bornes pour les inconnues totales | des bornes inventées seraient arbitraires | Cor. 4–5 : verdicts sans borne ; I2-b seulement en hypothèse secondaire |
| Indépendance des décisions d'une campagne | impossible à obtenir | E2 donne une borne optimiste de l'identification ; à discuter en DM6 |
| Exactitude limitée à n ≤ 14 (et 16 en couches) | énumération | extrapolation prudente ; le graphe historique reste inconnu, ce qui est une conclusion de Q4 |
| Littérature lue sur métadonnées seulement | accès au texte intégral | pas de revendication de nouveauté ; vérification si l'utilisateur dispose d'un accès |
| Manques supposés aléatoires (MCAR) dans I2 | dans les sources, les manques ne sont pas aléatoires | limite déclarée ; scénario structuré possible en DM6 |
| OP-CD encore trivial à n = 10 (50–75 %) | petites instances | conservé et stratifié ; aucun retrait |
| statsmodels absent | GEE et logit fractionnaire | DM2.9 ; sinon, sandwich manuel avec scipy, plus fragile |
| Quinte-Curce non obtenu | sources | DM4 |
| Heuristiques E1 = celles de la v1 | pas l'état de l'art de l'Orienteering | E1 reste secondaire |

---

## 18. Sous-décisions DM2.1 à DM2.9

| # | Décision | Justification | Hypothèses | Limites | Changements après les remarques | Critère de validité |
|---|---|---|---|---|---|---|
| DM2.1 | E1 secondaire, E2 principale ; pilote et confirmatoire séparés | Q3 exige une mesure de la testabilité ; la v1 ne la mesurait pas | — | instances abstraites | hypothèses tautologiques (H2e, H2f) transformées en grandeurs à estimer | chaque résultat est rattaché à Q1–Q4 |
| DM2.2 | Définitions D1–D11 ; Proposition 1 avec Cor. 1–6 et contre-exemples ; présentée comme adaptation, non comme résultat nouveau | preuve complète ; les vérifications numériques la complètent | H1–H5 | métadonnées seulement pour la littérature | dominance corrigée ; Cor. 2, 5 et 6 ajoutés ; 3 contre-exemples | 0 violation dans tous les tests ; preuve relue |
| DM2.3 | Région W, aire et diamètre ; **normalisation fixe r_cell** ; H-STAB explicite | H5 garantie ; pas de fuite de la vérité ; unités communes | Dirichlet(1,1,1) comme référence | l'aire dépend de r | lecture probabiliste seulement conditionnelle ; indépendance conditionnelle et marginale distinguées | les invariances du §4.4 sont vérifiées |
| DM2.4 | E1 : OP-C et OP-CD, PLNE sans départage, **B_D = (D(pcc) + D\*)/2**, 720 + 120 instances, toutes conservées, trivialité pré-définie | trivialité OP-CD de 31 → 21 % *[pilote]* ; puissance ≈ 0,78–0,91 | paramètres v1 figés | petite taille encore triviale | ρ, c et r_emp distingués ; règles d'équité, de reprise et matériel documentés | les tests de §11.2 passent |
| DM2.5 | E2 : 5 décideurs (§8.3), blocs 990 + 360 + 90, T-PE, T-WS et δ_W | séparer taille, alternatives et modèles | lois déclarées comme hypothèses | n ≤ 14 | 30 répétitions ; graphes en couches 4×4 ; test mathématique et test comportemental distingués | sommes de probabilités correctes ; énumération complète |
| DM2.6 | Incertitude par ensembles (I1 autour de la valeur observée, I2-∞ principal, I2-b, I3) ; typologie du §5 | aucune borne arbitraire ; aucune loi sans justification | ε, κ et MCAR comme hypothèses | biais communs : Cor. 6 | boîte autour de la valeur observée et non de la vérité ; I2-∞ ajouté | Cor. 5 vérifié (seuil) |
| DM2.7 | Statistiques : unité = instance ; familles Holm E1-A (6), E1-B (5), E2-A (3) ; LR et règle α = 0 ; GEE et logit fractionnaire ; effet minimal 0,05 | éviter la pseudo-réplication et les fausses conclusions | — | puissance limitée par cellule | tailles justifiées par les données du pilote | analyses refaites par une seconde méthode |
| DM2.8 | Pré-enregistrement, gel v1.0 avec SHA-256, journal d'amendements, graines disjointes, archivage v1 par copie | traçabilité | — | — | archive datée avant les exécutions | les empreintes concordent |
| DM2.9 | Ajouter statsmodels ; matrice de disponibilité et provenance Neo4j (remplies en DM4 et DM5) | outils fiables ; Q4 sans invention | — | nouvelle dépendance | structure de la matrice définie dès maintenant | aucune valeur attribuée à une ville |

---

## 19. Journal des versions

| Version | Date | Contenu |
|---|---|---|
| 0.1 | 2026-12-11 | Proposition initiale (orientation validée par l'utilisateur) |
| A1 | 2026-12-11 18:40 | **Amendement après le gel, correction de code, aucun résultat consulté.** Pendant l'exécution, la cellule `lay_q0.5_r0.0` a échoué : `delta_w` (δ_W, mesure secondaire) recevait un ensemble de rivaux vide quand l'ensemble efficace ne compte qu'un chemin. Définition mathématique inchangée : sans rival, δ_W = 0. Correction : `if len(G) == 0: return 0.0`, avec un test. Le chemin de code n'est atteint que dans ce cas dégénéré ; les autres instances ne sont pas affectées. Les cellules en échec sont recalculées par la reprise de `run_e2.py`. Les empreintes de `testability.py` et de son test diffèrent donc de celles du gel (§21). |
| A2 | 2026-12-11 21:10 | **Complément de code d'analyse, aucun résultat E2 consulté.** `analyze_e2.py` ne produisait pas trois sorties pourtant prévues au §8.7 : la valeur probante d'un échec (1 − β)/(1 − α), les facteurs d'inflation de la variance de log\|𝒫\| et de n (point (ii)) et la longueur moyenne des chemins par cellule (point (iii)). Elles sont ajoutées, et le script a été vérifié sur les seules données pilote (graines 900+). Les tests et les seuils restent inchangés. Par ailleurs, la cellule `lay_q0.5_r0.0` a été recalculée à 21:04 avec le code A1 : l'instance en cause (répétition 29) n'a qu'un chemin efficace. La cellule `geo_n8_d0.2_r0.9` a échoué de la même façon (répétition 7, un seul chemin efficace) et a été recalculée à 21:35. |
| A3 | 2026-12-11 21:00 | **Analyse secondaire E1 précisée après l'analyse confirmatoire.** L'hypothèse secondaire « ρ ne devrait pas jouer sur OP-C » (§7.1) était codée par l'interaction r_emp × problème. Or r_emp dépend aussi des P réalisés, et ce codage ne teste donc pas directement l'hypothèse. Une estimation par problème, avec ρ puis r_emp, est ajoutée (`tools/exploratory_e1_by_problem.py`) et présentée comme **exploratoire**. Elle s'accompagne d'une vérification d'invariance : à graine fixée, le graphe, C et P ne dépendent pas de ρ. |
| A4 | 2026-12-11 21:24 | **Organisation du calcul, sans changement de méthode ; aucun résultat E2 consulté.** Les cellules `geo_n14_d0.35_r*` contiennent des instances de 351 399 à 568 811 chemins, au-delà du maximum pilote (167 206). Leur coût croît plus vite que linéairement (181 727 chemins : 4 523 s). `run_e2.py` traite les 30 répétitions d'une cellule sur un seul cœur. Les répétitions restantes de ces trois cellules sont donc calculées en parallèle par `tools/run_e2_reps_parallel.py`, avec la même fonction `process_instance`, puis fusionnées par `tools/merge_e2_reps.py`. Contrôle de déterminisme préalable : la répétition 2 de `geo_n14_d0.35_r0.0`, recalculée, donne une ligne identique hors durée. Les durées par instance de ces cellules ne sont pas comparables entre elles (charge différente). |
| A5 | 2026-12-11 21:41 | **Correction d'implémentation de H2c ; aucun résultat E2 consulté.** Le code excluait de la médiane de LR(O-WS contre M-MYOPE) les instances où β̂_MY = 0. Le LR y est très grand ; les retirer biaisait la médiane vers le bas, donc en faveur de H2c. β_MY étant estimé sur 1000 tirages, la règle du §8.7 pour une estimation Monte-Carlo nulle s'applique : LR ≥ β_OWS / (1 − 0,05^{1/1000}). La variante d'origine est publiée à côté, pour transparence. Le seuil et l'IC restent inchangés. Vérifié sur les données pilote. |
| A6 | 2026-12-11 21:43 | **Sortie de sensibilité ajoutée ; aucun résultat E2 consulté.** Pour C-C, la médiane de LR est calculée, comme le prévoit le §8.7, sur les instances informatives ; les instances non informatives (α = β = 0) sont comptées à part. Si ces dernières sont nombreuses, cette médiane surestime la testabilité. Ajouts : une variante où une instance non informative compte pour LR = 1, c'est-à-dire aucune preuve, ce qui est la valeur probante de l'observation « échec » quand α = β = 0, et la condition C-C recalculée avec cette variante. La définition principale de C-C reste inchangée. |
| A7 | 2026-12-11 23:53 | **Correction d'implémentation après lecture des résultats E2 confirmatoires.** Détection par l'indicateur de cohérence `somme_probas_OWS_ecart_max` = 0,18 du résumé d'analyse : la somme des probabilités de choix d'O-WS dépassait 1 dans 16 instances sur 1 440, et β_OWS dépassait 1. Cause : les données d'entrée étant arrondies (P et D à 0,01, C à 0,1), deux chemins distincts peuvent avoir exactement les mêmes critères (« jumeaux »). Leurs régions W sont identiques et étaient comptées deux fois. Le §8.3 supposait ces égalités de probabilité nulle ; il prévoit pour le reste « la plus petite suite de sommets ». Corrections, sans changement de définition : (1) `ows_choice_probabilities` donne la région commune au seul jumeau de plus petite suite de sommets ; (2) `ows_choose`, utilisé pour les groupes, départage aussi par cette suite et non plus par l'indice d'énumération, qui ne suit pas l'ordre lexicographique ; (3) `oeps_choose` compare les critères arrondis à 10⁻⁷, comme `efficient_mask`. Sans cela, l'ordre « max P, puis min D, puis min C, puis plus petit indice » était tranché par le bruit flottant dès que deux chemins efficaces avaient le même P en décimal (par exemple 43,4 et 43,400000000000006), jumeaux ou non : le chemin choisi n'était pas toujours celui de D minimal. Inventaires complets : `tools/correct_e2_twins.py scan` trouve 38 instances sur 1 440 avec des jumeaux efficaces, dont les 16 instances à somme > 1 ; `scan-eps` rejoue les 1 000 tirages de budgets de chaque instance avec l'ancien et le nouveau code et trouve 22 instances dont les choix d'O-EPS changent (242 tirages sur 1 440 000), dont 16 sans jumeau. Ces 54 instances sont recalculées avec la même fonction et les mêmes graines, et une comparaison champ par champ vérifie que seules les grandeurs qui dépendent d'O-WS ou d'O-EPS changent. Les groupes de leurs cellules sont recalculés. **Les analyses d'avant correction sont conservées** (`results/v2/e2/correction_A7/analyse_avant_A7/`) et leurs écarts avec les valeurs corrigées sont publiés dans `Audit/11`. Les grandeurs α (R1, R2) ne dépendent pas des décideurs : H2a, H2a′, H2b et C-A ne peuvent pas être modifiées par A7. **Résultat (2026-12-12)** : 0 écart hors des champs O-WS et O-EPS sur les 54 instances ; 80 valeurs du résumé sur 1 167 changent, la plus grande de 0,16 sur un LR médian de 32 ; H2c, H2d, C-A, C-B, C-C et C-D inchangées (`results/v2/e2/correction_A7/`). |
| **1.0** | **2026-12-11** | **Gel.** Validation définitive de DM2.1–DM2.9 ; précautions du §20 ; constantes r_cell (§20.7) ; empreintes (§21). |
| 0.2 | 2026-12-11 | Dominance corrigée ; preuve complète et Cor. 1–6 ; contre-exemples ; §4 complet avec figures ; typologie ; calibrages E1 et E2 *[pilote]* ; B_D par la règle du milieu (proposition) ; PLNE sans départage ; normalisation fixe ; I1 autour de la valeur observée ; I2-∞ ; graphes en couches 4×4 ; 30 répétitions ; LR et α = 0 ; H2e et H2f requalifiées ; familles de tests ; gel et archivage. **Non gelée.** |

**Références vérifiées (Crossref ou OpenAlex)**, en plus de `references/references.bib` :
- Afriat 1967, 10.2307/2525382
- Ahuja et Orlin 2001, 10.1287/opre.49.5.771.10607
- Becker 1962, 10.1086/258584
- Bitran 1980, 10.1287/mnsc.26.7.694
- Bronars 1987, 10.2307/1913608
- Chan, Mahmood et Zhu 2025, 10.1287/opre.2022.0382
- Clopper et Pearson 1934, 10.1093/biomet/26.4.404
- Geoffrion 1968, 10.1016/0022-247x(68)90201-1
- Holm 1979 (OpenAlex)
- Hurlbert 1984, 10.2307/1942661
- Inuiguchi et Sakawa 1996, 10.1016/0165-0114(95)00169-7
- Kass et Raftery 1995, 10.1080/01621459.1995.10476572
- Kasperski 2008, 10.1007/978-3-540-78484-5
- Kasperski et Zieliński 2006, 10.1016/j.ipl.2005.11.001
- Kasperski et Zieliński 2007, 10.1109/fuzzy.2007.4295381
- Kouvelis et Yu 1997, 10.1007/978-1-4757-2620-6_2
- Liang et Zeger 1986, 10.1093/biomet/73.1.13
- McNemar 1947, 10.1007/bf02295996
- Papke et Wooldridge 1996, 10.1002/(SICI)1099-1255(199611)11:6<619::AID-JAE418>3.0.CO;2-1
- Pitman 1937, 10.2307/2984124
- Simon 1955, 10.2307/1884852
- Varian 1982, 10.2307/1912771
- Wilson 1927, 10.1080/01621459.1927.10502953
- Yaman, Karaşan et Pınar 2001, 10.1016/s0167-6377(01)00078-5

---

## 20. Précisions du gel (v1.0)

### 20.1 Normalisation et référentiel commun

- **Intersections** (décisions multiples) : elles ne sont calculées qu'**à l'intérieur d'une cellule**. Toutes les
  régions intersectées y sont exprimées dans le même référentiel r_cell. Les groupes de k décisions sont formés
  dans une même cellule (§8.6).
- **Comparaisons entre cellules.** On ne compare entre cellules, à titre inférentiel, que des propriétés
  **invariantes par changement de normalisation** (§4.4) :
  - vacuité ;
  - dimension (vide, point, segment, surface) ;
  - caractère supporté ;
  - taux α et β de T-PE et de T-WS ;
  - rapports de vraisemblance.

  Les **aires et diamètres** sont des grandeurs propres à chaque référentiel : entre cellules, ils sont publiés
  comme **descriptifs**, avec la mention « dans le référentiel de la cellule ». Aucune conclusion confirmatoire
  n'en est tirée.
- **Classement des régions.** Elles sont classées en quatre catégories :
  - vide ;
  - point (non vide, aire nulle) ;
  - segment (non vide, aire nulle) ;
  - surface (dimension complète).

  Tolérances de calcul :
  - fusion des sommets à 10⁻⁹ ;
  - aire relative > 10⁻¹⁰ pour « surface » ;
  - marge du programme linéaire > 10⁻⁹ pour « supporté ».

  Une région d'aire nulle peut être supportée (exemple du segment, §4.2) : les deux classements sont publiés.

### 20.2 Trivialité (E1)

- Toutes les instances du plan sont conservées. Aucune règle de sélection n'est modifiée après observation des
  performances.
- Chaque résultat d'E1 est présenté trois fois : **global**, **instances triviales**, **instances non triviales**
  (critère du §7.2).
- **Étude de cas OP-CD à n = 10** : taux de trivialité, taux de réussite des méthodes dans chaque strate, et part
  du profit collectée par l'optimum par rapport au plus court chemin.

### 20.3 Domaine des paramètres complètement inconnus

- **Domaine admissible.** Un paramètre de profit ou de difficulté complètement inconnu prend ses valeurs dans
  **ℝ₊ = [0, +∞)**. La non-négativité fait partie de la **définition du modèle** (P_i ≥ 0, D_i ≥ 0) ; ce n'est pas
  une borne choisie.
- **Extension du corollaire 5 à ce domaine non borné.**
  - « Possiblement efficace sur [0, ∞) » signifie qu'il existe M tel que le chemin est possiblement efficace sur
    [0, M]. Cette propriété croît avec M.
  - « Nécessairement efficace sur [0, ∞) » signifie que le chemin est nécessairement efficace sur [0, M] pour
    tout M. Cette propriété décroît avec M.
  - Les deux sont constantes pour M > M*. Elles sont donc égales au verdict calculé avec un M fini quelconque
    supérieur à M*.
- **Implémentation** : M = 10·(M* + 1), avec M* majoré par la somme des grandeurs connues
  (`testability.unbounded_M`).
- **Scénario I3** : profit et difficulté sont inconnus partout (M* = 0 pour ces critères), donc tout M > 0
  convient (corollaire 4) ; on prend M = 1000.
- **Variante I2-b** (bornes [1, 10]) : c'est une **hypothèse expérimentale**, celle du domaine du générateur
  uniforme. Elle n'est pas définie pour le bloc exponentiel, dont le profit n'a pas de borne supérieure, et n'y est
  donc pas calculée.

### 20.4 Conditions d'application de la Proposition 1 et des corollaires, expérience par expérience

| Expérience | H1 additivité | H2 séparation | H3 boîte | H4 𝒫 fixe | H5 r fixe | Résultats invoqués |
|---|---|---|---|---|---|---|
| E2-I1 (erreur ±ε) | oui (construction) | oui | oui : bornes indépendantes par paramètre | oui : aucun arc incertain | oui (r_cell) | Prop. 1 ; Cor. 3 pour T-WS |
| E2-I2-∞ | oui | oui | oui | oui | sans objet (T-PE seulement) | Prop. 1, Cor. 5, §20.3 |
| E2-I2-b | oui | oui | oui | oui | sans objet | Prop. 1 |
| E2-I3 | oui | oui | oui | oui | sans objet | Prop. 1, Cor. 4 (κ = 1) |
| Décisions multiples (I1, ε = 0,2) | oui | oui | oui, par situation ; situations disjointes | oui | oui (une cellule = un r) | Prop. 1, Cor. 3 |
| Q4 (historique) | **à vérifier** (DM6) | **à vérifier** | **non garanti** : biais communs, sources liées | **non** : réseau inconnu | à définir | Cor. 1 (prudence), Cor. 2, Cor. 6 ; aucune généralisation automatique |

- **Contrôle interne exécuté dans E2.** La vraie valeur est toujours dans la boîte. Pour chaque chemin évalué, on
  vérifie donc que « N » implique « efficace » et que « D » implique « dominé ». Le nombre de violations est
  enregistré (`soundness_violations`) et doit être nul.
- **Non calculé (aucune généralisation hors hypothèses).** T-WS sous I2-∞ et sous I3 n'est pas calculé. Le
  corollaire 5 garantit l'indépendance vis-à-vis de M pour la **dominance**, mais aucun résultat équivalent n'est
  démontré pour les régions de poids, dont les coefficients sont affines en M.
- **Corollaire 6** : il n'est utilisé que dans l'analyse théorique et dans Q4. Les expériences n'introduisent pas
  de biais commun.

### 20.5 Ajustements d'implémentation décidés avant les exécutions

Ces ajustements découlent des essais sur graines pilote. Aucun ne dépend d'un résultat confirmatoire.

| Point | v0.2 | v1.0 | Raison |
|---|---|---|---|
| Échantillon α sous I1–I3 si \|𝒫\| > 5000 | 2000 chemins par modèle nul | **1000** | temps de calcul : environ 7,5 ms par verdict sur 56 000 chemins ; erreur de Monte-Carlo ≤ 0,016 |
| Borne de Clopper–Pearson quand α̂ = 0 | 1 − 0,05^{1/2000} | **1 − 0,05^{1/1000} ≈ 0,0030** | conséquence de la ligne précédente |
| T-WS sous incertitude (secondaire) | I1–I3 | **I1 seulement, ε ∈ {0,1 ; 0,3}, instances avec \|𝒫\| ≤ 5000, 100 chemins par modèle nul** | coût : un ensemble efficace à recalculer par scénario ; I2 et I3 exclus (§20.4) |
| δ_W et ROC (secondaire) | non précisé | échantillon de 300 chemins par modèle nul | — |
| Tirages Monte-Carlo O-EPS et M-MYOPE | 1000 | 1000 (inchangé) | — |
| Décisions multiples | k ∈ {1, 2, 4, 8} | k ∈ {2, 4, 8}, 200 tirages par groupe ; k = 1 lu au niveau des instances | — |
| Défaut corrigé avant les exécutions | — | `efficient_mask` : un point dominé à 10⁻¹⁵ près pouvait rester classé efficace. Corrigé (tri sur valeurs arrondies, retrait des points dominés) et couvert par un test contre la force brute. Les fronts v1 (`pareto.py`, comparaison de toutes les paires) ne sont pas concernés. | détecté par le test de la Proposition 1 |
| Essais d'implémentation | — | 3 instances pilote E1 (n = 10, graines 900–902) et instances pilote E2 (graines 900–907) exécutées dans le répertoire temporaire. Ce ne sont pas des résultats. | vérification du code |

### 20.6 Graines

- **E1** : graine = 1 000 000 + k. k est le rang dans l'ordre de `experiments/run_e1.py::design()` : plan
  principal de 720 instances dans l'ordre n, densité, ρ, β, répétition, puis bloc exponentiel de 120 instances.
  Recuit : 100·graine + r, pour r = 0…9.
- **E2** : graine = 2 000 000 + 1000·indice_de_cellule + répétition. L'ordre des cellules est celui de
  `experiments/e2_design.py::cells()`, soit 48 cellules × 30 répétitions = 1 440 instances. Les tirages internes
  utilisent `SeedSequence([graine, étiquette])`.
- **Graines pilote** : < 1000. Elles ne sont jamais utilisées en confirmatoire.

### 20.7 Configurations figées

| Fichier | Contenu |
|---|---|
| `experiments/run_e1.py` | plan E1, paramètres des méthodes, critère de réussite, règle B_D |
| `experiments/e2_design.py` | cellules E2, générateurs, graines |
| `experiments/run_e2.py` | scénarios ε, m, κ ; tailles d'échantillon ; décideurs ; décisions multiples |
| `experiments/normalisation_rcell.json` | constantes r_cell des 48 cellules (médianes sur les graines pilote 900–929) |
| `src/optimization/testability.py`, `instance.py`, `exact.py` | méthodes |

### 20.8 Hypothèses confirmatoires, métriques, statistiques, exclusions, validation, limites

Rien n'a changé par rapport aux §7–§17 :
- hypothèses : familles E1-A (6 tests), E1-B (5) et E2-A (3), Holm ;
- hypothèses d'estimation H2c et H2d ;
- métriques principales et secondaires : §7.6 et §8.6 ;
- statistiques : §7.7, §8.7 et §9 ;
- exclusions et critères de validation : §11 ;
- limites : §17, complétées par le §20.9.

### 20.9 Limites ajoutées au gel

- **Bibliographie.** Le texte intégral des références sur les intervalles n'a pas pu être lu.
  - OpenAlex signale Yaman et al. (2001) et Geoffrion (1968) en accès « bronze », mais l'éditeur refuse l'accès
    automatique (HTTP 403).
  - Kasperski (2008), Kasperski et Zieliński (2006), Inuiguchi et Sakawa (1996) et Bronars (1987) sont en accès
    fermé.
  - Le positionnement du §3.6 repose donc sur les **titres et métadonnées** seulement. Aucun énoncé de ces travaux
    n'est cité. Une vérification avec un accès de bibliothèque reste à faire.
- **Concurrence entre calculs.** E1 et E2 tournent en même temps sur la même machine : E1 sur un fil séquentiel,
  E2 sur au plus 11 processus.
  - Les **temps** d'E1 sont donc mesurés sous charge. C'est une métrique secondaire.
  - Un sous-échantillon de 5 % des instances est rechronométré seul après les exécutions (§12).
  - Les solutions ne dépendent pas de la charge (graines fixées).

## 21. Empreintes au gel

Les empreintes SHA-256 des fichiers figés sont consignées dans `experiments/PROTOCOL_v2_SHA256.txt`, écrit au
moment du gel. L'empreinte du présent document figé y figure également, ainsi que celle de sa copie
`experiments/PROTOCOL_v2.md` et de l'archive `Audit/archive/10_DM2_Experimental_Protocol_v1.0_2026-12-11.md`.
