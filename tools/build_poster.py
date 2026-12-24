"""Remplit poster/poster_template.tex avec results/key_numbers.json et compile poster/poster.pdf (xelatex)."""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_report import fmt  # même format numérique que le rapport

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
P = ROOT / "poster"


def fmt_final(v) -> str:
    """Format LaTeX des valeurs de src/evaluation/final_numbers.py (virgule décimale, espace fine des milliers)."""
    if v is None:
        return "—"
    if isinstance(v, bool):
        return "oui" if v else "non"
    if isinstance(v, int):
        return f"{v:,}".replace(",", "\\,")
    if isinstance(v, float):
        return f"{v:,.2f}".rstrip("0").rstrip(".").replace(",", "\\,").replace(".", "{,}")
    return str(v).replace("_", "\\_").replace("%", "\\%")


def main() -> None:
    K = json.loads((ROOT / "results" / "key_numbers.json").read_text(encoding="utf-8"))
    tpl = (P / "poster_template.tex").read_text(encoding="utf-8")
    out = re.sub(r"<<([^<>\s][^<>]*)>>", lambda m: fmt(K[m.group(1)]).replace(" ", "~"), tpl)
    from src.evaluation import final_numbers
    vals = final_numbers.values()
    out = re.sub(r"\[\[(\w+)\]\]", lambda m: fmt_final(vals[m.group(1)]), out)
    (P / "poster.tex").write_text(out, encoding="utf-8")
    # ressources du poster (et d'une version éditable) : uniquement les figures réelles utilisées, copiées depuis les
    # résultats ; PDF vectoriel s'il existe, sinon PNG. Les logos (assets/logo_*.png) sont fournis à part.
    import shutil
    assets = P / "assets"
    assets.mkdir(exist_ok=True)
    sources = [ROOT / "results/final/figures", ROOT / "Data/figures", ROOT / "results/v3/figures",
               ROOT / "Poster_Package_Definitive/figures"]
    for fig in re.findall(r"includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", tpl):
        nom = Path(fig).stem
        if "#" in fig or nom.startswith("logo_"):           # paramètre de macro ; logos fournis à part
            continue
        trouve = None
        for ext in (".pdf", ".png"):
            for d in sources:
                c = d / (nom + ext) if (d / (nom + ext)).exists() else next(iter(sorted(d.rglob(nom + ext))), None)
                if c is not None and c.exists():
                    trouve = c
                    break
            if trouve:
                break
        if trouve is None:
            raise FileNotFoundError(f"figure du poster introuvable dans les résultats : {nom}")
        shutil.copy2(trouve, assets / trouve.name)
    for _ in range(2):
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "poster.tex"], cwd=P, capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            print(r.stdout[-4000:])
            raise RuntimeError("échec de compilation du poster")
    print("poster.pdf généré")


if __name__ == "__main__":
    main()
