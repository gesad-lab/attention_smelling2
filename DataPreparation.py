from UtilitaryFunctions import COMPLEX_METHOD_KEY, MULTI_ABSTRACTION_KEY, LONG_LIST_KEY, load_csv_from_google_drive

import pandas as pd

def prepare_data():
    """
    Carrega o dataset mestre e prepara os DataFrames de Ground Truth.

    Args:
        csv_path (str): Caminho para o arquivo CSV do dataset.

    Returns:
        dict: Um dicionário contendo 'targets' e 'ground_truth_data'.
    """
    print("--- Iniciando a Preparação de Dados ---")

    TARGETS_MAP = {
        COMPLEX_METHOD_KEY: 'is_complex_method',
        MULTI_ABSTRACTION_KEY: 'is_multi_abstraction',
        LONG_LIST_KEY: 'is_long_list'
    }

    # GROUND_TRUTH_DATA_MAP conterá os DataFrames processados
    GROUND_TRUTH_DATA_MAP = {}

    try:
        # Usando o caminho passado como argumento
        master_df = load_csv_from_google_drive()
        print(f"Dataset mestre carregado de '{csv_path}'. Forma: {master_df.shape}")
    except FileNotFoundError:
        print(f"ERRO: O arquivo '{csv_path}' não foi encontrado.")
        # Retornamos None ou levantamos erro para que a main saiba que falhou
        return None

    # carregar 'dataset' de complex method
    print(f"Processando {COMPLEX_METHOD_KEY}...")
    # pega somente quando é metodo
    cm_df = master_df[master_df['is_class'] == 0].copy()

    # renomear as colunas para o formato esperado pelo pipeline
    cm_df = cm_df.rename(columns={
        'source_code': 'method_source',
        'iscm': TARGETS_MAP[COMPLEX_METHOD_KEY]  # 'is complex method'
    })

    # converter o alvo para booleano
    cm_df[TARGETS_MAP[COMPLEX_METHOD_KEY]] = cm_df[TARGETS_MAP[COMPLEX_METHOD_KEY]].map({1: True, 0: False})

    # adiciona o df processado ao mapa
    GROUND_TRUTH_DATA_MAP[COMPLEX_METHOD_KEY] = cm_df
    print(f"-> DataFrame de {COMPLEX_METHOD_KEY} criado. Forma: {cm_df.shape}")

    # carregar 'dataset' de long parameter list
    print(f"Processando {LONG_LIST_KEY}...")
    # pega somente quando é metodo
    lp_df = master_df[master_df['is_class'] == 0].copy()

    # renomeando as colunas
    lp_df = lp_df.rename(columns={
        'source_code': 'method_source',
        'islp': TARGETS_MAP[LONG_LIST_KEY]  # 'is long list'
    })

    # converter o alvo para booleano
    lp_df[TARGETS_MAP[LONG_LIST_KEY]] = lp_df[TARGETS_MAP[LONG_LIST_KEY]].map({1: True, 0: False})

    # adiciona o df processado ao mapa
    GROUND_TRUTH_DATA_MAP[LONG_LIST_KEY] = lp_df
    print(f"-> DataFrame de {LONG_LIST_KEY} criado. Forma: {lp_df.shape}")

    # carregar 'dataset' de multifaceted abstraction
    print(f"Processando {MULTI_ABSTRACTION_KEY}...")
    # pega somente quando é classe
    ma_df = master_df[master_df['is_class'] == 1].copy()

    # renomeando as colunas
    ma_df = ma_df.rename(columns={
        'source_code': 'class_source_code',  # O script de experimento procura por 'class_source_code'
        'isma': TARGETS_MAP[MULTI_ABSTRACTION_KEY]  # 'is_multi_abstraction'
    })

    # adiciona o df processado ao mapa
    ma_df[TARGETS_MAP[MULTI_ABSTRACTION_KEY]] = ma_df[TARGETS_MAP[MULTI_ABSTRACTION_KEY]].map({1: True, 0: False})

    # Adicionamos ao mapa
    GROUND_TRUTH_DATA_MAP[MULTI_ABSTRACTION_KEY] = ma_df
    print(f"-> DataFrame de {MULTI_ABSTRACTION_KEY} criado. Forma: {ma_df.shape}")

    print("--- Preparação de Dados Concluída ---")

    # Retorna o mapa completo para ser usado na main e passado para os experimentos
    return {
        "targets": TARGETS_MAP,
        "ground_truth_data": GROUND_TRUTH_DATA_MAP
    }

