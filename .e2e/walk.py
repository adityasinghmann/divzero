import asyncio, json, glob, sys
from playwright.async_api import async_playwright
AXE=open("node_modules/axe-core/axe.min.js").read()
async def main():
    ids=[x['id'] for x in (json.load(open(f)) for f in sorted(glob.glob('client/src/explanations/*.json'))) if x['id'] in json.load(open('.e2e/new.json'))]
    async with async_playwright() as p:
        b=await getattr(p,sys.argv[1]).launch(); steps=0; quizzes=0; problems=[]
        for dev in (dict(viewport=dict(width=360,height=780)),dict(viewport=dict(width=1366,height=900))):
            c=await b.new_context(**dev,reduced_motion='reduce'); g=await c.new_page(); errs=[]; g.on("pageerror",lambda e:errs.append(str(e)[:200])); g.on("console",lambda m:errs.append(m.text[:200]) if m.type=="error" and "ERR_" not in m.text and "MonacoEditor" not in m.text else None)
            async def api(r):
                u=r.request.url
                if "view-problem?" in u: j=dict(id=u.split("problemId=")[1],title="T",description="D",timeLimitMs=2000,memoryLimitMb=256,difficulty="MEDIUM",tests=[dict(id='t',input='1',correctOutput='1',sample=True)])
                else: j=[] if "view" in u else dict(status="healthy",id="u",username="u",name="u",role="USER")
                await r.fulfill(json=j)
            await c.route("**/api/**",api); await c.add_init_script("localStorage.setItem('dz_token','a.eyJpZCI6IjEiLCJuYW1lIjoiQSIsInVzZXJuYW1lIjoiYSJ9.c')")
            for pid in ids:
                await g.goto("http://localhost:4173/problem/"+pid); await g.get_by_text("SHOW SOLUTION").click(); await g.wait_for_selector('.monaco-editor',state='attached',timeout=60000); await g.wait_for_selector('section[aria-label="Animation"]')
                r=await g.evaluate("""async()=>{const S=document.querySelector('section[aria-label="Animation"]');const out={steps:0,quiz:0,bad:[]};const tick=()=>new Promise(r=>{const c=new MessageChannel();c.port1.onmessage=()=>r();c.port2.postMessage(0)});
                 const q=[...S.querySelectorAll('button')].find(b=>b.textContent.includes('QUIZ'));if(q){q.click();await tick()}
                 const n=S.firstElementChild.children.length;
                 for(let k=0;k<n;k++){S.firstElementChild.children[k].click();await tick();const R=S.querySelector('input[type=range]');let tops=new Set();
                  for(let i=0;i<=+R.max;i++){const btn=S.querySelector('button.text-sm');if(btn){out.quiz++;btn.click();await tick();if(S.querySelector('button.text-sm'))out.bad.push('quiz stuck '+k+' '+i)}
                   out.steps++;const svg=S.querySelector('svg');const vb=svg.viewBox.baseVal;const B=svg.getBoundingClientRect();
                   for(const t of svg.querySelectorAll('text')){const r=t.getBoundingClientRect();if(r.width&&(r.left<B.left-2||r.right>B.right+2||r.bottom>B.bottom+2||r.top<B.top-2))out.bad.push('text outside case '+k+' step '+i+': '+t.textContent)}
                   tops.add(Math.round(R.getBoundingClientRect().top-S.getBoundingClientRect().top));
                   if(document.documentElement.scrollWidth>innerWidth+1)out.bad.push('page too wide '+k+' '+i);
                   const nx=S.querySelector('[aria-label="Next step"]');if(!nx.disabled){nx.click();await tick()}}
                  if(tops.size>1)out.jumps=(out.jumps||0)+Math.max(...tops)-Math.min(...tops)}
                 return out}""")
                steps+=r['steps']; quizzes+=r['quiz']; 
                print(sys.argv[1],dev['viewport']['width'],pid,r['steps'],flush=True)
                if r['bad'] or r.get('jumps',0)>3: problems.append((dev['viewport']['width'],pid,r['bad'][:3],'jump',r.get('jumps')))
                if sys.argv[1]=='chromium':
                    await g.wait_for_timeout(350); await g.evaluate(AXE); v=await g.evaluate("axe.run({exclude:[['.monaco-editor']]},{runOnly:['wcag2a','wcag2aa','wcag21a','wcag21aa']}).then(r=>r.violations.flatMap(v=>v.nodes.map(n=>v.id+' '+n.html.slice(0,120)+((n.any[0]||{}).message||'').slice(0,100))))")
                    if v: problems.append((dev['viewport']['width'],pid,'axe',len(v),v[0]))
            if errs: problems.append(errs[:5])
        await b.close(); print(sys.argv[1],"steps shown",steps,"questions answered",quizzes,"issues",len(problems)); [print(x) for x in problems[:40]]
asyncio.run(main())
