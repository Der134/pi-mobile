import {createFixtureServer} from '../work/fixtures/faux-server-r2.mjs';
import fs from 'node:fs';

const logDir = process.argv[2];
fs.rmSync(logDir, {recursive: true, force: true});
const server = createFixtureServer(logDir);
await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const port = server.address().port;

async function post(mode, followup) {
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
  return {status: response.status, bytes: Buffer.byteLength(text)};
}

const calls = [
  ['interrupt', false], ['interrupt', true],
  ['interrupt-tools', false], ['interrupt-tools', true],
  ['success', false],
];
const responses = [];
for (const [mode, followup] of calls) responses.push(await post(mode, followup));
server.close();
await new Promise((resolve) => setTimeout(resolve, 120));

const rows = fs.readFileSync(logDir + '/requests.jsonl', 'utf8')
  .trim().split('\n').filter(Boolean).map((line) => JSON.parse(line));
const forbidden = ['body', 'request', 'response', 'messages', 'content', 'authorization', 'apiKey'];
const bodyLeaks = rows.flatMap((row) => forbidden.filter((key) => key in row));
const early = rows.find((row) => row.mode === 'interrupt' && row.followup === false);
const earlyFollow = rows.find((row) => row.mode === 'interrupt' && row.followup === true);
const toolsFirst = rows.find((row) => row.mode === 'interrupt-tools' && row.followup === false);
const toolsFollow = rows.find((row) => row.mode === 'interrupt-tools' && row.followup === true);
const checks = {
  'five-rows-logged': rows.length === 5,
  'early-truncated': early && early.deliberateDisconnect === true
      && early.responseEndsDone === false && early.responseTruncated === true,
  'early-followup-not-truncated': earlyFollow && earlyFollow.deliberateDisconnect === false
      && earlyFollow.responseEndsDone === true,
  'tool-request-complete': toolsFirst && toolsFirst.deliberateDisconnect === false
      && toolsFirst.responseEndsDone === true,
  'tool-followup-truncated': toolsFollow && toolsFollow.deliberateDisconnect === true
      && toolsFollow.responseEndsDone === false && toolsFollow.responseTruncated === true,
  'positive-responseBytes': rows.every((row) => Number.isInteger(row.responseBytes) && row.responseBytes > 0),
  'sha256-shape': rows.every((row) => typeof row.responseSha256 === 'string' && /^[0-9a-f]{64}$/.test(row.responseSha256)),
  'no-request-or-response-bodies': bodyLeaks.length === 0,
  'no-credentials': !rows.some((row) => JSON.stringify(row).match(/sk-|Bearer|TOKEN|SECRET/i)),
};
console.log(JSON.stringify({
  classification: 'FACT: real invocation of the derived controlled faux server on loopback; '
                  + 'derived metadata only; two truncation stages kept separate',
  responses, rows: rows.map((row) => Object.fromEntries(Object.entries(row)
    .filter(([key]) => key !== 'url'))), checks,
  allPassed: Object.values(checks).every(Boolean),
}, null, 1));
process.exit(Object.values(checks).every(Boolean) ? 0 : 1);
