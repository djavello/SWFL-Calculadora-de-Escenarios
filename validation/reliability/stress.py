from temporal import *
def main():
    data=core.read_data()
    choice,_=__import__('swfl_forecasting_etapa7').calibration(data)
    original=engine_at(np.array([[data[c][m] for m in months] for c in cities]),choice)
    counts=np.zeros((9,7,6,6,14))
    totals=0;controls_tested=0;maxerr=0
    shifts=[-20,-10,-5,5,10,20]
    for ci,c in enumerate(cities):
        full=original.data[c]
        start='2026-11'
        b=np.array([full[add_month(start,i)] for i in range(6)])
        assert np.allclose(simulate(original,c,start,{},6),b,rtol=0,atol=1e-8)
        prior=[full['2026-09'][1],full['2026-10'][1]]
        def pace(z):return np.convolve(prior+z[:,1].tolist(),np.ones(3),'valid')
        def edit(j,p):
            return ('value',round(float(b[0,j])*(1+p/100),1 if j==5 else 0))
        def verify(ed):
            nonlocal totals,controls_tested,maxerr
            y=simulate(original,c,start,ed,6)
            assert np.all(y[:,[10,11,12]]<=100+1e-9)
            expected=b[:,6]*(y[:,3]/b[:,3])*(pace(b)/pace(y))
            maxerr=max(maxerr,float(abs(expected-y[:,6]).max()))
            assert np.allclose(expected,y[:,6],rtol=0,atol=1e-10)
            totals+=1;controls_tested+=len(ed)
            return y-b
        for ji,j in enumerate(controls):
            for qi,p in enumerate(shifts):
                counts[ci,ji,qi]=verify({j:edit(j,p)})
        for g in groups[7:]:
            for sign in (-1,1):
                verify({j:edit(j,sign*10*(-1)**k) for k,j in enumerate(g)})
        # For every isolated edit, explicitly fix a second control at baseline.
        for j in controls:
            for k in controls:
                if j!=k:verify({j:edit(j,10),k:('value',float(b[0,k]))})
        for p in (-20,-10,-5,5,10,20):
            assert abs(verify({0:edit(0,p),1:('value',b[0,1]),3:('value',b[0,3])})[0,6])<1e-9
            assert verify({1:edit(1,p),3:('value',b[0,3])})[0,6]*p<0
            assert verify({3:edit(3,p),1:('value',b[0,1])})[0,6]*p>0
    print(totals,controls_tested,maxerr)
    print('price up, down flat up')
    for i in range(14):
        v=counts[:,0,3:,0,i]
        print(i,int((v<-1e-9).sum()),int((abs(v)<=1e-9).sum()),int((v>1e-9).sum()))
    np.save(folder/'stress.npy',counts)
    (folder/'stress.json').write_text(json.dumps([totals,controls_tested,maxerr]))
    check()
if __name__=='__main__':main()
