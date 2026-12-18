"""Construction de notebooks à partir d'une liste de cellules (source unique, versionnable)."""
from pathlib import Path

import nbformat

SETUP = '''import sys
from pathlib import Path
ROOT = next(p for p in [Path.cwd(), *Path.cwd().parents] if p.name == "RO")
sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from src.visualization import figs
figs.setup()
pd.set_option("display.width", 140)'''


def build(path: str, cells: list[tuple[str, str]]) -> None:
    nb = nbformat.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    for kind, src in cells:
        src = src.strip("\n")
        nb.cells.append(nbformat.v4.new_markdown_cell(src) if kind == "md" else nbformat.v4.new_code_cell(src))
    Path(path).write_text(nbformat.writes(nb), encoding="utf-8")
