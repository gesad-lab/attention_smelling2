import argparse
import yaml
import os
import random
# import numpy as np # Descomente se usar numpy explicitamente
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

def load_config(config_path):
    """Carrega o arquivo YAML de configuração."""
    with open(config_path, 'r') as file:
        return yaml.safe_load(file)

def set_seeds(seed):
    """Define sementes para reprodutibilidade."""
    random.seed(seed)
    os.environ['PYTHONHASHSEED'] = str(seed)
    # np.random.seed(seed) # Se estiver usando numpy
    print(f"Seed global definida para: {seed}")

def save_config_snapshot(config, output_dir="results"):
    """Salva uma cópia da configuração usada para garantir reprodutibilidade."""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    output_path = os.path.join(output_dir, "run_config.yaml")
    with open(output_path, 'w') as file:
        yaml.dump(config, file)
    print(f"Configuração salva em: {output_path}")

def main():
    # 1. Parse de Argumentos via Linha de Comando
    parser = argparse.ArgumentParser(description="Executar experimentos de detecção de Code Smells.")
    parser.add_argument('--config', type=str, default='configs/config.yaml', help='Caminho para o arquivo de configuração YAML.')
    parser.add_argument('--seed', type=int, help='Sobrescrever o seed aleatório definido no config.')
    args = parser.parse_args()

    # 2. Carregar Configurações
    if not os.path.exists(args.config):
        print(f"ERRO: Arquivo de configuração não encontrado em {args.config}")
        return

    config = load_config(args.config)

    # Sobrescreve seed se passado via CLI
    if args.seed is not None:
        config['seed'] = args.seed

    # 3. Setup Inicial
    set_seeds(config['seed'])
    save_config_snapshot(config)

    download_url = config['data']['download_url']

    # 4. Preparação dos Dados
    print("\n>>> STEP 1: CARREGAMENTO E PREPARAÇÃO DE DADOS")
    prepared_data = prepare_data(download_url)

    if prepared_data is None:
        print("ERRO: Não foi possível carregar os dados. Verifique o caminho/url.")
        return

    ground_truth_data = prepared_data["ground_truth_data"]
    targets_map = prepared_data["targets"]

    print("\n>>> STEP 2: INICIALIZAÇÃO DAS ESTRUTURAS")
    experiments_data_map, results_data_map = initialize_experiments_maps(ground_truth_data)

    # 5. Execução dos Experimentos
    # EXP1 a EXP3 rodam padrão (sem hiperparâmetros customizados além do prompt)
    run_exp1(experiments_data_map, results_data_map, targets_map)
    run_exp2(experiments_data_map, results_data_map, targets_map)
    run_exp3(experiments_data_map, results_data_map, targets_map)

    # EXP4 agora recebe o dicionário de config para extrair os hiperparâmetros
    run_exp4(experiments_data_map, results_data_map, targets_map, config)

    check_nan_values(experiments_data_map)

    # 6. Relatórios
    print("\n>>> STEP 3: GERAÇÃO DE RELATÓRIOS FINAIS")
    summary_table = transform_results_to_table(results_data_map)
    print("\n--- Tabela Resumo ---")
    print(summary_table)

    summary_table.to_csv("summary_table.csv")
    
    # Gráficos
    cm_fmt = COMPLEX_METHOD_KEY.replace("_", " ").title()
    ll_fmt = LONG_LIST_KEY.replace("_", " ").title()
    ma_fmt = MULTI_ABSTRACTION_KEY.replace("_", " ").title()

    # (Opcional) Passar output_dir para as funções de plotagem no futuro
    plot_metrics_for_code_smell(summary_table, 'All')
    plot_metrics_for_code_smell(summary_table, cm_fmt)
    plot_metrics_for_code_smell(summary_table, ll_fmt)
    plot_metrics_for_code_smell(summary_table, ma_fmt)

    best_results_df = find_best_results(summary_table)
    print("\n--- Melhores Resultados por Métrica ---")
    print(best_results_df)

if __name__ == "__main__":
    main()