"""Remplit poster/poster_template.tex avec results/key_numbers.json et compile poster/poster.pdf (xelatex)."""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_report import fmt  # même format numérique que le rapport

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "poster"


def main() -> None:
    K = json.loads((ROOT / "results" / "key_numbers.json").read_text(encoding="utf-8"))
    tpl = (P / "poster_template.tex").read_text(encoding="utf-8")
    out = re.sub(r"<<([^<>\s][^<>]*)>>", lambda m: fmt(K[m.group(1)]).replace(" ", "~"), tpl)
    (P / "poster.tex").write_text(out, encoding="utf-8")
    # ressources pour une version éditable (Canva) : uniquement les figures réelles utilisées
    import shutil
    assets = P / "assets"
    assets.mkdir(exist_ok=True)
    for fig in re.findall(r"includegraphics\[[^\]]*\]\{([^}]+)\.pdf\}", tpl):
        for ext in (".png", ".pdf"):
            src = ROOT / "Data" / "figures" / (fig + ext)
            shutil.copy2(src, assets / (Path(fig).name + ext))
    for _ in range(2):
        r = subprocess.run(["xelatex", "-interaction=nonstopmode", "poster.tex"], cwd=P, capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            print(r.stdout[-4000:])
            raise RuntimeError("échec de compilation du poster")
    print("poster.pdf généré")


if __name__ == "__main__":
    main()
