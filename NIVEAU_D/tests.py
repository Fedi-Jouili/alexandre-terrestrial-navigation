"""Régression ciblée de la présentation et des parcours civils."""
import subprocess
import sys
import os
import tempfile
from etat_d import D,R

if __name__=='__main__':
    args=[sys.executable,'-B','-X','utf8','-m','pytest','-p','no:cacheprovider',
          '-q','-rsf','--tb=short','dashboard/tests','tests/test_civil.py','tests/test_niveau_b.py',
          'tests/test_niveau_a.py::test_cumul_horaire_et_diagnostic','--deselect=tests/test_civil.py::test_livrables_civils']
    with tempfile.TemporaryDirectory(prefix='test_ro_d_') as dossier:
        env=dict(os.environ,PYTEST_DEBUG_TEMPROOT=dossier)
        run=subprocess.run(args,cwd=R,capture_output=True,encoding='utf8',errors='replace',env=env)
    journal=run.stdout+'\n'+run.stderr
    (D/'pytest.log').write_text(journal,encoding='utf8')
    print(journal[-995:])
    sys.exit(run.returncode or int('Windows fatal exception' in journal))
