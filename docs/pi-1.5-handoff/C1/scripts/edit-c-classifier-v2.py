from run import *
p=ROOT/'c-classifier.mjs';shutil.copyfile(p,OUT/'c-classifier-v1-script.mjs');s=p.read_text(encoding='utf-8').replace("'c-classifier'","'c-classifier-v2'").replace('await session.bindExtensions({});','await session.bindExtensions({});session.setActiveTools(["read","codemode"]);');(ROOT/'c-classifier-v2.mjs').write_text(s,encoding='utf-8')
