"""Cohérence entre le code chargé en mémoire et les fichiers du projet, dans un serveur Streamlit qui dure.

Cause de l'erreur « module 'dashboard.components.cartes' has no attribute 'cible_du_clic' » (reproduite le 18/12,
voir suivi/Cartographie_Revision/) : Streamlit relit le fichier de la PAGE à chaque exécution, mais garde en mémoire les
MODULES déjà importés (`sys.modules`). Un serveur démarré avant une modification de `cartes.py` exécutait donc la
nouvelle page avec l'ancien module. La surveillance des fichiers de Streamlit ne suffit pas :
- elle est désactivée dans le conteneur (STREAMLIT_SERVER_FILE_WATCHER_TYPE=none) ;
- quand elle est active, elle retire le module modifié de `sys.modules`, mais l'ancien objet reste attribut de son
  paquet : `from dashboard.components import cartes` le renvoie alors sans réimportation.

Ce module compare, au début de chaque exécution, la signature (date, taille) des fichiers des modules du projet chargés
à celle relevée lors de leur chargement. Si l'une a changé, ou si un module a disparu de `sys.modules`, tous les
modules du projet sont retirés (avec leur attribut sur le paquet parent) : les imports suivants rechargent le code
actuel, de façon cohérente. Le rechargement est signalé dans la barre latérale ; aucune erreur n'est masquée.
"""
from __future__ import annotations

import importlib
import os
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
PREFIXES: tuple[str, ...] = ("dashboard.", "src.")
_vus: dict[str, tuple[int, int]] = {}          # module -> (date de modification en ns, taille) au chargement
JOURNAL: list[dict] = []                         # rechargements effectués par ce processus serveur
_premier_appel = True


def debut_processus() -> float | None:
    """Heure de démarrage du processus (secondes depuis l'époque), sans dépendance : /proc sous Linux (conteneur),
    GetProcessTimes sous Windows ; None si elle est inconnue."""
    try:
        import psutil  # type: ignore
        return float(psutil.Process().create_time())
    except Exception:  # noqa: BLE001 — psutil absent : méthodes propres au système
        pass
    if sys.platform.startswith("linux"):
        try:
            ticks = int(Path("/proc/self/stat").read_text().rsplit(")", 1)[1].split()[19])
            boot = next(float(x.split()[1]) for x in Path("/proc/stat").read_text().splitlines() if x.startswith("btime"))
            return boot + ticks / os.sysconf("SC_CLK_TCK")
        except Exception:  # noqa: BLE001
            return None
    if sys.platform == "win32":
        try:
            import ctypes
            from ctypes import wintypes
            k = ctypes.windll.kernel32
            k.GetCurrentProcess.restype = wintypes.HANDLE
            cr, ex, ke, us = (wintypes.FILETIME() for _ in range(4))
            if not k.GetProcessTimes(k.GetCurrentProcess(), ctypes.byref(cr), ctypes.byref(ex), ctypes.byref(ke),
                                     ctypes.byref(us)):
                return None
            t100ns = (cr.dwHighDateTime << 32) | cr.dwLowDateTime          # depuis le 1er janvier 1601
            return t100ns / 1e7 - 11644473600.0
        except Exception:  # noqa: BLE001
            return None
    return None


def modifies_depuis_le_demarrage() -> list[str]:
    """Modules du projet déjà chargés dont le fichier a été modifié après le démarrage du processus : leur version en
    mémoire peut être ancienne (serveur démarré avant une mise à jour du code, avant même que ce module existe)."""
    t0 = debut_processus()
    if t0 is None:
        return []
    out = []
    for nom, mod in list(sys.modules.items()):
        p = _fichier(nom, mod)
        try:
            if p is not None and p.stat().st_mtime > t0 + 1:
                out.append(nom)
        except OSError:
            out.append(nom)
    return sorted(out)


def _racines() -> set[str]:
    return {p.rstrip(".").split(".")[0] for p in PREFIXES}


def _fichier(nom: str, mod) -> Path | None:
    """Fichier source d'un module du projet à surveiller (None sinon : bibliothèques, tests, ce module)."""
    if nom == __name__ or not nom.startswith(PREFIXES) or ".tests" in nom:
        return None
    f = getattr(mod, "__file__", None)
    if not f or not str(f).endswith(".py"):
        return None
    p = Path(f).resolve()
    try:
        p.relative_to(RACINE)
    except ValueError:
        return None
    return p


def _signature(p: Path) -> tuple[int, int]:
    s = os.stat(p)
    return s.st_mtime_ns, s.st_size


def enregistrer() -> int:
    """Mémorise la signature des modules du projet chargés depuis le dernier appel ; renvoie leur nombre."""
    n = 0
    for nom, mod in list(sys.modules.items()):
        p = _fichier(nom, mod)
        if p is not None and nom not in _vus:
            try:
                _vus[nom] = _signature(p)
                n += 1
            except OSError:
                pass
    return n


def modules_perimes() -> list[str]:
    """Modules dont le fichier a changé depuis leur chargement, ou retirés de sys.modules depuis."""
    out = []
    for nom, sig in list(_vus.items()):
        mod = sys.modules.get(nom)
        p = _fichier(nom, mod) if mod is not None else None
        try:
            if p is None or _signature(p) != sig:
                out.append(nom)
        except OSError:
            out.append(nom)
    return sorted(out)


def purger() -> list[str]:
    """Retire tous les modules du projet de sys.modules et de leur paquet parent (les paquets racines restent)."""
    noms = {n for n, m in list(sys.modules.items()) if _fichier(n, m) is not None} | set(_vus)
    noms -= _racines()
    for nom in sorted(noms, key=lambda n: -n.count(".")):
        sys.modules.pop(nom, None)
        parent, _, enfant = nom.rpartition(".")
        if parent in sys.modules and enfant in vars(sys.modules[parent]):
            delattr(sys.modules[parent], enfant)
    _vus.clear()
    importlib.invalidate_caches()
    return sorted(noms)


def verifier() -> list[str]:
    """À appeler au début de chaque exécution, avant les imports du projet. Renvoie les modules périmés (rechargés).
    Au premier appel dans un processus, aucune signature n'a encore été relevée : on recharge alors les modules dont le
    fichier a changé depuis le démarrage du processus (cas d'un serveur lancé avant la mise à jour du code)."""
    global _premier_appel
    if _premier_appel:
        _premier_appel = False
        perimes = modifies_depuis_le_demarrage()
    else:
        perimes = modules_perimes()
    if perimes:
        purger()
        JOURNAL.append(dict(heure=time.strftime("%H:%M:%S"), modules=perimes))
    return perimes


def resume() -> str | None:
    """Phrase pour la barre latérale, ou None si le code n'a jamais été rechargé dans ce processus."""
    if not JOURNAL:
        return None
    d = JOURNAL[-1]
    mods = ", ".join(m.rsplit(".", 1)[-1] for m in d["modules"][:4]) + (" …" if len(d["modules"]) > 4 else "")
    return (f"Code modifié pendant le fonctionnement du serveur : modules rechargés {len(JOURNAL)} fois "
            f"(dernière à {d['heure']} : {mods}).")
