# Relatório Estatístico — Cochran Q, McNemar e Equações de Probabilidade

Este relatório apresenta a análise estatística completa comparando os experimentos **EXP1, EXP2 e EXP3** (com **EXP4 removido** para padronização uniforme), os modelos **GPT-4o vs GPT-5.1**, e os Code Smells nos CSVs consolidados **CrowdSmelling** ($N=79$, sem duplicatas) e **DACOS Validação Manual** ($N=80$).

---

## 1. Equações de Probabilidade de Acerto (Base: Long Method)

Os modelos lineares abaixo definem como caso base (intercepto):
- **Code Smell**: `Long Method`
- **Modelo**: `GPT-4o`
- **Experimento**: `EXP1`

### A. CrowdSmelling ($N=79$ instâncias $\times 6$ condições $= 474$ observações):
$$\hat{P}(\text{Acerto}) = 0.6883 + 0.0949 \cdot \text{EXP2} + 0.1519 \cdot \text{EXP3} - 0.0253 \cdot \text{GPT-5.1} + 0.0013 \cdot \text{GodClass} - 0.3532 \cdot \text{FeatureEnvy}$$

### B. DACOS Validação Manual ($N=80$ instâncias $\times 6$ condições $= 480$ observações):
$$\hat{P}(\text{Acerto}) = 0.8571 + 0.0437 \cdot \text{EXP2} + 0.0062 \cdot \text{EXP3} + 0.0125 \cdot \text{GPT-5.1} + 0.1124 \cdot \text{LongParameterList} - 0.1830 \cdot \text{MultifacetedAbstraction}$$

---

## 2. Teste de McNemar Par a Par ($gl = 1$)

O Teste de McNemar analisa especificamente os casos de **discordância** entre pares de tratamentos.

### CrowdSmelling — Comparações Significativas ($p < 0.05$):

- **[All] GPT-4o EXP1 (50.6%) vs GPT-4o EXP2 (69.6%)**: $\chi^2 = 13.2353$, $gl = 1$, **$p = 0.000275$** (*** (p < 0.001)) — Ambos acertaram: 39, Só A: 1, Só B: 16, Ambos erraram: 23. DIFERENÇA SIGNIFICATIVA (p = 0.0003 < 0.05). GPT-4o EXP2 superou o adversário em 15 instâncias discordantes líquidas (b=1 vs c=16, total divergências=17).
- **[All] GPT-4o EXP1 (50.6%) vs GPT-4o EXP3 (73.4%)**: $\chi^2 = 9.5294$, $gl = 1$, **$p = 0.002935$** (** (p < 0.01)) — Ambos acertaram: 32, Só A: 8, Só B: 26, Ambos erraram: 13. DIFERENÇA SIGNIFICATIVA (p = 0.0029 < 0.05). GPT-4o EXP3 superou o adversário em 18 instâncias discordantes líquidas (b=8 vs c=26, total divergências=34).
- **[All] GPT-4o EXP1 (50.6%) vs GPT-5.1 EXP1 (59.5%)**: $\chi^2 = 7.0000$, $gl = 1$, **$p = 0.015625$** (* (p < 0.05)) — Ambos acertaram: 40, Só A: 0, Só B: 7, Ambos erraram: 32. DIFERENÇA SIGNIFICATIVA (p = 0.0156 < 0.05). GPT-5.1 EXP1 superou o adversário em 7 instâncias discordantes líquidas (b=0 vs c=7, total divergências=7).
- **[Long Method] GPT-4o EXP1 (61.9%) vs GPT-4o EXP2 (78.6%)**: $\chi^2 = 7.0000$, $gl = 1$, **$p = 0.015625$** (* (p < 0.05)) — Ambos acertaram: 26, Só A: 0, Só B: 7, Ambos erraram: 9. DIFERENÇA SIGNIFICATIVA (p = 0.0156 < 0.05). GPT-4o EXP2 superou o adversário em 7 instâncias discordantes líquidas (b=0 vs c=7, total divergências=7).
- **[Feature Envy] GPT-4o EXP1 (28.6%) vs GPT-4o EXP3 (67.9%)**: $\chi^2 = 4.8400$, $gl = 1$, **$p = 0.043285$** (* (p < 0.05)) — Ambos acertaram: 1, Só A: 7, Só B: 18, Ambos erraram: 2. DIFERENÇA SIGNIFICATIVA (p = 0.0433 < 0.05). GPT-4o EXP3 superou o adversário em 11 instâncias discordantes líquidas (b=7 vs c=18, total divergências=25).

### Tabela Completa — Teste de McNemar no CrowdSmelling:

