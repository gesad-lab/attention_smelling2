import json
from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binomtest, chi2
from sklearn.linear_model import LinearRegression

# ==========================================================
# CONFIGURAÇÕES E CAMINHOS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_EXCEL = BASE_DIR / "cochran_results.xlsx"
OUTPUT_JSON = BASE_DIR / "cochran_results.json"
OUTPUT_MD = BASE_DIR / "relatorio_cochran.md"
ALPHA = 0.05
EXP_NAMES = ["EXP1", "EXP2", "EXP3"]  # EXP4 foi removido conforme solicitação


# ==========================================================
# FUNÇÕES ESTATÍSTICAS
# ==========================================================

def normalize_binary(val):
    """Converte valores diversos (True/False, 1/0, yes/no) para inteiro binário (1 ou 0)."""
    if pd.isna(val):
        return 0
    v = str(val).strip().lower()
    return 1 if v in ["true", "1", "yes", "1.0"] else 0


def significance_stars(p_val):
    if pd.isna(p_val):
        return ""
    if p_val < 0.001:
        return "*** (p < 0.001)"
    if p_val < 0.01:
        return "** (p < 0.01)"
    if p_val < 0.05:
        return "* (p < 0.05)"
    return "ns (p >= 0.05)"


def df_to_markdown_table(df):
    """Converte um DataFrame em tabela Markdown sem depender do pacote tabulate."""
    cols = list(df.columns)
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"] * len(cols)) + " |"
    body = []
    for _, row in df.iterrows():
        body.append("| " + " | ".join([str(row[c]) for c in cols]) + " |")
    return "\n".join([header, sep] + body)


def cochran_q_test(matrix):
    """
    Calcula o Teste Q de Cochran para uma matriz binária N x k.
    N: número de exemplos/instâncias (blocos)
    k: número de tratamentos/condições (colunas)
    Retorna: (Q, gl, p_value, col_sums, col_means)
    """
    X = np.asarray(matrix, dtype=float)
    N, k = X.shape
    if k < 2 or N == 0:
        return np.nan, 0, np.nan, [], []

    C = X.sum(axis=0)  # Soma de cada coluna (tratamento)
    R = X.sum(axis=1)  # Soma de cada linha (exemplo)

    numerator = k * (k - 1) * np.sum((C - np.mean(C)) ** 2)
    denominator = k * np.sum(R) - np.sum(R ** 2)

    gl = k - 1
    if denominator == 0:
        return 0.0, gl, 1.0, C.astype(int).tolist(), (X.mean(axis=0) * 100).round(2).tolist()

    Q = float(numerator / denominator)
    p_value = float(1.0 - chi2.cdf(Q, gl))

    return Q, gl, p_value, C.astype(int).tolist(), (X.mean(axis=0) * 100).round(2).tolist()


def mcnemar_pairwise_test(v1, v2):
    """
    Calcula o Teste de McNemar para dois vetores binários pareados (N exemplos).
    v1: condição A (0 ou 1)
    v2: condição B (0 ou 1)
    Retorna:
      a: ambos acertaram (1, 1)
      b: só A acertou (1, 0)
      c: só B acertou (0, 1)
      d: ambos erraram (0, 0)
      chi2_stat: estatística qui-quadrado (gl = 1)
      p_asymp: p-valor assintótico qui-quadrado
      p_exact: p-valor exato da distribuição binomial bicaudal
    """
    v1 = np.asarray(v1, dtype=int)
    v2 = np.asarray(v2, dtype=int)
    a = int(((v1 == 1) & (v2 == 1)).sum())
    b = int(((v1 == 1) & (v2 == 0)).sum())
    c = int(((v1 == 0) & (v2 == 1)).sum())
    d = int(((v1 == 0) & (v2 == 0)).sum())

    disc = b + c
    if disc == 0:
        return a, b, c, d, 0.0, 1.0, 1.0

    chi2_stat = float(((b - c) ** 2) / disc)
    p_asymp = float(1.0 - chi2.cdf(chi2_stat, 1))
    p_exact = float(binomtest(min(b, c), disc, 0.5, alternative="two-sided").pvalue)

    return a, b, c, d, chi2_stat, p_asymp, p_exact


