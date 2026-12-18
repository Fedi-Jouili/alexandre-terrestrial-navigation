# D-08 — Clic sur la carte historique : validation dans le navigateur (17 décembre 2026)

Instance : code corrigé, `http://127.0.0.1:8503`, Neo4j en service. Edge sans fenêtre, clic souris réel au pixel où
MapLibre projette le marqueur.

## Cause du défaut initial (diagnostic sur une copie instrumentée, hors projet)

1. **La figure changeait après chaque clic** (l'épisode choisi passait en or). Streamlit réinitialisait alors la
   sélection, et le clic suivant arrivait vide.
2. **Plusieurs calques se superposaient au même lieu** : étape d'itinéraire, halo d'incertitude, épisode. Le point capté
   pouvait appartenir à un calque sans identifiant de fiche (`customdata` nul), ou à l'étape plutôt qu'à l'épisode.

## Correctif

- **Figure indépendante de la sélection** : la sélection est montrée dans la fiche, plus dans la figure.
- **Chaque calque cliquable porte un identifiant** : épisode, lieu, tronçon ou point climatique. La fonction
  `cartes.cible_du_clic` choisit l'objet, avec priorité à l'épisode.
- **Un seul marqueur cliquable par lieu** : une étape qui est aussi le lieu d'un épisode est laissée à l'épisode, et la
  fiche de l'épisode cite les itinéraires qui y passent.
- **La liste « fiche d'un épisode » reste disponible** : son rappel (`on_change`) marque la sélection courante de la
  carte comme déjà traitée.

## Résultats (clics successifs dans la même session)

| Clic sur | Fiche ouverte |
|---|---|
| E12 Gaugamèles (premier clic de la série, 2 s après le chargement) | **aucune** : la fiche initiale reste affichée (clic perdu) |
| E07 Bataille d'Issos | Bataille d'Issos — 333 av. J.-C. |
| E23 Traversée de la Gédrosie | Traversée de la Gédrosie — 325 av. J.-C. |
| E16 Persépolis (épisode et étape d'itinéraire au même lieu) | Persépolis — 330 av. J.-C. |
| E20 Bataille de l'Hydaspe | Bataille de l'Hydaspe — 326 av. J.-C. |
| E15 Portes persiques | Portes persiques — 330 av. J.-C. |
| Étape pleiades:59987 | Patala/Minnagar — étape d'un itinéraire décrit |
| Étape pleiades:29718 | Phra(da)/Prophthasia/Frakh-kar-Peroz — étape d'un itinéraire décrit |
| Étape pleiades:961886 | Bactra/Zariaspa — étape d'un itinéraire décrit |

Série enregistrée : **8 clics pris en compte sur 9**. Tous les clics suivant le premier sont pris en compte.

## Premier clic après le chargement

Test dédié, E12 Gaugamèles, sur 4 chargements de page distincts (attente de 6 s, 6 s, 1 s et 1 s) : **4 sur 4** fiches
ouvertes au premier clic. Sur l'ensemble des essais après correction, **6 premiers clics sur 8** ont été pris en compte : un
échec juste après un redimensionnement de la fenêtre (capture), un échec sans cause identifiée. **Limite restante** : le tout
premier clic après le chargement peut, rarement, être perdu ; recliquer suffit.

Un autre cas est distinct : deux marqueurs presque superposés, comme une étape proche du grand halo d'incertitude de la
Gédrosie. Plotly retient alors le marqueur qu'il juge le plus proche, et la fiche ouverte peut être celle du voisin
(capture `c18_04_limite_clic_etape_pres_du_halo_gedrosie.png`). Le zoom (molette) ou la liste « fiche d'un épisode »
lève l'ambiguïté. En dehors de ces deux cas, les clics suivants n'ont jamais échoué.

Fichier détaillé : `validation_clics_carte.json`. Captures : `screenshots/c18_03_fiche_apres_clics_successifs.png`,
`c18_03b_fiche_episode_persepolis_itineraires.png`.
