from etat_b import R,lire
import re,sys
for p in sorted((R/'notebooks').glob('*.ipynb')):
    code=''.join(''.join(x['source'])+'\n' for x in lire(p)['cells'] if x['cell_type']=='code')
    print(p.name[:2], ' | '.join(l for l in code.splitlines() if re.search(r"""\bRO\b|\.cwd\(|^ROOT =|^RACINE =|^root =|^BASE_DIR""",l))[:380])
print('-----')
import pandas as pd
d=pd.read_csv(R/'Data/processed/historical_connections.csv')
print(d.relation.value_counts().to_dict(),d[d.from_place==d.to_place].relation.value_counts().to_dict())
print(pd.read_csv(R/'Data/processed/places.csv',nrows=0).columns.tolist())
print(pd.read_csv(R/'results/v2/e2/analysis/instances_flat.csv',nrows=0).columns.tolist()[:45])
print(pd.read_csv(R/'Data/processed/geo/observations_antiques.csv',keep_default_na=False).query("obs_id in ['GA20','GA21','GA30','GA31']")[['obs_id','fichier_original','extrait_grc_verifie','fichier_traduction']].to_string(index=False))
