# Consolidação das Evidências — Evolução dos Prompts (`EXP1 → EXP2 → EXP3`) e Comparação entre Modelos (`GPT-4o` vs `GPT-5.1`)

Este documento consolida objetivamente o que **é estatisticamente comprovado** ($p < 0,05$ nos testes **Q de Cochran** e **McNemar exato**) e o que é apenas tendência ou estabilidade, a partir dos datasets limpos em [`datasets_csv/`](file:///c:/ic/datasets_csv) e dos resultados em [`cochran_results.json`](file:///c:/ic/cochran_results.json) e [`analise_resultados.md`](file:///c:/ic/analise_resultados.md).

---

## 1. Há melhora ao longo dos experimentos (`EXP1 → EXP2 → EXP3`) em cada smell?

### 1.1. CrowdSmelling ($N = 79$)

| Code Smell | Modelo | Taxa de Acerto (`EXP1 → EXP2 → EXP3`) | AUC (`EXP1 → EXP2 → EXP3`) | Cochran Q ($gl=2$) | McNemar Par a Par ($p_{\text{exato}}$) | Veredito Objetivo |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| **All** ($N=79$) | **GPT-4o** | `50.6% → 69.6% → 73.4%` | `0.500 → 0.690 → 0.682` | **$Q=15.0811, p=0.000531$ (`***`)** | `1 vs 2`: **$p=0.000275$ (`***`)**<br>`1 vs 3`: **$p=0.002935$ (`**`)**<br>`2 vs 3`: $p=0.6776$ (`ns`) | **SIM — Melhora real.** O ganho consolidado ocorre já no `EXP2` (`16` vs `1`). `EXP3` mantém o ganho sobre `EXP1`, mas não supera `EXP2`. |
| **All** ($N=79$) | **GPT-5.1** | `59.5% → 59.5% → 67.1%` | `0.605 → 0.660 → 0.723` | $Q=2.7692, p=0.250420$ (`ns`) | Todos `ns` ($p \ge 0.0703$) | **NÃO (estatisticamente).** Melhora numérica apenas no `EXP3` (e subida de `AUC`), mas sem significância global. |
| **Long Method** ($N=42$) | **GPT-4o** | `61.9% → 78.6% → 71.4%` | `0.636 → 0.796 → 0.727` | **$Q=8.2222, p=0.016390$ (`*`)** | `1 vs 2`: **$p=0.015625$ (`*`)**<br>`1 vs 3`: $p=0.2188$ (`ns`)<br>`2 vs 3`: $p=0.3750$ (`ns`) | **SIM (pico no `EXP2`).** Prompt especializado (`EXP2`) reduz falsos positivos mantendo `Recall=100%`; `EXP3` recua levemente. |
| **Long Method** ($N=42$) | **GPT-5.1** | `73.8% → 78.6% → 90.5%` | `0.750 → 0.775 → 0.900` | $Q=3.9000, p=0.142274$ (`ns`) | `2 vs 3`: $p=0.0625$ (`ns`)<br>`1 vs 3`: $p=0.1185$ (`ns`) | **NÃO comprovado (tendência forte).** Salto visual expressivo (`+16.7 p.p.`), porém limítrofe/não significativo. |
| **God Class** ($N=9$) | **GPT-4o** | `66.7% → 88.9% → 100.0%` | `0.607 → 0.750 → 1.000` | $Q=4.6667, p=0.096972$ (`ns`) | Todos `ns` ($p \ge 0.2500$) | **NÃO comprovado ($N$ pequeno).** Atinge `100%` no `EXP3`, mas $N=9$ impede significância estatística. |
| **God Class** ($N=9$) | **GPT-5.1** | `88.9% → 44.4% → 66.7%` | `0.929 → 0.643 → 0.786` | **$Q=6.0000, p=0.049787$ (`*`)** | `1 vs 2`: $p=0.1250$ (`ns`) | **PIORA no `EXP2`.** Variação significativa negativa pela queda acentuada de sensibilidade no `EXP2` (`5 FN`). |
| **Feature Envy** ($N=28$) | **GPT-4o** | `28.6% → 50.0% → 67.9%` | `0.500 → 0.613 → 0.513` | **$Q=7.2800, p=0.026252$ (`*`)** | `1 vs 3`: **$p=0.043285$ (`*`)**<br>`1 vs 2`: $p=0.0703$ (`ns`) | **SIM em acurácia (ressalva na AUC).** Sai de `0 TP` no `EXP1` para `18 TP` no `EXP3`, mas com `7/8` falsos positivos (`AUC=0.513`). `EXP2` tem melhor equilíbrio (`AUC=0.613`). |
| **Feature Envy** ($N=28$) | **GPT-5.1** | `28.6% → 35.7% → 32.1%` | `0.500 → 0.550 → 0.525` | $Q=3.0000, p=0.223130$ (`ns`) | Todos `ns` ($p \ge 0.5000$) | **NÃO.** Permanece quase inoperante (`0–2 TP`, `Recall ≤ 10%`). |

---

### 1.2. DACOS — Validação Manual ($N = 80$)

| Code Smell | Modelo | Taxa de Acerto (`EXP1 → EXP2 → EXP3`) | AUC (`EXP1 → EXP2 → EXP3`) | Cochran Q ($gl=2$) | McNemar Par a Par ($p_{\text{exato}}$) | Veredito Objetivo |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| **All** ($N=80$) | **GPT-4o** | `83.8% → 87.5% → 77.5%` | `0.833 → 0.865 → 0.766` | $Q=5.7647, p=0.056003$ (`ns`) | `2 vs 3`: **$p=0.007812$ (`**`)**<br>`1 vs 2`: $p=0.6072$ (`ns`) | **NÃO melhora; PIORA no `EXP3`.** `EXP2` não difere do `EXP1`, mas `EXP3` cai significativamente em relação ao `EXP2` (`8` pioras vs `0` melhoras). |
| **All** ($N=80$) | **GPT-5.1** | `80.0% → 85.0% → 87.5%` | `0.787 → 0.813 → 0.844` | $Q=4.3077, p=0.116037$ (`ns`) | Todos `ns` ($p \ge 0.1094$) | **NÃO comprovado (tendência positiva).** Crescimento contínuo de `+7.5 p.p.`, sem significância estatística. |
| **Long Method** ($N=25$) | **GPT-4o** | `80.0% → 100.0% → 80.0%` | `0.833 → 1.000 → 0.817` | **$Q=8.3333, p=0.015504$ (`*`)** | `1 vs 2`: $p=0.0625$ (`ns`)<br>`2 vs 3`: $p=0.0625$ (`ns`) | **SIM no `EXP2`, seguido de PIORA no `EXP3`.** Variação significativa: zera erros no `EXP2` (`100%`) e volta a `80%` no `EXP3`. |
| **Long Method** ($N=25$) | **GPT-5.1** | `84.0% → 88.0% → 96.0%` | `0.867 → 0.850 → 0.950` | $Q=1.7500, p=0.416862$ (`ns`) | Todos `ns` ($p \ge 0.3750$) | **NÃO comprovado (tendência positiva).** Chega a `96%` com `FP=0`, mas apenas `3` acertos a mais que no `EXP1`. |
| **Long Parameter List** ($N=22$) | **GPT-4o** | `100.0% → 100.0% → 100.0%` | `1.000 → 1.000 → 1.000` | $Q=0.0000, p=1.000000$ (`ns`) | Todos `ns` ($p=1.0$) | **SATURADO NO TETO.** Já acerta `100%` desde o `EXP1`. |
| **Long Parameter List** ($N=22$) | **GPT-5.1** | `95.5% → 100.0% → 100.0%` | `0.962 → 1.000 → 1.000` | $Q=2.0000, p=0.367879$ (`ns`) | Todos `ns` ($p=1.0$) | **SATURADO.** Só `1` erro no `EXP1`; `100%` no `EXP2` e `EXP3`. |
| **Multifaceted Abstraction** ($N=33$) | **GPT-4o** | `75.8% → 69.7% → 60.6%` | `0.625 → 0.583 → 0.451` | $Q=3.4545, p=0.177769$ (`ns`) | Todos `ns` ($p \ge 0.1797$) | **NÃO (tendência de queda).** Piora progressiva de acurácia e `AUC` (abaixo de `0.50` no `EXP3`). |
| **Multifaceted Abstraction** ($N=33$) | **GPT-5.1** | `66.7% → 72.7% → 72.7%` | `0.493 → 0.500 → 0.500` | $Q=2.0000, p=0.367879$ (`ns`) | Todos `ns` ($p \ge 0.6250$) | **NÃO (colapso de classe positiva).** `EXP2`/`EXP3` preveem `0%` de positivos (`Recall=0%`, `AUC=0.500`). |

---

## 2. Há melhora comparando os modelos (`GPT-4o` vs `GPT-5.1`)?

Na regressão linear global (efeito médio controlando por experimento e smell), **trocar GPT-4o por GPT-5.1 não produz melhora global**:
* **CrowdSmelling:** `-0.0253` (**`-2.53 p.p.`**)
* **DACOS Validação Manual:** `+0.0125` (**`+1.25 p.p.`**)

A comparação direta por experimento mostra **troca de liderança** conforme o prompt e o smell:

### 2.1. CrowdSmelling (`GPT-4o` vs `GPT-5.1`, $N = 79$)

| Code Smell | EXP | GPT-4o (Acc / AUC) | GPT-5.1 (Acc / AUC) | Cochran ($gl=1$) | McNemar ($b$ vs $c$, $p_{\text{exato}}$) | Quem é melhor? |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **All** | EXP1 | `50.6%` (`0.500`) | **`59.5%` (`0.605`)** | **$Q=7.00, p=0.008151$ (`**`)** | `0` vs `7`, **$p=0.0156$ (`*`)** | **GPT-5.1 superior** (melhor baseline sem prompt especializado). |
| **All** | EXP2 | `69.6%` (`0.690`) | `59.5%` (`0.660`) | $Q=2.13, p=0.144127$ (`ns`) | `19` vs `11`, $p=0.2005$ (`ns`) | **Empate estatístico** (4o numericamente acima). |
| **All** | EXP3 | `73.4%` (`0.682`) | `67.1%` (`0.723`) | $Q=0.58, p=0.445766$ (`ns`) | `24` vs `19`, $p=0.5424$ (`ns`) | **Empate estatístico** (4o maior acurácia; 5.1 maior AUC/precisão). |
| **Long Method** | EXP1 | `61.9%` (`0.636`) | **`73.8%` (`0.750`)** | **$Q=5.00, p=0.025347$ (`*`)** | `0` vs `5`, $p=0.0625$ (`ns`) | **GPT-5.1 superior** (significativo no Cochran; limítrofe no McNemar exato). |
| **Long Method** | EXP2 | `78.6%` (`0.796`) | `78.6%` (`0.775`) | $Q=0.00, p=1.000000$ (`ns`) | `9` vs `9`, $p=1.0000$ (`ns`) | **Empate exato.** |
| **Long Method** | EXP3 | `71.4%` (`0.727`) | **`90.5%` (`0.900`)** | **$Q=4.00, p=0.045500$ (`*`)** | `4` vs `12`, $p=0.0768$ (`ns`) | **GPT-5.1 superior** (significativo no Cochran; limítrofe no McNemar exato). |
| **God Class** | EXP1–3 | `66.7% / 88.9% / 100%` | `88.9% / 44.4% / 66.7%` | Todos `ns` ($p \ge 0.0833$) | Todos `ns` ($p \ge 0.2188$) | **Empate estatístico** ($N=9$ pequeno; 4o melhor no EXP2–3 numericamente). |
| **Feature Envy** | EXP1 | `28.6%` (`0.500`) | `28.6%` (`0.500`) | $Q=0.00, p=1.000000$ (`ns`) | `0` vs `0`, $p=1.0000$ (`ns`) | **Empate** (ambos com `0 TP`). |
| **Feature Envy** | EXP2 | `50.0%` (`0.613`) | `35.7%` (`0.550`) | $Q=2.67, p=0.102470$ (`ns`) | `5` vs `1`, $p=0.2188$ (`ns`) | **Empate estatístico.** |
| **Feature Envy** | EXP3 | **`67.9%` (`0.513`)** | `32.1%` (`0.525`) | **$Q=4.17, p=0.041227$ (`*`)** | `17` vs `7`, $p=0.0639$ (`ns`) | **GPT-4o superior em acurácia** (Cochran `*`; McNemar limítrofe). |

### 2.2. DACOS — Validação Manual (`GPT-4o` vs `GPT-5.1`, $N = 80$)

| Code Smell | EXP | GPT-4o (Acc / AUC) | GPT-5.1 (Acc / AUC) | Cochran ($gl=1$) | McNemar ($b$ vs $c$, $p_{\text{exato}}$) | Quem é melhor? |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **All** | EXP1 | `83.8%` (`0.833`) | `80.0%` (`0.787`) | $Q=1.00, p=0.317311$ (`ns`) | `6` vs `3`, $p=0.5078$ (`ns`) | **Empate estatístico.** |
| **All** | EXP2 | `87.5%` (`0.865`) | `85.0%` (`0.813`) | $Q=0.40, p=0.527089$ (`ns`) | `6` vs `4`, $p=0.7539$ (`ns`) | **Empate estatístico.** |
| **All** | EXP3 | `77.5%` (`0.766`) | **`87.5%` (`0.844`)** | **$Q=6.40, p=0.011412$ (`*`)** | `1` vs `9`, **$p=0.0215$ (`*`)** | **GPT-5.1 superior** (`9` acertos exclusivos contra `1`). |
| **Long Method** | EXP1 | `80.0%` (`0.833`) | `84.0%` (`0.867`) | $Q=1.00, p=0.317311$ (`ns`) | `0` vs `1`, $p=1.0000$ (`ns`) | **Empate estatístico.** |
| **Long Method** | EXP2 | `100.0%` (`1.000`) | `88.0%` (`0.850`) | $Q=3.00, p=0.083265$ (`ns`) | `3` vs `0`, $p=0.2500$ (`ns`) | **Empate estatístico** (4o fez `100%`). |
| **Long Method** | EXP3 | `80.0%` (`0.817`) | **`96.0%` (`0.950`)** | **$Q=4.00, p=0.045500$ (`*`)** | `0` vs `4`, $p=0.1250$ (`ns`) | **GPT-5.1 superior** (Cochran `*`; McNemar `ns` pelo $N=25$). |
| **Long Parameter List** | EXP1–3 | `100% / 100% / 100%` | `95.5% / 100% / 100%` | Todos `ns` ($p \ge 0.3173$) | Todos `ns` ($p=1.0$) | **Empate no teto.** |
| **Multifaceted Abstraction** | EXP1–3 | `75.8% / 69.7% / 60.6%` | `66.7% / 72.7% / 72.7%` | Todos `ns` ($p \ge 0.1025$) | Todos `ns` ($p \ge 0.2188$) | **Empate estatístico** (ambos com baixa `AUC`: `0.45–0.63` vs `0.49–0.50`). |

---

## 3. Quadro-Resumo Final

| Dimensão | Resposta Curta | Evidência Central |
| :--- | :--- | :--- |
| **Prompts melhoram `All`?** | **Parcial (só no 4o + CrowdSmelling)** | `4o` CrowdSmelling: `50.6% → 73.4%` ($p=0.00053^{***}$); `5.1` CrowdSmelling e ambos no DACOS: `ns` (`4o` piora no DACOS `EXP3`, $p=0.0078^{**}$). |
| **Prompts melhoram `Long Method`?** | **Sim no 4o (pico no `EXP2`)** | `4o` melhora no `EXP2` em CrowdSmelling ($p=0.0164^*$) e DACOS ($p=0.0155^*$); `5.1` sobe numericamente até `90.5%` / `96.0%` no `EXP3`, mas `ns`. |
| **Prompts melhoram `Long Parameter List`?** | **Não (já saturado)** | `95.5%–100%` em todas as condições ($p \ge 0.368$). |
| **Prompts melhoram `God Class`?** | **Não (4o `ns`; 5.1 piora no `EXP2`)** | `4o` sobe a `100%` (`ns`, $N=9$); `5.1` cai significativamente no `EXP2` ($p=0.0498^*$). |
| **Prompts melhoram `Feature Envy`?** | **Sim só no 4o** | `4o` sobe de `28.6%` para `67.9%` ($p=0.0263^*$, com perda de especificidade no `EXP3`); `5.1` estagnado (`28.6%–35.7%`, `ns`). |
| **Prompts melhoram `Multifaceted Abstraction`?** | **Não** | `ns` nos dois modelos; `4o` piora numericamente até `AUC=0.451` e `5.1` colapsa para `0%` de predições positivas no `EXP2–3`. |
| **Trocar `GPT-4o → GPT-5.1` melhora?** | **Não globalmente (troca de perfil)** | `5.1` vence no `EXP1` CrowdSmelling (`All`, $p=0.0082^{**}$), no `EXP3` `Long Method` (ambos os datasets, $p=0.0455^*$) e no `EXP3` `All` DACOS ($p=0.0114^*$); `4o` vence no `EXP3` `Feature Envy` ($p=0.0412^*$); demais comparações empatam estatisticamente. |
