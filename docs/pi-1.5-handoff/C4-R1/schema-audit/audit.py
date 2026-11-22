from pathlib import Path
from collections import Counter
import hashlib, json, re, tarfile

OUT = Path(__file__).resolve().parent
BASE = OUT.parents[1]
COMMIT = 'f9a26365568127461c47a07a37dcb42c140a3ac5'
ARCHIVE = BASE / 'C1-R4/archives/pi-official.tgz'
PREFIX = f'pi-{COMMIT}/'
inputs = []

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read(path):
    raw = path.read_bytes()
    inputs.append({'path': str(path.relative_to(BASE)).replace('\\', '/'), 'bytes': len(raw), 'sha256': sha(raw)})
    return raw

def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

guidance = json.loads(read(BASE / 'C1-R4/evidence/source-audit/model-field-guidance.json'))
open_items = json.loads(read(BASE / 'C1-R4/followup-20261105-a1dca478/OPEN-ITEMS.json'))
read(BASE / 'lead/C1-R4-review/REVIEW.md')
read(BASE / 'C1-R5/consumers/FIELD-44.json')
read(BASE / 'C1-R5/consumers/sources/official/models.schema.json')
read(ARCHIVE)
official = {}
files = ['packages/coding-agent/schemas/models.schema.json',
         'packages/coding-agent/docs/models-configuration.md',
         'packages/coding-agent/docs/models.md',
         'packages/coding-agent/scripts/generate-schemas.ts',
         'packages/coding-agent/scripts/generate-references.ts',
         'packages/coding-agent/src/core/model-config.ts',
         'packages/ai/src/providers/model-schema.ts',
         'packages/ai/src/providers/compat-schema.ts',
         'packages/coding-agent/CHANGELOG.md']
with tarfile.open(ARCHIVE) as archive:
    for name in files:
        raw = archive.extractfile(PREFIX + name).read()
        dest = OUT / 'sources/official' / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        official[name] = raw
        inputs.append({'archive': str(ARCHIVE.relative_to(BASE)).replace('\\', '/'), 'member': PREFIX + name,
                       'path': str(dest.relative_to(OUT)).replace('\\', '/'), 'bytes': len(raw), 'sha256': sha(raw)})

schema_raw = official[files[0]]
assert schema_raw == (BASE / 'C1-R5/consumers/sources/official/models.schema.json').read_bytes()
schema = json.loads(schema_raw)
text = schema_raw.decode()
decoder = json.JSONDecoder()
locations = {}

def esc(key):
    return key.replace('~', '~0').replace('/', '~1')

def whitespace(i):
    while i < len(text) and text[i].isspace():
        i += 1
    return i

def locate(i, pointer=''):
    i = whitespace(i)
    locations[pointer] = text.count('\n', 0, i) + 1
    if text[i] == '{':
        i = whitespace(i + 1)
        while text[i] != '}':
            key, end = decoder.raw_decode(text, i)
            i = whitespace(end)
            assert text[i] == ':'
            i = whitespace(locate(i + 1, pointer + '/' + esc(key)))
            if text[i] == ',':
                i = whitespace(i + 1)
        return i + 1
    if text[i] == '[':
        i, n = whitespace(i + 1), 0
        while text[i] != ']':
            i = whitespace(locate(i, pointer + '/' + str(n)))
            n += 1
            if text[i] == ',':
                i = whitespace(i + 1)
        return i + 1
    return decoder.raw_decode(text, i)[1]

locate(0)

def at(pointer):
    result = schema
    if not pointer:
        return result
    for key in pointer.lstrip('/').split('/'):
        key = key.replace('~1', '/').replace('~0', '~')
        result = result[int(key)] if isinstance(result, list) else result[key]
    return result

def walk(node, ptr=''):
    if isinstance(node, dict):
        yield ptr, node
        for key, value in node.items():
            yield from walk(value, ptr + '/' + esc(key))
    elif isinstance(node, list):
        for key, value in enumerate(node):
            yield from walk(value, ptr + '/' + str(key))

all_nodes = list(walk(schema))
references = {}
for ptr, node in all_nodes:
    if '$ref' in node:
        references.setdefault(node['$ref'][1:], []).append({'pointer': ptr, 'line': locations[ptr], 'description': node.get('description')})

