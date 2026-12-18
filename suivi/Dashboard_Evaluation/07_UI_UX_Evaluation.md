# 7. Design, ergonomie et expérience utilisateur

**Preuves** : captures pleine page des 18 pages, en deux modes, à 1 600 px ; captures à 1 280, 1 024 et 768 px
(`t_resp_*`) ; `evidence/tour_presentation.json` (hauteurs, widgets) ; `affichage_largeurs.json` ; contrastes calculés
à partir de `theme.py` et `.streamlit/config.toml`.

## 7.1 Audit visuel

| Aspect | Constat | Appréciation |
|---|---|---|
| Identité graphique | Charte propre et constante : barre latérale bleu nuit (#142C3D), fond parchemin (#FBF8F1), titres serif, accents or et brique, badges de nature du résultat (vert « Données historiques », or « Démonstration mathématique », bleu « Expérience sur instances synthétiques », brique « Résultat confirmatoire ») | ✔ Ne ressemble pas à un Streamlit par défaut |
| Typographie | Titres serif lisibles ; corps sans serif. **Petits textes** : sources et légendes à 0,82 rem, légendes Plotly des réseaux d'environ 10–11 px | ◐ |
| Couleurs | Palette cohérente, sauf les réseaux de la page Aide à la décision (bleu et or) contre ceux de la Cartographie (rouge, vert, orange) (D-21) | ◐ |
| Contrastes | Texte principal 13,6:1 ✔. Sources grises 4,09:1 (3,78:1 dans les encadrés) et badge blanc sur or 2,88:1 : sous le seuil WCAG AA de 4,5:1 (D-36) | ◐ |
| Espacements, alignement | Grille Streamlit propre ; indicateurs alignés ; puces de filtres tronquées dans la Cartographie (D-30) | ◐ |
| Proportions | À 1 600 px, le contenu occupe 1 140 px (barre latérale de 300 px et marges). La Cartographie coupe cet espace en deux colonnes : carte de 590 px à 1 600 px de large, 423 px à 1 280 px, 286 px à 1 024 px (D-11) | ✘ pour la page phare |
| Menus et navigation | 18 pages en 5 groupes ; **seules 10 visibles** (« View 8 more ») ; les pages du sujet sont cachées (D-04). Les noms des groupes reflètent l'historique du projet (« Le sujet », « Résultats », « La réponse ») plutôt que le sujet du professeur | ✘ |
| Cartes | Carte historique soignée mais surchargée, avec toutes les couches ; carte de la page Logistique vide ; cartes de l'Atlas soignées mais redondantes (D-18, D-19, D-27) | ◐ |
| Graphiques | Bons graphiques scientifiques (forêts d'IC, LR sur échelle logarithmique avec seuils, carte de chaleur arc × mois). Schéma Neo4j illisible ; graphique des compromis trompeur (D-07, D-09) | ◐ |
| Tableaux | Nombreux ; certains illisibles car tronqués (paramètres bruts dans « Étapes réellement exécutées ») ; formats numériques hétérogènes (D-29) | ◐ |
| Indicateurs (KPI) | Cartes sobres, chiffres en gras, libellés explicites ; 4 ou 5 par page | ✔ |
| Légendes | Généralement présentes et précises (« vert = eau disponible, gris = inconnue, rouge = absente ») ; une pastille invisible (D-14) | ◐ |
| Densité d'information | Très forte : encadrés « Lecture », « Limites », « Source » sur presque chaque bloc. Honnête, mais lourd en démonstration | ◐ |
| Cohérence entre pages | Charte cohérente ; **récit incohérent** (deux problématiques, deux parcours, deux matrices) | ✘ (D-01, D-10) |
| Lisibilité selon l'écran | Aucun débordement horizontal (la largeur du contenu égale celle de la zone) ; la barre latérale garde 300 px même à 768 px, il ne reste alors que 468 px pour le contenu | ◐ |

## 7.2 Recherche ciblée des défauts demandés

| Défaut recherché | Trouvé ? | Où |
|---|---|---|
| Espaces inutilement vides | Oui | Carte de la page Logistique (carré presque vide) ; moitié basse de la carte historique (Arabie, océan) ; graphique des compromis à 2 points sur 800 px |
| Textes trop petits | Oui | Sources et légendes (0,82 rem, gris) ; légendes des schémas de réseau |
| Graphiques trop chargés | Oui | Carte historique avec toutes les couches ; schéma du graphe Neo4j |
| Tableaux difficiles à interpréter | Oui | « Étapes réellement exécutées » (dictionnaire Python tronqué) ; « Exemples calculés à la main » ([[6, 2], [7, 1]]) |
| Pages trop longues | Oui | Testabilité 9 022 px ; E2 4 419 px ; Neo4j 4 243 px ; Atlas 4 099 px ; E1 3 903 px |
| Informations répétitives | Oui | Carte historique sur 4 pages ; comparaison de scénarios sur 2 pages ; résultats E2 sur 3 pages |
| Éléments mal alignés | Peu | Légendes Plotly décalées sous les schémas de réseau, de largeur différente de la figure |
| Couleurs incohérentes | Oui | Réseaux de la page Aide à la décision contre ceux de la Cartographie |
| Interface de type « notebook converti » | Oui, en partie | Données et qualité, E1, E2, Testabilité : suite verticale de blocs titre, graphique, lecture, source, sans hiérarchie ni onglets. Les pages Aide à la décision, Cartographie et Laboratoire sont, elles, de vraies interfaces |
| Libellés non traduits | Oui | « View 8 more », « Choose options », « Remove » (D-28) |
| Retour visuel pendant un calcul long | Non | PLNE de 70 à 168 s sans indicateur dans la page (D-13) |

## 7.3 Ergonomie de démonstration (vidéoprojecteur à 1 280 × 800)

- **Accueil** : le titre et la problématique sont visibles ; les questions Q1–Q4 suivent. Aucun visuel.
- **Cartographie** : le premier écran ne montre que le titre, la légende, 5 indicateurs et le début des filtres. **Ni la
  carte ni le réseau.**
- **Aide à la décision** : l'encadré « Nature », la liste et les 4 indicateurs occupent le premier écran ; les scénarios
  commencent plus bas.
- **Barre latérale** : 300 px fixes ; sur un écran de 1 280 px, le contenu n'a plus que 980 px.

**Recommandation** :
- prévoir un « mode soutenance » : barre latérale repliée, onglets au lieu de colonnes, encadrés « Lecture » repliés ;
- ou, à défaut, répéter la démonstration à 1 280 px avant la soutenance.

## 7.4 Appréciation

- **Points forts** : une identité visuelle professionnelle et propre au projet, qui ne fait pas « interface générique
  d'IA ». Indicateurs et encadrés bien conçus. Une vraie interface d'exploration (laboratoire, décision, carte).
- **Points faibles** : une **architecture de l'information** pensée par l'auteur (ordre chronologique des travaux) et
  non pour le lecteur (le sujet du professeur) ; des pages longues ; des finitions inégales ; une page phare inadaptée
  aux écrans de projection.

**Notes** :
- design et expérience utilisateur : **11/20** ;
- interactivité et ergonomie (barème) : **1/2**.
