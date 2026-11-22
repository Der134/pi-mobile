// DS3-R3 equivalence gate: the derived controlled faux server and the read-only
// FINAL16 source server are each exercised twice on real loopback sockets and compared
// on what the CLIENT actually received: HTTP status (both 200), byte length, sha256 and
// SSE end marker for all ten original-mode pairs.  Durable evidence holds only derived
// metadata - never response bodies.
//
// Usage: node faux-equivalence-check.mjs <NON-EXISTING owned directory>
import {createFixtureServer as createOriginal} from
  '../work/fixtures/faux-server-original.mjs';
import {createFixtureServer as createDerived} from '../work/fixtures/faux-server-r2.mjs';
import crypto from 'node:crypto';
import fs from 'node:fs';

const MODES = ['success', 'error', 'abort', 'large', 'interrupt'];
const tmp = process.argv[2];
if (!tmp) {
  console.error('usage: node faux-equivalence-check.mjs <new-owned-dir>');
  process.exit(2);
}
if (fs.existsSync(tmp)) {
  console.error('the output directory must not exist; refusing to reuse ' + tmp);
  process.exit(2);
}
fs.mkdirSync(tmp, {recursive: true});

function sha256(buffer) {
  return crypto.createHash('sha256').update(buffer).digest('hex');
}

async function transcript(create, logDir) {
  fs.mkdirSync(logDir, {recursive: true});
  const server = create(logDir);
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  const port = server.address().port;
  const out = {};
  for (const mode of MODES) {
    for (const followup of [false, true]) {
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
      out[mode + ':' + followup] = {
        status: response.status, bytes: buffer.byteLength, sha256: sha256(buffer),
        ended: buffer.toString('utf8').includes('data: [DONE]'),
        byteEqualMaterial: buffer,
      };
    }
  }
  server.close();
  await new Promise((resolve) => setTimeout(resolve, 120));
  return out;
}

function verify(original, derived) {
  const checks = [];
  const add = (name, ok, detail) => checks.push({name, ok: Boolean(ok), detail});
  const keys = Object.keys(original);
  const expectedKeys = [];
  for (const mode of MODES) {
    for (const followup of [false, true]) expectedKeys.push(mode + ':' + followup);
  }
  add('ten-mode-pairs', keys.length === 10
      && expectedKeys.every((key) => Object.prototype.hasOwnProperty.call(derived, key)),
      {original: keys.length, derived: Object.keys(derived).length});
  const pairs = [];
  for (const key of expectedKeys) {
    const left = original[key] || {};
    const right = derived[key] || {};
    const present = Boolean(original[key] && derived[key]);
    const bothOk = present && left.status === 200 && right.status === 200;
    const byteIdentical = present
      && Buffer.isBuffer(left.byteEqualMaterial) && Buffer.isBuffer(right.byteEqualMaterial)
      && left.byteEqualMaterial.equals(right.byteEqualMaterial);
    add(key + '-client-byte-pair',
        present && bothOk && byteIdentical && left.sha256 === right.sha256
        && left.bytes === right.bytes && left.ended === right.ended,
        {present, originalStatus: left.status, derivedStatus: right.status,
         byteIdentical, originalBytes: left.bytes, derivedBytes: right.bytes,
         originalEnded: left.ended, derivedEnded: right.ended});
    pairs.push({key, present, originalStatus: left.status, derivedStatus: right.status,
                byteIdentical, originalBytes: left.bytes, derivedBytes: right.bytes,
                originalSha256: left.sha256, derivedSha256: right.sha256,
                originalEnded: left.ended, derivedEnded: right.ended});
  }
  return {checks, pairs};
}

function strip(transcripts) {
  const out = {};
  for (const [key, value] of Object.entries(transcripts)) {
    out[key] = {status: value.status, bytes: value.bytes, sha256: value.sha256,
                ended: value.ended};
  }
  return out;
}

function cloneTranscripts(transcripts) {
  const out = {};
  for (const [key, value] of Object.entries(transcripts)) {
    out[key] = Object.assign({}, value, {byteEqualMaterial: Buffer.from(value.byteEqualMaterial)});
  }
  return out;
}

const originalOne = await transcript(createOriginal, tmp + '/original-one');
const derivedOne = await transcript(createDerived, tmp + '/derived-one');
const originalTwo = await transcript(createOriginal, tmp + '/original-two');
const derivedTwo = await transcript(createDerived, tmp + '/derived-two');

const first = verify(originalOne, derivedOne);
const second = verify(originalTwo, derivedTwo);
const roundStable = JSON.stringify(strip(originalOne)) === JSON.stringify(strip(originalTwo))
  && JSON.stringify(strip(derivedOne)) === JSON.stringify(strip(derivedTwo));
const checks = first.checks.concat([{name: 'two-rounds-identical', ok: roundStable,
  detail: {originalRoundStable:
    JSON.stringify(strip(originalOne)) === JSON.stringify(strip(originalTwo)),
    derivedRoundStable:
    JSON.stringify(strip(derivedOne)) === JSON.stringify(strip(derivedTwo))}}]);