def build_cochran_interpretation(target_type, labels, counts, pcts, Q, p_val):
    metric_label = "taxa de acerto (acurácia)" if target_type == "hits" else "proporção de predições positivas"
    details = ", ".join([f"{lbl}: {cnt} ({pct:.1f}%)" for lbl, cnt, pct in zip(labels, counts, pcts)])

    if p_val == 1.0 and Q == 0.0:
        return f"Desempenho idêntico / sem variação entre as condições ({details})."

    if p_val < ALPHA:
        max_idx = int(np.argmax(counts))
        min_idx = int(np.argmin(counts))
        best_lbl = labels[max_idx]
        worst_lbl = labels[min_idx]
        return (
            f"DIFERENÇA SIGNIFICATIVA na {metric_label} (p = {p_val:.4f} < 0.05). "
            f"Destaque para {best_lbl} ({counts[max_idx]} | {pcts[max_idx]:.1f}%) vs "
            f"{worst_lbl} ({counts[min_idx]} | {pcts[min_idx]:.1f}%). [{details}]"
        )
    else:
        return (
            f"Sem diferença estatisticamente significativa na {metric_label} (p = {p_val:.4f} >= 0.05). "
            f"As variações observadas são consistentes com o acaso. [{details}]"
        )


def build_mcnemar_interpretation(lbl_a, lbl_b, a, b, c, d, chi2_val, p_val):
    total_a = a + b
    total_b = a + c
    disc = b + c
    if disc == 0:
        return f"Concordância total: ambos acertaram {a} e erraram {d} instâncias (nenhuma divergência)."

    if p_val < ALPHA:
        if b > c:
            winner = lbl_a
            diff = b - c
        else:
            winner = lbl_b
            diff = c - b
        return (
            f"DIFERENÇA SIGNIFICATIVA (p = {p_val:.4f} < 0.05). "
            f"{winner} superou o adversário em {diff} instâncias discordantes líquidas "
            f"(b={b} vs c={c}, total divergências={disc})."
        )
    else:
        return (
            f"Sem diferença estatisticamente significativa (p = {p_val:.4f} >= 0.05). "
            f"A discordância observada ({lbl_a}={b} vs {lbl_b}={c}) é compatível com flutuação aleatória."
        )


# ==========================================================
# AVALIAÇÃO: COCHRAN E MCNEMAR
# ==========================================================

