from run import *
import collections,re,gzip
summary={}
for folder in ['a','a-v2','a-image','a-fresh']:
 rows=json.loads((OUT/folder/'summary.json').read_text());summary[folder]={'cases':len(rows),'allSettledOnce':all(r['frameCounts'].get('agent_settled')==1 for r in rows),'allClientPendingEmpty':all(r['pending']==0 for r in rows),'partialJsonLeaks':sum(bool(r.get('partialLeak')) for r in rows),'groups':[]}
 for key in sorted(set((r['version'],r['mode'],r['bytes'],r['chunk']) for r in rows)):
  g=[r for r in rows if (r['version'],r['mode'],r['bytes'],r['chunk'])==key];summary[folder]['groups'].append({'version':key[0],'mode':key[1],'bytes':key[2],'chunk':key[3],'repeats':len(g),'ms':[r['elapsedMs'] for r in g],'peakWorkingSetBytes':[r['peakWorkingSetBytes'] for r in g],'memoryScope':g[0]['memoryScope']})
save('STREAM-SUMMARY.json',summary)
counts=[]
for folder,prefix in [('q-final-litellm','c1-litellm'),('q-final-copilot','github-copilot')]:
 for kind in ['single','split']:
  name=prefix+'-'+kind;r=json.loads((OUT/folder/(name+'.result.json')).read_text());f=json.loads((OUT/folder/(name+'.frozen.json')).read_text());calls=r['streamCalls'];entryCounts={'generation':0,'history':0,'prefix':0}
  for call in calls:
   stack=call['entryStack'];cat='prefix' if 'generateTurnPrefixSummary' in stack else 'history' if 'generateSummaryWithUsage' in stack else 'generation';entryCounts[cat]+=1
  assert entryCounts==r['counts'];counts.append({'case':name,'path':folder+'/'+name+'.result.json','inputSha256':f['inputSha256'],'sourceSha256':f['sourceSha256'],'model':f['model'],'authPath':f['authPath'],'countsFromTransport':r['counts'],'countsFromActualEntryStack':entryCounts,'beforeEstimate':f['beforeEstimate'],'afterEstimate':r['afterEstimate'],'threshold':f['model']['contextWindow']-f['settings']['compaction']['reserveTokens'],'preparation':{'split':f['preparation']['isSplitTurn'],'historyMessages':len(f['preparation']['messagesToSummarize']),'prefixMessages':len(f['preparation']['turnPrefixMessages'])},'compactions':[e for e in r['events'] if e['type'] in ['compaction_start','compaction_end']],'retryEvents':[e for e in r['events'] if 'retry' in e['type']],'observerReturns':'undefined; no replacement/cancel','fixtureUnchanged':r['sourceHashAfter']==f['sourceSha256']})
save('COMPACTION-COUNTS.json',counts)
# Verify old evidence back to its raw files, not only prose.
base=SHARED/'docs/pi-1.5-handoff/W4/protocol';records=[]
for p in base.rglob('*'):
 if p.is_file() and p.suffix=='.json' and any(x in p.name for x in ['p-e-','p-c','p-f']):
  j=json.loads(p.read_text(encoding='utf-8-sig'));records.append({'path':p.relative_to(SHARED).as_posix(),'sha256':digest(p),'jsonType':type(j).__name__,'topKeys':list(j)[:12] if isinstance(j,dict) else None})
save('W4-RAW-RECHECK.json',records)
# Only preserve changed input snapshots; do not overwrite the shared documents.
for row in json.loads((OUT/'input-drift.json').read_text())['changes']:
 q=OUT/'input-drift-snapshots'/row['path'];q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(SHARED/row['path'],q)
for name in ['C1-initial-unapplied.patch','C1-second-unapplied.patch']:
 p=OUT/'patches'/name
 if p.exists():q=OUT/'history/patches'/name;q.parent.mkdir(parents=True,exist_ok=True);p.rename(q)
print('stream runs',sum(x['cases'] for x in summary.values()),'entry counts',[(x['case'],x['countsFromActualEntryStack']) for x in counts],'old raw',len(records))
