"""Vérification complémentaire, HORS PROTOCOLE, des cas que la PLNE n'a pas conclus dans la limite de 120 s.

Le protocole figé (experiments/PROTOCOL_couplage_ABC.md) rapporte ces cas comme « non conclus » ; ce résultat
n'est pas modifié. Une fois l'expérience terminée, ce script reprend :
  - les cas A/B/C dont la PLNE de contrôle a atteint la limite ;
  - les cas du banc d'essai qui n'ont été vérifiés ni par la PLNE ni par l'explorateur exhaustif.
Pour chacun :
  1. l'étiquetage est relancé (contrôle de déterminisme : même résultat que dans le CSV) ;
  2. l'explorateur exhaustif sans dominance est lancé avec un plafond de 1 000 000 d'états (400 000 dans le protocole) ;
  3. la PLNE est relancée avec une limite de 600 s (120 s dans le protocole).

    python tools/verif_complementaire.py            # 2 processus (la mémoire de la machine est très chargée)

Sorties : results/final/complement_non_conclus.csv et complement_non_conclus_summary.json.
Réseaux abstraits uniquement.
"""
from __future__ import annotations

import ast
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.logistics import coupling as cp  # noqa: E402
from src.logistics import model as lm  # noqa: E402
from src.logistics import networks as nw  # noqa: E402

OUT = ROOT / "results" / "final"
PLAFOND, LIMITE_S = 1_000_000, 600


def cas() -> list[dict]:
    out = []
    a = pd.read_csv(OUT / "abc.csv")
    for r in a[a.plne_statut == "limite de temps"].itertuples():
        ref = (int(r.B_arrivee), int(r.B_deficit)) if bool(r.B_faisable) else None
        out.append(dict(source="A/B/C (configuration B)", reseau=r.reseau, n=None, graine=None, mois=int(r.mois), ref_csv=ref))
    R = pd.read_csv(OUT / "banc_rcspp.csv")
    for r in R[(R.plne_statut == "limite de temps") & (R.exhaustif.astype(str) == "plafond")].itertuples():
        ref = ast.literal_eval(r.etiquetage) if isinstance(r.etiquetage, str) else None
        out.append(dict(source="banc d'essai", reseau=f"BANC-{r.n}-{r.graine - 50_000 - 100 * r.n}", n=int(r.n),
                        graine=int(r.graine), mois=int(r.mois), ref_csv=tuple(ref) if ref else None))
    return out


def traiter(c: dict) -> dict:
    if c["n"] is None:
        net, b, d, _ = cp.charger(c["reseau"], "B")
    else:
        d = nw.genere(c["reseau"], c["n"], c["graine"])
        nw.valider(d)
        net, b = nw.vers_modele(d)
    sc = nw.scenario_defaut(d, mois=c["mois"])
    t0 = time.perf_counter(); e = lm.etiquetage(net, sc, b); te = time.perf_counter() - t0
    pe = (e.arrivee, e.deficit) if e.faisable else None
    t0 = time.perf_counter(); x, n_etats = lm.exhaustif(net, sc, b, plafond=PLAFOND); tx = time.perf_counter() - t0
    t0 = time.perf_counter(); p = lm.plne(net, sc, b, limite_s=LIMITE_S); tp = time.perf_counter() - t0
    pp = (p.arrivee, p.deficit) if p.faisable else None
    return dict(source=c["source"], reseau=c["reseau"], mois=c["mois"], etiquetage_csv=c["ref_csv"], etiquetage=pe,
                etiquetage_deterministe=(pe == c["ref_csv"]), s_etiquetage=round(te, 3),
                exhaustif=("plafond" if x == "plafond" else x), etats_exhaustif=n_etats, s_exhaustif=round(tx, 1),
                accord_exhaustif=(None if x == "plafond" else x == pe),
                plne=pp, plne_statut=p.statut, s_plne=round(tp, 1), variables_plne=p.taille,
                accord_plne=(None if p.statut == "limite de temps" else pp == pe))


def main() -> int:
    C = cas()
    print(f"{len(C)} cas à reprendre (plafond {PLAFOND} états, limite PLNE {LIMITE_S} s)", flush=True)
    rows, t0 = [], time.perf_counter()
    with ProcessPoolExecutor(max_workers=2) as ex:
        futs = {ex.submit(traiter, c): c for c in C}
        for f in as_completed(futs):
            r = f.result()
            rows.append(r)
            print(f"[{len(rows)}/{len(C)}] {r['reseau']} mois {r['mois']} : étiquetage {r['etiquetage']}, exhaustif "
                  f"{r['exhaustif']}, PLNE {r['plne_statut']} {r['plne']} en {r['s_plne']} s", flush=True)
            pd.DataFrame(rows).to_csv(OUT / "complement_non_conclus.csv", index=False, encoding="utf-8")
    D = pd.DataFrame(rows).sort_values(["source", "reseau", "mois"])
    D.to_csv(OUT / "complement_non_conclus.csv", index=False, encoding="utf-8")
    conf = D.accord_exhaustif.map(lambda v: v is True) | D.accord_plne.map(lambda v: v is True)
    desacc = D.accord_exhaustif.map(lambda v: v is False) | D.accord_plne.map(lambda v: v is False)
    pc = D[D.plne_statut != "limite de temps"]
    S = dict(statut="vérification complémentaire hors protocole ; les résultats confirmatoires ne sont pas modifiés",
             cas=len(D), cas_abc=int((D.source != "banc d'essai").sum()), cas_banc=int((D.source == "banc d'essai").sum()),
             plafond_exhaustif=PLAFOND, limite_plne_s=LIMITE_S,
             etiquetage_deterministe=int(D.etiquetage_deterministe.sum()),
             exhaustif_conclus=int((D.exhaustif.astype(str) != "plafond").sum()),
             exhaustif_accord=int(D.accord_exhaustif.map(lambda v: v is True).sum()),
             plne_conclus=int(len(pc)), plne_accord=int(D.accord_plne.map(lambda v: v is True).sum()),
             plne_s_median_conclus=(round(float(pc.s_plne.median()), 1) if len(pc) else None),
             plne_s_max_conclus=(round(float(pc.s_plne.max()), 1) if len(pc) else None),
             plne_conclus_sous_120_s=int((pc.s_plne <= 120).sum()),
             confirmes_par_au_moins_une_methode=int(conf.sum()), desaccords=int(desacc.sum()),
             non_confirmes=int((~conf & ~desacc).sum()), secondes=round(time.perf_counter() - t0, 1),
             conditions=("2 processus en parallèle ; machine sans le service tiers observé pendant l'expérience, "
                         "mémoire chargée à plus de 90 % : temps indicatifs"))
    (OUT / "complement_non_conclus_summary.json").write_text(json.dumps(S, indent=1, ensure_ascii=False, default=str),
                                                             encoding="utf-8")
    print(json.dumps(S, indent=1, ensure_ascii=False))
    return 0 if S["desaccords"] == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
