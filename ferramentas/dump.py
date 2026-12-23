import struct,sys,re
d=open(sys.argv[1],'rb').read()
print(len(d)); 
for i in range(0,256,16): print(hex(i),d[i:i+16].hex(' '),re.sub(rb'[^ -~]',b'.',d[i:i+16]).decode())
a=int(sys.argv[2],16);b=int(sys.argv[3],16)
for m in re.finditer(rb'(?:[^\0][\0-\x20])+\0\0',d[a:b]):
    print(hex(a+m.start()),repr(m.group()[:-2].decode('utf-16le','replace')))
