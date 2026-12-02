#!/usr/bin/env python3
"""Estimativa por SIMULAÇÃO dos casos E1–E4 (não são medições nas placas).

Reproduz o protocolo do firmware (calendário T fixo, uma solicitação em voo, recusa por
ocupação, janela final) e sorteia o tempo de resposta de cada solicitação admitida como
    R = instrumentação + IRQ/despertar + FIR * (contenção de memória) + escrita de ACK + atrasos de cauda.
Grava ofertas.csv e resumo.json no mesmo formato do coletor, com "simulado": true nos metadados,
para que ferramentas/gerar_ccdf.py produza as CCDFs e a tabela sem alteração.

Uso: python3 simulacao/simular.py dados_simulados
"""
import csv
import json
import random
import sys
from pathlib import Path

T, D, G = 5000, 3000, 1_000_000          # µs (protocolo vigente)
N, WARMUP = 120_000, 6_000
C_FIR = 1200.0                             # µs de CPU calibrados (±5% no piloto)

# Parâmetros do modelo (µs). Ordens de grandeza ancoradas em medições publicadas na
# Raspberry Pi 3 (ver relatório): médias parecidas entre kernels; máximos ~1,2 ms no
# kernel padrão contra dezenas de µs com PREEMPT_RT; cauda pior sob carga.
# Cauda: lista de (probabilidade por solicitação, sorteador do atraso extra).
MODELO = {
    'E1': dict(kernel='convencional', carga=False, despertar=(30, .25), contencao=(0, 0),
               cauda=[(2e-3, ('exp', 40)), (2e-5, ('uni', 100, 400))]),
    'E2': dict(kernel='convencional', carga=True, despertar=(30, .30), contencao=(.10, .03),
               cauda=[(3e-2, ('exp', 60)), (1e-3, ('exp+', 300, 100)),
                      (5e-5, ('uni', 1200, 2500)), (5e-6, ('uni', 3700, 5000))]),
    'E3': dict(kernel='PREEMPT_RT', carga=False, despertar=(38, .25), contencao=(0, 0),
               cauda=[(2e-3, ('exp', 20)), (2e-5, ('uni', 30, 60))]),
    'E4': dict(kernel='PREEMPT_RT', carga=True, despertar=(38, .30), contencao=(.10, .03),
               cauda=[(3e-2, ('exp', 15)), (1e-3, ('exp+', 40, 20)), (5e-5, ('uni', 80, 180))]),
}
SEMENTES = {'E1': 101, 'E2': 202, 'E3': 303, 'E4': 404}


def extra(rng, d):
    kind, *a = d
    if kind == 'exp':
        return rng.expovariate(1 / a[0])
    if kind == 'exp+':
        return a[1] + rng.expovariate(1 / a[0])
    return rng.uniform(a[0], a[1])


def resposta(rng, m):
    med, sig = m['despertar']
    r = 3 + rng.uniform(0, 2)                                  # clock antes de REQ + ISR de ACK no ESP32
    r += rng.lognormvariate(0, sig) * med                      # IRQ GPIO + despertar da thread FIFO
    mu, sd = m['contencao']
    r += C_FIR * (1 + rng.gauss(0, .004)) * (1 + max(0.0, rng.gauss(mu, sd)))
    r += 5                                                     # ioctl de escrita de ACK
    for p, d in m['cauda']:
        if rng.random() < p:
            r += extra(rng, d)
    return int(round(r))


def simular(caso, pasta):
    m, rng = MODELO[caso], random.Random(SEMENTES[caso])
    run = f'{caso}-sim-001'
    pasta.mkdir(parents=True)
    contagens = dict(no_prazo=0, atrasada=0, nao_admitida_ocupado=0, sem_resposta_ao_encerrar=0)
    ack_pendente = None                                        # instante do ACK da solicitação em voo
    a0, max_atraso = 1_000_000, 0
    with (pasta / 'ofertas.csv').open('x', newline='') as f:
        w = csv.writer(f)
        w.writerow(['execucao', 'fase', 'indice', 'previsto_us', 'emissao_us', 'ack_us',
                    'resposta_us', 'estado', 'atraso_gerador_us', 'falha_gerador'])
        for i in range(WARMUP + N):
            fase, idx = ('aquecimento', i) if i < WARMUP else ('coleta', i - WARMUP)
            prev = a0 + i * T
            atraso = rng.randint(0, 2)
            max_atraso = max(max_atraso, atraso)
            if ack_pendente is not None and ack_pendente > prev:
                w.writerow([run, fase, idx, prev, '', '', '', 'nao_admitida_ocupado', atraso, 0])
                estado = 'nao_admitida_ocupado'
            else:
                req = prev + atraso
                r = resposta(rng, m)
                ack_pendente = req + r
                estado = 'no_prazo' if r <= D else 'atrasada'
                w.writerow([run, fase, idx, prev, req, req + r, r, estado, atraso, 0])
            if fase == 'coleta':
                contagens[estado] += 1
    assert sum(contagens.values()) == N
    resp = contagens['no_prazo'] + contagens['atrasada']
    meta = dict(ofertas=N, aquecimento_ofertas=WARMUP, periodo_us=T, deadline_us=D,
                janela_final_us=G, req_gpio=25, ack_gpio=26, simulado=True,
                modelo=dict(MODELO[caso], semente=SEMENTES[caso], c_fir_us=C_FIR))
    resumo = dict(execucao=run, valida=True, erros=[], metadados=meta,
                  integridade=dict(overflow=0, ack_inesperado=0, ofertas_perdidas_gerador=0,
                                   erros_gpio_timer=0, flags=0),
                  run_tag='SIMULACAO', contagens=contagens, respostas_observadas=resp,
                  fracao_respostas=resp / N, taxa_global_falha=(N - contagens['no_prazo']) / N,
                  crc_erros=0, bytes_inesperados=0, atraso_maximo_gerador_us=max_atraso)
    (pasta / 'resumo.json').write_text(json.dumps(resumo, indent=2, ensure_ascii=False) + '\n')
    print(f'{run}: {contagens}')


if __name__ == '__main__':
    base = Path(sys.argv[1] if len(sys.argv) > 1 else 'dados_simulados')
    for caso in MODELO:
        simular(caso, base / f'{caso}-sim-001')
