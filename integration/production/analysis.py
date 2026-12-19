"""One explicit analysis action per synthetic scenario. No outbound calls on import."""
import hashlib
import http.client
import json
import os
import re
import threading
import time
from collections import OrderedDict
from typing import Literal

from pydantic import BaseModel, ConfigDict

from .evidence import snapshot, NAMES

RATES = {"gpt-6.3-astra": (8, 40), "gpt-6.2-sol": (2, 10), "gpt-6.1-terra": (1, 5)}
DEFAULT = "gpt-6.3-astra"
MAX_OUTPUT = 3000
VERSION = "synthetic-insights-1"
PROMPT = """Actúa como analista inmobiliario crítico. Los datos son sintéticos. Escribe en español
natural, sin dar consejos financieros ni afirmar causalidad. Explora conjuntamente las catorce
series y TODOS los meses. Descubre las preguntas más útiles, sin guion de conclusiones.
Devuelve entre cero y tres hallazgos distintos. Si nada es material, devuelve findings vacío.
Prioriza divergencias persistentes, giros e indicios que contradigan la lectura más obvia.
Contrasta actividad, comercialización, precios de salida y cierre, negociación, oferta y plazos.
Una diferencia diminuta o una asociación por sí sola no son hallazgos. Explica qué cambiaría
para quien vende o compra y qué evidencia limita esa lectura. No inventes causas externas.
Sin ajustes solo puedes analizar la trayectoria base, nunca atribuirle un efecto de intervención.
Los índices de mes empiezan en cero (partida). base y scenario son niveles mensuales.
gap compara escenario menos base del mismo mes. rule_gap compara salida sin ajustes con base
y aísla diferencias mecánicas del motor. vs_unedited compara escenario con salida sin ajustes.
Nunca atribuyas rule_gap al usuario. Para hablar de sus cambios usa vs_unedited o without.
Sin ajustes solo cita vs_origin y usa exclusivamente la serie base. end_change es el cambio del escenario desde
la partida. without_gap compara escenario completo menos el mismo escenario sin un único ajuste.
No sumes estas contribuciones. peak_index marca la mayor brecha absoluta. Los porcentajes
se comparan en puntos porcentuales. exact_equal distingue coincidencia de redondeo.
Los ajustes son impuestos al inicio. La persistencia se aplica a desvíos transformados.
La oferta en meses deriva del inventario y ventas móviles de tres meses, no cuenta como
confirmación independiente. Nuevos listados y ventas no describen las mismas viviendas.
history contiene correlaciones directas descriptivas de cambios sintéticos. No son tendencias
en el tiempo ni pruebas causales o de significancia. Cita las claves exactas de history.
En question, interpretation, counterpoint y limitation usa solo texto sin cifras, símbolos de
moneda, porcentajes ni cantidades escritas. Python adjuntará los valores y fechas con tus
referencias. No rellenes cupos. Para cada hallazgo señala evidencia de apoyo y de contraste
de al menos dos indicadores independientes, incluyendo partida, interior y cierre. Cada
referencia usa indicator (clave de series), month_index y comparison: gap, vs_unedited, vs_origin (serie
menos su inicio), o without (solo si se retiró el control indicado en omitted). omitted debe
ser cadena vacía salvo en without. direction es higher, lower o equal según la diferencia
visible de esa referencia. No uses evidencia neutra como único respaldo. En history_keys
elige al menos un par que conecte indicadores citados. Toda interpretación es provisional."""


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Reference(Strict):
    indicator: str
    month_index: int
    comparison: Literal["gap", "vs_unedited", "vs_origin", "without"]
    omitted: str
    direction: Literal["higher", "lower", "equal"]
    role: Literal["support", "contrast"]


class Finding(Strict):
    question: str
    interpretation: str
    counterpoint: str
    limitation: str
    evidence: list[Reference]
    history_keys: list[str]


class Analysis(Strict):
    findings: list[Finding]


def canonical(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))


class Blocked(RuntimeError):
    pass