instances = {}
def instance_locations(node, ptr='', route='', ref_stack=()):
    if not isinstance(node, dict):
        return
    instances.setdefault(ptr, set()).add(route or '<root>')
    if '$ref' in node:
        ref = node['$ref'][1:]
        assert ref not in ref_stack
        instance_locations(at(ref), ref, route, ref_stack + (ref,))
    for key, value in node.get('properties', {}).items():
        instance_locations(value, ptr + '/properties/' + esc(key), route + ('.' if route else '') + key, ref_stack)
    for key, value in node.get('patternProperties', {}).items():
        marker = '<provider>' if route == 'providers' else '<modelId>' if route.endswith('modelOverrides') else '<key>'
        instance_locations(value, ptr + '/patternProperties/' + esc(key), route + '.' + marker, ref_stack)
    if 'items' in node:
        instance_locations(node['items'], ptr + '/items', route + '[]', ref_stack)
    for keyword in ['anyOf', 'oneOf', 'allOf']:
        for index, value in enumerate(node.get(keyword, [])):
            instance_locations(value, ptr + '/' + keyword + '/' + str(index), route, ref_stack)

instance_locations(schema)

doc_lines = official[files[1]].decode().splitlines()
docs = []
section = ''
for line, value in enumerate(doc_lines, 1):
    if value.startswith('##'):
        section = value.strip('# ').strip('`')
    match = re.match(r'\| `([^`]+)` \|', value)
    if match:
        docs.append({'section': section, 'field': match.group(1), 'line': line, 'raw': value})

def doc_for(ptr):
    if ptr == '/properties/$schema':
        return 'metadata-intro', [{'section': 'intro', 'line': 7, 'raw': doc_lines[6]}], []
    if ptr == '/properties/providers':
        return 'section-intro', [{'section': 'Providers', 'line': 11, 'raw': doc_lines[10]}], []
    exact, parent = [], []
    if '/properties/models/items/properties/' in ptr:
        suffix = ptr.split('/properties/models/items/properties/', 1)[1]
        field, section = suffix.replace('/properties/', '.'), 'Models'
    elif '/properties/modelOverrides/patternProperties/^.*$/properties/' in ptr:
        suffix = ptr.split('/properties/modelOverrides/patternProperties/^.*$/properties/', 1)[1]
        field, section = suffix.replace('/properties/', '.'), 'Model overrides'
    elif ptr.startswith('/$defs/ModelInputLimits/properties/'):
        field, section = ptr.split('/$defs/ModelInputLimits/properties/')[1].replace('/properties/', '.'), 'Input limits'
    elif ptr.startswith('/$defs/ModelPromptCache/properties/'):
        field, section = 'promptCache.' + ptr.rsplit('/', 1)[1], None
    elif ptr.startswith('/$defs/ThinkingLevelMap/properties/'):
        field, section = 'thinkingLevelMap.' + ptr.rsplit('/', 1)[1], None
    elif ptr.startswith('/$defs/ProviderCompat/properties/'):
        suffix = ptr.split('/$defs/ProviderCompat/properties/')[1]
        field, section = suffix.replace('/patternProperties/^.*$/anyOf/4/properties/', '.*.').replace('/items/properties/', '[].'), None
    else:
        field, section = ptr.rsplit('/properties/', 1)[1], 'Providers'
    exact = [item for item in docs if item['field'] == field and (section is None or item['section'] == section)]
    top = field.split('.')[0].split('[')[0]
    parent = [item for item in docs if item['field'] == top and (section is None or item['section'] == section)]
    return ('exact-row' if exact else 'parent-row-only'), exact, parent

