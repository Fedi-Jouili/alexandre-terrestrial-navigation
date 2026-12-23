from base_audit import *
import pandas as pd,numpy as np,networkx as nx
D=R/'Data/processed'
s={}
for p in ['availability_matrix_v2','resistance_smaa','resistance_dominance','resistance_extension/resistance_smaa','case_validation','climate_era5_crosscheck','r5_double_coding','segment_coverage_v2','historical_connections','bematist_detour','../metadata/sources','../../results/v3/abstract/multicritere_analyse','../../results/v2/e2/correction_A7/effet_A7_resume']:
    df=pd.read_csv(D/(p+'.csv'))
    out=dict(lignes=len(df),colonnes=list(df),manquants=df.isna().sum().to_dict())
    for c in ['statut','verdict_prop1','supportee_prudent','efficace_prudent','scenario','cas','source_id','relation','lot']:
        if c in df and df[c].nunique()<70:out[c]=df[c].value_counts().to_dict()
    if p=='historical_connections':
        for k,g in df.groupby('relation'):
            G=nx.DiGraph();G.add_edges_from(g[['from_place','to_place']].dropna().values.tolist())
            out[k]=dict(n=len(G),arcs=G.size(),boucles=nx.number_of_selfloops(G),cycles=not nx.is_directed_acyclic_graph(G),components=nx.number_weakly_connected_components(G))
    if 'smaa' in p:
        out['exemple']=df.head(1).to_dict('records')
        rc=[k for k in df if k.startswith('b') and k[-1].isdigit()]
        if rc:out['ecart_somme_b']=float(abs(df[rc].sum(axis=1)-1).max())
    if p.endswith('sources'):
        keep=df['lot'].fillna('').str.startswith('extension géographique')
        out['integre']=int(df[keep].decision.fillna('').str.startswith('Intégré').sum())
    if 'A7' in p:out['lignes_avant_apres']=df.head(10).to_dict('records')
    s[p]=out
    save('analyses.json',s)
a=R/'results/v2/e2/correction_A7/analyse_avant_A7/instances_flat.csv'
if a.exists():
    a=pd.read_csv(a).set_index('seed').sort_index()
    b=pd.read_csv(R/'results/v2/e2/analysis/instances_flat.csv').set_index('seed').sort_index()
    cols=list(set(a.select_dtypes('number').columns)&set(b.select_dtypes('number').columns))
    change=~np.isclose(a[cols].values,b[cols].values,equal_nan=True,rtol=1e-10,atol=1e-10)
    s['A7_verif']=dict(meme_index=a.index.equals(b.index),valeurs_modifiees=int(change.any(axis=1).sum()),champs_modifies=[col for j,col in enumerate(cols) if change[:,j].any()])
save('analyses.json',s)
print('ok')
