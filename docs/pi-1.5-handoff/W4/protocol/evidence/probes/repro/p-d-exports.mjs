import path from 'node:path';
import { pathToFileURL } from 'node:url';
const BASE = process.env.W4_BASE;
const p15 = await import(pathToFileURL(path.join(BASE, 'engine/pi-apk/node_modules/@earendil-works/pi-ai/dist/index.js')).href);
const p13 = await import(pathToFileURL(path.join(BASE, 'engine130/pi-apk/node_modules/@earendil-works/pi-ai/dist/index.js')).href);
const c15 = await import(pathToFileURL(path.join(BASE, 'engine/pi-apk/node_modules/@earendil-works/pi-ai/dist/compat.js')).href);
const c13 = await import(pathToFileURL(path.join(BASE, 'engine130/pi-apk/node_modules/@earendil-works/pi-ai/dist/compat.js')).href);
const names = ['clampThinkingLevel','declarationsEqual','getCurrentSystemMessage','getCurrentTools','toToolDeclaration','complete','streamSimple','StringEnum','PI_AI_VERSION','validateToolArguments','formatUserAgent','resolveTranscriptTools'];
const out = { v15: {}, v13: {} };
for (const n of names) {
  out.v15[n] = { main: typeof p15[n], compat: typeof c15[n] };
  out.v13[n] = { main: typeof p13[n], compat: typeof c13[n] };
}
console.log(JSON.stringify(out, null, 1));