| Code Smell | Tratamento A | Tratamento B | Taxa A (%) | Taxa B (%) | Só A Acertou (b) | Só B Acertou (c) | Qui-Quadrado (χ²) | p-valor (Exato Binomial) | Nível |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All | GPT-4o EXP1 | GPT-4o EXP2 | 50.6 | 69.6 | 1 | 16 | 13.2353 | 0.000275 | *** (p < 0.001) |
| All | GPT-4o EXP1 | GPT-4o EXP3 | 50.6 | 73.4 | 8 | 26 | 9.5294 | 0.002935 | ** (p < 0.01) |
| All | GPT-4o EXP2 | GPT-4o EXP3 | 69.6 | 73.4 | 10 | 13 | 0.3913 | 0.677639 | ns (p >= 0.05) |
| All | GPT-5.1 EXP1 | GPT-5.1 EXP2 | 59.5 | 59.5 | 13 | 13 | 0.0 | 1.0 | ns (p >= 0.05) |
| All | GPT-5.1 EXP1 | GPT-5.1 EXP3 | 59.5 | 67.1 | 6 | 12 | 2.0 | 0.237885 | ns (p >= 0.05) |
| All | GPT-5.1 EXP2 | GPT-5.1 EXP3 | 59.5 | 67.1 | 1 | 7 | 4.5 | 0.070312 | ns (p >= 0.05) |
| All | GPT-4o EXP1 | GPT-5.1 EXP1 | 50.6 | 59.5 | 0 | 7 | 7.0 | 0.015625 | * (p < 0.05) |
| All | GPT-4o EXP2 | GPT-5.1 EXP2 | 69.6 | 59.5 | 19 | 11 | 2.1333 | 0.200488 | ns (p >= 0.05) |
| All | GPT-4o EXP3 | GPT-5.1 EXP3 | 73.4 | 67.1 | 24 | 19 | 0.5814 | 0.542384 | ns (p >= 0.05) |
| Long Method | GPT-4o EXP1 | GPT-4o EXP2 | 61.9 | 78.6 | 0 | 7 | 7.0 | 0.015625 | * (p < 0.05) |
| Long Method | GPT-4o EXP1 | GPT-4o EXP3 | 61.9 | 71.4 | 1 | 5 | 2.6667 | 0.21875 | ns (p >= 0.05) |
| Long Method | GPT-4o EXP2 | GPT-4o EXP3 | 78.6 | 71.4 | 4 | 1 | 1.8 | 0.375 | ns (p >= 0.05) |
| Long Method | GPT-5.1 EXP1 | GPT-5.1 EXP2 | 73.8 | 78.6 | 9 | 11 | 0.2 | 0.823803 | ns (p >= 0.05) |
| Long Method | GPT-5.1 EXP1 | GPT-5.1 EXP3 | 73.8 | 90.5 | 4 | 11 | 3.2667 | 0.118469 | ns (p >= 0.05) |
| Long Method | GPT-5.1 EXP2 | GPT-5.1 EXP3 | 78.6 | 90.5 | 0 | 5 | 5.0 | 0.0625 | ns (p >= 0.05) |
| Long Method | GPT-4o EXP1 | GPT-5.1 EXP1 | 61.9 | 73.8 | 0 | 5 | 5.0 | 0.0625 | ns (p >= 0.05) |
| Long Method | GPT-4o EXP2 | GPT-5.1 EXP2 | 78.6 | 78.6 | 9 | 9 | 0.0 | 1.0 | ns (p >= 0.05) |
| Long Method | GPT-4o EXP3 | GPT-5.1 EXP3 | 71.4 | 90.5 | 4 | 12 | 4.0 | 0.076813 | ns (p >= 0.05) |
| God Class | GPT-4o EXP1 | GPT-4o EXP2 | 66.7 | 88.9 | 0 | 2 | 2.0 | 0.5 | ns (p >= 0.05) |
| God Class | GPT-4o EXP1 | GPT-4o EXP3 | 66.7 | 100.0 | 0 | 3 | 3.0 | 0.25 | ns (p >= 0.05) |
| God Class | GPT-4o EXP2 | GPT-4o EXP3 | 88.9 | 100.0 | 0 | 1 | 1.0 | 1.0 | ns (p >= 0.05) |
| God Class | GPT-5.1 EXP1 | GPT-5.1 EXP2 | 88.9 | 44.4 | 4 | 0 | 4.0 | 0.125 | ns (p >= 0.05) |
| God Class | GPT-5.1 EXP1 | GPT-5.1 EXP3 | 88.9 | 66.7 | 2 | 0 | 2.0 | 0.5 | ns (p >= 0.05) |
| God Class | GPT-5.1 EXP2 | GPT-5.1 EXP3 | 44.4 | 66.7 | 0 | 2 | 2.0 | 0.5 | ns (p >= 0.05) |
| God Class | GPT-4o EXP1 | GPT-5.1 EXP1 | 66.7 | 88.9 | 0 | 2 | 2.0 | 0.5 | ns (p >= 0.05) |
| God Class | GPT-4o EXP2 | GPT-5.1 EXP2 | 88.9 | 44.4 | 5 | 1 | 2.6667 | 0.21875 | ns (p >= 0.05) |
| God Class | GPT-4o EXP3 | GPT-5.1 EXP3 | 100.0 | 66.7 | 3 | 0 | 3.0 | 0.25 | ns (p >= 0.05) |
| Feature Envy | GPT-4o EXP1 | GPT-4o EXP2 | 28.6 | 50.0 | 1 | 7 | 4.5 | 0.070312 | ns (p >= 0.05) |
| Feature Envy | GPT-4o EXP1 | GPT-4o EXP3 | 28.6 | 67.9 | 7 | 18 | 4.84 | 0.043285 | * (p < 0.05) |
| Feature Envy | GPT-4o EXP2 | GPT-4o EXP3 | 50.0 | 67.9 | 6 | 11 | 1.4706 | 0.332306 | ns (p >= 0.05) |
| Feature Envy | GPT-5.1 EXP1 | GPT-5.1 EXP2 | 28.6 | 35.7 | 0 | 2 | 2.0 | 0.5 | ns (p >= 0.05) |
| Feature Envy | GPT-5.1 EXP1 | GPT-5.1 EXP3 | 28.6 | 32.1 | 0 | 1 | 1.0 | 1.0 | ns (p >= 0.05) |
| Feature Envy | GPT-5.1 EXP2 | GPT-5.1 EXP3 | 35.7 | 32.1 | 1 | 0 | 1.0 | 1.0 | ns (p >= 0.05) |
| Feature Envy | GPT-4o EXP1 | GPT-5.1 EXP1 | 28.6 | 28.6 | 0 | 0 | 0.0 | 1.0 | ns (p >= 0.05) |
| Feature Envy | GPT-4o EXP2 | GPT-5.1 EXP2 | 50.0 | 35.7 | 5 | 1 | 2.6667 | 0.21875 | ns (p >= 0.05) |
| Feature Envy | GPT-4o EXP3 | GPT-5.1 EXP3 | 67.9 | 32.1 | 17 | 7 | 4.1667 | 0.063915 | ns (p >= 0.05) |

