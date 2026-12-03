# O DIA EM QUE SÃO PAULO VAI COLAPSAR

Modelo open-source de Monte Carlo para prever o colapso da mobilidade/tráfego na Região Metropolitana de São Paulo (RMSP).

## Arquivos principais

- `esqueleto_monte_carlo_rmsp.py` — Esqueleto modular com os motores (ModeloDemanda, ModeloOferta) + Monte Carlo
- `parametros_rmsp.yaml` — Parâmetros de calibração
- `simulacao_fiel_rmsp.py` — Simulação mais direta calibrada para ~Jan/2040
- `parametros_historicos_rmsp.md` — Notas de calibração histórica

## Como rodar

```bash
pip install numpy scipy pyyaml matplotlib
python esqueleto_monte_carlo_rmsp.py
```

Projeto reutilizável. Contribuições bem-vindas.
