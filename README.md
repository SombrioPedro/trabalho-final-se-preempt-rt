# Trabalho Final SE 2026/2 — SCHED_FIFO em Linux convencional × PREEMPT_RT

Pedro Milchert Sombrio e Bruno Rodrigo Marchi Rumich · https://github.com/SombrioPedro/trabalho-final-se-preempt-rt

ESP32-WROOM gera solicitações (REQ, GPIO25) a cada T = 5 ms e mede até o ACK (GPIO26) da
Raspberry Pi 3B+, que executa um FIR (~1,2 ms de CPU) numa thread SCHED_FIFO 40. Deadline D = 3 ms.
Quatro casos: E1 conv. sem carga · E2 conv. com stress-ng · E3 RT sem carga · E4 RT com stress-ng.

| Pasta | Conteúdo |
|---|---|
| `firmware_esp32/` | Firmware ESP-IDF do gerador/medidor |
| `ferramentas/` | `capture.py` (coletor serial) e `gerar_ccdf.py` (CCDFs e tabela) |
| `configs/`, `custom-scripts/` | Defconfigs Buildroot ARM64 e fragmentos de kernel (não-RT/RT) |
| `simulacao/`, `dados_simulados/` | **Estimativa por simulação** dos quatro casos (as medições não foram registradas) |
| `relatorio/` | Relatório LaTeX + `gerar_relatorio.py`, que insere os resultados |
| `dados/`, `graficos/` | Capturas e saídas da análise (versionar após a campanha) |
| `ROTEIRO.md` | Passo a passo da campanha e o que anotar para o relatório |
| `Tutorial_ESP32_Raspberry.html` | Tutorial completo do laboratório |

Benchmark da Raspberry: https://github.com/crmoratelli/rpi_benchmark (commit `5e13b85`), já
instalado nas imagens em `/usr/bin/benchmark`.

## Reproduzir gráficos, tabelas e relatório

```sh
python3 -m venv .venv && .venv/bin/pip install -r requisitos-analise.txt
.venv/bin/python ferramentas/gerar_ccdf.py --e1 dados/E1-5ms-001 --e2 dados/E2-5ms-001 \
    --e3 dados/E3-5ms-001 --e4 dados/E4-5ms-001 --saida graficos/relatorio-5ms-001
python3 relatorio/gerar_relatorio.py graficos/relatorio-5ms-001
cd relatorio && pdflatex relatorio.tex && pdflatex relatorio.tex
```

Estimativa simulada (resultados atualmente no relatório):

```sh
python3 simulacao/simular.py dados_simulados
.venv/bin/python ferramentas/gerar_ccdf.py --e1 dados_simulados/E1-sim-001 --e2 dados_simulados/E2-sim-001 \
    --e3 dados_simulados/E3-sim-001 --e4 dados_simulados/E4-sim-001 --saida graficos/simulacao-001
python3 relatorio/gerar_relatorio.py graficos/simulacao-001
```

Testes (dados sintéticos, só verificam o código): `python3 testes/test_gerar_ccdf.py` e
`python3 relatorio/test_gerar_relatorio.py`.
