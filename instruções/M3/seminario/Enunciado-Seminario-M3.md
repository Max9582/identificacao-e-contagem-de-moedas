# M3-B — Instrução da apresentação de resultados
## Processamento de Imagens — 2026-02

**Modalidade:** em equipe, com participação identificável de todos os integrantes.  
**Valor:** nota de 0 a 10; peso de **20% da média M3**.  
**Rubrica:** `04_rubrica_M3-B_apresentacao_resultados.md`.  
**Data, horário, local e organização das apresentações:** a informar pelo professor.

## 1. Objetivo

Comunicar os resultados do projeto longitudinal, relacionando problema, método, evidências experimentais, limitações e conclusões.

## 2. Formato e duração

Preparem slides e uma **apresentação de aproximadamente 12 a 15 minutos**, com participação identificável de todos, abrangendo problema, dados, pipeline, decisões, demonstração, métricas, comparação e conclusões. Disponibilizem os slides no repositório, preferencialmente também em PDF.

Produzam um vídeo final nessa mesma faixa de duração, no YouTube como não listado, com link no README, como registro acessível da apresentação e da execução. O vídeo pode registrar o mesmo roteiro; não exige conteúdo adicional distinto.

Preparem também a demonstração para o encontro final previsto no cronograma. A organização e o tempo específico do encontro serão informados pelo professor. Mostrem entrada, execução e saída; usem um exemplo conhecido e estejam preparados para explicar comportamento em outra imagem compatível com o escopo.

Cada integrante deve explicar sua contribuição e responder a perguntas sobre as decisões. A avaliação considera a clareza e o domínio técnico, não a sofisticação da edição do vídeo. Esses aspectos pertencem à rubrica de apresentação, evitando atribuir novamente pontos de comunicação na rubrica do projeto final.

## 3. Roteiro sugerido

A distribuição abaixo é uma sugestão para uma apresentação de 15 minutos, incluindo a demonstração. Ajustem a síntese para permanecer na faixa de 12 a 15 minutos. A organização da arguição será informada pelo professor.

| Parte | Conteúdo essencial | Tempo sugerido |
|---|---|---:|
| Problema e objetivo | Qual problema foi tratado e qual resultado se pretendia obter | 1 min |
| Dados e pipeline | Entradas, conjunto avaliado e etapas do fluxo final | 2 min |
| Decisões e evolução | Escolhas técnicas e principais mudanças desde M1/M2 | 2 min |
| Demonstração | Entrada, execução, saída e interpretação | 3 min |
| Experimentos e resultados | Protocolo, métricas, baseline, comparação, sucessos e falhas | 5 min |
| Conclusão | Atendimento ao objetivo, limitações e próximos passos | 2 min |
| **Total sugerido** | | **15 min** |

Pipeline significa a sequência de etapas de processamento. Baseline significa a solução de referência usada na comparação. Não é necessário apresentar todas as linhas de código; mostrem os trechos que ajudem a explicar uma decisão ou um resultado.

## 4. Como apresentar as evidências

- Identifiquem o conjunto avaliado e expliquem como a referência de avaliação foi obtida.
- Expliquem a separação entre ajuste e teste, quando aplicável, e as limitações do protocolo.
- Apresentem uma tabela ou um gráfico legível comparando o baseline com a configuração analisada, nas mesmas condições.
- Definam as métricas utilizadas; mostrem quantidade de amostras, unidades e significado dos valores.
- Mostrem pelo menos um caso de sucesso e um de falha, se identificado. Se não houver falhas no conjunto avaliado, discutam situações difíceis e os limites dos testes.
- Relacionem erros ao fluxo: aquisição, pré-processamento, segmentação, descrição ou decisão, conforme o projeto.
- Diferenciem resultado observado, hipótese de explicação e melhoria ainda não testada.
- Concluam a partir das evidências, mesmo quando a solução final não superar o baseline.

## 5. Slides, vídeo e demonstração

Os slides devem conter textos sintéticos, figuras legíveis, identificação de eixos e unidades e fontes dos materiais utilizados. Incluam links para o repositório e o relatório final. Não há quantidade obrigatória de slides; a seleção deve atender ao conteúdo e ao tempo.

O vídeo final de 12 a 15 minutos pode registrar a própria apresentação com demonstração; não é necessário produzir uma segunda exposição com conteúdo diferente. Garantam áudio compreensível, tela legível e acesso ao link sem autorização individual. Não se exige edição sofisticada.

Na demonstração, identifiquem a versão do código, a imagem de entrada e a saída produzida. Uma gravação de execução pode servir como contingência a uma falha técnica, desde que identificada como tal e vinculada à versão entregue. Imagens de saída isoladas não substituem evidência de execução. Estejam preparados para explicar outra entrada compatível com o escopo, conforme solicitação do professor.

## 6. Participação e domínio técnico

Todos devem participar da exposição e explicar sua contribuição. Não é necessário dividir o tempo em partes exatamente iguais. Cada integrante deve compreender o propósito do fluxo completo e as decisões relacionadas à sua atuação. A arguição pode abordar escolhas, parâmetros, métricas, interpretação de resultados e limitações.

A avaliação considera clareza, demonstração, comunicação dos experimentos e domínio técnico. Uma apresentação convincente não substitui experimentos ausentes no projeto. O uso declarado de inteligência artificial (IA) generativa não reduz a nota por si só; os integrantes devem compreender e verificar o material apresentado.

## 7. Entrega e checklist

Submetam os nomes dos integrantes, o link do repositório, o commit ou a tag correspondente, o caminho dos slides e o link do vídeo. Os slides devem estar no repositório, preferencialmente também em PDF, e o link do vídeo no README.

- [ ] Problema, dados, método, avaliação e conclusão estão contemplados.
- [ ] A demonstração mostra entrada, execução e saída da versão entregue.
- [ ] Métricas, baseline e comparação são explicados com evidências legíveis.
- [ ] Há análise de falhas e limites das conclusões.
- [ ] Todos têm participação e contribuição identificáveis.
- [ ] A exposição e o vídeo respeitam a faixa de 12 a 15 minutos.
- [ ] Slides, vídeo e demais links estão acessíveis.

## Composição da média M3

| Atividade | Nota própria | Peso na M3 | Contribuição máxima na M3 |
|---|---:|---:|---:|
| A — Projeto longitudinal final | 0 a 10 | 65% | 6,50 pontos |
| B — Apresentação de resultados | 0 a 10 | 20% | 2,00 pontos |
| C — Autoavaliação individual | 0 a 10 | 15% | 1,50 ponto |
| **Total** | | **100%** | **10,00 pontos** |

**M3 = 0,65 × A + 0,20 × B + 0,15 × C.**

Exemplo: A = 8,00; B = 9,00; C = 10,00 → M3 = 5,20 + 1,80 + 1,50 = **8,50**. As notas A e B são calculadas separadamente, sem nova normalização. A autoavaliação é uma atividade independente; estes documentos não estabelecem suas instruções ou rubrica.
