"""Plus courts chemins (implémentations pédagogiques, vérifiées contre NetworkX dans les tests).

Rôle dans le projet : bornes et sous-problèmes. Le plus court chemin s–t en C donne la
solution de coût minimal (point extrême du front) ; Floyd-Warshall fournit la fermeture
métrique utilisée par l'heuristique gloutonne et pour la borne d'admissibilité.
"""
from __future__ import annotations

import heapq
import math


def dijkstra(n: int, arcs: dict[tuple[int, int], float], s: int):
    """Dijkstra avec tas binaire, O((n+m) log n). Poids >= 0 requis."""
    succ: dict[int, list[tuple[int, float]]] = {i: [] for i in range(n)}
    for (a, b), w in arcs.items():
        if w < 0:
            raise ValueError("Dijkstra exige des poids positifs")
        succ[a].append((b, w))
    dist = [math.inf] * n
    pred = [-1] * n
    dist[s] = 0.0
    heap = [(0.0, s)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in succ[u]:
            if d + w < dist[v]:
                dist[v], pred[v] = d + w, u
                heapq.heappush(heap, (dist[v], v))
    return dist, pred


def bellman_ford(n: int, arcs: dict[tuple[int, int], float], s: int):
    """Bellman-Ford, O(nm). Accepte des poids négatifs ; détecte les circuits absorbants."""
    dist = [math.inf] * n
    pred = [-1] * n
    dist[s] = 0.0
    for _ in range(n - 1):
        changed = False
        for (a, b), w in arcs.items():
            if dist[a] + w < dist[b]:
                dist[b], pred[b], changed = dist[a] + w, a, True
        if not changed:
            break
    for (a, b), w in arcs.items():
        if dist[a] + w < dist[b]:
            raise ValueError("circuit de poids négatif")
    return dist, pred


def floyd_warshall(n: int, arcs: dict[tuple[int, int], float]):
    """Floyd-Warshall, O(n^3) : matrice de toutes les distances."""
    D = [[0.0 if i == j else math.inf for j in range(n)] for i in range(n)]
    for (a, b), w in arcs.items():
        D[a][b] = min(D[a][b], w)
    for k in range(n):
        Dk = D[k]
        for i in range(n):
            dik = D[i][k]
            if dik == math.inf:
                continue
            Di = D[i]
            for j in range(n):
                if dik + Dk[j] < Di[j]:
                    Di[j] = dik + Dk[j]
    return D


def path_from_pred(pred: list[int], t: int) -> list[int]:
    path = [t]
    while pred[path[-1]] != -1:
        path.append(pred[path[-1]])
    return path[::-1]
