"""Limpa os preços, liga cada loja ao bairro e classifica os produtos por palavra-chave."""
import re
import unicodedata
from pathlib import Path

import pandas as pd

DADOS = Path(__file__).resolve().parent.parent / 'dados'

# Exceções às regras gerais. A ordem importa: vale a primeira que casar.
EXCECOES = {
    'filtro de papel': 'UTILIDADES_DOMESTICAS',
    'filtro p/cafe': 'UTILIDADES_DOMESTICAS',
    'milho verde em conserva': 'ENLATADOS_E_CONSERVAS',
    'coco ralado': 'DOCES_E_SOBREMESAS',
    'leite condensado': 'DOCES_E_SOBREMESAS',
    'doce de leite': 'DOCES_E_SOBREMESAS',
    'creme de leite': 'CREME_E_MANTEIGA',
    'leite de coco': 'DOCES_E_SOBREMESAS',
    'composto lacteo': 'PRODUTOS_INFANTIS',
    'leite fermentado': 'IOGURTE',
    'bebida lactea': 'IOGURTE',
    'batata doce': 'LEGUMES_E_VERDURAS',
    'batata palha': 'BISCOITOS_E_SNACKS',
    'batata frita': 'BISCOITOS_E_SNACKS',
    'couve manteiga': 'LEGUMES_E_VERDURAS',
    'cebola para conserva': 'LEGUMES_E_VERDURAS',
    'milho verde': 'LEGUMES_E_VERDURAS',
    'farinha de arroz': 'FARINACEOS',
    'pao fatiado': 'PAES',
    'pao bisnaguinha': 'PAES',
    'pao frances': 'PAES',
    'caldo de galinha': 'MOLHOS_E_CONDIMENTOS',
    'atum ralado': 'ENLATADOS_E_CONSERVAS',
    'sardinha molho': 'ENLATADOS_E_CONSERVAS',
    'sabao em po': 'LIMPEZA_ROUPA',
    'sabao em barras': 'LIMPEZA_ROUPA',
    'suco integral': 'SUCO_E_NECTAR',
    'po p/ refresco': 'SUCO_E_NECTAR',
    'po p/ bebida': 'SUCO_E_NECTAR',
    'limpa vidros': 'LIMPEZA_CASA',
    'geleia de morango': 'DOCES_E_SOBREMESAS',
    'geleia de frutas': 'DOCES_E_SOBREMESAS',
    'margarina cremosa': 'CREME_E_MANTEIGA',
    'manteiga primeira qualidade': 'CREME_E_MANTEIGA',
    'formula infantil': 'PRODUTOS_INFANTIS',
    'nestogeno': 'PRODUTOS_INFANTIS',
    'cafe vacuo': 'CAFE_E_CHA',
    'salsichao': 'EMBUTIDOS',
    'charque': 'CARNES',
    'farofa': 'FARINACEOS',
    'bolinho recheado': 'BISCOITOS_E_SNACKS',
    'tempero completo': 'MOLHOS_E_CONDIMENTOS',
    'tempero alho': 'MOLHOS_E_CONDIMENTOS',
    'nata': 'CREME_E_MANTEIGA',
    'cereal alimentacao infantil': 'PRODUTOS_INFANTIS',
    'creme de hidratacao': 'CUIDADOS_PESSOAIS',
    'cachaca': 'BEBIDAS_ALCOOLICAS',
    'salsa': 'LEGUMES_E_VERDURAS',
    'cheiro verde': 'LEGUMES_E_VERDURAS',
    'hortalica': 'LEGUMES_E_VERDURAS',
    'saponaceo cremoso': 'LIMPEZA_CASA',
    'pipoca para microondas': 'BISCOITOS_E_SNACKS',
    'aveia em flocos': 'CEREAIS_E_GRANOLAS',
    'barra de nuts': 'CEREAIS_E_GRANOLAS',
    'barra de cereais': 'CEREAIS_E_GRANOLAS',
    'champignon': 'ENLATADOS_E_CONSERVAS',
    'grao de bico': 'FEIJAO',
    'maria mole': 'DOCES_E_SOBREMESAS',
    'cafe': 'CAFE_E_CHA',
    'erva mate': 'CAFE_E_CHA',
    'sabao em barra': 'LIMPEZA_ROUPA',
    'leite em po': 'LEITE',
    'arroz polido': 'ARROZ',
    'arroz parboilizado': 'ARROZ',
    'massa alimenticia': 'MASSAS',
    'pao de forma': 'PAES',
    'pao de leite': 'PAES',
    'pao de queijo': 'PAES',
    'suco': 'SUCO_E_NECTAR',
    'papel higienico': 'PAPEL_HIGIENICO',
    'refrigerante': 'REFRIGERANTE',
    'achocolatado': 'DOCES_E_SOBREMESAS',
    'biscoito': 'BISCOITOS_E_SNACKS',
    'bolacha': 'BISCOITOS_E_SNACKS',
    'polvilho doce': 'FARINACEOS',
    'acucar cristal': 'ACUCAR_E_ADOCANTE',
    'caqui': 'FRUTAS',
    'tangerina': 'FRUTAS',
    'nectarina': 'FRUTAS',
    'banha suina': 'OLEO_E_AZEITE',
    'pepino agridoce': 'ENLATADOS_E_CONSERVAS',
    'margarina': 'CREME_E_MANTEIGA',
    'manteiga': 'CREME_E_MANTEIGA',
    'sardinha em oleo': 'ENLATADOS_E_CONSERVAS',
    'atum solido': 'ENLATADOS_E_CONSERVAS',
    'frango congelado': 'AVES',
    'frango inteiro': 'AVES',
    'figado de frango': 'AVES',
    'coxinhas da asa': 'AVES',
    'coxa e sobrecoxa': 'AVES',
    'coxa e sobrecoxas': 'AVES',
    'bisteca': 'CARNE_SUINA',
    'tilapia': 'PEIXES',
    'pescada': 'PEIXES',
    'sardinha congelada': 'PEIXES',
    'carne bovina moida': 'CARNE_BOVINA',
    'almondega': 'CARNE_BOVINA',
    'hamburguer': 'CARNE_BOVINA',
    'polpa': 'SUCO_E_NECTAR',
    'aipim congelado': 'LEGUMES_E_VERDURAS'
}

