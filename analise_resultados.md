# Análise Consolidada dos Resultados — Detecção de Code Smells com GPT-4o e GPT-5.1

Este relatório sintetiza os resultados mais relevantes obtidos sobre os datasets **padronizados e limpos** em [`datasets_csv/`](file:///c:/ic/datasets_csv), combinando as métricas de classificação corrigidas (sem inversão `y_true`/`y_pred` no `All`) com os testes estatísticos de [`cochran_results.json`](file:///c:/ic/cochran_results.json) e [`relatorio_cochran.md`](file:///c:/ic/relatorio_cochran.md).

**Escopo avaliado:**
* **CrowdSmelling ($N = 79$, sem duplicatas):** `42` Long Method, `9` God Class, `28` Feature Envy (`59.5%` positivos reais).
* **DACOS — Validação Manual ($N = 80$):** `25` Long Method, `22` Long Parameter List, `33` Multifaceted Abstraction (`40.0%` positivos reais).
* **Condições:** `EXP1` (prompt com menções), `EXP2` (prompt especializado) e `EXP3` (prompt especializado + métricas), comparando **GPT-4o** vs **GPT-5.1**.

---

## 1. Os 5 Achados Mais Relevantes

### 1.1. Perfis opostos entre GPT-4o e GPT-5.1 (Sensibilidade vs. Conservadorismo Extremo)
O achado comportamental mais marcante dos dados é a divergência na taxa de predições positivas ao avançar de `EXP1` para `EXP2` e `EXP3`:
* **GPT-5.1 torna-se 100% preciso (`FP = 0`) no EXP2 e EXP3 em TODOS os smells de ambos os datasets**, porém às custas de forte queda de recall nos smells mais complexos:
  * No **CrowdSmelling**, a proporção de predições positivas cai significativamente de `46.8%` (EXP1) para `19.0%` (EXP2) e `26.6%` (EXP3) ($Q = 29.85, p < 0.0001$). No EXP2 e EXP3, `FP = 0` (`Precision = 1.0000`), mas com `32` e `26` falsos negativos.
  * No **DACOS**, cai de `37.5%` (EXP1) para `25.0%` (EXP2) e `27.5%` (EXP3) ($Q = 12.92, p = 0.0016$), também com `FP = 0` (`Precision = 1.0000`) em EXP2 e EXP3.
* **GPT-4o faz o movimento inverso no CrowdSmelling**: aumenta as predições positivas de `53.2%` (EXP1) para `57.0%` (EXP2) e `81.0%` (EXP3) ($Q = 23.08, p = 0.00001$). Isso o torna o **único** modelo capaz de capturar a maioria dos casos positivos de `Feature Envy` no EXP3 (`Recall = 90.0%`), embora gere mais falsos positivos (`FP = 19` no `All` EXP3).

### 1.2. O impacto da evolução de prompts (`EXP1 → EXP2 → EXP3`) depende do modelo e do benchmark
* **CrowdSmelling + GPT-4o apresenta ganho expressivo e significativo:** a acurácia global sobe de **`50.6%` → `69.6%` → `73.4%`** (Cochran $Q = 15.08, p = 0.000531^{***}$). No McNemar, `EXP2` corrige `16` erros do `EXP1` com apenas `1` piora ($p = 0.000275^{***}$), e `EXP3` corrige `26` erros contra `8` pioras ($p = 0.002935^{**}$). Na regressão linear, `EXP3` adiciona **`+15.19 p.p.`** na probabilidade de acerto.
* **CrowdSmelling + GPT-5.1 não varia significativamente no agregado:** `59.5% → 59.5% → 67.1%` ($Q = 2.77, p = 0.2504$ `ns`), pois o ganho expressivo em `Long Method` (`73.8% → 90.5%`) é compensado pela queda em `God Class` (`88.9% → 44.4% → 66.7%`, $p = 0.0498^*$) e pela estagnação em `Feature Envy` (`28.6%–35.7%`).
* **No DACOS, métricas no prompt (EXP3) ajudam o GPT-5.1 mas prejudicam o GPT-4o:**
  * **GPT-4o** atinge o pico no **EXP2 (`87.5%`)** — incluindo **`100%` em Long Method** — e **cai significativamente no EXP3 para `77.5%`** (McNemar `EXP2 vs EXP3`: $p = 0.007812^{**}$, `8` pioras contra `0` melhoras).
  * **GPT-5.1** cresce de forma consistente (`80.0% → 85.0% → 87.5%`) e **supera significativamente o GPT-4o no EXP3** (`87.5%` vs `77.5%`, $p = 0.021484^*$).

### 1.3. Forte divisão entre smells locais/estruturais vs. smells relacionais/arquiteturais
As equações de probabilidade linear (base: `Long Method + GPT-4o + EXP1`) quantificam claramente onde os LLMs acertam e onde falham:
* **Smells bem resolvidos (baseados em tamanho ou lista de parâmetros):**
  * **`Long Parameter List` (DACOS):** praticamente saturado em **`95.5%–100%`** (`100%` no GPT-4o em todos os EXPs e no GPT-5.1 em EXP2–EXP3; `+11.24 p.p.` acima de `Long Method`).
  * **`Long Method`:** chega a **`100%` no DACOS** (GPT-4o EXP2) e **`96.0%`** (GPT-5.1 EXP3), e **`90.5%` no CrowdSmelling** (GPT-5.1 EXP3).
  * **`God Class` (CrowdSmelling, $N=9$):** atinge **`100%` no GPT-4o EXP3** (`7/7 TP, 2/2 TN`), embora seja sensível no GPT-5.1 (`88.9% → 44.4% → 66.7%`).
* **Smells críticos (dependem de acoplamento entre classes ou coesão semântica):**
  * **`Feature Envy` (CrowdSmelling):** reduz a probabilidade de acerto em **`-35.32 p.p.`** na regressão. No `EXP1`, **ambos os modelos tiveram `0` acertos positivos (`TP = 0, Recall = 0%`)**. No `EXP3`, o GPT-4o alcança `67.9%` de acurácia ($p = 0.0263^*$), superando o GPT-5.1 (`32.1%`, $p = 0.0412^*$).
  * **`Multifaceted Abstraction` (DACOS):** reduz a probabilidade de acerto em **`-18.30 p.p.`** e concentra quase todo o erro restante do DACOS (`AUC` entre `0.4514` e `0.6250`).

### 1.4. Alerta metodológico: Accuracy mascarando colapso de classe em `Feature Envy` e `Multifaceted Abstraction`
Duas situações mostram por que **não se deve reportar apenas Accuracy** (e por que `AUC` e `F1-Macro` são essenciais na discussão do artigo):
1. **DACOS — `Multifaceted Abstraction` no GPT-5.1 (EXP2 e EXP3):** a acurácia sobe de `66.7%` para **`72.7%`**, mas **`Recall = 0.0000`, `Precision = 0.0000`, `F1-Macro = 0.4211` e `AUC = 0.5000`**. O modelo simplesmente previu `0` (negativo) para **todas as 33 classes** (`pred+ = 0.0%`), acertando apenas por haver `24/33 = 72.7%` de negativos reais no dataset.
2. **CrowdSmelling — `Feature Envy` no GPT-4o (EXP3):** a acurácia sobe para **`67.9%`** (`18 TP`), porém **`AUC = 0.5125` e `F1-Macro = 0.4909`**, porque o modelo passou a classificar `89.3%` das amostras como positivas (acertou `18/20` positivos, mas errou `7/8` negativos).

### 1.5. Diferença entre benchmarks (`CrowdSmelling` vs `DACOS`)
Os acertos globais no **DACOS (`77.5%–87.5%`)** são consistentemente superiores aos do **CrowdSmelling (`50.6%–73.4%`)** (intercepto base de `85.71%` vs `68.83%`). Além disso, no CrowdSmelling, a discrepância de estilos e ruído do rótulo por votação coletiva torna o ganho de prompt especializado (`EXP2`) e métricas (`EXP3`) muito mais determinante no GPT-4o.

---

## 2. Tabelas Completas de Métricas (Dados Limpos)

### 2.1. CrowdSmelling ($N = 79$: `42` LM, `9` GC, `28` FE)

| Modelo | Code Smell | EXP | Acc | F1 (W) | F1 (Macro) | AUC | Prec | Rec | TP / FP / FN / TN | Pred+ (Real+) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-4o** | **All** | EXP1 | `0.5063` | `0.5103` | `0.4983` | `0.5003` | `0.5952` | `0.5319` | `25 / 17 / 22 / 15` | `53.2%` (`59.5%`) |
| **GPT-4o** | **All** | EXP2 | `0.6962` | `0.6975` | `0.6877` | `0.6898` | `0.7556` | `0.7234` | `34 / 11 / 13 / 21` | `57.0%` (`59.5%`) |
| **GPT-4o** | **All** | EXP3 | **`0.7342`** | **`0.7065`** | `0.6820` | `0.6818` | `0.7031` | **`0.9574`** | `45 / 19 / 2 / 13` | `81.0%` (`59.5%`) |
| **GPT-4o** | Long Method | EXP1 | `0.6190` | `0.5646` | `0.5714` | `0.6364` | `0.5556` | `1.0000` | `20 / 16 / 0 / 6` | `85.7%` (`47.6%`) |
| **GPT-4o** | Long Method | EXP2 | **`0.7857`** | **`0.7778`** | **`0.7796`** | **`0.7955`** | `0.6897` | `1.0000` | `20 / 9 / 0 / 13` | `69.0%` (`47.6%`) |
| **GPT-4o** | Long Method | EXP3 | `0.7143` | `0.6937` | `0.6971` | `0.7273` | `0.6250` | `1.0000` | `20 / 12 / 0 / 10` | `76.2%` (`47.6%`) |
| **GPT-4o** | God Class | EXP1 | `0.6667` | `0.6872` | `0.5846` | `0.6071` | `0.8333` | `0.7143` | `5 / 1 / 2 / 1` | `66.7%` (`77.8%`) |
| **GPT-4o** | God Class | EXP2 | `0.8889` | `0.8741` | `0.8000` | `0.7500` | `0.8750` | `1.0000` | `7 / 1 / 0 / 1` | `88.9%` (`77.8%`) |
| **GPT-4o** | God Class | EXP3 | **`1.0000`** | **`1.0000`** | **`1.0000`** | **`1.0000`** | `1.0000` | `1.0000` | `7 / 0 / 0 / 2` | `77.8%` (`77.8%`) |
| **GPT-4o** | Feature Envy | EXP1 | `0.2857` | `0.1270` | `0.2222` | `0.5000` | `0.0000` | `0.0000` | `0 / 0 / 20 / 8` | `0.0%` (`71.4%`) |
| **GPT-4o** | Feature Envy | EXP2 | `0.5000` | `0.5000` | **`0.5000`** | **`0.6125`** | `0.8750` | `0.3500` | `7 / 1 / 13 / 7` | `28.6%` (`71.4%`) |
| **GPT-4o** | Feature Envy | EXP3 | **`0.6786`** | **`0.6234`** | `0.4909` | `0.5125` | `0.7200` | `0.9000` | `18 / 7 / 2 / 1` | `89.3%` (`71.4%`) |
| **GPT-5.1** | **All** | EXP1 | `0.5949` | `0.5982` | `0.5933` | `0.6047` | `0.7027` | `0.5532` | `26 / 11 / 21 / 21` | `46.8%` (`59.5%`) |
| **GPT-5.1** | **All** | EXP2 | `0.5949` | `0.5579` | `0.5753` | `0.6596` | **`1.0000`** | `0.3191` | `15 / 0 / 32 / 32` | `19.0%` (`59.5%`) |
| **GPT-5.1** | **All** | EXP3 | **`0.6709`** | **`0.6555`** | **`0.6644`** | **`0.7234`** | **`1.0000`** | `0.4468` | `21 / 0 / 26 / 32` | `26.6%` (`59.5%`) |
| **GPT-5.1** | Long Method | EXP1 | `0.7381` | `0.7227` | `0.7255` | `0.7500` | `0.6452` | `1.0000` | `20 / 11 / 0 / 11` | `73.8%` (`47.6%`) |
| **GPT-5.1** | Long Method | EXP2 | `0.7857` | `0.7728` | `0.7699` | `0.7750` | `1.0000` | `0.5500` | `11 / 0 / 9 / 22` | `26.2%` (`47.6%`) |
| **GPT-5.1** | Long Method | EXP3 | **`0.9048`** | **`0.9034`** | **`0.9028`** | **`0.9000`** | `1.0000` | `0.8000` | `16 / 0 / 4 / 22` | `38.1%` (`47.6%`) |
| **GPT-5.1** | God Class | EXP1 | **`0.8889`** | **`0.8957`** | **`0.8615`** | **`0.9286`** | `1.0000` | `0.8571` | `6 / 0 / 1 / 2` | `66.7%` (`77.8%`) |
| **GPT-5.1** | God Class | EXP2 | `0.4444` | `0.4444` | `0.4444` | `0.6429` | `1.0000` | `0.2857` | `2 / 0 / 5 / 2` | `22.2%` (`77.8%`) |
| **GPT-5.1** | God Class | EXP3 | `0.6667` | `0.6926` | `0.6494` | `0.7857` | `1.0000` | `0.5714` | `4 / 0 / 3 / 2` | `44.4%` (`77.8%`) |
| **GPT-5.1** | Feature Envy | EXP1 | `0.2857` | `0.1270` | `0.2222` | `0.5000` | `0.0000` | `0.0000` | `0 / 0 / 20 / 8` | `0.0%` (`71.4%`) |
| **GPT-5.1** | Feature Envy | EXP2 | **`0.3571`** | **`0.2643`** | **`0.3262`** | **`0.5500`** | `1.0000` | `0.1000` | `2 / 0 / 18 / 8` | `7.1%` (`71.4%`) |
| **GPT-5.1** | Feature Envy | EXP3 | `0.3214` | `0.1986` | `0.2762` | `0.5250` | `1.0000` | `0.0500` | `1 / 0 / 19 / 8` | `3.6%` (`71.4%`) |

### 2.2. DACOS — Validação Manual ($N = 80$: `25` LM, `22` LPL, `33` MA)

| Modelo | Code Smell | EXP | Acc | F1 (W) | F1 (Macro) | AUC | Prec | Rec | TP / FP / FN / TN | Pred+ (Real+) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-4o** | **All** | EXP1 | `0.8375` | `0.8379` | `0.8316` | `0.8333` | `0.7879` | `0.8125` | `26 / 7 / 6 / 41` | `41.2%` (`40.0%`) |
| **GPT-4o** | **All** | EXP2 | **`0.8750`** | **`0.8743`** | **`0.8683`** | **`0.8646`** | `0.8667` | `0.8125` | `26 / 4 / 6 / 44` | `37.5%` (`40.0%`) |
| **GPT-4o** | **All** | EXP3 | `0.7750` | `0.7750` | `0.7656` | `0.7656` | `0.7188` | `0.7188` | `23 / 9 / 9 / 39` | `40.0%` (`40.0%`) |
| **GPT-4o** | Long Method | EXP1 | `0.8000` | `0.8000` | `0.8000` | `0.8333` | `0.6667` | `1.0000` | `10 / 5 / 0 / 10` | `60.0%` (`40.0%`) |
| **GPT-4o** | Long Method | EXP2 | **`1.0000`** | **`1.0000`** | **`1.0000`** | **`1.0000`** | `1.0000` | `1.0000` | `10 / 0 / 0 / 15` | `40.0%` (`40.0%`) |
| **GPT-4o** | Long Method | EXP3 | `0.8000` | `0.8019` | `0.7987` | `0.8167` | `0.6923` | `0.9000` | `9 / 4 / 1 / 11` | `52.0%` (`40.0%`) |
| **GPT-4o** | Long Parameter List | EXP1–3 | **`1.0000`** | **`1.0000`** | **`1.0000`** | **`1.0000`** | `1.0000` | `1.0000` | `13 / 0 / 0 / 9` | `59.1%` (`59.1%`) |
| **GPT-4o** | Multifaceted Abstraction | EXP1 | **`0.7576`** | **`0.7323`** | **`0.6374`** | **`0.6250`** | `0.6000` | `0.3333` | `3 / 2 / 6 / 22` | `15.2%` (`27.3%`) |
| **GPT-4o** | Multifaceted Abstraction | EXP2 | `0.6970` | `0.6841` | `0.5875` | `0.5833` | `0.4286` | `0.3333` | `3 / 4 / 6 / 20` | `21.2%` (`27.3%`) |
| **GPT-4o** | Multifaceted Abstraction | EXP3 | `0.6061` | `0.5783` | `0.4392` | `0.4514` | `0.1667` | `0.1111` | `1 / 5 / 8 / 19` | `18.2%` (`27.3%`) |
| **GPT-5.1** | **All** | EXP1 | `0.8000` | `0.7988` | `0.7893` | `0.7865` | `0.7667` | `0.7188` | `23 / 7 / 9 / 41` | `37.5%` (`40.0%`) |
| **GPT-5.1** | **All** | EXP2 | `0.8500` | `0.8410` | `0.8291` | `0.8125` | **`1.0000`** | `0.6250` | `20 / 0 / 12 / 48` | `25.0%` (`40.0%`) |
| **GPT-5.1** | **All** | EXP3 | **`0.8750`** | **`0.8693`** | **`0.8602`** | **`0.8438`** | **`1.0000`** | `0.6875` | `22 / 0 / 10 / 48` | `27.5%` (`40.0%`) |
| **GPT-5.1** | Long Method | EXP1 | `0.8400` | `0.8410` | `0.8397` | `0.8667` | `0.7143` | `1.0000` | `10 / 4 / 0 / 11` | `56.0%` (`40.0%`) |
| **GPT-5.1** | Long Method | EXP2 | `0.8800` | `0.8749` | `0.8663` | `0.8500` | `1.0000` | `0.7000` | `7 / 0 / 3 / 15` | `28.0%` (`40.0%`) |
| **GPT-5.1** | Long Method | EXP3 | **`0.9600`** | **`0.9596`** | **`0.9576`** | **`0.9500`** | `1.0000` | `0.9000` | `9 / 0 / 1 / 15` | `36.0%` (`40.0%`) |
| **GPT-5.1** | Long Parameter List | EXP1 | `0.9545` | `0.9548` | `0.9537` | `0.9615` | `1.0000` | `0.9231` | `12 / 0 / 1 / 9` | `54.5%` (`59.1%`) |
| **GPT-5.1** | Long Parameter List | EXP2–3 | **`1.0000`** | **`1.0000`** | **`1.0000`** | **`1.0000`** | `1.0000` | `1.0000` | `13 / 0 / 0 / 9` | `59.1%` (`59.1%`) |
| **GPT-5.1** | Multifaceted Abstraction | EXP1 | `0.6667` | **`0.6183`** | **`0.4731`** | `0.4931` | `0.2500` | `0.1111` | `1 / 3 / 8 / 21` | `12.1%` (`27.3%`) |
| **GPT-5.1** | Multifaceted Abstraction | EXP2 | **`0.7273`** | `0.6124` | `0.4211` | **`0.5000`** | `0.0000` | `0.0000` | `0 / 0 / 9 / 24` | `0.0%` (`27.3%`) |
| **GPT-5.1** | Multifaceted Abstraction | EXP3 | **`0.7273`** | `0.6124` | `0.4211` | **`0.5000`** | `0.0000` | `0.0000` | `0 / 0 / 9 / 24` | `0.0%` (`27.3%`) |

---

## 3. Resumo dos Testes Estatísticos Significativos ($p < 0.05$)

### Equações Lineares de Probabilidade de Acerto (Base: `Long Method + GPT-4o + EXP1`)
* **CrowdSmelling ($N=79 \times 6 = 474$ obs.):**
  $$\hat{P}(\text{Acerto}) = 0.6883 + 0.0949 \cdot \text{EXP2} + 0.1519 \cdot \text{EXP3} - 0.0253 \cdot \text{GPT-5.1} + 0.0013 \cdot \text{GodClass} - 0.3532 \cdot \text{FeatureEnvy}$$
* **DACOS Validação Manual ($N=80 \times 6 = 480$ obs.):**
  $$\hat{P}(\text{Acerto}) = 0.8571 + 0.0437 \cdot \text{EXP2} + 0.0062 \cdot \text{EXP3} + 0.0125 \cdot \text{GPT-5.1} + 0.1124 \cdot \text{LongParameterList} - 0.1830 \cdot \text{MultifacetedAbstraction}$$

### Diferenças Significativas em Taxa de Acerto (Cochran Q e McNemar)
| Dataset | Smell | Comparação | Taxas / Contagens | Estatística & p-valor |
| :--- | :--- | :--- | :--- | :--- |
| CrowdSmelling | **All** | GPT-4o (`EXP1` vs `EXP2` vs `EXP3`) | `50.6% → 69.6% → 73.4%` | $Q = 15.0811,\ p = 0.000531$ (`***`) |
| CrowdSmelling | **All** | GPT-4o `EXP1` vs `EXP2` (McNemar) | Só B: `16` vs Só A: `1` | $\chi^2 = 13.2353,\ p = 0.000275$ (`***`) |
| CrowdSmelling | **All** | GPT-4o `EXP1` vs `EXP3` (McNemar) | Só B: `26` vs Só A: `8` | $\chi^2 = 9.5294,\ p = 0.002935$ (`**`) |
| CrowdSmelling | **All** | GPT-4o vs GPT-5.1 no `EXP1` | `50.6%` vs `59.5%` (`0` vs `7`) | $Q = 7.0,\ p = 0.008151$ (`**`) / McNemar $p = 0.0156^*$ |
| CrowdSmelling | **Long Method** | GPT-4o (`EXP1` vs `EXP2` vs `EXP3`) | `61.9% → 78.6% → 71.4%` | $Q = 8.2222,\ p = 0.01639$ (`*`) |
| CrowdSmelling | **Long Method** | GPT-4o vs GPT-5.1 (`EXP1` e `EXP3`) | `61.9%` vs `73.8%` / `71.4%` vs `90.5%` | Cochran $p = 0.0253^*$ / $p = 0.0455^*$ |
| CrowdSmelling | **God Class** | GPT-5.1 (`EXP1` vs `EXP2` vs `EXP3`) | `88.9% → 44.4% → 66.7%` | $Q = 6.0,\ p = 0.049787$ (`*`) |
| CrowdSmelling | **Feature Envy** | GPT-4o (`EXP1` vs `EXP2` vs `EXP3`) | `28.6% → 50.0% → 67.9%` | $Q = 7.28,\ p = 0.026252$ (`*`) *(McNemar EXP1 vs EXP3: $p=0.0433^*$)* |
| CrowdSmelling | **Feature Envy** | GPT-4o vs GPT-5.1 no `EXP3` | `67.9%` vs `32.1%` | $Q = 4.1667,\ p = 0.041227$ (`*`) |
| DACOS | **All** | GPT-4o `EXP2` vs `EXP3` (McNemar) | `87.5%` vs `77.5%` (`8` vs `0`) | $\chi^2 = 8.0,\ p = 0.007812$ (`**`) |
| DACOS | **All** | GPT-4o vs GPT-5.1 no `EXP3` | `77.5%` vs `87.5%` (`1` vs `9`) | $Q = 6.4,\ p = 0.011412$ (`*`) / McNemar $p = 0.0215^*$ |
| DACOS | **Long Method** | GPT-4o (`EXP1` vs `EXP2` vs `EXP3`) | `80.0% → 100.0% → 80.0%` | $Q = 8.3333,\ p = 0.015504$ (`*`) |
| DACOS | **Long Method** | GPT-4o vs GPT-5.1 no `EXP3` | `80.0%` vs `96.0%` | $Q = 4.0,\ p = 0.0455$ (`*`) |

---

## 4. Pontos de Atenção para a Escrita do Trabalho

1. **Corrigir as tabelas antigas de `All` antes de publicar:** as planilhas antigas (`comparison.xlsx` / `crowdsmelling_gpt-*.csv` e `metrics.json` do DACOS) carregam os efeitos do bug de [`ExperimentsUtil.py`](file:///c:/ic/attention_smelling2/ExperimentsUtil.py#L797) (inversão `y_true`/`y_pred` e falha de renomeação em `is_long_list`/`is_multi_abstraction`). Use exclusivamente os números da Seção 2 acima.
2. **Reportar `F1` (preferencialmente `F1-Macro` ou `Precision`/`Recall`) e `AUC` junto com `Accuracy`:** especialmente para evitar interpretar falsamente `72.7%` de acurácia do GPT-5.1 em `Multifaceted Abstraction` como bom desempenho (`AUC = 0.500, Recall = 0%`).
3. **Destacar o trade-off complementar entre modelos:**
   * **GPT-5.1 + métricas (EXP3)** é superior quando se busca **zero falsos positivos** e alta precisão em smells de método (`Long Method` e `Long Parameter List`).
   * **GPT-4o + prompt especializado (EXP2 no DACOS / EXP3 no CrowdSmelling)** mantém maior sensibilidade em smells relacionais/de classe (`God Class` e `Feature Envy`), embora perca desempenho no DACOS quando sobrecarregado com métricas (`EXP3`).
