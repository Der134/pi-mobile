import hashlib, json, urllib.request, urllib.error
from pathlib import Path
from datetime import datetime, timezone
OUT=Path(__file__).resolve().parent
rows=[]
for name,url in [('pi-client','https://pi.dev/oauth/client.json'),('radius-discovery','https://radius.pi.dev/v1/oauth')]:
    r={'classification':'FACT','timeUtc':datetime.now(timezone.utc).isoformat(),'url':url,'method':'GET','authorizationHeader':False,'oauthGrantRequested':False}
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'Accept':'application/json'}),timeout=25) as response:
            data=response.read(1024*1024+1)
            assert len(data)<=1024*1024
            r.update(status=response.status,finalUrl=response.url,contentType=response.headers.get('Content-Type'))
            (OUT/f'{name}.body').write_bytes(data)
            r.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
            try: r['publicMetadata']=json.loads(data)
            except json.JSONDecodeError: r['json']=False
    except (urllib.error.URLError,TimeoutError) as e:
        r.update(errorType=type(e).__name__,error=str(e))
    rows.append(r)
(OUT/'PUBLIC-METADATA.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(rows,ensure_ascii=False,indent=2))
