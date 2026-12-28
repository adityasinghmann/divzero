import asyncio, json, time
from playwright.async_api import async_playwright
P = "valid-palindrome two-sum-in-a-sorted-array 3sum container-with-most-water trapping-rain-water move-zeroes sort-colors".split()
U = "https://localhost"; ok = bad = 0
def check(n, c, i=""):
    global ok, bad; ok += bool(c); bad += not c; print(("PASS " if c else "FAIL ") + n + (f"  [{i}]" if i != "" else ""), flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); c = await b.new_context(ignore_https_errors=True, viewport=dict(width=1366, height=900)); g = await c.new_page(); errs = []; sizes = []
        g.on("pageerror", lambda e: errs.append("page: " + str(e)[:200])); g.on("console", lambda m: errs.append("console: " + m.text[:200]) if m.type == "error" else None)
        t = time.time(); await g.goto(U + "/signup"); await g.get_by_label("DISPLAY NAME").fill("Browser User"); await g.get_by_label("USERNAME").fill("browser_user"); await g.get_by_label("PASSWORD").first.fill("e2e-throwaway-1")
        await g.locator("form button[type=submit], form button").last.click(); await g.wait_for_url("**/problems"); await g.wait_for_selector("text=3Sum"); check("Sign up in the browser leads to the problem list", True, f"{time.time()-t:.1f} s"); n = await g.get_by_text("▶ ANIMATED").count(); check("7 problems are marked as animated", n == 7, n); await g.screenshot(path=".e2e/out/1-problems.png")
        steps = 0; missing = []
        for s in P:
            await g.goto(f"{U}/problem/dsa-{s}"); await g.get_by_text("SHOW SOLUTION").click(); await g.wait_for_selector("text=IDEA"); cs = g.locator('section[aria-label="Animation"] > div').first.locator("button"); nx = g.get_by_label("Next step")
            for k in range(await cs.count()):
                await cs.nth(k).click(); steps += 1
                while await nx.is_enabled(): await nx.click(); steps += 1
            for l in ("JAVA", "PYTHON", "C++"): await g.get_by_role("button", name=l, exact=True).click()
        check("Every step of all 7 solutions can be shown", steps == 189, f"{steps} steps"); check("No errors in the browser so far", not errs, errs[:4]); errs.clear()
        for s in ("container-with-most-water",):
            await g.goto(f"{U}/problem/dsa-{s}"); await g.wait_for_selector(".monaco-editor textarea, .monaco-editor .native-edit-context", state="attached", timeout=60000)
            src = json.load(open(f"client/src/explanations/dsa-{s}.json"))["code"]["cpp"]["source"]
            async def put(code): await g.evaluate("c=>window.monaco.editor.getModels()[0].setValue(c)", code)
            for name, code, want in (("Correct code shows ACCEPTED", src, "ACCEPTED — All"), ("Wrong code shows the failing sample", '#include <cstdio>\nint main(){puts("0");}', "WRONG ANSWER"), ("Broken code shows the compiler message", "int main( {", "COMPILATION ERROR")):
                await put(code); t = time.time(); await g.get_by_role("button", name="SUBMIT", exact=True).click(); 
                try: await g.wait_for_selector(f"text={want}", timeout=90000); good = True
                except Exception: good = False
                check(name, good, f"{time.time()-t:.1f} s"); await g.screenshot(path=f".e2e/out/2-{want.split()[0].lower()}.png"); await g.keyboard.press("Escape"); await g.wait_for_timeout(400)
            await put(src); await g.get_by_text("SHOW SOLUTION").click(); await g.wait_for_selector("text=IDEA"); await g.get_by_text("BACK TO PROBLEM").click(); check("Opening the solution keeps the user's code", await g.evaluate("window.monaco.editor.getModels()[0].getValue()") == src)
            await g.get_by_text("SHOW SOLUTION").click(); [await g.get_by_label("Next step").click() for _ in range(3)]; await g.wait_for_timeout(500); await g.screenshot(path=".e2e/out/3-solution.png")
        await g.goto(U + "/leaderboard"); await g.wait_for_selector("text=alice"); await g.screenshot(path=".e2e/out/4-leaderboard.png"); check("Leaderboard shows users", True); check("No errors while submitting", not errs, errs[:4]); errs.clear()
        st = await c.storage_state(); m = await b.new_context(ignore_https_errors=True, storage_state=st, viewport=dict(width=390, height=844), device_scale_factor=2, is_mobile=True, has_touch=True); h = await m.new_page()
        for path in ("/problems", "/problem/dsa-3sum", "/leaderboard"):
            await h.goto(U + path); await h.wait_for_timeout(2500); w = await h.evaluate("document.documentElement.scrollWidth"); check(f"{path} fits a phone", w <= 390, w)
        await h.goto(U + "/problem/dsa-3sum"); await h.wait_for_timeout(3000); await h.screenshot(path=".e2e/out/5-phone.png", full_page=True); e = await h.evaluate("(()=>{const e=document.querySelector('.monaco-editor');const r=e?.getBoundingClientRect();return r?[Math.round(r.width),Math.round(r.height),Math.round(r.top+scrollY),document.documentElement.scrollHeight]:null})()"); print("INFO  editor on a phone [width, height, top, page height]:", e)
        await g.get_by_text("logout").click(); await g.wait_for_timeout(800); await g.goto(U + "/problems"); await g.wait_for_timeout(1000); check("After logout the problems need a login", "/login" in g.url or "/problems" not in g.url, g.url); await b.close(); print(f"\nTOTAL {ok} passed, {bad} failed")
asyncio.run(main())
