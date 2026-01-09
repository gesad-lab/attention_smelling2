import argparse
import yaml
import os
import random
import logging
import json
import time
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

def setup_logging(output_dir):
    os.makedirs(output_dir, exist_ok=True)

    log_path = os.path.join(output_dir, "train.log")

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(log_path, encoding='utf-8'),
            logging.StreamHandler()  # continua mostrando no terminal
        ]
    )

    logging.info("Logging inicializado")

def save_metrics(metrics, output_dir):
    path = os.path.join(output_dir, "metrics.json")
    with open(path, "w") as f:
        json.dump(metrics, f, indent=4)

def main():
    start_time = time.time()
    # 1. Parse de Argumentos via Linha de Comando
    parser = argparse.ArgumentParser(description="Executar experimentos de detecção de Code Smells.")
    parser.add_argument('--config', type=str, default='configs/config.yaml', help='Caminho para o arquivo de configuração YAML.')
    parser.add_argument('--seed', type=int, help='Sobrescrever o seed aleatório definido no config.')
    parser.add_argument('--run_id', type=str, required=False, help='Identificador único da execução')
    args = parser.parse_args()

    output_dir = "results/" + (args.run_id if args.run_id else "default_run")
    setup_logging(output_dir)

    # 2. Carregar Configurações
    if not os.path.exists(args.config):
        logging.info(f"ERRO: Arquivo de configuração não encontrado em {args.config}")
        return

    config = load_config(args.config)

    # Sobrescreve seed se passado via CLI
    if args.seed is not None:
        config['seed'] = args.seed

    # 3. Setup Inicial
    set_seeds(config['seed'])
    save_config_snapshot(config, output_dir)

    download_url = config['data']['download_url']
    is_smoke = (
    download_url == "MOCK"
    or os.getenv("MOCK_OPENAI") == "true"
    )
    # 4. Preparação dos Dados
    logging.info("\n>>> STEP 1: CARREGAMENTO E PREPARAÇÃO DE DADOS")
    if download_url == "MOCK" or os.getenv("MOCK_OPENAI") == "true":
        logging.info(">>> SMOKE TEST / MOCK MODE ATIVADO")

        prepared_data = {
            "ground_truth_data": {},
            "targets": {}
    }
    else:
        prepared_data = prepare_data(download_url)

    if prepared_data is None:
        logging.info("ERRO: Não foi possível carregar os dados. Verifique o caminho/url.")
        return

    ground_truth_data = prepared_data["ground_truth_data"]
    targets_map = prepared_data["targets"]

    logging.info("\n>>> STEP 2: INICIALIZAÇÃO DAS ESTRUTURAS")
    experiments_data_map, results_data_map = initialize_experiments_maps(ground_truth_data)

    metrics = {
        "seed": config["seed"],
        "num_experiments": len(results_data_map)
    }

    if not is_smoke:
        check_nan_values(experiments_data_map)

        # 5. Execução dos Experimentos
        # EXP1 a EXP3 rodam padrão (sem hiperparâmetros customizados além do prompt)
        run_exp1(experiments_data_map, results_data_map, targets_map)
        run_exp2(experiments_data_map, results_data_map, targets_map)
        run_exp3(experiments_data_map, results_data_map, targets_map)
        # EXP4 agora recebe o dicionário de config para extrair os hiperparâmetros
        run_exp4(experiments_data_map, results_data_map, targets_map, config)

        # 6. Relatórios
        logging.info("\n>>> STEP 3: GERAÇÃO DE RELATÓRIOS FINAIS")
        summary_table = transform_results_to_table(results_data_map)
        logging.info("\n--- Tabela Resumo ---")
        logging.info(summary_table)

        summary_csv_path = os.path.join(output_dir, "summary_table.csv")
        summary_table.to_csv(summary_csv_path)
        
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
        logging.info("\n--- Melhores Resultados por Métrica ---")
        logging.info(best_results_df)

    else:
        logging.info(">>> SMOKE TEST: PULANDO EXECUÇÃO DOS EXPERIMENTOS REAIS")

    total_time = time.time() - start_time
    metrics["total_time_seconds"] = round(total_time, 2)
    
    save_metrics(metrics, output_dir)

if __name__ == "__main__":
    main()