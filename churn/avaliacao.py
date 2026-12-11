"""Abertura do teste, uma vez, com o modelo e a regra gravados em docs/escolha.json; e a lista de hoje."""
import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

from . import dados as D
from . import decisao as C
from . import modelos as M

RAIZ = Path(__file__).resolve().parents[1]
ESCOLHA = json.loads((RAIZ / "docs/escolha.json").read_text(encoding="utf-8"))
REAMOSTRAS = 2000
METRICAS = {"Precisão média": average_precision_score, "AUC": roc_auc_score, "Brier": brier_score_loss}


@lru_cache(maxsize=1)
def treino() -> pd.DataFrame:
    return D.painel(D.TREINO)


@lru_cache(maxsize=1)
def teste() -> pd.DataFrame:
    return D.painel(D.TESTE)


def chance(nome: str, d: pd.DataFrame) -> np.ndarray:
    tr = treino()
    p = M.prob(M.ajustar(nome, tr), d)
    return C.sem_peso(p, tr["cancelou"].mean()) if nome == "logística com pesos" else p


def regra_no_treino(previsoes: pd.Series) -> dict:
    """Limiar e ganho de cada regra nas previsões fora da amostra do treino: o que fica em docs/escolha.json."""
    tr = treino()
    d = tr.loc[previsoes.index]
    p = previsoes.to_numpy()
    if ESCOLHA["escolhido"] == "logística com pesos":
        p = C.sem_peso(p, tr["cancelou"].mean())
    limiar = C.melhor_limiar(d, p)
    ganhos = {"ninguém": 0.0, "todos": C.ganho(d, np.ones(len(d), bool)), "projeto 12": C.ganho(d, C.regra_projeto12(d)),
              "limiar único": C.ganho(d, p >= limiar), "valor esperado": C.ganho(d, C.regra_valor(d, p))}
    return {"limiar": round(limiar, 4), "ganho_treino": {k: round(v) for k, v in ganhos.items()},
            "regra": max(ganhos, key=ganhos.get)}


def regras(d: pd.DataFrame, p: np.ndarray) -> dict:
    return {"ninguém": np.zeros(len(d), bool), "todos": np.ones(len(d), bool), "projeto 12": C.regra_projeto12(d),
            "limiar único": C.regra_limiar(d, p, ESCOLHA["limiar"]), "valor esperado": C.regra_valor(d, p)}


def _amostras(d: pd.DataFrame):
    """Sorteia clientes inteiros: as fotos do mesmo cliente andam juntas."""
    rng = np.random.default_rng(M.SEMENTE)
    grupos = [g.to_numpy() for g in d.groupby("account_id").groups.values()]
    for _ in range(REAMOSTRAS):
        yield np.concatenate([grupos[i] for i in rng.integers(0, len(grupos), len(grupos))])


def metricas(d: pd.DataFrame, p: np.ndarray) -> pd.DataFrame:
    y = d["cancelou"].to_numpy()
    idx = list(_amostras(d))
    linhas = []
    for n, f in METRICAS.items():
        v = [f(y[i], p[i]) for i in idx]
        linhas.append({"métrica": n, "valor": f(y, p), "baixo": np.quantile(v, 0.025), "alto": np.quantile(v, 0.975)})
    return pd.DataFrame(linhas).set_index("métrica")


def por_regra(d: pd.DataFrame, p: np.ndarray) -> pd.DataFrame:
    g = d["cancelou"].to_numpy() * C.valor_salvo(d["mrr"]) - C.CUSTO
    idx = list(_amostras(d))
    linhas = []
    for n, c in regras(d, p).items():
        v = [(c[i] * g[i]).sum() for i in idx]
        linhas.append({"regra": n, **C.resumo(d, c), "baixo": np.quantile(v, 0.025), "alto": np.quantile(v, 0.975)})
    return pd.DataFrame(linhas).set_index("regra")


def lista() -> pd.DataFrame:
    """Clientes ativos em 30/11/2026, do maior para o menor valor esperado do contato."""
    d = D.foto(D.FOTOS[14])
    d["chance"] = chance(ESCOLHA["escolhido"], d)
    d["valor_esperado"] = d["chance"] * C.valor_salvo(d["mrr"]) - C.CUSTO
    d["contatar"] = np.where(C.regra_valor(d, d["chance"].to_numpy()), "sim", "não")
    d = d.sort_values(["valor_esperado", "account_id"], ascending=[False, True], ignore_index=True)
    return pd.DataFrame({"ID_NovaTech__c": d["account_id"], "Contatar": d["contatar"], "Chance_3m": d["chance"].round(4),
                         "MRR": d["mrr"].round(2), "Valor_esperado": d["valor_esperado"].round(2),
                         "Chamados_180": d["chamados_180"], "Atrasos_180": d["atrasos_180"],
                         "Meses_de_casa": d["meses_de_casa"].round(1)})
