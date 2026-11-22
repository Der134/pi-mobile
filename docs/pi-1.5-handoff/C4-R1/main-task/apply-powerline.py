import hashlib, pathlib, sys

root = pathlib.Path(sys.argv[1])
source = root / 'runtime/npm/node_modules/pi-powerline-footer/index.ts'
before = source.read_text(encoding='utf-8')
assert hashlib.sha256(source.read_bytes()).hexdigest() == '17a0223ec5f70606002ed433a48e86048ce8bd604d9267339bce94cca76afefd', 'fixed 0.22.0 input drift'
after = before.replace('  ): Promise<SelectItem | null> {\n    return ctx.ui.custom(', '''  ): Promise<SelectItem | null> {
    if (ctx.mode === "rpc") {
      const options = items.map((item, index) => `${index + 1}. ${item.label}${item.description ? ` · ${item.description}` : ""}`);
      const selected = await ctx.ui.select(title, options);
      return items[options.indexOf(selected)] ?? null;
    }
    return ctx.ui.custom(''', 1)
after = after.replace('  function requestQueueRender(): void {\n    queueSummaryCache = null;', '''  function publishRpcQueue(ctx: any): void {
    if (ctx?.mode !== "rpc" || !enabled || !editorPerf.options.widgets) return;
    const items = queueStore.activeItems(getQueueContext(ctx));
    ctx.ui.setWidget("powerline-queue-preview", items.length
      ? items.map((item) => `${queueItemLabel(item)} · ${queueItemDescription(item)}`)
      : undefined, { placement: "belowEditor" });
  }

  function requestQueueRender(): void {
    queueSummaryCache = null;
    publishRpcQueue(currentCtx);''', 1)
after = after.replace('  async function openQueuePicker(ctx: any): Promise<void> {\n    const active', '''  async function openQueuePicker(ctx: any): Promise<void> {
    publishRpcQueue(ctx);
    const active''', 1)
after = after.replace('  function installPowerlineWidgets(ctx: any) {\n    if (!editorPerf.options.widgets) return;', '''  function installPowerlineWidgets(ctx: any) {
    if (!editorPerf.options.widgets) return;
    if (ctx.mode === "rpc") {
      rpcGitUpdatesUnsubscribe?.();
      rpcGitUpdatesUnsubscribe = subscribeGitUpdates(() => requestStatusRender());
      publishRpcState(ctx);
      publishRpcQueue(ctx);
      return;
    }''', 1)
after = after.replace('  let queueDeliveryTimer: ReturnType<typeof setTimeout> | null = null;', '  let queueDeliveryTimer: ReturnType<typeof setTimeout> | null = null;\n  let rpcGitUpdatesUnsubscribe: (() => void) | null = null;', 1)
after = after.replace('    tuiRef?.requestRender();\n  }, STATUS_RENDER_DEBOUNCE_MS);', '    publishRpcState(currentCtx);\n    tuiRef?.requestRender();\n  }, STATUS_RENDER_DEBOUNCE_MS);', 1)
after = after.replace('  function publishRpcQueue(ctx: any): void {', '''  function publishRpcState(ctx: any): void {
    if (ctx?.mode !== "rpc" || !enabled || !editorPerf.options.widgets) return;
    const state = buildSegmentContext(ctx, ctx.ui.theme, ["model", "context_pct", "cost", "path", "git", "queue"]);
    const model = state.model ? `${state.model.provider}/${state.model.id}` : "unavailable";
    const usage = state.contextTokens === null ? "unknown" : `${state.contextApproximate ? "~" : ""}${state.contextTokens}/${state.contextWindow}`;
    const git = state.git.branch === null ? "unavailable" : `${state.git.branch} staged=${state.git.staged} unstaged=${state.git.unstaged} untracked=${state.git.untracked}`;
    ctx.ui.setWidget("powerline-status", [
      `model ${model} · thinking ${state.thinkingLevel}`,
      `context ${usage} · cost $${state.usageStats.cost} · subagents $${state.usageStats.subagentCost}`,
      `cwd ${state.cwd}`,
      `git ${git}`,
    ], { placement: "aboveEditor" });
  }

  function publishRpcQueue(ctx: any): void {''', 1)
after = after.replace('    statusRenderScheduler.cancel();\n    restoreFooterStatusRepaintHook?.();', '    statusRenderScheduler.cancel();\n    rpcGitUpdatesUnsubscribe?.();\n    rpcGitUpdatesUnsubscribe = null;\n    restoreFooterStatusRepaintHook?.();', 1)
assert after != before and after.count('function publishRpcQueue(') == 1
root.joinpath('powerline-before.ts').write_bytes(source.read_bytes())
source.write_bytes(after.encode('utf-8'))
print(source)
