from init import *
import html,re
source=handoff/'C1-R4/evidence/session/session.html';text=source.read_text(encoding='utf8');dest=out/'html-viewport';dest.mkdir(exist_ok=False)
instrument='''<script>window.__followupErrors=[];addEventListener('error',e=>__followupErrors.push(e.message));addEventListener('unhandledrejection',e=>__followupErrors.push(String(e.reason)));</script>'''
text=text.replace('<head>','<head>'+instrument,1)
observe='''<script>setTimeout(()=>{const strong=[...document.querySelectorAll('strong')].find(x=>x.textContent==='这是测试。');if(strong)strong.scrollIntoView({block:'center'});setTimeout(()=>{const em=[...document.querySelectorAll('em')].find(x=>x.textContent==='斜体。');const take=x=>x?{text:x.textContent,rect:x.getBoundingClientRect().toJSON(),fontWeight:getComputedStyle(x).fontWeight,fontStyle:getComputedStyle(x).fontStyle,display:getComputedStyle(x).display}:null;const box=document.createElement('pre');box.id='followup-observed';box.style.display='none';box.textContent=JSON.stringify({errors:__followupErrors,strong:take(strong),em:take(em),viewport:{width:innerWidth,height:innerHeight},resources:performance.getEntriesByType('resource').map(x=>x.name),entries:document.querySelectorAll('[id^="entry-"]').length});document.body.prepend(box)},200)},700)</script>'''
text=text.replace('</body>',observe+'</body>');target=dest/'session.html';target.write_text(text,encoding='utf8')
chrome='C:/Program Files/Google/Chrome/Application/chrome.exe';args=[chrome,'--headless=new','--disable-gpu','--no-first-run','--disable-background-networking','--disable-sync','--disable-extensions','--no-default-browser-check','--user-data-dir='+str(root/'chrome-profile'),'--window-size=1400,1000','--virtual-time-budget=2500','--screenshot='+str(dest/'session.png'),'--dump-dom',target.as_uri()]
p=run('html-viewport',args,root,timeout=45);assert p.returncode==0
(dest/'session.dom.html').write_bytes(p.stdout);m=re.search(r'<pre id="followup-observed"[^>]*>(.*?)</pre>',p.stdout.decode(errors='replace'),re.S);assert m,'missing observation';observed=json.loads(html.unescape(m[1]));assert not observed['errors']
for key in ['strong','em']:
 x=observed[key];assert x and x['rect']['width']>0 and x['rect']['top']>=0 and x['rect']['bottom']<observed['viewport']['height']
assert observed['strong']['fontWeight']=='700' and observed['em']['fontStyle']=='italic';assert not any(x.startswith(('http:','https:')) for x in observed['resources'])
save('html-viewport/result.json',{'source':source.relative_to(shared).as_posix(),'sourceSha256':sha(source),'observed':observed,'scope':'actual generated HTML, only harness scroll/observation injected; one new CJK viewport assertion, historical 1000-entry rendering not rerun'})
print('actual CJK strong/em inside viewport',observed['strong']['rect'],observed['em']['rect'])