def evaluate_cochran_block(dataset_name, smell_data_map, exp_names, target_type="hits"):
    rows = []
    k_exps = len(exp_names)
    matrix_key_4o = "H_4o" if target_type == "hits" else "P_4o"
    matrix_key_51 = "H_51" if target_type == "hits" else "P_51"

    for smell_name, d in smell_data_map.items():
        N = len(d["y"])
        M_4o = d[matrix_key_4o]
        M_51 = d[matrix_key_51]

        # 1. Entre Experimentos - GPT-4o
        q4o, gl4o, p4o, c4o, pct4o = cochran_q_test(M_4o)
        rows.append({
            "Dataset": dataset_name,
            "Code Smell": smell_name,
            "N (Exemplos)": N,
            "Tipo de Comparação": "Entre Experimentos (Por Modelo)",
            "Recorte / Condições": f"GPT-4o ({' vs '.join(exp_names)})",
            "k (Grupos)": k_exps,
            "gl": gl4o,
            "Contagem por Grupo": " | ".join([f"{e}: {c}" for e, c in zip(exp_names, c4o)]),
            "Taxa (%) por Grupo": " | ".join([f"{e}: {p:.1f}%" for e, p in zip(exp_names, pct4o)]),
            "Estatística Q": round(q4o, 4),
            "p-valor": round(p4o, 6),
            "Significativo (p < 0.05)": "Sim" if p4o < ALPHA else "Não",
            "Nível": significance_stars(p4o),
            "Interpretação": build_cochran_interpretation(target_type, exp_names, c4o, pct4o, q4o, p4o)
        })

        # 2. Entre Experimentos - GPT-5.1
        q51, gl51, p51, c51, pct51 = cochran_q_test(M_51)
        rows.append({
            "Dataset": dataset_name,
            "Code Smell": smell_name,
            "N (Exemplos)": N,
            "Tipo de Comparação": "Entre Experimentos (Por Modelo)",
            "Recorte / Condições": f"GPT-5.1 ({' vs '.join(exp_names)})",
            "k (Grupos)": k_exps,
            "gl": gl51,
            "Contagem por Grupo": " | ".join([f"{e}: {c}" for e, c in zip(exp_names, c51)]),
            "Taxa (%) por Grupo": " | ".join([f"{e}: {p:.1f}%" for e, p in zip(exp_names, pct51)]),
            "Estatística Q": round(q51, 4),
            "p-valor": round(p51, 6),
            "Significativo (p < 0.05)": "Sim" if p51 < ALPHA else "Não",
            "Nível": significance_stars(p51),
            "Interpretação": build_cochran_interpretation(target_type, exp_names, c51, pct51, q51, p51)
        })

        # 3. Global (Modelo x Experimento)
        M_global = np.hstack([M_4o, M_51])
        global_labels = [f"4o-{e}" for e in exp_names] + [f"5.1-{e}" for e in exp_names]
        qg, glg, pg, cg, pctg = cochran_q_test(M_global)
        rows.append({
            "Dataset": dataset_name,
            "Code Smell": smell_name,
            "N (Exemplos)": N,
            "Tipo de Comparação": "Global (Modelo x Experimento)",
            "Recorte / Condições": f"Todos (4o e 5.1 x {exp_names[0]}..{exp_names[-1]})",
            "k (Grupos)": k_exps * 2,
            "gl": glg,
            "Contagem por Grupo": " | ".join([f"{lbl}: {c}" for lbl, c in zip(global_labels, cg)]),
            "Taxa (%) por Grupo": " | ".join([f"{lbl}: {p:.1f}%" for lbl, p in zip(global_labels, pctg)]),
            "Estatística Q": round(qg, 4),
            "p-valor": round(pg, 6),
            "Significativo (p < 0.05)": "Sim" if pg < ALPHA else "Não",
            "Nível": significance_stars(pg),
            "Interpretação": build_cochran_interpretation(target_type, global_labels, cg, pctg, qg, pg)
        })

        # 4. Entre Modelos por Experimento (GPT-4o vs GPT-5.1 em cada EXP)
        for idx, exp_lbl in enumerate(exp_names):
            M_pair = np.column_stack([M_4o[:, idx], M_51[:, idx]])
            pair_labels = [f"4o-{exp_lbl}", f"5.1-{exp_lbl}"]
            qm, glm, pm, cm, pctm = cochran_q_test(M_pair)
            rows.append({
                "Dataset": dataset_name,
                "Code Smell": smell_name,
                "N (Exemplos)": N,
                "Tipo de Comparação": "Entre Modelos (Por Experimento)",
                "Recorte / Condições": f"GPT-4o vs GPT-5.1 no {exp_lbl}",
                "k (Grupos)": 2,
                "gl": glm,
                "Contagem por Grupo": f"4o: {cm[0]} | 5.1: {cm[1]}",
                "Taxa (%) por Grupo": f"4o: {pctm[0]:.1f}% | 5.1: {pctm[1]:.1f}%",
                "Estatística Q": round(qm, 4),
                "p-valor": round(pm, 6),
                "Significativo (p < 0.05)": "Sim" if pm < ALPHA else "Não",
                "Nível": significance_stars(pm),
                "Interpretação": build_cochran_interpretation(target_type, pair_labels, cm, pctm, qm, pm)
            })

    return pd.DataFrame(rows)


