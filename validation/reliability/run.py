"""Private, reproducible global audit. No remote services or live UI imports."""
import os,sys,subprocess,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[2]
scripts_dir=Path(__file__).resolve().parent
folder=root/'outputs'/'reliability'
os.chdir(root)
sys.path.insert(0,str(root))
os.environ['PYTHONPATH']=os.pathsep.join((str(root),os.environ.get('PYTHONPATH','')))
os.environ['OPENBLAS_NUM_THREADS']='1'

sys.dont_write_bytecode=True
from prefix import check,sha,raw,core,base
import json,csv,numpy as np,scipy,openpyxl
assert __debug__, 'Do not run with -O'
scripts=['temporal.py','independent.py','relations.py','stress.py','report.py','robustness.py']
files=[base,core.SOURCE,*sorted(root.glob('swfl_*.py')),root/'simulate_redfin_statistically.py',*sorted((root/'integration/dashboard').glob('*.*')),root/'integration/indicator_contract.py']
fingerprints=[sha(p) for p in files]
if '--verify-only' not in sys.argv:
    for script in scripts:
        print('Running',script,flush=True)
        subprocess.run([sys.executable,'-B','-u',str(scripts_dir/script)],check=True)
check()
assert [sha(p) for p in files]==fingerprints
b=openpyxl.load_workbook(folder/'Matriz.xlsx',read_only=True,data_only=True)
assert b['Matriz'].max_row==883 and b['Métodos'].max_row==193
rows=list(b['Matriz'].values)[1:]
assert len({r[:3] for r in rows})==882
assert len(set(r[0] for r in rows))==9
assert len(list(csv.reader((folder/'Matriz.csv').open(encoding='utf-8-sig'))))==883
assert b['Por vínculo'].max_row==756*6+1
import zipfile
with zipfile.ZipFile(folder/'Matriz.xlsx') as archive:
    assert all(b'<autoFilter' in archive.read('xl/worksheets/sheet%d.xml'%i) for i in range(1,len(b.sheetnames)+1))
stats=json.loads((folder/'stats.json').read_text())
o=np.load(folder/'oos.npz')
assert o['error'].shape==(9,9,127,6,6,14)
assert len(stats)==756 and np.array_equal(o['selected'],[np.argmin(o['loss'][:t].mean(0)) for t in range(2,11)])
z=o['error']*100
methods=[]
for line in list(b['Métodos'].values)[1:7]:
    k=len(methods)
    # Independent mask and aggregation check.
    errors=z[:,:,:,k,:,:]
    active=errors[np.broadcast_to(o['mask'][:,None,:],errors.shape)]
    assert len(active)==line[3]==584658
    assert np.allclose([abs(active).mean(),np.sqrt((active**2).mean())],line[4:6],atol=1e-10,rtol=0)
    methods.append(dict(policy=line[2],MAE=line[4],RMSE=line[5]))
assert len({r[0] for r in list(b['Cortes'].values)[1:]})==9
assert b['Coeficientes'].max_row==4033
for r in list(b['Estrés'].values)[1:]:assert sum(r[4:7])==9
report=dict(versions=[sys.version.split()[0],np.__version__,scipy.__version__,openpyxl.__version__],
 inputs={str(p.resolve().relative_to(root)):h for p,h in zip(files,fingerprints)},
 scripts={p.name:sha(p) for p in scripts_dir.glob('*.py')},
 matrix=len(rows),statistics=len(stats),direct_BY=sum(r['by0']<=.05 for r in stats),
 partial_BY=sum(r['by']<=.05 for r in stats),compatible=sum(r['pass'] for r in stats),
 sign_conflicts=sum(r['partial']*r['gain']<0 for r in stats),
 stress=json.loads((folder/'stress.json').read_text()),
 joint_screen=sum(r[-1] is True for r in rows),methods=methods)
(folder/'Resumen.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
print({k:v for k,v in report.items() if k not in ['inputs','scripts','methods']})
b.close()
