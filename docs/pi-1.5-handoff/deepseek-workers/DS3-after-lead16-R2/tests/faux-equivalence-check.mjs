import {createFixtureServer as createOriginal} from
  'file:///F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/tablet/fixture-source/faux-server.mjs';
import {createFixtureServer as createDerived} from '../work/fixtures/faux-server-r2.mjs';
import fs from 'node:fs';

const MODES = ['success', 'error', 'abort', 'large', 'interrupt'];
const tmp = process.argv[2];
fs.rmSync(tmp, {recursive: true, force: true});
fs.mkdirSync(tmp + '/original', {recursive: true});
fs.mkdirSync(tmp + '/derived', {recursive: true});

async function transcript(create, logDir) {
  const server = create(logDir);
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  const port = server.address().port;
  const out = {};
  for (const mode of MODES) {
    for (const followup of [false, true]) {
      const messages = [{role: 'system', content: 'fixture'},
                        {role: 'user', content: 'C1R2 ' + mode}];
      if (followup) {
        messages.push({role: 'assistant', content: [{type: 'toolCall', id: 'x-1', name: 'c1_multi', arguments: {}}]});
        messages.push({role: 'tool', tool_call_id: 'x-1', content: 'tool result'});
      }
      const response = await fetch('http://127.0.0.1:' + port + '/v1/chat/completions', {
        method: 'POST', headers: {'content-type': 'application/json'},
        body: JSON.stringify({model: 'c1-r2', messages}),
      });
      const text = await response.text();
      out[mode + ':' + followup] = {status: response.status, bytes: Buffer.byteLength(text), text};
    }
  }
  server.close();
  await new Promise((resolve) => setTimeout(resolve, 100));
  return out;
}

const original = await transcript(createOriginal, tmp + '/original');
const derived = await transcript(createDerived, tmp + '/derived');
const same = {};
for (const key of Object.keys(original)) {
  same[key] = original[key].status === derived[key].status
      && original[key].text === derived[key].text;
}
// the derived server additionally accepts the new tool-started stage
fs.writeFileSync(tmp + '/equivalence.json', JSON.stringify({
  classification: 'FACT: original fixture server vs derived copy, identical request transcripts',
  comparedModes: MODES,
  byteIdentical: same,
  allIdentical: Object.values(same).every(Boolean),
  newStage: 'interrupt-tools accepted only by the derived copy',
}, null, 1));
console.log(JSON.stringify({allIdentical: Object.values(same).every(Boolean),
                            pairs: Object.keys(same).length,
                            different: Object.keys(same).filter((k) => !same[k])}, null, 1));
process.exit(Object.values(same).every(Boolean) ? 0 : 1);