### DACOS (Validação Manual) — Comparações Significativas ($p < 0.05$):

- **[All] GPT-4o EXP2 (87.5%) vs GPT-4o EXP3 (77.5%)**: $\chi^2 = 8.0000$, $gl = 1$, **$p = 0.007812$** (** (p < 0.01)) — Ambos acertaram: 62, Só A: 8, Só B: 0, Ambos erraram: 10. DIFERENÇA SIGNIFICATIVA (p = 0.0078 < 0.05). GPT-4o EXP2 superou o adversário em 8 instâncias discordantes líquidas (b=8 vs c=0, total divergências=8).
- **[All] GPT-4o EXP3 (77.5%) vs GPT-5.1 EXP3 (87.5%)**: $\chi^2 = 6.4000$, $gl = 1$, **$p = 0.021484$** (* (p < 0.05)) — Ambos acertaram: 61, Só A: 1, Só B: 9, Ambos erraram: 9. DIFERENÇA SIGNIFICATIVA (p = 0.0215 < 0.05). GPT-5.1 EXP3 superou o adversário em 8 instâncias discordantes líquidas (b=1 vs c=9, total divergências=10).

### Tabela Completa — Teste de McNemar no DACOS (Validação Manual):

| Code Smell | Tratamento A | Tratamento B | Taxa A (%) | Taxa B (%) | Só A Acertou (b) | Só B Acertou (c) | Qui-Quadrado (χ²) | p-valor (Exato Binomial) | Nível |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All | GPT-4o EXP1 | GPT-4o EXP2 | 83.8 | 87.5 | 6 | 9 | 0.6 | 0.607239 | ns (p >= 0.05) |
| All | GPT-4o EXP1 | GPT-4o EXP3 | 83.8 | 77.5 | 8 | 3 | 2.2727 | 0.226562 | ns (p >= 0.05) |
| All | GPT-4o EXP2 | GPT-4o EXP3 | 87.5 | 77.5 | 8 | 0 | 8.0 | 0.007812 | ** (p < 0.01) |
| All | GPT-5.1 EXP1 | GPT-5.1 EXP2 | 80.0 | 85.0 | 4 | 8 | 1.3333 | 0.387695 | ns (p >= 0.05) |
| All | GPT-5.1 EXP1 | GPT-5.1 EXP3 | 80.0 | 87.5 | 2 | 8 | 3.6 | 0.109375 | ns (p >= 0.05) |
| All | GPT-5.1 EXP2 | GPT-5.1 EXP3 | 85.0 | 87.5 | 1 | 3 | 1.0 | 0.625 | ns (p >= 0.05) |
| All | GPT-4o EXP1 | GPT-5.1 EXP1 | 83.8 | 80.0 | 6 | 3 | 1.0 | 0.507812 | ns (p >= 0.05) |
| All | GPT-4o EXP2 | GPT-5.1 EXP2 | 87.5 | 85.0 | 6 | 4 | 0.4 | 0.753906 | ns (p >= 0.05) |
| All | GPT-4o EXP3 | GPT-5.1 EXP3 | 77.5 | 87.5 | 1 | 9 | 6.4 | 0.021484 | * (p < 0.05) |
| Long Method | GPT-4o EXP1 | GPT-4o EXP2 | 80.0 | 100.0 | 0 | 5 | 5.0 | 0.0625 | ns (p >= 0.05) |
| Long Method | GPT-4o EXP1 | GPT-4o EXP3 | 80.0 | 80.0 | 1 | 1 | 0.0 | 1.0 | ns (p >= 0.05) |
| Long Method | GPT-4o EXP2 | GPT-4o EXP3 | 100.0 | 80.0 | 5 | 0 | 5.0 | 0.0625 | ns (p >= 0.05) |
| Long Method | GPT-5.1 EXP1 | GPT-5.1 EXP2 | 84.0 | 88.0 | 3 | 4 | 0.1429 | 1.0 | ns (p >= 0.05) |
| Long Method | GPT-5.1 EXP1 | GPT-5.1 EXP3 | 84.0 | 96.0 | 1 | 4 | 1.8 | 0.375 | ns (p >= 0.05) |
| Long Method | GPT-5.1 EXP2 | GPT-5.1 EXP3 | 88.0 | 96.0 | 1 | 3 | 1.0 | 0.625 | ns (p >= 0.05) |
| Long Method | GPT-4o EXP1 | GPT-5.1 EXP1 | 80.0 | 84.0 | 0 | 1 | 1.0 | 1.0 | ns (p >= 0.05) |
| Long Method | GPT-4o EXP2 | GPT-5.1 EXP2 | 100.0 | 88.0 | 3 | 0 | 3.0 | 0.25 | ns (p >= 0.05) |
| Long Method | GPT-4o EXP3 | GPT-5.1 EXP3 | 80.0 | 96.0 | 0 | 4 | 4.0 | 0.125 | ns (p >= 0.05) |
| Long Parameter List | GPT-4o EXP1 | GPT-4o EXP2 | 100.0 | 100.0 | 0 | 0 | 0.0 | 1.0 | ns (p >= 0.05) |
| Long Parameter List | GPT-4o EXP1 | GPT-4o EXP3 | 100.0 | 100.0 | 0 | 0 | 0.0 | 1.0 | ns (p >= 0.05) |
| Long Parameter List | GPT-4o EXP2 | GPT-4o EXP3 | 100.0 | 100.0 | 0 | 0 | 0.0 | 1.0 | ns (p >= 0.05) |
| Long Parameter List | GPT-5.1 EXP1 | GPT-5.1 EXP2 | 95.5 | 100.0 | 0 | 1 | 1.0 | 1.0 | ns (p >= 0.05) |
| Long Parameter List | GPT-5.1 EXP1 | GPT-5.1 EXP3 | 95.5 | 100.0 | 0 | 1 | 1.0 | 1.0 | ns (p >= 0.05) |
| Long Parameter List | GPT-5.1 EXP2 | GPT-5.1 EXP3 | 100.0 | 100.0 | 0 | 0 | 0.0 | 1.0 | ns (p >= 0.05) |
| Long Parameter List | GPT-4o EXP1 | GPT-5.1 EXP1 | 100.0 | 95.5 | 1 | 0 | 1.0 | 1.0 | ns (p >= 0.05) |
| Long Parameter List | GPT-4o EXP2 | GPT-5.1 EXP2 | 100.0 | 100.0 | 0 | 0 | 0.0 | 1.0 | ns (p >= 0.05) |
| Long Parameter List | GPT-4o EXP3 | GPT-5.1 EXP3 | 100.0 | 100.0 | 0 | 0 | 0.0 | 1.0 | ns (p >= 0.05) |
| Multifaceted Abstraction | GPT-4o EXP1 | GPT-4o EXP2 | 75.8 | 69.7 | 6 | 4 | 0.4 | 0.753906 | ns (p >= 0.05) |
| Multifaceted Abstraction | GPT-4o EXP1 | GPT-4o EXP3 | 75.8 | 60.6 | 7 | 2 | 2.7778 | 0.179688 | ns (p >= 0.05) |
| Multifaceted Abstraction | GPT-4o EXP2 | GPT-4o EXP3 | 69.7 | 60.6 | 3 | 0 | 3.0 | 0.25 | ns (p >= 0.05) |
| Multifaceted Abstraction | GPT-5.1 EXP1 | GPT-5.1 EXP2 | 66.7 | 72.7 | 1 | 3 | 1.0 | 0.625 | ns (p >= 0.05) |
| Multifaceted Abstraction | GPT-5.1 EXP1 | GPT-5.1 EXP3 | 66.7 | 72.7 | 1 | 3 | 1.0 | 0.625 | ns (p >= 0.05) |
| Multifaceted Abstraction | GPT-5.1 EXP2 | GPT-5.1 EXP3 | 72.7 | 72.7 | 0 | 0 | 0.0 | 1.0 | ns (p >= 0.05) |
| Multifaceted Abstraction | GPT-4o EXP1 | GPT-5.1 EXP1 | 75.8 | 66.7 | 5 | 2 | 1.2857 | 0.453125 | ns (p >= 0.05) |
| Multifaceted Abstraction | GPT-4o EXP2 | GPT-5.1 EXP2 | 69.7 | 72.7 | 3 | 4 | 0.1429 | 1.0 | ns (p >= 0.05) |
| Multifaceted Abstraction | GPT-4o EXP3 | GPT-5.1 EXP3 | 60.6 | 72.7 | 1 | 5 | 2.6667 | 0.21875 | ns (p >= 0.05) |

