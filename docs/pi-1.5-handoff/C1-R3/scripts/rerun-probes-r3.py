from run import *
# Curated successful probes only. Failed fixture scripts are retained as evidence and MUST NOT be run automatically.
names=['local-r3','sessions-r3-v2','filesystem-r3-v2','workers-r3-v2','exec-default-r3','instructions-r3','recovery-r3-v3','mcp-cli-r3','retry-r3','stream-state-r3','adapter-extra-r3']
for name in names:
 assert not (OUT/name).exists(),'Fresh output required: '+name
 r=run('runner-'+name,['python',str(ROOT/'launch.py'),name],ROOT,timeout=3600);assert r['exitCode']==0,name
r=run('runner-types',['python',str(ROOT/'rerun-types-r3.py')],ROOT,timeout=1200);assert r['exitCode']==0
assert not (OUT/'sdk-r3').exists()
r=run('runner-sdk',['python',str(ROOT/'launch.py'),'sdk-r3','types/sdk-r3-green.mts'],ROOT,timeout=180);assert r['exitCode']==0
for name in ['generate-references-r3','generate-schemas-r3']:
 r=run('runner-'+name,['python',str(ROOT/'launch.py'),name,name+'.ts'],ROOT,timeout=180);assert r['exitCode']==0
for rel,expected in [('docs/models-configuration.md','1eb60b0f1faad6f9fffd62ea257b545dbc983dbe4c5decc4803b1a241d604155'),('schemas/keybindings.schema.json','46d494b2493cd9fcf957d352aac653fe6f04121254f34033a5664e7c8f9928aa'),('schemas/models.schema.json','c9ed21414935bab8de93347970d035f997b5f8f28a2a4e5e0b501820fbb35f75'),('schemas/settings.schema.json','14fc87e12965bfb86b7f447af67a15d44a15490200137db663e1ea8ea0c2591a'),('schemas/theme.schema.json','f526a690b63c6303296f683c9df6077ddc290ee9acb1bc27eedef169c0caad59')]:
 assert digest(OUT/'reference-r3'/rel)==expected,rel
r=run('runner-final',['python',str(ROOT/'final-checks-r3.py')],ROOT,timeout=1800);assert r['exitCode']==0
