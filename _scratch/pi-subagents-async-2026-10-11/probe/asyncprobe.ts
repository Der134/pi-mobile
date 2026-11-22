/**
 * 探针 v2（D26 后续 / 后台异步子代理可行性）：在**引擎进程内**验证
 *   ① 符号链接 `node` → libnode.so 能否被 app 域 exec（route A 的关键未知）
 *   ② `node <script.js>` 形态能否跑（真实用法，不是只测 -e）
 *   ③ pi-subagents 的宿主包解析（PiPackageRoot / peer 别名 missing 列表）
 * 结果写工作区文件，adb 读走 —— 不调用模型、零 token。
 */
import * as fs from 'node:fs';
import * as path from 'node:path';
import * as os from 'node:os';
import { spawnSync } from 'node:child_process';

const SUPPORT = '/data/user/0/com.pipocket.pipoc/files';
const AGENT_DIR = path.join(SUPPORT, 'pihome');
const PI_SUBAGENTS = path.join(AGENT_DIR, 'npm', 'node_modules', 'pi-subagents');
const BIN_DIR = path.join(SUPPORT, 'bin');

function sh(cmd: string, args: string[], opts: any = {}) {
  const r = spawnSync(cmd, args, { encoding: 'utf-8', timeout: 20000, ...opts });
  return {
    status: r.status,
    error: r.error ? `${(r.error as any).code ?? ''}` : null,
    errMsg: r.error ? String((r.error as any).message).slice(0, 120) : null,
    stdout: (r.stdout ?? '').trim().slice(0, 300),
    stderr: (r.stderr ?? '').trim().slice(0, 300),
  };
}

function access(p: string) {
  const out: any = { path: p, exists: false, isSymlink: false, linkTarget: null, x_ok: false, x_err: null };
  try {
    const st = fs.lstatSync(p);
    out.exists = true;
    out.isSymlink = st.isSymbolicLink();
    if (out.isSymlink) out.linkTarget = fs.readlinkSync(p);
  } catch (e: any) { out.lstat_err = String(e?.code); }
  try { fs.accessSync(p, fs.constants.X_OK); out.x_ok = true; } catch (e: any) { out.x_err = String(e?.code); }
  return out;
}

