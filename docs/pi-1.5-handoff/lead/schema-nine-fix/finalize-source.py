from pathlib import Path

work = Path(r'C:/Users/12648/AppData/Local/Temp/pipocket-schema-nine-fix-3krrxj6c')
pkg = work/'official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/schema'

def edit(name, pairs):
    p = pkg/name
    s = p.read_text(encoding='utf8')
    for before, after in pairs:
        assert before in s, (name,before)
        s = s.replace(before, after)
    p.write_text(s,encoding='utf8',newline='\n')

edit('src/compiler.ts', [
    ('this.draftFor(node, base) !== "7" && typeof node.$dynamicRef', 'this.draftFor(node, base) === "2020-12" && typeof node.$dynamicRef'),
    ('if (typeof node.$dynamicRef === "string") parts.push', 'if (this.draftFor(node, base) === "2020-12" && typeof node.$dynamicRef === "string") parts.push'),
])
edit('src/resolver.ts', [('if (typeof node.$dynamicAnchor === "string")', 'if (draft === "2020-12" && typeof node.$dynamicAnchor === "string")')])
edit('src/explain.ts', [('if (out.length === start && typeof node.$dynamicRef', 'if (out.length === start && this.c.draftFor(node, b) === "2020-12" && typeof node.$dynamicRef')])
edit('src/formats/index.ts', [
    ('// The format checks of JSON Schema 2020-12, for compile()\'s `formats` option. An optional entry point: schemas\n// compiled without it treat `format` as an annotation and do not bundle these checks.', '// The format checks of JSON Schema 2020-12, for compile()\'s `formats` option and registered format-assertion\n// vocabularies. Otherwise `format` remains an annotation.')
])
edit('README.md', [
    ('formats, // check `format`; without it `format` is an annotation, as 2020-12 specifies', 'formats, // check `format`; registered format-assertion vocabularies also enable the built-in checks'),
    ('- Not supported: meta-schemas that switch vocabularies on or off (`$vocabulary`), `contentMediaType` and\n  `contentEncoding` assertions (optional in the spec), and draft 2019-09\'s `$recursiveRef`.', '- Registered 2020-12 meta-schemas may omit the validation vocabulary or enable the built-in format-assertion\n  vocabulary. This does not implement arbitrary custom vocabularies.\n- Draft 7 optionally asserts base64 `contentEncoding` and JSON `contentMediaType`; later drafts leave them as annotations.\n- References use the target resource\'s draft, including 2019-09 array and dependency rules. Full 2019-09 support\n  (`$recursiveRef` included) is not provided.\n- A JavaScript subschema object reused across resources with different dialects must be cloned per resource; JSON\n  documents naturally contain independent nodes.')
])
