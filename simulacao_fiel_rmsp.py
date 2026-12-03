#!/usr/bin/env python3
"""
Simulação de Monte Carlo fiel ao modelo original
"O DIA EM QUE SÃO PAULO VAI COLAPSAR"
Base: Dezembro/2026 → colapso ~ Janeiro/2040 (cenário com atraso médio)
"""

import numpy as np
import pandas as pd

# Reproducibilidade
np.random.seed(42)
N_SIM = 5000
T_INICIO = 2026.92          # Dezembro de 2026
T_FIM = 2055.0
DT = 1.0 / 12.0             # Passo mensal
tempos = np.arange(T_INICIO, T_FIM, DT)
n_passos = len(tempos)

# 1. Parâmetros BPR e velocidades (CET)
V_FLUXO_LIVRE = 38.0
V_ATUAL = 15.8
V_CRITICO = 8.5
ALPHA_BPR = 0.15
BETA_BPR = 4.0

# Razão D/C inicial e crítica (inversão analítica do BPR)
R_0 = ((V_FLUXO_LIVRE / V_ATUAL - 1.0) / ALPHA_BPR) ** (1.0 / BETA_BPR)
THETA_COLAPSO = ((V_FLUXO_LIVRE / V_CRITICO - 1.0) / ALPHA_BPR) ** (1.0 / BETA_BPR)

print(f"R_0 (atual) = {R_0:.3f}")
print(f"θ_colapso   = {THETA_COLAPSO:.3f}")

# 2. Estado inicial
D_0 = 90.20                 # milhões de VKT/dia
C_0 = D_0 / R_0

# 3. Carteira de projetos (nome, ano oficial, ganho VKT/dia, mediana atraso, sigma)
projetos = [
    ("Linha 17-Ouro",             2027.0, 0.24, 1.0, 0.45),
    ("Linha 6-Laranja",           2027.5, 1.48, 1.5, 0.50),
    ("Rodoanel Norte + BRTs",     2027.5, 0.60, 1.5, 0.50),
    ("Linha 15-Prata (Ext.)",     2027.8, 0.33, 1.5, 0.50),
    ("Linha 2-Verde (Penha)",     2028.5, 0.75, 2.0, 0.55),
    ("Linha 4-Amarela (Taboão)",  2028.5, 0.26, 2.0, 0.55),
    ("Linha 19-Celeste",          2032.5, 1.48, 4.5, 0.60),
    ("Linha 20-Rosa",             2035.0, 2.82, 6.0, 0.60),
]

# 4. Monte Carlo
datas_colapso = np.full(N_SIM, np.nan)
razoes_dc = np.zeros((N_SIM, n_passos))
velocidades = np.zeros((N_SIM, n_passos))

for sim in range(N_SIM):
    # Atrasos LogNormal por projeto
    entregas_reais = []
    for _, t_prev, delta_c, med_atraso, sigma in projetos:
        atraso = np.random.lognormal(mean=np.log(med_atraso), sigma=sigma)
        entregas_reais.append((t_prev + atraso, delta_c))

    # Taxas estocásticas
    taxa_frota_base = np.random.normal(0.0145, 0.0035)
    taxa_imob_base = np.random.normal(0.0050, 0.0015)
    taxa_degradacao_via = np.random.normal(0.0025, 0.0005)

    D_t = D_0
    colapsou = False

    for idx, t in enumerate(tempos):
        dt_decorrido = t - T_INICIO

        g_pop_inercial = 0.0065 * np.exp(-0.045 * dt_decorrido)
        g_frota = taxa_frota_base * np.exp(-0.025 * dt_decorrido)
        g_imob = taxa_imob_base

        taxa_anual_D = g_pop_inercial + g_frota + g_imob
        if idx > 0:
            D_t *= (1.0 + taxa_anual_D * DT)

        ganho_obras = sum(dc for t_entrega, dc in entregas_reais if t >= t_entrega)
        perda_acumulada = C_0 * taxa_degradacao_via * dt_decorrido
        C_t = max(C_0 * 0.85, C_0 + ganho_obras - perda_acumulada)

        R_t = D_t / C_t
        v_t = V_FLUXO_LIVRE / (1.0 + ALPHA_BPR * (R_t ** BETA_BPR))

        razoes_dc[sim, idx] = R_t
        velocidades[sim, idx] = v_t

        if not colapsou and R_t >= THETA_COLAPSO:
            datas_colapso[sim] = t
            colapsou = True

# 5. Resultados
def formatar_data(ano_decimal):
    if np.isnan(ano_decimal):
        return "Não colapsou"
    ano = int(ano_decimal)
    mes = int(round((ano_decimal - ano) * 12)) + 1
    if mes > 12:
        ano += 1
        mes = 1
    meses = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
             "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
    return f"{meses[mes-1]}/{ano}"

p10, p50, p90 = np.nanpercentile(datas_colapso, [10, 50, 90])

print("\n=== PREVISÃO DE COLAPSO DA MOBILIDADE NA RMSP (BASE: DEZ/2026) ===")
print(f"Cenário Pessimista (P10): {formatar_data(p10)} | {p10 - T_INICIO:.1f} anos")
print(f"Cenário Mediano    (P50): {formatar_data(p50)} | {p50 - T_INICIO:.1f} anos")
print(f"Cenário Otimista   (P90): {formatar_data(p90)} | {p90 - T_INICIO:.1f} anos")

# Cenário determinístico com atraso = mediana (viés médio)
print("\n--- Cenário com atraso médio (determinístico) ---")
entregas_media = [(t_prev + med, dc) for _, t_prev, dc, med, _ in projetos]
D_t = D_0
for idx, t in enumerate(tempos):
    dt_decorrido = t - T_INICIO
    g_pop = 0.0065 * np.exp(-0.045 * dt_decorrido)
    g_frota = 0.0145 * np.exp(-0.025 * dt_decorrido)
    taxa_anual_D = g_pop + g_frota + 0.0050
    if idx > 0:
        D_t *= (1.0 + taxa_anual_D * DT)
    ganho = sum(dc for te, dc in entregas_media if t >= te)
    C_t = max(C_0 * 0.85, C_0 + ganho - C_0 * 0.0025 * dt_decorrido)
    if D_t / C_t >= THETA_COLAPSO:
        print(f"Colapso com atraso médio: {formatar_data(t)} ({t - T_INICIO:.1f} anos)")
        break
