"""Reçu de migration explicite, distinct de tout gel historique."""
from etat import A, R, sha
import sys
from hashlib import sha256
import json
from zipfile import ZipFile
sys.path.insert(0, str(R))
from tools import gel_geo, reference_geo

texte = gel_geo.GEL.read_text(encoding='utf8')
anciens = reference_geo._lignes(texte)
actifs = reference_geo._lignes(gel_geo.manifeste())
assert set(anciens) == set(actifs)
delta = {k:v for k,v in actifs.items() if anciens[k] != v}
assert set(delta) == {"src/logistics/model.py", "src/geonet/bicritere.py",
                      "src/geonet/reseau.py", "src/geodata/harmonise.py"}, list(delta)
with ZipFile(A / "sources_avant.zip") as z:
    for k in delta:
        assert sha256(z.read(k).replace(b"\r\n",b"\n")).hexdigest() == anciens[k]
recu = dict(gel=sha256(texte.encode()).hexdigest(), sources_actives=delta)
with (A / 'transition_geo.json').open('x',encoding='utf8') as f:
    json.dump(recu, f, indent=2)
print(recu)
print(reference_geo.verifier_reference())
