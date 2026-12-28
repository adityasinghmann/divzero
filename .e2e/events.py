import asyncio, json, glob
from playwright.async_api import async_playwright
async def main():
    ids=[json.load(open(f))['id'] for f in sorted(glob.glob('client/src/explanations/*.json'))]
    dp=[i for i in ids if 'coin' in i or 'subseq' in i or 'house' in i][:8]; gr=['dsa-word-ladder','dsa-accounts-merge','dsa-number-of-islands','dsa-critical-connections','dsa-course-schedule','dsa-network-delay-time','dsa-rotting-oranges','dsa-reconstruct-itinerary']
    async with async_playwright() as p:
        b=await p.webkit.launch()
        for name,todo,leave in (('dp',dp,'fast'),('graph',gr,'fast'),('graph',gr,'slow'),('noplayer',gr,'noplayer')):
            c=await b.new_context(viewport=dict(width=1366,height=900)); g=await c.new_page(); seen=[]
            g.on("pageerror",lambda e:seen.append(('pageerror',str(e)[:100],g.url[-30:]))); g.on("console",lambda m:seen.append(('console',m.text[:300],g.url[-30:])) if m.type=='error' else None); g.on("requestfailed",lambda r:seen.append(('failed',r.url[-60:],r.failure)))
            await c.add_init_script("localStorage.setItem('dz_token','a.eyJpZCI6IjEiLCJuYW1lIjoiQSIsInVzZXJuYW1lIjoiYSJ9.c');window.addEventListener('unhandledrejection',e=>{const r=e.reason;if(r instanceof Event)console.error('REJ '+r.type+' '+(r.target&&(r.target.src||r.target.href||r.target.constructor.name)))})")
            async def api(r):
                u=r.request.url
                if "view-problem?" in u: j=dict(id=u.split("problemId=")[1],title="T",description="D",timeLimitMs=2000,memoryLimitMb=256,difficulty="MEDIUM",tests=[dict(id='t',input='1',correctOutput='1',sample=True)])
                else: j=[] if "view" in u else dict(status="healthy",id="u",username="u",name="u",role="USER")
                await r.fulfill(json=j)
            await c.route("**/api/**",api)
            for pid in todo:
                await g.goto("http://localhost:4173/problem/"+pid)
                if leave!='noplayer': await g.get_by_text("SHOW SOLUTION").click(); await g.wait_for_selector('section[aria-label="Animation"]')
                await g.wait_for_selector('.monaco-editor',state='attached')
                await g.wait_for_timeout(4000 if leave=='slow' else 200)
            print("RUN",name,leave,len(seen)); [print("  EV",x) for x in seen[:8]]
        await b.close()
asyncio.run(main())
