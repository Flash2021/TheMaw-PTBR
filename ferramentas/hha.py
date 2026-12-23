"""Pacotes .hha de The Maw: magic, versao, tam. nomes, n; nomes; n x (nome, crc?, compressao 1=deflate, posicao, tamanho, tam. comprimido).
Uso: hha.py extrai <x.hha> <pasta>"""
import struct, zlib, sys, os
def abre(c):
    d = open(c, 'rb').read(); ns, n = struct.unpack_from('<II', d, 8); r = []
    for i in range(n):
        o, h, k, p, t, z = struct.unpack_from('<6I', d, 16+ns+i*24)
        b = d[p:p+z]; b = zlib.decompress(b, -15) if k == 1 else b; assert len(b) == t
        r.append((d[16+o:d.index(b'\0', 16+o)].decode('latin1'), h, b))
    return r
if __name__ == '__main__':
    for n, h, b in abre(sys.argv[2]):
        c = os.path.join(sys.argv[3], n.replace('\\', '/')); os.makedirs(os.path.dirname(c), exist_ok=True); open(c, 'wb').write(b)
