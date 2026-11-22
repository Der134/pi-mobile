from run import *
p=OUT/'c-timeout/timeout-queue.json'
if p.exists():
 j=json.loads(p.read_text());print('ms',j['ms']);print([(e['isError'],e['result']) for e in j['events'] if e['type']=='tool_execution_end'])
