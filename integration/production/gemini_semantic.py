"""On-demand, free-tier synthetic evaluation only. Never accepts external series."""
import hashlib, json, os, re, time, sys
from datetime import datetime, timezone
from http.client import HTTPSConnection
from pathlib import Path
from .groq_review import request, bind, packet, canonical, prepare
from .evidence import _snapshot, synthetic_engine, START, NAMES

MODEL='gemini-3.8-flash'
ROOT=Path('backups/gemini/semantic')
NEW=(('Test5',4,{'price':.89,'sales':1.14}),
     ('Test6',6,{'inventory':.82,'listings':1.12}),
     ('Test7',5,{'days':.8,'asking':1.09}),
     ('Test8',6,{'pending':1.16,'sales':.88,'inventory':1.13}),
     ('Test0',4,{}))
SEED=48173

def data(i):
    if type(i)!=int or not 1<=i<=10:raise ValueError('Unknown case')
    if i<=5:return prepare(i)
    city,n,changes=NEW[i-6]
    row=synthetic_engine(SEED).data[city+', FL'][START]
    edits={k:round(float(row[NAMES[k].index])*v,NAMES[k].decimals) for k,v in changes.items()}
    d=_snapshot(city,n,edits,seed=SEED)
    keys=set(edits) or {'price','sales'}
    d['history']={k:v for k,v in d['history'].items() if keys.intersection(k.split(':')[1:])
        or k in {'h:sales:pending','h:listings:inventory','h:inventory:days','h:price:sqft'}}
    return d

def sign(x):
    return '+' if x>0 else '-' if x<0 else '='

def code(row):
    s=row['levels']
    steps=[sign(b-a) for a,b in zip(s,s[1:])]
    return ''.join([sign(s[-1]-s[0]),'F' if '+' in steps and '-' in steps else 'U',
                    sign(row['gap'][-1]) if 'gap' in row else 'X'])

PROMPT="""Analista inmobiliario. Lee las catorce series sintéticas completas. Selecciona por
interés práctico un par de history con cambios relevantes. Elige support del par con cambio
material. Un solo hallazgo original si hay evidencia, ninguno si no. No añadas otras variables.
Pregunta breve abierta sobre lo observado que pueda contestarse aquí. No anticipes un desenlace,
recuperación o cierre de brecha. No sugieras decisiones futuras ni causalidad.
Interpretation: hechos observables de ambos indicadores, intervención si existe, inicio, interior,
cierre. levels son niveles. Separa cambio neto temporal, vaivenes y gap final respecto de la
base del mismo mes. Indica para AMBOS si quedan arriba, abajo o iguales a la base cuando hay
ediciones. No digas que un nivel cae cada mes si rebota. Una brecha menor no supone menor volumen.
Sin ediciones solo describe la trayectoria base, sin compararla consigo misma.
Counterpoint: una implicación inmobiliaria original útil para comprador o vendedor, explícitamente
condicional con podría o cabría, vinculada a ambos y con un motivo concreto para dudar.
Limitation: dirección y fuerza prudente de la asociación histórica sintética (history, cambios
mensuales, no causal). Distingue persistencia mecánica si hay ajustes. Nunca afirmes causalidad.
Usa español cotidiano, conciso, sin números, dígitos ni símbolos en la prosa. Evita jerga.
pair es la clave histórica literal. Copia en first y second los códigos de los dos indicadores
en orden de pair. Código: signo del cambio neto, F si sube Y baja o U si no, signo de brecha
final o X sin edición. En hist pon signo de history (+, -, =)."""

