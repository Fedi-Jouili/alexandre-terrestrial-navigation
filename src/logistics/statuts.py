"""Statuts de résolution : une taxonomie unique pour tout le tableau de bord (correctif D-03 de l'évaluation).

Règle : seule une méthode qui CONCLUT démontre une infaisabilité.
- L'étiquetage explore exactement l'espace des états sur l'horizon (dominance valide) : quand il ne trouve rien,
  l'infaisabilité est démontrée.
- La PLNE ne démontre l'infaisabilité que si SCIP renvoie INFEASIBLE.

Une limite de temps, une interruption, une erreur ou un statut inconnu ne prouvent RIEN : on ne produit alors aucune
explication d'infaisabilité.
"""
from __future__ import annotations

from dataclasses import dataclass

OPTIMAL, FAISABLE, INFAISABLE = "optimal", "faisable", "infaisable"
LIMITE, INTERROMPU, ERREUR, INDETERMINE = "limite de temps", "interrompu", "erreur", "indéterminé"


@dataclass(frozen=True)
class Statut:
    code: str
    libelle: str
    solution: bool                 # une solution est disponible
    preuve_optimalite: bool        # son optimalité est démontrée
    infaisabilite_prouvee: bool    # l'absence de solution est démontrée
    explication: str
    niveau: str                    # success, info, warning, error (couleur du message)


STATUTS = {
    OPTIMAL: Statut(OPTIMAL, "Solution optimale", True, True, False,
                    "La méthode a trouvé une solution et démontré qu'aucune n'est meilleure.", "success"),
    FAISABLE: Statut(FAISABLE, "Solution faisable sans preuve d'optimalité", True, False, False,
                     "Le solveur a trouvé une solution mais s'est arrêté (limite de temps) avant de prouver qu'elle est "
                     "optimale.", "warning"),
    INFAISABLE: Statut(INFAISABLE, "Infaisabilité démontrée", False, False, True,
                       "Aucun itinéraire ne respecte les contraintes sur l'horizon de planification : la méthode l'a "
                       "démontré.", "error"),
    LIMITE: Statut(LIMITE, "Limite de temps atteinte, aucune solution trouvée", False, False, False,
                   "Le solveur s'est arrêté avant de trouver une solution. Ce n'est PAS une preuve d'infaisabilité.",
                   "warning"),
    INTERROMPU: Statut(INTERROMPU, "Calcul interrompu", False, False, False,
                       "Le calcul s'est arrêté avant sa fin, sans atteindre la limite de temps ; aucune conclusion.",
                       "warning"),
    ERREUR: Statut(ERREUR, "Erreur de résolution", False, False, False,
                   "Le solveur a signalé une erreur (modèle invalide ou résolution anormale) ; aucune conclusion.",
                   "error"),
    INDETERMINE: Statut(INDETERMINE, "Résultat indéterminé", False, False, False,
                        "Statut inconnu ; aucune conclusion n'est tirée.", "warning"),
}


def _champ(sol, nom):
    return sol.get(nom) if isinstance(sol, dict) else getattr(sol, nom, None)


def statut_de(sol) -> str:
    """Code de statut d'une `Solution` de src/logistics/model.py, ou d'un dictionnaire équivalent (faisable, statut)."""
    if sol is None:
        return INDETERMINE
    fais = _champ(sol, "faisable")
    st = str(_champ(sol, "statut") or "").strip().lower()
    if fais:
        if st in ("", OPTIMAL):
            return OPTIMAL
        return FAISABLE                       # une solution existe, son optimalité n'est pas démontrée
    if st == INFAISABLE:
        return INFAISABLE
    if st == LIMITE:
        return LIMITE
    if st == INTERROMPU:
        return INTERROMPU
    if st.startswith(ERREUR):
        return ERREUR
    return INDETERMINE


def info(code: str) -> Statut:
    return STATUTS.get(code, STATUTS[INDETERMINE])


def libelle(code: str) -> str:
    return info(code).libelle


def a_une_solution(code: str) -> bool:
    return info(code).solution


def infaisabilite_prouvee(code: str) -> bool:
    return info(code).infaisabilite_prouvee
