# Decisões

## O que foi decidido

| Decisão | Motivo |
| --- | --- |
| Fotos trimestrais só com o que se sabia no dia ([protocolo](protocolo.md)) | apagar o futuro do banco não pode mudar nenhuma entrada (há teste para isso) |
| Precisão média como métrica de escolha | com 5% de cancelamento, a AUC fica bonita mesmo com pouco acerto |
| Logística com pesos, e a chance corrigida do peso | passou da simples na validação; sem a correção, a chance sai 8 vezes maior que a real |
| Contato por valor esperado de cada cliente | um cliente de MRR alto vale o contato com chance menor |
| Decidir pela ponta do intervalo, com bootstrap por cliente | as fotos do mesmo cliente andam juntas |
| **Cliente salvo vale 28 meses de receita** (desvio 2) | os 12 meses eram premissa sem medida; pelo gerador, ele fica 43,7 |

## Alternativas e custo

| Pergunta | Escolhido | Alternativas | O que custou a escolha |
| --- | --- | --- | --- |
| Desbalanceamento | pesos na logística | SMOTE, subamostragem, floresta balanceada | Os quatro inflam a chance; o peso é o único que se desfaz com uma conta exata |
| Modelo | logística | gradient boosting; modelo de sobrevivência | Com 97 cancelamentos no treino, um modelo flexível decora ruído. A sobrevivência daria o "quando", que a decisão não usa |
| Regra de contato | valor esperado por cliente | limiar único de chance; regra do projeto 12 (chamados ou atraso) | O valor esperado depende de premissas de dinheiro; o limiar não, mas trata igual cliente de R$ 500 e de R$ 5.000 |
| Meses de um cliente salvo | 28, o churn dos 20% de maior chance que ficaram, até 10 anos | 12 (como era); 24, o churn dos 20% desde a foto; o LTV médio do projeto 12 (50 meses) | Fica 35% abaixo da verdade do gerador: o contato parece valer menos do que vale. O LTV médio seria otimista, porque quem ia sair é mais arriscado que a média |
| Efeito do contato (20%) | premissa do protocolo | medir com grupo de controle | Sem medida, todo ganho em reais depende dela. Medir pede muitos trimestres sorteados |

## Desvios

1. **A chance da logística com pesos foi corrigida** (registrado antes de abrir o teste): o peso multiplica a razão de
   chances, e a correção desfaz isso exatamente.
2. **O cliente salvo valia 12 meses de receita.** Quem ia sair e fica continua pagando depois de 12 meses. Pela regra do
   gerador (saúde escondida que anda ao acaso), um cliente salvo fica 43,7 meses em média, até 10 anos. Duas estimativas
   só com o treino, com acompanhamento até 30/11/2025 ([experimento](../experimentos/meses_salvos.py)):

   | Conta | Meses | Erro contra a verdade | Ganho da lista no teste | IC 95% |
   | --- | ---: | ---: | ---: | ---: |
   | premissa (como era) | 12 | −73% | R$ 31 mil | −20 mil a 91 mil |
   | 20% de maior chance, desde a foto | 23,7 | −46% | R$ 163 mil | 44 mil a 297 mil |
   | **20% de maior chance que ficaram (como ficou)** | **28,2** | **−35%** | **R$ 213 mil** | **65 mil a 373 mil** |
   | verdade do gerador | 43,7 | — | R$ 411 mil | 178 mil a 668 mil |

   Com qualquer estimativa feita com os dados, o intervalo do ganho da lista fica acima de zero. O achado foi commitado
   como teste xfail antes do conserto.
3. **O limiar gravado não se reproduzia.** O `escolha.json` dizia 0,1143, e o código dava 0,1052 com os mesmos dados.
   Agora o `validar` refaz o limiar e os ganhos do treino e confere com o arquivo.
