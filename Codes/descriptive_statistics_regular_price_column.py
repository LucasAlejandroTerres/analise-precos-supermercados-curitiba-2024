import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

# =======================
# 1. CARREGAMENTO DO DATASET
# =======================
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
caminho_arquivo = os.path.join(RAIZ, 'Data', 'Processed', 'CliqueEconomia_TCC_DATASET_PRONTO.csv')
pasta_graficos = os.path.join(RAIZ, 'Results', 'Graphs')
os.makedirs(pasta_graficos, exist_ok=True)

# Carrega o arquivo
df = pd.read_csv(caminho_arquivo, sep=';', encoding='utf-8-sig', low_memory=False)

# =======================
# 2. ESTATÍSTICAS DESCRITIVAS
# =======================
print("=== ESTATÍSTICAS DESCRITIVAS DA VARIÁVEL 'preco_regular' ===")
estatisticas = df['preco_regular'].describe()
print(estatisticas)

# =======================
# 3. PLOTAGEM DO BOXPLOT
# =======================
plt.figure(figsize=(10, 1.5))
sns.boxplot(x=df['preco_regular'], color='skyblue')
plt.title('Boxplot dos Preços Regulares Observados')
plt.xlabel('Preço (R$)')
plt.grid(True, axis='x', linestyle='--', linewidth=0.5)
plt.tight_layout()
caminho_saida = os.path.join(pasta_graficos, 'boxplot_Analise_descritiva_precos.png')
plt.savefig(caminho_saida, dpi=300)
plt.close()
