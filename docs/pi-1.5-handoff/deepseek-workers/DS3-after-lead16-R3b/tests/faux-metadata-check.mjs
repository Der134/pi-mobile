// DS3-R3 metadata gate: the CONTROLLED faux server is exercised on a real loopback
// socket and every 200 response is verified from what the client actually received
// (status, byte length, sha256, SSE end marker) against the server's derived metadata
// row.  The server writes its row BEFORE sending; a pre-send log is therefore never
// treated as evidence that the client received the bytes.  Only derived metadata is
// persisted - never request/response bodies.
//
// Usage: node faux-metadata-check.mjs <NON-EXISTING owned log directory>
import {createFixtureServer} from '../work/fixtures/faux-server-r2.mjs';
import crypto from 'node:crypto';
import fs from 'node:fs';

const logDir = process.argv[2];
if (!logDir) {
  console.error('usage: node faux-metadata-check.mjs <new-log-dir>');
  process.exit(2);
}
if (fs.existsSync(logDir)) {
  console.error('the log directory must not exist; refusing to reuse ' + logDir);
  process.exit(2);
}

const server = createFixtureServer(logDir);
await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
const port = server.address().port;
const FORBIDDEN = ['body', 'request', 'response', 'messages', 'content', 'authorization',
  'apiKey'];

function sha256(buffer) {
  return crypto.createHash('sha256').update(buffer).digest('hex');
}

function expectedFlags(mode, followup) {
  const truncated = (mode === 'interrupt' && !followup)
    || (mode === 'interrupt-tools' && followup);
  return {deliberateDisconnect: truncated, responseEndsDone: !truncated,
          responseTruncated: truncated};
}

async function post(mode, followup) {
  const messages = [{role: 'system', content: 'fixture'},
    {role: 'user', content: 'C1R2 ' + mode}];
  if (followup) {
    messages.push({role: 'assistant', content: [{type: 'toolCall', id: 'x-1',
      name: 'c1_multi', arguments: {}}]});
    messages.push({role: 'tool', tool_call_id: 'x-1', content: 'tool result'});
  }
  const response = await fetch('http://127.0.0.1:' + port + '/v1/chat/completions', {
    method: 'POST', headers: {'content-type': 'application/json'},
    body: JSON.stringify({model: 'c1-r2', messages}),
  });
  const buffer = Buffer.from(await response.arrayBuffer());
  const text = buffer.toString('utf8');
  return {status: response.status, bytes: buffer.byteLength, sha256: sha256(buffer),
          ended: text.includes('data: [DONE]')};
}

const CALLS = [['interrupt', false], ['interrupt', true],
  ['interrupt-tools', false], ['interrupt-tools', true], ['success', false]];
const requests = [];
for (const [mode, followup] of CALLS) {
  requests.push(Object.assign({mode, followup}, await post(mode, followup)));
}
server.close();
await new Promise((resolve) => setTimeout(resolve, 150));

const rows = fs.readFileSync(logDir + '/requests.jsonl', 'utf8').trim().split('\n')
  .filter(Boolean).map((line) => JSON.parse(line));

