from run import *
p=OUT/'patches/C1-v1-stable-partial-tool-results.patch';b=p.read_bytes();i=b.index(b'--- /dev/null');print(repr(b[i-90:i+150]));print('CRLF',b.count(b'\r\n'))
