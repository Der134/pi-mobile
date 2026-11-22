from run import *
s=(ROOT/'c-timeout.mjs').read_text(encoding='utf-8').replace("'c-timeout'","'c-timeout-v2'").replace("const ends=timeoutResult.events.filter(e=>e.type==='tool_execution_end');","const ends=timeoutResult.events.filter(e=>e.type==='tool_execution_end'&&e.toolName==='codemode');");(ROOT/'c-timeout-v2.mjs').write_text(s,encoding='utf-8')
