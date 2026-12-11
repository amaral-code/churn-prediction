"""python -m churn relatorio   gráficos, docs/resultados.md e entregas/lista_de_retencao.csv
python -m churn validar     refaz a escolha no treino e confere docs/escolha.json"""
import argparse

from . import avaliacao as A
from . import graficos
from . import modelos as M

RAIZ = A.RAIZ


def br(v: float, casas: int = 3) -> str:
    return f"{v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(v: float) -> str:
    return br(v * 100, 1) + "%"


def resultados_md() -> str:
    tr, te = A.treino(), A.teste()
    p = A.chance(A.ESCOLHA["escolhido"], te)
    y = te["cancelou"]
    linhas = ["# Resultados", "", "Gerado por `python -m churn relatorio`.", "",
              f"Treino: {br(len(tr), 0)} linhas, {tr['cancelou'].sum()} cancelamentos ({pct(tr['cancelou'].mean())}). "
              f"Teste: {br(len(te), 0)} linhas de {te['account_id'].nunique()} clientes, {y.sum()} cancelamentos ({pct(y.mean())}).", "",
              "## Teste (IC 95% por bootstrap de clientes)", "", "| Métrica | Valor | IC 95% |", "| --- | ---: | ---: |"]
    linhas += [f"| {n} | {br(r.valor)} | {br(r.baixo)} a {br(r.alto)} |" for n, r in A.metricas(te, p).iterrows()]
    linhas += ["", "## Candidatos", "", "| Candidato | Precisão média na validação | No teste | AUC no teste | Chance média |",
               "| --- | ---: | ---: | ---: | ---: |"]
    for n, v in A.ESCOLHA["precisao_media"].items():
        q = M.prob(M.ajustar(n, tr), te)
        linhas.append(f"| {n}{' (escolhida)' if n == A.ESCOLHA['escolhido'] else ''} | {br(v)} | "
                      f"{br(A.METRICAS['Precisão média'](y, q))} | {br(A.METRICAS['AUC'](y, q))} | {pct(q.mean())} |")
    linhas += ["", f"Chance média corrigida da escolhida: {pct(p.mean())}; cancelamento real: {pct(y.mean())}.", "",
               "## Regras de contato no teste (reais sob as premissas)", "",
               "| Regra | Contatos | Acertos | Precisão | Cobertura | Ganho | IC 95% |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for n, r in A.por_regra(te, p).iterrows():
        linhas.append(f"| {n}{' (escolhida)' if n == A.ESCOLHA['regra'] else ''} | {int(r.contatos)} | {int(r.acertos)} | "
                      f"{pct(r.precisao) if r.contatos else ''} | {pct(r.cobertura)} | R$ {br(r.ganho, 0)} | "
                      f"R$ {br(r.baixo, 0)} a R$ {br(r.alto, 0)} |")
    li = A.lista()
    linhas += ["", f"A lista empata se o contato segurar {pct(graficos.equilibrio())} de quem ia sair (a premissa é 20%).", "",
               "## Lista de 30/11/2026", "", f"{len(li)} clientes ativos, {(li['Contatar'] == 'sim').sum()} para contatar."]
    return "\n".join(linhas) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m churn", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("comando", choices=["relatorio", "validar"])
    if p.parse_args(argv).comando == "validar":
        r = M.validar(A.treino())
        assert r["escolhido"] == A.ESCOLHA["escolhido"], r["escolhido"]
        regra = A.regra_no_treino(r["previsoes"][r["escolhido"]])
        assert regra == {k: A.ESCOLHA[k] for k in regra}, regra
        print(regra)
        print({n: br(float(v.mean()), 4) for n, v in r["ap"].items()}, r["escolhido"])
        return
    graficos.todos(RAIZ / "imagens")
    (RAIZ / "docs/resultados.md").write_text(resultados_md(), encoding="utf-8", newline="\n")
    (RAIZ / "entregas").mkdir(exist_ok=True)
    A.lista().to_csv(RAIZ / "entregas/lista_de_retencao.csv", index=False, encoding="utf-8", lineterminator="\n")


if __name__ == "__main__":
    main()
