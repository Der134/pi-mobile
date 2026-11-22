from run import *
p=OUT/'c-classifier/codemode-classifier-image.json'
if p.exists():
 j=json.loads(p.read_text());print([e for e in j['events'] if e['type']=='tool_execution_end'])
