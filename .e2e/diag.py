import asyncio, json, sys
from playwright.async_api import async_playwright
P=dict(id="p1",title="T",description="D",timeLimitMs=2000,memoryLimitMb=256,difficulty="EASY",tests=[dict(id='t',input='1',correctOutput='1',sample=True)])
async def main():
    async with async_playwright() as p:
        for name,eng in (("chromium",p.chromium),("firefox",p.firefox),("webkit",p.webkit)):
            for ig in (True,False):
                b=await eng.launch(); c=await b.new_context(ignore_https_errors=ig); g=await c.new_page(); log=[]
                g.on("console",lambda m:log.append(f"console {m.type} {m.text[:250]}")); g.on("pageerror",lambda e:log.append("pageerror "+str(e)[:250])); g.on("requestfailed",lambda r:log.append(f"failed {r.url[:140]} {r.failure}")); g.on("response",lambda r:log.append(f"{r.status} {r.url[:140]}") if "jsdelivr" in r.url else None)
                async def api(r):
                    u=r.request.url; await r.fulfill(status=200,content_type="application/json",body=json.dumps(P if "view-problem" in u else [] if "view" in u else dict(status="ok",id="u",username="u",name="u",role="USER")))
                await g.route("**/api/**",api); await g.add_init_script("localStorage.setItem('dz_token','a.eyJpZCI6IjEiLCJuYW1lIjoiQSIsInVzZXJuYW1lIjoiYSJ9.c')")
                await g.goto("http://localhost:4173/problem/p1")
                try: await g.wait_for_selector(".monaco-editor .view-lines",timeout=25000); print("OK  ",name,"ignore",ig)
                except Exception: print("DEAD",name,"ignore",ig, g.url)
                for x in log[:25]: print("    ",x)
                await b.close()
asyncio.run(main())
