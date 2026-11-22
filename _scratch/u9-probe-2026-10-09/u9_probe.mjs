// U9 探针：quickjs-wasi / @earendil-works/pi-codemode 在目标 Node 上的加载与执行。
// 只读探针（不写任何文件），输出一行 `U9_PROBE {json}`。
// 走的是与 pi 内置 codemode 扩展相同的代码路径：CodemodeSandbox → worker_threads → QuickJS(WASM)。
const report = {
  node: process.version,
  arch: process.arch,
  platform: process.platform,
  steps: {},
};
const t0 = Date.now();

async function main() {
  const mod = await import('@earendil-works/pi-codemode');
  report.steps.importModule = { ok: true, ms: Date.now() - t0 };

  // A) quickjs.wasm 编译（loadQuickJSWasm 是 pi-codemode 的真实入口）
  const tA = Date.now();
  const wasm = await mod.loadQuickJSWasm();
  report.steps.wasmCompile = {
    ok: true,
    ms: Date.now() - tA,
    ctor: wasm && wasm.constructor ? wasm.constructor.name : null,
  };

  // B) 无工具沙箱：纯计算（验证 WASI shim + QuickJS VM 起得来）
  const sandbox = new mod.CodemodeSandbox({ wasm });
  const tB = Date.now();
  const rB = await sandbox.execute(
    'return { sum: 1 + 1, toolsType: typeof tools, hasFetch: typeof fetch };',
    { timeoutMs: 60000 },
  );
  report.steps.sandboxPlain = {
    ok: rB.ok === true,
    ms: Date.now() - tB,
    result: rB.ok ? rB.value : rB.error,
  };

  // C) 工具桥：注入 echo 工具，脚本内 tools.echo(...) 调用
  const hostCalls = [];
  const sandbox2 = new mod.CodemodeSandbox({
    wasm,
    tools: [
      {
        name: 'echo',
        description: 'echo back',
        execute: async (args) => {
          hostCalls.push(args);
          return { got: args, from: 'device-node' };
        },
      },
    ],
  });
  const tC = Date.now();
  const rC = await sandbox2.execute(
    'const e = await tools.echo({ x: 41 }); return { got: e.got.x, from: e.from, sum: e.got.x + 1 };',
    { timeoutMs: 60000 },
  );
  report.steps.sandboxToolBridge = {
    ok: rC.ok === true,
    ms: Date.now() - tC,
    result: rC.ok ? rC.value : rC.error,
    hostCalls: hostCalls.length,
  };

  await sandbox.close();
  await sandbox2.close();
  report.totalMs = Date.now() - t0;
}

main()
  .then(() => {
    console.log('U9_PROBE ' + JSON.stringify(report));
  })
  .catch((e) => {
    report.fatal = String((e && e.stack) || e);
    console.log('U9_PROBE ' + JSON.stringify(report));
    process.exitCode = 1;
  });
