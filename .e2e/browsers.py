import asyncio, json, time, urllib.request
from playwright.async_api import async_playwright
U = "https://localhost"; ok = bad = 0; ex = json.load(open("client/src/explanations/dsa-container-with-most-water.json"))["code"]; AXE = open("node_modules/axe-core/axe.min.js").read()
def check(n, c, i=""):
    global ok, bad; ok += bool(c); bad += not c; print(("PASS " if c else "FAIL ") + n + (f"  [{i}]" if i != "" else ""), flush=True)
async def main():
    async with async_playwright() as p:
        for name, eng, dev in (("Firefox", p.firefox, dict(viewport=dict(width=1366, height=900))), ("Safari engine, desktop", p.webkit, dict(viewport=dict(width=1366, height=900))), ("iPhone (Safari engine)", p.webkit, p.devices["iPhone 15"]), ("Android phone", p.chromium, p.devices["Pixel 7"]), ("Chrome, small laptop", p.chromium, dict(viewport=dict(width=1024, height=640)))):
            b = await eng.launch(); c = await b.new_context(ignore_https_errors=True, **dev); await c.add_init_script("window.MonacoEnvironment={globalAPI:true}"); g = await c.new_page(); errs = []; g.on("pageerror", lambda e: errs.append(str(e)[:160])); g.on("requestfailed", lambda q: print("    request failed:", q.url[:140], q.failure)); outside = set(); g.on("request", lambda q: outside.add(q.url[:80]) if q.url.startswith("http") and "//localhost" not in q.url else None); g.on("dialog", lambda d: errs.append("DIALOG " + d.message)); touch = dev.get("has_touch"); tag = "".join(x for x in name if x.isalnum())
            try:
                await g.goto(U + "/signup"); await g.get_by_label("DISPLAY NAME").fill("<img src=x onerror=alert(1)>"); await g.get_by_label("USERNAME").fill("br_" + tag[:20]); await g.get_by_label("PASSWORD").first.fill("e2e-throwaway-1"); await g.locator("form button").last.click(); await g.wait_for_url("**/problems"); await g.wait_for_selector("text=3Sum")
                await g.goto(U + "/problem/dsa-container-with-most-water"); await g.get_by_text("SHOW SOLUTION").click(); await g.wait_for_selector("text=IDEA"); nx = g.get_by_label("Next step"); n = 1
                while await nx.is_enabled(): await nx.click(); n += 1
                await g.get_by_text("left++;").first.click(); check(f"{name}: animation works to the end", n > 10, n); await g.get_by_text("BACK TO PROBLEM").click()
                await g.wait_for_selector(".monaco-editor .view-lines", timeout=60000); ed = g.locator(".monaco-editor").first; box = await ed.bounding_box()
                await g.get_by_role("group", name="Editor language").get_by_role("button", name="PYTHON").click(); await g.wait_for_timeout(900); vl = g.locator(".monaco-editor .view-lines").first; await vl.scroll_into_view_if_needed(); await vl.click(); await g.wait_for_timeout(300)
                mod = "Meta" if "Safari" in name else "Control"; await g.keyboard.press(mod + "+A"); await g.keyboard.press("Delete"); await g.keyboard.type("print(12345)"); v = await g.evaluate("window.monaco.editor.getEditors()[0].getValue()"); check(f"{name}: code can be typed", v.endswith("print(12345)"), repr(v)[:120]); await g.screenshot(path=f".e2e/out/{tag}-editor.png")
                await g.evaluate("c=>window.monaco.editor.getEditors()[0].getModel().setValue(c)", ex["python"]["source"]); await g.get_by_role("button", name="SUBMIT", exact=True).click(); await g.wait_for_selector("text=ACCEPTED — All", timeout=60000); check(f"{name}: a submission is judged and shown live", True); await g.screenshot(path=f".e2e/out/{tag}-verdict.png"); await g.get_by_text("CLOSE").first.click()
                w = await g.evaluate("[document.documentElement.scrollWidth, innerWidth]"); check(f"{name}: page fits, editor {round(box['width'])}x{round(box['height'])}", w[0] <= w[1] and box["height"] > 380, w); await g.goto(U + "/leaderboard"); await g.wait_for_timeout(1200); check(f"{name}: a hostile display name is only text, no script errors", not errs, errs[:3]); check(f"{name}: nothing is loaded from other sites", not outside, sorted(outside)[:3])
                if name in ("Android phone", "Chrome, small laptop"):
                    tot = {}
                    for path in ("/login", "/signup", "/", "/problems", "/problem/dsa-container-with-most-water", "/leaderboard"):
                        q = g
                        if path in ("/login", "/signup"): cc = await b.new_context(ignore_https_errors=True, **dev); await cc.add_init_script("window.MonacoEnvironment={globalAPI:true}"); q = await cc.new_page()
                        await q.goto(U + path); await q.wait_for_timeout(1500)
                        if "problem/" in path: await q.get_by_text("SHOW SOLUTION").click(); await q.wait_for_selector("text=IDEA")
                        await q.mouse.move(0, 0); await q.wait_for_timeout(500); await q.evaluate(AXE); r = await q.evaluate("axe.run({exclude:[['.monaco-editor']]},{runOnly:['wcag2a','wcag2aa']}).then(r=>r.violations.map(v=>[v.id,v.impact,v.nodes.length,v.nodes[0].html.slice(0,110),(v.nodes[0].any[0]||{}).message||'']))")
                        for x in r: tot.setdefault(x[0], [x[1], 0, [], x[3], x[4]]); tot[x[0]][1] += x[2]; tot[x[0]][2].append(path)
                    check(f"{name}: no accessibility violations (WCAG A and AA)", not tot, f"{len(tot)} kinds"); [print("     ", k, v[0], f"{v[1]} places", v[2], v[3], "|", v[4][:140]) for k, v in tot.items()]
            except Exception as e: check(f"{name}: completed", False, str(e)[:400]); await g.screenshot(path=f".e2e/out/{tag}-failed.png")
            await b.close()
    print(f"BROWSERS TOTAL {ok} passed, {bad} failed")
asyncio.run(main())
