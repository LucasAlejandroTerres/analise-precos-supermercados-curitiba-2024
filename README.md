# Preços de supermercado em Curitiba, 2024

[English](#english)

A Prefeitura de Curitiba publica no Clique Economia os preços coletados em supermercados da cidade. Este projeto usa esses dados para responder onde os mesmos produtos custam menos, por rede e por bairro. Começou como meu trabalho de conclusão de curso em Gestão da Informação na UFPR.

São 722.161 preços depois da limpeza, de 47 redes em 42 bairros, coletados em 152 dias de 2024.

## Resultados

- **Max Atacadista, BIG, Atacadão e Assaí são as redes mais baratas**, de 9% a 11% abaixo da mediana da cidade. A diferença entre as quatro é pequena, e a ordem muda de um semestre para o outro.
- **Triunfo é a mais cara**, 12% acima da mediana.
- **A rede barata muda com o que se compra.** O Civis cobra 8% acima da mediana em mercearia e 17% abaixo em hortifrúti, e o Bizzotto tem o mesmo perfil. O Bom Gosto fica 25% abaixo em hortifrúti, mas com só 24 produtos comparados e margem de 15% a 34%.
- **Verduras, legumes e frutas são os produtos em que mais compensa pesquisar.** Arroz e refrigerante são os que menos variam de uma rede para outra.
- **Guaíra e Pinheirinho são os bairros mais baratos.** No Guaíra a única loja pesquisada é um Atacadão. Em Pinheirinho são quatro redes, duas delas entre as mais baratas.

Os mesmos produtos que somam R$ 500 na mediana da cidade sairiam por cerca de R$ 443 no Max Atacadista e R$ 558 no Triunfo.

![Diferença de preço por rede](resultados/redes.png)

O traço é a margem de 95%. Em cinza, as redes que não dá para separar da mediana.

![Diferença de preço por rede e categoria](resultados/redes_por_categoria.png)

Em branco, categorias com menos de 15 produtos comparados. O gráfico por bairro está em [resultados/bairros.png](resultados/bairros.png).

## Como o preço é comparado

1. Para cada produto em cada mês, calculo a mediana do preço entre as redes. Só entram produtos vendidos por pelo menos 5 redes naquele mês.
2. Vejo quantos por cento cada rede cobra acima ou abaixo dessa mediana.
3. Tiro a média geométrica de todos os produtos da rede. Cada produto pesa igual.

Exemplo: se a mediana de um arroz de 5 kg em março é R$ 30 e a rede cobra R$ 27, ela está 10% abaixo naquele produto.

Uma rede ou bairro precisa ter pelo menos 100 produtos comparados. Ficaram de fora Jumbo, Galvão, Zimmer e o bairro Barreirinha. O preço usado é o regular, sem promoção nem clube de fidelidade.

### A métrica do TCC

O TCC usava uma cesta: a soma do preço mediano de cinco categorias (mercearia, hortifrúti, carnes, laticínios e frios, limpeza). O problema é que cada rede tem produtos diferentes na base, e quem cadastra itens menores ou mais simples parece mais barato. O Colatusso era a segunda rede mais barata pela cesta. Comparando os mesmos produtos, ele fica na mediana da cidade.

A cesta continua calculada nas tabelas `cesta_*.csv`, para comparação.

## Tabelas

| Arquivo em `resultados/` | Conteúdo |
|---|---|
| `redes.csv`, `bairros.csv` | Diferença em relação à mediana, margem e número de produtos |
| `redes_por_categoria.csv` | A mesma diferença, separada por categoria |
| `dispersao.csv` | Quanto o preço do mesmo produto varia entre redes, por subcategoria |
| `cesta_redes.csv`, `cesta_bairros.csv` | Cesta do TCC. Fica vazia se alguma categoria tem menos de 30 preços |
| `cesta_mais_barata_por_bairro.csv` | Rede com a menor cesta em cada bairro |

## Como rodar

Testado com Python 3.11. Os dados brutos já estão em `dados/`.

```
pip install -r requirements.txt
python codigo/rodar.py
```

Leva menos de um minuto. `consolidar.py` junta os 172 arquivos diários, `classificar.py` limpa e classifica os produtos, `analisar.py` gera os resultados e `verificar.py` para com erro se a conta não fechar.

## Limites

- **Bairro com uma rede só mede a rede.** Isso acontece em 17 dos 42 bairros. A coluna `redes` de `bairros.csv` mostra quantas são.
- **O bairro de 12 lojas foi corrigido.** A base publica o bairro errado para algumas, como um Festval da Rua Mateus Leme que aparece no Novo Mundo e fica no São Lourenço. Conferi os 103 endereços no CEP dos Correios e, quando não batiam, no OpenStreetMap. A coluna `fonte` de `dados/enderecos_bairros.csv` diz de onde veio cada um. O Supermercado Estrela está sem número na base e ficou no Alto Boqueirão pelo nome da rua.
- **Todo produto pesa igual**, então o resultado não representa o gasto de uma família.
- **A classificação dos produtos é por palavra-chave** e pode ter erros. Ela afeta a dispersão, a cesta e a comparação por categoria, mas não o ranking geral de redes e bairros.
- **Itens marcados como "( + ) BARATO" ficam fora da comparação**, porque são a marca mais barata de cada loja e mudam de uma rede para outra.

## Versões

A versão entregue à UFPR em julho de 2025 está na tag [`tcc-ufpr-2025`](https://github.com/LucasAlejandroTerres/analise-precos-supermercados-curitiba-2024/tree/tcc-ufpr-2025). Em dezembro de 2026 refiz tudo a partir dos dados brutos. As tabelas antigas vinham de execuções diferentes, e redes sem dados em alguma categoria apareciam como as mais baratas. Por isso os números daqui não são os do TCC, e os bairros passaram de 40 para 42. A ligação entre loja e bairro e parte das correções de classificação se perderam e foram refeitas.

## Autor

Lucas Alejandro Terres, [LinkedIn](https://www.linkedin.com/in/lucasalejandroterres/), lucasalejandroterres@gmail.com

---

<a id="english"></a>

## English

Which supermarkets and neighborhoods in Curitiba, Brazil, charge less for the same products? This project uses 722,161 prices published by the city in 2024, covering 47 chains and 42 neighborhoods. It started as my undergraduate thesis at UFPR.

For each product and month, I take the median price across chains and measure how far each chain is from it, in percent. The result is the geometric mean over all products of the chain.

Max Atacadista, BIG, Atacadão and Assaí are the cheapest chains, 9% to 11% below the city median. Triunfo is the most expensive, 12% above. The cheapest chain depends on what you buy: Civis is 8% above the median for groceries and 17% below for produce. In 17 neighborhoods only one chain was surveyed, so the neighborhood result is really that chain's result.

To run it: `pip install -r requirements.txt`, then `python codigo/rodar.py`. The thesis version is in the tag [`tcc-ufpr-2025`](https://github.com/LucasAlejandroTerres/analise-precos-supermercados-curitiba-2024/tree/tcc-ufpr-2025).
