import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys

#======================================================================
# --- 1. CONFIGURAÇÃO E CARREGAMENTO ---
#======================================================================
print("Iniciando Script de Análise Final e Detalhada para o TCC...")

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# --- Caminho do Dataset Final ---
caminho_dataset_pronto = os.path.join(RAIZ, 'Data', 'Processed', 'CliqueEconomia_TCC_DATASET_PRONTO.csv')

# --- Define os caminhos para salvar tabelas e gráficos ---
pasta_tabelas = os.path.join(RAIZ, 'Results', 'CSV_spreadsheet')
pasta_graficos = os.path.join(RAIZ, 'Results', 'Graphs')
os.makedirs(pasta_tabelas, exist_ok=True)
os.makedirs(pasta_graficos, exist_ok=True)
print(f"Tabelas serão salvas em: '{pasta_tabelas}'")
print(f"Gráficos serão salvos em: '{pasta_graficos}'")

# --- Definições ---
CESTA_ESSENCIAL = [
    'MERCEARIA', 'HORTIFRUTI', 'CARNES', 
    'LATICINIOS_E_FRIOS', 'LIMPEZA_E_UTILIDADES'
]
MIN_REGISTROS = 30 # abaixo de 30 preços a mediana muda demais com poucos produtos
# Lista de subcategorias chave para a nova análise detalhada
SUBCATEGORIAS_CHAVE = [
    'LEITE', 'ARROZ', 'FEIJAO', 'CARNE_BOVINA', 'AVES', 'PAES', 'OVOS', 'FRUTAS', 'LEGUMES_E_VERDURAS'
]

def calcular_cesta(df_cesta, chaves):
    chaves_lista = [chaves] if isinstance(chaves, str) else list(chaves)
    grupos = df_cesta.groupby(chaves_lista + ['categoria_n1'])['preco_regular']
    matriz = grupos.median().unstack().reindex(columns=CESTA_ESSENCIAL)
    contagem = grupos.count().unstack(fill_value=0).reindex(columns=CESTA_ESSENCIAL, fill_value=0)
    matriz = matriz.where(contagem >= MIN_REGISTROS).round(2)
    return matriz, contagem

# --- Carregamento dos Dados ---
try:
    df = pd.read_csv(caminho_dataset_pronto, delimiter=';', encoding='utf-8-sig', low_memory=False)
    df['data_pesquisa'] = pd.to_datetime(df['data_pesquisa'], errors='coerce')
    df.dropna(subset=['data_pesquisa'], inplace=True)
    print(f"Dataset com {len(df)} linhas carregado e datas validadas com sucesso.")
    
except FileNotFoundError:
    print(f"ERRO CRÍTICO: Arquivo '{caminho_dataset_pronto}' não encontrado.")
    sys.exit(1)

df_cesta = df[df['categoria_n1'].isin(CESTA_ESSENCIAL)].copy()

#======================================================================
# --- TEMAS 1, 2, 3 e 4: ANÁLISES MACRO (GERA ARQUIVOS 1-6) ---
#======================================================================
print("\nGerando Insights Macro (Temas 1 a 4)...")

# TEMA 1: Análise Geográfica por Bairro
print(" -> Gerando Análise Geográfica por Bairro...")
matriz_bairro, contagem_bairro = calcular_cesta(df_cesta, 'bairro')
custo_cesta_bairro = matriz_bairro.sum(axis=1, min_count=len(CESTA_ESSENCIAL)).round(2)
cats_faltantes_bairro = contagem_bairro.apply(
    lambda linha: ', '.join([cat for cat in CESTA_ESSENCIAL if linha[cat] < MIN_REGISTROS]),
    axis=1
)
tabela_ranking_bairros = pd.DataFrame({
    'bairro': matriz_bairro.index,
    'indice_custo_cesta_R$': custo_cesta_bairro.values,
    'situacao': custo_cesta_bairro.notna().map({True: 'completa', False: 'incompleta'}).values,
    'categorias_com_poucos_dados': cats_faltantes_bairro.values
}).sort_values(by='indice_custo_cesta_R$', ascending=False, na_position='last', kind='mergesort')
tabela_ranking_bairros.to_csv(os.path.join(pasta_tabelas, '1_tabela_ranking_bairros.csv'), index=False, sep=';', encoding='utf-8-sig')