function verify(clientRequests, logRows) {
  const checks = [];
  const add = (name, ok, detail) => checks.push({name, ok: Boolean(ok), detail});
  add('five-rows-logged', logRows.length === 5 && clientRequests.length === 5,
      {rows: logRows.length, requests: clientRequests.length});
  const serials = logRows.map((row) => row.serial);
  add('one-serial-per-http-request',
      serials.every((serial, index) => Number.isInteger(serial) && serial === index + 1),
      serials);
  for (let index = 0; index < clientRequests.length; index += 1) {
    const request = clientRequests[index];
    const row = logRows[index] || {};
    const expect = expectedFlags(request.mode, request.followup);
    const tag = request.mode + (request.followup ? '-followup' : '-toolrequest');
    add(tag + '-status-200', request.status === 200, request.status);
    add(tag + '-row-identity',
        row.mode === request.mode && row.followup === request.followup
        && row.serial === index + 1,
        {row: {mode: row.mode, followup: row.followup, serial: row.serial}});
    add(tag + '-client-bytes', row.responseBytes === request.bytes,
        {row: row.responseBytes, client: request.bytes});
    add(tag + '-client-sha256', row.responseSha256 === request.sha256,
        {row: row.responseSha256, client: request.sha256});
    add(tag + '-client-end-marker', row.responseEndsDone === request.ended
        && row.responseTruncated === !request.ended,
        {rowEndsDone: row.responseEndsDone, clientEnded: request.ended});
    add(tag + '-declared-truncation',
        row.deliberateDisconnect === expect.deliberateDisconnect
        && row.responseEndsDone === expect.responseEndsDone
        && row.responseTruncated === expect.responseTruncated,
        {row: {deliberateDisconnect: row.deliberateDisconnect,
               responseEndsDone: row.responseEndsDone,
               responseTruncated: row.responseTruncated}, expected: expect});
    add(tag + '-positive-bytes',
        Number.isInteger(row.responseBytes) && row.responseBytes > 0, row.responseBytes);
  }
  add('no-request-or-response-bodies',
      logRows.every((row) => FORBIDDEN.every((key) => !(key in row))),
      logRows.flatMap((row) => FORBIDDEN.filter((key) => key in row)));
  add('no-credentials',
      !logRows.some((row) => /sk-|Bearer|TOKEN|SECRET/i.test(JSON.stringify(row))), null);
  return checks;
}

function clone(value) {
  return JSON.parse(JSON.stringify(value));
}

// The same verifier must REFUSE each explicitly injected fault; these are fault gates,
// not a claim that the server produced them.
const negatives = [];
function negative(name, mutateRequests, mutateRows) {
  const clientRequests = clone(requests);
  const logRows = clone(rows);
  mutateRequests(clientRequests);
  mutateRows(logRows);
  let failed;
  try {
    failed = verify(clientRequests, logRows).filter((item) => !item.ok);
  } catch (error) {
    failed = [{name: 'verifier-exception', ok: false, detail: String(error)}];
  }
  negatives.push({name, rejected: failed.length > 0,
                  failedChecks: failed.slice(0, 4).map((item) => item.name)});
}
negative('http500', (requestRows) => { requestRows[0].status = 500; }, () => {});
negative('wrong-client-byte-length', () => {}, (logRows) => {
  logRows[2].responseBytes = (logRows[2].responseBytes || 0) + 1;
});
negative('wrong-client-sha256', () => {}, (logRows) => {
  logRows[2].responseSha256 = '0'.repeat(64);
});
negative('wrong-end-marker', () => {}, (logRows) => {
  logRows[3].responseEndsDone = true;    // a truncated stream declared complete
});
negative('wrong-request-order', () => {}, (logRows) => {
  const first = logRows[2];
  logRows[2] = logRows[3];
  logRows[3] = first;                    // serials no longer follow request order
});
negative('missing-row', () => {}, (logRows) => {
  logRows.pop();                         // no pair for the last request
});