def evaluate_mcnemar_block(dataset_name, smell_data_map, exp_names):
    """
    Executa todos os testes par a par de McNemar (gl = 1):
    1. Pares de Experimentos dentro do GPT-4o (EXP1 vs EXP2, EXP1 vs EXP3, EXP2 vs EXP3)
    2. Pares de Experimentos dentro do GPT-5.1 (EXP1 vs EXP2, EXP1 vs EXP3, EXP2 vs EXP3)
    3. Comparação Direta entre Modelos (GPT-4o vs GPT-5.1 em cada EXP)
    """
    rows = []
    exp_pairs = list(combinations(range(len(exp_names)), 2))

    for smell_name, d in smell_data_map.items():
        N = len(d["y"])
        H_4o = d["H_4o"]
        H_51 = d["H_51"]

        # 1. Pares de Experimentos dentro do GPT-4o
        for idx_a, idx_b in exp_pairs:
            exp_a = exp_names[idx_a]
            exp_b = exp_names[idx_b]
            v_a = H_4o[:, idx_a]
            v_b = H_4o[:, idx_b]
            a, b, c, d_err, chi2_stat, p_asymp, p_exact = mcnemar_pairwise_test(v_a, v_b)
            pct_a = (v_a.sum() / N) * 100
            pct_b = (v_b.sum() / N) * 100
            rows.append({
                "Dataset": dataset_name,
                "Code Smell": smell_name,
                "N (Exemplos)": N,
                "Tipo de Comparação": "Entre Experimentos (GPT-4o)",
                "Tratamento A": f"GPT-4o {exp_a}",
                "Tratamento B": f"GPT-4o {exp_b}",
                "Acertos A": int(v_a.sum()),
                "Taxa A (%)": round(pct_a, 1),
                "Acertos B": int(v_b.sum()),
                "Taxa B (%)": round(pct_b, 1),
                "Ambos Acertaram (a)": a,
                "Só A Acertou (b)": b,
                "Só B Acertou (c)": c,
                "Ambos Erraram (d)": d_err,
                "Discordantes (b+c)": b + c,
                "Qui-Quadrado (χ²)": round(chi2_stat, 4),
                "gl": 1,
                "p-valor (Assintótico)": round(p_asymp, 6),
                "p-valor (Exato Binomial)": round(p_exact, 6),
                "Significativo (p < 0.05)": "Sim" if p_exact < ALPHA else "Não",
                "Nível": significance_stars(p_exact),
                "Interpretação": build_mcnemar_interpretation(f"GPT-4o {exp_a}", f"GPT-4o {exp_b}", a, b, c, d_err, chi2_stat, p_exact)
            })

        # 2. Pares de Experimentos dentro do GPT-5.1
        for idx_a, idx_b in exp_pairs:
            exp_a = exp_names[idx_a]
            exp_b = exp_names[idx_b]
            v_a = H_51[:, idx_a]
            v_b = H_51[:, idx_b]
            a, b, c, d_err, chi2_stat, p_asymp, p_exact = mcnemar_pairwise_test(v_a, v_b)
            pct_a = (v_a.sum() / N) * 100
            pct_b = (v_b.sum() / N) * 100
            rows.append({
                "Dataset": dataset_name,
                "Code Smell": smell_name,
                "N (Exemplos)": N,
                "Tipo de Comparação": "Entre Experimentos (GPT-5.1)",
                "Tratamento A": f"GPT-5.1 {exp_a}",
                "Tratamento B": f"GPT-5.1 {exp_b}",
                "Acertos A": int(v_a.sum()),
                "Taxa A (%)": round(pct_a, 1),
                "Acertos B": int(v_b.sum()),
                "Taxa B (%)": round(pct_b, 1),
                "Ambos Acertaram (a)": a,
                "Só A Acertou (b)": b,
                "Só B Acertou (c)": c,
                "Ambos Erraram (d)": d_err,
                "Discordantes (b+c)": b + c,
                "Qui-Quadrado (χ²)": round(chi2_stat, 4),
                "gl": 1,
                "p-valor (Assintótico)": round(p_asymp, 6),
                "p-valor (Exato Binomial)": round(p_exact, 6),
                "Significativo (p < 0.05)": "Sim" if p_exact < ALPHA else "Não",
                "Nível": significance_stars(p_exact),
                "Interpretação": build_mcnemar_interpretation(f"GPT-5.1 {exp_a}", f"GPT-5.1 {exp_b}", a, b, c, d_err, chi2_stat, p_exact)
            })

        # 3. Comparação Direta entre Modelos (GPT-4o vs GPT-5.1 no mesmo EXP)
        for idx, exp_lbl in enumerate(exp_names):
            v_a = H_4o[:, idx]
            v_b = H_51[:, idx]
            a, b, c, d_err, chi2_stat, p_asymp, p_exact = mcnemar_pairwise_test(v_a, v_b)
            pct_a = (v_a.sum() / N) * 100
            pct_b = (v_b.sum() / N) * 100
            rows.append({
                "Dataset": dataset_name,
                "Code Smell": smell_name,
                "N (Exemplos)": N,
                "Tipo de Comparação": "Entre Modelos (Por Experimento)",
                "Tratamento A": f"GPT-4o {exp_lbl}",
                "Tratamento B": f"GPT-5.1 {exp_lbl}",
                "Acertos A": int(v_a.sum()),
                "Taxa A (%)": round(pct_a, 1),
                "Acertos B": int(v_b.sum()),
                "Taxa B (%)": round(pct_b, 1),
                "Ambos Acertaram (a)": a,
                "Só A Acertou (b)": b,
                "Só B Acertou (c)": c,
                "Ambos Erraram (d)": d_err,
                "Discordantes (b+c)": b + c,
                "Qui-Quadrado (χ²)": round(chi2_stat, 4),
                "gl": 1,
                "p-valor (Assintótico)": round(p_asymp, 6),
                "p-valor (Exato Binomial)": round(p_exact, 6),
                "Significativo (p < 0.05)": "Sim" if p_exact < ALPHA else "Não",
                "Nível": significance_stars(p_exact),
                "Interpretação": build_mcnemar_interpretation(f"GPT-4o {exp_lbl}", f"GPT-5.1 {exp_lbl}", a, b, c, d_err, chi2_stat, p_exact)
            })

    return pd.DataFrame(rows)


