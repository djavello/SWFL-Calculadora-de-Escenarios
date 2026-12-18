"""Robustness: re-estimate one common multiplier without historical output classes."""
from temporal import *
def main():
    lam,panels,choice=prepare()
    # Earlier three-window aggregates never reach across the origin to fit lambda.
    # Freeze forecasts, compare common response grid on prior conditional months.
    # Small bank on all 7 single edits and all 7 jointly.
    grid=[(0.,.4),(.25,.4),(.5,.4),(1.,.4),(.5,1.4),(1.,1.4)]
    actions=groups[:7]+[groups[-1]]
    scores=[];profile=[]
    for t in range(16,27):
        e=engine_at(panels[t],choice)
        best=int(np.argmin(np.mean(scores,axis=0))) if scores else 0
        total=[]
        for ci,c in enumerate(cities):
            x=panels[t][ci]
            rc=raw[ci,:t+1].copy()
            revealed=reveal(rc,x,lam)
            # Invariance to arbitrary masking of every other field at reveal time.
            if t==18:
                for j in controls:
                    test=rc.copy()
                    test[-1]=rc[-2]
                    test[-1,j]=rc[-1,j]
                    # Only the selected field is consumed. Use separate helpers per field.
                    if j in flows:v=flow(test[:,j])[-1]
                    elif j==3:v=test[-1,j]
                    else:
                        w=x[:,weights[j]]
                        v=smooth(mat(np.r_[w,w[-1]]),test[:,j],lam[j],bounds=bounds(j))[-1]
                    assert round(float(v),1 if j==5 else 0)==revealed[j]
            scale=np.maximum(np.median(abs(raw[ci,:t]),axis=0),1.)
            for g in actions:
                keys=[core.INDEX_MODEL[j] for j in g]
                ed={k:('value',revealed[k]) for k in g}
                valid=[i for i in core.MODEL_COLUMNS if i not in g]
                h=6 if t>=18 else 1
                estimates=[]
                for weight,ridge in grid:
                    model=copy.copy(e)
                    def uniform(self,changed):
                        vals=np.array([changed[k] for k in g])
                        gain=self.cov[:,keys]@np.linalg.solve(self.cov[np.ix_(keys,keys)]+ridge*np.eye(len(keys)),vals/self.std[keys])
                        v=np.clip(gain*self.std*weight,-self.cap,self.cap)
                        v[keys]=vals
                        return v
                    model.infer=MethodType(uniform,model)
                    estimates.append(roll(np.vstack([x[-2:],simulate(model,c,months[t+2],ed,h)])))
                err=((np.stack(estimates)-raw[ci,t:t+h])/scale)[:,:,valid]
                total.append(np.mean(abs(err[:,0]),axis=1))
                if t>=18:
                    profile.append((t,ci,len(g),best,np.mean(abs(err[best])),np.mean(err[best]**2),
                                    np.mean(abs(err[0])),np.mean(err[0]**2)))
        scores.append(np.mean(total,axis=0))
    prof=np.array(profile)
    print('grid',grid,'choices',prof[::72,3])
    print('matched groups, equal-weight groups',np.mean(prof[:,[4,6]],axis=0),np.mean(prof[:,[5,7]],axis=0)**.5)
    np.savez(folder/'robust.npz',profile=prof,grid=grid,scores=scores)
    check()
if __name__=='__main__':main()
