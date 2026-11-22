from run import *
p=ROOT/'runtime/agent/npm/node_modules'
for n in ['pi-web-access','@juicesharp/rpiv-ask-user-question','@juicesharp/rpiv-todo','pi-lens','pi-powerline-footer','pi-subagents']:
 j=json.loads((p/n/'package.json').read_text());print(n,j.get('pi'),j.get('main'))
print((OUT/'logs/logic-final.stdout').read_text(encoding='utf-8-sig')[-350:])
