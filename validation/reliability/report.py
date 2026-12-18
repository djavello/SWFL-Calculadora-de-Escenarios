from temporal import *
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from collections import Counter
import csv

labels=['Precio venta','Ventas','Nuevos listados','Inventario','Pendientes','Días mercado','Meses oferta','Precio/pie²','Precio de listado','Venta/listado','Bajo lista','Inventario >60d','Sobre lista','Venta/lista original']
D=np.load(folder/'oos.npz')
E=D['error']
A=D['absolute']
M=D['mask']
S=np.load(folder/'stress.npy')
R={(r['ci'],r['j'],r['k']):r for r in json.loads((folder/'stats.json').read_text())}
wb=xl.Workbook()
wb.remove(wb.active)
def table(title,cols,freeze='B2'):
    sheet=wb.create_sheet(title)
    sheet.append(cols.split('|'))
    sheet.freeze_panes=freeze
    return sheet
def finish():
    for sheet in wb:
        sheet.auto_filter.ref=sheet.dimensions
        sheet.sheet_view.showGridLines=False
        sheet.sheet_view.zoomScale=85
        sheet.row_dimensions[1].height=36
        sheet.sheet_properties.pageSetUpPr.fitToPage=True
        for j,header in enumerate(sheet[1],1):
            sheet.column_dimensions[get_column_letter(j)].width=min(98,max(17,len(header.value)+3,max([len(str(cell.value)) for cell in sheet[get_column_letter(j)][:40] if cell.data_type=='s']+[0])+2))
        for i,row in enumerate(sheet.rows):
            for j,cell in enumerate(row):
                if not i:
                    cell.font=Font(name='Calibri',size=11,bold=True,color='FFFFFF')
                    cell.fill=navy
                    cell.alignment=Alignment(vertical='center',wrap_text=True)
                else:
                    if i%2==0:cell.fill=stripe
                    if cell.value in ('Señal exploratoria','Identidad','Valor fijado'):cell.fill=mint
                    if isinstance(cell.value,float):cell.number_format='0.00000'
        if sheet.title=='Guía':
            sheet.column_dimensions['B'].width=109
            for row in list(sheet.rows)[1:]:
                row[1].alignment=Alignment(wrap_text=True,vertical='center')
                sheet.row_dimensions[row[1].row].height=48
    wb.save(folder/'Matriz.xlsx')
    b=xl.load_workbook(folder/'Matriz.xlsx',read_only=True)
    assert b['Matriz'].max_row==883 and b['Inferencia'].max_row==757
    assert len({row[:3] for row in list(b['Matriz'].values)[1:]})==882
    assert all(c.data_type!='e' for w in b for row in w for c in row)
    print([(s.title,s.max_row-1) for s in b])
    b.close()
navy=PatternFill('solid',fgColor='173954')
stripe=PatternFill('solid',fgColor='EDF5F8')
mint=PatternFill('solid',fgColor='BDEBDC')

guide=table('Guía','Hoja |Cómo leer los resultados')
for title,desc in [
('Alcance','Resultados privados. Referencia original de las etapas 6–8. No se evalúan las versiones experimentales de precio del dashboard. Sin uso causal.'),
('Matriz','Una fila por ciudad × control × indicador. El coeficiente es la derivada local original sin redondeo ni saturación. La columna +10 % usa el escenario de noviembre de 2026 y unidades naturales.'),
('Inferencia','Cambios mensuales v3. Correlación parcial controlando los demás controles, salvo la propia salida. R² incremental en fracción. Intervalos de correlación por bloques móviles circulares.'),
('Multiplicidad','p HAC con 3 rezagos y sensibilidad 1 y 6. BH y BY corrigen conjuntamente 1,512 contrastes dirigidos directos y parciales, incluidos pares simétricos. Umbral exploratorio BY de 0.05.'),
('Coeficientes','Una fila por conjunto, entrada y salida estadística libre. Local en escala transformada. La ganancia depende de las otras entradas fijadas. Valores compartidos entre ciudades.'),
('Métodos','Errores normalizados × 100 del agregado móvil. No son MAPE. Menor es mejor. Se excluyen controles fijados y meses de oferta. IC del cambio en pérdida frente al original, por bloques de tres cortes.'),
('Por vínculo','Resultados condicionados a un solo control. MAE en la unidad del indicador móvil y errores normalizados. Comparar con Neutro. Los promedios mensuales ponderados aproximan medianas agregadas.'),
('Cortes','Solo se usa el pasado para ajustar el procedimiento. El primer mes revela los controles como hipótesis, no una predicción de esas entradas. Los meses 4 a 6 ya no solapan esa ventana.'),
('Estrés','Conteos de respuestas a intervenciones individuales del motor original. Signos frente al mismo mes sin edición. Los valores fijados y las identidades se comprueban por separado.'),
('Decisión','Señal exploratoria no significa autorización. Requerir confirmación independiente, menor error y coherencia antes de cambiar el motor. Consulte Informe.md para los criterios.')]:
    guide.append([title,desc])