rows = []
for index, missing in enumerate(guidance['missing'], 1):
    ptr = missing['pointer']
    node = at(ptr)
    assert node.get('description') is None
    chain, target, seen = [], node, set()
    while '$ref' in target:
        ref = target['$ref']
        assert ref.startswith('#/') and ref not in seen
        seen.add(ref)
        target = at(ref[1:])
        chain.append({'ref': ref, 'line': locations[ref[1:]], 'description': target.get('description'), 'node': target})
    ancestors = []
    parts = ptr.split('/')
    for end in range(len(parts)-1, 0, -1):
        p = '/'.join(parts[:end])
        value = at(p)
        if isinstance(value, dict) and value.get('description'):
            ancestors.append({'pointer': p, 'line': locations[p], 'description': value['description']})
    inbound = references.get('/' + '/'.join(ptr.split('/')[1:3]), []) if ptr.startswith('/$defs/') else []
    category = 'schema_meta' if ptr == '/properties/$schema' else 'ref_location' if chain else 'object_array_container' if node.get('type') in ['object', 'array'] else 'scalar_or_union_field'
    doc_kind, exact, parent = doc_for(ptr)
    hints = {key: value for key, value in target.items() if key in ['type','enum','const','anyOf','default','minimum','maximum','exclusiveMinimum','required','items','additionalProperties']}
    notes = []
    if 'samplingParamsByThinkingLevel/properties/' in ptr:
        notes.append('FACT: free-form per-level object; generated reference lists only parent samplingParamsByThinkingLevel. Child object fields have no description/default, so documentedObject does not expand them (generate-references.ts:112-122,141-143). models.md:116 names all seven level keys.')
    if '/$defs/ThinkingLevelMap/' in ptr:
        notes.append('FACT: string|null is a structural hint; usage-site thinkingLevelMap description explains provider values/null/unsupported levels. The generator strips definition-level annotations while retaining usage annotations (generate-schemas.ts:68-105); JSON editor hover fallback itself remains unobserved.')
    if '/$defs/ModelPromptCache/' in ptr:
        notes.append('FACT: parent promptCache description supplies seconds and warming eligibility; short/long lack child rows because documentedObject requires at least one child description/default. models.md:106-112 names tiers with examples.')
    if 'chatTemplate' in ptr:
        notes.append('FACT: referenceRows traverses properties and documented arrays/unions, not patternProperties; generated reference lists chatTemplateKwargs/Args parent. Parent describes $var choices; omitWhenOff is boolean but its semantics are not supplied by that description.')
    if 'allowedFallbackModels/items/' in ptr:
        notes.append('FACT: parent allowedFallbackModels row describes fallback/pricing; provider/model/cost child rows are absent because direct children lack description/default. cost $ref follows ModelCost with described price-rate children.')
    if '/images/' in ptr or ptr.endswith('/properties/images'):
        notes.append('FACT: generated reference has this exact row; individual width/height/jpegQuality descriptions are empty, but numeric constraints remain in schema. models.md:83-102 gives resizing example/defaults. Numeric type alone does not specify units/semantics.')
    rows.append({'index': index, 'classification': 'FACT', 'pointer': ptr, 'schemaLine': locations[ptr], 'primaryCategory': category,
                 'instancePathsFollowingRefs': sorted(instances[ptr]), 'isModelRuntimeConfigValue': ptr != '/properties/$schema',
                 'structuralHintsAreNotFullSemanticDescriptions': True, 'directDescription': None, 'node': node,
                 'refChain': chain, 'resolvedHints': hints, 'ancestorDescriptions': ancestors, 'definitionUses': inbound,
                 'generatedReference': {'kind': doc_kind, 'exactRows': exact, 'parentRows': parent, 'classification': 'FACT', 'notes': notes},
                 'appPage': {'classification': 'UNKNOWN', 'result': 'Bind to current consumer-audit and actual page evidence; this source-only audit does not claim 44 App errors or successful mobile edits.'},
                 'rawJsonEntry': {'classification': 'UNKNOWN', 'missingEvidence': 'Existing product raw-JSON entry and its settings/models support must be established by consumer audit; no editor created.'},
                 'externalSchemaAwareEditor': {'classification': 'UNKNOWN', 'missingEvidence': 'Actual editor name/version, schema association to these fixed bytes, hover/completion output and ref/ancestor fallback behavior.'},
                 'disposition': {'classification': 'INFERENCE', 'kind': 'existing structure/document guidance or upstream explanation limitation; no confirmed App defect from missing key alone', 'falsifier': 'A bound existing product consumer reproduces a missing approved control/hint/validation requirement.'}})

assert len(rows) == 44
provider_ptr = '/properties/providers/patternProperties/^.*$'
families = {'provider': (provider_ptr, 'Providers'),
            'model': (provider_ptr + '/properties/models/items', 'Models'),
            'modelOverride': (provider_ptr + '/properties/modelOverrides/patternProperties/^.*$', 'Model overrides'),
            'compat': ('/$defs/ProviderCompat', None)}
full_fields = []
for family, (ptr, section) in families.items():
    for field, node in at(ptr)['properties'].items():
        actual_rows = [item for item in docs if item['field'] == field and (section is None or item['section'] == section)]
        full_fields.append({'family': family, 'field': field, 'pointer': ptr + '/properties/' + esc(field),
                            'schemaLine': locations[ptr + '/properties/' + esc(field)],
                            'classification': 'FACT', 'description': node.get('description'), '$ref': node.get('$ref'),
                            'documentRows': actual_rows, 'hasGeneratedDocumentRow': bool(actual_rows)})
save('FULL-FIELD-COVERAGE.json', {'classification': 'FACT', 'scope': 'Top-level provider/model/modelOverride/ProviderCompat declared properties; nested 44 cases are recorded separately, not silently treated as fields with mandatory GUI controls.',
                               'summary': dict(Counter(item['family'] for item in full_fields)),
                               'withoutGeneratedRow': [item for item in full_fields if not item['hasGeneratedDocumentRow']],
                               'rows': full_fields})
