# Roteiro da campanha (o que falta fazer nas placas)

Detalhes de cada comando: `Tutorial_ESP32_Raspberry.html`. Campos em **vermelho** no
`relatorio/relatorio.tex` (`\preencher{...}`) mostram o que anotar; substitua-os pelo valor real.

1. **Firmware**: `cd firmware_esp32 && idf.py set-target esp32 && idf.py build && idf.py -p PORTA flash`.
   Anotar a versão do ESP-IDF.
2. **Montagem**: GPIO25→pino 11 (BCM17), pino 13 (BCM27)→GPIO26, GND↔pino 6. Anotar os modelos das placas.
3. **Loopback** (GPIO25↔GPIO26 na ESP32): `capture.py --run-id loopback-001 --offers 1000 --warmup 0 ...`.
   Anotar a mediana e o máximo (viés da instrumentação).
4. **Boot convencional**: rodar `uname -a; uname -m; zcat /proc/config.gz | grep PREEMPT; stress-ng --version;
   gpioinfo; free -m; cat /proc/swaps` e anotar as saídas (tabela de verificação).
5. **Calibração** (uma vez, sem carga): `benchmark --tune-us 1200 --cpu 2 --policy fifo --priority 40`.
   Guardar a linha `FROZEN_ARGS`.
6. **Piloto**: 1000 ofertas sem carga e com carga; conferir `valida: true` e a ausência de swap/OOM.
7. **E1** (sem carga) e **E2** (com stress-ng): 120000 ofertas + 6000 de aquecimento cada,
   `--run-id E1-5ms-001` / `E2-5ms-001`. Guardar CONFIG/READY/SUMMARY e o log do stress-ng.
   Anotar a temperatura (`vcgencmd measure_temp`) antes e depois.
8. **Trocar para a imagem RT**, repetir a verificação do passo 4 (`/sys/kernel/realtime` = 1) e anotar as
   prioridades das threads de IRQ: `ps -eLo pid,cls,rtprio,comm | grep irq`.
9. **E3** (sem carga) e **E4** (com stress-ng), com os mesmos comandos.
10. **Análise e relatório**: os comandos do README. Depois, escrever a discussão (H1–H3) com
    base nas tabelas 7 e 8, completar o resumo e pôr a URL e o hash do repositório.
11. `git add dados graficos relatorio && git commit` e criar uma tag para a versão usada.