# Regras gerais, usadas quando nenhuma exceção casa.
PALAVRAS_CHAVE = {
    'QUEIJO': ['queijo', 'mussarela', 'prato', 'ricota', 'requeijao', 'parmesao', 'minas', 'ralado', 'cream cheese'],
    'IOGURTE': ['iogurte', 'yakult', 'petit suisse'],
    'EMBUTIDOS': ['presunto', 'mortadela', 'salame', 'linguica', 'calabresa', 'bacon', 'salsicha', 'fatiado', 'embutido', 'morcela'],
    'CONGELADOS': ['hamburguer', 'congelada', 'congelado'],
    'AVES': ['frango', 'coxa', 'sobrecoxa', 'peito', 'asa', 'ave', 'galinha', 'sambiquira'],
    'CARNE_BOVINA': ['bovina', 'alcatra', 'patinho', 'coxao', 'picanha', 'moida', 'costela', 'osso', 'vacuo', 'pedaco', 'file'],
    'CARNE_SUINA': ['suina', 'pernil', 'lombo', 'bisteca', 'panceta', 'banha'],
    'ARROZ': ['arroz', 'polido', 'parboilizado'],
    'FEIJAO': ['feijao', 'preto', 'carioca', 'grao'],
    'ACUCAR_E_ADOCANTE': ['acucar', 'adocante', 'doce'],
    'CAFE_E_CHA': ['cafe', 'cha', 'cappuccino', 'erva', 'mate'],
    'OLEO_E_AZEITE': ['oleo', 'soja', 'azeite'],
    'FARINACEOS': ['farinha', 'fuba', 'trigo', 'polenta', 'polvilho', 'tapioca'],
    'MASSAS': ['macarrao', 'nhoque', 'lasanha', 'massa', 'pastel', 'sopao'],
    'MOLHOS_E_CONDIMENTOS': ['molho', 'extrato', 'maionese', 'ketchup', 'mostarda', 'sal', 'especiarias', 'vinagre', 'catchup', 'caldo', 'tempero', 'vinagrete'],
    'BISCOITOS_E_SNACKS': ['biscoito', 'bolacha', 'torrada', 'salgadinho', 'waffer', 'cookie', 'cookies', 'pipoca'],
    'ENLATADOS_E_CONSERVAS': ['milho', 'ervilha', 'seleta', 'atum', 'sardinha', 'palmito', 'azeitona', 'conserva', 'pessegos'],
    'DOCES_E_SOBREMESAS': ['chocolate', 'achocolatado', 'bombom', 'bala', 'goiabada', 'gelatina', 'pudim', 'mel', 'barra'],
    'FERMENTO_E_MISTURAS': ['fermento', 'biologico', 'mistura', 'bolo', 'po'],
    'CEREAIS_E_GRANOLAS': ['granola', 'castanha', 'nozes', 'amendoim', 'lentilha', 'sagu', 'quirerinha', 'aveia', 'nuts'],
    'PAES': ['pao', 'bisnaga'],
    'FRUTAS': ['banana', 'maca', 'laranja', 'mamao', 'uva', 'limao', 'frutas', 'manga', 'morango', 'maracuja', 'melao', 'abacaxi', 'goiaba', 'abacate', 'pera', 'pessego', 'kiwi', 'ponkan', 'ameixa', 'caqui', 'melancia', 'mimosa', 'jabuticaba', 'figo'],
    'LEGUMES_E_VERDURAS': ['batata', 'cebola', 'alho', 'tomate', 'cenoura', 'alface', 'couve', 'brocolis', 'abobora', 'pepino', 'pimentao', 'repolho', 'chuchu', 'beterraba', 'berinjela', 'abobrinha', 'kabotia', 'moranga', 'agriao', 'rucula', 'acelga', 'aipim', 'cebolinha', 'gengibre', 'inhame', 'rabanete', 'quiabo', 'vagem', 'pinhao'],
    'OVOS': ['ovos', 'ovo'],
    'BEBIDAS_ALCOOLICAS': ['cerveja', 'vinho', 'conhaque', 'energetico', 'vodka', 'whisky'],
    'SUCO_E_NECTAR': ['suco', 'nectar', 'del valle', 'tang'],
    'REFRIGERANTE': ['refrigerante', 'coca-cola', 'guarana', 'pepsi', 'soda', 'pet'],
    'AGUA': ['agua mineral'],
    'LIMPEZA_ROUPA': ['sabao', 'amaciante', 'lava roupas', 'tira manchas'],
    'LIMPEZA_CASA': ['agua sanitaria', 'desinfetante', 'multiuso', 'limpador', 'detergente', 'cera', 'alcool', 'saponaceo'],
    'UTILIDADES_DOMESTICAS': ['filtro', 'esponja', 'aco', 'saco', 'lixo', 'plastico', 'fosforo', 'papel toalha', 'guardanapo', 'rolo', 'folha', 'vela', 'vassoura', 'toalha', 'rodo', 'lampada'],
    'HIGIENE_BUCAL': ['creme dental', 'pasta de dente', 'escova dental', 'fio dental', 'enxaguante'],
    'CUIDADOS_PESSOAIS': ['sabonete', 'shampoo', 'condicionador', 'absorvente', 'desodorante', 'locao', 'gel'],
    'PAPEL_HIGIENICO': ['papel higienico'],
    'PRODUTOS_INFANTIS': ['fralda', 'lenco umedecido'],
    'LEITE': ['leite'],
    'CREME_E_MANTEIGA': ['manteiga', 'margarina'],
    'COCO': ['coco'],
}

