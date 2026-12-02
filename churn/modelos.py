"""Candidatos, validação foto a foto e a regra de escolha. Nada aqui lê o teste."""
import math

import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline
from imblearn.under_sampling import RandomUnderSampler
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .dados import CATEGORICAS, ENTRADAS, NUMERICAS

SEMENTE = 15
BASELINE = "logística simples"


def _colunas():
    # sem nota ou avaliação: mediana mais uma coluna que diz que faltou
    num = make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler())
    return ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAS),
                              ("num", num, NUMERICAS)])


def _log(**k):
    return LogisticRegression(C=0.1, max_iter=2000, **k)


def _floresta():
    return RandomForestClassifier(n_estimators=400, min_samples_leaf=10, class_weight="balanced",
                                  random_state=SEMENTE, n_jobs=1)


CANDIDATOS = {
    BASELINE: lambda: Pipeline([("c", _colunas()), ("m", _log())]),
    "logística com pesos": lambda: Pipeline([("c", _colunas()), ("m", _log(class_weight="balanced"))]),
    "logística com SMOTE": lambda: Pipeline([("c", _colunas()), ("s", SMOTE(random_state=SEMENTE)), ("m", _log())]),
    "logística com subamostragem": lambda: Pipeline(
        [("c", _colunas()), ("s", RandomUnderSampler(random_state=SEMENTE)), ("m", _log())]),
    "floresta balanceada": lambda: Pipeline([("c", _colunas()), ("m", _floresta())]),
}


def ajustar(nome: str, d: pd.DataFrame):
    return CANDIDATOS[nome]().fit(d[ENTRADAS], d["cancelou"])


def prob(m, d: pd.DataFrame) -> np.ndarray:
    return m.predict_proba(d[ENTRADAS])[:, 1]


def fora_da_amostra(nome: str, d: pd.DataFrame, dobras: int = 5) -> pd.Series:
    """Cada uma das últimas fotos prevista por um modelo que só viu as anteriores."""
    partes = []
    for f in sorted(d["foto"].unique())[-dobras:]:
        va = d[d["foto"] == f]
        partes.append(pd.Series(prob(ajustar(nome, d[d["foto"] < f]), va), index=va.index))
    return pd.concat(partes)


def validar(d: pd.DataFrame) -> dict:
    previsoes = {n: fora_da_amostra(n, d) for n in CANDIDATOS}
    ap = {n: np.array([average_precision_score(g["cancelou"], p[g.index]) for _, g in d.loc[p.index].groupby("foto")])
          for n, p in previsoes.items()}
    escolhido, ganho = BASELINE, 0.0
    for n, v in ap.items():
        dif = v - ap[BASELINE]
        if n != BASELINE and dif.mean() > dif.std(ddof=1) / math.sqrt(len(dif)) and dif.mean() > ganho:
            escolhido, ganho = n, dif.mean()
    return {"ap": ap, "previsoes": previsoes, "escolhido": escolhido}