bairros_completos = tabela_ranking_bairros[tabela_ranking_bairros['situacao'] == 'completa']
top_10_caros = bairros_completos.head(10).sort_values(by='indice_custo_cesta_R$')
top_10_baratos = bairros_completos.tail(10).sort_values(by='indice_custo_cesta_R$')
bairros_plot = pd.concat([top_10_baratos, top_10_caros])
plt.style.use('seaborn-v0_8-whitegrid')
fig, ax = plt.subplots(figsize=(12, 10))
colors = ['#5cb85c'] * len(top_10_baratos) + ['#d9534f'] * len(top_10_caros)
bars = ax.barh(bairros_plot['bairro'], bairros_plot['indice_custo_cesta_R$'], color=colors)
ax.set_title('Ranking de Bairros por Custo da Cesta Essencial\n(10 mais caros e 10 mais baratos, apenas cestas completas)', fontsize=16, pad=20)
ax.set_xlabel('Índice de Custo da Cesta (R$)', fontsize=12)
ax.set_ylabel('Bairro', fontsize=12)
ax.bar_label(bars, fmt='R$ %.2f', padding=3, fontsize=10)
ax.set_xlim(right=bairros_plot['indice_custo_cesta_R$'].max() * 1.12)
plt.tight_layout()
plt.savefig(os.path.join(pasta_graficos, '1_grafico_ranking_bairros.png'), dpi=300)
plt.close()

# TEMA 2: Análise Competitiva entre Redes
print(" -> Gerando Análise Competitiva entre Redes...")
matriz_rede, contagem_rede = calcular_cesta(df_cesta, 'rede')
custo_cesta_rede = matriz_rede.sum(axis=1, min_count=len(CESTA_ESSENCIAL)).round(2)
cats_faltantes_rede = contagem_rede.apply(
    lambda linha: ', '.join([cat for cat in CESTA_ESSENCIAL if linha[cat] < MIN_REGISTROS]),
    axis=1
)
tabela_ranking_redes = pd.DataFrame({
    'rede': matriz_rede.index,
    'indice_custo_cesta_R$': custo_cesta_rede.values,
    'situacao': custo_cesta_rede.notna().map({True: 'completa', False: 'incompleta'}).values,
    'categorias_com_poucos_dados': cats_faltantes_rede.values
}).sort_values(by='indice_custo_cesta_R$', ascending=False, na_position='last', kind='mergesort')
tabela_ranking_redes.to_csv(os.path.join(pasta_tabelas, '2_tabela_ranking_redes.csv'), index=False, sep=';', encoding='utf-8-sig')
matriz_competitividade = matriz_rede
matriz_competitividade.to_csv(os.path.join(pasta_tabelas, '3_tabela_matriz_competitividade.csv'), sep=';', encoding='utf-8-sig')
fig, ax = plt.subplots(figsize=(14, 12))
ax.set_facecolor('white')
sns.heatmap(
    matriz_competitividade,
    annot=True,
    fmt=".2f",
    cmap="viridis_r",
    linewidths=.5,
    linecolor='lightgray',
    mask=matriz_competitividade.isna(),
    ax=ax
)
ax.set_title('Matriz de Competitividade: Preço Mediano por Rede e Macro Categoria', fontsize=16, pad=20)
ax.set_xlabel('Macro Categoria', fontsize=12)
ax.set_ylabel('Rede de Supermercado', fontsize=12)
plt.xticks(rotation=45, ha='right')
plt.yticks(rotation=0)
plt.tight_layout()
plt.savefig(os.path.join(pasta_graficos, '3_grafico_matriz_competitividade_redes_macrocategoria.png'), dpi=300)
plt.close()

