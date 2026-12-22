"""Compara preços entre redes e bairros e grava as tabelas e os gráficos em resultados/."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / 'resultados'

CESTA = ['MERCEARIA', 'HORTIFRUTI', 'CARNES', 'LATICINIOS_E_FRIOS', 'LIMPEZA_E_UTILIDADES']
MIN_PRECOS = 30     # preços por categoria para a cesta
MIN_REDES = 5       # redes vendendo o produto no mês para haver referência
MIN_PRODUTOS = 100  # produtos comparados para entrar no ranking
MIN_PRODUTOS_CATEGORIA = 15


def carregar():
    df = pd.read_csv(RAIZ / 'dados' / 'processados' / 'precos.csv', sep=';', low_memory=False)
    df['mes'] = df['data_pesquisa'].str[:7]
    return df


def mesmo_produto(df):
    """Tira os itens "( + ) BARATO", que são a marca mais barata de cada loja, e
    separa embalagens diferentes que usam o mesmo código."""
    df = df[~df['descricao'].str.contains('BARATO')].copy()
    embalagem = df['descricao'].str.rsplit('-', n=1).str[-1].str.strip()
    df['produto'] = df['id_produto'].astype(str) + ' ' + embalagem
    return df


def referencia(df):
    """Preço de referência de cada produto em cada mês: a mediana entre as redes."""
    por_rede = df.groupby(['produto', 'mes', 'rede'])['preco_regular'].median()
    ref = por_rede.groupby(['produto', 'mes']).agg(['median', 'size'])
    return ref.loc[ref['size'] >= MIN_REDES, 'median'].rename('referencia')


def comparar(df, chave, minimo=MIN_PRODUTOS):
    """Diferença média, em %, entre o preço de cada rede ou bairro e a referência.

    Cada produto pesa igual. A média é geométrica, para que o dobro e a metade do
    preço se anulem. A margem é de 95% e considera a variação entre produtos."""
    precos = df.groupby([chave, 'produto', 'mes'])['preco_regular'].median().reset_index()
    precos = precos.join(referencia(df), on=['produto', 'mes'], how='inner')
    precos['log'] = np.log(precos['preco_regular'] / precos['referencia'])
    por_produto = precos.groupby([chave, 'produto'])['log'].mean()
    r = por_produto.groupby(chave).agg(['mean', 'sem', 'size'])
    tabela = pd.DataFrame({
        'diferenca_%': (np.exp(r['mean']) - 1) * 100,
        'minimo_%': (np.exp(r['mean'] - 1.96 * r['sem']) - 1) * 100,
        'maximo_%': (np.exp(r['mean'] + 1.96 * r['sem']) - 1) * 100,
        'produtos': r['size'],
    }).reindex(sorted(df[chave].unique()))
    tabela['produtos'] = tabela['produtos'].fillna(0).astype(int)
    tabela.loc[tabela['produtos'] < minimo, ['diferenca_%', 'minimo_%', 'maximo_%']] = np.nan
    tabela = tabela.round(1) + 0.0  # evita -0.0
    tabela['produtos'] = tabela['produtos'].astype(int)
    return tabela.rename_axis(chave).sort_values('diferenca_%')


def comparar_categorias(df):
    """Diferença de cada rede em cada categoria, na mesma escala de comparar()."""
    partes = {c: comparar(g, 'rede', MIN_PRODUTOS_CATEGORIA)['diferenca_%'] for c, g in df.groupby('categoria')}
    return pd.DataFrame(partes)[CESTA + ['BEBIDAS']].dropna(how='all').rename_axis('rede')


def cesta(df, chave):
    """Índice do TCC: soma do preço mediano das cinco categorias. Fica vazio se
    alguma categoria tiver menos de MIN_PRECOS preços."""
    grupos = df[df['categoria'].isin(CESTA)].groupby([*np.atleast_1d(chave), 'categoria'])['preco_regular']
    medianas = grupos.median().unstack()[CESTA]
    quantidade = grupos.size().unstack(fill_value=0)[CESTA]
    tabela = medianas.where(quantidade >= MIN_PRECOS).round(2)
    tabela['cesta'] = tabela.sum(axis=1, min_count=len(CESTA)).round(2)
    return tabela.sort_values('cesta')


def mais_barata_por_bairro(df):
    """Rede com a menor cesta em cada bairro e quantas redes puderam ser comparadas."""
    completas = cesta(df, ['bairro', 'rede'])['cesta'].dropna().reset_index()
    tabela = completas.sort_values(['cesta', 'rede']).groupby('bairro').agg(
        rede=('rede', 'first'), cesta=('cesta', 'first'), redes_comparadas=('rede', 'size'))
    tabela = tabela.reindex(sorted(df['bairro'].unique())).rename_axis('bairro')
    tabela['redes_comparadas'] = tabela['redes_comparadas'].fillna(0).astype(int)
    return tabela


def dispersao(df):
    """Quanto o preço do mesmo produto varia entre redes no mesmo mês, por subcategoria:
    distância entre o primeiro e o terceiro quartil, em % da mediana."""
    por_rede = df.groupby(['subcategoria', 'produto', 'mes', 'rede'])['preco_regular'].median()
    g = por_rede.groupby(['subcategoria', 'produto', 'mes'])
    r = pd.DataFrame({'q1': g.quantile(.25), 'q2': g.median(), 'q3': g.quantile(.75), 'n': g.size()})
    r = r[r['n'] >= MIN_REDES]
    r['dispersao_%'] = (r['q3'] - r['q1']) / r['q2'] * 100
    r = r.groupby(['subcategoria', 'produto'])['dispersao_%'].mean().groupby('subcategoria').agg(['mean', 'size'])
    r.columns = ['dispersao_%', 'produtos']
    return r[r['produtos'] >= 5].round(1).sort_values('dispersao_%', ascending=False)


def grafico(tabela, titulo, arquivo):
    t = tabela.dropna(subset=['diferenca_%'])[::-1]
    fig, ax = plt.subplots(figsize=(9, 0.24 * len(t) + 1.4))
    cores = np.where(t['maximo_%'] < 0, '#1f6f8b', np.where(t['minimo_%'] > 0, '#c8553d', '#9a9a9a'))
    ax.hlines(range(len(t)), t['minimo_%'], t['maximo_%'], color=cores, lw=1.5)
    ax.scatter(t['diferenca_%'], range(len(t)), color=cores, s=28, zorder=3)
    ax.axvline(0, color='#444444', lw=0.8)
    ax.set_yticks(range(len(t)), t.index, fontsize=8)
    ax.set_ylim(-0.8, len(t) - 0.2)
    ax.set_xlabel('Diferença em relação à mediana da cidade, mesmo produto e mesmo mês (%)', fontsize=9)
    ax.set_title(titulo, loc='left', fontsize=12)
    ax.grid(axis='x', color='#e5e5e5')
    ax.set_axisbelow(True)
    ax.spines[['top', 'right', 'left']].set_visible(False)
    ax.tick_params(axis='y', length=0)
    fig.tight_layout()
    fig.savefig(SAIDA / arquivo, dpi=150)
    plt.close(fig)


def grafico_categorias(tabela, arquivo):
    nomes = ['Mercearia', 'Hortifrúti', 'Carnes', 'Laticínios\ne frios', 'Limpeza', 'Bebidas']
    fig, ax = plt.subplots(figsize=(9, 0.27 * len(tabela) + 1.4))
    ax.imshow(tabela, cmap='RdBu_r', vmin=-25, vmax=25, aspect='auto')
    for (y, x), v in np.ndenumerate(tabela.to_numpy()):
        if not np.isnan(v):
            ax.text(x, y, f'{v:+.0f}' if abs(v) >= 0.5 else '0', ha='center', va='center', fontsize=8, color='white' if abs(v) > 17 else 'black')
    ax.set_xticks(range(len(nomes)), nomes, fontsize=9)
    ax.set_yticks(range(len(tabela)), tabela.index, fontsize=8)
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    ax.set_title('Diferença por categoria em relação à mediana da cidade (%)', loc='left', fontsize=12)
    fig.tight_layout()
    fig.savefig(SAIDA / arquivo, dpi=150)
    plt.close(fig)


def main():
    SAIDA.mkdir(exist_ok=True)
    df = carregar()
    iguais = mesmo_produto(df)
    redes, bairros = comparar(iguais, 'rede'), comparar(iguais, 'bairro')
    bairros['redes'] = df.groupby('bairro')['rede'].nunique()
    tabelas = {
        'redes': redes,
        'bairros': bairros,
        'redes_por_categoria': comparar_categorias(iguais).reindex(redes['diferenca_%'].dropna().index),
        'dispersao': dispersao(iguais),
        'cesta_redes': cesta(df, 'rede'),
        'cesta_bairros': cesta(df, 'bairro'),
        'cesta_mais_barata_por_bairro': mais_barata_por_bairro(df),
    }
    for nome, tabela in tabelas.items():
        tabela.to_csv(SAIDA / f'{nome}.csv', sep=';', encoding='utf-8-sig')
    grafico(redes, 'Preço por rede, Curitiba, 2024', 'redes.png')
    grafico_categorias(tabelas['redes_por_categoria'], 'redes_por_categoria.png')
    grafico(bairros, 'Preço por bairro, Curitiba, 2024', 'bairros.png')
    print(f'{len(tabelas)} tabelas e 3 gráficos em {SAIDA}')


if __name__ == '__main__':
    main()
