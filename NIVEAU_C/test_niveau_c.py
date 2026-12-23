"""Non-régression des expériences C. Ne recharge aucun graphe de production."""
import unittest
import numpy as np
import pandas as pd
from commun import C, CODES, lire, table, verifier
from generateur_v2 import etiqueter, voisinage_terrestre
from hors_zone import apprentissage, region, ajuster
from stabilite import blocs, choix, compter, bilan, simulations
from scipy.sparse import csr_matrix
from lots import verifier_lot, repeter, comparer_projet


class Temoin(unittest.TestCase):
    def test_enregistrement(self):
        verifier()
        t=lire(C/'prediction.json')
        self.assertEqual(t['ids'],lire(C/'decision_temoin.json')['temoin'])
        self.assertGreater(t['km'],t['geodesique_km'])

    def test_lectures_incompatibles(self):
        valeurs=table(C/'variantes_lecture.csv')
        for n,attendu in [(40,'False'),(42,'True')]:
            self.assertEqual([r['depasse_15_pourcent'] for r in valeurs if int(r['milles'])==n],[attendu]*3)
        self.assertIsNone(lire(C/'decision_temoin.json')['verdict_metrique'])

    def test_aveugle(self):
        verifier_lot('C1_codage_aveugle')
        self.assertEqual(table(C/'lot_codage/lecture.csv'),[])
        texte=(C/'lot_codage/LIRE.md').read_text(encoding='utf8')
        for marque in ('52,11','52.11','40 milles','42 milles','45 milles','56 milles','15 %'):
            self.assertNotIn(marque,texte)


class Terrestre(unittest.TestCase):
    def test_absence_et_iles(self):
        t=np.zeros((12,12),bool)
        t[1,1]=t[2,2]=t[9,9]=True
        g=dict(grille=dict(z=t,nord=12,ouest=0,pas=1),masques=dict(terre=t))
        df=pd.DataFrame(dict(lon=[1.5,2.5,9.5,10.5,1.5],lat=[10.5,9.5,2.5,2.5,1.5]))
        labels=etiqueter(df,g)
        self.assertEqual(labels,[1,1,2,2,0])
        self.assertEqual(voisinage_terrestre(df,labels),{(0,1),(2,3)})

    def test_alignement(self):
        df=pd.DataFrame(dict(lon=range(6),lat=[3.]*6))
        self.assertEqual(voisinage_terrestre(df,[1]*6,k=1),{(j,j+1) for j in range(5)})

    def test_coincidence(self):
        df=pd.DataFrame(dict(lon=[1.,1.,2.,2.,3.,3.],lat=[1.,1.,0.,2.,1.,3.]))
        p=voisinage_terrestre(df,[2]*6)
        self.assertTrue(all(i<j for i,j in p))
        self.assertEqual(set().union(*p),set(range(6)))

    def test_dimensions(self):
        with self.assertRaises(ValueError):
            voisinage_terrestre(pd.DataFrame(),[1])

    def test_aucun_franchissement_propose(self):
        for code in CODES:
            lignes=table(C/f'candidats_{code}.csv')
            ps=[x for x in lignes if int(x['candidat_v2'])]
            self.assertTrue(all(x['composante_a']==x['composante_b']!='0' for x in ps))
            self.assertEqual(len(ps),lire(C/f'reseau_{code}.json')['nouveau'])

    def test_s2_front(self):
        s=lire(C/'reseau_S2.json')
        self.assertFalse(s['avant']['passage'])
        self.assertTrue(s['apres']['passage'])
        self.assertEqual(s['etapes']['jadj'],20)
        for m in s['etapes']['mois'].values():
            self.assertEqual(m['arrivee'],29)
            for p in m['points']:
                ajouts=[x for j in p['arcs'] for x in s['etapes']['detail'][j]['ajouts']]
                self.assertEqual(ajouts,[['pleiades:912963','pleiades:922734']])

    def test_coupure_etapes(self):
        s=lire(C/'diagnostic_graphes.json')['S2']
        p=[v for v in s['coupure'] if v['seule']]
        self.assertEqual(sum(v['passe_seuil_aller'] for v in p),1)
        self.assertEqual(sum(v['passe_seuil_retour'] for v in p),1)
        self.assertFalse(s['passage_sans_les_deux'])


class Climat(unittest.TestCase):
    def test_zones_tampons(self):
        v=np.array([38,39,40,41,42,53,54,55,56,57])
        self.assertEqual(region(v).tolist(),[0,0,1,1,1,1,1,2,2,2])
        for z,ids in enumerate(([42,53,54,55,56,57],[38,57],[38,39,40,41,42,53])):
            self.assertEqual(v[apprentissage(v,z)].tolist(),ids)

    def test_medianes_sans_fuite(self):
        d=pd.DataFrame([dict(lon=x,mois=m,prec=0.,tmin=0.,tmax=0.,PRECTOTCORR=0.,T2M=x)
                  for x in [34,50,58] for m in range(1,13)])
        q=ajuster(d)[0]
        d.loc[d.lon==50,'T2M']=500.
        q2=ajuster(d)[0]
        np.testing.assert_array_equal(q[1],q2[1])
        self.assertFalse(np.array_equal(q[2],q2[2]))

    def test_saison_et_coupure(self):
        a=blocs(np.array([39.,39.,39.,39.,40.]),np.array([32.]*5),np.array([11,0,1,2,0]))
        self.assertEqual(len(set(a[:3])),1)
        self.assertEqual(len(set(a)),3)

    def test_tirages_partages(self):
        eye=csr_matrix(np.eye(2))
        menu=dict(lon=np.array([33.,34.]),mois=np.zeros(2,int),marges=np.zeros(2),
                  parts=eye,sommes=eye,durees=np.ones(2))
        q=np.tile([-1,0,1],(3,12,1))
        e=simulations(menu,q,np.array([0,0]),np.random.default_rng(43),100)
        np.testing.assert_array_equal(e[0],e[1])
        self.assertEqual(set(e[0]),{0,100})
        e2=simulations(menu,q,np.array([0,1]),np.random.default_rng(43),100)
        self.assertTrue((e2[0]!=e2[1]).any())

    def test_decision(self):
        e=np.array([[5,7,8],[3,4,6]])
        self.assertEqual(choix(e,5).tolist(),[0,1,-1])
        a=bilan(compter(0,choix(e,5)))
        self.assertEqual((a['pertes'],a['changement_option'],a['gains']),(1,1,0))
        self.assertEqual(bilan(compter(-1,choix(e,5)))['gains'],2)

    def test_menu_vide(self):
        d=choix(np.empty((0,3)),0)
        self.assertIsNone(bilan(compter(-1,d))['conditionnel'])

    def test_reference(self):
        x=table(C/'verification_parcours.csv')
        self.assertEqual(len(x),87)
        self.assertEqual(sum(int(r['etapes']) for r in x),1712)


class Replication(unittest.TestCase):
    def test_isolement_et_alteration(self):
        self.assertEqual(repeter(),lire(C/'lot_minimal/attendu.json'))

    def test_moteur_du_projet(self):
        self.assertEqual(comparer_projet(),lire(C/'lot_minimal/attendu.json'))

    def test_horizon(self):
        d=lire(C/'lot_minimal/attendu.json')
        self.assertEqual(d['35']['solution']['departs'],[0,30])
        self.assertIsNone(d['31']['solution'])
        self.assertEqual(d['31']['front'],[[4,300]])


if __name__=='__main__':
    unittest.main(verbosity=2)
