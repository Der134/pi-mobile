from run import *
s=(SHARED/'docs/pi-1.5-handoff/C1/scripts/q-more.mjs').read_text(encoding='utf-8-sig');head=s[:s.index('const results=[];')].replace("'q-more'","'numeric-r2'").replace("'q-more-'","'numeric-r2-'");tail=s[s.index('for(const spec of '):]
a=tail.index('[');b=tail.index(']){',a)
tail=tail[:a]+"[{name:'q-byte-count',provider:'c1-litellm',status:400,body:{error:{message:'request payload was 5242880 bytes; invalid parameter'}},expected:1},{name:'q-long-number',provider:'c1-litellm',status:400,body:{error:{message:'invalid request number 864503000'}},expected:1}]"+tail[b+1:]
(ROOT/'numeric-r2.mjs').write_text(head+'const results=[];\n'+tail,encoding='utf-8')