# TEMA 3: Análise Temporal e de Dispersão
print(" -> Gerando Análise Temporal e de Dispersão...")
# O coeficiente de variação mede a diferença de preços entre produtos, não oscilação no tempo.
stats_preco_categoria = df.groupby('categoria_n2')['preco_regular'].agg(['mean', 'std']).dropna()
stats_preco_categoria['coef_variacao_%'] = (stats_preco_categoria['std'] / stats_preco_categoria['mean']) * 100
tabela_volatilidade = stats_preco_categoria.sort_values(by='coef_variacao_%', ascending=False)
tabela_volatilidade.round(2).to_csv(os.path.join(pasta_tabelas, '4_tabela_ranking_volatilidade.csv'), sep=';', encoding='utf-8-sig')
top_20_volateis = tabela_volatilidade.head(20).sort_values(by='coef_variacao_%')
fig, ax = plt.subplots(figsize=(12, 10))
ax.barh(top_20_volateis.index, top_20_volateis['coef_variacao_%'], color='skyblue')
ax.set_title('Top 20 Categorias com Maior Dispersão de Preços', fontsize=16, pad=20)
ax.set_xlabel('Coeficiente de Variação (%)', fontsize=12)
ax.set_ylabel('Subcategoria (Nível 2)', fontsize=12)
plt.tight_layout()
plt.savefig(os.path.join(pasta_graficos, '4_grafico_volatilidade.png'), dpi=300)
plt.close()

# --- ALTERAÇÃO AQUI: Lógica para plotar a evolução de cada categoria ---
df['mes'] = df['data_pesquisa'].dt.to_period('M')
# Calcula o preço mediano de cada categoria para cada mês
preco_evolucao_categoria = df.groupby(['mes', 'categoria_n1'])['preco_regular'].median().unstack()

# Salva a tabela detalhada
tabela_evolucao_detalhada = preco_evolucao_categoria.round(2)
tabela_evolucao_detalhada.index = tabela_evolucao_detalhada.index.to_timestamp() # Converte o índice para um formato mais legível
tabela_evolucao_detalhada.to_csv(os.path.join(pasta_tabelas, '5_tabela_evolucao_por_categoria.csv'), sep=';', encoding='utf-8-sig')
print(" -> Tabela '5_tabela_evolucao_por_categoria.csv' salva.")

# Gera o novo gráfico de linhas com uma linha para cada categoria
fig, ax = plt.subplots(figsize=(16, 9))
preco_evolucao_categoria.plot(ax=ax, marker='o', linestyle='-')

ax.set_title('Evolução do Preço Mediano por Categoria ao Longo de 2024', fontsize=18, pad=20)
ax.set_xlabel('Mês', fontsize=14)
ax.set_ylabel('Preço Mediano (R$)', fontsize=14)
ax.grid(True, which='both', linestyle='--', linewidth=0.5)
ax.legend(title='Macro Categoria', bbox_to_anchor=(1.02, 1), loc='upper left')
plt.xticks(rotation=45)
plt.tight_layout(rect=[0, 0, 0.85, 1])
plt.savefig(os.path.join(pasta_graficos, '5_grafico_evolucao_categorias.png'), dpi=300)
print(" -> Gráfico '5_grafico_evolucao_categorias.png' (detalhado por categoria) salvo.")
plt.close()
# --- FIM DA ALTERAÇÃO ---


# TEMA 4: Síntese para o Consumidor
print(" -> Gerando Guia do Consumidor Inteligente...")
matriz_br, _ = calcular_cesta(df_cesta, ['bairro', 'rede'])
custo_cesta_bairro_rede = matriz_br.sum(axis=1, min_count=len(CESTA_ESSENCIAL)).round(2)
custo_df = custo_cesta_bairro_rede.reset_index(name='custo_cesta')
custo_completas = custo_df.dropna(subset=['custo_cesta']).sort_values(by=['bairro', 'custo_cesta', 'rede'])

