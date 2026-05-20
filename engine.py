from __future__ import annotations

from dataclasses import dataclass
from typing import List

import pandas as pd
import pulp


@dataclass(frozen=True)
class OptimizationResult:
    selected_facturas: List[str]
    total_recibido: float
    total_costo: float
    df_plan: pd.DataFrame


def calcular_descuentos_y_vr(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega columnas de descuento comercial simple y valor recibido (VR)."""
    df = df.copy()
    df["Descuento ($)"] = (
        df["Valor Nominal (Vn)"]
        * (df["Tasa Descuento Mensual (d)"] / 100)
        * df["Plazo en Meses (t)"]
    )
    df["Valor Recibido (VR)"] = df["Valor Nominal (Vn)"] - df["Descuento ($)"]
    return df


def optimizar_factoring(
    df: pd.DataFrame,
    presupuesto_minimo: float,
    solver_msg: bool = False,
) -> OptimizationResult:
    """Optimiza seleccionando un subconjunto de facturas para:

    - Minimizar el costo financiero (suma de descuentos)
    - Garantizar que el valor recibido total sea >= presupuesto_minimo
    """
    # Clonamos para asegurar consistencia absoluta de datos en el modelo lineal
    df_eval = df.copy()

    facturas_lista = df_eval["Factura"].tolist()
    x = pulp.LpVariable.dicts("Descontar", facturas_lista, cat="Binary")

    prob = pulp.LpProblem("Optimizar_Factoring", pulp.LpMinimize)

    # FUNCIÓN OBJETIVO: minimizar costo = suma de descuentos
    prob += pulp.lpSum(
        [
            df_eval.loc[df_eval["Factura"] == f, "Descuento ($)"].values[0] * x[f]
            for f in facturas_lista
        ]
    )

    # RESTRICCIÓN: liquidez recibida total >= presupuesto mínimo
    prob += (
        pulp.lpSum(
            [
                df_eval.loc[df_eval["Factura"] == f, "Valor Recibido (VR)"].values[0] * x[f]
                for f in facturas_lista
            ]
        )
        >= presupuesto_minimo
    )

    resultado = prob.solve(pulp.PULP_CBC_CMD(msg=solver_msg))

    if pulp.LpStatus[resultado] != "Optimal":
        raise ValueError(
            "No hay una combinación de facturas que logre cubrir el presupuesto mínimo requerido con los datos ingresados."
        )

    selected_facturas = [f for f in facturas_lista if x[f].varValue == 1.0]

    total_recibido = float(
        df_eval.loc[df_eval["Factura"].isin(selected_facturas), "Valor Recibido (VR)"].sum()
    )
    total_costo = float(
        df_eval.loc[df_eval["Factura"].isin(selected_facturas), "Descuento ($)"].sum()
    )

    df_plan = df_eval[["Factura", "Valor Nominal (Vn)", "Valor Recibido (VR)"]].copy()
    df_plan["¿Descontar?"] = ["SÍ" if f in selected_facturas else "NO" for f in df_plan["Factura"].tolist()]

    return OptimizationResult(
        selected_facturas=selected_facturas,
        total_recibido=total_recibido,
        total_costo=total_costo,
        df_plan=df_plan,
    )


def escenario_empirico_liquida_todas(df: pd.DataFrame) -> tuple[float, float]:
    """Escenario empírico/intuitivo: liquida TODAS las facturas.

    Regresa exactamente el orden esperado por app.py:
    - total_costo_empirico: suma de descuentos
    - total_recibido_empirico: suma del valor recibido
    """
    total_costo_empirico = float(df["Descuento ($)"].sum())
    total_recibido_empirico = float(df["Valor Recibido (VR)"].sum())
    return total_costo_empirico, total_recibido_empirico