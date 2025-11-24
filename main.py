from DataPreparation import prepare_data
from ExperimentsUtil import (
    initialize_experiments_maps,
    transform_results_to_table,
    plot_metrics_for_code_smell,
    find_best_results,
    COMPLEX_METHOD_KEY,
    LONG_LIST_KEY,
    MULTI_ABSTRACTION_KEY
)
from Experiments import run_exp1, run_exp2, run_exp3, run_exp4, check_nan_values


def main():
    dataset_path = "C:\\Users\\eduar\\Downloads\\dacos_small_subset.csv"

    print(f"Iniciando execução principal com dataset em: {dataset_path}")

    # Preparação dos Dados
    print("\n>>> STEP 1: CARREGAMENTO E PREPARAÇÃO DE DADOS")
    prepared_data = prepare_data(dataset_path)

    if prepared_data is None:
        print("ERRO: Não foi possível carregar os dados. Verifique o caminho do arquivo.")
        return

    # Extraindo os mapas
    ground_truth_data = prepared_data["ground_truth_data"]
    targets_map = prepared_data["targets"]

    # Inicialização das Estruturas de Experimento
    print("\n>>> STEP 2: INICIALIZAÇÃO DAS ESTRUTURAS")
    experiments_data_map, results_data_map = initialize_experiments_maps(ground_truth_data)

    # Execução dos Experimentos
    # Cada função modifica o 'experiments_data_map' e preenche o 'results_data_map'
    # O decorator interno encarrega-se de salvar CSVs parciais (exp1_data, exp2_data...)

    run_exp1(experiments_data_map, results_data_map, targets_map)

    run_exp2(experiments_data_map, results_data_map, targets_map)

    run_exp3(experiments_data_map, results_data_map, targets_map)

    run_exp4(experiments_data_map, results_data_map, targets_map)

    check_nan_values(experiments_data_map)

    # resultados
    print("\n>>> STEP 3: GERAÇÃO DE RELATÓRIOS FINAIS")

    # tabela resumo
    summary_table = transform_results_to_table(results_data_map)
    print("\n--- Tabela Resumo ---")
    print(summary_table)

    # salvando tabela em disco
    summary_table.to_csv("summary_table.csv")
    print("Arquivo 'summary_table.csv' salvo com sucesso.")

    # gráficos de evolução
    print("\nGerando gráficos de evolução...")
    cm_fmt = COMPLEX_METHOD_KEY.replace("_", " ").title()
    ll_fmt = LONG_LIST_KEY.replace("_", " ").title()
    ma_fmt = MULTI_ABSTRACTION_KEY.replace("_", " ").title()

    plot_metrics_for_code_smell(summary_table, 'All')
    plot_metrics_for_code_smell(summary_table, cm_fmt)  # Complex Method
    plot_metrics_for_code_smell(summary_table, ll_fmt)  # Long List
    plot_metrics_for_code_smell(summary_table, ma_fmt)  # Multi Abstraction

    # melhores resultados
    best_results_df = find_best_results(summary_table)
    print("\n--- Melhores Resultados por Métrica ---")
    print(best_results_df)


if __name__ == "__main__":
    main()

