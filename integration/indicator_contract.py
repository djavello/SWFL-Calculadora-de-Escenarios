"""Offline presentation contract for Sites v13. No numerical model or web calls."""
from datetime import date
from math import isfinite
from typing import NamedTuple


class Field(NamedTuple):
    key: str
    index: int  # zero-based Stage 8 DISPLAY position
    original: str
    label: str
    unit: str
    decimals: int  # display only


# Keep the original two-column order, including above-list before below-list.
FIELDS = (
    Field("price", 0, "Precio de venta", "Precio mediano de venta", "USD", 0),
    Field("sales", 1, "Viviendas vendidas", "Viviendas vendidas", "homes", 0),
    Field("listings", 2, "Nuevos listados", "Nuevos listados", "homes", 0),
    Field("inventory", 3, "Inventario", "Inventario", "homes", 0),
    Field("pending", 4, "Ventas pendientes", "Ventas pendientes", "homes", 0),
    Field("days", 5, "Días en mercado", "Mediana de días en el mercado", "days", 1),
    Field("asking", 8, "Precio nuevos listados", "Mediana del precio de nuevos listados", "USD", 0),
    Field("supply", 6, "Meses de oferta", "Meses de oferta", "months", 2),
    Field("sqft", 7, "Precio por pie²", "Precio mediano por pie²", "USD/ft²", 2),
    Field("ratio", 9, "Venta / precio listado", "Venta / listado promedio", "%", 2),
    Field("above", 12, "Ventas sobre precio", "Vendidas sobre listado", "%", 2),
    Field("below", 10, "Ventas bajo precio", "Vendidas bajo listado", "%", 2),
    Field("inventoryOver60", 11, "Días hasta pendiente", "Inventario de más de 60 días", "%", 2),
    Field("originalListRatio", 13, "Pendientes / vendidas", "Venta / listado original promedio", "%", 2),
)
CONTROL_INDEX = {f.key: f.index for f in FIELDS[:7]}
KPI_KEYS = ("price", "sales", "inventory", "supply")
FIRST_MONTH = "2026-11"
HORIZONS = (4, 5, 6)


def input_map(edits):
    """Map explicit absolute edits only. Empty edits mean baseline."""
    result = {}
    for key, value in edits.items():
        if key not in CONTROL_INDEX:
            raise ValueError("Unsupported scenario control")
        if type(value) not in (float, int) or not isfinite(value) or value <= 0:
            raise ValueError("A positive finite number is required")
        index = CONTROL_INDEX[key]
        if index in (1, 2, 3, 4) and int(value) != value:
            raise ValueError("Whole homes required")
        result[index] = ("value", value)
    return result


def aligned_rows(rows, display, horizon, start=FIRST_MONTH):
    """Keep original Python values and match each baseline to the same month."""
    if type(horizon) is not int or horizon not in HORIZONS or len(rows) != horizon:
        raise ValueError("Unsupported or incomplete scenario horizon")
    first = date.fromisoformat(start + "-01")
    result = []
    for i, row in enumerate(rows):
        years, offset = divmod(first.month - 1 + i, 12)
        month = date(first.year + years, offset + 1, 1).strftime("%Y-%m")
        if row["mes"] != month or row["ciudad"] != rows[0]["ciudad"]:
            raise ValueError("Unexpected month or city")
        entry = {"city": row["ciudad"], "month": month}
        for source, target in (("base", "baseline"), ("escenario", "scenario")):
            values = row[source]
            if set(values) != set(display) or not all(map(isfinite, values.values())):
                raise ValueError("Invalid output fields")
            entry[target] = {f.key: values[display[f.index]] for f in FIELDS}
        result.append(entry)
    return result
