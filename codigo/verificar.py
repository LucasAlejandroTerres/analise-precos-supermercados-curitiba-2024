"""Testa as métricas com dados inventados e confere as tabelas gravadas."""
import pandas as pd

from analisar import CESTA, MIN_PRODUTOS, SAIDA, comparar


def testar_comparacao():
    """Rede A vende tudo 10% mais barato, mas só produtos caros. Tem que dar -10%."""
    linhas = []
    for p in range(MIN_PRODUTOS * 2):
        preco = 1 + p
        for rede in 'ABCDEFG':
            if rede == 'A' and p < MIN_PRODUTOS:
                continue
            linhas.append((rede, f'produto {p}', '2024-01', preco * (0.9 if rede == 'A' else 1)))
    r = comparar(pd.DataFrame(linhas, columns=['rede', 'produto', 'mes', 'preco_regular']), 'rede')
    assert r.loc['A', 'diferenca_%'] == -10.0, r
    assert (r.drop('A')['diferenca_%'] == 0).all(), r


def conferir_cesta(nome):
    """A cesta tem que ser a soma das categorias, e vazia quando falta alguma."""
    t = pd.read_csv(SAIDA / f'{nome}.csv', sep=';', encoding='utf-8-sig', index_col=0)
    soma = t[CESTA].sum(axis=1, min_count=len(CESTA)).round(2)
    pd.testing.assert_series_equal(soma, t['cesta'], check_names=False)


def main():
    testar_comparacao()
    conferir_cesta('cesta_redes')
    conferir_cesta('cesta_bairros')
    print('Verificação ok')


if __name__ == '__main__':
    main()
