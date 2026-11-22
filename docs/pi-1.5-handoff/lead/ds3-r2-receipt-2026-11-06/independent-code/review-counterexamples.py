import copy,json,sys
from pathlib import Path
from types import SimpleNamespace as S
sys.path.insert(0,str(Path(sys.argv[1])/"tools"))
from ds3r1 import layout as L,expectations as E
from ds3r1.lifecycle_extra import CaseCTools
from ds3r1.device import GateBlocked
image="[Image: original 4096x2048, displayed at 2000x1000. Multiply coordinates by 2.05 to map to original image.]"
cards=[L.Card(x,"interrupt-tools","success",1.0,"FINAL-"+x+" "+image,"ts-"+x) for x in "ABC"]
snap=L.Snapshot("prep","nonce",[],"a"*64,100);snap.cards=cards
binding={"toolCalls":[{"id":"t-"+x,"name":"c1_multi","arguments":{"label":x,"mode":"interrupt-tools"}} for x in "ABC"],"toolResults":[{"toolCallId":"t-"+x,"toolName":"c1_multi","texts":["FINAL-"+x,image],"imageCount":1} for x in "ABC"],"roundId":"case-c-tools-interrupt-tools-r01"}
md={"toolRequest":{"serial":1,"fixtureIndex":0,"responseEndsDone":True,"deliberateDisconnect":False},"followup":{"serial":1,"fixtureIndex":1,"deliberateDisconnect":True,"responseEndsDone":False,"responseBytes":900,"responseSha256":"b"*64}}
stable={"consecutive":3,"cardHashes":sorted(snap.card_hashes())}
record={"roundId":binding["roundId"],"mode":"interrupt-tools","fixtureRequest":{"serial":1,"index":0}}
checks=[]
for serial in (1,2):
 m=copy.deepcopy(md);m["followup"]["serial"]=serial
 v=E.verify_tool_started_truncation(snap,[],binding,m,stable,round_info=record)
 checks.append({"case":"followup-serial-"+str(serial),"ok":v.ok,"status":v.status,"failedChecks":[c for c in v.checks if not c["ok"]],"reasons":v.reasons})
first={"serial":1,"mode":"interrupt-tools","followup":False,"responseEndsDone":True,"deliberateDisconnect":False,"responseBytes":900,"responseSha256":"b"*64}
case=object.__new__(CaseCTools);case.cfg={"fixtureRequestLog":"controlled"}
case.fixture=S(rows=lambda:[first]);case.run_state={}
case._send_mode=lambda *a,**k:record;case._save=lambda:None
try:
 checks.append({"case":"K3-before-followup-arrives","result":case.k_send()})
except GateBlocked as ex:
 checks.append({"case":"K3-before-followup-arrives","exception":"GateBlocked","reasons":ex.reasons})
out={"scope":"Exact DS3-R2 methods with controlled host inputs; no network/ADB/device","source":sys.argv[1],"checks":checks}
Path(sys.argv[2]).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=False))
