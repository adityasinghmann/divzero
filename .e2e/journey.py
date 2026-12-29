import asyncio, json, time
from playwright.async_api import async_playwright
U = "https://localhost"; ok = bad = 0; ex = json.load(open("client/src/explanations/dsa-container-with-most-water.json"))["code"]; CW = "/problem/dsa-container-with-most-water"
def check(n, c, i=""):
    global ok, bad; ok += bool(c); bad += not c; print(("PASS " if c else "FAIL ") + n + (f"  [{i}]" if i != "" else ""), flush=True)
async def main():
    async with async_playwright() as p:
        for eng in ("chromium", "firefox", "webkit"):
            b = await getattr(p, eng).launch(); c = await b.new_context(ignore_https_errors=True, viewport=dict(width=1366, height=900)); await c.add_init_script("window.MonacoEnvironment={globalAPI:true}"); g = await c.new_page(); errs = []; g.on("pageerror", lambda e: errs.append(str(e)[:200]))
            body = lambda: g.evaluate("document.body.innerText")
            async def step(name, co):
                try: await co
                except Exception as e: check(f"{eng}: {name}", False, "stopped: " + str(e).split("\n")[0][:200]); await g.screenshot(path=f".e2e/out/j-{eng}-{abs(hash(name))%9999}.png")
            setc = lambda code: g.evaluate("c=>window.monaco.editor.getEditors()[0].getModel().setValue(c)", code); getc = lambda: g.evaluate("window.monaco.editor.getEditors()[0].getValue()"); ed = lambda: g.wait_for_selector(".monaco-editor .view-lines", timeout=60000)
            async def keyboard():
                await g.goto(U + "/signup"); await g.get_by_label("DISPLAY NAME").focus(); await g.keyboard.type("Key Board"); await g.keyboard.press("Tab"); await g.keyboard.type("kb_" + eng); await g.keyboard.press("Tab"); await g.keyboard.type("e2e-throwaway-1"); await g.keyboard.press("Enter"); await g.wait_for_url("**/problems", timeout=20000); check(f"{eng}: sign up with the keyboard only", True)
            await step("sign up with the keyboard only", keyboard())
            async def dbl():
                await g.goto(U + CW); await ed(); posts = []; g.on("request", lambda r: posts.append(1) if r.url.endswith("submit-code") else None); await setc(ex["cpp"]["source"]); await g.get_by_role("button", name="SUBMIT", exact=True).dblclick(); await g.wait_for_selector("text=ACCEPTED — All", timeout=60000); check(f"{eng}: a double click submits once", len(posts) == 1, len(posts)); await g.keyboard.press("Escape")
            await step("a double click submits once", dbl())
            async def offline():
                await setc("// my precious work\n" + ex["cpp"]["source"]); await c.set_offline(True); await g.get_by_role("button", name="SUBMIT", exact=True).click(); await g.wait_for_timeout(2500); t = await body(); check(f"{eng}: submitting offline tells the user and keeps the code", "RUNNING" not in t and "Could not reach the server" in t and "precious" in await getc(), t.split("SUBMISSION RESULT")[-1][:120].replace("\n", " ")); await g.keyboard.press("Escape"); await c.set_offline(False); await g.get_by_role("button", name="SUBMIT", exact=True).click(); await g.wait_for_selector("text=ACCEPTED — All", timeout=60000); check(f"{eng}: and works again afterwards", True); await g.keyboard.press("Escape")
            await step("offline", offline())
            async def drop():
                await setc('#include <thread>\nint main(){ for(volatile long i=0;;i++); }'); await g.get_by_role("button", name="SUBMIT", exact=True).click(); await g.wait_for_timeout(700); await c.set_offline(True); await g.wait_for_timeout(5000); await c.set_offline(False); await g.wait_for_selector("text=TIME LIMIT EXCEEDED", timeout=60000); check(f"{eng}: the verdict arrives although the connection broke while judging", True); await g.keyboard.press("Escape")
            await step("the verdict arrives although the connection broke while judging", drop())
            async def leave():
                await setc(ex["cpp"]["source"]); await g.get_by_role("button", name="SUBMIT", exact=True).click(); await g.wait_for_timeout(200); await g.goto(U + "/leaderboard"); await g.wait_for_timeout(4000); await g.goto(U + CW); await g.wait_for_selector("text=MY SUBMISSIONS"); await g.wait_for_timeout(1500); n = await g.get_by_text("ACCEPTED", exact=True).count(); check(f"{eng}: leaving while judging loses nothing", n >= 3, n)
            await step("leaving while judging loses nothing", leave())
            async def reload_():
                await ed(); await setc("// not submitted yet"); await g.wait_for_timeout(1500); await g.reload(); await ed(); await g.wait_for_timeout(800); v = await getc(); check(f"{eng}: code that was not submitted survives a reload", "not submitted yet" in v, repr(v[:60]))
            await step("code survives a reload", reload_())
            async def nav():
                await g.goto(U + "/problems"); await g.locator('a[href="/problem/dsa-3sum"]').click(); await g.wait_for_selector("text=SAMPLE TESTS"); await g.go_back(); await g.wait_for_selector("text=PROBLEM SET"); await g.go_forward(); await g.wait_for_selector("text=SAMPLE TESTS"); check(f"{eng}: back and forward work", True); await g.goto(U + "/problem/does-not-exist"); await g.wait_for_timeout(2500); t = await body(); check(f"{eng}: an unknown problem leads back to the list", "PROBLEM SET" in t, t[:60]); await g.goto(U + "/no/such/page"); await g.wait_for_timeout(1200); check(f"{eng}: an unknown address shows a page", len(await body()) > 50, g.url)
                await g.goto(U + "/problems"); await g.wait_for_selector("text=3Sum"); await g.get_by_label("Search problems").fill("zzzz"); check(f"{eng}: an empty search says so", "NO PROBLEMS MATCH" in await body()); await g.get_by_label("Search problems").fill("("); await g.get_by_label("Search problems").fill("knapsack"); check(f"{eng}: search finds by pattern", "of 192" in await body()); await g.goto(U + "/admin"); await g.wait_for_timeout(1500); check(f"{eng}: a normal user cannot open the admin page", "/admin" not in g.url, g.url)
            await step("navigation", nav())
            async def chunks():
                q = await c.new_page(); await q.goto(U + "/problems"); await q.wait_for_selector("text=3Sum"); await q.route("**/assets/*.js", lambda r: r.fulfill(status=404, body="gone")); await q.locator('a[href="/problem/dsa-3sum"]').click(); await q.wait_for_selector("text=SAMPLE TESTS"); await q.wait_for_timeout(1500); t = await q.evaluate("document.body.innerText"); check(f"{eng}: a new version deployed while the page is open gives a message, not a white page", "COULD NOT BE LOADED" in t and "SAMPLE TESTS" in t); await q.get_by_text("SHOW SOLUTION").click(); await q.wait_for_selector("text=TRY AGAIN"); check(f"{eng}: the same for the solution", True); await q.close()
            await step("a new version deployed while the page is open", chunks())
            async def down():
                q = await c.new_page(); await q.route("**/api/**", lambda r: r.fulfill(status=502, body="")); await q.goto(U + "/problems"); await q.wait_for_timeout(2500); t = await q.evaluate("document.body.innerText"); check(f"{eng}: while the server is down the page says so and the user stays signed in", "/login" not in q.url and "not answering right now" in t, (q.url, t[:120].replace("\n", " "))); await q.close()
            await step("server down", down())
            async def expired():
                await g.goto(U + CW); await ed(); await setc("// written before the session ended"); await c.route("**/api/submit-code", lambda r: r.fulfill(status=401, content_type="application/json", body='{"message":"Authentication required"}')); await g.get_by_role("button", name="SUBMIT", exact=True).click(); await g.wait_for_url("**/login", timeout=10000); check(f"{eng}: an expired session leads to the login page", True); await c.unroute("**/api/submit-code"); await g.get_by_label("USERNAME").fill("kb_" + eng); await g.get_by_label("PASSWORD").first.fill("e2e-throwaway-1"); await g.keyboard.press("Enter"); await g.wait_for_url("**/problems"); await g.goto(U + CW); await ed(); await g.wait_for_timeout(800); v = await getc(); check(f"{eng}: and the code is still there after signing in again", "before the session ended" in v, repr(v[:60]))
            await step("expired session", expired())
            async def two():
                q = await c.new_page(); await q.goto(U + "/problems"); await q.wait_for_selector("text=3Sum"); await g.goto(U + "/problems"); await g.get_by_text("logout").click(); await g.wait_for_timeout(500); await q.reload(); await q.wait_for_timeout(1500); check(f"{eng}: signing out in one tab signs out the other", "/problems" not in q.url, q.url); await q.close()
            await step("two tabs", two())
            async def blocked():
                k = await b.new_context(ignore_https_errors=True); await k.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}})"); q = await k.new_page(); er = []; q.on("pageerror", lambda e: er.append(str(e)[:120])); await q.goto(U + "/login"); await q.get_by_label("USERNAME").fill("kb_" + eng); await q.get_by_label("PASSWORD").first.fill("e2e-throwaway-1"); await q.keyboard.press("Enter"); await q.wait_for_url("**/problems", timeout=15000); await q.locator('a[href="/problem/dsa-3sum"]').click(); await q.wait_for_selector(".monaco-editor .view-lines", timeout=60000); check(f"{eng}: works with blocked site storage", not er, er[:2]); await k.close()
            await step("works with blocked site storage", blocked())
            check(f"{eng}: no script errors on all these ways", not [e for e in errs if "Event" not in e], errs[:3]); await b.close()
        b = await p.chromium.launch(); c = await b.new_context(ignore_https_errors=True, **p.devices["Pixel 7"]); g = await c.new_page(); cdp = await c.new_cdp_session(g); await cdp.send("Network.enable"); got = [0]; cdp.on("Network.loadingFinished", lambda e: got.__setitem__(0, got[0] + e["encodedDataLength"])); await cdp.send("Network.emulateNetworkConditions", dict(offline=False, latency=150, downloadThroughput=1.6e6/8, uploadThroughput=750e3/8)); await cdp.send("Emulation.setCPUThrottlingRate", dict(rate=4))
        for path, w in (("/signup", "text=USERNAME"),): t = time.time(); await g.goto(U + path); await g.wait_for_selector(w); print(f"SLOW PHONE first visit {path}: {time.time()-t:.1f} s, {got[0]/1024:.0f} KB")
        await g.get_by_label("DISPLAY NAME").fill("Slow"); await g.get_by_label("USERNAME").fill("slowphone"); await g.get_by_label("PASSWORD").first.fill("e2e-throwaway-1"); t = time.time(); got[0] = 0; await g.keyboard.press("Enter"); await g.wait_for_selector("text=3Sum"); a = time.time() - t; print(f"SLOW PHONE sign up to problem list: {a:.1f} s, {got[0]/1024:.0f} KB"); t = time.time(); got[0] = 0; await g.goto(U + CW); await g.wait_for_selector("text=SAMPLE TESTS"); x = time.time() - t; await g.wait_for_selector(".monaco-editor .view-lines", timeout=120000); y = time.time() - t; print(f"SLOW PHONE problem page: statement after {x:.1f} s, editor after {y:.1f} s, {got[0]/1024:.0f} KB"); t = time.time(); got[0] = 0; await g.get_by_text("SHOW SOLUTION").click(); await g.wait_for_selector("text=IDEA"); z = time.time() - t; print(f"SLOW PHONE solution opened: {z:.1f} s, {got[0]/1024:.0f} KB"); check("On a slow phone the statement is readable within 5 s", x < 5, f"{x:.1f}"); check("and the solution opens within 4 s", z < 4, f"{z:.1f}")
        for w in (320, 768, 2560):
            k = await b.new_context(ignore_https_errors=True, storage_state=await c.storage_state(), viewport=dict(width=w, height=800)); q = await k.new_page(); r = []
            for path in ("/", "/problems", CW, "/leaderboard"): await q.goto(U + path); await q.wait_for_timeout(1500); r.append(await q.evaluate("document.documentElement.scrollWidth-innerWidth"))
            check(f"Nothing is cut off at {w} px", max(r) <= 0, r); await k.close()
        await b.close(); print(f"JOURNEY TOTAL {ok} passed, {bad} failed")
asyncio.run(main())