---

## 3. Teste Q de Cochran ($k=3, gl=2$)

### CrowdSmelling ($N=79$) — Acertos:

| Code Smell | Tipo de Comparação | Recorte / Condições | Contagem por Grupo | Taxa (%) por Grupo | Estatística Q | gl | p-valor | Nível |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All | Entre Experimentos (Por Modelo) | GPT-4o (EXP1 vs EXP2 vs EXP3) | EXP1: 40 | EXP2: 55 | EXP3: 58 | EXP1: 50.6% | EXP2: 69.6% | EXP3: 73.4% | 15.0811 | 2 | 0.000531 | *** (p < 0.001) |
| All | Entre Experimentos (Por Modelo) | GPT-5.1 (EXP1 vs EXP2 vs EXP3) | EXP1: 47 | EXP2: 47 | EXP3: 53 | EXP1: 59.5% | EXP2: 59.5% | EXP3: 67.1% | 2.7692 | 2 | 0.25042 | ns (p >= 0.05) |
| All | Global (Modelo x Experimento) | Todos (4o e 5.1 x EXP1..EXP3) | 4o-EXP1: 40 | 4o-EXP2: 55 | 4o-EXP3: 58 | 5.1-EXP1: 47 | 5.1-EXP2: 47 | 5.1-EXP3: 53 | 4o-EXP1: 50.6% | 4o-EXP2: 69.6% | 4o-EXP3: 73.4% | 5.1-EXP1: 59.5% | 5.1-EXP2: 59.5% | 5.1-EXP3: 67.1% | 16.9634 | 5 | 0.00457 | ** (p < 0.01) |
| All | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP1 | 4o: 40 | 5.1: 47 | 4o: 50.6% | 5.1: 59.5% | 7.0 | 1 | 0.008151 | ** (p < 0.01) |
| All | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP2 | 4o: 55 | 5.1: 47 | 4o: 69.6% | 5.1: 59.5% | 2.1333 | 1 | 0.144127 | ns (p >= 0.05) |
| All | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP3 | 4o: 58 | 5.1: 53 | 4o: 73.4% | 5.1: 67.1% | 0.5814 | 1 | 0.445766 | ns (p >= 0.05) |
| Long Method | Entre Experimentos (Por Modelo) | GPT-4o (EXP1 vs EXP2 vs EXP3) | EXP1: 26 | EXP2: 33 | EXP3: 30 | EXP1: 61.9% | EXP2: 78.6% | EXP3: 71.4% | 8.2222 | 2 | 0.01639 | * (p < 0.05) |
| Long Method | Entre Experimentos (Por Modelo) | GPT-5.1 (EXP1 vs EXP2 vs EXP3) | EXP1: 31 | EXP2: 33 | EXP3: 38 | EXP1: 73.8% | EXP2: 78.6% | EXP3: 90.5% | 3.9 | 2 | 0.142274 | ns (p >= 0.05) |
| Long Method | Global (Modelo x Experimento) | Todos (4o e 5.1 x EXP1..EXP3) | 4o-EXP1: 26 | 4o-EXP2: 33 | 4o-EXP3: 30 | 5.1-EXP1: 31 | 5.1-EXP2: 33 | 5.1-EXP3: 38 | 4o-EXP1: 61.9% | 4o-EXP2: 78.6% | 4o-EXP3: 71.4% | 5.1-EXP1: 73.8% | 5.1-EXP2: 78.6% | 5.1-EXP3: 90.5% | 12.7838 | 5 | 0.025491 | * (p < 0.05) |
| Long Method | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP1 | 4o: 26 | 5.1: 31 | 4o: 61.9% | 5.1: 73.8% | 5.0 | 1 | 0.025347 | * (p < 0.05) |
| Long Method | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP2 | 4o: 33 | 5.1: 33 | 4o: 78.6% | 5.1: 78.6% | 0.0 | 1 | 1.0 | ns (p >= 0.05) |
| Long Method | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP3 | 4o: 30 | 5.1: 38 | 4o: 71.4% | 5.1: 90.5% | 4.0 | 1 | 0.0455 | * (p < 0.05) |
| God Class | Entre Experimentos (Por Modelo) | GPT-4o (EXP1 vs EXP2 vs EXP3) | EXP1: 6 | EXP2: 8 | EXP3: 9 | EXP1: 66.7% | EXP2: 88.9% | EXP3: 100.0% | 4.6667 | 2 | 0.096972 | ns (p >= 0.05) |
| God Class | Entre Experimentos (Por Modelo) | GPT-5.1 (EXP1 vs EXP2 vs EXP3) | EXP1: 8 | EXP2: 4 | EXP3: 6 | EXP1: 88.9% | EXP2: 44.4% | EXP3: 66.7% | 6.0 | 2 | 0.049787 | * (p < 0.05) |
| God Class | Global (Modelo x Experimento) | Todos (4o e 5.1 x EXP1..EXP3) | 4o-EXP1: 6 | 4o-EXP2: 8 | 4o-EXP3: 9 | 5.1-EXP1: 8 | 5.1-EXP2: 4 | 5.1-EXP3: 6 | 4o-EXP1: 66.7% | 4o-EXP2: 88.9% | 4o-EXP3: 100.0% | 5.1-EXP1: 88.9% | 5.1-EXP2: 44.4% | 5.1-EXP3: 66.7% | 10.7447 | 5 | 0.056684 | ns (p >= 0.05) |
| God Class | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP1 | 4o: 6 | 5.1: 8 | 4o: 66.7% | 5.1: 88.9% | 2.0 | 1 | 0.157299 | ns (p >= 0.05) |
| God Class | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP2 | 4o: 8 | 5.1: 4 | 4o: 88.9% | 5.1: 44.4% | 2.6667 | 1 | 0.10247 | ns (p >= 0.05) |
| God Class | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP3 | 4o: 9 | 5.1: 6 | 4o: 100.0% | 5.1: 66.7% | 3.0 | 1 | 0.083265 | ns (p >= 0.05) |
| Feature Envy | Entre Experimentos (Por Modelo) | GPT-4o (EXP1 vs EXP2 vs EXP3) | EXP1: 8 | EXP2: 14 | EXP3: 19 | EXP1: 28.6% | EXP2: 50.0% | EXP3: 67.9% | 7.28 | 2 | 0.026252 | * (p < 0.05) |
| Feature Envy | Entre Experimentos (Por Modelo) | GPT-5.1 (EXP1 vs EXP2 vs EXP3) | EXP1: 8 | EXP2: 10 | EXP3: 9 | EXP1: 28.6% | EXP2: 35.7% | EXP3: 32.1% | 3.0 | 2 | 0.22313 | ns (p >= 0.05) |
| Feature Envy | Global (Modelo x Experimento) | Todos (4o e 5.1 x EXP1..EXP3) | 4o-EXP1: 8 | 4o-EXP2: 14 | 4o-EXP3: 19 | 5.1-EXP1: 8 | 5.1-EXP2: 10 | 5.1-EXP3: 9 | 4o-EXP1: 28.6% | 4o-EXP2: 50.0% | 4o-EXP3: 67.9% | 5.1-EXP1: 28.6% | 5.1-EXP2: 35.7% | 5.1-EXP3: 32.1% | 19.0667 | 5 | 0.001868 | ** (p < 0.01) |
| Feature Envy | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP1 | 4o: 8 | 5.1: 8 | 4o: 28.6% | 5.1: 28.6% | 0.0 | 1 | 1.0 | ns (p >= 0.05) |
| Feature Envy | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP2 | 4o: 14 | 5.1: 10 | 4o: 50.0% | 5.1: 35.7% | 2.6667 | 1 | 0.10247 | ns (p >= 0.05) |
| Feature Envy | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP3 | 4o: 19 | 5.1: 9 | 4o: 67.9% | 5.1: 32.1% | 4.1667 | 1 | 0.041227 | * (p < 0.05) |