DASH_PROMPT="""Analiza solo la foto del mes seleccionado. Base y escenario son del MISMO mes.
Nunca menciones otros meses, evolución, tendencias, cierre del periodo, futuro ni predicciones.
Lee los catorce indicadores sintéticos. Elige el par más útil de pares y responde con uno
o hasta tres hallazgos distintos si tienen respaldo. Sin hallazgos devuelve findings vacío.
Cada fila contiene [nombre,base,escenario,signo frente a base]. Copia en first y second
los signos de las filas según el orden de pair. hist es el signo de la asociación histórica
del par, solo contexto descriptivo. No la confundas con las diferencias de este mes.
question: pregunta corta con ¿ y ? sobre el par. interpretation: solo hechos de ambas
variables frente a la base de este mes, por encima, por debajo o iguales. Si no hay ajustes
describe cómo se relacionan sus niveles sin inventar cambios ni calificar de alto o bajo.
market: qué podría significar. counterpoint: implicación para compradores. seller: implicación
para vendedores. En cada una de estas tres frases usa literalmente podría o podrían.
limitation: límite concreto de la lectura, sin causalidad. No cites variables ajenas al par.
Español sencillo con tildes. Una frase breve por campo, sin cifras, porcentajes ni consejos."""


def month_body(d):
    if len(d['months'])!=1:raise ValueError('Monthly scope only')
    req=request(d)
    schema=req['response_format']['json_schema']['schema']
    sel=schema['$defs']['Selection']
    rows={k:[v['name'],v['base'][0],v['scenario'][0] if d['edits'] else v['base'][0],
             sign(v['gap'][0]) if d['edits'] else '='] for k,v in d['series'].items()}
    pairs=packet(d)['history']
    changed={k for k,row in rows.items() if row[-1]!='=' and k!='supply'}
    candidates=[k for k in pairs if not changed or changed.intersection(k.split(':')[1:])]
    candidates.sort(key=lambda k:-len(set(d['edits']).intersection(k.split(':')[1:])))
    candidates=candidates[:12]
    sel['properties']['pair']['enum']=candidates
    sel['properties']['support']['enum']=sorted((changed or set(rows))-{'supply'})
    schema['properties']['findings']['maxItems']=3
    for name in ('market','seller','first','second','hist'):
        sel['properties'][name]={'type':'string'}
        if name in ('first','second','hist'):sel['properties'][name]['enum']=['+','-','=']
        sel['required'].append(name)
    source=dict(mes=d['months'][0],ajustes=sorted(d['edits']),filas=rows,
                pares={k:pairs[k] for k in candidates})
    return canonical(dict(systemInstruction={'parts':[{'text':DASH_PROMPT.replace('sintéticos','inmobiliarios') if d['source']=='verified-v3' else DASH_PROMPT}]},
        contents=[{'role':'user','parts':[{'text':canonical(source)}]}],
        generationConfig=dict(responseMimeType='application/json',responseJsonSchema=schema,
        maxOutputTokens=1300,thinkingConfig={'thinkingLevel':'LOW'}))).encode()


def body(d, dashboard=False):
    if dashboard:return month_body(d)
    req=request(d)
    sch=req['response_format']['json_schema']['schema']
    sel=sch['$defs']['Selection']
    p=packet(d)
    for row in p['series'].values():
        row['code']=code(row)
        if row.get('gap')==row.get('vs_unedited'):row.pop('vs_unedited',None)
    for field in ('first','second','hist'):
        sel['properties'][field]=dict(type='string',enum=['+','-','='] if field=='hist'
            else sorted(set(v['code'] for v in p['series'].values())))
        sel['required'].append(field)
    return canonical(dict(systemInstruction={'parts':[{'text':PROMPT}]},
        contents=[{'role':'user','parts':[{'text':canonical(p)}]}],
        generationConfig=dict(responseMimeType='application/json',responseJsonSchema=sch,
        maxOutputTokens=1800,thinkingConfig={'thinkingLevel':'LOW'}))).encode()

