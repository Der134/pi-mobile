import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";
const fixtures = join("C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6\\official\\pi-f9a26365568127461c47a07a37dcb42c140a3ac5\\packages\\schema\\test", "fixtures");
const root = join(fixtures, "json-schema-test-suite");
export function suiteFiles() {
    const files = [];
    for (const [dir, draft] of [
        [
            "draft2020-12",
            "2020-12"
        ],
        [
            "draft7",
            "7"
        ]
    ]){
        for (const path of jsonFiles(join(root, "tests", dir))){
            const name = relative(join(root, "tests"), path).replace(/\.json$/, "").replaceAll("\\", "/");
            files.push({
                name,
                draft,
                groups: JSON.parse(readFileSync(path, "utf8"))
            });
        }
    }
    return files;
}
export function suiteSchemas() {
    const schemas = {};
    const remotes = join(root, "remotes");
    for (const path of jsonFiles(remotes)){
        schemas[`http://localhost:1234/${relative(remotes, path).replaceAll("\\", "/")}`] = readJson(path);
    }
    const meta = join(fixtures, "meta-schemas");
    schemas["http://json-schema.org/draft-07/schema"] = readJson(join(meta, "draft-07-schema.json"));
    schemas["https://json-schema.org/draft/2020-12/schema"] = readJson(join(meta, "draft2020-12-schema.json"));
    for (const vocabulary of [
        "core",
        "applicator",
        "unevaluated",
        "validation",
        "meta-data",
        "format-annotation",
        "content"
    ]){
        schemas[`https://json-schema.org/draft/2020-12/meta/${vocabulary}`] = readJson(join(meta, `draft2020-12-meta-${vocabulary}.json`));
    }
    return schemas;
}
function readJson(path) {
    return JSON.parse(readFileSync(path, "utf8"));
}
function jsonFiles(dir) {
    const out = [];
    for (const entry of readdirSync(dir).sort()){
        const path = join(dir, entry);
        if (statSync(path).isDirectory()) out.push(...jsonFiles(path));
        else if (entry.endsWith(".json")) out.push(path);
    }
    return out;
}
