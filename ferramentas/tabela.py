"""Gera traducao/textos.tsv (ID, ingles, portugues) para leitura; a fonte da traducao e traducao/textos.py."""
import sys
sys.path[:0]=['ferramentas','traducao']
from confere import le
rd=lambda p:open(p,'rb').read(); e=lambda s:s.replace('\n','\\n').replace('\t',' ')
with open('traducao/textos.tsv','w',encoding='utf-8',newline='\n') as o:
    o.write('arquivo\tid\ten\tpt\n')
    for n in('game','global'):
        a=le(rd(f'bruto/loadonly/{n}.EgDaDatabase'))[0]; b=le(rd(f'saida/novo/loadonly/{n}.EgDaDatabase'))[0]
        for k in a:
            if k[0]=='ENGLISH' and a[k].strip(): o.write(f'{n}\t{k[1]}\t{e(a[k])}\t{e(b[k])}\n')
