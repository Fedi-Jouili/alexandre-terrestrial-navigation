"""Résolution interactive avec statuts explicites (tableau de bord ; correctifs D-03 et D-13 de l'évaluation).

- Méthode principale : l'étiquetage, exact sur l'horizon et rapide (quelques millisecondes). Il conclut toujours :
  solution optimale ou infaisabilité démontrée.
- Contrôle indépendant : la PLNE espace-temps (SCIP), lancée SUR DEMANDE avec une limite de temps interactive.
  Son statut est affiché tel quel ; une limite de temps n'est jamais présentée comme une infaisabilité.

Les protocoles gelés (A/B/C, banc d'essai) n'utilisent pas ce module : ils appellent `model.plne` avec son comportement
d'origine (limite de 120 s, `detail=False`).
"""
from __future__ import annotations

import time

from . import model as lm
from . import statuts as S

LIMITE_INTERACTIVE_S = 30.0       # limite de la PLNE dans le tableau de bord (protocole expérimental : 120 s)


def etiquetage(net, sc, b) -> tuple:
    """(solution, statut) de l'étiquetage ; une exception devient un statut « erreur » (jamais une infaisabilité)."""
    try:
        s = lm.etiquetage(net, sc, b)
    except Exception as err:  # noqa: BLE001
        return lm.Solution("étiquetage", False, statut=f"erreur : {type(err).__name__}"), S.ERREUR
    return s, S.statut_de(s)


def plne(net, sc, b, limite_s: float = LIMITE_INTERACTIVE_S) -> tuple:
    """(solution, statut) de la PLNE avec statuts détaillés."""
    t0 = time.perf_counter()
    try:
        s = lm.plne(net, sc, b, limite_s=limite_s, detail=True)
    except KeyboardInterrupt:                          # arrêt demandé pendant le calcul : aucune conclusion
        return lm.Solution("PLNE (SCIP)", False, secondes=time.perf_counter() - t0, statut=S.INTERROMPU), S.INTERROMPU
    except Exception as err:  # noqa: BLE001
        return (lm.Solution("PLNE (SCIP)", False, secondes=time.perf_counter() - t0,
                            statut=f"erreur : {type(err).__name__}"), S.ERREUR)
    return s, S.statut_de(s)


def accord(sol_a, code_a: str, sol_b, code_b: str):
    """True / False si les deux méthodes ont conclu (même (arrivée, déficit) ou infaisabilité des deux côtés) ;
    None si l'une n'a pas conclu (aucune comparaison n'est alors possible)."""
    concl = {S.OPTIMAL, S.INFAISABLE}
    if code_a not in concl or code_b not in concl:
        return None
    if code_a == S.INFAISABLE or code_b == S.INFAISABLE:
        return code_a == code_b
    return (sol_a.arrivee, sol_a.deficit) == (sol_b.arrivee, sol_b.deficit)


def controle_plne(net, sc, b, limite_s: float = LIMITE_INTERACTIVE_S) -> dict:
    """Contrôle d'un scénario par la PLNE, comparé à l'étiquetage (référence exacte)."""
    ref, code_ref = etiquetage(net, sc, b)
    s, code = plne(net, sc, b, limite_s)
    st = S.info(code)
    return dict(statut=code, libelle=st.libelle, explication=st.explication, niveau=st.niveau,
                secondes=round(float(s.secondes), 2), limite_s=limite_s,
                arrivee=s.arrivee if s.faisable else None, deficit=s.deficit if s.faisable else None,
                arcs=list(s.arcs) if s.faisable else [],
                reference=dict(statut=code_ref, libelle=S.libelle(code_ref),
                               arrivee=ref.arrivee if ref.faisable else None,
                               deficit=ref.deficit if ref.faisable else None,
                               arcs=list(ref.arcs) if ref.faisable else []),
                accord=accord(s, code, ref, code_ref))
