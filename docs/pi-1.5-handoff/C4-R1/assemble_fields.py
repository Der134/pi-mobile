from collections import Counter
from pathlib import Path
import json

OUT = Path(__file__).resolve().parent
static = json.loads((OUT/'schema-audit/FIELD-44.json').read_text(encoding='utf-8'))
editor = json.loads((OUT/'editor-audit/RESULT.json').read_text(encoding='utf-8'))
execution = json.loads((OUT/'editor-audit/EXECUTION.json').read_text(encoding='utf-8'))
latest = json.loads((OUT/'checks/LATEST-V2-BINDING.json').read_text(encoding='utf-8'))
assert latest['elevenConsumerBytesAllEqual'] and latest['twentyFiveEngineAssetBytesAllEqual']
assert len(static['rows']) == len(editor['rows']) == 44
editor_by_pointer = {row['pointer']: row for row in editor['rows']}
rows = []
for row in static['rows']:
    measured = editor_by_pointer[row['pointer']]
    assert row['index'] == measured['index']
    row['generatedReference']['notes'] = [note.replace('JSON editor hover fallback itself remains unobserved.', 'Source-only phase did not measure editor fallback; this round measured the installed language service below. GUI pixels remain untested.') for note in row['generatedReference']['notes']]
    row['appPage'] = {
        'classification': 'FACT',
        'consumer': 'C3-R4 fixed source: provider credential/Base URL form and settings default-model picker',
        'schemaVersionConsumed': None,
        'generatedReferenceVersionConsumed': None,
        'result': ('providers container is indirectly updated by existing Base URL form; not an independent container control'
                   if row['pointer'] == '/properties/providers' else
                   'no dedicated editor control for this models-schema path in the audited existing forms'),
        'hintSource': 'fixed ProviderSpec/EnvField/UI strings; no schema/ref guidance lookup',
        'sourceEvidence': 'consumer-audit/REPORT.md; SOURCE-EXCERPTS.json; SOURCE-VERIFY.json',
        'latestSourceArchiveSha256': latest['latestFrozenSourceSha256'],
        'latestSourceMapping': '11 consumer sources and 25 engine assets byte-identical; checks/LATEST-V2-BINDING.json; full latest-source behavior is not certified by old-source tests',
        'deviceScope': 'tablet official 1.4.4/253 pi1.3.0 asset12 existing provider catalog, empty form and Base URL hint observed; no save. Candidate debug installation refused, candidate form/writeback not established.',
    }
    row['rawJsonEntry'] = {
        'classification': 'FACT',
        'result': 'no models.json raw-edit entry identified in audited navigation/source; extension multiline input exists without models/schema binding',
        'boundary': 'Other versions or extensions require a concrete entry and source binding; no editor was added.',
        'sourceEvidence': 'consumer-audit/REPORT.md',
    }
    row['externalSchemaAwareEditor'] = {
        'classification': 'FACT',
        'consumer': editor['consumer'],
        'version': execution['installedVersion'],
        'schemaUri': execution['schemaUri'],
        'schemaSha256': execution['schemaSha256'],
        'observations': measured['observations'],
        'result': 'actual JSON language server key hover and target-key completion have empty semantic documentation; structural value completions recorded per instance',
        'boundary': 'Installed VS Code JSON language service via real protocol; GUI hover pixels and other editors were not tested.',
        'sourceEvidence': 'editor-audit/raw-protocol.jsonl; RESULT.json; EXECUTION.json',
    }
    row['expectedBasis'] = {
        'classification': 'FACT',
        'basis': 'fixed schema node/ref target, generated reference mapping and installed consumer output; no promise of a dedicated App control for every upstream path',
        'schemaLine': row['schemaLine'],
        'refChain': row['refChain'],
        'documentRepresentation': row['generatedReference']['kind'],
    }
    row['disposition'] = {
        'classification': 'INFERENCE',
        'status': 'upstream explanation limitation / existing App support boundary',
        'confirmedAppDefect': False,
        'covered': ['schema pointer/ref resolved', 'generated document representation checked', 'actual installed language-service behavior measured', 'existing App source entry checked'],
        'unknown': 'candidate mobile field entry/writeback and GUI editor hover pixels need actual page evidence after device handoff; no dedicated models editor was established',
        'falsifier': 'An existing bound product entry or approved support contract requires this exact field/control/hint and a real reproduction shows it missing.',
    }
    rows.append(row)
