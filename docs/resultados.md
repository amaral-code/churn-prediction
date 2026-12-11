# Resultados

Gerado por `python -m churn relatorio`.

Treino: 1.276 linhas, 97 cancelamentos (7,6%). Teste: 1.196 linhas de 392 clientes, 56 cancelamentos (4,7%).

## Teste (IC 95% por bootstrap de clientes)

| Métrica | Valor | IC 95% |
| --- | ---: | ---: |
| Precisão média | 0,109 | 0,068 a 0,194 |
| AUC | 0,685 | 0,615 a 0,752 |
| Brier | 0,044 | 0,034 a 0,055 |

## Candidatos

| Candidato | Precisão média na validação | No teste | AUC no teste | Chance média |
| --- | ---: | ---: | ---: | ---: |
| logística simples | 0,186 | 0,115 | 0,683 | 6,2% |
| logística com pesos (escolhida) | 0,192 | 0,109 | 0,685 | 38,3% |
| logística com SMOTE | 0,156 | 0,101 | 0,665 | 35,9% |
| logística com subamostragem | 0,159 | 0,112 | 0,692 | 42,2% |
| floresta balanceada | 0,157 | 0,091 | 0,683 | 34,5% |

Chance média corrigida da escolhida: 6,0%; cancelamento real: 4,7%.

## Regras de contato no teste (reais sob as premissas)

| Regra | Contatos | Acertos | Precisão | Cobertura | Ganho | IC 95% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ninguém | 0 | 0 |  | 0,0% | R$ 0 | R$ 0 a R$ 0 |
| todos | 1196 | 56 | 4,7% | 100,0% | R$ 29.248 | R$ -126.804 a R$ 202.952 |
| projeto 12 | 435 | 27 | 6,2% | 48,2% | R$ 30.497 | R$ -61.273 a R$ 134.729 |
| limiar único | 699 | 45 | 6,4% | 80,4% | R$ 143.399 | R$ 1.371 a R$ 302.897 |
| valor esperado (escolhida) | 489 | 33 | 6,7% | 58,9% | R$ 211.796 | R$ 64.820 a R$ 369.904 |

A lista empata se o contato segurar 9,6% de quem ia sair (a premissa é 20%).

## Lista de 30/11/2026

390 clientes ativos, 165 para contatar.
