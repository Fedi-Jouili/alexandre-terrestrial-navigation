"""Génère le rapport (Markdown + LaTeX) à partir de reports/report_source.md et results/key_numbers.json,
puis compile le PDF (xelatex + biber). Les chiffres ne sont jamais saisis à la main : ils viennent de key_numbers.json.

Usage : python tools/build_report.py [--no-pdf]
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REP = ROOT / "reports"
BIB = ROOT / "references" / "references.bib"
NBSP = "\u00a0"

TITLE = "Alexandre le Grand — Le conquérant optimal ?"
SUBTITLE = "Analyse historique des conquêtes par la théorie des graphes et l'optimisation multicritère (334–323 av. J.-C.)"
META = "Projet universitaire de recherche opérationnelle — élèves ingénieurs en statistique et analyse de l'information"


def fmt(v) -> str:
    """Format français : séparateur de milliers insécable, virgule décimale."""
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, int):
        return f"{v:,}".replace(",", NBSP)
    if isinstance(v, float):
        s = f"{v:,.3f}".rstrip("0").rstrip(".") if abs(v) < 1 else f"{v:,.2f}".rstrip("0").rstrip(".")
        return s.replace(",", NBSP).replace(".", ",")
    return str(v)


def fill(text: str, K: dict) -> str:
    def rep(m):
        key = m.group(1)
        if key not in K:
            raise KeyError(f"clé inconnue dans le rapport : {key}")
        return fmt(K[key])
    return re.sub(r"\{([a-z][\w ]*\w)\}"   # \w unicode : clés accentuées (« Recuit simulé »)
                  , lambda m: rep(m) if m.group(1) in K or "_" in m.group(1) else m.group(0), text)


def parse_bib() -> dict[str, dict]:
    entries = {}
    for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", BIB.read_text(encoding="utf-8"), re.S):
        fields = dict(re.findall(r"(\w+)\s*=\s*\{(.*?)\}\s*,?\s*$", m.group(3), re.M))
        entries[m.group(2).strip()] = dict(type=m.group(1), **fields)
    return entries


def author_year(e: dict) -> str:
    a = e.get("author", "").replace("{", "").replace("}", "")
    names = [x.split(",")[0].strip() for x in a.split(" and ")]
    short = names[0] if len(names) == 1 else (f"{names[0]} et {names[1]}" if len(names) == 2 else f"{names[0]} et al.")
    return f"{short}, {e.get('year', 's.d.')}"


def md_reference(e: dict) -> str:
    clean = lambda s: re.sub(r"\\url\{([^}]*)\}", r"\1", s).replace("{", "").replace("}", "").replace("\\textsuperscript", "").replace("\\og", "«").replace("\\fg", "»").replace("--", "–")
    parts = [clean(e.get("author", "")), f"({e.get('year', 's.d.')})", f"*{clean(e.get('title', ''))}*"]
    for f in ("journal", "booktitle", "publisher", "school", "howpublished"):
        if f in e:
            parts.append(clean(e[f]))
    if "volume" in e:
        parts.append(f"vol. {e['volume']}")
    if "pages" in e:
        parts.append(f"p. {clean(e['pages'])}")
    if "doi" in e:
        parts.append(f"https://doi.org/{e['doi']}")
    if "note" in e:
        parts.append(clean(e["note"]))
    return ". ".join(p for p in parts if p) + "."


FIGURES = {  # section -> figures insérées après le texte de la section (figures réelles du projet)
    "Analyse exploratoire": [("03_indicators/coverage_bias", "Biais de couverture : lieux Pleiades par bande de longitude (historique).")],
    "Préparation et intégration des données": [("03_indicators/map_documented_episodes", "Lieux Pleiades des épisodes documentés ; le tracé suit l'ordre narratif d'Arrien, ce n'est pas un itinéraire (historique).")],
    "Théorie des graphes et Neo4j": [("04_graph/event_subgraph", "Sous-graphe Neo4j : événements, lieux et source (historique).")],
    "Modélisation mathématique": [("05_modeling/toy_graph", "Graphe fictif toy\\_A utilisé pour l'exemple résolu à la main (illustratif).")],
    "Optimisation multicritère": [("07_multiobjective/pareto_projections", "Projections du front de Pareto exact et solutions des deux scalarisations (expérimental, synthétique).")],
    "Résultats et benchmarking": [("08_benchmark/runtime_scaling", "Temps de calcul selon la taille (expérimental, synthétique)."),
                                  ("08_benchmark/front_quality", "Hypervolume et couverture des fronts approchés (expérimental, synthétique).")],
    "Analyse historique et discussion": [("09_sensitivity/robustness_vs_uncertainty", "Robustesse des conclusions d'optimalité à l'incertitude des paramètres (expérimental, synthétique).")],
}


def build_md(src: str, K: dict, bib: dict) -> str:
    def cite(m):
        keys = [k.strip().lstrip("@") for k in m.group(1).split(";")]
        return "(" + " ; ".join(author_year(bib[k]) for k in keys) + ")"
    body = re.sub(r"\[(@[^\]]+)\]", cite, src)
    out = [f"# {TITLE}", "", f"*{SUBTITLE}*", "", META, "", "---", ""]
    n = 0
    for block in re.split(r"(?m)^# ", body)[1:]:
        title, _, text = block.partition("\n")
        n += 1
        out += [f"## {n}. {title}", "", text.strip(), ""]
        for path, cap in FIGURES.get(title.strip(), []):
            out += [f"![{cap}](../Data/figures/{path}.png)", "", f"*Figure — {cap}*", ""]
    used = sorted(set(re.findall(r"@([\w]+)", src)), key=lambda k: author_year(bib[k]))
    out += [f"## {n + 1}. Bibliographie", ""] + [f"- {md_reference(bib[k])}" for k in used] + [""]
    out += [f"## {n + 2}. Annexes", "", "### A. Chiffres clés (results/key_numbers.json)", "", "| Indicateur | Valeur |", "|---|---|"]
    out += [f"| `{k}` | {fmt(v)} |" for k, v in K.items()]
    out += ["", "### B. Reproduction", "", "Voir `README.md` : tests (`pytest`), pipeline, benchmark, exécution des notebooks."]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------- Markdown (sous-ensemble) -> LaTeX
def tex_escape(s: str) -> str:
    return (s.replace("\\", "\\textbackslash{}").replace("&", "\\&").replace("%", "\\%").replace("#", "\\#")
             .replace("_", "\\_").replace("~", "\\textasciitilde{}").replace("^", "\\textasciicircum{}"))


def inline_tex(s: str) -> str:
    """Convertit le texte en protégeant les segments mathématiques $...$ et le code `...`."""
    parts = re.split(r"(\$[^$]+\$|`[^`]+`|\[@[^\]]+\])", s)
    out = []
    for p in parts:
        if p.startswith("$"):
            out.append(p)
        elif p.startswith("`"):
            out.append("\\texttt{" + tex_escape(p[1:-1]) + "}")
        elif p.startswith("[@"):
            out.append("\\parencite{" + ",".join(k.strip().lstrip("@") for k in p[1:-1].split(";")) + "}")
        else:
            t = tex_escape(p)
            t = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", t)
            t = re.sub(r"\*(.+?)\*", r"\\emph{\1}", t)
            t = t.replace(NBSP, "~").replace("«", "\\og{}").replace("»", "\\fg{}")
            t = t.replace("ε", "$\\varepsilon$").replace("±", "$\\pm$")   # glyphes absents de Latin Modern
            out.append(t)
    return "".join(out)


def build_tex(src: str, K: dict) -> str:
    lines = [r"\documentclass[11pt,a4paper]{article}", r"\usepackage{fontspec}", r"\usepackage[french]{babel}",
             r"\usepackage[margin=2.4cm]{geometry}", r"\usepackage{amsmath,amssymb}", r"\usepackage{graphicx}",
             r"\usepackage{booktabs,longtable,float,caption}", r"\usepackage[hidelinks]{hyperref}", r"\usepackage{csquotes}",
             r"\usepackage[style=authoryear,backend=biber,maxcitenames=2,uniquename=false]{biblatex}",
             r"\addbibresource{../../references/references.bib}", r"\graphicspath{{../../Data/figures/}}",
             r"\title{" + tex_escape(TITLE).replace("—", "---") + r"\\[4pt]\large " + tex_escape(SUBTITLE) + "}",
             # \author est composé dans un tabular (pas de césure) : on coupe la ligne au tiret
             r"\author{" + tex_escape(META).replace(" — ", r"\\ ") + "}", r"\date{Décembre 2026}", r"\begin{document}", r"\maketitle",
             r"\tableofcontents", r"\newpage"]
    for block in re.split(r"(?m)^# ", src)[1:]:
        title, _, text = block.partition("\n")
        lines.append(r"\section{" + tex_escape(title.strip()) + "}")
        for para in re.split(r"\n\s*\n", text.strip()):
            p = para.strip()
            if p.startswith("$$"):
                lines.append(r"\[" + p.strip("$").strip() + r"\]")
            else:
                lines.append(inline_tex(" ".join(l.strip() for l in p.splitlines())))
            lines.append("")
        for path, cap in FIGURES.get(title.strip(), []):
            lines += [r"\begin{figure}[H]\centering", r"\includegraphics[width=0.92\linewidth]{" + path + ".pdf}",
                      r"\caption{" + inline_tex(cap.replace("\\_", "_")) + "}", r"\end{figure}"]
    lines += [r"\printbibliography[heading=bibnumbered,title={Bibliographie}]", r"\appendix",
              r"\section{Chiffres clés}", "Valeurs recalculées depuis les fichiers produits (\\texttt{results/key\\_numbers.json}).",
              r"\begin{longtable}{lr}\toprule Indicateur & Valeur\\ \midrule"]
    lines += [r"\texttt{" + tex_escape(k) + "} & " + fmt(v).replace(NBSP, "~") + r"\\" for k, v in K.items()]
    lines += [r"\bottomrule\end{longtable}", r"\section{Reproduction}",
              r"Voir \texttt{README.md} : tests (\texttt{pytest}), pipeline, benchmark, exécution des notebooks.", r"\end{document}"]
    return "\n".join(lines) + "\n"


def compile_pdf(tex: Path) -> None:
    cwd = tex.parent
    for cmd in (["xelatex", "-interaction=nonstopmode", tex.name], ["biber", tex.stem],
                ["xelatex", "-interaction=nonstopmode", tex.name], ["xelatex", "-interaction=nonstopmode", tex.name]):
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            print(r.stdout[-3000:])
            raise RuntimeError(f"échec : {' '.join(cmd)}")


def main() -> None:
    K = json.loads((ROOT / "results" / "key_numbers.json").read_text(encoding="utf-8"))
    src = fill((REP / "report_source.md").read_text(encoding="utf-8"), K)
    leftover = re.findall(r"\{[a-z]+_[a-zA-Z0-9_ ]+\}", src)
    if leftover:
        raise ValueError(f"marqueurs non remplacés : {leftover}")
    bib = parse_bib()
    missing = [k for k in set(re.findall(r"@(\w+)", src)) if k not in bib]
    if missing:
        raise KeyError(f"références absentes du .bib : {missing}")
    (REP / "rapport.md").write_text(build_md(src, K, bib), encoding="utf-8")
    tex = REP / "latex" / "rapport.tex"
    tex.parent.mkdir(exist_ok=True)
    tex.write_text(build_tex(src, K), encoding="utf-8")
    if "--no-pdf" not in sys.argv:
        compile_pdf(tex)
        (REP / "rapport.pdf").write_bytes((tex.parent / "rapport.pdf").read_bytes())
    print("rapport généré")


if __name__ == "__main__":
    main()
