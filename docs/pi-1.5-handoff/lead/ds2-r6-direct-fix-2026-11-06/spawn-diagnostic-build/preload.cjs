'use strict';
const fs = require('node:fs');
const path = require('node:path');
const target = 'com.pipocket.pipoc.codexlensv6.debug';

// Other apps, standalone children and host processes retain unmodified builtins.
if (process.platform === 'android' && process.execPath.includes(`/${target}-`)) {
  let parent = '';
  try { parent = fs.readFileSync(`/proc/${process.ppid}/cmdline`, 'utf8').split('\0', 1)[0]; } catch {}
  if (parent === target) {
    const home = process.env.HOME;
    const directory = process.env.PI_POCKET_TRACE_ROOT;
    if (!home || !directory || !path.isAbsolute(home) || !path.isAbsolute(directory) ||
        path.dirname(directory) !== home || !/^probe-spawn-[a-f0-9]{32}$/.test(path.basename(directory))) {
      throw new Error('spawn diagnostic requires an owned unique private directory');
    }
    const actualHome = fs.realpathSync(home);
    const actualDir = fs.realpathSync(directory);
    if (actualDir !== path.join(actualHome, path.basename(directory)) ||
        fs.lstatSync(directory).isSymbolicLink() || fs.statSync(directory).uid !== process.getuid()) {
      throw new Error('spawn diagnostic directory identity mismatch');
    }
    require('./trace-core.cjs').install(directory);
  }
}