# ==========================================================
# EQUAÇÕES DE PROBABILIDADE (BASE: LONG METHOD)
# ==========================================================

def _fit_dataset_equation(ds_label, data_map, smell_names):
    """Ajusta regressão linear para probabilidade de acerto com base em Long Method + GPT-4o + EXP1."""
    records = []
    for s_name in smell_names:
        d = data_map[s_name]
        for i in range(len(d["y"])):
            for e_idx, e_name in enumerate(EXP_NAMES):
                records.append({"smell": s_name, "model": "GPT-4o", "exp": e_name, "hit": d["H_4o"][i, e_idx]})
                records.append({"smell": s_name, "model": "GPT-5.1", "exp": e_name, "hit": d["H_51"][i, e_idx]})

    df = pd.DataFrame(records)
    df["exp2"] = (df["exp"] == "EXP2").astype(int)
    df["exp3"] = (df["exp"] == "EXP3").astype(int)
    df["gpt51"] = (df["model"] == "GPT-5.1").astype(int)
    s2_name, s3_name = smell_names[1], smell_names[2]
    df["smell2"] = (df["smell"] == s2_name).astype(int)
    df["smell3"] = (df["smell"] == s3_name).astype(int)

    reg = LinearRegression().fit(df[["exp2", "exp3", "gpt51", "smell2", "smell3"]], df["hit"])
    terms = [
        ("EXP2", float(reg.coef_[0]), "Variação na probabilidade de acerto ao usar o prompt do EXP2 em vez do EXP1."),
        ("EXP3", float(reg.coef_[1]), "Variação na probabilidade de acerto ao usar o prompt do EXP3 em vez do EXP1."),
        ("GPT-5.1", float(reg.coef_[2]), "Variação na probabilidade de acerto ao trocar GPT-4o por GPT-5.1."),
        (s2_name, float(reg.coef_[3]), f"Diferença de probabilidade de acerto em {s2_name} comparado a {smell_names[0]}."),
        (s3_name, float(reg.coef_[4]), f"Diferença de probabilidade de acerto em {s3_name} comparado a {smell_names[0]}."),
    ]
    rows = [{
        "Dataset": ds_label,
        "Termo": f"Intercepto (Base: {smell_names[0]} + GPT-4o + EXP1)",
        "Coeficiente": round(float(reg.intercept_), 4),
        "Impacto (%)": f"{reg.intercept_ * 100:+.2f}%",
        "Interpretação": f"Taxa de acerto esperada no caso de referência: {smell_names[0]} analisado pelo GPT-4o no EXP1.",
    }]
    for term, coef, interp in terms:
        rows.append({
            "Dataset": ds_label,
            "Termo": term,
            "Coeficiente": round(coef, 4),
            "Impacto (%)": f"{coef * 100:+.2f}%",
            "Interpretação": interp,
        })
    return rows, float(reg.intercept_), terms


def fit_linear_probability_equations(cs_map, dacos_man_map):
    """
    Ajusta modelos de regressão linear para extrair a equação de probabilidade de acerto.
    Em todos os modelos, a categoria BASE é Long Method + GPT-4o + EXP1.
    """
    cs_rows, cs_int, cs_terms = _fit_dataset_equation(
        "CrowdSmelling", cs_map, ["Long Method", "God Class", "Feature Envy"]
    )
    d_rows, d_int, d_terms = _fit_dataset_equation(
        "DACOS (Validação Manual)", dacos_man_map, ["Long Method", "Long Parameter List", "Multifaceted Abstraction"]
    )
    equations_meta = {
        "CrowdSmelling": (cs_int, cs_terms),
        "DACOS (Validação Manual)": (d_int, d_terms),
    }
    return pd.DataFrame(cs_rows + d_rows), equations_meta


def format_latex_equation(intercept, terms):
    """Formata a equação de probabilidade estimada em LaTeX."""
    parts = [f"{intercept:.4f}"]
    for name, coef, _ in terms:
        sign = "+" if coef >= 0 else "-"
        clean_name = name.replace(" ", "")
        parts.append(f"{sign} {abs(coef):.4f} \\cdot \\text{{{clean_name}}}")
    return "$$\\hat{P}(\\text{Acerto}) = " + " ".join(parts) + "$$"


# ==========================================================
# CARREGAMENTO DOS DADOS CONSOLIDADOS (datasets_csv)
# ==========================================================

