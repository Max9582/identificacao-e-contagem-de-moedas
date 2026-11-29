# Proposta do Projeto - Identificação e Contagem de Moedas

**Equipe:** Gabriel Maximiano dos Santos, Diego Augusto Carvalho, Seiki Takao Iizuka  
**Disciplina:** Processamento de Imagens  

---

## 1. Problema
A identificação e contagem manual de moedas em estabelecimentos comerciais ou no uso doméstico é uma atividade repetitiva, demorada e sujeita a erros, especialmente ao lidar com grandes volumes de moedas e na ausência de contadores digitais físicos.

Este projeto propõe investigar esse problema utilizando o processamento digital de imagens (PDI). A situação inicial consiste em uma foto contendo um conjunto de moedas (Real) espalhadas sobre uma superfície qualquer. A partir dessa imagem, deve-se produzir a localização (segmentação) de cada moeda, a classificação do seu respectivo valor e o somatório final.

---

## 2. Contexto de Aplicação
A solução é destinada principalmente a pequenos comerciantes que não possuem dispositivos específico para contagem de moedas, além do uso doméstico. Servirá como uma ferramenta de auxílio rápido, onde o usuário pode tirar uma foto das moedas e visualizar o valor total.

---

## 3. Objetivos

### 3.1 Objetivo Geral
Desenvolver um sistema computacional capaz de segmentar, identificar o valor nominal e contabilizar moedas
do Real em imagens digitais, informando o somatório dos valores.

### 3.2 Objetivos Específicos
- Segmentar as moedas separando-as do fundo da imagem (background);
- Isolar cada moeda (lidando, se possível, com casos de oclusão leve ou moedas muito próximas);
- Classificar o valor de cada moeda detectada;
- Calcular e exibir o montante final

---

## 4. Entrada e Saída Esperadas
- **Entrada:** Uma imagem digital contendo uma ou múltiplas moedas. Para o escopo do projeto, é assumido que todas as moedas presentes na imagem tenham a face "coroa" voltada para cima. Para este projeto, considera-se adequado o fundo das imagens de teste (liso ou texturizado) em que as moedas possam ser separadas segundo o critério de segmentação descrito abaixo.
- **Saída:** Um texto informando o total do montante detectado.

---

## 5. PipeLine final

```mermaid
flowchart TD
    A[Imagem de entrada]
    --> B[Segmentação inicial - Otsu + GrabCut]
    --> C[Estimativa de raio e separação com Watershed]
    --> D[Revisão com Hough e filtragem]
    --> E[Recorte e padronização - 128x128]
    --> F[Classificação]
    --> G[Somatório e saída]


```

1. **Segmentação inicial (Otsu + GrabCut)**<br>
- **Finalidade:** Separar as moedas do fundo, gerando uma máscara binária limpa.<br>
- **Técnica:** Após suavizar com `cv2.medianBlur`, aplica a limiarização de Otsu (`cv2.threshold` com `cv2.THRESH_OTSU`) tanto em escala de cinza (`cv2.cvtColor` BGR→GRAY) quanto no canal de saturação (HSV), corrigindo bordas claras, aplicando operações morfológicas (`MORPH_CLOSE` e `MORPH_OPEN`) e preenchendo buracos. As duas máscaras são unidas com `cv2.bitwise_or` e refinadas com `cv2.grabCut` em resolução reduzida (até `600px`); se a área passar de `25%` da imagem, o GrabCut é refeito usando apenas a máscara de cinza.<br>
- **Recebe:** Imagem original colorida (BGR).<br>
- **Produz:** Máscara binária das regiões candidatas a moedas.<br>

2. **Estimativa de raio e separação com Watershed**<br>
- **Finalidade:** Estimar o raio típico das moedas e separar as que estiverem encostadas.<br>
- **Técnica:** Calcula a transformada de distância (`cv2.distanceTransform` com `DIST_L2`) e estima a mediana do raio em componentes conexos mais redondos. Em seguida, usa os núcleos centrais com distância a partir de `0.50 * raio` como marcadores iniciais e aplica `skimage.segmentation.watershed` sobre `-dist` para separar cada moeda.<br>
- **Recebe:** Máscara binária da segmentação inicial.<br>
- **Produz:** Mapa de marcadores com as regiões separadas.<br>

3. **Revisão com Hough e filtragem**<br>
- **Finalidade:** Corrigir regiões irregulares ou encostadas e descartar falsos positivos.<br>
- **Técnica:** Busca círculos com `cv2.HoughCircles` dentro da máscara do Watershed e remove sobreposições. Regiões com circularidade abaixo de `0.75` são descartadas se não tiverem centros de Hough, mantidas se tiverem um centro, ou divididas pelo centro mais próximo se tiverem dois ou mais. Depois, filtra por área relativa à área esperada ($\pi \cdot r^2$) e circularidade mínima (`0.50`), ordenando as moedas por linha e coluna.<br>
- **Recebe:** Mapa de marcadores do Watershed e imagem em escala de cinza.<br>
- **Produz:** Lista das moedas válidas (posição, raio estimado e máscara individual) e máscara final.<br>

