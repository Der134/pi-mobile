from run import *
import re
name=sys.argv[1]
env={k:v for k,v in os.environ.items() if not re.search('API_KEY|TOKEN|SECRET|CREDENTIAL',k,re.I)}
for sub in ['home','agent','cwd','tmp']:(ROOT/'runtime'/sub).mkdir(parents=True,exist_ok=True)
env.update(HOME=str(ROOT/'runtime/home'),USERPROFILE=str(ROOT/'runtime/home'),PI_CODING_AGENT_DIR=str(ROOT/'runtime/agent'),TMP=str(ROOT/'runtime/tmp'),TEMP=str(ROOT/'runtime/tmp'),TMPDIR=str(ROOT/'runtime/tmp'),PI_OFFLINE='1',W4_ROOT=str(ROOT/'runtime'),W4_CLI=str(ROOT/'engine150/pi-apk/dist/cli.js'),W4_NODE=shutil.which('node'),C1_ROOT=str(ROOT))
r=run(name,[env['W4_NODE'],str(ROOT/(sys.argv[2] if len(sys.argv)>2 else name+'.mjs'))],ROOT/'runtime/cwd',env,3600)
print(json.dumps(r));sys.exit(r['exitCode'] if r['exitCode'] is not None else 124)
