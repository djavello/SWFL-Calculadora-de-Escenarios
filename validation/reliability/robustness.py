from temporal import *
from openpyxl import load_workbook
import hashlib

def run():
    data=np.load(folder/'oos.npz')
    E=data['error']*100
    mask=data['mask']
    z=E.transpose(0,3,1,2,4,5)
    z=z[:,:,np.broadcast_to(mask[:,None,:],z.shape[2:])]
    rng=np.random.default_rng(8711)
    out=[]
    for L in (2,3,6):
        idx=(rng.integers(0,9,(10000,(9+L-1)//L,1))+np.arange(L)).reshape(10000,-1)[:,:9]%9
        for err,metric in [(abs(z).mean(2),'MAE'),((z*z).mean(2),'RMSE')]:
            def avg(x):
                m=err[x].mean(1)
                return m if metric=='MAE' else np.sqrt(m)
            boot=avg(idx)
            loo=avg(np.array([np.delete(np.arange(9),i) for i in range(9)]))
            for k in range(1,6):
                effect=boot[:,k]-boot[:,0]
                drop=loo[:,k]-loo[:,0]
                out.append([models[k],metric,L,*np.percentile(effect,[2.5,97.5]),min(drop),max(drop)])
    b=load_workbook(folder/'Matriz.xlsx')
    for name in ['Robustez','Cobertura','Por ciudad','Por control']:
        if name in b:del b[name]
    w=b.create_sheet('Robustez')
    w.append(['Método','Pérdida','Bloque','Δ inferior 95%','Δ superior 95%','Mín. Δ omitir corte','Máx. Δ omitir corte'])
    for row in out:w.append(row)
    for row in out:
        if row[0]==models[3]:print(row[:3],np.round(row[3:],6))
    w=b.create_sheet('Cobertura')
    w.append(['Corte','Ciudad','Control','Desfase','Grupo','Ganancia MAE %','Ganancia RMSE %'])
    # Concentrate the diagnostic on any links that pass both criteria.
    for r in list(b['Matriz'].values)[1:]:
        if r[-1]!=True:continue
        ci=cities.index(r[0])
        from_names=[row[1] for row in list(b['Matriz'].values)[1:99:14]]
        to_names=[row[2] for row in list(b['Matriz'].values)[1:15]]
        ji=from_names.index(r[1]);k=to_names.index(r[2])
        a=E[:,ci,ji,:,3:,k]
        for t in range(9):
            x=np.delete(a,t,axis=0)
            ma=abs(x).mean((0,2));rm=np.sqrt((x*x).mean((0,2)))
            w.append([months[19+t],cities[ci],r[1],'4 a 6',r[2],100*(1-ma[0]/ma[4]),100*(1-rm[0]/rm[4])])
    w['A1']='Corte omitido';w['E1']='Salida'
    for name in ['Por ciudad','Por control']:
        w=b.create_sheet(name)
        w.append(['Grupo','Método','MAE normalizado','RMSE normalizado','Δ MAE vs original','Δ RMSE vs original'])
        for i in range(9 if name=='Por ciudad' else 7):
            x=E[:,i:i+1] if name=='Por ciudad' else E[:,:,i:i+1]
            m=mask if name=='Por ciudad' else mask[i:i+1]
            z=x.transpose(3,0,1,2,4,5)
            z=z[:,np.broadcast_to(m[:,None,:],z.shape[1:])]
            ma=np.mean(abs(z),1);rm=np.sqrt(np.mean(z*z,1))
            for k,title in enumerate(models):
                w.append([cities[i] if name=='Por ciudad' else core.DISPLAY[controls[i]],title,ma[k],rm[k],ma[k]-ma[0],rm[k]-rm[0]])
    import copy
    for s in b.worksheets[-4:]:
        s.freeze_panes='B2';s.auto_filter.ref=s.dimensions
        for cell in s[1]:
            cell._style=copy.copy(b['Matriz']['A1']._style)
            s.column_dimensions[cell.column_letter].width=34
        for row in list(s.rows)[1:]:
            for cell in row:
                if isinstance(cell.value,float):cell.number_format='0.00000'
    for k in ('B','C','D'):b['Coeficientes'].column_dimensions[k].width=112 if k=='B' else 25
    for s in b:
        if s.title in ('Inferencia','Matriz','Por vínculo'):
            for k in 'ABC':s.column_dimensions[k].width=24
    b.save(folder/'Matriz.xlsx')
    c=load_workbook(folder/'Matriz.xlsx',read_only=True)
    assert c['Matriz'].max_row==883
    for k in range(0,c['Cobertura'].max_row-1,9):
        z=np.array([r[-2:] for r in list(c['Cobertura'].values)[k+1:k+10]])
        print('leave origin out',z.min(0),z.max(0))
    assert all((r[4]+r[5]+r[6]==9) for r in list(c['Estrés'].values)[1:])
    assert len(list(c['Coeficientes'].values))==4033
    check()
if __name__=='__main__':run()
