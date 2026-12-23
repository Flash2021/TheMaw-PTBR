"""Onde cada texto aparece: tela, fonte, escala, caixa, posicao."""
import re,sys,collections
S={}
for l in open('dados/global.txt',encoding='utf-8'):
    p,t,o,v=l.rstrip('\n').split(' ',3)
    S[p]=v
names={}
def nm(p):
    # nomes dos atores no caminho
    r=[]
    for m in re.finditer(r'(SubActors|Entries)\[\d+\]',p):
        q=p[:m.end()]
        n=S.get(q+'/Names') or S.get(q+'/Name') or '?'
        r.append(str(eval(n)) if n!='?' else '?')
    return '>'.join(r[1:])
for p in S:
    if re.search(r'AttributeStates\[\d+\]/String$',p) and S[p] not in('None',"''"):
        b=p[:-6]; g=lambda k:S.get(b+k)
        a=b.split('/UiAttributes')[0]
        pos=[S.get(a+'/'+k) for k in('Position','Transform/Position','LocalPosition')]
        print(S[p].strip("'"),'|',nm(p),'|',(g('FontName') or '').strip("'"),g('ScaleX'),g('ScaleY'),'F',g('Flags'),'W',g('Width'),'H',g('Height'),[x for x in pos if x])