// Task item 7: keep the OLD weak gate on the SAME real sample and show it would accept
// what the new client-byte gate rejects.  The injection changes only the client capture,
// never the server rows; the old R2 gate read rows only, so it still passes.
function oldWeakGate(logRows) {
  const weak = [];
  const add = (name, ok) => weak.push({name, ok: Boolean(ok)});
  const early = logRows.find((row) => row.mode === 'interrupt' && row.followup === false);
  const earlyFollow = logRows.find((row) => row.mode === 'interrupt'
    && row.followup === true);
  const toolsFirst = logRows.find((row) => row.mode === 'interrupt-tools'
    && row.followup === false);
  const toolsFollow = logRows.find((row) => row.mode === 'interrupt-tools'
    && row.followup === true);
  add('five-rows-logged', logRows.length === 5);
  add('early-truncated', early && early.deliberateDisconnect === true
      && early.responseEndsDone === false && early.responseTruncated === true);
  add('early-followup-not-truncated', earlyFollow
      && earlyFollow.deliberateDisconnect === false && earlyFollow.responseEndsDone === true);
  add('tool-request-complete', toolsFirst && toolsFirst.deliberateDisconnect === false
      && toolsFirst.responseEndsDone === true);
  add('tool-followup-truncated', toolsFollow && toolsFollow.deliberateDisconnect === true
      && toolsFollow.responseEndsDone === false && toolsFollow.responseTruncated === true);
  add('positive-responseBytes', logRows.every((row) => Number.isInteger(row.responseBytes)
      && row.responseBytes > 0));
  add('sha256-shape', logRows.every((row) => typeof row.responseSha256 === 'string'
      && /^[0-9a-f]{64}$/.test(row.responseSha256)));
  add('no-request-or-response-bodies',
      logRows.every((row) => FORBIDDEN.every((key) => !(key in row))));
  add('no-credentials', !logRows.some((row) => /sk-|Bearer|TOKEN|SECRET/i
      .test(JSON.stringify(row))));
  return {checks: weak, total: weak.length,
          passed: weak.filter((item) => item.ok).length,
          pass: weak.every((item) => item.ok)};
}

const injectedClient = clone(requests);
injectedClient[2] = Object.assign({}, injectedClient[2], {
  bytes: injectedClient[2].bytes + 1,
  sha256: '0'.repeat(64),
  ended: !injectedClient[2].ended,
});
const weakGate = oldWeakGate(rows);
const strongGateOnInjected = verify(injectedClient, rows);
const weakGateComparison = {
  sample: 'the same five real loopback request rows produced by this run',
  injectedFault: 'client capture only (request 3 byte length/sha/end marker differ from '
    + 'the server row); the server rows themselves are the real observed ones',
  oldWeakGate: {
    description: "R2's row-only checks (server flags, positive bytes and sha256 shape)",
    total: weakGate.total, passed: weakGate.passed, pass: weakGate.pass,
    failed: weakGate.checks.filter((item) => !item.ok).map((item) => item.name)},
  newClientGate: {
    description: 'R3 gate compares the client-received status/bytes/sha256/end marker',
    pass: strongGateOnInjected.every((item) => item.ok),
    failed: strongGateOnInjected.filter((item) => !item.ok).map((item) => item.name)},
};
const weakGateCheck = {
  name: 'weak-gate-passes-same-sample',
  ok: weakGateComparison.oldWeakGate.pass === true
      && weakGateComparison.newClientGate.pass === false,
  detail: {oldPass: weakGateComparison.oldWeakGate.pass,
           newPass: weakGateComparison.newClientGate.pass},
};

const checks = verify(requests, rows);
checks.push(weakGateCheck);
for (const item of negatives) {
  checks.push({name: 'negative-' + item.name, ok: item.rejected,
               detail: {failedChecks: item.failedChecks}});
}
const allPassed = checks.every((item) => item.ok);
const durable = {
  classification: 'FACT: real loopback invocation of the derived controlled faux '
    + 'server; response identity is taken from the bytes the client received, not from '
    + 'the server pre-send log; derived metadata only, no bodies',
  server: {host: '127.0.0.1', port, logDir, rows: rows.length},
  requests: requests.map((request, index) => ({
    index, serial: index + 1, mode: request.mode, followup: request.followup,
    client: {status: request.status, bytes: request.bytes, sha256: request.sha256,
             endedWithDone: request.ended}})),
  rows: rows.map((row) => Object.fromEntries(
    Object.entries(row).filter(([key]) => key !== 'url'))),
  negatives,
  weakGateComparison,
  checks,
  summary: {checks: checks.length,
            passed: checks.filter((item) => item.ok).length,
            failed: checks.filter((item) => !item.ok).map((item) => item.name)},
  allPassed,
};
fs.writeFileSync(logDir + '/metadata-check.json', JSON.stringify(durable, null, 1));
console.log(JSON.stringify({allPassed, summary: durable.summary, negatives}, null, 1));
process.exit(allPassed ? 0 : 1);
