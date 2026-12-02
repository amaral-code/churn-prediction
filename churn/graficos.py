"""Gráficos do README."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np

from . import avaliacao as A
from . import decisao as C
from . import modelos as M

AZUL, CINZA, VERMELHO = "#2A6FDB", "#9AA5B1", "#C8372D"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 10})
PCT = mtick.FuncFormatter(lambda v, _: f"{v * 100:.0f}%")
MIL = mtick.FuncFormatter(lambda v, _: f"R$ {v / 1000:.0f} mil")


def _salvar(fig, caminho: Path):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(caminho, dpi=150, bbox_inches="tight")
    plt.close(fig)


def chance_inflada(caminho: Path):
    t = A.teste()
    nomes = list(M.CANDIDATOS)
    v = [M.prob(M.ajustar(n, A.treino()), t).mean() for n in nomes]
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.barh(nomes, v, color=[AZUL if n == M.BASELINE else VERMELHO for n in nomes])
    ax.axvline(t["cancelou"].mean(), color="#333", ls="--", label="cancelamento real no teste")
    for i, x in enumerate(v):
        ax.text(x, i, f" {x * 100:.1f}%".replace(".", ","), va="center")
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(PCT)
    ax.legend(frameon=False, loc="upper right")
    ax.set_title("Chance média prevista: balancear as classes infla", loc="left", fontweight="bold")
    _salvar(fig, caminho)


def ganho(caminho: Path):
    t = A.teste()
    r = A.por_regra(t, A.chance(A.ESCOLHA["escolhido"], t)).drop(index="ninguém")
    y = np.arange(len(r))
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.barh(y, r["ganho"], color=[AZUL if g > 0 else VERMELHO for g in r["ganho"]])
    ax.errorbar(r["ganho"], y, xerr=[r["ganho"] - r["baixo"], r["alto"] - r["ganho"]], fmt="none", ecolor="#333", capsize=4)
    ax.axvline(0, color="#333", lw=0.8)
    ax.set_yticks(y, [f"{n} ({int(c)} contatos)" for n, c in zip(r.index, r["contatos"])])
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(MIL)
    ax.set_title("Ganho líquido no teste, com IC 95% (sob as premissas)", loc="left", fontweight="bold")
    _salvar(fig, caminho)


def sensibilidade(caminho: Path):
    t = A.teste()
    c = C.regra_valor(t, A.chance(A.ESCOLHA["escolhido"], t))
    bruto = (c * t["cancelou"].to_numpy() * C.valor_salvo(t["mrr"]) / C.SALVA).sum()
    x = np.linspace(0, 0.4, 81)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(x, x * bruto - c.sum() * C.CUSTO, color=AZUL, lw=2.2)
    ax.axhline(0, color="#333", lw=0.8)
    ax.axvline(C.SALVA, color=CINZA, ls="--", label="premissa: 20%")
    ax.xaxis.set_major_formatter(PCT)
    ax.yaxis.set_major_formatter(MIL)
    ax.set_xlabel("parte dos que iam sair que o contato segura (lista fixa)")
    ax.legend(frameon=False)
    ax.set_title("O ganho depende de um número que ninguém mediu", loc="left", fontweight="bold")
    _salvar(fig, caminho)


def equilibrio() -> float:
    """Parte salva que zera o ganho da lista escolhida no teste."""
    t = A.teste()
    c = C.regra_valor(t, A.chance(A.ESCOLHA["escolhido"], t))
    bruto = (c * t["cancelou"].to_numpy() * C.valor_salvo(t["mrr"]) / C.SALVA).sum()
    return float(c.sum() * C.CUSTO / bruto)


def todos(pasta: Path):
    for n, f in (("1-chance-inflada.png", chance_inflada), ("2-ganho.png", ganho), ("3-sensibilidade.png", sensibilidade)):
        f(pasta / n)