# Subcategoria para categoria.
CATEGORIA = {
    'LEITE': 'LATICINIOS_E_FRIOS', 'QUEIJO': 'LATICINIOS_E_FRIOS', 'IOGURTE': 'LATICINIOS_E_FRIOS', 'CREME_E_MANTEIGA': 'LATICINIOS_E_FRIOS', 'EMBUTIDOS': 'LATICINIOS_E_FRIOS',
    'CONGELADOS': 'CONGELADOS_E_FRIOS', 'CARNE_BOVINA': 'CARNES', 'AVES': 'CARNES', 'CARNE_SUINA': 'CARNES', 'PEIXES': 'CARNES', 'CARNES': 'CARNES',
    'ARROZ': 'MERCEARIA', 'FEIJAO': 'MERCEARIA', 'ACUCAR_E_ADOCANTE': 'MERCEARIA', 'CAFE_E_CHA': 'MERCEARIA', 'OLEO_E_AZEITE': 'MERCEARIA', 'FARINACEOS': 'MERCEARIA', 'MASSAS': 'MERCEARIA', 'MOLHOS_E_CONDIMENTOS': 'MERCEARIA', 'BISCOITOS_E_SNACKS': 'MERCEARIA', 'ENLATADOS_E_CONSERVAS': 'MERCEARIA', 'DOCES_E_SOBREMESAS': 'MERCEARIA', 'FERMENTO_E_MISTURAS': 'MERCEARIA', 'CEREAIS_E_GRANOLAS': 'MERCEARIA',
    'PAES': 'PADARIA',
    'LEGUMES_E_VERDURAS': 'HORTIFRUTI', 'FRUTAS': 'HORTIFRUTI', 'OVOS': 'HORTIFRUTI', 'COCO': 'HORTIFRUTI',
    'REFRIGERANTE': 'BEBIDAS', 'SUCO_E_NECTAR': 'BEBIDAS', 'AGUA': 'BEBIDAS', 'BEBIDAS_ALCOOLICAS': 'BEBIDAS',
    'LIMPEZA_ROUPA': 'LIMPEZA_E_UTILIDADES', 'LIMPEZA_CASA': 'LIMPEZA_E_UTILIDADES', 'UTILIDADES_DOMESTICAS': 'LIMPEZA_E_UTILIDADES',
    'HIGIENE_BUCAL': 'HIGIENE_PESSOAL', 'CUIDADOS_PESSOAIS': 'HIGIENE_PESSOAL', 'PAPEL_HIGIENICO': 'HIGIENE_PESSOAL',
    'PRODUTOS_INFANTIS': 'INFANTIL', 'OUTROS': 'OUTROS'
}

