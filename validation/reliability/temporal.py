from prefix import *
from itertools import combinations
import copy
import json
from types import MethodType
from functools import lru_cache

controls=core.CONTROLS
groups=[g for n in range(1,8) for g in combinations(controls,n)]
models=['Original','Ridge 1.40','Mitad','Filtro de signo','Neutro','Selección previa']
def signs(panel):
    z=np.stack([core.transformed_difference(b,a) for a,b in zip(panel,panel[1:])])
    a,b=np.array_split(z,2)
    return [np.sign(np.cov(v.T)) for v in [a,b]]

def alternate(engine,kind,panel):
    if kind==0:return engine
    e=copy.copy(engine)
    city_signs=signs(panel)
    @lru_cache(None)
    def gain(keys):
        idx=[core.INDEX_MODEL[j] for j in keys]
        mat=e.cov[:,idx]@np.linalg.inv(e.cov[np.ix_(idx,idx)]+(1.4 if kind==1 else .4)*np.eye(len(keys)))
        for i,k in enumerate(core.MODEL_COLUMNS):
            if k not in keys:
                mat[i]*=WEIGHTS.get(k,.5)
                if kind==3:
                    mat[i]*=(np.sign(mat[i])==city_signs[0][i,idx]) & (np.sign(mat[i])==city_signs[1][i,idx])
        if kind==2:mat*=.5
        if kind==4:mat*=0
        return idx,mat
    def infer(self,changed):
        keys=tuple(sorted(changed))
        idx,g=gain(keys)
        vals=np.array([changed[k] for k in keys])
        shift=np.clip((g@(vals/self.std[idx]))*self.std,-self.cap,self.cap)
        shift[idx]=vals
        return shift
    e.infer=MethodType(infer,e)
    return e

def simulate(engine,city,start,edits,h):
    rows=engine.simulate(city,start,edits,ahead=h)
    assert len(rows)==h
    y=np.array([[r['escenario'][k] for k in core.DISPLAY] for r in rows])
    assert all(y[0,k]==val for k,(_,val) in edits.items())
    assert np.isfinite(y).all() and y.min()>=0 and np.all(y[:,10]+y[:,12]<=100.00001) and np.all(y[:,13]<=y[:,9]+1e-9)
    assert np.all(y[:,list(core.COUNTS)]%1==0) and np.all(y[:,list(core.SHARES)]<=100)
    return y

def main():
    lam,panels,choices=prepare()
    # Reserve 16,17 for selector warmup. Score 18..26, all six endpoints.
    errors=np.empty((9,9,127,6,6,14))
    abs_err=np.empty_like(errors)
    ref=np.empty((9,9,2,6,14))
    mask=np.array([[k not in g and k!=6 for k in range(14)] for g in groups])
    loss=[];chosen=[]
    for t in range(16,27):
        engine=engine_at(panels[t],choices)
        method=int(np.argmin(np.mean(loss,axis=0))) if loss else 4
        h=6 if t>=18 else 1
        scores=[]
        for ci,c in enumerate(cities):
            # Training stops at t-1 (zero-based). No scenario uses a hidden output.
            train=raw[ci,:t]
            x=panels[t][ci]
            scale=np.maximum(np.median(abs(train),axis=0),1.)
            controls_known=reveal(raw[ci,:t+1],x,lam)
            start=months[t+2]
            if t>=18:
                base=simulate(engine,c,start,{},6)
                ref[t-18,ci,0]=(roll(np.vstack([x[-2:],base]))-raw[ci,t:t+6])/scale
                ref[t-18,ci,1]=(train[-1]-raw[ci,t:t+6])/scale
            engines=[alternate(engine,k,x) for k in range(5)]
            for gi,g in enumerate(groups):
                ed={k:('value',controls_known[k]) for k in g}
                predictions=np.stack([roll(np.vstack([x[-2:],simulate(m,c,start,ed,h)])) for m in engines])
                delta=predictions-raw[ci,t:t+h]
                scores.append(np.mean(abs(delta[:,0]/scale)[:,mask[gi]],axis=-1))
                if t>=18:
                    delta=np.concatenate((delta,delta[method:method+1]))
                    errors[t-18,ci,gi]=delta/scale
                    abs_err[t-18,ci,gi]=abs(delta)
        if t>=18:chosen.append(method)
        loss.append(np.mean(scores,axis=0))
        print('cut',t,months[t+1],method,np.round(loss[-1],6),flush=True)
    assert np.isfinite(errors).all()
    np.savez_compressed(folder/'oos.npz',error=errors,absolute=abs_err,ref=ref,mask=mask,selected=chosen,loss=loss)
    (folder/'calibration.json').write_text(json.dumps(dict(lambdas=lam,flows=choices),indent=2))
    check()
if __name__=='__main__':main()
