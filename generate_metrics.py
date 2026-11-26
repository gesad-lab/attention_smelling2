from pathlib import Path
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

BASE_DIR = Path(__file__).resolve().parent
DATASETS_DIR = BASE_DIR / "datasets_csv"
OUTPUT_EXCEL = BASE_DIR / "metricas_consolidadas.xlsx"

DATASET_SPECS = [
    ("CrowdSmelling_GPT-4o", "crowdsmelling_4o.csv"),
    ("CrowdSmelling_GPT-5.1", "crowdsmelling_5-1.csv"),
    ("DACOS_GPT-4o", "dacos_4o.csv"),
    ("DACOS_GPT-5.1", "dacos_5-1.csv"),
]

EXP_COLS = [
    ("EXP1", "classificacao_exp1"),
    ("EXP2", "classificacao_exp2"),
    ("EXP3", "classificacao_exp3"),
]


def evaluate_slice(df: pd.DataFrame, pred_col: str) -> dict:
    """Calcula métricas de classificação e matriz de confusão para um recorte."""
    y_true = df["rotulo"].astype(int).values
    y_pred = df[pred_col].astype(int).values
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    auc = roc_auc_score(y_true, y_pred) if len(set(y_true)) > 1 else 0.5
    return {
        "N": int(len(y_true)),
        "Acertos": int(tp + tn),
        "Accuracy": round(float(accuracy_score(y_true, y_pred)), 6),
        "F1_Weighted": round(float(f1_score(y_true, y_pred, average="weighted", zero_division=0)), 6),
        "F1_Macro": round(float(f1_score(y_true, y_pred, average="macro", zero_division=0)), 6),
        "ROC_AUC": round(float(auc), 6),
        "Precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 6),
        "Recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 6),
        "TP": int(tp),
        "FP": int(fp),
        "FN": int(fn),
        "TN": int(tn),
    }


def evaluate_dataset(dataset_label: str, csv_path: Path) -> pd.DataFrame:
    """Gera a tabela de métricas (All + por code smell) para um CSV consolidado."""
    df = pd.read_csv(csv_path)
    smells = ["All"] + list(df["code_smell"].unique())
    rows = []
    for smell in smells:
        subset = df if smell == "All" else df[df["code_smell"] == smell]
        for exp_name, exp_col in EXP_COLS:
            metrics = evaluate_slice(subset, exp_col)
            rows.append({
                "Dataset": dataset_label,
                "Code Smell": smell,
                "Experimento": exp_name,
                **metrics,
            })
    return pd.DataFrame(rows)


def main() -> None:
    """Consolida as métricas limpas dos 4 datasets em metricas_consolidadas.xlsx."""
    all_tables = {}
    summary_frames = []
    for sheet_name, filename in DATASET_SPECS:
        df_metrics = evaluate_dataset(sheet_name, DATASETS_DIR / filename)
        all_tables[sheet_name] = df_metrics
        summary_frames.append(df_metrics)

    df_all = pd.concat(summary_frames, ignore_index=True)

    with pd.ExcelWriter(OUTPUT_EXCEL, engine="openpyxl") as writer:
        df_all.to_excel(writer, sheet_name="Resumo_Geral", index=False)
        for sheet_name, df_metrics in all_tables.items():
            df_metrics.to_excel(writer, sheet_name=sheet_name, index=False)

    print(f"Arquivo salvo: {OUTPUT_EXCEL} ({len(df_all)} linhas no Resumo_Geral)")


if __name__ == "__main__":
    main()
