"""Fotos trimestrais dos clientes ativos: só o que se sabia no dia da foto, e o rótulo dos 3 meses seguintes."""
from functools import lru_cache

import pandas as pd
from novatech.config import Config
from novatech.generate import generate

FOTOS = list(pd.date_range("2023-05-31", "2026-11-30", freq="3ME"))
TREINO, TESTE = FOTOS[:10], FOTOS[10:14]
CATEGORICAS = ["industry", "company_size"]
NUMERICAS = ["meses_de_casa", "mrr", "produtos", "chamados_90", "chamados_180", "graves_180", "nota_180",
             "atrasos_180", "ultima_avaliacao", "meses_desde_compra"]
ENTRADAS = CATEGORICAS + NUMERICAS


@lru_cache(maxsize=1)
def _base() -> dict:
    d = generate(Config())
    return {n: d[n] for n in ("subscriptions", "invoices", "tickets", "reviews", "accounts")}


def foto(dia: pd.Timestamp, base: dict | None = None) -> pd.DataFrame:
    """Um cliente ativo por linha. Nada com data depois de `dia` entra nas colunas."""
    b = base or _base()
    s = b["subscriptions"]
    s = s[s["start_date"] <= dia]
    fim = s.groupby("account_id")["end_date"].max()
    ativos = s.groupby("account_id").agg(inicio=("start_date", "min"), ultima=("start_date", "max"),
                                         mrr=("mrr", "sum"), produtos=("product_id", "nunique"))
    ativos = ativos[~(fim <= dia)].copy()
    noite = dia + pd.Timedelta(days=1)

    def desde(dias):
        return dia - pd.Timedelta(days=dias)

    def conta(x):
        return x.groupby("account_id").size().reindex(ativos.index).fillna(0).astype(int)

    t = b["tickets"]
    t = t[t["opened_at"] < noite]
    t180 = t[t["opened_at"] >= desde(180)]
    out = pd.DataFrame(index=ativos.index)
    out["meses_de_casa"] = (dia - ativos["inicio"]).dt.days / 30.44
    out["mrr"], out["produtos"] = ativos["mrr"], ativos["produtos"]
    out["chamados_90"] = conta(t[t["opened_at"] >= desde(90)])
    out["chamados_180"] = conta(t180)
    out["graves_180"] = conta(t180[t180["priority"].isin(["alta", "urgente"])])
    # a nota só existe depois que o chamado fecha
    out["nota_180"] = t180[t180["closed_at"] < noite].groupby("account_id")["csat"].mean().astype(float)
    f = b["invoices"]
    f = f[(f["invoice_date"] <= dia) & (f["invoice_date"] >= desde(180))]
    out["atrasos_180"] = conta(f[f["status"] == "paga_com_atraso"])
    r = b["reviews"]
    r = r[r["review_date"] <= dia].sort_values(["review_date", "review_id"])
    out["ultima_avaliacao"] = r.groupby("account_id")["rating"].last().astype(float)
    out["meses_desde_compra"] = (dia - ativos["ultima"]).dt.days / 30.44
    contas = _contas(b)
    out["industry"], out["company_size"] = contas["industry"], contas["company_size"]
    termina = fim.reindex(out.index)
    out["cancelou"] = ((termina > dia) & (termina <= dia + pd.offsets.MonthEnd(3))).astype(int)
    out.insert(0, "foto", dia)
    return out.reset_index()


def _contas(b: dict) -> pd.DataFrame:
    return b["accounts"].set_index("account_id")[CATEGORICAS]


def painel(fotos) -> pd.DataFrame:
    return pd.concat([foto(d) for d in fotos], ignore_index=True)
