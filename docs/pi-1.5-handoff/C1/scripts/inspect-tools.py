from run import *
for n in ['google-gemini-2.5-flash-blank-0','google-const','google-tool-removal']:
 j=json.loads((OUT/'q-tools-v2'/f'{n}.json').read_text());print(n);print(json.dumps(j['requests'][0]['body'],ensure_ascii=False)[:5000])
print((OUT/'q-oauth-v2/github-copilot-split.stream-entries.jsonl').read_text()[-5000:])