def load_consolidated_dataset(csv_4o_path, csv_51_path, smell_names):
    """Carrega dados pareados de GPT-4o e GPT-5.1 a partir dos CSVs consolidados."""
    df4o = pd.read_csv(csv_4o_path)
    df51 = pd.read_csv(csv_51_path)

    if len(df4o) != len(df51):
        raise ValueError(f"Tamanhos divergentes entre {csv_4o_path} ({len(df4o)}) e {csv_51_path} ({len(df51)}).")
    if not df4o["code_smell"].equals(df51["code_smell"]):
        raise ValueError(f"Ordem de code_smell divergente entre {csv_4o_path} e {csv_51_path}.")
    if not df4o["rotulo"].equals(df51["rotulo"]):
        raise ValueError(f"Rótulos divergentes entre {csv_4o_path} e {csv_51_path}.")

    exp_cols = ["classificacao_exp1", "classificacao_exp2", "classificacao_exp3"]
    raw_map = {}
    for s_name in smell_names:
        sub4 = df4o[df4o["code_smell"] == s_name]
        sub5 = df51[df51["code_smell"] == s_name]
        y_true = sub4["rotulo"].apply(normalize_binary).values
        P_4o = sub4[exp_cols].apply(lambda col: col.apply(normalize_binary)).values
        P_51 = sub5[exp_cols].apply(lambda col: col.apply(normalize_binary)).values
        H_4o = (P_4o == y_true[:, None]).astype(int)
        H_51 = (P_51 == y_true[:, None]).astype(int)
        raw_map[s_name] = {"y": y_true, "P_4o": P_4o, "P_51": P_51, "H_4o": H_4o, "H_51": H_51}

    ordered_map = {
        "All": {
            "y": np.concatenate([raw_map[s]["y"] for s in smell_names]),
            "P_4o": np.vstack([raw_map[s]["P_4o"] for s in smell_names]),
            "P_51": np.vstack([raw_map[s]["P_51"] for s in smell_names]),
            "H_4o": np.vstack([raw_map[s]["H_4o"] for s in smell_names]),
            "H_51": np.vstack([raw_map[s]["H_51"] for s in smell_names]),
        }
    }
    for s_name in smell_names:
        ordered_map[s_name] = raw_map[s_name]
    return ordered_map


def _build_mcnemar_bullets(df_mcnemar):
    sig = df_mcnemar[df_mcnemar["Significativo (p < 0.05)"] == "Sim"]
    if sig.empty:
        return ["- Nenhuma comparação par a par atingiu significância estatística ($p < 0.05$)."]
    bullets = []
    for _, r in sig.iterrows():
        bullets.append(
            f"- **[{r['Code Smell']}] {r['Tratamento A']} ({r['Taxa A (%)']}%) vs {r['Tratamento B']} ({r['Taxa B (%)']}%)**: "
            f"$\\chi^2 = {r['Qui-Quadrado (χ²)']:.4f}$, $gl = 1$, **$p = {r['p-valor (Exato Binomial)']:.6f}$** ({r['Nível']}) — "
            f"Ambos acertaram: {r['Ambos Acertaram (a)']}, Só A: {r['Só A Acertou (b)']}, Só B: {r['Só B Acertou (c)']}, Ambos erraram: {r['Ambos Erraram (d)']}. "
            f"{r['Interpretação']}"
        )
    return bullets


# ==========================================================
# EXECUÇÃO PRINCIPAL
# ==========================================================