summary = {'classification': 'FACT', 'rows': len(rows), 'allDeclaredFieldsInOriginalTraversal': len(guidance['fields']),
           'primaryCategoryCounts': dict(Counter(r['primaryCategory'] for r in rows)),
           'documentRepresentationCounts': dict(Counter(r['generatedReference']['kind'] for r in rows)),
           'resolvedRefLocations': sum(bool(r['refChain']) for r in rows), 'sourceCommit': COMMIT,
           'schemaSha256': sha(schema_raw), 'generatedReferenceSha256': sha(official[files[1]]),
           'productMutations': 0, 'deviceActions': 0, 'actualExternalEditorExecutions': 0,
           'caution': 'Source/doc mappings are FACT; runtime editor hint behavior and device form results require separate actual-consumer evidence.'}
save('FIELD-44.json', {'summary': summary, 'rows': rows})
save('INPUTS-SHA256.json', inputs)
save('TWO-ROWS.json', [{k: item[k] for k in ['id','status','requiredAssertionsVerbatim','remainingAssertions','owner']} for item in open_items if item['id'] in ['coding-agent-098','coding-agent-115']])
md = ['# 固定 models schema / 生成文档：44路径回源', '',
      '**FACT**：本轮逐字节读取固定官方源码归档并复核44条原路径；schema与C1-R5归档副本一致。完整输入SHA见 INPUTS-SHA256.json；本脚本只产生本审计目录文件，不运行App/编辑器/设备、不修改固定资产。', '',
      '**FACT**：固定提交 `' + COMMIT + '`；schema SHA256 `' + summary['schemaSha256'] + '`；models-configuration.md SHA256 `' + summary['generatedReferenceSha256'] + '`。', '',
      '**FACT**：主分类为1 schema元字段、21对象/数组容器、4ref位置、18标量/联合字段。四个ref位置全部解析至本地定义；它们的定义自身无description，定义的部分子字段有description。类型/enum/const/约束是结构提示，不能冒充完整语义。来源 FIELD-44.json，sources/official/packages/coding-agent/scripts/generate-schemas.ts:68-105。', '',
      '**FACT**：生成参考文档直接消费 TypeScript 的 ModelsJsonSchemas、ModelInputLimitsSchema、CompatSchemasByApi，并不解析序列化 models.schema.json 的$ref；它们共用源schema。生成器显式为 models、modelOverrides、inputLimits、compat 配置章节链接；description由当前字段原样取用；documentedObject仅在子字段存在description/default时展开，且不遍历patternProperties。来源 generate-references.ts:6-9,55-96,112-143。', '',
      '**FACT**：provider/model/modelOverride/compat 顶层声明字段逐项与实际生成文档行核对，完整结果见 FULL-FIELD-COVERAGE.json；它与44条嵌套/容器/元字段检查分列。该文件的未列独立行项保留原名，未改上游资产。', '',
      '**FACT**：生成文档的已有回退是章节介绍、父字段说明、类型/enum/默认值以及链接；没有运行时根据父description自动补子字段description的逻辑。源代码回退不能等同某外部编辑器的hover行为。models-configuration.md:7要求$schema关联以取得编辑器校验/补全，但没有指定编辑器名称/版本。', '',
      '**INFERENCE**：部分空单元和省略子行属于固定上游说明范围限制，不能据此认定44个移动页面错误。依据是上述实际生成器与节点差异；若既有产品入口的批准需求与实测提示相违，可推翻。', '',
      '**UNKNOWN**：外部schema-aware编辑器实际回退表现未验证；缺实际编辑器名称/版本、固定schema关联及hover/completion结果。App现有页面和原始JSON入口由并行消费者核验绑定；本源图谱不替代页面、写回复读或设备证据。', '',
      '| 原序号 | 原路径 | 节点判据 | 生成文档实际结果 | 消费者结论 |', '|---|---|---|---|---|']
for row in rows:
    doc = row['generatedReference']
    links = ', '.join(str(x['line']) for x in doc['exactRows']) or '无独立行'
    parent = ', '.join(str(x['line']) for x in doc['parentRows'])
    md.append(f"| {row['index']} | `{row['pointer']}` | FACT {row['primaryCategory']}；schema:{row['schemaLine']}" + ('；已跟ref' if row['refChain'] else '') + f" | FACT {doc['kind']}；参考文档:{links}" + (f'；父行:{parent}' if parent else '') + ' | UNKNOWN：页面/原始JSON/外部编辑器需绑定实际消费者；INFERENCE：不能单凭缺键判App缺陷 |')
md += ['', '**FACT**：完整每条节点、限制、ref链、父/使用位置说明、文档原行及说明见 FIELD-44.json；原编号两行与原状态见 TWO-ROWS.json，未修改C1表。', '',
       '**INFERENCE（复盘）**：容器、ref、标量与文档生成器的展开条件要分别取证，现有AGENTS的回源/范围/实际消费者规则足够，无需新增永久规则。']
(OUT / 'FIELD-44.md').write_text('\n'.join(md) + '\n', encoding='utf-8')
print(json.dumps(summary, ensure_ascii=False, indent=2))
