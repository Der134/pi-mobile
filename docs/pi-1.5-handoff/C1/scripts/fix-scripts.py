from run import *
p=ROOT/'strict.mjs';shutil.copyfile(p,OUT/'strict-v1-script.mjs');s=p.read_text(encoding='utf-8').replace('})()};','})()};};');p.write_text(s,encoding='utf-8')
p=ROOT/'c.mjs';shutil.copyfile(p,OUT/'c-v2-script.mjs');s=p.read_text(encoding='utf-8').replace("'delivery','c-v2'","'delivery','c-v3'").replace("'runtime','c-v2'","'runtime','c-v3'").replace("session.dispose();save('summary'","await session.extensionRunner.emit({type:'session_shutdown',reason:'exit'});session.dispose();save('summary'");p.write_text(s,encoding='utf-8')
