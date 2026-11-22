from run import *
s=(ROOT/'q-oauth.mjs').read_text(encoding='utf-8').replace("'q-oauth'","'q-litellm'").replace("'q-oauth-'","'q-litellm-'").replace("['github-copilot']","['c1-litellm']")
s=s.replace("{[provider]:{type:'oauth',access:'C1-FAKE-COPILOT-ACCESS',refresh:'C1-FAKE-REFRESH',expires:Date.now()+86400000,availableModelIds:['gemini-3.8-flash']}}","{[provider]:{type:'api_key',key:'C1-FAKE-ONLY'}}").replace('AuthStorage.inMemory oauth -> githubCopilotOAuth.toAuth -> real provider adapter; nonexpired fake access, no refresh/login','AuthStorage.inMemory fake API key -> local LiteLLM protocol fixture -> real openai-completions adapter')
(ROOT/'q-litellm.mjs').write_text(s,encoding='utf-8')
