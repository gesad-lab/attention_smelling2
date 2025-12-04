from UtilitaryFunctions import load_and_save_on_disk
from ExperimentsUtil import (
    COMPLEX_METHOD_KEY, MULTI_ABSTRACTION_KEY, LONG_LIST_KEY,
    removing_metric_cols, process_llm_classification,
    exp_results, print_random_llm_info
)


def run_exp1(experiments_data_map, results_data_map, targets_map):
    """
    Experiment 1 (EXP1): Baseline Performance with Mention-Based Prompts.
    Objective: Establish a baseline by evaluating GPT-4o’s ability to classify code smells using mention-based prompts.
    """
    print("\n" + "=" * 40)
    print("EXECUTANDO EXPERIMENTO 1 (EXP1)")
    print("=" * 40 + "\n")

    exp1_map = experiments_data_map["EXP1"]

    # Definimos uma função interna para aplicar o decorator de persistência
    # Isso garante que 'exp1_map' seja salvo/carregado corretamente
    @load_and_save_on_disk("exp1_data", exp1_map)
    def execute_exp1_pipeline():

        # 1. Update cols (removing metrics)
        removing_metric_cols(exp1_map, "EXP1")

        # 2. Process LLM Data
        # Note: EXP1 returns plain text initially, so llm_response_as_json=False
        process_llm_classification("EXP1", exp1_map, llm_response_as_json=False)

        # 3. Create raw_llm_response column
        print("Creating 'raw_llm_response' column...")
        for code_smell_name, df in exp1_map.items():
            if 'raw_llm_response' not in df.columns:
                df['raw_llm_response'] = df['llm_classification']

        # 4. Convert LLM classification to boolean
        print("Converting LLM classification to boolean...")
        column_name = "llm_classification"
        for code_smell_name, df in exp1_map.items():
            # Formatting name for the logic check (e.g., "complex_method" -> "Complex Method")
            formatted_name = code_smell_name.replace("_", " ").title()
            print(f"Converting {formatted_name}")

            # Check if type is object (str) before processing
            if df[column_name].dtype == 'object':
                # Contains logic: True if the string contains the code smell name
                df[column_name] = df[column_name].str.contains(formatted_name, case=False, na=False)
                df[column_name] = df[column_name].astype(bool)

            print(df[column_name].value_counts())

    # Executa o pipeline (carrega -> processa -> salva)
    execute_exp1_pipeline()

    # Verificação de sanidade (counts)
    print("\nVerificação Pós-Processamento EXP1:")
    for key in [COMPLEX_METHOD_KEY, MULTI_ABSTRACTION_KEY, LONG_LIST_KEY]:
        if key in exp1_map:
            print(f"--- {key} ---")
            print(exp1_map[key]["llm_classification"].value_counts())

    # Resultados
    exp_results("EXP1", experiments_data_map, results_data_map, targets_map)


def run_exp2(experiments_data_map, results_data_map, targets_map):
    """
    Experiment 2 (EXP2): Performance Improvement with Specialized Prompts.
    Objective: Investigate the impact of explicitly describing code smells in prompts.
    """
    print("\n" + "=" * 40)
    print("EXECUTANDO EXPERIMENTO 2 (EXP2)")
    print("=" * 40 + "\n")

    exp2_map = experiments_data_map["EXP2"]

    @load_and_save_on_disk("exp2_data", exp2_map)
    def execute_exp2_pipeline():
        # 1. Update cols (removing metrics)
        removing_metric_cols(exp2_map, "EXP2")

        # 2. Process LLM Data
        process_llm_classification("EXP2", exp2_map)

    execute_exp2_pipeline()

    print_random_llm_info(exp2_map)
    exp_results("EXP2", experiments_data_map, results_data_map, targets_map)


def run_exp3(experiments_data_map, results_data_map, targets_map):
    """
    Experiment 3 (EXP3): Effect of Incorporating Code Metrics.
    Objective: Analyze whether integrating quantitative code metrics enhances accuracy.
    """
    print("\n" + "=" * 40)
    print("EXECUTANDO EXPERIMENTO 3 (EXP3)")
    print("=" * 40 + "\n")

    exp3_map = experiments_data_map["EXP3"]

    # Debug: Check columns just to be sure
    if COMPLEX_METHOD_KEY in exp3_map:
        print(f"Columns in Complex Method (EXP3): {exp3_map[COMPLEX_METHOD_KEY].columns}")

    @load_and_save_on_disk("exp3_data", exp3_map)
    def execute_exp3_pipeline():
        # Process LLM Data (include_metrics=True)
        process_llm_classification("EXP3", exp3_map, include_metrics=True)

    execute_exp3_pipeline()

    print_random_llm_info(exp3_map)
    exp_results("EXP3", experiments_data_map, results_data_map, targets_map)


def run_exp4(experiments_data_map, results_data_map, targets_map, config):
    """
    Experiment 4 (EXP4): Impact of Hyperparameter Tuning.
    Objective: Assess the effect of fine-tuning GPT-4o’s hyperparameters.
    Values: Loads from config file (temperature, top_p, penalties).
    """
    print("\n" + "=" * 40)
    print("EXECUTANDO EXPERIMENTO 4 (EXP4)")
    print("=" * 40 + "\n")

    # Extraindo hiperparâmetros do arquivo de configuração
    params = config.get('hyperparameters', {})
    TEMPERATURE = params.get('temperature', 0.3) # default fallback
    TOP_P = params.get('top_p', 0.9)
    FREQUENCY_PENALTY = params.get('frequency_penalty', 0.5)
    PRESENCE_PENALTY = params.get('presence_penalty', 0.2)
    
    print(f"Using Hyperparameters: Temp={TEMPERATURE}, TopP={TOP_P}, FreqPen={FREQUENCY_PENALTY}, PresPen={PRESENCE_PENALTY}")

    exp4_map = experiments_data_map["EXP4"]

    @load_and_save_on_disk("exp4_data", exp4_map)
    def execute_exp4_pipeline():
        # Process LLM Data with custom params loaded from config
        process_llm_classification(
            "EXP4",
            exp4_map,
            temperature=TEMPERATURE,
            top_p=TOP_P,
            frequency_penalty=FREQUENCY_PENALTY,
            presence_penalty=PRESENCE_PENALTY
        )

    execute_exp4_pipeline()

    print_random_llm_info(exp4_map)
    exp_results("EXP4", experiments_data_map, results_data_map, targets_map)


def check_nan_values(experiments_data_map):
    """
    Utility to check for NaN values at the end of execution.
    """
    print("\nChecking NaN values across all experiments...")
    for exp_key, exp_map in experiments_data_map.items():
        print(f"Processing {exp_key}...")
        for code_smell_name, df in exp_map.items():
            nan_count = df['llm_classification'].isna().sum()
            print(f"  {code_smell_name}: Number of NaN values in 'llm_classification': {nan_count}")
        print("\n")

