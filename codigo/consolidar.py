"""Junta os arquivos diários do Clique Economia em um único CSV."""
import zipfile
from pathlib import Path

import pandas as pd

DADOS = Path(__file__).resolve().parent.parent / 'dados'


def main():
    with zipfile.ZipFile(DADOS / 'clique_economia_2024.zip') as z:
        nomes = sorted(n for n in z.namelist() if n.endswith('.csv'))
        dias = [pd.read_csv(z.open(n), sep=';', encoding='latin-1', low_memory=False) for n in nomes]
    df = pd.concat(dias, ignore_index=True)
    (DADOS / 'processados').mkdir(exist_ok=True)
    df.to_csv(DADOS / 'processados' / 'consolidado.csv', index=False, sep=';', encoding='utf-8')
    print(f'{len(nomes)} arquivos, {len(df)} linhas')


if __name__ == '__main__':
    main()