4. **Recorte e padronização (`128x128`)**<br>
- **Finalidade:** Isolar cada moeda com fundo preto e padronizar o tamanho para a rede neural.<br>
- **Técnica:** Cria uma janela quadrada centrada na moeda (`2 * r * 1.15`), zera os pixels fora da máscara da moeda e de um círculo de raio `1.05 * r` para deixar o fundo preto e redimensiona para `128x128` (`cv2.resize` com `INTER_AREA`), convertendo de BGR para RGB e `float32` na etapa de classificação.<br>
- **Recebe:** Imagem original, máscara final e dados de posição e raio das moedas.<br>
- **Produz:** Recortes `128x128` prontos para o modelo.<br>

5. **Classificação**<br>
- **Finalidade:** Identificar o valor nominal de cada moeda a partir da face da coroa.<br>
- **Técnica:** Rede Neural Convolucional (Keras) carregada uma única vez pelo `Classificador` (`modelo.keras` e `classes.json`), que infere a classe em lote e aceita apenas predições acima do limiar de confiança (`0.80`), convertendo o rótulo em valor monetário por `VALOR_POR_ROTULO`.<br>
- **Recebe:** Recortes `128x128` das moedas.<br>
- **Produz:** Rótulo, confiança e valor de cada moeda.<br>

6. **Somatório e saída**<br>
- **Finalidade:** Calcular o valor total e salvar a imagem anotada, a máscara e os recortes.<br>
- **Técnica:** Soma os valores das moedas identificadas via `somar_parcial` (indicando quando há moedas incertas abaixo do limiar) e salva `mascara.png`, `anotada.png` e os recortes individuais.<br>
- **Recebe:** Lista de moedas classificadas, imagem original e máscara final.<br>
- **Produz:** Valor total em reais (R$), imagem anotada e arquivos salvos.<br>


## 6. Justificativa das decisões e parâmetros

- **Pré-processamento e segmentação (`Otsu` + `GrabCut`):** O filtro de mediana e o kernel elíptico (`K = 7`) limpam ruídos do fundo e os desenhos internos sem deformar a borda redonda das moedas. O limiar de Otsu roda tanto em tons de cinza (melhor para moedas prateadas) quanto no canal de saturação HSV (melhor para moedas douradas ou de cobre), juntando as duas máscaras com `bitwise_or`. Depois, o `GrabCut` melhora o contorno numa imagem reduzida (`600 px` e `5` iterações) para não deixar o código lento. Se a máscara ocupar mais de `25%` da foto (`FRACAO_VAZAMENTO`), o sistema entende que o fundo texturizado vazou e passa a usar só a máscara em tons de cinza.
- **Separação e filtragem (`Watershed` + `Hough`):** O tamanho médio das moedas é calculado pela mediana da transformada de distância apenas nas regiões que já ficaram redondas (`circularidade >= 0.70`), evitando erros causados por moedas de tamanhos diferentes. No `Watershed`, marcar só o miolo das moedas (`0.50 * raio`, via `FRACAO_SEMENTE`) ajuda a separar moedas encostadas sem partir uma moeda ao meio. Depois, regiões tortas (`circularidade < 0.75`) são checadas com `HoughCircles` (ajustado ao raio estimado): se não houver círculo dentro, a região é descartada como ruído; se houver dois ou mais centros, ela é dividida pelo centro mais perto. Por fim, ficam apenas regiões com circularidade de pelo menos `0.50` e área entre `0.35` e `2.6` vezes a área esperada, faixa que cobre da moeda de 1 centavo até a de R$ 1,00.
- **Recorte e classificação (`MobileNetV2`):** Cada moeda ganha um recorte quadrado `128x128` com fundo preto (`raio * 1.05`) para que pedaços de moedas vizinhas não confundam a rede. Escolhemos a `MobileNetV2` (pesos ImageNet) congelada por ser leve e funcionar bem mesmo com poucas imagens de treino, usando `Dropout(0.3)` e aumento de dados (giro de $360^\circ$, zoom, brilho e contraste) para a rede reconhecer moedas viradas ou com luz diferente. Na hora de classificar, exigir confiança mínima de `0.80` evita somar valores errados quando a rede estiver em dúvida.


## 7. Evolução M1 → M2 → M3 e resposta aos feedbacks

