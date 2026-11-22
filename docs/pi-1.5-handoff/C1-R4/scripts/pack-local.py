import pathlib,tarfile,json
r=pathlib.Path(__file__).parent;p=r/'local-npm-package/package';p.mkdir(parents=True);(p/'package.json').write_text(json.dumps({'name':'r4-local','version':'1.0.0','main':'index.js'}));(p/'index.js').write_text('module.exports = 1;\n');
with tarfile.open(r/'local-npm-package.tgz','w:gz') as t:t.add(p,arcname='package')
