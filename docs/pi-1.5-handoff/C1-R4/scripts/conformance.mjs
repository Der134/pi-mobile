import { describe, expect, it } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6/shim.mjs";
import { formats } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6/repro/engine150/pi-apk/node_modules/@earendil-works/pi-schema/dist/formats/index.js";
import { compile } from "file:///C:/Users/12648/AppData/Local/Temp/pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6/repro/engine150/pi-apk/node_modules/@earendil-works/pi-schema/dist/index.js";
import { suiteFiles, suiteSchemas } from "./suite.mjs";
const KNOWN_FAILURES = new Set([
    "draft2020-12/vocabulary > schema that uses custom metaschema with with no validation vocabulary > no validation: invalid number, but it still validates",
    "draft2020-12/optional/format-assertion > schema that uses custom metaschema with format-assertion: false > format-assertion: false: invalid string",
    "draft2020-12/optional/format-assertion > schema that uses custom metaschema with format-assertion: true > format-assertion: true: invalid string",
    "draft2020-12/optional/cross-draft > refs to historic drafts are processed as historic drafts > first item not a string is valid",
    "draft7/optional/cross-draft > refs to future drafts are processed as future drafts > missing bar is invalid",
    "draft7/optional/content > validation of string-encoded content based on media type > an invalid JSON document",
    "draft7/optional/content > validation of binary string-encoding > an invalid base64 string (% is not a valid character)",
    "draft7/optional/content > validation of binary-encoded media type documents > a validly-encoded invalid JSON document",
    "draft7/optional/content > validation of binary-encoded media type documents > an invalid base64 string that is valid JSON"
]);
const schemas = suiteSchemas();
for (const file of suiteFiles()){
    const options = {
        draft: file.draft,
        schemas,
        formats: file.name.includes("/optional/format/") ? formats : undefined
    };
    describe(file.name, ()=>{
        for (const group of file.groups){
            describe(group.description, ()=>{
                for (const test of group.tests){
                    const known = KNOWN_FAILURES.has(`${file.name} > ${group.description} > ${test.description}`);
                    (known ? it.fails : it)(test.description, ()=>{
                        const validator = compile(group.schema, options);
                        expect(validator.check(test.data)).toBe(test.valid);
                    });
                    it(`${test.description} (errors agree with check)`, ()=>{
                        const validator = compile(group.schema, options);
                        const errors = validator.errors(test.data);
                        expect(errors.length === 0).toBe(validator.check(test.data));
                    });
                }
            });
        }
    });
}

import {run} from "./shim.mjs";await run("C:\\Users\\12648\\AppData\\Local\\Temp\\pipocket-C1-R4-2d3be2d672ab4da0b11aa4b9ce144df6\\evidence\\conformance-official.json");