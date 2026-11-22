export default function (pi: any) {
  pi.registerCommand("w4-probe-host", {
    description: "W4-E3 host fixture: emits controlled extension_ui_request frames",
    handler: async (args: any, ctx: any) => {
      const ui = ctx.ui;
      const a = (args || "").trim();
      if (a === "clear-beta") { ui.setWidget("probe-beta", undefined, {}); ui.notify("probe: cleared only probe-beta"); return; }
      if (a === "editor-empty") { ui.setEditorText(""); ui.notify("probe: editor text empty sent"); return; }
      ui.setWidget("probe-alpha", ["alpha-line-1", "alpha-line-2"], { placement: "aboveEditor" });
      ui.setWidget("probe-beta", ["beta-line-1"], { placement: "aboveEditor" });
      ui.setStatus("probe-ansi", "\u001b[31mRED-STATUS\u001b[0m plain-status");
      ui.setEditorText("probe-editor-once");
      const p1 = ui.select("probe-dialog-1", ["dialog-one-A", "dialog-one-B"], {});
      const p2 = ui.confirm("probe-dialog-2", "probe dialog 2: confirm me", {});
      const results = await Promise.all([p1, p2]);
      ui.notify("probe dialogs settled: " + JSON.stringify(results));
      const t = await ui.select("probe-timeout-dialog", ["timeout-x", "timeout-y"], { timeout: 3000 });
      ui.notify("probe timeout settled: " + JSON.stringify(t === undefined ? "undefined" : t));
    },
  });
}
