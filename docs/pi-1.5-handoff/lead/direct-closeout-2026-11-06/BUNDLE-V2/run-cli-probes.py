from pathlib import Path
import concurrent.futures
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time

out = Path(__file__).resolve().parent
meta = json.loads((out / 'TEMP.json').read_text())
engine, work = Path(meta['engine']), Path(meta['root'])
phase = sys.argv[1]
if len(sys.argv) > 2:
    engine = Path(sys.argv[2]).resolve()
    work = engine.parent
assert phase in ('red', 'green')
base = Path(tempfile.mkdtemp(prefix='probes-' + phase + '-', dir=work))
node = 'D:/Programs/nodejs/node.exe'
cli = engine / 'dist/bundle/cli.js'
helper_program = (out / 'actual-app-settings-helper.cjs').read_text(encoding='utf8')
pool = concurrent.futures.ThreadPoolExecutor(max_workers=3)
cases = []

def environment(case):
    case.mkdir()
    agent, cwd = case / 'agent', case / 'cwd'
    agent.mkdir(); cwd.mkdir()
    env = {k: v for k, v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN', 'SECRET', 'API_KEY', 'CREDENTIAL']) and not k.startswith('PI_')}
    env.update({'PI_CODING_AGENT_DIR': str(agent), 'PI_PACKAGE_DIR': str(engine), 'PI_OFFLINE': '1', 'PI_SKIP_VERSION_CHECK': '1', 'HOME': str(case), 'USERPROFILE': str(case), 'XDG_CONFIG_HOME': str(case), 'NODE_OPTIONS': '', 'PROBE_TRACE': str(case / 'trace.jsonl'), 'PROBE_CLI': str(cli), 'PROBE_APP_HELPER': helper_program})
    return env, agent, cwd

def run(name, args, env, cwd, timeout=20):
    argv = [node, '--import', (out / 'cli-hook.mjs').as_uri(), str(cli), *args]
    p = subprocess.run(argv, env=env, cwd=cwd, capture_output=True, timeout=timeout)
    (out / (phase + '-' + name + '.stdout')).write_bytes(p.stdout)
    (out / (phase + '-' + name + '.stderr')).write_bytes(p.stderr)
    return p, argv

def trace(env):
    p = Path(env['PROBE_TRACE'])
    return [json.loads(line) for line in p.read_text(encoding='utf8').splitlines()] if p.exists() else []

env, agent, cwd = environment(base / 'route')
logger = base / 'capture-pm.cjs'
logger.write_text("require('node:fs').appendFileSync(process.env.PROBE_PM_LOG,JSON.stringify(process.argv.slice(2))+'\\n');", encoding='utf8')
env['PROBE_PM_LOG'] = str(base / 'pm-argv.jsonl')
(agent / 'settings.json').write_text(json.dumps({'npmCommand': [node, str(logger), 'pnpm', '--', 'bun']}), encoding='utf8')
p, argv = run('route', ['install', 'npm:probe-route@1.0.0', '--no-approve'], env, cwd)
calls = [json.loads(s) for s in Path(env['PROBE_PM_LOG']).read_text().splitlines()] if Path(env['PROBE_PM_LOG']).exists() else []
cases.append({'case': 'actual CLI install route chooses wrapped command after final separator', 'argv': argv, 'exit': p.returncode, 'capturedArgv': calls, 'passed': p.returncode == 0 and len(calls) == 1 and '--cwd' in calls[0] and '--omit=peer' in calls[0] and '--prefix' not in calls[0], 'trace': trace(env)})

env, agent, cwd = environment(base / 'settings-race')
target = agent / 'settings.json'
env['PROBE_RACE_TARGET'] = str(target)
env['PROBE_SETTINGS_TARGET'] = str(target)
local = base / 'local-package'; local.mkdir()
(local / 'package.json').write_text(json.dumps({'name':'probe-local-package', 'version':'1.0.0', 'pi':{}}), encoding='utf8')
p, argv = run('settings-race', ['install', str(local), '--no-approve'], env, cwd)
after = json.loads(target.read_text()) if target.exists() else None
t = trace(env)
cases.append({'case':'actual CLI first settings creation overlaps actual App helper before pi lock acquisition', 'argv':argv, 'exit':p.returncode, 'after':after, 'trace':t, 'passed':p.returncode == 0 and after is not None and after.get('probeApp') == 'preserve-this-field' and any(x['event']=='actual-app-helper-injected-before-pi-lock' and x['exit']==0 for x in t) and any(x['event']=='actual-settings-withLock-snapshot' and x['lockPresent'] for x in t)})

env, agent, cwd = environment(base / 'mcp-lock')
target = agent / 'mcp.json'
target.write_text(json.dumps({'mcpServers':{'probe-app':{'command':'probe-never-started'}}}), encoding='utf8')
holder = subprocess.Popen([node, '-e', helper_program, str(cli), str(target)], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf8')
try:
    held = json.loads(pool.submit(holder.stdout.readline).result(timeout=12))
    before = target.read_bytes()
    p, argv = run('mcp-lock', ['mcp', 'add', 'probe-pi', '--', 'probe-never-started'], env, cwd)
    unchanged = before == target.read_bytes()
    holder.stdin.write(json.dumps({'next':held['text']})+'\n'); holder.stdin.flush()
    committed = json.loads(pool.submit(holder.stdout.readline).result(timeout=12)); holder.wait(timeout=12)
    retry, _ = run('mcp-retry', ['mcp','add','probe-pi','--','probe-never-started'], env, cwd)
    after = json.loads(target.read_text())
    cases.append({'case':'actual CLI MCP writer respects actual App held lock and succeeds after release', 'argv':argv, 'exitWhileLocked':p.returncode, 'lockError':b'ELOCKED' in p.stderr or b'already being held' in p.stderr, 'unchangedWhileLocked':unchanged, 'retryExit':retry.returncode, 'after':after, 'passed':p.returncode != 0 and unchanged and retry.returncode == 0 and set(after['mcpServers'])=={'probe-app','probe-pi'}, 'trace':trace(env)})
finally:
    if holder.poll() is None: holder.kill(); holder.wait()

env, agent, cwd = environment(base / 'auth-lock')
target = agent / 'auth.json'
env['PROBE_AUTH_TARGET'] = str(target)
holder = subprocess.Popen([node, '-e', helper_program, str(cli), str(target)], env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf8')
try:
    held = json.loads(pool.submit(holder.stdout.readline).result(timeout=12))
    assert held['text'] is None
    rpc_argv = [node,'--import',(out/'cli-hook.mjs').as_uri(),str(cli),'--mode','rpc','--no-extensions','--no-skills','--no-prompt-templates','--no-themes','--no-mcp','--no-approve']
    actor = subprocess.Popen(rpc_argv, env=env, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf8')
    try:
        time.sleep(1.5)
        exists_while_held = target.exists()
        content_while_held = target.read_text() if exists_while_held else None
        writes_while_held = trace(env)
        holder.stdin.write(json.dumps({'next':None})+'\n'); holder.stdin.flush()
        committed = json.loads(pool.submit(holder.stdout.readline).result(timeout=12)); holder.wait(timeout=12)
        actor.stdin.write(json.dumps({'id':'state','type':'get_state'})+'\n'+json.dumps({'id':'commands','type':'get_commands'})+'\n'); actor.stdin.flush()
        lines=[]
        for _ in range(20):
            line = pool.submit(actor.stdout.readline).result(timeout=15)
            if not line: break
            lines.append(json.loads(line))
            if any(x.get('id')=='state' for x in lines) and any(x.get('id')=='commands' for x in lines): break
        actor.stdin.close(); actor.wait(timeout=12)
        stdout='\n'.join(json.dumps(x) for x in lines)+'\n'
        stderr=actor.stderr.read()
        (out/(phase+'-auth-rpc.stdout')).write_text(stdout,encoding='utf8')
        (out/(phase+'-auth-rpc.stderr')).write_text(stderr,encoding='utf8')
        protocol = all(x.get('success') for x in lines if x.get('type')=='response') and {'state','commands'} <= {x.get('id') for x in lines}
        cases.append({'case':'actual CLI RPC auth first creation respects actual App held absent-file lock; get_state/get_commands remain JSONL', 'argv':rpc_argv,'fileExistedWhileAppHeldLock':exists_while_held,'contentWhileHeld':content_while_held,'writesWhileHeld':writes_while_held,'responseTypes':[(x.get('id'),x.get('type'),x.get('success')) for x in lines],'exit':actor.returncode,'passed':not exists_while_held and not any(x['event']=='actual-auth-write' for x in writes_while_held) and protocol and actor.returncode==0, 'trace':trace(env)})
    finally:
        if actor.poll() is None: actor.kill(); actor.wait()
finally:
    if holder.poll() is None: holder.kill(); holder.wait()
pool.shutdown(wait=True)
for c in cases:
    assert not any(x['event']=='NETWORK-DENIED' for x in c.get('trace',[])), c['case']
report={'phase':phase,'cli':str(cli),'cliSha256':hashlib.sha256(cli.read_bytes()).hexdigest(),'scope':'Actual dist/bundle/cli.js entry; controlled command recorder, actual App helper, real filesystem locks, sanitized unique home; Node filesystem hook controls schedule and observes order, no product method replacement; no network/device/model calls','cases':cases,'allPass':all(c['passed'] for c in cases)}
(out/('CLI-'+phase+'.json')).write_text(json.dumps(report,indent=2),encoding='utf8')
print(json.dumps({'allPass':report['allPass'],'cases':[(c['case'],c['passed']) for c in cases]}))
sys.exit(0 if report['allPass'] else 1)