def language_flags(f,d):
    """Triage for human review, never sufficient to approve prose."""
    q=f['question'].lower()
    flags=[]
    if re.search(r'antes de que|cu[aá]ndo|hasta que|una vez que|seguir[aá]|recuperaci[oó]n futura|inevitable|garantiza|provocar[aá]|afectar[aá]|cerrar[aá]|qu[eé] factores|qu[eé] caus|qu[eé] explica|c[oó]mo afecta|incide|por qu[eé]',q):
        flags.append('Check question against observable evidence')
    if not re.search(r'\b(podr[ií]a[n]?|cabr[ií]a)\b',f['counterpoint'].lower()):
        flags.append('Unqualified implication')
    prose=' '.join(f[k] for k in ('interpretation','counterpoint','limitation')).lower()
    if re.search(r'(?<!no )(?<!ni )garantiza|demuestra que|otorga|asegura|obliga a|se traducirá|da por hecho',prose):
        flags.append('Unproven certainty')
    if not q.startswith('¿') or re.search(r'\b(podria|cabria|relacion|intervencion|historica|Como)\b',prose):
        flags.append('Spanish punctuation or accent review')
    if abs(d['history'][f['pair']])<.2 and re.search('moderad|fuerte|intensa',f['limitation'].lower()):
        flags.append('Check strength wording')
    if re.search('mercado local|en la zona|disposici[oó]n de compra',prose+' '+q):
        flags.append('Check external context')
    # Flag explicit third-series mentions without inferring them from generic market terms.
    pair=f['pair'].split(':')[1:]
    for k,pattern in {
        'pending':r'\b(?:actividad|ventas|operaciones|contratos) pendientes?\b',
        'sales':r'\b(?:(?:compras|ventas|operaciones) cerradas|viviendas vendidas)\b',
        'inventory':r'\binventario\b',
        'listings':r'\bnuevos (?:listados|anuncios)\b',
        'days':r'\bd[ií]as en (?:el )?mercado\b'
    }.items():
        wording=prose+' '+q
        if k=='listings' and 'asking' in pair:
            # The price of new listings is not their count.
            wording=re.sub(r'\bprecios? de (?:los )?nuevos (?:listados|anuncios)\b','precio de salida',wording)
        if k not in pair and re.search(pattern,wording):
            flags.append('Check uncited series: '+k)
    rows=packet(d)['series']
    if any(code(rows[k])[1]=='F' for k in f['pair'].split(':')[1:]) and re.search(
            'mes tras mes|mes a mes|sin interrupci|cada mes|sin pausa|sin oscilaciones|descenso continuo',prose):
        flags.append('Check monotonic claim against each series')
    return flags

def audit(raw,d,*,snapshot=False):
    obj=json.loads(raw)
    alerts=[]
    if len(obj['findings'])!=1:alerts.append('Review number of findings')
    for f in obj['findings']:
        pair=f['pair']
        a,b=pair.split(':')[1:]
        rows=packet(d)['series']
        if snapshot:
            def direction(k):
                return sign(d['series'][k]['gap'][0]) if d['edits'] else '='
            expected=[direction(a),direction(b),sign(d['history'][pair])]
            prose=' '.join(f[k] for k in ('question','interpretation','counterpoint','limitation')).lower()
            if re.search(r'\b(meses|futuro|futura|trayectoria|horizonte|evoluci[oó]n|tendencia|proyecci[oó]n|posterior|progresiv\w*|gradual\w*|pr[oó]xim\w*)\b|al cierre|a lo largo|fin del periodo|al final|mes a mes',prose):
                alerts.append('Outside selected month')
            for name in re.findall(r'\b(enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)\b',prose):
                if name!='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()[int(d['months'][0][-2:])-1]:
                    alerts.append('Wrong month')
        else:
            expected=[code(rows[a]),code(rows[b]),sign(d['history'][pair])]
        if [f.pop(k) for k in ('first','second','hist')]!=expected:
            alerts.append('Temporal, base or history mismatch')
        alerts.extend(language_flags(f,d))
    return bind(canonical(obj),d,snapshot=snapshot),alerts

def run(i):
    d=data(i)
    return _cached(i,d,False)


def cards(raw,d):
    items=json.loads(raw)['findings']
    if not isinstance(items,list) or not 1<=len(items)<=3:return []
    display=[]
    for item in items:
        try:
            f=item.copy()
            market=f.pop('market')
            seller=f.pop('seller')
            buyer=f['counterpoint']
            if not all(isinstance(t,str) and re.search(r'\b(?:podría[n]?|cabría)\b',t.lower())
                       for t in (market,buyer,seller)):continue
            if not f['question'].endswith('?'):continue
            f['counterpoint']=' '.join((market,buyer,seller))
            refs,flags=audit(canonical(dict(findings=[f])),d,snapshot=True)
            if not refs or flags:continue
            if any(c['pair']==f['pair'] or c['title']==f['question'] for c in display):continue
            r=d['history'][f['pair']]
            display.append(dict(pair=f['pair'],title=f['question'],observation=f['interpretation'],
                market=market,buyer=buyer,seller=seller,limit=f['limitation'],
                direction='pos' if r>0 else 'neg' if r<0 else 'zero'))
        except (TypeError,ValueError,KeyError,AttributeError,IndexError,RuntimeError):
            continue
    return display


