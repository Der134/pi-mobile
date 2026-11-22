from run import *
import urllib.request
from concurrent.futures import ThreadPoolExecutor
paths=['packages/ai/test/validation.test.ts','packages/ai/test/validation-probes.test.ts','packages/schema/test/validator.test.ts','packages/ai/test/identity.test.ts','packages/ai/test/telemetry.test.ts','packages/agent/test/proxy.test.ts']
base='https://raw.githubusercontent.com/earendil-works/pi/f9a26365568127461c47a07a37dcb42c140a3ac5/'
def fetch(rel):
 p=OUT/'upstream'/rel;p.parent.mkdir(parents=True,exist_ok=True)
 try:p.write_bytes(urllib.request.urlopen(base+rel,timeout=30).read());return {'path':rel,'url':base+rel,'sha256':digest(p)}
 except Exception as e:return {'path':rel,'url':base+rel,'error':str(e)}
save('upstream/regression-sources.json',list(ThreadPoolExecutor(6).map(fetch,paths)))
