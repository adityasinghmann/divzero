import asyncio, json, time, subprocess
from playwright.async_api import async_playwright
U = "https://localhost"; src = json.load(open("client/src/explanations/dsa-container-with-most-water.json"))["code"]["cpp"]["source"]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ids = []
        for run in range(5):
            c = await b.new_context(ignore_https_errors=True, viewport=dict(width=1366, height=900)); g = await c.new_page(); z = [0]; ev = []
            def note(s): ev.append(f"{time.time()-z[0]:.2f} {s}")
            g.on("request", lambda r: note("> " + r.method + " " + r.url.split("/api")[-1][:60]) if "/api/" in r.url and z[0] else None)
            g.on("response", lambda r: note(f"< {r.status} " + r.url.split("/api")[-1][:60]) if "/api/" in r.url and z[0] else None)
            await g.goto(U + "/signup"); await g.get_by_label("DISPLAY NAME").fill("B"); await g.get_by_label("USERNAME").fill(f"first{run}"); await g.get_by_label("PASSWORD").first.fill("e2e-throwaway-1"); await g.locator("form button").last.click(); await g.wait_for_url("**/problems")
            await g.goto(U + "/problem/dsa-container-with-most-water"); await g.wait_for_selector(".monaco-editor", timeout=60000)
            for n in range(3):
                await g.evaluate("c=>window.monaco.editor.getModels()[0].setValue(c)", src); ev.clear(); z[0] = time.time()
                await g.get_by_role("button", name="SUBMIT", exact=True).click(); clicked = time.time() - z[0]; await g.wait_for_selector("text=ACCEPTED — All", timeout=60000); done = time.time() - z[0]; z[0] = 0
                print(f"visit {run+1} submission {n+1}: click {clicked:.2f} s, ACCEPTED shown {done:.2f} s"); [print("     ", e) for e in ev] if n == 0 or done > 2 else None
                await g.keyboard.press("Escape"); await g.wait_for_timeout(500)
            await c.close()
        await b.close()
asyncio.run(main())