def _cached(i,d,dashboard,*,lookup=False):
    payload=body(d,dashboard)
    digest=hashlib.sha256(MODEL.encode()+payload).hexdigest()
    ROOT.mkdir(parents=True,exist_ok=True)
    if dashboard:i='dashboard'
    path=ROOT/f'{i}-{digest[:12]}.json'
    if path.exists():
        saved=json.loads(path.read_bytes())
        if saved['sha256']!=digest or saved['case']!=i:raise ValueError('Cache mismatch')
        if dashboard:
            return [] if 'error' in saved else cards(saved['raw'],d)
        if 'error' not in saved:
            saved['references'],saved['alerts']=audit(saved['raw'],d)
        return saved
    if lookup:return None
    if os.environ.get('SWFL_GEMINI_VERIFIED_PLAN')!='free':raise RuntimeError('Free only')
    key=os.environ['GEMINI_API_KEY']
    log=ROOT/('dashboard.log' if dashboard else 'attempts.log')
    # December pilot: the provider resets at 08:00 UTC (midnight PST).
    now=datetime.now(timezone.utc).timestamp()
    prior=[float(line.split()[1]) for line in log.read_text().splitlines()] if log.exists() else []
    if (not dashboard and len(prior)>=15) or sum((s-28800)//86400==(now-28800)//86400 for s in prior)>=12:
        raise RuntimeError('Pilot budget')
    if dashboard and sum(now-s<61 for s in prior)>=5:raise RuntimeError('Rate limit')
    with log.open('a') as file: print(i,time.time(),file=file)
    c=HTTPSConnection('generativelanguage.googleapis.com',timeout=150 if dashboard else 210)
    t=time.monotonic()
    try:
        c.request('POST',f'/v1beta/models/{MODEL}:generateContent',payload,
            {'Content-Type':'application/json','x-goog-api-key':key})
        res=c.getresponse()
        out=json.loads(res.read(1000000))
        if res.status!=200:
            error=out.get('error',{})
            details=error.get('details',[])
            for marker in ('API key not valid','location is not supported','not found','permission','quota','blocked','invalid argument','expired','API_KEY_INVALID','API_KEY_SERVICE_BLOCKED','RESOURCE_EXHAUSTED','SERVICE_DISABLED','INVALID_ARGUMENT'):
                if marker.lower() in str(error).lower():
                    print('Provider category',marker,flush=True)
            for item in details:
                for v in item.get('violations',[]):
                    print('Quota',re.sub('[^A-Za-z0-9_-]','',v.get('quotaId',''))[:100])
                if re.fullmatch(r'[0-9.]+s',item.get('retryDelay','')):
                    print('Retry delay',item['retryDelay'])
            raise RuntimeError(f'HTTP {res.status}')
    finally:c.close()
    if out['modelVersion'].removeprefix('models/')!=MODEL:raise RuntimeError('Model mismatch')
    choice=out['candidates'][0]
    raw=''.join(p.get('text','') for p in choice.get('content',{}).get('parts',[]) if not p.get('thought'))
    if key in raw:raise RuntimeError('Secret')
    stats=out['usageMetadata']
    result=dict(case=i,raw=raw,seconds=round(time.monotonic()-t,3),sha256=digest,
        tokens=stats['totalTokenCount'],input=stats['promptTokenCount'],output=stats.get('candidatesTokenCount',0))
    try:
        if choice['finishReason']!='STOP':raise ValueError('Incomplete')
        if dashboard:result['cards']=cards(raw,d)
        else:result['references'],result['alerts']=audit(raw,d)
    except Exception as exc:result['error']=str(exc)[:120]
    tmp=path.with_suffix('.tmp')
    tmp.write_text(canonical(result),encoding='utf8')
    tmp.replace(path)
    return result.get('cards',[]) if dashboard else result

