"""Entrée Streamlit hors du dossier contenant pages, pour enregistrer st.navigation dès la première requête."""
from pathlib import Path
import runpy

runpy.run_path(str(Path(__file__).resolve().parent / "dashboard" / "app.py"), run_name="__main__")
