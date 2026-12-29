import asyncio, json, time
from playwright.async_api import async_playwright
P = "valid-palindrome two-sum-in-a-sorted-array 3sum container-with-most-water trapping-rain-water move-zeroes sort-colors".split()
U = "https://localhost"; ok = bad = 0
def check(n, c, i=""):
    global ok, bad; ok += bool(c); bad += not c; print(("PASS " if c else "FAIL ") + n + (f"  [{i}]" if i != "" else ""), flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); c = await b.new_context(ignore_https_errors=True, viewport=dict(width=1366, height=900)); await c.add_init_script("window.MonacoEnvironment={globalAPI:true}"); g = await c.new_page(); errs = []; sizes = []
        g.on("pageerror", lambda e: errs.append("page: " + str(e)[:200])); g.on("console", lambda m: errs.append("console: " + m.text[:200]) if m.type == "error" else None)
        t = time.time(); await g.goto(U + "/signup"); await g.get_by_label("DISPLAY NAME").fill("Browser User"); await g.get_by_label("USERNAME").fill("browser_user"); await g.get_by_label("PASSWORD").first.fill("e2e-throwaway-1")
        await g.locator("form button[type=submit], form button").last.click(); await g.wait_for_url("**/problems"); await g.wait_for_selector("text=3Sum"); check("Sign up in the browser leads to the problem list", True, f"{time.time()-t:.1f} s"); n = await g.get_by_text("▶ ANIMATED").count(); check("All 192 problems are marked as animated", n == 192, n); await g.screenshot(path=".e2e/out/1-problems.png")
        steps = 0; missing = []
        for s in P:
            await g.goto(f"{U}/problem/dsa-{s}"); await g.get_by_text("SHOW SOLUTION").click(); await g.wait_for_selector("text=IDEA"); cs = g.locator('section[aria-label="Animation"] > div').first.locator("button"); nx = g.get_by_label("Next step")
            for k in range(await cs.count()):
                await cs.nth(k).click(); steps += 1
                while await nx.is_enabled(): await nx.click(); steps += 1
            for l in ("JAVA", "PYTHON", "C++"): await g.get_by_role("region", name="Code").get_by_role("button", name=l, exact=True).click()
        check("Every step of the 7 Two Pointers solutions can be shown", steps == 189, f"{steps} steps"); check("No errors in the browser so far", not errs, errs[:4]); errs.clear()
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
            ed = g.locator(".monaco-editor").first
            ex = json.load(open(f"client/src/explanations/dsa-{s}.json"))["code"]
            for lab, lang in (("JAVA", "java"), ("PYTHON", "python")):
                await g.get_by_text("BACK TO PROBLEM").click() if await g.get_by_text("BACK TO PROBLEM").count() else None
                await g.get_by_role("group", name="Editor language").get_by_role("button", name=lab, exact=True).click(); await g.wait_for_timeout(700)
                m = await g.evaluate("(()=>{const e=window.monaco.editor.getEditors()[0].getModel();return [e.getLanguageId(),e.getValue().slice(0,40)]})()"); check(f"{lab} opens its own starter code with its own highlighting", m[0] == lang, m)
                await g.evaluate("c=>window.monaco.editor.getEditors()[0].getModel().setValue(c)", ex[lang]["source"]); await g.get_by_role("button", name="SUBMIT", exact=True).click()
                try: await g.wait_for_selector("text=ACCEPTED — All", timeout=60000); good = True
                except Exception: good = False
                check(f"{lab} written in the browser is accepted", good); await g.screenshot(path=f".e2e/out/2-{lang}.png"); await g.keyboard.press("Escape"); await g.wait_for_timeout(400)
            await g.get_by_role("group", name="Editor language").get_by_role("button", name="C++", exact=True).click(); await g.wait_for_timeout(400); check("Switching languages keeps the code of each", await g.evaluate("window.monaco.editor.getEditors()[0].getValue()") == src)
            hist = await g.locator("text=/JAVA ·|PYTHON ·|C\\+\\+ ·/").all_inner_texts(); check("The history on the page names the languages", any("JAVA" in x for x in hist) and any("PYTHON" in x for x in hist), len(hist)); box = await ed.bounding_box(); check("The desktop editor still fills the window", 780 < box["height"] < 860, round(box["height"]))
            await g.get_by_role("group", name="Editor language").get_by_role("button", name="PYTHON", exact=True).click(); await g.reload(); await g.wait_for_selector(".monaco-editor", timeout=60000); await g.wait_for_timeout(800); check("The language is remembered after a reload", await g.evaluate("window.monaco.editor.getEditors()[0].getModel().getLanguageId()") == "python")
        await g.goto(U + "/leaderboard"); await g.wait_for_selector("text=browser_user"); await g.screenshot(path=".e2e/out/4-leaderboard.png"); check("Leaderboard shows users", True); check("No errors while submitting", not errs, errs[:4]); errs.clear()
        st = await c.storage_state(); m = await b.new_context(ignore_https_errors=True, storage_state=st, viewport=dict(width=390, height=844), device_scale_factor=2, is_mobile=True, has_touch=True); await m.add_init_script("window.MonacoEnvironment={globalAPI:true}"); h = await m.new_page()
        for path in ("/problems", "/problem/dsa-3sum", "/leaderboard"):
            await h.goto(U + path); await h.wait_for_timeout(2500); w = await h.evaluate("document.documentElement.scrollWidth"); check(f"{path} fits a phone", w <= 390, w)
        await h.goto(U + "/problem/dsa-3sum"); await h.wait_for_timeout(3000); e = await h.evaluate("(()=>{const r=document.querySelector('.monaco-editor').getBoundingClientRect();return [Math.round(r.width),Math.round(r.height)]})()"); check("The phone has a usable editor", e[1] > 400, e)
        await h.screenshot(path=".e2e/out/5-phone.png", full_page=True)
        await h.get_by_role("group", name="Editor language").get_by_role("button", name="PYTHON", exact=True).tap(); await h.wait_for_timeout(700); await h.locator(".monaco-editor").scroll_into_view_if_needed(); await h.locator(".monaco-editor .view-lines").first.tap(); await h.keyboard.press("Control+A"); await h.keyboard.press("Delete"); await h.keyboard.type("print('typed on a phone')"); v = await h.evaluate("window.monaco.editor.getEditors()[0].getValue()"); check("Code can be typed on a phone", v == "print('typed on a phone')", v)
        await h.screenshot(path=".e2e/out/6-phone-typing.png"); await h.get_by_role("button", name="SUBMIT", exact=True).tap()
        try: await h.wait_for_selector("text=WRONG ANSWER", timeout=60000); good = True
        except Exception: good = False
        check("and submitted from it", good); await h.screenshot(path=".e2e/out/7-phone-verdict.png"); await h.keyboard.press("Escape")
        w = await h.evaluate("document.documentElement.scrollWidth"); check("The page still fits the phone", w <= 390, w)
        await g.get_by_text("logout").click(); await g.wait_for_timeout(800); await g.goto(U + "/problems"); await g.wait_for_timeout(1000); check("After logout the problems need a login", "/login" in g.url or "/problems" not in g.url, g.url); await b.close(); print(f"\nTOTAL {ok} passed, {bad} failed")
asyncio.run(main())