REDES = {
    'CONDOR': 'CONDOR',
    'MUFFATO': 'SUPER MUFFATO',
    'NOGUEIRA': 'SUPERMERCADO NOGUEIRA',
    'MASTER': 'REDE MASTER',
    'CURITIBA': 'SUPERMERCADO CURITIBA',
}


def sem_acento(texto):
    texto = unicodedata.normalize('NFKD', str(texto).lower())
    return ''.join(c for c in texto if not unicodedata.combining(c))


def classificar(descricao):
    texto = sem_acento(descricao)
    for palavra, subcategoria in EXCECOES.items():
        if re.search(rf'\b{re.escape(palavra)}\b', texto):
            return subcategoria
    for subcategoria, palavras in PALAVRAS_CHAVE.items():
        if any(re.search(rf'\b{re.escape(p)}\b', texto) for p in palavras):
            return subcategoria
    return 'OUTROS'


def padronizar_rede(nome):
    nome = str(nome).upper()
    return next((rede for trecho, rede in REDES.items() if trecho in nome), nome)


def main():
    df = pd.read_csv(DADOS / 'processados' / 'consolidado.csv', sep=';', low_memory=False)
    bairros = pd.read_csv(DADOS / 'enderecos_bairros.csv', sep=';', encoding='utf-8-sig')

    df = df.drop_duplicates()
    df['preco_regular'] = pd.to_numeric(df['preco_regular'].astype(str).str.replace(',', '.'), errors='coerce')
    df = df[(df['preco_regular'] > 0) & df['descricao'].notna()].copy()
    df['rede'] = df['rede'].map(padronizar_rede)

    df = df.merge(bairros[['endereco_completo', 'bairro']], on='endereco_completo', how='left', validate='many_to_one')
    sem_bairro = df.loc[df['bairro'].isna(), 'endereco_completo'].unique()
    if len(sem_bairro):
        raise ValueError(f'Endereços sem bairro: {list(sem_bairro)}')

    df['subcategoria'] = df['descricao'].map({d: classificar(d) for d in df['descricao'].unique()})
    df['categoria'] = df['subcategoria'].map(CATEGORIA)

    colunas = ['data_pesquisa', 'rede', 'endereco_completo', 'bairro', 'id_produto', 'descricao',
               'categoria', 'subcategoria', 'preco_regular']
    df[colunas].to_csv(DADOS / 'processados' / 'precos.csv', index=False, sep=';', encoding='utf-8')
    print(f"{len(df)} preços, {(df['subcategoria'] == 'OUTROS').sum()} sem categoria")


if __name__ == '__main__':
    main()