### Evolução do projeto

| Etapa | O que foi feito |
|---|---|
| **M1 (Proposta)** | Definição do problema, coleta das 10 fotos de teste e desenho do pipeline inicial (Otsu, Hough e CNN). |
| **M2 (Protótipo)** | Implementação da segmentação (Otsu + morfologia, com IoU médio de `0,8172` em 4 fotos) e detecção básica com `HoughCircles` fixo (erro médio de `8,1` moedas/foto, sem separar moedas encostadas nem classificar). |
| **M3 (Final)** | Segmentação combinada (`Otsu` cinza/HSV + `GrabCut`), separação de moedas encostadas (`Watershed` + `Hough` adaptativo), recorte `128x128` com fundo preto, classificação com `MobileNetV2` e soma automática do valor. |


## 8. Métricas e comparação

**Dados de teste:** 10 fotos autorais, com 77 moedas e R$ 22,71 no total. Elas não foram usadas no treino.

**Detecção:** a segmentação encontrou as 77 moedas, sem nenhum falso positivo.

**Baseline e comparação controlada:** mantivemos a mesma segmentação, a mesma arquitetura (MobileNetV2 congelada, entrada 128x128) e o mesmo limiar (0,80), e mudamos só os dados de treino.

| Modelo | Dados de treino | Moedas aceitas | Soma (gabarito R$ 22,71) |
|---|---|---|---|
| 1 (baseline) | Kaggle br-coins (cerca de 3.000 imagens) | 21/77 (27%) | R$ 6,70 |
| 2 | Kaggle "Durval" (612) + recortes próprios | 31/77 (40%) | R$ 11,60 |
| 3 | Poucos recortes próprios | 15/77 (19%) | R$ 3,90 |
| 4 (final) | Recortes próprios | 36/77 (47%) | R$ 14,45 |

Com limiar 0,70, o modelo 4 aceita 49 de 77 moedas (64%) e soma R$ 19,35. Sem limiar, 3 das 10 fotos batem o total exato.

**Conclusão:** imagens parecidas com as do teste ajudaram mais do que um volume grande de imagens de outra fonte. O modelo ainda não reconhece a moeda de 5 centavos, que ele confunde com as de 10 e 25, e quase nunca acerta a de 1 centavo, por falta de exemplos.

## 9. Dados e reprodutibilidade

O treino usou 975 recortes 128x128 tirados das nossas fotos (`images/meus_recortes.zip`): 211 de 10 centavos, 209 de 1 real, 204 de 25, 190 de 5, 134 de 50 e 27 de 1 centavo. A divisão foi 80% para treino e 20% para validação. As 10 fotos de teste, com 77 moedas, ficaram fora do treino e foram usadas uma vez só. O treino rodou no Google Colab, com MobileNetV2 congelada, 25 épocas e seed fixa.

Para rodar:
```
pip install -r requirements.txt
python src/main.py --lote images/input --saida images/results --modelo modelo_moedas --limiar 0.70
```

## 10. Exemplos de acerto e erro

- **Acertos:** nas fotos `porCima` (R$ 2,05), `bemPerto` (R$ 1,95) e `real_papel` (R$ 1,00), o sistema bate o total exato. A moeda de 1 real sai certa com confiança alta.
- **Erros:** a moeda de 5 centavos nunca é reconhecida e sai como 10 ou 25. Nas fotos com fundo texturizado, por isso, o total passa do certo (cerca de R$ 6,00 contra R$ 4,32). A de 1 centavo foi prevista uma vez só, com confiança 0,51.
- **Causa provável:** poucas imagens dessas moedas e muita semelhança de cor entre elas.

## 11. Verificações

Rodamos o pipeline nas 10 fotos e conferimos se a quantidade de moedas detectadas batia com a real (77 de 77) e se a soma batia com o total anotado de cada foto. As saídas (`anotada.png`, `mascara.png` e os recortes) estão em `images/results`.

## 12. Limitações e próximos passos

O modelo não reconhece 5 centavos e tem poucos exemplos de 1 centavo. Também falta um gabarito por moeda para calcular a matriz de confusão. Os próximos passos são fotografar mais moedas de 5 e de 1 centavo, rotular moeda por moeda e testar o ajuste fino da rede.

## Contribuições

- **Gabriel:** Código, treinamento do modelo, imagens de teste e treinamento, documentação
- **Diego:** Código e documentação
- **Seiki:** Código e documentação

## Declaração de uso de IA

| Ferramenta | Para quê | O que foi alterado | Como verificamos |
|---|---|---|---|
| Claude | Ajuda a separar as imagens tiradas para treinamento por tipo de moeda | imagens de treinamento | Verificando de forma geral as imagens em cada pasta |
