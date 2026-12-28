import asyncio, json, sys
from playwright.async_api import async_playwright
P=dict(id="dsa-container-with-most-water",title="T",description="D",timeLimitMs=2000,memoryLimitMb=256,difficulty="EASY",tests=[dict(id='t',input='1',correctOutput='1',sample=True)])
async def main():
    async with async_playwright() as p:
        for name,eng in (("chromium",p.chromium),("firefox",p.firefox),("webkit",p.webkit)):
            for ig,base,full in ((True,"https://localhost",False),(True,"https://localhost",True),(True,"http://localhost:4173",True)):
                b=await eng.launch(); c=await b.new_context(ignore_https_errors=ig); g=await c.new_page(); log=[]
                g.on("console",lambda m:log.append(f"console {m.type} {m.text[:250]}")); g.on("pageerror",lambda e:log.append("pageerror "+str(e)[:250])); g.on("requestfailed",lambda r:log.append(f"failed {r.url[:140]} {r.failure}")); g.on("response",lambda r:log.append(f"{r.status} {r.url[:140]}") if "jsdelivr" in r.url else None)
                async def api(r):
                    u=r.request.url; await r.fulfill(status=200,content_type="application/json",body=json.dumps(P if "view-problem" in u else [] if "view" in u else dict(status="ok",id="u",username="u",name="u",role="USER")))
                await g.route("**/api/**",api); await g.add_init_script("localStorage.setItem('dz_token','a.eyJpZCI6IjEiLCJuYW1lIjoiQSIsInVzZXJuYW1lIjoiYSJ9.c')")
                await g.goto(base+"/problem/dsa-container-with-most-water")
                if full:
                    await g.get_by_text("SHOW SOLUTION").click(); await g.wait_for_selector("text=IDEA"); nx=g.get_by_label("Next step")
                    while await nx.is_enabled(): await nx.click()
                    await g.get_by_text("left++;").first.click(); await g.get_by_text("BACK TO PROBLEM").click()
                try: await g.wait_for_selector(".monaco-editor .view-lines",timeout=25000); print("OK  ",name,base,"solution first",full)
                except Exception: print("DEAD",name,base,"solution first",full, g.url)
                for x in [l for l in log if not l.startswith("200")][:12]: print("    ",x)
                await b.close()
asyncio.run(main())