// Fault gates: the same verifier must reject both-sides-500, a single-side wrong
// body/hash, and a missing pair.  These are explicit injections, not real failures.
const negatives = [];
function negative(name, mutateOriginal, mutateDerived) {
  const original = cloneTranscripts(originalOne);
  const derived = cloneTranscripts(derivedOne);
  mutateOriginal(original);
  mutateDerived(derived);
  const failed = verify(original, derived).checks.filter((item) => !item.ok);
  negatives.push({name, rejected: failed.length > 0,
                  failedChecks: failed.slice(0, 4).map((item) => item.name)});
}
negative('both-sides-500', (original) => {
  for (const key of Object.keys(original)) original[key].status = 500;
}, (derived) => {
  for (const key of Object.keys(derived)) derived[key].status = 500;
});
negative('single-side-wrong-body', () => {}, (derived) => {
  derived['success:false'].sha256 = '1'.repeat(64);
  derived['success:false'].bytes += 7;
  derived['success:false'].byteEqualMaterial = Buffer.from('different-bytes');
});
negative('single-side-wrong-end-marker', () => {}, (derived) => {
  derived['interrupt:false'].ended = !derived['interrupt:false'].ended;
});
negative('missing-pair', () => {}, (derived) => {
  delete derived['error:true'];
});

// Task item 7 same-sample comparison: the old R2 gate compared status and response text
// equality only, so "both sides returned 500 with identical bodies" PASSED it.  The R3
// client-byte gate requires both sides 200 and rejects the same sample.
function oldWeakGate(original, derived) {
  const keys = Object.keys(original);
  const checks = [];
  let pass = true;
  for (const key of keys) {
    const left = original[key] || {};
    const right = derived[key] || {};
    const sameStatus = left.status === right.status;
    const sameBody = Buffer.isBuffer(left.byteEqualMaterial)
      && Buffer.isBuffer(right.byteEqualMaterial)
      && left.byteEqualMaterial.equals(right.byteEqualMaterial);
    const ok = sameStatus && sameBody;
    if (!ok) pass = false;
    checks.push({key, ok});
  }
  return {pairs: keys.length, checks, pass: pass && keys.length === 10};
}

const weakLeft = cloneTranscripts(originalOne);
const weakRight = cloneTranscripts(derivedOne);
for (const key of Object.keys(weakLeft)) {
  weakLeft[key].status = 500;
  weakRight[key].status = 500;
}
const weakGate = oldWeakGate(weakLeft, weakRight);
const strongOnWeak = verify(weakLeft, weakRight).checks;
const weakGateComparison = {
  sample: 'the same ten real loopback pairs produced by this run',
  injectedFault: 'both servers return HTTP 500 with identical bodies; explicit fault '
    + 'injection, the real pairs of this run are unchanged',
  oldWeakGate: {
    description: 'R2 gate: per-pair status equality + response text equality',
    pairs: weakGate.pairs, pass: weakGate.pass,
    failed: weakGate.checks.filter((item) => !item.ok).map((item) => item.key)},
  newClientGate: {
    description: 'R3 gate: both 200 + client byte/hash/end equality + ten pairs',
    pass: strongOnWeak.every((item) => item.ok),
    failed: strongOnWeak.filter((item) => !item.ok).map((item) => item.name)},
};
const weakGateCheck = {
  name: 'weak-gate-passes-both-500',
  ok: weakGateComparison.oldWeakGate.pass === true
      && weakGateComparison.newClientGate.pass === false,
  detail: {oldPass: weakGateComparison.oldWeakGate.pass,
           newPass: weakGateComparison.newClientGate.pass},
};
for (const item of negatives) {
  checks.push({name: 'negative-' + item.name, ok: item.rejected,
               detail: {failedChecks: item.failedChecks}});
}
checks.push(weakGateCheck);

const allPassed = checks.every((item) => item.ok);
const durable = {
  classification: 'FACT: real loopback runs of the FINAL16 source server and the derived '
    + 'controlled copy (two rounds each); identity is taken from the bytes the client '
    + 'received, not from a server pre-send log; metadata only, no bodies',
  comparedModes: MODES,
  pairs: first.pairs,
  rounds: {originalOne: strip(originalOne), originalTwo: strip(originalTwo),
           derivedOne: strip(derivedOne), derivedTwo: strip(derivedTwo)},
  roundStable,
  negatives,
  weakGateComparison,
  checks,
  summary: {checks: checks.length,
            passed: checks.filter((item) => item.ok).length,
            failed: checks.filter((item) => !item.ok).map((item) => item.name)},
  allPassed,
};
fs.writeFileSync(tmp + '/equivalence.json', JSON.stringify(durable, null, 1));
console.log(JSON.stringify({allPassed, summary: durable.summary, negatives,
                            roundStable}, null, 1));
process.exit(allPassed ? 0 : 1);
