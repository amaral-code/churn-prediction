"""Quanto tempo fica um cliente que ia cancelar e foi salvo?

A conta do contato supõe 12 meses de receita por cliente salvo (MESES em churn/decisao.py). Este experimento mede:

1. **Verdade do gerador:** simula a regra do gerador (projeto 01: saúde escondida que anda ao acaso, risco mensal
   0,014 × e^(-4,5 × (saúde − 0,65))). Em cada cancelamento, o cliente é "salvo" e segue com a mesma saúde; conta os
   meses que ele fica, até 10 anos (o horizonte do LTV do projeto 12).
2. **Estimativas com os dados**, só com o período do treino (acompanhamento cortado em 30/11/2025):
   - os 20% de maior chance em cada foto, desde a foto: churn mensal do grupo, convertido em meses até 10 anos;
   - os mesmos 20%, só os que ficaram nos 3 meses, desde o fim da janela.
3. **Ganho no teste** com 12 meses e com a estimativa.

    python experimentos/meses_salvos.py      # grava resultados/meses_salvos.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from novatech.customers import BASE_MONTHLY_CHURN

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
from churn import avaliacao as A  # noqa: E402
from churn import dados as D  # noqa: E402
from churn import decisao as C  # noqa: E402

HORIZONTE = 120
FIM_DO_TREINO = D.TREINO[-1] + pd.offsets.MonthEnd(3)


def _risco(saude, idade):
    return np.minimum(BASE_MONTHLY_CHURN * np.exp(-4.5 * (saude - 0.65)) * np.where(idade < 6, 1.4, 1.0), 0.5)


def verdade(n: int = 200_000, meses: int = 200, semente: int = 0) -> float:
    rng = np.random.default_rng(semente)
    s, idade, vivo = rng.beta(4, 2.2, n), np.zeros(n, int), np.ones(n, bool)
    sa, ia = [], []
    for _ in range(meses):
        sai = vivo & (rng.random(n) < _risco(s, idade))
        sa.append(s[sai]), ia.append(idade[sai] + 1)
        vivo &= ~sai
        s, idade = np.clip(s + rng.normal(0, 0.035, n), 0.02, 0.98), idade + 1
    s, idade = np.concatenate(sa), np.concatenate(ia)
    vivo, fica = np.ones(len(s), bool), np.zeros(len(s))
    for _ in range(HORIZONTE):
        fica += vivo
        vivo &= ~(rng.random(len(s)) < _risco(s, idade))
        s, idade = np.clip(s + rng.normal(0, 0.035, len(s)), 0.02, 0.98), idade + 1
    return float(fica.mean())


def meses_ate_o_horizonte(churn_mensal: float) -> float:
    return (1 - (1 - churn_mensal) ** HORIZONTE) / churn_mensal


def estimativa(so_quem_ficou: bool) -> float:
    tr = A.treino()
    # o grupo não pode depender de MESES (a regra de contato depende): os 20% de maior chance em cada foto
    p = pd.Series(A.chance(A.ESCOLHA["escolhido"], tr), index=tr.index)
    contata = (p >= p.groupby(tr["foto"]).transform(lambda x: x.quantile(0.8))).to_numpy()
    fim = D._base()["subscriptions"].groupby("account_id")["end_date"].max()
    g = tr[contata & (tr["cancelou"] == 0)] if so_quem_ficou else tr[contata]
    ini = g["foto"] + pd.offsets.MonthEnd(3) if so_quem_ficou else g["foto"]
    termina = g["account_id"].map(fim)
    sai = termina.notna() & (termina <= FIM_DO_TREINO)
    exposto = (termina.where(sai, FIM_DO_TREINO) - ini).dt.days.clip(lower=0) / 30.44
    return meses_ate_o_horizonte(sai.sum() / exposto.sum())


def ganho_no_teste(meses: float) -> pd.Series:
    original = C.MESES
    C.MESES = meses
    try:
        te = A.teste()
        r = A.por_regra(te, A.chance(A.ESCOLHA["escolhido"], te))
    finally:
        C.MESES = original
    return r.loc["valor esperado", ["contatos", "acertos", "ganho", "baixo", "alto"]]


if __name__ == "__main__":
    v = verdade()
    linhas = [{"conta": "premissa do protocolo", "meses": 12.0},
              {"conta": "verdade do gerador", "meses": round(v, 1)},
              {"conta": "20% de maior chance, desde a foto", "meses": round(estimativa(False), 1)},
              {"conta": "20% de maior chance que ficaram", "meses": round(estimativa(True), 1)}]
    for li in linhas:
        li["erro_contra_a_verdade"] = round(li["meses"] / v - 1, 3)
        li.update({k: round(float(x)) for k, x in ganho_no_teste(li["meses"]).items()})
    r = pd.DataFrame(linhas)
    print(r.to_string(index=False))
    (RAIZ / "resultados").mkdir(exist_ok=True)
    r.to_csv(RAIZ / "resultados" / "meses_salvos.csv", index=False, lineterminator="\n")
