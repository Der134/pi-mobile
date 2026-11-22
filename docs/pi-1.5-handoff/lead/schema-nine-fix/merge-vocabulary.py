from pathlib import Path
import shutil

work = Path(r'C:/Users/12648/AppData/Local/Temp/pipocket-schema-nine-fix-3krrxj6c')
pkg = work / 'official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/schema'
shutil.copyfile(work / 'vocabulary/src/policies.ts', pkg / 'src/policies.ts')

def edit(name, pairs):
    p = pkg / name
    text = p.read_text(encoding='utf-8')
    for before, after in pairs:
        assert before in text, (name, before)
        text = text.replace(before, after)
    p.write_text(text, encoding='utf-8', newline='\n')

edit('src/compiler.ts', [
    ('import { sharedRegex }', 'import { SchemaPolicies } from "./policies.ts";\nimport { sharedRegex }'),
    ('private readonly schema: JsonSchema;', 'private readonly schema: JsonSchema;\n\tprivate readonly policies: SchemaPolicies;'),
    ('this.r = new Resolver(schema, options);', 'this.r = new Resolver(schema, options);\n\t\tthis.policies = new SchemaPolicies(this.r, options);'),
    ('\t/** The check of the root schema. */', '\teffectiveSchema(node: SchemaObject, base: string): SchemaObject {\n\t\treturn this.policies.schema(node, this.r.baseFor(node, base));\n\t}\n\n\tdraftFor(node: SchemaObject, base: string): SchemaDraft {\n\t\treturn this.r.draftFor(this.policies.original(node), base);\n\t}\n\n\tformatsFor(node: SchemaObject, base: string): Readonly<Record<string, FormatCheck>> | undefined {\n\t\treturn this.policies.formatsFor(node, base);\n\t}\n\n\t/** The check of the root schema. */'),
    ('this.r.draftFor(node, base)', 'this.draftFor(node, base)'),
    ('this.r.isResource(node, base)', 'this.r.isResource(this.policies.original(node), base)'),
    ('this.stringGroup(node, single', 'this.stringGroup(node, base, single'),
    ('stringGroup(node: SchemaObject, strict:', 'stringGroup(node: SchemaObject, base: string, strict:'),
    ('const format =\n\t\t\tthis.formats !== undefined && typeof node.format === "string" && Object.hasOwn(this.formats, node.format)\n\t\t\t\t? this.formats[node.format]', 'const formats = this.formatsFor(node, base);\n\t\tconst format =\n\t\t\tformats !== undefined && typeof node.format === "string" && Object.hasOwn(formats, node.format)\n\t\t\t\t? formats[node.format]'),
    ('private union(branches: readonly unknown[], base: string, exactlyOne: boolean): Check {', 'private union(rawBranches: readonly unknown[], base: string, exactlyOne: boolean): Check {\n\t\tconst branches = rawBranches.map((s) => isSchemaObject(s) ? this.effectiveSchema(s, base) : s);'),
    ('resolved.push(node);', 'resolved.push(this.effectiveSchema(node, base));'),
    ('const tags = resolved.map((s) => tagOf(s, key));', 'const tags = resolved.map((s) => {\n\t\t\t\tconst tag = isSchemaObject(s.properties) ? s.properties[key] : undefined;\n\t\t\t\tif (isSchemaObject(tag) && this.effectiveSchema(tag, this.r.baseFor(s, base)) !== tag) return undefined;\n\t\t\t\treturn tagOf(s, key);\n\t\t\t});'),
    ('private buildAnnotating(node: SchemaObject, base: string): AnnotatingCheck {', 'private buildAnnotating(node: SchemaObject, base: string): AnnotatingCheck {\n\t\tif (this.draftFor(node, base) === "7") return ignoreAnnotations(this.check(node, base));'),
])
# Keep narrowed schemas constant; assigning to an unknown parameter loses its TypeScript narrowing.
p = pkg / 'src/compiler.ts'
text = p.read_text(encoding='utf-8')
for method, end in [('check', 'const cached = this.cache.get(node);'), ('annotating', 'const cached = this.annotatingCache.get(node);')]:
    start = text.index('\n\t' + method + '(node: unknown, base: string)')
    stop = text.index(end, start)
    head = text[start:stop].replace('(node: unknown,', '(rawNode: unknown,').replace('node ===', 'rawNode ===').replace('isSchemaObject(node)', 'isSchemaObject(rawNode)').replace('JSON.stringify(node)', 'JSON.stringify(rawNode)')
    head += 'const node = this.effectiveSchema(rawNode, base);\n\t\t'
    text = text[:start] + head + text[stop:]
p.write_text(text, encoding='utf-8', newline='\n')
edit('src/explain.ts', [
    ('private walk(node: unknown,', 'private walk(rawNode: unknown,'),
    ('if (node === true) return;\n\t\tif (node === false)', 'if (rawNode === true) return;\n\t\tif (rawNode === false)'),
    ('if (!isSchemaObject(node)) return;\n\t\tconst b = this.c.r.baseFor(node, base);', 'if (!isSchemaObject(rawNode)) return;\n\t\tconst b = this.c.r.baseFor(rawNode, base);\n\t\tconst node = this.c.effectiveSchema(rawNode, b);'),
    ('this.c.r.draftFor(', 'this.c.draftFor('),
    ('const formats = this.c.formats;', 'const formats = this.c.formatsFor(node, base);'),
])
# Conversion must use the same vocabulary policy as validation.
edit('src/coerce.ts', [('this.c.r.draftFor(', 'this.c.draftFor(')])
p = pkg / 'src/coerce.ts'
text = p.read_text(encoding='utf-8')
for method, name in [('dropOptionalNulls', 'schema'), ('convert', 'node'), ('coerceTypes', 'schema')]:
    start = text.index('\n\tprivate ' + method + '(')
    stop = text.index('const b = this.baseOf(' + name + ', base);', start) + len('const b = this.baseOf(' + name + ', base);')
    head = text[start:stop].replace(name + ': unknown', 'rawSchema: unknown').replace('isSchemaObject(' + name + ')', 'isSchemaObject(rawSchema)').replace('this.baseOf(' + name + ', base)', 'this.baseOf(rawSchema, base)')
    head += '\n\t\tconst ' + name + ' = this.c.effectiveSchema(rawSchema, b);'
    text = text[:start] + head + text[stop:]
p.write_text(text, encoding='utf-8', newline='\n')
print('merged vocabulary, content, resource dialect and conversion policy')
