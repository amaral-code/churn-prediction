"""Da chance ao dinheiro: as premissas do protocolo, as regras de contato e o ganho líquido."""
import numpy as np
import pandas as pd

CUSTO, SALVA, MARGEM = 400.0, 0.20, 0.70
# Meses de receita de um cliente salvo, até 10 anos (o horizonte do LTV do projeto 12). Era 12, premissa sem medida.
# Estimado só com o treino: os 20% de maior chance que ficaram nos 3 meses cancelam 3,5% ao mês depois, o que dá 28
# meses. Pela regra do gerador, o cliente salvo fica 43,7: a estimativa é conservadora (experimentos/meses_salvos.py).
MESES = 28


def sem_peso(p: np.ndarray, taxa: float) -> np.ndarray:
    """Desfaz o class_weight='balanced': o peso multiplica a razão de chances por (1 - taxa) / taxa."""
    r = (1 - taxa) / taxa
    return p / (p + (1 - p) * r)


def valor_salvo(mrr) -> np.ndarray:
    """O que se ganha se um cliente que ia sair é contatado (já com a chance de o contato funcionar)."""
    return SALVA * MARGEM * MESES * np.asarray(mrr, dtype=float)


def regra_limiar(d: pd.DataFrame, p: np.ndarray, limiar: float) -> np.ndarray:
    return p >= limiar


def regra_valor(d: pd.DataFrame, p: np.ndarray, _=None) -> np.ndarray:
    return p * valor_salvo(d["mrr"]) > CUSTO


def regra_projeto12(d: pd.DataFrame) -> np.ndarray:
    return ((d["chamados_180"] >= 3) | (d["atrasos_180"] >= 1)).to_numpy()


def ganho(d: pd.DataFrame, contata: np.ndarray) -> float:
    """Ganho líquido esperado da lista, sob as premissas, com quem de fato cancelou."""
    ganhos = d["cancelou"].to_numpy() * valor_salvo(d["mrr"])
    return float((np.asarray(contata) * (ganhos - CUSTO)).sum())


def melhor_limiar(d: pd.DataFrame, p: np.ndarray) -> float:
    cortes = np.unique(p)
    g = [ganho(d, p >= c) for c in cortes]
    return float(cortes[int(np.argmax(g))])


def resumo(d: pd.DataFrame, contata: np.ndarray) -> dict:
    c = np.asarray(contata)
    y = d["cancelou"].to_numpy()
    return {"contatos": int(c.sum()), "acertos": int((c & (y == 1)).sum()),
            "precisao": float(y[c].mean()) if c.any() else float("nan"),
            "cobertura": float(y[c].sum() / y.sum()), "ganho": ganho(d, c)}