def main():
    cs_smells = ["Long Method", "God Class", "Feature Envy"]
    dacos_smells = ["Long Method", "Long Parameter List", "Multifaceted Abstraction"]

    cs_map = load_consolidated_dataset(
        BASE_DIR / "datasets_csv" / "crowdsmelling_4o.csv",
        BASE_DIR / "datasets_csv" / "crowdsmelling_5-1.csv",
        cs_smells,
    )
    dacos_man_map = load_consolidated_dataset(
        BASE_DIR / "datasets_csv" / "dacos_4o.csv",
        BASE_DIR / "datasets_csv" / "dacos_5-1.csv",
        dacos_smells,
    )

    n_cs = len(cs_map["All"]["y"])
    n_dacos = len(dacos_man_map["All"]["y"])

    # 1. Teste Q de Cochran (k=3 tratamentos, gl=2)
    df_cs_cochran = evaluate_cochran_block("CrowdSmelling", cs_map, EXP_NAMES, target_type="hits")
    df_dacos_man_cochran = evaluate_cochran_block("DACOS (Validação Manual)", dacos_man_map, EXP_NAMES, target_type="hits")
    df_cs_preds = evaluate_cochran_block("CrowdSmelling", cs_map, EXP_NAMES, target_type="preds")
    df_dacos_preds = evaluate_cochran_block("DACOS (Validação Manual)", dacos_man_map, EXP_NAMES, target_type="preds")

    # 2. Teste de McNemar Par a Par (gl=1)
    df_cs_mcnemar = evaluate_mcnemar_block("CrowdSmelling", cs_map, EXP_NAMES)
    df_dacos_man_mcnemar = evaluate_mcnemar_block("DACOS (Validação Manual)", dacos_man_map, EXP_NAMES)

    # 3. Equações de Probabilidade Linear (Base: Long Method)
    df_equations, eq_meta = fit_linear_probability_equations(cs_map, dacos_man_map)

    # 4. Aba Guia Explicativo
    guia_df = pd.DataFrame([
        {"Item": "Objetivo dos Testes", "Descrição": "Avaliar se existem diferenças estatisticamente significativas entre modelos e experimentos nos CSVs consolidados (CrowdSmelling N=79 sem duplicatas e DACOS Validação Manual N=80, EXP1–EXP3)."},
        {"Item": "Teste Q de Cochran (k >= 3)", "Descrição": "Compara k tratamentos pareados simultaneamente (ex: EXP1 vs EXP2 vs EXP3 com gl = k - 1 = 2). Avalia se há variação global entre os prompts."},
        {"Item": "Teste de McNemar (k = 2)", "Descrição": "Compara exatamente 2 condições pareadas (gl = 1). Avalia a assimetria entre as discordâncias (b vs c) via qui-quadrado assintótico e distribuição binomial exata."},
        {"Item": "Por que gl = 1 no McNemar?", "Descrição": "O teste avalia apenas 1 hipótese direta (A vs B). Com o total de discordâncias b + c fixado, sabendo uma célula a outra está matematicamente determinada (2 categorias - 1 restrição = 1 gl)."},
        {"Item": "Equação de Probabilidade (Base: Long Method)", "Descrição": "Modelo linear ajustado usando Long Method como categoria de referência (dummy = 0), permitindo interpretar diretamente o ganho ou perda de cada smell, modelo e prompt."},
        {"Item": "Padronização dos Datasets", "Descrição": "CrowdSmelling sem duplicatas (42 Long Method + 9 God Class + 28 Feature Envy = 79); DACOS com rótulo da validação manual (25 Long Method + 22 Long Parameter List + 33 Multifaceted Abstraction = 80)."},
        {"Item": "Regra de Decisão (alfa = 0.05)", "Descrição": "p < 0.05 rejeita a hipótese nula de igualdade e confirma que a diferença observada é estatisticamente válida (* p<0.05, ** p<0.01, *** p<0.001)."},
    ])

    # 5. Salvar em Excel
    with pd.ExcelWriter(OUTPUT_EXCEL, engine="openpyxl") as writer:
        guia_df.to_excel(writer, sheet_name="Guia_Explicativo", index=False)
        df_equations.to_excel(writer, sheet_name="Equacoes_Probabilidade", index=False)
        df_cs_cochran.to_excel(writer, sheet_name="CrowdSmelling_Cochran", index=False)
        df_cs_mcnemar.to_excel(writer, sheet_name="CrowdSmelling_McNemar", index=False)
        df_dacos_man_cochran.to_excel(writer, sheet_name="DACOS_Cochran_ValManual", index=False)
        df_dacos_man_mcnemar.to_excel(writer, sheet_name="DACOS_McNemar_ValManual", index=False)
        df_cs_preds.to_excel(writer, sheet_name="CrowdSmelling_Predicoes", index=False)
        df_dacos_preds.to_excel(writer, sheet_name="DACOS_Predicoes", index=False)

    # 6. Salvar em JSON
    json_payload = {
        "metadata": {
            "tests_included": ["Cochran's Q Test", "McNemar's Pairwise Test", "Linear Probability Model"],
            "alpha": ALPHA,
            "experiments_evaluated": EXP_NAMES,
            "baseline_smell": "Long Method",
            "baseline_model": "GPT-4o",
            "baseline_exp": "EXP1",
            "datasets": {
                "CrowdSmelling": {
                    "total_instances": n_cs,
                    **{s: int(len(cs_map[s]["y"])) for s in cs_smells},
                },
                "DACOS_ValManual": {
                    "total_instances": n_dacos,
                    **{s: int(len(dacos_man_map[s]["y"])) for s in dacos_smells},
                },
            },
        },
        "probability_equations": df_equations.to_dict(orient="records"),
        "crowdsmelling": {
            "cochran_hits": df_cs_cochran.to_dict(orient="records"),
            "mcnemar_hits": df_cs_mcnemar.to_dict(orient="records"),
            "cochran_predictions": df_cs_preds.to_dict(orient="records"),
        },
        "dacos_manual": {
            "cochran_hits": df_dacos_man_cochran.to_dict(orient="records"),
            "mcnemar_hits": df_dacos_man_mcnemar.to_dict(orient="records"),
            "cochran_predictions": df_dacos_preds.to_dict(orient="records"),
        },
    }
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(json_payload, f, indent=4, ensure_ascii=False)

    # 7. Salvar Relatório Explicativo em Markdown
    cs_eq_latex = format_latex_equation(*eq_meta["CrowdSmelling"])
    dacos_eq_latex = format_latex_equation(*eq_meta["DACOS (Validação Manual)"])

    cochran_cols = [
        "Code Smell", "Tipo de Comparação", "Recorte / Condições", "Contagem por Grupo",
        "Taxa (%) por Grupo", "Estatística Q", "gl", "p-valor", "Nível",
    ]
    mcnemar_cols = [
        "Code Smell", "Tratamento A", "Tratamento B", "Taxa A (%)", "Taxa B (%)",
        "Só A Acertou (b)", "Só B Acertou (c)", "Qui-Quadrado (χ²)", "p-valor (Exato Binomial)", "Nível",
    ]

    md_lines = [
        "# Relatório Estatístico — Cochran Q, McNemar e Equações de Probabilidade",
        "",
        "Este relatório apresenta a análise estatística completa comparando os experimentos **EXP1, EXP2 e EXP3** "
        "(com **EXP4 removido** para padronização uniforme), os modelos **GPT-4o vs GPT-5.1**, e os Code Smells nos CSVs consolidados "
        f"**CrowdSmelling** ($N={n_cs}$, sem duplicatas) e **DACOS Validação Manual** ($N={n_dacos}$).",
        "",
        "---",
        "",
        "## 1. Equações de Probabilidade de Acerto (Base: Long Method)",
        "",
        "Os modelos lineares abaixo definem como caso base (intercepto):",
        "- **Code Smell**: `Long Method`",
        "- **Modelo**: `GPT-4o`",
        "- **Experimento**: `EXP1`",
        "",
        f"### A. CrowdSmelling ($N={n_cs}$ instâncias $\\times 6$ condições $= {n_cs * 6}$ observações):",
        cs_eq_latex,
        "",
        f"### B. DACOS Validação Manual ($N={n_dacos}$ instâncias $\\times 6$ condições $= {n_dacos * 6}$ observações):",
        dacos_eq_latex,
        "",
        "---",
        "",
        "## 2. Teste de McNemar Par a Par ($gl = 1$)",
        "",
        "O Teste de McNemar analisa especificamente os casos de **discordância** entre pares de tratamentos.",
        "",
        "### CrowdSmelling — Comparações Significativas ($p < 0.05$):",
        "",
        *_build_mcnemar_bullets(df_cs_mcnemar),
        "",
        "### Tabela Completa — Teste de McNemar no CrowdSmelling:",
        "",
        df_to_markdown_table(df_cs_mcnemar[mcnemar_cols]),
        "",
        "### DACOS (Validação Manual) — Comparações Significativas ($p < 0.05$):",
        "",
        *_build_mcnemar_bullets(df_dacos_man_mcnemar),
        "",
        "### Tabela Completa — Teste de McNemar no DACOS (Validação Manual):",
        "",
        df_to_markdown_table(df_dacos_man_mcnemar[mcnemar_cols]),
        "",
        "---",
        "",
        "## 3. Teste Q de Cochran ($k=3, gl=2$)",
        "",
        f"### CrowdSmelling ($N={n_cs}$) — Acertos:",
        "",
        df_to_markdown_table(df_cs_cochran[cochran_cols]),
        "",
        f"### DACOS Validação Manual ($N={n_dacos}$) — Acertos:",
        "",
        df_to_markdown_table(df_dacos_man_cochran[cochran_cols]),
    ]

    Path(OUTPUT_MD).write_text("\n".join(md_lines), encoding="utf-8")

    print("Execução concluída com sucesso:")
    print(f"  [+] Planilha Excel : {OUTPUT_EXCEL}")
    print(f"  [+] Arquivo JSON   : {OUTPUT_JSON}")
    print(f"  [+] Relatório MD   : {OUTPUT_MD}")


if __name__ == "__main__":
    main()
