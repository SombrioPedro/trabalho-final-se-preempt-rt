#!/usr/bin/env python3
"""Insere no relatório as figuras e tabelas geradas por ferramentas/gerar_ccdf.py.

Uso:  python3 relatorio/gerar_relatorio.py graficos/relatorio-5ms-001
Depois: cd relatorio && pdflatex relatorio.tex && pdflatex relatorio.tex
Sem argumento, remove os resultados inseridos (o relatório volta aos quadros "aguardando coleta").
"""
import csv
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / 'resultados'
FIGS = ('ccdf_sem_carga.pdf', 'ccdf_com_carga.pdf')


def num(v, nd=0):
    """Formata número no padrão brasileiro; vazio vira travessão."""
    if v in ('', None):
        return '--'
    s = f'{float(v):,.{nd}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def pct(v):
    return '--' if v in ('', None) else num(float(v) * 100, 4) + r'\,\%'


def tabela(rows):
    linhas = []
    for r in rows:
        linhas.append(' & '.join([
            r['caso'], r['kernel'].replace('_', r'\_'), r['carga'], num(r['ofertas']), num(r['respostas']),
            num(r['mediana_us'], 1), num(r['p99_us']), num(r['p99_9_us']), num(r['maximo_observado_us']),
            num(r['atrasada']), num(r['nao_admitida_ocupado']), num(r['sem_resposta_ao_encerrar']),
            pct(r['taxa_global_falha'])]) + r' \\')
    return '\n'.join(linhas) + '\n'


def comparacao(by):
    """Diferenças numéricas entre pares; a interpretação fica no texto do relatório."""
    pares = [('E1', 'E3', 'Kernels sem carga (E3 $-$ E1)'),
             ('E2', 'E4', 'Kernels com carga (E4 $-$ E2)'),
             ('E1', 'E2', 'Efeito da carga, convencional (E2 $-$ E1)'),
             ('E3', 'E4', r'Efeito da carga, PREEMPT\_RT (E4 $-$ E3)')]
    linhas = []
    for a, b, nome in pares:
        if a not in by or b not in by:
            continue
        def d(k, fn=num):
            x, y = by[a][k], by[b][k]
            return '--' if '' in (x, y) else fn(float(y) - float(x))
        linhas.append(f"{nome} & {d('mediana_us', lambda v: num(v, 1))} & {d('p99_us')} & "
                      f"{d('p99_9_us')} & {d('maximo_observado_us')} & {d('taxa_global_falha', pct)}" + r' \\')
    return '\n'.join(linhas) + '\n'


def main(argv):
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    if not argv:
        # Tabelas sempre existem: \input em tabular não tolera \IfFileExists.
        espera = r'\multicolumn{%d}{c}{\textcolor{red}{Aguardando coleta física}} \\' + '\n'
        (OUT / 'tabela.tex').write_text(espera % 13)
        (OUT / 'comparacao.tex').write_text(espera % 6)
        print('Resultados removidos; relatório volta ao modo "aguardando coleta".')
        return 0
    src = Path(argv[0])
    with (src / 'estatisticas.csv').open(newline='') as f:
        rows = sorted(csv.DictReader(f), key=lambda r: r['caso'])
    for fig in FIGS:
        shutil.copy(src / fig, OUT / fig)
    (OUT / 'tabela.tex').write_text(tabela(rows))
    (OUT / 'comparacao.tex').write_text(comparacao({r['caso']: r for r in rows}))
    if len(rows) < 4:
        (OUT / 'parcial.flag').write_text('')
    print(f'{len(rows)} caso(s) inseridos de {src}. Compile: cd relatorio && pdflatex relatorio.tex (2x)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