### DACOS Validação Manual ($N=80$) — Acertos:

| Code Smell | Tipo de Comparação | Recorte / Condições | Contagem por Grupo | Taxa (%) por Grupo | Estatística Q | gl | p-valor | Nível |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All | Entre Experimentos (Por Modelo) | GPT-4o (EXP1 vs EXP2 vs EXP3) | EXP1: 67 | EXP2: 70 | EXP3: 62 | EXP1: 83.8% | EXP2: 87.5% | EXP3: 77.5% | 5.7647 | 2 | 0.056003 | ns (p >= 0.05) |
| All | Entre Experimentos (Por Modelo) | GPT-5.1 (EXP1 vs EXP2 vs EXP3) | EXP1: 64 | EXP2: 68 | EXP3: 70 | EXP1: 80.0% | EXP2: 85.0% | EXP3: 87.5% | 4.3077 | 2 | 0.116037 | ns (p >= 0.05) |
| All | Global (Modelo x Experimento) | Todos (4o e 5.1 x EXP1..EXP3) | 4o-EXP1: 67 | 4o-EXP2: 70 | 4o-EXP3: 62 | 5.1-EXP1: 64 | 5.1-EXP2: 68 | 5.1-EXP3: 70 | 4o-EXP1: 83.8% | 4o-EXP2: 87.5% | 4o-EXP3: 77.5% | 5.1-EXP1: 80.0% | 5.1-EXP2: 85.0% | 5.1-EXP3: 87.5% | 10.2258 | 5 | 0.069084 | ns (p >= 0.05) |
| All | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP1 | 4o: 67 | 5.1: 64 | 4o: 83.8% | 5.1: 80.0% | 1.0 | 1 | 0.317311 | ns (p >= 0.05) |
| All | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP2 | 4o: 70 | 5.1: 68 | 4o: 87.5% | 5.1: 85.0% | 0.4 | 1 | 0.527089 | ns (p >= 0.05) |
| All | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP3 | 4o: 62 | 5.1: 70 | 4o: 77.5% | 5.1: 87.5% | 6.4 | 1 | 0.011412 | * (p < 0.05) |
| Long Method | Entre Experimentos (Por Modelo) | GPT-4o (EXP1 vs EXP2 vs EXP3) | EXP1: 20 | EXP2: 25 | EXP3: 20 | EXP1: 80.0% | EXP2: 100.0% | EXP3: 80.0% | 8.3333 | 2 | 0.015504 | * (p < 0.05) |
| Long Method | Entre Experimentos (Por Modelo) | GPT-5.1 (EXP1 vs EXP2 vs EXP3) | EXP1: 21 | EXP2: 22 | EXP3: 24 | EXP1: 84.0% | EXP2: 88.0% | EXP3: 96.0% | 1.75 | 2 | 0.416862 | ns (p >= 0.05) |
| Long Method | Global (Modelo x Experimento) | Todos (4o e 5.1 x EXP1..EXP3) | 4o-EXP1: 20 | 4o-EXP2: 25 | 4o-EXP3: 20 | 5.1-EXP1: 21 | 5.1-EXP2: 22 | 5.1-EXP3: 24 | 4o-EXP1: 80.0% | 4o-EXP2: 100.0% | 4o-EXP3: 80.0% | 5.1-EXP1: 84.0% | 5.1-EXP2: 88.0% | 5.1-EXP3: 96.0% | 10.0 | 5 | 0.075235 | ns (p >= 0.05) |
| Long Method | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP1 | 4o: 20 | 5.1: 21 | 4o: 80.0% | 5.1: 84.0% | 1.0 | 1 | 0.317311 | ns (p >= 0.05) |
| Long Method | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP2 | 4o: 25 | 5.1: 22 | 4o: 100.0% | 5.1: 88.0% | 3.0 | 1 | 0.083265 | ns (p >= 0.05) |
| Long Method | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP3 | 4o: 20 | 5.1: 24 | 4o: 80.0% | 5.1: 96.0% | 4.0 | 1 | 0.0455 | * (p < 0.05) |
| Long Parameter List | Entre Experimentos (Por Modelo) | GPT-4o (EXP1 vs EXP2 vs EXP3) | EXP1: 22 | EXP2: 22 | EXP3: 22 | EXP1: 100.0% | EXP2: 100.0% | EXP3: 100.0% | 0.0 | 2 | 1.0 | ns (p >= 0.05) |
| Long Parameter List | Entre Experimentos (Por Modelo) | GPT-5.1 (EXP1 vs EXP2 vs EXP3) | EXP1: 21 | EXP2: 22 | EXP3: 22 | EXP1: 95.5% | EXP2: 100.0% | EXP3: 100.0% | 2.0 | 2 | 0.367879 | ns (p >= 0.05) |
| Long Parameter List | Global (Modelo x Experimento) | Todos (4o e 5.1 x EXP1..EXP3) | 4o-EXP1: 22 | 4o-EXP2: 22 | 4o-EXP3: 22 | 5.1-EXP1: 21 | 5.1-EXP2: 22 | 5.1-EXP3: 22 | 4o-EXP1: 100.0% | 4o-EXP2: 100.0% | 4o-EXP3: 100.0% | 5.1-EXP1: 95.5% | 5.1-EXP2: 100.0% | 5.1-EXP3: 100.0% | 5.0 | 5 | 0.41588 | ns (p >= 0.05) |
| Long Parameter List | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP1 | 4o: 22 | 5.1: 21 | 4o: 100.0% | 5.1: 95.5% | 1.0 | 1 | 0.317311 | ns (p >= 0.05) |
| Long Parameter List | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP2 | 4o: 22 | 5.1: 22 | 4o: 100.0% | 5.1: 100.0% | 0.0 | 1 | 1.0 | ns (p >= 0.05) |
| Long Parameter List | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP3 | 4o: 22 | 5.1: 22 | 4o: 100.0% | 5.1: 100.0% | 0.0 | 1 | 1.0 | ns (p >= 0.05) |
| Multifaceted Abstraction | Entre Experimentos (Por Modelo) | GPT-4o (EXP1 vs EXP2 vs EXP3) | EXP1: 25 | EXP2: 23 | EXP3: 20 | EXP1: 75.8% | EXP2: 69.7% | EXP3: 60.6% | 3.4545 | 2 | 0.177769 | ns (p >= 0.05) |
| Multifaceted Abstraction | Entre Experimentos (Por Modelo) | GPT-5.1 (EXP1 vs EXP2 vs EXP3) | EXP1: 22 | EXP2: 24 | EXP3: 24 | EXP1: 66.7% | EXP2: 72.7% | EXP3: 72.7% | 2.0 | 2 | 0.367879 | ns (p >= 0.05) |
| Multifaceted Abstraction | Global (Modelo x Experimento) | Todos (4o e 5.1 x EXP1..EXP3) | 4o-EXP1: 25 | 4o-EXP2: 23 | 4o-EXP3: 20 | 5.1-EXP1: 22 | 5.1-EXP2: 24 | 5.1-EXP3: 24 | 4o-EXP1: 75.8% | 4o-EXP2: 69.7% | 4o-EXP3: 60.6% | 5.1-EXP1: 66.7% | 5.1-EXP2: 72.7% | 5.1-EXP3: 72.7% | 5.7143 | 5 | 0.33502 | ns (p >= 0.05) |
| Multifaceted Abstraction | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP1 | 4o: 25 | 5.1: 22 | 4o: 75.8% | 5.1: 66.7% | 1.2857 | 1 | 0.256839 | ns (p >= 0.05) |
| Multifaceted Abstraction | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP2 | 4o: 23 | 5.1: 24 | 4o: 69.7% | 5.1: 72.7% | 0.1429 | 1 | 0.705457 | ns (p >= 0.05) |
| Multifaceted Abstraction | Entre Modelos (Por Experimento) | GPT-4o vs GPT-5.1 no EXP3 | 4o: 20 | 5.1: 24 | 4o: 60.6% | 5.1: 72.7% | 2.6667 | 1 | 0.10247 | ns (p >= 0.05) |