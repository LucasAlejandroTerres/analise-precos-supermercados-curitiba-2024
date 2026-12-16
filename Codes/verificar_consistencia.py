import os
import sys
import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pasta_tabelas = os.path.join(RAIZ, 'Results', 'CSV_spreadsheet')


def falhar(msg):
    print(f"ERRO DE CONSISTÊNCIA: {msg}")
    sys.exit(1)


t1 = pd.read_csv(os.path.join(pasta_tabelas, '1_tabela_ranking_bairros.csv'), sep=';', encoding='utf-8-sig')
t2 = pd.read_csv(os.path.join(pasta_tabelas, '2_tabela_ranking_redes.csv'), sep=';', encoding='utf-8-sig')
t3 = pd.read_csv(os.path.join(pasta_tabelas, '3_tabela_matriz_competitividade.csv'), sep=';', encoding='utf-8-sig', index_col=0)
t6 = pd.read_csv(os.path.join(pasta_tabelas, '6_tabela_guia_consumidor.csv'), sep=';', encoding='utf-8-sig')

# Conferência das redes entre tabelas 2 e 3
if t2['rede'].duplicated().any() or t3.index.duplicated().any():
    falhar("Há redes duplicadas nas tabelas 2 ou 3.")

redes_t2 = set(t2['rede'])
redes_t3 = set(t3.index)
if redes_t2 != redes_t3:
    falhar(f"Redes diferentes entre tabelas 2 e 3. Só na 2: {redes_t2 - redes_t3}; só na 3: {redes_t3 - redes_t2}")

# Conferência de situação, células vazias e soma da linha nas tabelas 2 e 3
if not t2['situacao'].isin(['completa', 'incompleta']).all():
    falhar("Tabela 2 possui valores inválidos na coluna 'situacao'.")

completas_t2 = t2[t2['situacao'] == 'completa']
incompletas_t2 = t2[t2['situacao'] == 'incompleta']
if completas_t2.empty:
    falhar("Nenhuma rede com cesta completa na tabela 2.")

for _, linha in t2.iterrows():
    rede = linha['rede']
    custo = linha['indice_custo_cesta_R$']
    situacao = linha['situacao']
    valores_t3 = t3.loc[rede]
    tem_vazio = valores_t3.isna().any()

    if tem_vazio:
        if situacao == 'completa' or pd.notna(custo):
            falhar(f"Rede '{rede}' tem célula vazia na tabela 3, mas está como '{situacao}' com custo {custo}.")
    else:
        if situacao != 'completa' or pd.isna(custo):
            falhar(f"Rede '{rede}' não tem célula vazia na tabela 3, mas está como '{situacao}' com custo {custo}.")
        soma_linha = valores_t3.sum()
        if abs(custo - soma_linha) > 0.005:
            falhar(f"Rede '{rede}': custo ({custo:.2f}) difere da soma da tabela 3 ({soma_linha:.2f}).")

# Conferência de situação x custo vazio na tabela 1
if not t1['situacao'].isin(['completa', 'incompleta']).all():
    falhar("Tabela 1 possui valores inválidos na coluna 'situacao'.")

t1_comp_vazio = t1[(t1['situacao'] == 'completa') & (t1['indice_custo_cesta_R$'].isna())]
t1_incomp_preenchido = t1[(t1['situacao'] == 'incompleta') & (t1['indice_custo_cesta_R$'].notna())]
if not t1_comp_vazio.empty:
    falhar(f"Tabela 1 tem bairros completos com custo vazio: {t1_comp_vazio['bairro'].tolist()}")
if not t1_incomp_preenchido.empty:
    falhar(f"Tabela 1 tem bairros incompletos com custo preenchido: {t1_incomp_preenchido['bairro'].tolist()}")

# Conferência da tabela 6: custo preenchido se e só se redes_comparadas > 0
custo_preenchido = t6['custo_minimo_cesta_R$'].notna()
tem_redes = t6['redes_comparadas'] > 0
incons_t6 = t6[custo_preenchido != tem_redes]
if not incons_t6.empty:
    falhar(f"Tabela 6 com inconsistência entre custo e redes_comparadas: {incons_t6['bairro'].tolist()}")

print(f"OK: {len(completas_t2)} redes completas e {len(incompletas_t2)} redes incompletas.")
