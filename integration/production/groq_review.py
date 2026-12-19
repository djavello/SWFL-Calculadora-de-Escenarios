"""Synthetic-only Groq rerun. Store no headers, credentials or reasoning."""
import hashlib, json, os, time
from pathlib import Path
from http.client import HTTPSConnection
from pydantic import StrictStr
from .analysis import Analysis, Strict, validate, canonical
from .groq_pilot import MODEL, prepare

class Selection(Strict):
    pair: StrictStr
    support: StrictStr
    question: StrictStr
    interpretation: StrictStr
    counterpoint: StrictStr
    limitation: StrictStr

class Review(Strict):
    findings: list[Selection]

def packet(d):
    rows={}
    for k,v in d['series'].items():
        s=v['scenario'] if d['edits'] else v['base']
        delta=[round(x-s[0],v['precision']) for x in s]
        rows[k]=dict(name=v['name'],levels=s,time_delta=delta)
        if d['edits']:
            rows[k].update(base=v['base'],gap=v['gap'],vs_unedited=v['vs_unedited'])
            if any(v['rule_gap']):
                rows[k]['rule_gap']=v['rule_gap']
    history={k:r for k,r in d['history'].items() if 'supply' not in k.split(':')}
    return dict(months=d['months'],edits=d['edits'],series=rows,history=history,
                rules=d['rules'],persistence=d['persistence'])

SYSTEM="""Analiza como especialista inmobiliario en español natural. Datos sintéticos.
Explora los catorce indicadores y todos los meses. Elige el hallazgo más útil, sin guion.
Si no hay nada material devuelve findings vacío. Elige pair literal de history y support
como una clave del par que presente algún cambio material. El otro indicador es contraste.
Usa solo esos dos en tu conclusión y pregunta. Ambos deben aparecer en el análisis.
history es correlación descriptiva de treinta y tres cambios mensuales sintéticos,
sin auditoría ni causalidad. Explica su dirección y fuerza con prudencia.
levels son niveles simulados. time_delta es el cambio desde el inicio. gap es la
diferencia frente a la base del MISMO mes. Una brecha positiva puede ir disminuyendo.
vs_unedited es diferencia frente al motor sin edición. rule_gap proviene de reglas.
Con ediciones, support debe tener algún vs_unedited no nulo. Menciona qué se ajustó,
cómo evoluciona desde la partida pasando por el interior al cierre y qué sigue distinto
frente a la base. Sin ediciones solo existe base, usa time_delta y analiza sus oscilaciones.
Distingue ajustes simultáneos, persistencia mecánica y respaldo histórico. Meses de oferta
no mide días en venta. No confundas nuevos anuncios con su precio ni pendientes con cierres.
Formula una pregunta original. Explica la implicación concreta para compradores o vendedores,
una objeción apoyada en la trayectoria y una limitación. No inventes causas, predicciones
ni factores externos. Sin cifras, símbolos monetarios, porcentajes ni dígitos en la prosa.
Python adjuntará los datos exactos de ambos indicadores al inicio, mitad y cierre."""

def request(d):
    schema=Review.model_json_schema()
    fields=schema['$defs']['Selection']['properties']
    fields['pair']['enum']=list(packet(d)['history'])
    fields['support']['enum']=[k for k,v in packet(d)['series'].items()
        if k!='supply' and any(v.get('vs_unedited',v['time_delta']))]
    return dict(model=MODEL,stream=False,max_completion_tokens=1800,
        messages=[dict(role='system',content=SYSTEM+
            " Prioriza brechas materiales de los controles editados. Es imprescindible "
            "decir si al cierre siguen por encima o debajo de la base aunque se atenúen. "
            "Con base sola contrasta el inicio, un giro intermedio y el cierre. "
            "No llames media a la mediana. Verifica el signo del par elegido en history."),
            dict(role='user',content=canonical(packet(d)))],
        response_format=dict(type='json_schema',json_schema=dict(name='review',strict=True,
            schema=schema)))

def bind(raw,d,*,snapshot=False):
    findings=[]
    for f in Review.model_validate_json(raw).findings:
        if f.pair not in packet(d)['history']:
            raise ValueError('Unknown pair')
        pair=f.pair.split(':')[1:]
        if f.support not in pair:
            raise ValueError('Invalid support')
        refs=[]
        for k in pair:
            v=d['series'][k]
            for i in ((0,) if snapshot else (0,len(d['months'])//2,len(d['months'])-1)):
                diff=v['vs_unedited'][i] if d['edits'] else v['base'][i]-v['base'][0]
                refs.append(dict(indicator=k,month_index=i,omitted='',
                    comparison='vs_unedited' if d['edits'] else 'vs_origin',
                    direction='higher' if diff>0 else 'lower' if diff<0 else 'equal',
                    role='support' if f.support==k else 'contrast'))
        findings.append(dict(**f.model_dump(exclude={'support','pair'}),history_keys=[f.pair],evidence=refs))
    return validate(Analysis(findings=findings),d,snapshot=snapshot)