todos_bairros = sorted(df['bairro'].dropna().unique())
linhas_guia = []
for bairro in todos_bairros:
    sub = custo_completas[custo_completas['bairro'] == bairro]
    if not sub.empty:
        melhor = sub.iloc[0]
        linhas_guia.append({
            'bairro': bairro,
            'rede_mais_barata': melhor['rede'],
            'custo_minimo_cesta_R$': round(float(melhor['custo_cesta']), 2),
            'redes_comparadas': int(len(sub))
        })
    else:
        linhas_guia.append({
            'bairro': bairro,
            'rede_mais_barata': 'SEM CESTA COMPLETA',
            'custo_minimo_cesta_R$': float('nan'),
            'redes_comparadas': 0
        })

tabela_guia_consumidor = pd.DataFrame(linhas_guia)
tabela_guia_consumidor.to_csv(os.path.join(pasta_tabelas, '6_tabela_guia_consumidor.csv'), index=False, sep=';', encoding='utf-8-sig')

# Gera a tabela visual do Guia do Consumidor (Ranking_RedesMaisBaratas_Bairro.png)
colunas_tabela = ['Bairro', 'Rede mais barata', 'Custo da cesta (R$)', 'Redes comparadas']
dados_tabela = []
for _, linha in tabela_guia_consumidor.iterrows():
    custo_str = f"R$ {linha['custo_minimo_cesta_R$']:.2f}" if pd.notna(linha['custo_minimo_cesta_R$']) else ''
    dados_tabela.append([
        str(linha['bairro']),
        str(linha['rede_mais_barata']),
        custo_str,
        str(int(linha['redes_comparadas']))
    ])

altura_fig = max(6, (len(dados_tabela) + 2) * 0.38)
fig, ax = plt.subplots(figsize=(13, altura_fig))
ax.axis('off')
ax.set_title('Rede Mais Barata por Bairro (Cesta Essencial Completa)', fontsize=14, fontweight='bold', pad=12)
tabela_fig = ax.table(
    cellText=dados_tabela,
    colLabels=colunas_tabela,
    colWidths=[0.28, 0.34, 0.20, 0.18],
    loc='upper center',
    cellLoc='left'
)
tabela_fig.auto_set_font_size(False)
tabela_fig.set_fontsize(10)
tabela_fig.scale(1, 1.4)
for (idx_linha, idx_col), celula in tabela_fig.get_celld().items():
    celula.set_edgecolor('#cccccc')
    if idx_linha == 0:
        celula.set_facecolor('black')
        celula.set_text_props(color='white', weight='bold', ha='center')
    else:
        celula.set_facecolor('#f2f2f2' if idx_linha % 2 == 0 else 'white')
        if idx_col in (2, 3):
            celula.set_text_props(ha='center')
plt.tight_layout()
plt.savefig(os.path.join(pasta_graficos, 'Ranking_RedesMaisBaratas_Bairro.png'), dpi=300, bbox_inches='tight')
print(" -> Gráfico 'Ranking_RedesMaisBaratas_Bairro.png' salvo.")
plt.close()

print(" -> Insights Macro (1 a 6) gerados com sucesso.")

#======================================================================
# --- TEMA 5: ANÁLISE DETALHADA POR SUBCATEGORIA (HEATMAPS) ---
#======================================================================
print("\nGerando Insight 5: Heatmaps Detalhados por Subcategoria...")

# Identificar as redes, bairros e subcategorias mais relevantes para focar a análise
top_15_redes = df['rede'].value_counts().nlargest(15).index
top_15_bairros = df['bairro'].value_counts().nlargest(15).index
top_20_subcategorias = df['categoria_n2'].value_counts().nlargest(20).index

