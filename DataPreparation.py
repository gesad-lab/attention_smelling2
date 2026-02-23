from UtilitaryFunctions import (
    LONG_METHOD_KEY,
    MULTI_ABSTRACTION_KEY,
    LONG_LIST_KEY,
    load_csv_from_google_drive
)
import logging

METHOD_METRICS = ['LOC_method', 'CC_method', 'NOP_method']  # exemplo, substitua pelos nomes reais

# Métricas de classe
CLASS_METRICS = ['LCOM5_type', 'DIT_type', 'FANIN_type', 'FANOUT_type', 'NOM_type','WMC_type','LOC_type']  # exemplo, substitua pelos nomes reais

def prepare_data(csv_path, smoke: bool = False, smoke_size: int = 5):
    """
    Carrega o dataset mestre e prepara os DataFrames de Ground Truth.

    Args:
        csv_path (str): Caminho para o arquivo CSV do dataset.
        smoke (bool): Se True, usa apenas uma pequena amostra dos dados.
        smoke_size (int): Número de linhas por code smell no modo smoke.

    Returns:
        dict: Um dicionário contendo 'targets' e 'ground_truth_data'.
    """
    print("--- Iniciando a Preparação de Dados ---")

    TARGETS_MAP = {
        LONG_METHOD_KEY: 'is_long_method',
        MULTI_ABSTRACTION_KEY: 'is_multi_abstraction',
        LONG_LIST_KEY: 'is_long_list'
    }

    GROUND_TRUTH_DATA_MAP = {}

    try:
        master_df = load_csv_from_google_drive(csv_path)
        print(f"Dataset mestre carregado. Forma: {master_df.shape}")
    except FileNotFoundError:
        print(f"ERRO: O arquivo '{csv_path}' não foi encontrado.")
        return None

    if smoke:
        print(f">>> SMOKE MODE ATIVADO (usando {smoke_size} amostras por smell)")

    # -------- Long Method --------
    cm_df = master_df[master_df['is_class'] == 0].copy()
    cm_df = cm_df[['source_code', 'is_cm'] + METHOD_METRICS]  # só métricas de método
    cm_df = cm_df.rename(columns={
        'source_code': 'method_source',
        'is_cm': TARGETS_MAP[LONG_METHOD_KEY]
    })
    cm_df[TARGETS_MAP[LONG_METHOD_KEY]] = cm_df[TARGETS_MAP[LONG_METHOD_KEY]].map({1: True, 0: False})


    if smoke:
        cm_df = cm_df.head(smoke_size)

    GROUND_TRUTH_DATA_MAP[LONG_METHOD_KEY] = cm_df
    print(f"{LONG_METHOD_KEY}: {cm_df.shape}")

    # -------- Long List --------
    lp_df = master_df[master_df['is_class'] == 0].copy()
    lp_df = lp_df[['source_code', 'is_lp'] + METHOD_METRICS]  # só métricas de método
    lp_df = lp_df.rename(columns={
        'source_code': 'method_source',
        'is_lp': TARGETS_MAP[LONG_LIST_KEY]
    })
    lp_df[TARGETS_MAP[LONG_LIST_KEY]] = lp_df[TARGETS_MAP[LONG_LIST_KEY]].map({1: True, 0: False})


    if smoke:
        lp_df = lp_df.head(smoke_size)

    GROUND_TRUTH_DATA_MAP[LONG_LIST_KEY] = lp_df
    print(f"{LONG_LIST_KEY}: {lp_df.shape}")

    # -------- Multi Abstraction --------
    ma_df = master_df[master_df['is_class'] == 1].copy()
    ma_df = ma_df[['source_code', 'is_ma'] + CLASS_METRICS]  # só métricas de classe
    ma_df = ma_df.rename(columns={
        'source_code': 'class_source_code',
        'is_ma': TARGETS_MAP[MULTI_ABSTRACTION_KEY]
    })
    ma_df[TARGETS_MAP[MULTI_ABSTRACTION_KEY]] = ma_df[TARGETS_MAP[MULTI_ABSTRACTION_KEY]].map({1: True, 0: False})

    if smoke:
        ma_df = ma_df.head(smoke_size)

    GROUND_TRUTH_DATA_MAP[MULTI_ABSTRACTION_KEY] = ma_df
    print(f"{MULTI_ABSTRACTION_KEY}: {ma_df.shape}")

    print("--- Preparação de Dados Concluída ---")

    logging.info("Dataset mestre carregado. Forma: %s", master_df.shape)

    for smell, df in GROUND_TRUTH_DATA_MAP.items():
        logging.info(
            "%s | amostras: %d | features: %d",
            smell,
            df.shape[0],
            df.shape[1]
        )

    return {
        "targets": TARGETS_MAP,
        "ground_truth_data": GROUND_TRUTH_DATA_MAP
    }
