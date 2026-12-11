# Runbook

## Rodar

```bash
pytest -q                              # 11 testes (cerca de 2 min)
python -m churn validar                # refaz a escolha, o limiar e os ganhos no treino e confere docs/escolha.json
python -m churn relatorio              # gráficos, docs/resultados.md e entregas/lista_de_retencao.csv
python experimentos/meses_salvos.py    # meses de um cliente salvo: premissa, estimativas e verdade do gerador
```

## Todo trimestre

1. Tire a foto do dia e gere a lista (`relatorio`): clientes com `Contatar = sim` vão para o time de retenção.
2. **Sorteie parte da lista para não receber contato.** É o único jeito de medir os 20% de efeito; juntar vários
   trimestres é o que dá amostra.
3. Ao fim do trimestre, registre quem foi contatado e quem cancelou. Com 4 trimestres, refaça os meses do cliente salvo.

## Algo mudou

| Sintoma | O que fazer |
| --- | --- |
| `validar` falhou no limiar | o treino ou uma premissa mudou: rode o `validar`, confira a diferença e grave o `escolha.json` num commit próprio |
| A lista dobrou de tamanho | confira MESES, CUSTO e SALVA em `churn/decisao.py`; a lista é sensível a eles |
| O contato segura menos de 9,6% | a lista deixa de se pagar: pare e reveja a abordagem do time |
| A chance média prevista se afasta da taxa real | a correção do peso parou de valer; confira se o modelo escolhido mudou |
