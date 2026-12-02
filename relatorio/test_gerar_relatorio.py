"""Autoverificação da formatação (valores fictícios só para o teste; não vão ao relatório)."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location('g', Path(__file__).with_name('gerar_relatorio.py'))
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)

assert g.num('120000') == '120.000'
assert g.num('1234.5', 1) == '1.234,5'
assert g.num('') == '--'
assert g.pct('0.0005') == r'0,0500\,\%'
row = dict(caso='E1', kernel='PREEMPT_RT', carga='Sem carga', ofertas='10', respostas='9',
           mediana_us='1500.0', p99_us='1800', p99_9_us='1900', maximo_observado_us='2000',
           atrasada='0', nao_admitida_ocupado='1', sem_resposta_ao_encerrar='0', taxa_global_falha='0.1')
assert r'PREEMPT\_RT' in g.tabela([row]) and '1.500,0' in g.tabela([row])
row2 = dict(row, caso='E3', p99_9_us='1700', taxa_global_falha='0')
assert '-200' in g.comparacao({'E1': row, 'E3': row2})
print('OK')
