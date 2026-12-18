"""Reconstruct independent training prefixes from the rolling workbook."""
import inspect, hashlib
from pathlib import Path
import numpy as np
import openpyxl as xl
import simulate_redfin_statistically as rec
import swfl_simulador_etapa6 as core
from swfl_forecasting_etapa7 import candidate, METHODS, add_month
from swfl_horizonte_4_a_6_meses_etapa7 import extend_six_months
from swfl_motor_escenarios_conservador_etapa7 import ConservativeScenarioEngine,WEIGHTS

folder=Path(__file__).resolve().parents[2]/'outputs'/'reliability'
folder.mkdir(parents=True,exist_ok=True)
base=next(Path().glob('SWFL_Redfin_Base_Original*.xlsx'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check():
    assert sha(base)=='6376116db591520f2bab743b6a86d8afafa0b11ee9bdd9d345e1aebc98bed8d6'
    assert sha(core.SOURCE)=='143acba80a4090a10d3e4618741123a8ce39059adadfcd007e3f5656e0e99e6f'
    assert hashlib.sha256(Path(rec.__file__).read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='6397c8abceeccfa14834c5c83ede81e11e46d60d4a83261ef58871225f0e8f60'
check()
wb=xl.load_workbook(base,read_only=True,data_only=True)
hdr,*rows=wb.active.values
wb.close()
cols=list(hdr[2:16])
cities=sorted(set(r[0] for r in rows))
months=[add_month('2024-01',i) for i in range(34)]
assert len(cities)==9 and len(rows)==288
raw=np.empty((9,32,14))
for ci,c in enumerate(cities):
    rr=sorted([r for r in rows if r[0]==c],key=lambda r:r[1])
    assert [str(r[1])[:7] for r in rr]==months[2:]
    assert [str(r[16])[:7] for r in rr]==months[:-2] and [str(r[17])[:7] for r in rr]==months[2:]
    raw[ci]=[r[2:16] for r in rr]
assert np.isfinite(raw).all()
# Change only fixed dimensions of pinned, local functions in an isolated namespace.
ns=vars(rec).copy()
for func in (rec.exact_flow,rec.exposure_matrix,rec.penalized_smooth):
    s=inspect.getsource(func).replace('range(32)','range(n-2)' if func==rec.exact_flow else 'range(len(monthly_volumes)-2)').replace('(32, 34)','(len(monthly_volumes)-2,len(monthly_volumes))').replace('n = 34','n = a.shape[1]')
    exec(s,ns)
flow,mat,smooth=[ns[x] for x in ('exact_flow','exposure_matrix','penalized_smooth')]
flows=sorted(cols.index(c) for c in rec.FLOW)
weights={cols.index(c):cols.index(v) for c,v in rec.WEIGHTS.items()}
assert flows==[1,2,4] and len(weights)==8 and cols[6]==rec.SUPPLY
def bounds(k):
    return (0.,100. if cols[k] in rec.PERCENT else 150. if cols[k] in rec.RATIO else np.inf)
def basic(r):
    x=np.zeros((len(r)+2,14))
    for j in flows:
        x[:,j]=flow(r[:,j])
        assert np.allclose(np.convolve(x[:,j],np.ones(3),'valid'),r[:,j])
    x[:,3]=np.rint(rec.backward_2_months(r[:,3]))
    x[:,11]=np.clip(rec.backward_2_months(r[:,11]),0,100)
    factor=np.clip(np.median(r[:,6]/np.maximum(r[:,3]*3/r[:,1],.01)),.75,1.25)
    pace=np.convolve(x[:,1],np.ones(3)/3,'valid')
    x[:,6]=np.clip(factor*x[:,3]/np.maximum(np.r_[pace[0],pace[0],pace],1),.1,36)
    return x
def tune(train):
    # Forward-only penalty selection. Do not use held-out weights or medians.
    assert train.shape[1]==12
    loss={k:np.zeros(len(rec.LAMBDAS)) for k in weights}
    for r in train:
        for i in range(8,12):
            x=basic(r[:i])
            for k,j in weights.items():
                w=x[:,j]; a=mat(w)
                for idx,l in enumerate(rec.LAMBDAS):
                    v=smooth(a,r[:i,k],l,bounds=bounds(k))
                    pred=np.average(v[[-2,-1,-1]],weights=w[[-2,-1,-1]])
                    loss[k][idx]+=((pred-r[i,k])/max(np.median(abs(r[:i,k])),1))**2
    return {k:rec.LAMBDAS[int(np.argmin(v))] for k,v in loss.items()}
def rebuild(r,lambdas):
    x=basic(r)
    for k,j in weights.items():
        x[:,k]=smooth(mat(x[:,j]),r[:,k],lambdas[k],bounds=bounds(k))
    x[:,12]=np.minimum(x[:,12],100-x[:,10])
    x[:,13]=np.minimum(x[:,13],x[:,9])
    x=np.array([[round(float(v),1 if k==5 else 2) for k,v in enumerate(row)] for row in x])
    assert np.all(x>0) and np.isfinite(x).all()
    return x
def prepare():
    lam=tune(raw[:,:12])
    print('lambda',lam)
    panels={}
    for n in range(13,27):
        panels[n]=np.stack([rebuild(r[:n],lam) for r in raw])
    # Flow methods chosen on three expanding one-step forecasts ending at window 16.
    choices={}
    for j in flows:
        def cost(method):
            losses=[]
            for t in range(13,16):
                for ci,x in enumerate(panels[t]):
                    pred=candidate(x[:,j],len(x)-1,1,method)
                    losses.append(abs(x[-2:,j].sum()+max(1,round(pred))-raw[ci,t,j])/np.mean(raw[ci,:t,j]))
            return np.mean(losses)
        choices[j]=min(METHODS,key=cost)
    print('flows',choices)
    return lam,panels,choices
def engine_at(panel,choices):
    n=panel.shape[1]
    training={c:dict(zip(months[:n],x)) for c,x in zip(cities,panel)}
    path={c:extend_six_months(r,choices,months[n-1]) for c,r in training.items()}
    return ConservativeScenarioEngine(path,train_end=months[n-1])
def reveal(r,x,lam):
    # Only each named input column enters its own proxy. No test output enters it.
    out={}
    for j in core.CONTROLS:
        if j in flows:v=flow(r[:,j])[-1]
        elif j==3:v=r[-1,j]
        else:
            w=x[:,weights[j]]
            v=smooth(mat(np.r_[w,w[-1]]),r[:,j],lam[j],bounds=bounds(j))[-1]
        out[j]=round(float(v),1 if j==5 else 0)
    assert min(out.values())>0
    return out
def roll(p):
    # p: two past months and the forecast months. Only predicted weights.
    y=p[2:].copy()
    for k in flows:y[:,k]=np.convolve(p[:,k],np.ones(3),'valid')
    for k,j in weights.items():
        y[:,k]=np.convolve(p[:,k]*p[:,j],np.ones(3),'valid')/np.maximum(y[:,j],1)
    return y
if __name__=='__main__':
    l,p,c=prepare()
    for n,v in p.items():
        e=engine_at(v,c)
        for ci,r in enumerate(raw):reveal(r[:n+1],v[ci],l)
    print('ok')
