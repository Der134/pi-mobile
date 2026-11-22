from run import *
p=OUT/'c-classifier-v3/codemode-classifier-image.json'
if p.exists():
 j=json.loads(p.read_text());print([{'isError':e['isError'],'content':[c if c['type']!='image' else {'type':'image','mimeType':c['mimeType'],'len':len(c['data'])} for c in e['result']['content']]} for e in j['events'] if e['type']=='tool_execution_end'])
