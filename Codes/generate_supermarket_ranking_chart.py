import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os
import sys

#======================================================================
# --- 1. CONFIGURAÇÃO ---
#======================================================================
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Caminho para o arquivo CSV com o ranking das redes
caminho_tabela_redes = os.path.join(RAIZ, 'Results', 'CSV_spreadsheet', '2_tabela_ranking_redes.csv')

# Pasta para salvar o resultado
pasta_resultados = os.path.join(RAIZ, 'Results', 'Graphs')
os.makedirs(pasta_resultados, exist_ok=True)
print(f"O gráfico será salvo na pasta: '{pasta_resultados}'")

#======================================================================
# --- 2. CARREGAMENTO E PREPARAÇÃO DOS DADOS ---
#======================================================================
try:
    # Carrega o arquivo CSV
    df_ranking = pd.read_csv(caminho_tabela_redes, delimiter=';', encoding='utf-8-sig')
    print(f"Tabela de ranking com {len(df_ranking)} redes carregada com sucesso.")

    # Mantém apenas redes com cesta completa
    df_filtrado = df_ranking[df_ranking['situacao'] == 'completa'].copy()
    print(f"Análise será feita com {len(df_filtrado)} redes com cesta completa.")

    # Ordena os dados do mais barato para o mais caro
    df_sorted = df_filtrado.sort_values(by='indice_custo_cesta_R$')

    # Extrai os 10 mais baratos e os 10 mais caros do conjunto de dados JÁ FILTRADO
    top_10_baratos = df_sorted.head(10)
    top_10_caros = df_sorted.tail(10)

    # Concatena os dois grupos em um único DataFrame para o gráfico
    df_plot = pd.concat([top_10_baratos, top_10_caros])

except FileNotFoundError:
    print(f"ERRO CRÍTICO: Arquivo '{caminho_tabela_redes}' não encontrado.")
    sys.exit(1)
except Exception as e:
    print(f"Ocorreu um erro ao processar os dados: {e}")
    sys.exit(1)

#======================================================================
# --- 3. GERAÇÃO DO GRÁFICO ---
#======================================================================
print("Gerando o gráfico de ranking duplo...")

# Define o estilo do gráfico
plt.style.use('seaborn-v0_8-whitegrid')
# Cria a figura e os eixos com um tamanho adequado
fig, ax = plt.subplots(figsize=(14, 12))

# Define as cores: verde para os 10 mais baratos, vermelho para os 10 mais caros
colors = ['#5cb85c'] * len(top_10_baratos) + ['#d9534f'] * len(top_10_caros)

# Cria as barras horizontais
bars = ax.barh(df_plot['rede'], df_plot['indice_custo_cesta_R$'], color=colors)

# Adiciona os valores (rótulos) em cada barra, formatados como moeda
ax.bar_label(bars, fmt='R$ %.2f', padding=5, fontsize=11, color='black')
ax.set_xlim(right=df_plot['indice_custo_cesta_R$'].max() * 1.12)

# Configura os títulos e os eixos em duas linhas para não cortar
ax.set_title(
    'Ranking Duplo das Redes de Supermercado por Custo da Cesta Essencial\n(Top 10 mais baratas e Top 10 mais caras, apenas cestas completas)',
    fontsize=16,
    pad=20,
    fontweight='bold'
)
ax.set_xlabel('Índice de Custo da Cesta (R$)', fontsize=14)
ax.set_ylabel('Rede de Supermercado', fontsize=14)

# Ajusta as margens para garantir que tudo fique visível
plt.tight_layout()

#======================================================================
# --- 4. EXPORTAÇÃO ---
#======================================================================
# Salva o gráfico em formato PNG com alta resolução
caminho_saida = os.path.join(pasta_resultados, 'grafico_ranking_redes_por_icp.png')
plt.savefig(caminho_saida, dpi=300)
print(f"Gráfico salvo com sucesso em: '{caminho_saida}'")
plt.close()