from pathlib import Path
import collections,hashlib,json

out=Path(__file__).resolve().parent
project=out.parents[3]
sha=lambda b:hashlib.sha256(b).hexdigest()
source=project/'docs/pi-1.5-handoff/C1-R5/COVERAGE-ROWS.json'
rows=json.loads(source.read_text(encoding='utf8'))
assert len(rows)==134 and len({r['id'] for r in rows})==134
assert collections.Counter(r['status'] for r in rows)=={'FACT_LOCAL':121,'FACT_PARTIAL':11,'UNKNOWN':2}
old={r['id']:r for r in rows}
rows=json.loads(source.read_text(encoding='utf8'))
row=next(r for r in rows if r['id']=='schema-001')
assert row['owner']=='C1' and row['status']=='FACT_PARTIAL'
row['status']='FACT_LOCAL'
row['leaderSchemaFix']={
    'classification':'FACT','decision':'User explicitly required all original counterexamples 0..8 to be fixed; no acceptance of those failures.',
    'candidate':'pi 1.5.0 / assetVersion 14 / pipocket-schema-nine-20261105',
    'priorStatus':'FACT_PARTIAL',
    'evidence':['fixed-suite.json','runtime-suite.json','vitest.stdout','build-command.json','runtime-result.json','asset-verification.json','provenance.json'],
    'result':'All 4213 fixed official inputs match their original expected values. All nine previously mismatching inputs now match. No check/errors disagreements. Full Vitest 8732 pass and 17 skip; strict source build exit 0. Real packaged validator and Agent loop 11 cases pass with faux provider.',
    'scope':'Local patched candidate only. Unmodified upstream/W3 asset remains unchanged. No Android/real-provider/complete 2019-09/custom-vocabulary certification.',
    'remainingIntegration':'Final App integration, candidate identity and phone/tablet gates belong to existing C3/W6 device rows; this local status does not close them.',
}
row['leaderSchemaFix']['priorClosure']=row['closure']
row['closure']='FACT local patched candidate14: all original nine counterexamples fixed; all4213 official inputs match unchanged expectations, with zero check/errors disagreements. Final App/device integration is tracked by existing device rows.'
row['remainingAssertions']=[]
row['conditionsHit']='4213 official expected/actual matches;8732 Vitest pass and17 skip; strict source build exit0;11 actual packaged Agent/validator loops.'
row['scope']='Local patched pi1.5.0/assetVersion14 only; no Android, real provider, complete2019-09 or arbitrary custom vocabulary claim.'
row['actualResponse']=row['leaderSchemaFix']['result']
row['evidence']+=row['leaderSchemaFix']['evidence']
changed=[r['id'] for r in rows if r!=old[r['id']]]
assert changed==['schema-001']
assert all(r['owner']==old[r['id']]['owner'] and r['original']==old[r['id']]['original'] for r in rows)
counts=collections.Counter(r['status'] for r in rows)
assert counts=={'FACT_LOCAL':122,'FACT_PARTIAL':10,'UNKNOWN':2}
(out/'COVERAGE-ROWS-candidate14.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
(out/'OPEN-ITEMS-candidate14.json').write_text(json.dumps([r for r in rows if r['status']!='FACT_LOCAL'],ensure_ascii=False,indent=2),encoding='utf8')
(out/'STATUS-UPDATE.json').write_text(json.dumps({'classification':'FACT','scope':'candidate14 only; prior C1-R5 archived table is unchanged','priorTable':str(source),'priorTableSha256':sha(source.read_bytes()),'totalRows':134,'counts':dict(counts),'changedRows':changed,'ownersAndOriginalsPreserved':True},ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'counts':dict(counts),'changedRows':changed}))
