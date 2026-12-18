"""Vérification scientifique des chiffres affichés par le dashboard.

Chaque chiffre clé est RECALCULÉ ici, indépendamment du code du dashboard, à partir des fichiers de résultats
(et, quand c'est peu coûteux, des données de niveau inférieur : e1_raw.jsonl, instances_flat.csv, CSV
historiques, base Neo4j). La valeur recalculée est mise au format français puis recherchée dans le texte que la
page affiche réellement (exécution AppTest de Streamlit). Enfin, quelques valeurs sont recherchées dans
suivi/Audit/11 (résultats audités) pour vérifier que dashboard et audit disent la même chose.

    python tools/verify_dashboard_numbers.py
Rapport : results/v2/validation/dashboard_numbers.json (une ligne par contrôle).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "results" / "v2" / "validation" / "dashboard_numbers.json"
PAGES = ROOT / "dashboard" / "pages"


def fr(x, nd=1) -> str:
    if isinstance(x, (int, np.integer)) or (float(x).is_integer() and nd == 0):
        return f"{int(round(float(x))):,}".replace(",", " ")
    return f"{float(x):,.{nd}f}".replace(",", " ").replace(".", ",")


def pct(x, nd=1) -> str:
    return fr(100 * float(x), nd) + " %"


def page_text(stem: str) -> str:
    from streamlit.testing.v1 import AppTest
    path = next(PAGES.glob(f"{stem}*.py"))
    at = AppTest.from_file(str(path), default_timeout=180)
    at.session_state["mode"] = "Présentation"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    parts = [t.value for t in at.title] + [m.value for m in at.markdown] + [c.value for c in at.caption]
    parts += [f"{m.label} {m.value}" for m in at.metric]
    parts += [a.value for a in (*at.success, *at.info, *at.warning, *at.error)]
    for df in at.dataframe:
        parts.append(df.value.astype(str).to_string())
    return "\n".join(map(str, parts)).replace(" ", " ").replace("\xa0", " ")


def main() -> int:
    R = ROOT / "results" / "v2"
    checks = []

    def check(stem, quoi, affiche, valeur, source):
        checks.append(dict(page=stem, quoi=quoi, attendu=affiche, valeur_recalculee=valeur, source=source))

    # ------------------------------------------------------------------ données historiques
    ev = pd.read_csv(ROOT / "Data/processed/historical_events.csv")
    places = pd.read_csv(ROOT / "Data/processed/places.csv", usecols=["place_id"])
    seg = pd.read_csv(ROOT / "Data/metadata/verified_segment_observations.csv")
    cross = pd.read_csv(ROOT / "Data/metadata/verified_cross_source_observations.csv")
    inv = pd.read_csv(ROOT / "Data/metadata/data_inventory.csv")
    mat = pd.read_csv(ROOT / "Data/processed/availability_matrix.csv")
    cov = pd.read_csv(ROOT / "Data/processed/segment_information_coverage.csv")
    status_col = next(c for c in inv.columns if "statut" in c.lower() or "status" in c.lower())
    obtained = inv[status_col].astype(str).str.contains("Téléchargé et validé|Déjà disponible localement").sum()
    located = int(ev.place_id.notna().sum())
    check("p01", "sources obtenues / inventoriées", f"{obtained} / {len(inv)}", int(obtained), "Data/metadata/data_inventory.csv")
    check("p01", "mentions chiffrées lues", fr(len(seg) + len(cross), 0), len(seg) + len(cross),
          "verified_segment_observations.csv + verified_cross_source_observations.csv")
    check("p01", "événements localisés / total", f"{located} / {len(ev)}", located, "Data/processed/historical_events.csv")
    check("p01", "lieux candidats Pleiades", fr(len(places), 0), len(places), "Data/processed/places.csv")
    seg_complete = int((seg.portee == "segment_complet").sum())
    check("p03", "mentions d'Arrien mesurant un segment complet", f"sur {len(seg)} mentions d'Arrien, {seg_complete} seule",
          seg_complete, "verified_segment_observations.csv (portee)")
    full = int((cov.cout_segment_complet != "non documenté").sum())
    part = int(((cov.cout_segment_complet == "non documenté") & (cov.cout_partiel_n > 0)).sum())
    none = len(cov) - full - part
    check("p03", "segments au coût complet / portions / rien",
          f"{full} segment sur {len(cov)} ; {part} n'ont que des portions de trajet et {none} n'ont rien", (full, part, none),
          "Data/processed/segment_information_coverage.csv")
    n_dispo = int((mat.statut == "disponible").sum())
    m2 = pd.read_csv(ROOT / "Data/processed/availability_matrix_v2.csv")
    for statut, n in m2.statut.value_counts().items():
        check("p10", f"statut v2 « {statut} »", f"**{statut}** | ", int(n), "availability_matrix_v2.csv (présence dans le tableau)")
    check("p11", "Q4 : conditions disponibles", f"{n_dispo} condition disponible sur {len(mat)}", n_dispo, "availability_matrix.csv")
    check("p11", "Q1 : segment complet", f"{full} segment sur {len(cov)} ({part} n'ont que des portions)", full,
          "segment_information_coverage.csv")

    # ------------------------------------------------------------------ E1, recalculé depuis e1_raw.jsonl
    rows = []
    for line in (R / "e1" / "e1_raw.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            for prob in ("OP-C", "OP-CD"):
                x = r[prob]
                for m in ("glouton", "recherche_locale", "recuit"):
                    runs = [z for z in x["runs"] if z["method"] == m]
                    rows.append(dict(block=r["block"], seed=r["seed"], problem=prob, trivial=bool(x["trivial"]),
                                     status=x["milp"]["status"], method=m, success=np.mean([z["success"] for z in runs]),
                                     nruns=len(runs)))
    e1 = pd.DataFrame(rows)
    n_inst, n_main = e1.seed.nunique(), e1[e1.block == "principal"].seed.nunique()
    n_milp = len(e1.drop_duplicates(["seed", "problem"]))
    n_heur = int(e1.drop_duplicates(["seed", "problem", "method"]).nruns.sum())
    check("p01", "instances E1 · résolutions PLNE", f"{fr(n_inst, 0)} · {fr(n_milp, 0)} PLNE", (n_inst, n_milp), "e1_raw.jsonl")
    check("p01", "exécutions d'heuristiques", f"{fr(n_heur, 0)} exécutions", n_heur, "e1_raw.jsonl")
    optimal = int((e1.drop_duplicates(["seed", "problem"]).status == "Optimal").sum())
    check("p07", "PLNE au statut Optimal", f"pour {optimal} résolutions sur {n_milp}", optimal, "e1_raw.jsonl")
    check("p07", "instances principales et de robustesse", f"{n_main} instances principales (+ {n_inst - n_main} de robustesse)",
          (n_main, n_inst - n_main), "e1_raw.jsonl")
    main = e1[(e1.block == "principal") & (e1.status == "Optimal")]
    nt = main[~main.trivial]
    g_c = nt[(nt.problem == "OP-C") & (nt.method == "glouton")].success.mean()
    r_c = nt[(nt.problem == "OP-C") & (nt.method == "recuit")].success.mean()
    check("p07", "glouton, OP-C non trivial", f"ne l'atteint que dans {pct(g_c)} des cas", g_c, "e1_raw.jsonl")
    check("p11", "Q2 : glouton et recuit, OP-C non trivial", f"glouton {pct(g_c)}, recuit {pct(r_c)}", (g_c, r_c), "e1_raw.jsonl")
    tv = main.drop_duplicates(["seed", "problem"]).groupby("problem").trivial.mean()
    check("p07", "part d'instances triviales", f"{pct(tv['OP-C'])} des instances OP-C, {pct(tv['OP-CD'])} des instances OP-CD",
          tv.to_dict(), "e1_raw.jsonl")
    pa = pd.read_csv(R / "e1/analysis/E1A_comparaisons_appariees.csv")
    n_sig = int((pa.p_holm < 0.05).sum())
    check("p07", "comparaisons significatives (Holm)", f"{n_sig} différences significatives sur {len(pa)}", n_sig,
          "E1A_comparaisons_appariees.csv (p_holm < 0,05)")
    S1 = json.loads((R / "e1/analysis/summary.json").read_text(encoding="utf-8"))
    gee = {d["facteur"]: d for d in S1["E1B"]}
    check("p07", "OR du doublement de n", f"multiplie la cote de réussite par {fr(gee['log2n']['OR'], 2)}", gee["log2n"]["OR"],
          "e1/analysis/summary.json (E1B)")
    check("p07", "p de Holm de ρ", f"p de Holm {fr(gee['rho']['p_holm'], 3)}", gee["rho"]["p_holm"], "e1/analysis/summary.json")

    # ------------------------------------------------------------------ E2, recalculé depuis instances_flat.csv
    S2 = json.loads((R / "e2/analysis/summary.json").read_text(encoding="utf-8"))
    inst = pd.read_csv(R / "e2/analysis/instances_flat.csv")
    pr = inst[inst.block == "principal"]
    groups = pd.read_csv(R / "e2/analysis/decisions_multiples.csv")
    check("p01", "instances E2 · groupes", f"{fr(len(inst), 0)} · {fr(int(groups.groupes.sum()), 0)}", (len(inst), int(groups.groupes.sum())),
          "instances_flat.csv, decisions_multiples.csv")
    diff = float((pr.I0_PE_aR1 - pr.I0_PE_aR2).mean())
    check("p08", "H2b : α_R1 − α_R2 moyen", f"α_R1 − α_R2 = {fr(diff, 3)}", diff, "instances_flat.csv (bloc principal)")
    lr1 = float(np.median(pr.I0_PE_bOWS / pr.I0_PE_aR1))
    lr2 = float(np.median(pr.I0_PE_bOWS / pr.I0_PE_aR2))
    check("p08", "LR médian T-PE contre R1", f"(LR médian {fr(lr1, 1)})", lr1,
          "instances_flat.csv : médiane de β_OWS/α_R1")
    check("p08", "LR médian T-PE contre R2", f"négligeable ({fr(lr2, 1)} < 3)", lr2, "instances_flat.csv : médiane de β_OWS/α_R2")
    check("p01", "LR contre hasard uniforme / marche au hasard", f"par {fr(lr1, 1)} en médiane", lr1, "instances_flat.csv")
    beta_my = float(pr.I0_PE_bMY.mean())
    check("p08", "H2c : le myope choisit un chemin efficace", f"dans {pct(beta_my)} des cas", beta_my, "instances_flat.csv (β_MY)")
    h2c = float(np.median(pr.I0_PE_bOWS / pr.I0_PE_bMY))
    check("p08", "H2c : LR optimisateur contre myope", fr(h2c, 2), h2c, "instances_flat.csv : médiane de β_OWS/β_MY")
    h2d = float((1 - pr.I0_WS_bEPS).mean())
    check("p08", "H2d : choix d'O-EPS rejetés par T-WS", pct(h2d), h2d, "instances_flat.csv : moyenne de 1 − β_EPS(T-WS)")
    check("p01", "H2d", f"{pct(h2d)} de ses choix ne sont pas supportés", h2d, "instances_flat.csv")
    dims = S2["dimensions_regions_chemins_efficaces"]
    ns = dims["vide"] / sum(dims.values())
    ns_inst = float(((inst.n_eff - inst.n_supported).sum()) / inst.n_eff.sum())
    check("p08", "part des chemins efficaces non supportés", f"{pct(ns)} des chemins efficaces ne sont optimaux pour",
          (ns, ns_inst), "summary.json (dimensions) ; contrôle : Σ(n_eff − n_supported)/Σ n_eff dans instances_flat.csv")
    check("p11", "Q2 : non supportés", f"{pct(ns)} des chemins efficaces", ns, "summary.json")
    check("p08", "C-A", f"≈ {fr(S2['C_A_chemins_pour_alpha_005'], 0)} chemins", S2["C_A_chemins_pour_alpha_005"], "summary.json")
    check("p08", "C-D", f"k = {S2['C_D_k_star_aire_le_10pct']}", S2["C_D_k_star_aire_le_10pct"], "summary.json")
    check("p08", "aire médiane pour une décision", f"en médiane {pct(S2['aire_mediane_k1'])} du triangle", S2["aire_mediane_k1"], "summary.json")
    check("p08", "H2a : OR par doublement de |P|", f"multiplie la cote de α par {fr(S2['E2A']['H2a']['OR_par_doublement_de_P'], 2)}",
          S2["E2A"]["H2a"]["OR_par_doublement_de_P"], "summary.json")
    U = pd.read_csv(R / "e2/analysis/incertitude_verdicts.csv")
    u = U[U.bloc == "principal"].set_index("scenario")
    check("p09", "β_OWS nécessaire à ±5 % et ±10 %",
          f"{pct(u.loc['I1_e0.05', 'beta_OWS_nec'])} des cas à ±5 %, {pct(u.loc['I1_e0.1', 'beta_OWS_nec'])} à ±10 %",
          (u.loc["I1_e0.05", "beta_OWS_nec"], u.loc["I1_e0.1", "beta_OWS_nec"]), "incertitude_verdicts.csv")
    check("p09", "hasard jugé possible à ±50 %", f"à ±50 %, {pct(u.loc['I1_e0.5', 'alpha_R1_pos'])} des chemins",
          u.loc["I1_e0.5", "alpha_R1_pos"], "incertitude_verdicts.csv")
    check("p09", "Corollaire 4 : chemin le moins cher", f"le moins cher dans {pct(u.loc['I2inf_m1.0', 'beta_OWS_nec'])} des cas",
          u.loc["I2inf_m1.0", "beta_OWS_nec"], "incertitude_verdicts.csv")

    # ------------------------------------------------------------------ Neo4j (base en service)
    try:
        from src.graphs.neo4j_client import connect
        with connect(timeout=3) as g:
            n, m = g.scalar("MATCH (n) RETURN count(n)"), g.scalar("MATCH ()-[r]->() RETURN count(r)")
        check("p01", "nœuds / relations Neo4j", f"{fr(n, 0)} / {fr(m, 0)}", (n, m), "base Neo4j en service")
        check("p04", "nœuds et relations Neo4j", f"{fr(n, 0)} nœuds, {fr(m, 0)} relations", (n, m), "base Neo4j en service")
    except Exception as e:  # noqa: BLE001
        checks.append(dict(page="p04", quoi="Neo4j", attendu=None, valeur_recalculee=None, source=f"base indisponible : {e}"))

    # ------------------------------------------------------------------ comparaison au texte affiché
    texts = {}
    for c in checks:
        if c["attendu"] is None:
            c["affiche"] = None
            continue
        if c["page"] not in texts:
            texts[c["page"]] = page_text(c["page"])
        c["affiche"] = c["attendu"] in texts[c["page"]]

    # ------------------------------------------------------------------ concordance avec l'audit (suivi/Audit/11)
    audit = (ROOT / "Audit" / "11_DM2_Experimental_Results.md")
    audit_txt = audit.read_text(encoding="utf-8").replace(" ", " ") if audit.exists() else ""
    concord = []
    for what, val in (("LR médian T-PE contre R1", fr(lr1, 2)), ("H2c", fr(h2c, 2)), ("H2d", pct(h2d)),
                      ("C-A", fr(S2["C_A_chemins_pour_alpha_005"], 0)), ("glouton OP-C non trivial", pct(g_c))):
        concord.append(dict(quoi=what, valeur=val, present_dans_audit11=val in audit_txt))

    ok = all(c["affiche"] for c in checks if c["attendu"] is not None)
    report = dict(date=time.strftime("%Y-%m-%dT%H:%M:%S"), controles=len(checks),
                  reussis=sum(1 for c in checks if c["affiche"]), statut="VALIDÉ" if ok else "ÉCARTS", detail=checks,
                  concordance_audit11=concord)
    OUT.write_text(json.dumps(report, indent=1, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o)),
                   encoding="utf-8")
    for c in checks:
        flag = "ok " if c["affiche"] else ("—  " if c["affiche"] is None else "ÉCART")
        print(f"{flag} {c['page']} {c['quoi'][:48]:48s} « {str(c['attendu'])[:70]} »")
    print("\nConcordance suivi/Audit/11 :", [(c["quoi"], c["valeur"], c["present_dans_audit11"]) for c in concord])
    print(f"\n{report['reussis']}/{report['controles']} chiffres retrouvés tels quels dans les pages — {report['statut']}")
    print("Rapport :", OUT.relative_to(ROOT).as_posix())
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