# Evolução mensal das top 20 subcategorias e índice base 100 (janeiro = 100)
df_top20_sub = df[df['categoria_n2'].isin(top_20_subcategorias)]
evolucao_subcat = df_top20_sub.groupby(['mes', 'categoria_n2'])['preco_regular'].median().unstack()
evolucao_subcat = evolucao_subcat[top_20_subcategorias].sort_index()
tabela_evolucao_subcat = evolucao_subcat.round(2)
janeiro = pd.Period('2024-01', freq='M')
base_jan = tabela_evolucao_subcat.loc[janeiro] if janeiro in tabela_evolucao_subcat.index else tabela_evolucao_subcat.iloc[0]
tabela_base100 = (tabela_evolucao_subcat.div(base_jan) * 100).round(2)
tabela_evolucao_subcat.index = tabela_evolucao_subcat.index.to_timestamp()
tabela_base100.index = tabela_base100.index.to_timestamp()
tabela_evolucao_subcat.to_csv(os.path.join(pasta_tabelas, 'tabela_evolucao_por_subcategoria.csv'), sep=';', encoding='utf-8-sig')
print(" -> Tabela 'tabela_evolucao_por_subcategoria.csv' salva.")
tabela_base100.to_csv(os.path.join(pasta_tabelas, 'tabela_indice_precos_base100.csv'), sep=';', encoding='utf-8-sig')
print(" -> Tabela 'tabela_indice_precos_base100.csv' salva.")

# Filtrar o DataFrame para conter apenas esses dados mais relevantes
df_filtrado = df[
    df['rede'].isin(top_15_redes) &
    df['bairro'].isin(top_15_bairros) &
    df['categoria_n2'].isin(top_20_subcategorias)
]
print(f" -> Foco da análise: {len(top_15_redes)} principais redes, {len(top_15_bairros)} principais bairros e {len(top_20_subcategorias)} principais subcategorias.")

# --- Heatmap: Rede vs. Subcategoria ---
matriz_rede_subcat = df_filtrado.pivot_table(index='rede', columns='categoria_n2', values='preco_regular', aggfunc='median')
matriz_rede_subcat.round(2).to_csv(os.path.join(pasta_tabelas, '11_tabela_heatmap_rede_vs_subcategoria.csv'), sep=';', encoding='utf-8-sig')
print(" -> Tabela '11_tabela_heatmap_rede_vs_subcategoria.csv' salva.")

fig, ax = plt.subplots(figsize=(22, 14))
sns.heatmap(matriz_rede_subcat, annot=True, fmt=".2f", cmap="YlGnBu", linewidths=.5, ax=ax)
ax.set_title('Heatmap de Preços: Top 15 Redes vs. Top 20 Subcategorias (Preço Mediano)', fontsize=18, pad=20)
ax.set_xlabel('Subcategoria de Produto (Nível 2)', fontsize=14)
ax.set_ylabel('Rede de Supermercado', fontsize=14)
plt.xticks(rotation=45, ha='right')
plt.yticks(rotation=0)
plt.tight_layout()
plt.savefig(os.path.join(pasta_graficos, '11_grafico_heatmap_rede_vs_subcategoria.png'), dpi=300)
print(" -> Gráfico '11_grafico_heatmap_rede_vs_subcategoria.png' salvo.")
plt.close()

# --- Heatmap: Bairro vs. Subcategoria ---
matriz_bairro_subcat = df_filtrado.pivot_table(index='bairro', columns='categoria_n2', values='preco_regular', aggfunc='median')
matriz_bairro_subcat.round(2).to_csv(os.path.join(pasta_tabelas, '12_tabela_heatmap_bairro_vs_subcategoria.csv'), sep=';', encoding='utf-8-sig')
print(" -> Tabela '12_tabela_heatmap_bairro_vs_subcategoria.csv' salva.")

