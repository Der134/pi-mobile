from run import *
p=OUT/'q-oauth/github-copilot-split.result.json';j=json.loads(p.read_text());print([(r['category'],r['status'],r['callStack']) for r in j['requests']]);print(j['afterEstimate']);print([(e['type'],e.get('reason')) for e in j['events'] if 'compact' in e['type'] or 'retry' in e['type']])
