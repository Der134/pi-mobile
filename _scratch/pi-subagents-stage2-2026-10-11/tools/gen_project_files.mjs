/**
 * 生成阶段 2 的「项目作用域」文件（可推到设备工作区，无需改 APK）：
 *   .pi/agents/<name>.md  = builtin 原文 + frontmatter 注入 async: false（前台委派成为默认）
 *   AGENTS.md             = 移动端委派口径（只读优先 / 每轮 ≤1 个子代理 / 禁 workflow / 有界任务）
 *   .pi/settings.json     = subagents 成本上限（thinking 关 / 模型只允许 inherit）
 * 用法：node gen_project_files.mjs <builtin agents 目录> <输出目录>
 */
import * as fs from 'node:fs';
import * as path from 'node:path';

const [, , BUILTIN_DIR, OUT] = process.argv;
const AGENTS = ['scout', 'reviewer', 'oracle', 'worker', 'researcher', 'evidence-auditor'];

fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(path.join(OUT, '.pi', 'agents'), { recursive: true });

const made = [];
for (const name of AGENTS) {
  const src = path.join(BUILTIN_DIR, `${name}.md`);
  if (!fs.existsSync(src)) { console.log('[skip] 无 builtin:', name); continue; }
  const raw = fs.readFileSync(src, 'utf-8');
  if (!raw.startsWith('---\n')) { console.log('[skip] 无 frontmatter:', name); continue; }
  const end = raw.indexOf('\n---', 4);
  if (end < 0) { console.log('[skip] frontmatter 未闭合:', name); continue; }
  const fm = raw.slice(4, end);
  const body = raw.slice(end);
  const injected = fm.includes('async:') ? fm : `${fm}\nasync: false`;
  fs.writeFileSync(path.join(OUT, '.pi', 'agents', `${name}.md`), `---\n${injected}${body}`, 'utf-8');
  made.push(name);
}
console.log('[gen] 项目 agent 文件:', made.join(', '));

const agentsMd = `# 移动端（PiPocket / Android）委派口径

> 本文件由项目维护者放在工作区根，pi 会把它作为项目指令加载（\`dist/core/resource-loader.js:116\` 读 AGENTS.md）。
> 目的：让「团队协作」在 Android 沙盒里**默认可用**，而不是每次靠用户交代。

## 硬约束（沙盒事实，2026-10-11 实测）

- **只能前台委派**：本机没有可执行的 \`node\`（\`spawn node EACCES\`），**后台/异步子代理必然失败**。
  ⇒ 调用 \`subagent\` 时**必须**显式带 \`async: false\`（除非所用 agent 的 frontmatter 已默认 \`async: false\`——
  本工作区 \`.pi/agents/*.md\` 已对 scout/reviewer/oracle/worker/researcher/evidence-auditor 设好）。
- **不能做隔离工作树**：沙盒无 git ⇒ 不要用 \`worktree\`/lane/merge 类参数；子代理与父会话**共享 cwd**。
- **没有 MCP 直连工具的前台支持**：需要 MCP 直连工具的 agent 必须后台运行（本机不可用）⇒ 不要在移动端选这类 agent。

## 委派纪律（成本与安全）

1. **每轮最多 1 个子代理**（用户明确要求并行/多角色时除外）；不要用 workflow 脚本（Android 上没有后台 runner）。
2. **优先只读侦察**：\`scout\`（代码/目录侦察）、\`reviewer\`（复核）、\`oracle\`（第二意见）；
   \`worker\`（改文件）仅在用户明确要求「实现/修改」时使用，且保持单写者（同一轮不要并行写）。
3. **任务有界**：给子代理的任务限定范围（例如「最多读 3 个文件」「回答 ≤120 字」），避免大范围扫描与长报告。
4. **把结果带回对话**：子代理返回后，用一两句话总结其结论与文件路径；不要把整段报告原样贴回。
5. **成本可见**：每次委派后在回复里给出花费/上下文变化（App 统计条可见 \`$x.xx · n tok\`）。

## 触发方式（给用户的默认期望）

- 用户说「用 scout 看看 …」= 只读侦察；说「让 reviewer 复核 …」= 只读复核；说「用 worker 改 …」= 允许改文件。
- **委派前的激活步骤（必须，2026-10-11 两次实测教训）**：新会话里 pi-subagents 可能只暴露**装载器工具 \`subagents_enable\`**
  （缓存友好设计），此时工具列表里**没有** \`subagent\`。
  ⇒ 用户一旦按名字点名子代理，**先激活**：若工具列表里有一个**独立的** \`subagents_enable\` 工具，就**直接调用它本身**
  （零成本、只是激活、不启动子代理）。
  ⚠️ **不要**把装载器写成 \`subagent\` 的 \`agent\` 参数——真机实测得到的是
  \`未知的 agent：__subagents_enable\` 失败（2026-10-11 团队页 run 行里留下了这条「失败 1」）。
  **然后**再调用 \`subagent({ agent: "<名字>", task: "<任务>", async: false })\`。
  ⚠️ 另一反例（真实发生）：跳过激活、自己用 bash/read 把侦察做完 ⇒ 单轮烧掉 377k tokens 且没有任何委派。
  ⚠️ 若工具列表里**既没有** \`subagents_enable\` **也没有** \`subagent\`：说明扩展未加载（引擎页看「扩展命令 ×N」），
  此时不要假装委派，直接告诉用户去引擎页检查扩展。
- 用户没有点名 agent 时，按上面第 2 条选择；**不要**默认起多个子代理。
- **成本护栏**：任何一轮里，你自己直接调用的侦察类工具（bash/read/grep/find）**不超过 2 次**；
  需要更多信息就交给子代理。单轮 token 超过约 40k 时应停下来向用户说明并请示。
`;
fs.writeFileSync(path.join(OUT, 'AGENTS.md'), agentsMd, 'utf-8');

const settings = {
  subagents: {
    // 成本上限：子代理默认不额外开思考；模型只允许继承父会话（禁止被升级到更贵的模型）
    agentOverrides: {
      scout: { thinking: false },
      researcher: { thinking: false },
      reviewer: { thinking: false },
    },
    modelScope: {
      agents: {
        scout: { allow: ['inherit'] },
        reviewer: { allow: ['inherit'] },
        oracle: { allow: ['inherit'] },
        worker: { allow: ['inherit'] },
        researcher: { allow: ['inherit'] },
      },
    },
  },
};
fs.writeFileSync(path.join(OUT, '.pi', 'settings.json'), JSON.stringify(settings, null, 2) + '\n', 'utf-8');
console.log('[gen] AGENTS.md + .pi/settings.json 已生成 →', OUT);
