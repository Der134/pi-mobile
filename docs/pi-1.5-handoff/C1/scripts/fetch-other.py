from run import *
import urllib.request
names=['anthropic-mid-conversation-effort.test.ts','transcript-tool-changes.test.ts','typesafe-system-one.test.ts','cloudflare-workers-ai-system-one.test.ts','identity.test.ts','opencode-provider-headers.test.ts','telemetry.test.ts','telemetry-options.test.ts']
for n in names:
 u='https://raw.githubusercontent.com/earendil-works/pi/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/ai/test/'+n;p=OUT/'upstream'/n
 if not p.exists():p.write_bytes(urllib.request.urlopen(u,timeout=60).read())
 save('upstream/'+n+'.source.json',{'url':u,'sha256':digest(p)})
