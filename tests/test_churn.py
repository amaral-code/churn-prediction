"""Fotos sem futuro, escolha, dinheiro e o que está versionado."""
import numpy as np
import pandas as pd
import pytest

from churn import avaliacao as A
from churn import dados as D
from churn import decisao as C
from churn import modelos as M
from churn.__main__ import resultados_md


def test_fotos_do_protocolo():
    assert len(D.TREINO) == 10 and len(D.TESTE) == 4
    assert D.TREINO[-1] + pd.offsets.MonthEnd(3) == D.TESTE[0]
    assert len(A.treino()) == 1276 and A.treino()["cancelou"].sum() == 97


def test_apagar_o_futuro_nao_muda_as_entradas():
    # tira do banco tudo que aconteceu depois da foto e refaz: as colunas têm de ser as mesmas
    dia = pd.Timestamp("2025-02-28")
    b = {n: t.copy() for n, t in D._base().items()}
    noite = dia + pd.Timedelta(days=1)
    s = b["subscriptions"]
    s = s[s["start_date"] <= dia].copy()
    s.loc[s["end_date"] > dia, "end_date"] = pd.NaT
    b["subscriptions"] = s
    t = b["tickets"]
    t = t[t["opened_at"] < noite].copy()
    futuro = t["closed_at"] >= noite
    t.loc[futuro, "closed_at"] = pd.NaT
    t.loc[futuro, "csat"] = pd.NA
    b["tickets"] = t
    b["invoices"] = b["invoices"][b["invoices"]["invoice_date"] <= dia]
    b["reviews"] = b["reviews"][b["reviews"]["review_date"] <= dia]
    cols = ["account_id", *D.ENTRADAS]
    pd.testing.assert_frame_equal(D.foto(dia)[cols], D.foto(dia, b)[cols])


def test_rotulo_bate_com_a_foto_seguinte():
    a, b = D.foto(D.TREINO[4]), D.foto(D.TREINO[5])
    saiu = ~a["account_id"].isin(b["account_id"])
    assert (a["cancelou"].astype(bool) == saiu).all()


def test_validacao_so_treina_no_passado(monkeypatch):
    vistos = []
    real = M.ajustar
    monkeypatch.setattr(M, "ajustar", lambda n, d: vistos.append(d["foto"].max()) or real(n, d))
    M.fora_da_amostra(M.BASELINE, A.treino())
    assert vistos == D.TREINO[4:9]


def test_correcao_do_peso_e_exata():
    # com pesos, a razão de chances sobe (1 - t) / t vezes: desfazer volta à chance de partida
    p, t = np.array([0.02, 0.1, 0.5]), 0.076
    o = p / (1 - p) * (1 - t) / t
    assert C.sem_peso(o / (1 + o), t) == pytest.approx(p)


def test_balancear_infla_a_chance_e_a_correcao_conserta():
    te = A.teste()
    cru = M.prob(M.ajustar("logística com pesos", A.treino()), te)
    cor = A.chance("logística com pesos", te)
    assert cru.mean() > 4 * te["cancelou"].mean() and abs(cor.mean() - te["cancelou"].mean()) < 0.02
    assert (np.argsort(cru) == np.argsort(cor)).all()


def test_ganho_na_ponta_do_lapis():
    d = pd.DataFrame({"cancelou": [1, 0], "mrr": [1000.0, 1000.0]})
    # salvo: 20% × 70% × 28 × 1.000 = 3.920; cada contato custa 400
    assert C.ganho(d, np.array([True, True])) == pytest.approx(3920 - 800)
    assert C.ganho(d, np.array([False, False])) == 0


def test_numeros_do_teste():
    te = A.teste()
    r = A.por_regra(te, A.chance(A.ESCOLHA["escolhido"], te))
    assert (len(te), te["cancelou"].sum()) == (1196, 56)
    assert r["contatos"].tolist() == [0, 1196, 435, 699, 489] and r["acertos"].tolist() == [0, 56, 27, 45, 33]
    v = r.loc["valor esperado"]
    assert round(v["ganho"]) == 211_796 and v["baixo"] > 0    # com 28 meses, o intervalo inteiro fica acima de zero
    # ligar para todos e a regra do projeto 12 já não dão prejuízo certo, mas o intervalo passa pelo zero
    assert r.loc["todos", "baixo"] < 0 < r.loc["todos", "alto"] and r.loc["projeto 12", "baixo"] < 0


def test_lista_versionada_e_atual():
    li = A.lista()
    assert len(li) == 390 and li["ID_NovaTech__c"].is_unique
    assert (li["Contatar"] == "sim").equals(li["Valor_esperado"] > 0)
    pd.testing.assert_frame_equal(pd.read_csv(A.RAIZ / "entregas/lista_de_retencao.csv"), li, check_dtype=False)


def test_resultados_md_atual():
    assert (A.RAIZ / "docs/resultados.md").read_text(encoding="utf-8") == resultados_md()


def test_meses_do_cliente_salvo_vem_dos_dados():
    r = pd.read_csv(A.RAIZ / "resultados/meses_salvos.csv").set_index("conta")
    # a estimativa com os dados do treino (28 meses) fica abaixo da verdade (44): é conservadora, e 12 está longe das duas
    assert C.MESES == round(r.loc["20% de maior chance que ficaram", "meses"])
    assert r.loc["20% de maior chance que ficaram", "meses"] < r.loc["verdade do gerador", "meses"]
