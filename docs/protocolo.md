# Protocolo da avaliação

Commitado **antes** de ajustar qualquer modelo e de ler um rótulo de teste. O que mudar depois vai para
"Desvios", no fim.

| Item | Decisão |
| --- | --- |
| Pergunta | Que cliente ativo hoje cancela nos próximos 3 meses? |
| Linha | um cliente ativo numa foto trimestral (fim de fev, mai, ago e nov) |
| Rótulo | a assinatura termina depois da foto e até a foto seguinte |
| Treino | 10 fotos, de 31/05/2023 a 31/08/2025; o último rótulo fecha em 30/11/2025 |
| Teste | 4 fotos, de 30/11/2025 a 31/08/2026; aberto uma vez |
| Entradas | meses de casa, MRR, produtos, chamados em 90 e 180 dias, chamados altos ou urgentes em 180, nota média do chamado em 180 (só fechado até a foto), faturas atrasadas em 180, última avaliação, meses desde a última compra, setor e porte |
| Proibidas | `end_date`, `status` da assinatura, qualquer coisa com data depois da foto, oportunidade perdida ou aberta (o gerador apaga as de quem cancelou) |
| Candidatos | logística simples (baseline); com pesos balanceados; com SMOTE; com subamostragem; floresta aleatória balanceada |
| Validação | 5 fotos finais do treino, cada uma prevista só com as anteriores |
| Escolha | precisão média. Um candidato só tira a logística simples se passar dela em mais de 1 erro padrão da diferença pareada |
| Limiar | escolhido nas previsões fora da amostra do treino, pelo ganho líquido; fixado antes do teste |
| No teste | precisão média, AUC, Brier, precisão e cobertura na lista, ganho líquido; IC 95% por bootstrap de clientes inteiros (2.000), porque um cliente aparece em mais de uma foto |

## Custo e benefício (premissas, e não dados)

Nada no banco mede o custo do contato nem o efeito dele. São premissas fixadas aqui, e o resultado em
reais vale só com elas: contato R$ 400; o contato segura 20% de quem ia sair; cliente salvo vale 12
meses de MRR com margem de 70%. Duas regras concorrem no treino: um limiar único de chance, e o valor
esperado de cada cliente (`chance × 20% × 70% × 12 × MRR - 400 > 0`). Comparações: ninguém, todos, e a
regra do projeto 12 (3 ou mais chamados ou 1 atraso em 180 dias).

## O que já era conhecido

- O código do gerador foi lido: o cancelamento depende de uma saúde escondida, que também gera chamados,
  atrasos e notas, e é maior nos primeiros 6 meses.
- O projeto 12 olhou quem cancelou entre 30/11/2025 e 30/11/2026, que é o período deste teste, por
  chamados e atrasos. O teste **não é cego** para esses dois sinais; o que não foi visto é o desempenho
  de modelo. A regra do projeto 12, na comparação, leva essa vantagem.

## Desvios

1. **Antes de abrir o teste:** a logística com pesos venceu por pouco (0,1916 contra 0,1857 de precisão média;
   diferença de 0,0060, erro padrão de 0,0055), e o peso infla a chance (37% prevista, 7% real). O cálculo em reais
   precisa da chance verdadeira, então a chance é corrigida pela fórmula exata do peso, sem parâmetro a escolher. A
   ordem dos clientes não muda.
