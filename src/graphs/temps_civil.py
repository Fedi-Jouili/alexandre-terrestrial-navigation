"""Contrôles physiques distincts du calcul nominal sur le graphe d'étapes."""
from math import ceil, fsum, isfinite


def bilan(point, horaires, h_jour):
    """Hors neige et attentes. La somme des plafonds vaut pour le seul tracé observé."""
    if not isfinite(h_jour) or h_jour <= 0:
        raise ValueError("Durée journalière invalide")
    if any(k not in horaires for k in point['arcs']):
        return None
    etapes = [horaires[k] for k in point['arcs']]
    if any(not isfinite(h) or h < 0 or d < 1 or not float(d).is_integer() for h, d in etapes):
        raise ValueError("Heures ou jours nominaux invalides")
    heures = fsum(h for h, _ in etapes)
    capacite = h_jour * sum(d for _, d in etapes)
    return dict(heures=round(heures, 2), capacite=capacite, ecart=round(heures-capacite, 2),
                depassements=sum(round(h-d*h_jour, 8) > .01 for h, d in etapes),
                plafond_etapes=sum(max(1, ceil(h/h_jour)) for h, _ in etapes))


def diagnostic(net, front, choix):
    """Une impossibilité sur le terrain n'est pas déductible de ces données."""
    if choix is not None:
        return "solution"
    if front:
        return "budget"
    vus, pile = {net.origine}, [net.origine]
    while pile:
        u = pile.pop()
        if u == net.destination:
            return "calendrier"
        for a in net.sortants(u):
            if a.vers not in vus:
                vus.add(a.vers)
                pile.append(a.vers)
    return "graphe"