fig, ax = plt.subplots(figsize=(22, 14))
sns.heatmap(matriz_bairro_subcat, annot=True, fmt=".1f", cmap="YlOrRd", linewidths=.5, ax=ax)
ax.set_title('Heatmap de Preços: Top 15 Bairros vs. Top 20 Subcategorias (Preço Mediano)', fontsize=18, pad=20)
ax.set_xlabel('Subcategoria de Produto (Nível 2)', fontsize=14)
ax.set_ylabel('Bairro', fontsize=14)
plt.xticks(rotation=45, ha='right')
plt.yticks(rotation=0)
plt.tight_layout()
plt.savefig(os.path.join(pasta_graficos, '12_grafico_heatmap_bairro_vs_subcategoria.png'), dpi=300)
print(" -> Gráfico '12_grafico_heatmap_bairro_vs_subcategoria.png' salvo.")
plt.close()


#======================================================================
# --- TEMA 6: RANKINGS DETALHADOS POR SUBCATEGORIA (TEXTO) ---
#======================================================================
print("\nGerando Insight 6: Rankings Detalhados por Subcategoria...")

# Prepara as tabelas de preço mediano por subcategoria (usando o df original completo)
preco_mediano_bairro_subcat_full = df.groupby(['bairro', 'categoria_n2'])['preco_regular'].median().unstack()
preco_mediano_rede_subcat_full = df.groupby(['rede', 'categoria_n2'])['preco_regular'].median().unstack()

# Salva as tabelas completas para consulta
preco_mediano_bairro_subcat_full.round(2).to_csv(os.path.join(pasta_tabelas, '7_tabela_detalhada_bairros_por_subcategoria.csv'), sep=';', encoding='utf-8-sig')
print(" -> Tabela '7_tabela_detalhada_bairros_por_subcategoria.csv' salva.")
preco_mediano_rede_subcat_full.round(2).to_csv(os.path.join(pasta_tabelas, '8_tabela_detalhada_redes_por_subcategoria.csv'), sep=';', encoding='utf-8-sig')
print(" -> Tabela '8_tabela_detalhada_redes_por_subcategoria.csv' salva.")


# Gera os rankings para as subcategorias chave e imprime no terminal
for subcategoria in SUBCATEGORIAS_CHAVE:
    print("\n" + "-"*70)
    print(f"--- RANKINGS DETALHADOS PARA A SUBCATEGORIA: {subcategoria} ---")
    print("-"*70)

    # Verifica se a subcategoria existe nos dados antes de tentar acessá-la
    if subcategoria in preco_mediano_bairro_subcat_full.columns and subcategoria in preco_mediano_rede_subcat_full.columns:
        # Ranking de Bairros
        ranking_bairro = preco_mediano_bairro_subcat_full[subcategoria].dropna().sort_values(ascending=False)
        print(f"\n[ Ranking de Bairros para '{subcategoria}' ]")
        print("\nTop 5 Bairros MAIS CAROS:")
        print(ranking_bairro.head(5).round(2).reset_index(name='preco_mediano_R$'))
        print("\nTop 5 Bairros MAIS BARATOS:")
        print(ranking_bairro.tail(5).sort_values().round(2).reset_index(name='preco_mediano_R$'))
        
        # Ranking de Redes
        ranking_rede = preco_mediano_rede_subcat_full[subcategoria].dropna().sort_values(ascending=False)
        print(f"\n[ Ranking de Redes para '{subcategoria}' ]")
        print("\nTop 5 Redes MAIS CARAS:")
        print(ranking_rede.head(5).round(2).reset_index(name='preco_mediano_R$'))
        print("\nTop 5 Redes MAIS BARATAS:")
        print(ranking_rede.tail(5).sort_values().round(2).reset_index(name='preco_mediano_R$'))
    else:
        print(f"AVISO: Não há dados suficientes para gerar rankings para a subcategoria '{subcategoria}'.")


print("\n----------------------------------------------------")
print("✅ ANÁLISE COMPLETA E DETALHADA CONCLUÍDA! ✅")
print(f"Tabelas salvas em '{pasta_tabelas}' e gráficos em '{pasta_graficos}'.")
print("----------------------------------------------------")
