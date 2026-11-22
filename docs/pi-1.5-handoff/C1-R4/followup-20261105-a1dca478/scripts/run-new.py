from init import *
import re
env={k:v for k,v in os.environ.items() if not re.search('API_KEY|TOKEN|SECRET|CREDENTIAL',k,re.I)};env.update(HOME=str(root/'runtime/home'),USERPROFILE=str(root/'runtime/home'),PI_CODING_AGENT_DIR=str(root/'runtime/agent'),TMP=str(root/'runtime/tmp'),TEMP=str(root/'runtime/tmp'),TMPDIR=str(root/'runtime/tmp'),PI_OFFLINE='1',W4_ROOT=str(root/'runtime'),W4_CLI=str(root/'engine/pi-apk/dist/cli.js'),W4_NODE=shutil.which('node'))
for mode in ['whole','details','none']:
 p=run('lifetime-'+mode,[shutil.which('node'),'--expose-gc','--max-old-space-size=256',root/'diagnostic-lifetime.mjs',mode],root/'runtime/cwd',timeout=45,env=env);print(mode,p.returncode);assert p.returncode==0,p.stderr.decode(errors='replace')
p=run('schema-boundaries',[shutil.which('node'),root/'schema-boundaries.mjs'],root/'runtime/cwd',timeout=45,env=env);print('schema-boundaries',p.returncode);assert p.returncode==0,p.stderr.decode(errors='replace')
