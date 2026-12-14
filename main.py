from typing import Annotated

import cvxpy as cp
import pandas as pd
from fastapi import FastAPI, Form, HTTPException, UploadFile


app = FastAPI()

CONFIANZA = 0.95
TOLERANCIA_RIESGO = 0.0001


def optimizar(retornos: pd.DataFrame, nivel_riesgo: float, peso_maximo: float) -> dict[str, float]:
    n = retornos.shape[1]
    if peso_maximo < 1 / n:
        raise HTTPException(422, f"Con {n} activos no se llega al 100%, sube max_weight por encima de {1 / n}")

    r = retornos.to_numpy()
    riesgo_equiponderdo = cp.cvar(-r.mean(axis=1), CONFIANZA).value

    # Rockafellar-Uryasev
    w = cp.Variable(n)
    riesgo = cp.cvar(-r / riesgo_equiponderdo @ w, CONFIANZA)
    limites = [cp.sum(w) == 1, w >= 0, w <= peso_maximo]
    problema = cp.Problem(cp.Maximize(r.mean(axis=0) @ w), [*limites, riesgo <= nivel_riesgo + TOLERANCIA_RIESGO])
    problema.solve(solver=cp.HIGHS)

    if w.value is None:
        minimo = cp.Problem(cp.Minimize(riesgo), limites).solve(solver=cp.HIGHS)
        raise HTTPException(422, f"No hay cartera con un riesgo tan bajo, prueba con risk_level desde {minimo}")
    pesos = abs(w.value).round(8)
    return pd.Series(pesos, index=retornos.columns).to_dict()


@app.post("/optimize-portfolio")
def optimizar_portafolio(
    file: UploadFile,
    risk_level: Annotated[float, Form(gt=0)],
    max_weight: Annotated[float, Form(gt=0, le=1)],
) -> dict[str, dict[str, float]]:
    retornos = pd.read_csv(file.file, index_col=0).dropna()
    return {"optimal_portfolio": optimizar(retornos, risk_level, max_weight)}
