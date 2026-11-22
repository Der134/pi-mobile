from run import *
p=ROOT/'q-tools.mjs';shutil.copyfile(p,OUT/'q-tools-v1-script.mjs');s=p.read_text(encoding='utf-8').replace("'delivery','q-tools'","'delivery','q-tools-v2'").replace("runtime.models.getClassifierModels('openai')","runtime.models.getModelsOfType('classifier','openai')");p.write_text(s,encoding='utf-8')