overview=table('Métodos','Grupo|Horizonte|Método|N celdas|MAE norm ×100|RMSE norm ×100|Δ MAE|IC inf|IC sup|Δ RMSE|IC inf RMSE|IC sup RMSE|Cortes gana MAE|Cortes gana RMSE','D2')
rng=np.random.default_rng(61217)
ix=(rng.integers(0,9,(10000,3,1))+np.arange(3)).reshape(-1,9)%9
for name,gi in [('Todos',slice(None)),('Individual',slice(7)),('Combinado',slice(7,None)),('Siete',slice(-1,None))]:
    for hname,h in [('1 a 6',slice(None)),('Entrada',slice(1)),('4 a 6',slice(3,None))]+[(str(i+1),slice(i,i+1)) for i in range(1,6)]:
        sub=E[:,:,gi,:,h,:]
        mat=np.moveaxis(sub,3,1)
        z=mat[:,:,np.broadcast_to(M[gi,None,:],mat.shape[2:])]*100
        ma=abs(z).mean(2);sq=(z**2).mean(2)
        blockma=ma[ix].mean(1);blockrm=np.sqrt(sq[ix].mean(1))
        for k,method in enumerate(models):
            row=[name,hname,method,z.shape[0]*z.shape[2],ma[:,k].mean(),np.sqrt(sq[:,k].mean())]
            for v,b in [(ma.mean(0),blockma),(np.sqrt(sq.mean(0)),blockrm)]:
                row.extend([v[k]-v[0],*np.percentile(b[:,k]-b[:,0],[2.5,97.5])])
            row.extend([int((ma[:,k]<ma[:,0]).sum()),int((sq[:,k]<sq[:,0]).sum())])
            overview.append(row)
            if name=='Todos' and hname=='1 a 6':print(method,np.round(row[4:],5))
ref=table('Proyección','Horizonte|Referencia sin intervención|MAE norm ×100|RMSE norm ×100')
for hname,h in [('1 a 6',slice(None)),('4 a 6',slice(3,None))]:
    for k,method in enumerate(['Etapa 7 recalibrada','Último agregado móvil']):
        a=D['ref'][:,:,k,h,:]*100
        ref.append([hname,method,abs(a).mean(),np.sqrt(np.mean(a*a))])
rob=np.load(folder/'robust.npz')
cuts=table('Cortes','Corte|Ventanas|Primer objetivo|Último objetivo|Selección previa|Peso uniforme auxiliar|Ridge auxiliar|MAE original|MAE neutro')
for t in range(9):
    vals=rob['grid'][int(rob['profile'][72*t,3])]
    cuts.append([months[t+19],18+t,months[t+20],months[t+25],models[D['selected'][t]],*vals,*D['loss'][t+2,[0,4]]])
coef=table('Coeficientes','Nº|Controles fijados|Entrada|Salida|Ganancia local','E2')
coef.column_dimensions['B'].width=80
engine=ConservativeScenarioEngine(core.read_data(),train_end='2026-10')
mult={(j,k):[] for j in controls for k in core.MODEL_COLUMNS if k!=j}
for g in groups:
    for j in g:
        grad=engine.infer({k:(1e-5 if k==j else 0.) for k in g})/1e-5
        for k in core.MODEL_COLUMNS:
            if k in g:continue
            effect=grad[core.INDEX_MODEL[k]]
            mult[j,k].append(effect)
            coef.append([len(g),', '.join(labels[i] for i in g),labels[j],labels[k],effect])
