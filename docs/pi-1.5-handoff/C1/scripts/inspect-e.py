from run import *
j=json.loads((OUT/'e-independent/result.json').read_text());print('\n'.join(r['name']+'\n'+r.get('error','')[:1800] for r in j['results'] if not r['ok']))
