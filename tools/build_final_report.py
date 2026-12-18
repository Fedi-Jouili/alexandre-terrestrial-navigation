"""Construit le rapport final : reports/final/rapport_final.tex et .pdf (xelatex + biber).

    python tools/build_final_report.py [--no-pdf]

Les marqueurs <<cle>> du gabarit sont remplacés par les valeurs de src/evaluation/final_numbers.py ; <<cle_den>>
par le dénominateur. Aucun chiffre n'est saisi à la main. Le script produit aussi la figure de la chaîne de couplage
et une capture recadrée de la page d'aide à la décision.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.evaluation import final_numbers  # noqa: E402

REP = ROOT / "reports" / "final"
FIG = REP / "figures"
PROBLEMATIQUE = ("Comment le couplage d'un graphe de connaissances Neo4j et de modèles de recherche opérationnelle "
                 "permet-il d'intégrer les contraintes de navigation terrestre et de comparer des scénarios abstraits "
                 "de déplacement afin d'éclairer la prise de décision ?")


def fmt(v) -> str:
    if v is None:
        return "—"
    if isinstance(v, bool):
        return "oui" if v else "non"
    if isinstance(v, int):
        return f"{v:,}".replace(",", "\\,")
    if isinstance(v, float):
        s = f"{v:,.2f}".rstrip("0").rstrip(".") if abs(v) < 1000 else f"{v:,.0f}"
        return s.replace(",", "\\,").replace(".", "{,}")
    return str(v).replace("_", "\\_").replace("%", "\\%")


def fig_couplage() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    etapes = [("Données", "sources vérifiées\nJSON des réseaux\n(SHA-256)"), ("Graphe Neo4j", "Network, NetLeg,\nNetConstraint…\nMERGE idempotent"),
              ("Cypher", "5 requêtes\nDEPARTS_FROM, CROSSES,\nSUBJECT_TO, APPLIES_TO"), ("Adaptateur", "vers_modele\ncontrôle des données"),
              ("Solveurs", "étiquetage, PLNE (SCIP),\nPL (GLOP), grand M"), ("Résultats", "itinéraires, fronts,\nduaux, diagnostics"),
              ("Tableau de bord", "deux scénarios\ncomparés ; NetRoute\nréécrite dans Neo4j")]
    fig, ax = plt.subplots(figsize=(13, 2.4))
    for i, (t, d) in enumerate(etapes):
        x = i * 1.85
        ax.add_patch(FancyBboxPatch((x, 0), 1.55, 1.25, boxstyle="round,pad=0.03", fc="#F3EDDF" if i % 2 else "#E3ECEF", ec="#142C3D"))
        ax.text(x + 0.775, 1.0, t, ha="center", va="center", fontsize=10, fontweight="bold", color="#142C3D")
        ax.text(x + 0.775, 0.45, d, ha="center", va="center", fontsize=7.5)
        if i < len(etapes) - 1:
            ax.annotate("", (x + 1.85, 0.62), (x + 1.57, 0.62), arrowprops=dict(arrowstyle="-|>", color="#973E35", lw=1.6))
    ax.annotate("modification d'une contrainte → nouveau résultat (mise à jour dynamique)", (1 * 1.85 + 0.775, -0.05),
                (5 * 1.85 + 0.775, -0.05), ha="center", fontsize=8, color="#973E35",
                arrowprops=dict(arrowstyle="<-", color="#973E35", lw=1, connectionstyle="arc3,rad=0.12"))
    ax.set_xlim(-0.1, 7 * 1.85)
    ax.set_ylim(-0.5, 1.35)
    ax.axis("off")
    fig.savefig(FIG / "couplage.png", dpi=220, bbox_inches="tight")
    plt.close(fig)


def capture() -> None:
    from PIL import Image
    src = ROOT / "dashboard" / "screenshots" / "16_decision.png"
    if not src.exists():
        raise SystemExit("capture absente : lancer tools/dashboard_screenshots.py --pages decision")
    im = Image.open(src)
    w, h = im.size
    im.crop((int(w * 0.18), 0, w, min(h, int(w * 1.05)))).save(FIG / "capture_decision.png")


def fill(text: str, K: dict) -> str:
    def rep(m):
        k = m.group(1)
        if k == "PROBLEMATIQUE":
            return PROBLEMATIQUE
        if k.endswith("_den"):
            return fmt(K[k[:-4]]["denominateur"])
        if k not in K:
            raise KeyError(f"clé inconnue dans le rapport : {k}")
        return fmt(K[k]["valeur"])
    out = re.sub(r"<<([A-Za-z0-9_]+)>>", rep, text)
    if "<<" in out:
        raise ValueError("marqueur non remplacé")
    return out


def compile_pdf() -> dict:
    tex = REP / "rapport_final.tex"
    log = []
    for cmd in (["xelatex", "-interaction=nonstopmode", tex.name], ["biber", tex.stem],
                ["xelatex", "-interaction=nonstopmode", tex.name], ["xelatex", "-interaction=nonstopmode", tex.name]):
        r = subprocess.run(cmd, cwd=REP, capture_output=True, text=True, encoding="utf-8", errors="replace")
        log.append((cmd[0], r.returncode))
    L = (REP / "rapport_final.log").read_text(encoding="utf-8", errors="replace")
    pages = re.findall(r"Output written on .*?\((\d+) pages?", L)
    return dict(etapes=log, erreurs=len(re.findall(r"^! ", L, flags=re.M)), pages=int(pages[-1]) if pages else None,
                citations_indefinies=L.count("Citation") and len(re.findall(r"Citation .* undefined", L)),
                boites_trop_pleines=len(re.findall(r"Overfull \\hbox", L)))


def main(argv) -> int:
    K = final_numbers.write()
    fig_couplage()
    capture()
    src = (REP / "rapport_final_template.tex").read_text(encoding="utf-8")
    (REP / "rapport_final.tex").write_text(fill(src, K), encoding="utf-8")
    print("rapport_final.tex écrit")
    if "--no-pdf" not in argv:
        r = compile_pdf()
        print(r)
        return 0 if r["erreurs"] == 0 and r["pages"] else 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
