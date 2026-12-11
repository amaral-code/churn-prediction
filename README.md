# Previsão de churn com decisão por custo · NovaTech

[![CI](https://github.com/amaral-code/churn-prediction/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/churn-prediction/actions/workflows/ci.yml) [![Release](https://github.com/amaral-code/churn-prediction/actions/workflows/release.yml/badge.svg)](https://github.com/amaral-code/churn-prediction/actions/workflows/release.yml)

[English](README.en.md)

Que cliente cancela nos próximos 3 meses, e **vale a pena ligar para ele?** Modelo de churn com classes desbalanceadas, limiar por custo e benefício e uma lista para o time de retenção. Os dados são sintéticos, do [gerador](https://github.com/amaral-code/novatech-data-generator) (01); a NovaTech é fictícia. É o projeto 15 da série.

## Como explicar em 1 minuto

1. **Problema:** cerca de 5% dos clientes cancelam por trimestre. Um modelo que diz "ninguém sai" acerta 95% e não serve para nada. E ligar para todos custa caro.
2. **Decisão:** precisão média para escolher o modelo; logística com pesos, com a chance corrigida; contato pelo valor esperado de cada cliente; ganho com intervalo. Alternativas e custo em [docs/decisoes.md](docs/decisoes.md).
3. **Engenharia:** fotos trimestrais só com o que se sabia no dia (apagar o futuro do banco não muda nada, e há teste para isso); protocolo e premissas commitados antes do modelo; bootstrap por cliente.
4. **Prova:** no teste, a lista de 489 contatos acha 33 dos 56 cancelamentos e ganha R$ 212 mil, com intervalo de R$ 65 mil a R$ 370 mil.
5. **O que deu errado:** a conta supunha que um cliente salvo paga 12 meses. Pela regra do gerador, ele fica 43,7. Medido só com o treino, ficou em 28 meses, uma estimativa conservadora. Com 12 meses, a lista "talvez desse lucro" (IC de -20 mil a 91 mil) e ligar para todos "perdia R$ 261 mil". As duas conclusões estavam erradas.

## Onde ele entra

```mermaid
flowchart LR
    G["01 gerador<br/>clientes, chamados,<br/>faturas, avaliações"] --> F["fotos trimestrais<br/>só o passado"]
    F --> M["logística com pesos<br/>chance corrigida"]
    M --> V["valor esperado<br/>chance × 20% × 70% × 28 × MRR"]
    V --> L["lista de retenção<br/>165 para contatar"]
    P["12 coortes<br/>regra de risco"] -. comparada .-> V
```

## O que rodou e onde

| Peça | Ferramenta | Onde roda | Por quê |
| --- | --- | --- | --- |
| Fotos | pandas, sobre o gerador | local e CI | só o que se sabia no dia |
| Modelos | scikit-learn, imbalanced-learn | local e CI | 5 candidatos para o desbalanceamento |
| Decisão | valor esperado e bootstrap por cliente | local e CI | ganho em reais, com intervalo |
| Meses do cliente salvo | `experimentos/meses_salvos.py` | local, cerca de 2 min | premissa contra a verdade do gerador |
| CI/CD | GitHub Actions | nuvem do GitHub | escolha refeita no treino, testes e release |

## Problema

Cerca de 5% dos clientes cancelam por trimestre. Um modelo que responde "ninguém sai" acerta 95% e não serve para nada. E ligar para todos custa mais do que salva.

## Solução

| Etapa | O que foi feito |
| --- | --- |
| Protocolo | fotos trimestrais, regra de escolha e premissas de custo [commitadas antes do modelo](docs/protocolo.md) |
| Dados | 1.276 linhas de treino (97 cancelamentos) e 1.196 de teste (56), só com o que se sabia no dia da foto |
| Desbalanceamento | logística simples, com pesos, com SMOTE, com subamostragem e floresta balanceada |
| Decisão | liga se `chance × 20% × 70% × 28 × MRR` passa de R$ 400 (28 meses de um cliente salvo, medidos no treino) |
| Entrega | 390 clientes em ordem de valor esperado, 165 para contatar |

## Resultado

**1. O sinal é fraco.** No teste, AUC de 0,685 (IC 0,615 a 0,752) e precisão média de 0,109 (0,068 a 0,194), contra 0,047 de um sorteio.

**2. Balancear não ajudou, e estragou a chance.** Na validação, só a logística com pesos passou da simples, por pouco. No teste a simples ficou na frente (0,115 contra 0,109): a diferença cabe no ruído. Os quatro modelos balanceados preveem de 34,5% a 42,2% de cancelamento, quando o real é 4,7%. Sem corrigir, a conta em reais sai errada.

![Chance inflada](imagens/1-chance-inflada.png)

**3. A lista dá lucro; ligar para todos, não se sabe.** Sob as premissas:

| Regra no teste | Contatos | Cancelamentos achados | Ganho | IC 95% |
| --- | ---: | ---: | ---: | ---: |
| todos | 1.196 | 56 | R$ 29.248 | -126.804 a 202.952 |
| projeto 12 (3+ chamados ou 1 atraso) | 435 | 27 | R$ 30.497 | -61.273 a 134.729 |
| limiar único de chance | 699 | 45 | R$ 143.399 | 1.371 a 302.897 |
| **valor esperado por cliente** | 489 | 33 | **R$ 211.796** | **64.820 a 369.904** |

Só a lista por valor esperado tem o intervalo inteiro bem acima de zero.

![Ganho](imagens/2-ganho.png)

**4. Quanto vale um cliente salvo.** A conta supunha 12 meses de receita. Mas quem ia sair e fica continua pagando: pela regra do gerador, fica 43,7 meses em média, até 10 anos. O [experimento](experimentos/meses_salvos.py) compara a premissa, duas estimativas só com o treino e a verdade ([números](resultados/meses_salvos.csv)):

| Meses de um cliente salvo | Meses | Erro contra a verdade | Ganho da lista | IC 95% |
| --- | ---: | ---: | ---: | ---: |
| premissa (como era) | 12 | -73% | R$ 31 mil | -20 mil a 91 mil |
| 20% de maior chance que ficaram (como ficou) | 28,2 | -35% | R$ 213 mil | 65 mil a 373 mil |
| verdade do gerador | 43,7 | — | R$ 411 mil | 178 mil a 668 mil |

A estimativa fica abaixo da verdade, então o ganho real tende a ser maior, e não menor.

**5. Ainda depende de um número que ninguém mediu.** A lista empata se o contato segurar 9,6% de quem ia sair. A premissa é 20%.

![Sensibilidade](imagens/3-sensibilidade.png)

## Recomendações

1. **Ligar pela lista de valor esperado, e não para a base inteira.** Ligar para todos tem intervalo de -127 mil a 203 mil; a lista, de 65 mil a 370 mil.
2. **Não dá para medir os 20% só com esta lista.** Um teste com grupo de controle pediria perto de 3.500 clientes por grupo ([conta do projeto 13](https://github.com/amaral-code/ab-testing-campaigns), com 9,2% de chance média na lista), e ela tem 165. O caminho é sortear o contato por vários trimestres e juntar os resultados, sabendo que leva anos.
3. **Coletar uso do produto.** Chamado, atraso e nota são sinais tardios e raros: no treino, 54% das linhas não têm nota de chamado e 62% não têm avaliação.

## Falhas e achados

| O que aconteceu | Como apareceu | O que mudou |
| --- | --- | --- |
| Cliente salvo valia 12 meses de receita; pelo gerador, fica 43,7 | experimento contra a regra do gerador, 10/12; teste xfail antes do conserto | 28 meses, medidos no treino; a lista ganha R$ 212 mil com o intervalo acima de zero |
| O limiar gravado (0,1143) não se reproduzia pelo código (0,1052) | ao refazer a escolha com os 28 meses | o `validar` refaz limiar e ganhos e confere com `escolha.json` |
| Balancear as classes inflava a chance (34,5% a 42,2% contra 4,7% reais) | validação, antes do teste | chance corrigida do peso (desvio 1 do protocolo) |

## Limites

- **Custo, efeito e margem são premissas**, fixadas antes do teste. Os meses do cliente salvo agora são medidos, mas supõem que o salvo se comporta como quem tinha risco alto e ficou.
- **O teste não era cego:** o projeto 12 já tinha olhado esse período por chamados e atrasos, e eu li o código do gerador.
- **56 cancelamentos** no teste: todo intervalo é largo.
- **Dois desvios do protocolo:** a correção da chance inflada pelo peso, registrada antes de abrir o teste; e os meses do cliente salvo, trocados depois do teste, por uma medida só com o treino.

## CI/CD

| Workflow | Quando | O que faz |
| --- | --- | --- |
| CI | push e pull request | ruff, 11 testes, escolha, limiar e ganhos refeitos no treino, e relatório |
| Release | tag `v*` | refaz a lista e publica a release |
| Dependabot | todo mês | pull request de dependências, testado pelo CI |

## Como usar

```bash
python -m venv .venv
source .venv/Scripts/activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pytest -q                            # 11 testes
python -m churn validar              # refaz a escolha, só com o treino
python -m churn relatorio            # gráficos, resultados e a lista
python experimentos/meses_salvos.py  # meses de um cliente salvo contra a verdade
```

Rotina trimestral e sintomas: [docs/runbook.md](docs/runbook.md).

## Licença

MIT
