import os
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_CODES = os.path.join(RAIZ, 'Codes')

SCRIPTS = [
    '01_extract_&_concatenate_data_clique_economia.py',
    '02_dataset_classification_enrichment.py',
    '03_final_analysis_thesis.py',
    'generate_supermarket_ranking_chart.py',
    'create_price_evolution_chart_by_subcategory_per_year.py',
    'descriptive_statistics_regular_price_column.py',
    'verificar_consistencia.py',
]

env = os.environ.copy()
env['PYTHONIOENCODING'] = 'utf-8'

for nome in SCRIPTS:
    script = os.path.join(PASTA_CODES, nome)
    print(f"\n=== Executando {nome} ===")
    subprocess.run([sys.executable, script], check=True, env=env)

print("\nPipeline completo executado com sucesso.")
