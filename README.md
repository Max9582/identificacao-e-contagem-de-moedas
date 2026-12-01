# Identificação e Contagem de Moedas

**Disciplina:** Processamento de Imagens

**Professor:** Marcelo Lopes

## Integrantes
- Gabriel Maximiano dos Santos
- Diego Augusto Carvalho
- Seiki Takao Iizuka

---

## Resumo do Projeto

### Problema investigado
&emsp; A identificação e contagem manual de moedas em estabelecimentos comerciais, trocos ou por quaisquer outros motivos pode se tornar um atividade repetitiva e maçante, ainda mais quando estamos lidando com um grande volumes de moedas e não temos a nossa disposição um contator digital.

### Contexto de Aplicação
&emsp; Essa solução é destinada principalmente a pequenos comerciantes, mas também pode ser utilizada em casa, caso seja necessário contar uma grande quantidade de moedas.

### Objetivo Geral
&emsp; Desenvolver um sistema computacional capaz de segmentar, identificar o valor nominal e contabilizar moedas em imagens digitais, informando o somatório dos valores.

### Visão da Solução Proposta
&emsp; Inicialmente, a imagem passará por um pré-processamento utilizando a biblioteca OpenCV. Em seguida, um modelo de detecção e classificação desenvolvido com o TensorFlow será responsável por classificar o valor nominal de cada moeda. Por fim, o sistema realizará o somatório dos valores, retornando o montante final.

---

## Conjunto de Imagens

### 1. Imagens para Treinamento
* **Origem:** [meus_recortes.zip](images/meus_recortes.zip)
* **Licença:** *São imagens autorais*.
* **Quantidade:** 975 imagens em formato `.jpg`.
* **Características:** Contém recortes de imagens destacando moedas do real, separadas pelos seus valores.

### 2. Imagens para Teste
* **Origem:** Fotos autorais capturadas pelos integrantes do grupo, disponíveis na pasta `/images/input`.
* **Quantidade:** 10 imagens.
* **Variabilidade:** As fotos foram tiradas variando:
  * **Fundo:** Superfícies lisas e texturizadas.
  * **Disposição:** Moedas em conjunto, isoladas, próximas e separadas.

---

## Estágio Atual

**Estágio Atual:** M3: Foi implementada uma versão aprimorada da segmentação por limiarização e operações morfológicas, além de um modelo de rede neural treinado para realizar a classificação das moedas e o cálculo do valor total. A segmentação teve uma melhoria significativa comparado à etapa anterior. Entretanto, o processo de classificação ainda apresenta algumas limitações, principalmente na identificação de determinadas moedas, indicando a necessidade de novos ajustes e aprimoramentos no modelo.

---

## Organização do Repositório

```text
identificacao-e-contagem-de-moedas/
├── README.md               # Este arquivo
├── docs/
│   ├── relatorio_final.md  # Relatório final M3
│   ├── relatorio_m2.md     # Relatório da M2
│   └── proposta.md         # Documento detalhado da proposta M1
├── images/
│   ├── input/              # Imagens de input
│   ├── results/            # Imagens de output
│   └── segmentacaoManual/  # Máscaras de referência
├── modelo_moedas/
├── src/                    # Implementação do código em Python
├── requirements.txt        # Dependências do protótipo
├── LICENSE                 # GNU General Public License v3.0
└── .gitignore
```

## Tecnologias
* **Linguagem:** Python
* **Protótipo atual:** OpenCV para segmentação e detecção de círculos, e TensorFlow e Keras para classificação das moedas na M3.

## Instalação e execução

Na raiz do repositório, instale as dependências:

```bash
python -m pip install -r requirements.txt
pip install tensorflow
pip install numpy
python -m pip install -U scikit-image
```

Exemplo de execução do código; o resultado será salvo em: `images/results/`:

```bash
python src/main.py --lote images/input --saida images/results --modelo modelo_moedas --limiar 0.80
```

## Instruções dos experimentos realizados

- **Testes de Identificação, Classificação e Contagem das moedas**

``` Bash
python src/main.py --lote images/input --saida images/results --modelo modelo_moedas --limiar 0.80
```

## Vídeos de apresentação
* M1: <https://youtu.be/GODjVWywVVA>
* M2: <https://youtu.be/zBfGYe14Wcs>
* M3: <https://youtu.be/yr-aW36x1as>

## Documentação adicional 
- Proposta do Projeto, disponível na pasta `/docs`
- Relatório da M2, disponível em `/docs/relatorio_m2.md`
- Documentação detalhada dos parâmetros utilizados nos experimentos, disponível em `/docs/teste_parametros.md`
- Referências manuais das imagens de input em `/images/input/README.md`
- Relatório final do projeto, disponível em `/docs/relatorio_final.md`
