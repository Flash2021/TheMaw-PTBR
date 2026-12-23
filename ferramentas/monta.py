"""Empacota saida/novo como remendo: blocos no fim do .hha + tabela nova; e lista de trocas do TheMaw.exe.
Uso: monta.py <pasta do jogo original>  -> instalador/arquivos/* e instalador/dados.iss"""
import sys,os,struct,zlib,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hha import abre
J=sys.argv[1]; N='saida/novo/'; A='instalador/arquivos/'; sha=lambda b:hashlib.sha1(b).hexdigest(); iss=['// gerado por ferramentas\\monta.py','const']
def pacote(nome,troca):
    d=open(f'{J}/content/{nome}.hha','rb').read(); ns,n=struct.unpack_from('<II',d,8); T=16+ns+24*n; t=bytearray(d[:T]); fim=b''; base=len(d)
    nomes=[]
    for i in range(n):
        p=16+ns+24*i; o=struct.unpack_from('<I',d,p)[0]; k=d[16+o:d.index(b'\0',16+o)].decode('latin1'); nomes.append(k)
        if k in troca:
            b=open(N+troca[k],'rb').read(); c=zlib.compressobj(9,8,-15); z=c.compress(b)+c.flush()
            fim+=bytes(-(base+len(fim))%16); struct.pack_into('<4I',t,p+8,1,base+len(fim),len(b),len(z)); fim+=z
    assert all(nomes.count(k)==1 for k in troca)
    open(A+nome+'_ptbr.bin','wb').write(fim); open(A+nome+'_tab_ptbr.bin','wb').write(t); open(A+nome+'_tab_original.bin','wb').write(d[:T])
    novo=bytes(t)+d[T:]+fim; U=nome.upper(); os.makedirs('saida/pacotes',exist_ok=True); open(f'saida/pacotes/{nome}.hha','wb').write(novo)
    a={x[0]:x[2] for x in abre(f'{J}/content/{nome}.hha')}; b={x[0]:x[2] for x in abre(f'saida/pacotes/{nome}.hha')}
    assert list(a)==list(b) and {k for k in a if a[k]!=b[k]}==set(troca) and all(b[k]==open(N+v,'rb').read() for k,v in troca.items())
    iss.extend([f'  {U}_TAM = {len(d)};',f'  {U}_TAB = {T};',f"  {U}_SHA = '{sha(d)}';",f"  {U}_SHA_PT = '{sha(novo)}';",f"  {U}_SHA_MEIO = '{sha(d[T:])}';"])
    iss.append(f"  {U}_BIN = '{sha(fim)}';")
    print(nome,len(d),'+',len(fim))
pacote('loadonly',{'game.EgDaDatabase':'loadonly/game.EgDaDatabase','global.EgDaDatabase':'loadonly/global.EgDaDatabase','ui\\controlsmenuWin.lua':'loadonly/ui/controlsmenuWin.lua'})
pacote('textures',{f'MawFonts{i}':f'textures/MawFonts{i}' for i in range(3)})
a=open(J+'/TheMaw.exe','rb').read(); b=open(N+'TheMaw.exe','rb').read(); assert len(a)==len(b)
r=[];i=0
while i<len(a):
    if a[i]!=b[i]:
        j=i; u=i
        while j<len(a) and j-u<8:
            if a[j]!=b[j]: u=j
            j+=1
        r.append((i,u+1)); i=u+1
    else: i+=1
for q,x in(('ptbr',b),('original',a)): open(A+f'exe_{q}.bin','wb').write(b''.join(x[s:e] for s,e in r))
iss+=[f'  EXE_TAM = {len(a)};',f"  EXE_SHA = '{sha(a)}';",f"  EXE_SHA_PT = '{sha(b)}';"]; iss+=['','procedure TrechosExe(D, B: TFileStream);','begin']+[f'  Trecho(D, B, {s}, {e-s});' for s,e in r]+['end;']; print('exe trocas',len(r),sum(e-s for s,e in r),'bytes')
open('instalador/dados.iss','w',encoding='ascii').write('\n'.join(iss)+'\n')