print('flips',sum(min(g)<0<max(g) for g in mult.values()),'gains',sum(map(len,mult.values())))
matrix=table('Matriz','Ciudad|Control|Indicador|Tipo|Diagnóstico|Ganancia|Mín. conjunta|Máx. conjunta|Δ con +10 %|r directa|r parcial|BY parcial|R² incremental|Estable|IC robusto|MAE orig 4–6|MAE neutro 4–6|Mejora MAE %|Mejora RMSE %|Gana cortes|Pasa filtro completo','D2')
inf=table('Inferencia','Ciudad|Control|Indicador|r directa|Pendiente simple|p simple|BH simple|BY simple|r parcial|Pendiente parcial|p parcial|BH parcial|BY parcial|p HAC 1|p HAC 6|R² parcial|Δ R²|r primera mitad|r segunda mitad|Concordancia 18m|Mín. 18m|Máx. 18m|Inf directa B3|Sup directa B3|Inf parcial B3|Sup parcial B3|Inf directa B6|Sup directa B6|Inf parcial B6|Sup parcial B6','D2')
link=table('Por vínculo','Ciudad|Control|Indicador|Método|MAE nativo 1–6|MAE norm 1–6|RMSE norm 1–6|MAE norm 4–6|RMSE norm 4–6','D2')
stress=table('Estrés','Control|Cambio %|Mes desde ajuste|Indicador|Disminuye|Igual|Aumenta|Mediana Δ','E2')
counts=Counter()
for ci,c in enumerate(cities):
    for ji,j in enumerate(controls):
        for k in range(14):
            ids=[c,labels[j],labels[k]]
            impact=float(S[ci,ji,4,0,k])
            if k in (j,6):
                reason='Identidad' if k==6 else 'Valor fijado'
                matrix.append(ids+[reason,'Comprobado',None,None,None,impact])
                continue
            r=R[ci,j,k]
            inf.append(ids+[r[key] for key in 'r b0 p0 bh0 by0 partial coef p bh by p1 p6 r2 inc early late agreement low high rlo3 rhi3 lo3 hi3 rlo6 rhi6 lo6 hi6'.split()])
            z=E[:,ci,ji,:,:,k]*100
            v=z[:,:,3:]
            ma=abs(v).mean((0,2));rm=np.sqrt(np.mean(v*v,(0,2)))
            for l,method in enumerate(models):
                link.append(ids+[method,A[:,ci,ji,l,:,k].mean(),abs(z[:,l]).mean(),np.sqrt((z[:,l]**2).mean()),ma[l],rm[l]])
            def skill(v):return (1-v[0]/v[4])*100 if v[4]>1e-10 else 0.
            wins=int((abs(v[:,0]).mean(1)<abs(v[:,4]).mean(1)).sum())
            useful=skill(ma)>=2 and skill(rm)>=2 and wins>=7
            counts['useful']+=int(useful)
            counts['both']+=int(r['pass'] and useful)
            counts['sign']+=int(r['gain']*r['partial']<0)
            reason='Señal exploratoria' if r['pass'] else 'Signo discordante' if r['gain']*r['partial']<0 else 'Incierta'
            matrix.append(ids+['Estadística',reason,r['gain'],min(mult[j,k]),max(mult[j,k]),impact,r['r'],r['partial'],r['by'],r['inc'],r['stable'],r['robust'],ma[0],ma[4],skill(ma),skill(rm),wins,bool(r['pass'] and useful)])
for ji,j in enumerate(controls):
    for qi,q in enumerate([-20,-10,-5,5,10,20]):
        for h in range(6):
            for k in range(14):
                x=S[:,ji,qi,h,k]
                stress.append([labels[j],q,h,labels[k],int((x< -1e-9).sum()),int((abs(x)<=1e-9).sum()),int((x>1e-9).sum()),float(np.median(x))])
print(counts)
with (folder/'Matriz.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(matrix.values)
wb.move_sheet(matrix,offset=1-wb.index(matrix))
finish()
check()
