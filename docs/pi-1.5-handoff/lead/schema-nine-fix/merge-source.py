from pathlib import Path
import shutil

work = Path(r'C:/Users/12648/AppData/Local/Temp/pipocket-schema-nine-fix-3krrxj6c')
pkg = work / 'official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/schema'
for name in ('resolver.ts', 'compiler.ts', 'explain.ts', 'coerce.ts'):
    shutil.copyfile(work / 'crossdraft/src' / name, pkg / 'src' / name)
shutil.copyfile(work / 'content/src/content.ts', pkg / 'src/content.ts')
shutil.copyfile(work / 'content/test/content.test.ts', pkg / 'test/content.test.ts')

def edit(name, pairs):
    p = pkg / name
    text = p.read_text(encoding='utf-8')
    for before, after in pairs:
        assert before in text, (name, before)
        text = text.replace(before, after)
    p.write_text(text, encoding='utf-8', newline='\n')

edit('src/resolver.ts', [
    ('The schema is indexed on the first\n * reference, so a schema without references is never walked for identifiers.', 'The schema is indexed when its\n * resource dialect or a reference is first needed.'),
    ('this.draftOf.get(node) ?? declaredDraft(node) ?? this.draft', 'this.draftOf.get(node) ?? (node === this.root ? this.draft : declaredDraft(node) ?? this.draft)'),
])
edit('src/content.ts', [(')?$/;', ')?(?![\\s\\S])/;')])
edit('src/compiler.ts', [
    ('import { documentOf,', 'import { contentCheck } from "./content.ts";\nimport { documentOf,'),
    ('const parts: Check[] = [];\n\t\tconst types', 'const parts: Check[] = [];\n\t\tif (this.r.draftFor(node, base) === "7") {\n\t\t\tconst content = contentCheck(node);\n\t\t\tif (content !== undefined) parts.push(content);\n\t\t}\n\t\tconst types'),
    ('\n\t"contentEncoding",', ''), ('\n\t"contentMediaType",', ''),
])
edit('src/explain.ts', [
    ('import type { Compiler }', 'import { contentError } from "./content.ts";\nimport type { Compiler }'),
    ('this.walkString(node, v, push)', 'this.walkString(node, b, v, push)'),
    ('walkString(node: SchemaObject, v: string, push: Push)', 'walkString(node: SchemaObject, base: string, v: string, push: Push)'),
    ('if (format !== undefined && !format(v)) push("format", `expected format ${node.format}`);', 'if (format !== undefined && !format(v)) push("format", `expected format ${node.format}`);\n\t\tif (this.c.r.draftFor(node, base) === "7") {\n\t\t\tconst keyword = contentError(node, v);\n\t\t\tif (keyword !== undefined) push(keyword, `invalid ${node[keyword]} content`);\n\t\t}'),
])
edit('src/coerce.ts', [
    ('import { isSchemaObject }', 'import { isSchemaObject, type SchemaDraft }'),
    ('itemSchemaAt(schema, i);\n\t\t\t\treturn', 'itemSchemaAt(schema, i, this.c.r.draftFor(schema, b));\n\t\t\t\treturn'),
    ('itemSchemaAt(schema, i);\n\t\t\treturn', 'itemSchemaAt(schema, i, this.c.r.draftFor(schema, base));\n\t\t\treturn'),
    ('itemSchemaAt(schema: SchemaObject, index: number)', 'itemSchemaAt(schema: SchemaObject, index: number, draft: SchemaDraft)'),
    ('if (Array.isArray(schema.prefixItems) && index', 'if (draft === "2020-12" && Array.isArray(schema.prefixItems) && index'),
])
edit('test/conformance.test.ts', [
    ('// A test listed in KNOWN_FAILURES must fail; when one starts passing, remove it from the list.\n', ''),
    ('const KNOWN_FAILURES = new Set([', 'const KNOWN_FAILURES = new Set<string>(['),
    ('for (const file of suiteFiles()) {', 'for (const file of suiteFiles()) {\n\tconst fileName = file.name.replaceAll("\\\\", "/");'),
    ('file.name.includes(', 'fileName.includes('), ('describe(file.name,', 'describe(fileName,'), ('${file.name}', '${fileName}'),
])
p = pkg / 'test/conformance.test.ts'
text = p.read_text(encoding='utf-8')
start = text.index('const KNOWN_FAILURES')
end = text.index('const schemas =', start)
text = text[:start] + text[end:]
text = text.replace('\t\t\t\t\tconst known = KNOWN_FAILURES.has(`${fileName} > ${group.description} > ${test.description}`);\n', '').replace('(known ? it.fails : it)(', 'it(')
p.write_text(text, encoding='utf-8', newline='\n')
print(str(pkg))