class Rejected(ValueError):
    pass


def request_body(data, model):
    if model not in RATES or data["source"] != "fixture-17/synthetic-only":
        raise Blocked("Unsupported model or dataset")
    return dict(model=model, store=False, reasoning={"effort": "medium"},
                instructions=PROMPT, input=canonical(data), max_output_tokens=MAX_OUTPUT,
                text={"format": {"type": "json_schema", "name": "housing_insights",
                                 "strict": True, "schema": Analysis.model_json_schema()}})


def parse(result):
    if result.get("status") != "completed" or result.get("error"):
        raise Rejected("Incomplete response")
    content = [block for msg in result["output"] if msg["type"] == "message"
               for block in msg["content"]]
    if len(content) != 1 or content[0]["type"] != "output_text":
        raise Rejected("Refusal or missing content")
    return Analysis.model_validate_json(content[0]["text"])


def fact(ref, data):
    k, i = ref.indicator, ref.month_index
    if k not in NAMES or not 0 <= i < len(data["months"]):
        raise Rejected("Unknown indicator or month")
    v = data["series"][k]
    if not data["edits"] and ref.comparison != "vs_origin":
        raise Rejected("No intervention in this case")
    series = v["scenario"] if data["edits"] else v["base"]
    s = series[i]
    if ref.comparison == "without":
        if ref.omitted not in v["without_gap"]:
            raise Rejected("Unknown intervention")
        gap = v["without_gap"][ref.omitted][i]
        base = round(s - gap, v["precision"])
    else:
        if ref.omitted or (ref.comparison == "gap" and v["rule_gap"][i]):
            raise Rejected("Invalid comparator")
        base = v["base"][i] if ref.comparison == "gap" else series[0]
        if ref.comparison == "vs_unedited":
            base = round(s - v["vs_unedited"][i], v["precision"])
        gap = round(s - base, v["precision"])
    if ref.direction != ("higher" if gap > 0 else "lower" if gap < 0 else "equal"):
        raise Rejected("Direction disagrees with Python")
    return dict(**ref.model_dump(), name=v["name"], month=data["months"][i],
                comparison_value=base, value=s, series="scenario" if data["edits"] else "base", difference=gap, unit=v["unit"],
                difference_unit="pp" if v["unit"] == "%" else v["unit"])


def validate(response, data, *, snapshot=False):
    if snapshot and len(data["months"]) != 1:
        raise Rejected("Expected exactly one month")
    if len(response.findings) > 3:
        raise Rejected("Too many findings")
    seen, accepted = set(), []
    for f in response.findings:
        for text in (f.question, f.interpretation, f.counterpoint, f.limitation):
            if not text.strip() or len(text) > 950 or re.search(r"[\d%$€<>]", text):
                raise Rejected("Unverified text or number")
        if f.question.casefold() in seen or not (2 if snapshot else 3) <= len(f.evidence) <= 12:
            raise Rejected("Duplicate or unsupported conclusion")
        seen.add(f.question.casefold())
        evidence = [fact(ref, data) for ref in f.evidence]
        indicators = {r.indicator for r in f.evidence}
        months = {r.month_index for r in f.evidence}
        last = len(data["months"]) - 1
        if (len(indicators - {"supply"}) < 2 or not {0, last} <= months or len(months) < (1 if snapshot else 3)
                or {r.role for r in f.evidence} != {"support", "contrast"}
                or ((not snapshot or data["edits"]) and not any(r.direction != "equal" and r.role == "support" for r in f.evidence))):
            raise Rejected("Insufficient cross-indicator or temporal evidence")
        if not f.history_keys or any(k not in data["history"] or
                not set(k.split(":")[1:]) <= indicators for k in f.history_keys):
            raise Rejected("Unsupported historical comparison")
        accepted.append(dict(**f.model_dump(exclude={"evidence","history_keys"}),
                             evidence=evidence, history={k:data["history"][k] for k in f.history_keys},
                             confidence="exploratory", requires_review=True))
    return accepted


