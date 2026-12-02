# Previsão de churn com decisão por custo · NovaTech

[![CI](https://github.com/amaral-code/churn-prediction/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/churn-prediction/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/churn-prediction/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/churn-prediction/actions/workflows/release.yml)

[English below](#english)

Que cliente cancela nos próximos 3 meses, e **vale a pena ligar para ele?** Modelo de churn com classes desbalanceadas, limiar por custo e benefício e uma lista para o time de retenção. Os dados são sintéticos, do [gerador](https://github.com/amaral-code/novatech-data-generator) (01); a NovaTech é fictícia. É o projeto 15 da série.

## Problema

Cerca de 5% dos clientes cancelam por trimestre. Um modelo que responde "ninguém sai" acerta 95% e não serve para nada. E ligar para todos custa mais do que salva.

## Solução

| Etapa | O que foi feito |
| --- | --- |
| Protocolo | fotos trimestrais, regra de escolha e premissas de custo [commitadas antes do modelo](docs/protocolo.md) |
| Dados | 1.276 linhas de treino (97 cancelamentos) e 1.196 de teste (56), só com o que se sabia no dia da foto |
| Desbalanceamento | logística simples, com pesos, com SMOTE, com subamostragem e floresta balanceada |
| Decisão | liga se `chance × 20% × 70% × 12 × MRR` passa de R$ 400 |
| Entrega | 390 clientes em ordem de valor esperado, 64 para contatar |

## Resultado

**1. O sinal é fraco.** No teste, AUC de 0,685 (IC 0,615 a 0,752) e precisão média de 0,109 (0,068 a 0,194), contra 0,047 de um sorteio.

**2. Balancear não ajudou, e estragou a chance.** Na validação, só a logística com pesos passou da simples, por pouco. No teste a simples ficou na frente (0,115 contra 0,109): a diferença cabe no ruído. Os quatro modelos balanceados preveem de 34,5% a 42,2% de cancelamento, quando o real é 4,7%. Sem corrigir, a conta em reais sai errada.

![Chance inflada](imagens/1-chance-inflada.png)

**3. Ligar para todos dá prejuízo; a lista talvez dê lucro.** Sob as premissas:

| Regra no teste | Contatos | Cancelamentos achados | Ganho | IC 95% |
| --- | ---: | ---: | ---: | ---: |
| todos | 1.196 | 56 | -R$ 260.837 | -333.523 a -181.526 |
| projeto 12 (3+ chamados ou 1 atraso) | 435 | 27 | -R$ 86.359 | -129.194 a -39.919 |
| limiar único de chance | 132 | 17 | R$ 20.064 | -17.488 a 66.211 |
| **valor esperado por cliente** | 198 | 16 | **R$ 31.306** | **-20.316 a 91.282** |

O intervalo da melhor regra passa pelo zero: **não dá para prometer lucro.** O que os dados sustentam é não ligar para todos e não usar a regra do projeto 12 para isso.

![Ganho](imagens/2-ganho.png)

**4. Tudo depende de um número que ninguém mediu.** A lista empata se o contato segurar 14,3% de quem ia sair. A premissa é 20%.

![Sensibilidade](imagens/3-sensibilidade.png)

## Recomendações

1. **Não ligar para a base inteira.**
2. **Não dá para medir os 20% só com esta lista.** Um teste com grupo de controle pediria perto de 2.500 clientes por grupo ([conta do projeto 13](https://github.com/amaral-code/ab-testing-campaigns), com 12,5% de chance média na lista), e ela tem 64. O caminho é sortear o contato por vários trimestres e juntar os resultados, sabendo que leva anos.
3. **Coletar uso do produto.** Chamado, atraso e nota são sinais tardios e raros: no treino, 54% das linhas não têm nota de chamado e 62% não têm avaliação.

## Limites

- **Custo, efeito e margem são premissas**, fixadas antes do teste. Os reais só valem com elas.
- **O teste não era cego:** o projeto 12 já tinha olhado esse período por chamados e atrasos, e eu li o código do gerador.
- **56 cancelamentos** no teste: todo intervalo é largo.
- **Um desvio do protocolo**, registrado antes de abrir o teste: a correção da chance inflada pelo peso.

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| CI | push e pull request | ruff, 10 testes, escolha refeita no treino e relatório |
| Release | tag `v*` | refaz a lista e publica a release |
| Dependabot | todo mês | pull request de dependências, testado pelo CI |

## Como usar

```bash
python -m venv .venv
source .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest -q
python -m churn validar              # refaz a escolha, só com o treino
python -m churn relatorio            # gráficos, resultados e a lista
```

---

## English

Churn prediction for NovaTech, a fictional B2B SaaS, on synthetic data: who cancels in the next 3 months, and **is it worth calling them?** Project 15 of a series.

**Solution.** Quarterly snapshots using only what was known that day; a protocol with cost assumptions committed before any model; plain, weighted, SMOTE and undersampled logistic regression plus a balanced forest; contact rule by expected value per customer.

**Result.** Weak signal: test AUC 0.685 (95% CI 0.615 to 0.752). Balancing did not help and inflated predicted churn to 34.5–42.2% against an actual 4.7%. Calling everyone loses R$ 260,837 under the assumptions; the expected-value list gains R$ 31,306, **with an interval from -20,316 to 91,282, so profit cannot be promised**. It breaks even if contact saves 14.3% of leavers; the 20% used is an assumption nobody measured, and the 64-customer list is far too small for a controlled test to measure it. The test period was not blind: project 12 had already looked at it through tickets and late payments.

## Licença · License

MIT
