from pathlib import Path
root=Path(__file__).parent;s=(root/'html-viewport.py').read_text(encoding='utf8')
s=s.replace("dest=out/'html-viewport'","dest=out/'html-viewport-v2'").replace("run('html-viewport'","run('html-viewport-v2'").replace("save('html-viewport/result.json'","save('html-viewport-v2/result.json'")
s=s.replace("if(strong)strong.scrollIntoView({block:'center'});", "let scroller=strong?.parentElement;while(scroller&&!(scroller.scrollHeight>scroller.clientHeight&&['auto','scroll'].includes(getComputedStyle(scroller).overflowY)))scroller=scroller.parentElement;if(scroller&&strong){const sr=strong.getBoundingClientRect(),pr=scroller.getBoundingClientRect();scroller.scrollTo({top:scroller.scrollTop+sr.top-pr.top-scroller.clientHeight/2,behavior:'instant'})}window.scrollTo({top:0,left:0,behavior:'instant'});")
s=s.replace("resources:performance.getEntriesByType", "scroll:{windowY:scrollY,tag:scroller?.tagName,id:scroller?.id,class:scroller?.className,top:scroller?.scrollTop},resources:performance.getEntriesByType")
s=s.replace("'--disable-gpu','--no-first-run'", "'--disable-gpu','--disable-smooth-scrolling','--run-all-compositor-stages-before-draw','--no-first-run'")
(root/'html-viewport-v2.py').write_text(s,encoding='utf8')
