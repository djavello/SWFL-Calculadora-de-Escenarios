from temporal import *
from scipy.stats import t as student

def partial(a):
    z=np.column_stack((np.ones(len(a)),a[:,2:]))
    return a[:,:2]-z@np.linalg.lstsq(z,a[:,:2],rcond=None)[0]
def corr(a):
    u,v=partial(a).T
    return float(u@v/np.sqrt((u@u)*(v@v)))
def fit(a,L):
    u,v=partial(a).T
    b=u@v/(u@u)
    df=len(u)-a.shape[1]
    g=u*(v-b*u)
    meat=g@g+2*sum((1-i/(L+1))*(g[i:]@g[:-i]) for i in range(1,L+1))
    se=np.sqrt(meat*len(u)/df)/(u@u)
    return float(b),float(2*student.sf(abs(b/se),df))
def adjust(p,by=False):
    p=np.asarray(p)
    order=np.argsort(p)
    rank=np.arange(1,len(p)+1)
    multiplier=np.sum(1/rank) if by else 1
    q=np.minimum.accumulate((p[order]*len(p)*multiplier/rank)[::-1])[::-1]
    return np.minimum(1,q[np.argsort(order)])
def bootstrap_cov(x,L):
    rng=np.random.default_rng(61217+L)
    n=len(x)
    idx=(rng.integers(0,n,(2000,(n+L-1)//L,1))+np.arange(L)).reshape(2000,-1)[:,:n]%n
    z=x[idx]
    z-=np.mean(z,axis=1,keepdims=True)
    return z.transpose(0,2,1)@z
def interval(C,ids):
    m=C[:,ids,:][:,:,ids]
    v=m[:,0,1]/np.sqrt(m[:,0,0]*m[:,1,1])
    # Schur complement for the conditional covariance.
    try:r=m[:,:2,:2]-m[:,:2,2:]@np.linalg.solve(m[:,2:,2:],m[:,2:,:2])
    except np.linalg.LinAlgError:r=m[:,:2,:2]-m[:,:2,2:]@np.linalg.pinv(m[:,2:,2:])@m[:,2:,:2]
    p=r[:,0,1]/np.sqrt(r[:,0,0]*r[:,1,1])
    assert np.isfinite(p).all()
    return [*np.percentile(v,[2.5,97.5]),*np.percentile(p,[2.5,97.5])]
def main():
    data=core.read_data()
    engine=ConservativeScenarioEngine(data,train_end='2026-10')
    stats=[]
    for ci,c in enumerate(cities):
        v=np.stack([data[c][m] for m in months])
        x=np.diff(v,axis=0)
        for j in core.LOG_COLUMNS:x[:,j]=np.diff(np.log(v[:,j]))
        covs=[bootstrap_cov(x,L) for L in [3,6]]
        for j in controls:
            gain=engine.infer({j:.0001})/.0001
            for k in core.MODEL_COLUMNS:
                if k==j:continue
                ids=[j,k]+[z for z in controls if z not in (j,k)]
                a=x[:,ids]
                b,p=fit(a,3)
                direct,p0=fit(a[:,:2],3)
                r=corr(a)
                beta=float(gain[core.INDEX_MODEL[k]])
                windows=[corr(a[i:i+18]) for i in range(16)]
                row=dict(ci=ci,j=j,k=k,gain=beta,r=corr(a[:,:2]),b0=direct,p0=p0,partial=r,coef=b,p=p,
                         p1=fit(a,1)[1],p6=fit(a,6)[1],r2=r*r,inc=r*r*np.var(partial(a)[:,1])/np.var(a[:,1]),
                         early=corr(a[:16]),late=corr(a[16:]),agreement=float(np.mean(np.sign(windows)==np.sign(r))),
                         low=min(windows),high=max(windows))
                for L,C in zip((3,6),covs):
                    for label,num in zip(['rlo','rhi','lo','hi'],interval(C,ids)):row[label+str(L)]=float(num)
                stats.append(row)
    assert len(stats)==756
    # Correct across both direct and partial directed tests together.
    for by,key in [(False,'bh'),(True,'by')]:
        q=adjust([row[v] for v in ('p0','p') for row in stats],by)
        for i,row in enumerate(stats):
            row[key+'0']=float(q[i]);row[key]=float(q[i+len(stats)])
    for row in stats:
        r=row
        r['stable']=bool(r['early']*r['partial']>0 and r['late']*r['partial']>0 and r['agreement']>=.75)
        r['robust']=bool(r['lo3']*r['hi3']>0 and r['lo6']*r['hi6']>0 and r['lo3']*r['partial']>0 and r['lo6']*r['partial']>0)
        r['pass']=bool(r['stable'] and r['robust'] and r['by']<=.05 and r['inc']>=.01 and r['gain']*r['partial']>0)
    for key in ['p0','p','bh0','bh','by0','by','stable','robust','pass']:
        print(key,sum(row[key] if type(row[key])==bool else row[key]<=.05 for row in stats))
    print('opposite',sum(r['partial']*r['gain']<0 for r in stats))
    (folder/'stats.json').write_text(json.dumps(stats,allow_nan=False))
    check()
if __name__=='__main__':main()
