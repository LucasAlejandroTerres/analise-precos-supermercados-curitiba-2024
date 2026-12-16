<a id="portuguese"></a>

# Onde é mais barato comprar em Curitiba: preços do varejo por bairro em 2024

[English version](#english)

Trabalho de conclusão do curso de Gestão da Informação da UFPR. Usa os preços que a Prefeitura de Curitiba publica no Clique Economia para comparar bairros, redes de supermercado e categorias de produto ao longo de 2024.

A base tem 722.161 preços depois da limpeza, de 47 redes em 40 bairros, coletados em 152 dias entre 02/01 e 17/12/2024.

## Resultados

A "cesta" é um índice: a soma do preço mediano de cinco categorias (mercearia, hortifrúti, carnes, laticínios e frios, limpeza e utilidades). Não é o valor de uma compra.

| Pergunta | Resultado |
|---|---|
| Rede mais barata | BIG (R$ 41,93), depois Colatusso (R$ 43,23) e Atacadão (R$ 44,16) |
| Rede mais cara | Europa (R$ 68,06) |
| Bairro mais barato | Capão Raso (R$ 40,05) |
| Bairro mais caro | Jardim das Américas (R$ 64,35) |
| Categorias com maior dispersão de preço | Bebidas alcoólicas, óleo e azeite, leite |

![Ranking de bairros](Results/Graphs/1_grafico_ranking_bairros.png)

![Matriz de preços por rede e categoria](Results/Graphs/3_grafico_matriz_competitividade_redes_macrocategoria.png)

![Rede mais barata por bairro](Results/Graphs/Ranking_RedesMaisBaratas_Bairro.png)

Todas as tabelas e gráficos estão em [Results](Results/).

## Como rodar

Os dados brutos já estão no repositório, em `Data/Raw_data`. Testado com Python 3.11.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python Codes/rodar_tudo.py
```

No Linux ou no Mac, ative o ambiente com `source .venv/bin/activate`. O processo gera cerca de 480 MB de arquivos intermediários em `Data/Processed`, que fica fora do Git.

| Etapa | Script |
|---|---|
| Junta os 172 arquivos diários | `01_extract_&_concatenate_data_clique_economia.py` |
| Limpa, liga cada loja ao bairro e classifica os produtos | `02_dataset_classification_enrichment.py` |
| Gera as tabelas e os gráficos | `03_final_analysis_thesis.py` e os scripts de gráfico |
| Confere se o ranking de redes bate com a matriz de preços | `verificar_consistencia.py` |

A última etapa interrompe a execução com erro se alguma tabela divergir.

## O que mudou em relação à versão entregue à UFPR

A versão entregue em julho de 2025 está guardada na tag [`tcc-ufpr-2025`](https://github.com/LucasAlejandroTerres/analise-precos-supermercados-curitiba-2024/tree/tcc-ufpr-2025). Em dezembro de 2026 as tabelas foram refeitas a partir dos dados brutos, pelos motivos abaixo.

- **Ranking e matriz não batiam.** Os valores divergiam em 42 das 47 redes, porque as tabelas vieram de execuções diferentes. Agora o ranking é calculado a partir da própria matriz.
- **Cesta incompleta parecia barata.** A soma ignorava categoria sem dados. O Supermercado Galvão aparecia com R$ 23,16 e a Barreirinha com R$ 33,94. Agora cada categoria precisa de pelo menos 30 preços, porque abaixo disso poucos produtos mudam muito a mediana. Quem não atinge o mínimo aparece como incompleto e sem valor: 5 redes (Gigante, Jumbo, Super GS, Galvão e Zimmer) e 2 bairros (Barreirinha e Cabral).
- **O script de classificação não rodava.** Um nome de variável estava errado e ele dependia de uma planilha de correções manuais que se perdeu. As correções foram reescritas no dicionário do script 02, com base nas descrições dos produtos e nas tabelas antigas. Sem elas, café a vácuo era classificado como carne bovina.
- **A tabela que ligava loja e bairro se perdeu.** Foi refeita em [`Data/enderecos_bairros.csv`](Data/enderecos_bairros.csv), com a fonte de cada linha.
- **Saíram arquivos sem script que os gerasse** e um zip de dados que estava vazio. Todos continuam na tag.

Conclusões que mudaram:

| | Versão da UFPR | Versão atual |
|---|---|---|
| Rede mais barata | Galvão na tabela, BIG no gráfico (que excluía Galvão e Super GS) | BIG |
| Bairro mais barato | Barreirinha | Capão Raso |
| Rede mais barata por bairro | | Mudou em 10 dos 40 bairros, 2 deles por falta de cesta completa |
| Três categorias com maior dispersão | Bebidas alcoólicas, fermento e misturas, óleo e azeite | Bebidas alcoólicas, óleo e azeite, leite |

## Limites dos dados

- **Os produtos não são os mesmos em todas as redes.** O índice compara medianas de categoria, então uma rede que cadastra itens ou embalagens menores parece mais barata.
- **O período também varia.** A base não cobre todos os dias do ano, e algumas redes têm poucas coletas: 22 dias no Bom Gosto, 27 no BIG e 33 no Colatusso, contra 120 no Atacadão.
- **Em 16 bairros só uma rede tem cesta completa.** Nesses casos a "mais barata" é a única comparada. A coluna `redes_comparadas` da tabela 6 mostra quantas são.
- **Quatro lojas podem estar no bairro errado.** O bairro segue o endereço publicado em 2024 ou, no Atacadão, as tabelas do TCC. Outros registros da prefeitura apontam São Lourenço para o Festval da Rua Mateus Leme, Hauer para o Festval da Ney Braga e São Braz ou Santa Felicidade para o Muffato e o Atacadão da Toaldo Túlio. Com São Lourenço, Hauer e São Braz, seriam 42 bairros, e o mais caro passaria a ser São Lourenço. O mais barato não mudaria.
- **Uma loja tem endereço incompleto.** O Supermercado Estrela foi colocado no Alto Boqueirão pelo nome da rua.
- **A classificação é por palavra-chave.** Sobraram 790 preços sem categoria, e pode haver outros erros.
- **Dispersão não é oscilação no tempo.** O coeficiente de variação da tabela 4 mede a diferença entre os produtos de uma categoria. Leite aparece alto porque junta leite líquido e em pó.

## Autor

Lucas Alejandro Terres. [LinkedIn](https://www.linkedin.com/in/lucasalejandroterres/), lucasalejandroterres@gmail.com

---

<a id="english"></a>

# Where groceries are cheaper in Curitiba: retail prices by neighborhood in 2024

[Versão em português](#portuguese)

Undergraduate thesis in Information Management at UFPR. It uses the prices published by the City of Curitiba (Clique Economia) to compare neighborhoods, supermarket chains and product categories in 2024. After cleaning, the data has 722,161 prices from 47 chains in 40 neighborhoods.

The "basket" is an index: the sum of the median price of five categories. It is not the cost of an actual purchase. BIG is the cheapest chain (R$ 41.93) and Europa the most expensive (R$ 68.06). Capão Raso is the cheapest neighborhood (R$ 40.05) and Jardim das Américas the most expensive (R$ 64.35).

**How to run:** create a virtual environment, run `pip install -r requirements.txt` and then `python Codes/rodar_tudo.py`. The raw data is already in the repository. The last step fails if the chain ranking and the price matrix disagree.

**Changes since the thesis:** the version delivered to UFPR in July 2025 is kept in the tag [`tcc-ufpr-2025`](https://github.com/LucasAlejandroTerres/analise-precos-supermercados-curitiba-2024/tree/tcc-ufpr-2025). In December 2026 all tables were rebuilt from the raw data, because the ranking and the matrix came from different runs. Chains and neighborhoods with fewer than 30 prices in any category are now marked as incomplete and left out of the ranking. The product corrections and the store-to-neighborhood table had been lost and were rebuilt.

**Limits:** products and collection dates differ between chains, 16 neighborhoods have only one chain with a complete basket, and four stores may be assigned to the wrong neighborhood. The Portuguese section has the details.
