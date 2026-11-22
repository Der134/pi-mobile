from pathlib import Path
import collections,hashlib,json,re

OUT=Path(__file__).resolve().parent
C3=OUT.parents[2]/'C3-R4'
trace=C3/'trace-life-safe/phone-diagnostic-safe/engine-rpc-trace.jsonl'
assert 'trace-life-safe' in trace.parts and trace.name=='engine-rpc-trace.jsonl'
raw=trace.read_bytes()
phases=collections.Counter();generations=collections.Counter();lifecycle=[]
raw_json_invalid=[];line_raw_valid=0;line_raw_count=0;lifecycle_raw_valid=0
unmasked_token_matches=0;unmasked_bearer_matches=0;unmasked_json_fields=0;json_secret_fields=0
credential_keys={'key','apikey','api_key','token','password'}
def walk(value):
    global unmasked_json_fields,json_secret_fields
    if isinstance(value,dict):
        for key,item in value.items():
            if key.lower() in credential_keys and isinstance(item,str):
                json_secret_fields+=1
                if item!='***':unmasked_json_fields+=1
            walk(item)
    elif isinstance(value,list):
        for item in value:walk(item)
for line_number,line in enumerate(raw.decode('utf8').splitlines(),1):
    item=json.loads(line)
    phase=item.get('phase');generation=item.get('generation')
    phases[phase]+=1;generations[generation]+=1
    frame=item.get('raw')
    if not isinstance(frame,str):continue
    unmasked_token_matches+=len(re.findall(r'\b(?:sk|ak|pk|rk|api|key|tok|token)[-_][A-Za-z0-9_-]{10,}',frame))
    for match in re.finditer(r'Bearer\s+([^\s\"\x27\\,}]+)',frame,re.I):
        if not match.group(1).startswith('***'):unmasked_bearer_matches+=1
    try:
        payload=json.loads(frame)
        if phase=='line':line_raw_valid+=1
        if phase in ['signal','process-exit','writer-close-begin','writer-close-ok','writer-close-broken-pipe']:lifecycle_raw_valid+=1
    except json.JSONDecodeError as error:
        payload=None
        raw_json_invalid.append({'outerLine':line_number,'phase':phase,'generation':generation,'isToolcallDelta':bool(re.search(r'"type"\s*:\s*"toolcall_delta"',frame)),'errorKind':error.msg,'errorColumn':error.colno})
    if phase=='line':line_raw_count+=1
    if payload is not None:walk(payload)
    if phase in ['signal','process-exit','writer-close-begin','writer-close-ok','writer-close-broken-pipe']:
        record={'phase':phase,'generation':generation,'at':item.get('at')}
        if isinstance(payload,dict):record.update({k:payload[k] for k in ['pid','code','signal','sent'] if k in payload})
        lifecycle.append(record)
result={'classification':'FACT','traceSha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'rows':sum(phases.values()),'phaseCounts':dict(phases),'generationCounts':dict(generations),'lifecycleWhiteList':lifecycle,'scan':{'scope':'fixed 3-family syntactic scan, not universal secret discovery','unmaskedLongTokenPatterns':unmasked_token_matches,'unmaskedBearerPatterns':unmasked_bearer_matches,'jsonCredentialFields':json_secret_fields,'unmaskedJsonCredentialFields':unmasked_json_fields},'rawFramesPrintedOrCopied':False,'unsafeLegacyTracesRead':False}
reported_path=C3/'trace-life-safe/phone-diagnostic-safe/trace-json-validation.json'
reported=json.loads(reported_path.read_text(encoding='utf8'))
line_invalid=[x for x in raw_json_invalid if x['phase']=='line']
assert reported['outer_jsonl_valid'] and reported['total_rows']==sum(phases.values())==181
assert reported['line_phase_count']==line_raw_count==129
assert reported['line_raw_invalid_json']==len(line_invalid)==6
assert all(x['isToolcallDelta'] for x in line_invalid)
assert reported['lifecycle_raw_json_valid'] and lifecycle_raw_valid==len(lifecycle)==4
validation={'classification':'FACT','sourceReportSha256':hashlib.sha256(reported_path.read_bytes()).hexdigest(),'traceSha256':result['traceSha256'],'outerJsonRowsValid':sum(phases.values()),'lineRawCount':line_raw_count,'lineRawValid':line_raw_valid,'lineRawInvalid':line_invalid,'lifecycleRawValid':lifecycle_raw_valid,'reportedCountsIndependentlyMatched':True,'scope':'redacted diagnostic lifecycle observation only; not a complete protocol replay or ID-merge fixture; invalid diagnostic raw does not establish invalid App input'}
(OUT/'RAW-JSON-CHECK.json').write_text(json.dumps(validation,indent=2),encoding='utf8')
result['rawJsonValidation']={'lineRawCount':line_raw_count,'lineRawValid':line_raw_valid,'lineRawInvalid':len(line_invalid),'invalidLineRowsAllToolcallDelta':True,'lifecycleRawValid':lifecycle_raw_valid,'completeProtocolReplayEligible':False}
(OUT/'SAFE-TRACE-SUMMARY.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps({'rows':result['rows'],'lifecycleEvents':len(lifecycle),'rawJsonValidation':result['rawJsonValidation'],'scan':result['scan']}))