export default function (pi: any) {
  pi.registerCommand('asyncprobe', {
    description: '异步子代理可行性探针 v2：符号链接 exec / node+script / 宿主包解析（零模型调用）',
    handler: async (_args: string, ctx: any) => {
      const L: string[] = [];
      const J: any = { at: new Date().toISOString() };
      const say = (s: string) => L.push(s);

      say(`# 异步子代理可行性探针 v2`);
      J.execPath = process.execPath;
      J.version = process.version;
      J.uid = (process as any).getuid?.() ?? null;
      J.tmpdir = os.tmpdir();
      J.nodeEnvDir = process.env.NODE_PATH ?? null;
      say(`\n## 0 基础`);
      say(`- execPath = \`${process.execPath}\``);
      say(`- node ${process.version} · uid=${J.uid} · TMPDIR=${J.tmpdir}`);

      // ── 1. 符号链接 node → libnode.so ─────────────────────────────
      fs.mkdirSync(BIN_DIR, { recursive: true });
      const link = path.join(BIN_DIR, 'node');
      const linkJs = path.join(BIN_DIR, 'nodejs');
      try { fs.rmSync(link, { force: true }); } catch {}
      try { fs.rmSync(linkJs, { force: true }); } catch {}
      const sym: any = {};
      try {
        fs.symlinkSync(process.execPath, link);
        sym.created = true;
        sym.stat = access(link);
      } catch (e: any) { sym.createErr = `${e?.code}:${e?.message}`; }
      try { fs.symlinkSync(process.execPath, linkJs); } catch (e: any) { sym.createJsErr = `${e?.code}`; }
      J.symlink = sym;
      say(`\n## 1 符号链接 \`${link}\` → libnode.so`);
      say(`- created=${sym.created ?? false} err=${sym.createErr ?? '-'} x_ok=${sym.stat?.x_ok} x_err=${sym.stat?.x_err ?? '-'}`);

      // ── 2. exec 实验 ─────────────────────────────────────────────
      const t: any = {};
      t.directExecPath = sh(process.execPath, ['-e', 'console.log("A-OK")']);
      t.symlinkFullPath = sym.created ? sh(link, ['-e', 'console.log("B1-OK")']) : { skipped: true };
      t.symlinkViaPath = sym.created
        ? sh('node', ['-e', 'console.log("B2-OK")'], { env: { ...process.env, PATH: `${BIN_DIR}:${process.env.PATH ?? ''}` } })
        : { skipped: true };
      t.nodejsViaPath = sym.created
        ? sh('nodejs', ['-e', 'console.log("B3-OK")'], { env: { ...process.env, PATH: `${BIN_DIR}:${process.env.PATH ?? ''}` } })
        : { skipped: true };
      // 真实用法：node <script.js>
      const scriptPath = path.join(BIN_DIR, 'probe-script.js');
      fs.writeFileSync(scriptPath, 'console.log("SCRIPT-OK", process.execPath, process.argv.slice(1).join(","));\n', 'utf-8');
      t.symlinkRunScript = sym.created ? sh(link, [scriptPath]) : { skipped: true };
      // 私有目录拷贝（对照：预期被 SELinux 拒）
      const copyPath = path.join(BIN_DIR, 'nodecopy');
      try {
        fs.copyFileSync(process.execPath, copyPath);
        fs.chmodSync(copyPath, 0o755);
        t.privateCopy = { ...sh(copyPath, ['-e', 'console.log("C-OK")']), x: access(copyPath) };
      } catch (e: any) {
        t.privateCopy = { copyErr: `${e?.code}:${e?.message}` };
      } finally {
        try { fs.rmSync(copyPath, { force: true }); } catch {}
      }
      // 对照：system PATH 里没有 node（原始失败形态）
      t.bareNodeNoPath = sh('node', ['-e', 'console.log("D-OK")']);
      J.execTests = t;
      say(`\n## 2 exec 实验`);
      for (const [k, v] of Object.entries(t)) {
        const vv: any = v;
        say(`- **${k}** status=${vv.status ?? '-'} err=${vv.error ?? '-'}${vv.errMsg ? '(' + vv.errMsg + ')' : ''} stdout=${JSON.stringify(vv.stdout ?? '')} stderr=${JSON.stringify((vv.stderr ?? '').slice(0, 120))}` +
          (vv.x ? ` copy{x_ok=${vv.x.x_ok},x_err=${vv.x.x_err}}` : '') + (vv.skipped ? ' (skipped)' : ''));
      }

      // ── 3. pi-subagents 宿主解析 ─────────────────────────────────
      const host: any = {};
      try {
        const sp = await import(`file://${path.join(PI_SUBAGENTS, 'src/runs/shared/pi-spawn.js')}`);
        host.piPackageRoot = sp.resolvePiPackageRoot() ?? null;
        host.installedRoot = sp.resolveInstalledPiPackageRoot() ?? null;
      } catch (e: any) { host.spawnErr = String(e?.message).slice(0, 160); }
      try {
        const ra = await import(`file://${path.join(PI_SUBAGENTS, 'src/runs/background/runner-aliases.js')}`);
        host.peers = host.piPackageRoot ? ra.resolveHostPeerAliases(host.piPackageRoot) : { note: 'no root' };
      } catch (e: any) { host.aliasErr = String(e?.message).slice(0, 160); }
      try {
        const ax = await import(`file://${path.join(PI_SUBAGENTS, 'src/runs/background/async-execution.js')}`);
        host.isAsyncAvailable = ax.isAsyncAvailable();
      } catch (e: any) { host.asyncErr = String(e?.message).slice(0, 160); }
      try {
        const ne = await import(`file://${path.join(PI_SUBAGENTS, 'src/shared/node-executable.js')}`);
        host.resolveNodeExecutableNow = ne.resolveNodeExecutable();
        host.resolveNodeExecutableWithLink = ne.resolveNodeExecutable(link);
      } catch (e: any) { host.nodeExecErr = String(e?.message).slice(0, 160); }
      J.host = host;
      say(`\n## 3 pi-subagents 宿主解析`);
      say(`- piPackageRoot = ${JSON.stringify(host.piPackageRoot)}`);
      say(`- installedRoot = ${JSON.stringify(host.installedRoot)}`);
      say(`- isAsyncAvailable = ${JSON.stringify(host.isAsyncAvailable)}`);
      say(`- resolveNodeExecutable() = ${JSON.stringify(host.resolveNodeExecutableNow)}（现进程）`);
      say(`- resolveNodeExecutable(<link>) = ${JSON.stringify(host.resolveNodeExecutableWithLink)}（模拟：引擎经符号链接启动）`);
      if (host.peers) {
        const missing = host.peers.missing ?? [];
        say(`- peer 别名：resolved=${Object.keys(host.peers.aliases ?? {}).length} missing=${missing.length} ${missing.length ? '→ ' + missing.join(', ') : ''}`);
        J.peerAliases = { resolved: Object.keys(host.peers.aliases ?? {}).length, missing };
      }
      if (host.spawnErr) say(`- spawnErr = ${host.spawnErr}`);
      if (host.aliasErr) say(`- aliasErr = ${host.aliasErr}`);

      // ── 4. 其它 ─────────────────────────────────────────────────
      const misc: any = {};
      try { fs.readdirSync('/data/app'); misc.readdirApp = 'ok'; } catch (e: any) { misc.readdirApp = String(e?.code); }
      try { fs.writeFileSync('/data/local/tmp/pipocket-probe', 'x'); misc.tmpWrite = 'ok'; } catch (e: any) { misc.tmpWrite = String(e?.code); }
      misc.pihomeBin = (() => { try { return fs.readdirSync(BIN_DIR); } catch (e: any) { return String(e?.code); } })();
      J.misc = misc;
      say(`\n## 4 其它`);
      for (const [k, v] of Object.entries(misc)) say(`- \`${k}\` = ${JSON.stringify(v)}`);

      // ── 4b. 异步 run 目录布局（团队页数据面） ────────────────────
      const inv: any = {};
      const tmpRoot = path.join(os.tmpdir(), 'pi-subagents-home-' + String(process.env.HOME ?? '').replace(/[^a-zA-Z0-9]+/g, '-'));
      inv.tmpRootGuess = tmpRoot;
      const roots: string[] = [];
      try {
        for (const d of fs.readdirSync(os.tmpdir())) if (d.startsWith('pi-subagents-')) roots.push(path.join(os.tmpdir(), d));
      } catch (e: any) { inv.tmpdirErr = String(e?.code); }
      inv.roots = roots;
      const tree: any[] = [];
      const dumpFile = (p: string) => {
        try {
          const st = fs.statSync(p);
          const rec: any = { path: p.replace(os.tmpdir(), '<tmp>'), size: st.size };
          if (st.size < 200000 && /\.(json|md|txt|log)$/.test(p)) {
            rec.head = fs.readFileSync(p, 'utf-8').slice(0, 700);
          }
          return rec;
        } catch (e: any) { return { path: p, err: String(e?.code) }; }
      };
      for (const r of roots) {
        const walk = (dir: string, depth: number) => {
          if (depth > 3) return;
          let ents: any[] = [];
          try { ents = fs.readdirSync(dir, { withFileTypes: true }); } catch (e: any) { tree.push({ path: dir.replace(os.tmpdir(), '<tmp>'), err: String(e?.code) }); return; }
          for (const e of ents) {
            const p = path.join(dir, e.name);
            if (e.isDirectory()) { tree.push({ dir: p.replace(os.tmpdir(), '<tmp>') }); walk(p, depth + 1); }
            else tree.push(dumpFile(p));
          }
        };
        walk(r, 1);
      }
      inv.tree = tree;
      J.tmpInventory = inv;
      say(`\n## 4b 异步 run 目录布局`);
      say(`- os.tmpdir() = ${JSON.stringify(os.tmpdir())}`);
      say(`- pi-subagents-* 根目录 = ${JSON.stringify(roots.map((r) => r.replace(os.tmpdir(), '<tmp>')))}`);
      for (const t of tree.slice(0, 60)) {
        if (t.dir) say(`- 📁 ${t.dir}`);
        else if (t.head !== undefined) say(`- 📄 ${t.path} (${t.size}B) head=${JSON.stringify(t.head.slice(0, 240))}`);
        else say(`- 📄 ${t.path} (${t.size ?? '?'}B) ${t.err ?? ''}`);
      }

      // ── 5. 落盘 ─────────────────────────────────────────────────
      const mdPath = path.join(process.cwd(), '_async_probe.md');
      const jsonPath = path.join(process.cwd(), '_async_probe.json');
      try {
        fs.writeFileSync(mdPath, L.join('\n') + '\n', 'utf-8');
        fs.writeFileSync(jsonPath, JSON.stringify(J, null, 2), 'utf-8');
        say(`\n报告：\`${mdPath}\` / \`${jsonPath}\``);
      } catch (e: any) { say(`写入失败 ${e?.code}:${e?.message}`); }
      ctx.ui.notify('asyncprobe v2 完成', 'info');
    },
  });
}
