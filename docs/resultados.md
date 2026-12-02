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
| todos | 1196 | 56 | 4,7% | 100,0% | R$ -260.837 | R$ -333.523 a R$ -181.526 |
| projeto 12 | 435 | 27 | 6,2% | 48,2% | R$ -86.359 | R$ -129.194 a R$ -39.919 |
| limiar único | 132 | 17 | 12,9% | 30,4% | R$ 20.064 | R$ -17.488 a R$ 66.211 |
| valor esperado (escolhida) | 198 | 16 | 8,1% | 28,6% | R$ 31.306 | R$ -20.316 a R$ 91.282 |

A lista empata se o contato segurar 14,3% de quem ia sair (a premissa é 20%).

## Lista de 30/11/2026

390 clientes ativos, 64 para contatar.