summary = dict(static['summary'])
summary['schemaSourceAuditOnly'] = {key: summary.pop(key) for key in ['productMutations', 'deviceActions', 'actualExternalEditorExecutions']}
summary.update({'languageServiceRows': 44, 'languageServiceInstancePaths': sum(len(r['externalSchemaAwareEditor']['observations']) for r in rows),
                'confirmedAppDefectsFromDescriptionCount': 0,
                'mobileCandidateFormVerified': False,
                'guiEditorVerified': False,
                'latestComparedSourceSha256': latest['latestFrozenSourceSha256'],
                'latestComparedApkSha256': latest['latestApkSha256'],
                'caution': 'Zero confirmed defects is an evidence boundary, not proof that the entire product has no defects.'})
(OUT/'FIELD-44.json').write_text(json.dumps({'summary': summary, 'rows': rows}, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
lines = [
    '# C4 coding-agent-098/115：44路径实际消费者处置', '',
    '**FACT**：44条逐一沿用原编号和路径，包含1元字段、21容器、4引用、18标量/联合类型。原始节点、引用链、生成文档行和真实语言服务返回均保存在FIELD-44.json；分类不是App缺陷计数。', '',
    '**FACT**：App现有供应商/默认模型表单不消费models.schema或生成文档。providers容器仅被Base URL写回间接触达；普通扩展多行对话框没有models/schema绑定。源码依据见consumer-audit/REPORT.md及逐行摘录。', '',
    '**FACT**：已安装VS Code 1.144.1真实JSON语言服务在固定schema下展开71个实例路径；71个键悬停返回空说明，71个目标补全的说明也为空。带description的9个父/子对照正常显示说明；类型/枚举结构补全另计，不能当语义说明。语言服务原始返回见editor-audit/。未执行GUI悬停截图。', '',
    '**FACT**：12条有生成文档独立行、30条仅有父行、2条由介绍或章节说明；81个provider/model/modelOverride/compat顶层声明字段均有文档行。生成物不能代替页面消费。', '',
    '**FACT**：经C3→C2→C4明确交接，平板正式1.4.4/253、pi1.3.0/asset12的现有目录、空表单和Base URL固定提示已截图；未保存任何配置。独立debug安装返回INSTALL_FAILED_USER_RESTRICTED，未重试；正式包哈希、输入法和无debug包基线已复读并释放设备。见tablet/REPORT.md。', '',
    '**UNKNOWN**：候选1.5.0页面写回/复读、手机与GUI编辑器截图仍未验证；正式旧包只读截图不能替代这些条件。', '',
    '| 原序号 | schema路径 | 节点/文档 | 实际语言服务 | App处置 |', '|---|---|---|---|---|',
]
for row in rows:
    obs = row['externalSchemaAwareEditor']['observations']
    app = 'Base URL间接触达容器' if row['pointer'] == '/properties/providers' else '未暴露该专属字段控件'
    lines.append(f"| {row['index']} | `{row['pointer']}` | **FACT** {row['primaryCategory']}；schema:{row['schemaLine']}；{row['generatedReference']['kind']} | **FACT** {len(obs)}处键悬停/目标补全说明为空；结构候选见JSON | **FACT** {app}；**INFERENCE** 上游说明限制/支持边界，未确认为App错误 |")
lines += ['', '**INFERENCE**：当前证据支持把缺直接description视为逐节点的上游说明限制与现有产品支持边界；若找到已承诺的实际入口并复现缺失，应重新归为具体App缺陷。没有依照表格新建编辑器或GUI字段。', '']
(OUT/'FIELD-44.md').write_text('\n'.join(lines), encoding='utf-8')
print(json.dumps({'rows': len(rows), 'instancePaths': summary['languageServiceInstancePaths'], 'categories': dict(Counter(r['primaryCategory'] for r in rows))}))
