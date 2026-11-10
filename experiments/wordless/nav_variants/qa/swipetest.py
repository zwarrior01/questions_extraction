"""swipetest.py <nav> <problem>: real touch swipes (CDP synthesizeScrollGesture) on an emulated phone."""
import sys, asyncio
from playwright.async_api import async_playwright
SP = "/tmp/claude-1001/-home-san-projects-questions-extraction/3530a779-44e6-49e7-9696-53edddbee082/scratchpad"
nav, pid = sys.argv[1], sys.argv[2]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(**p.devices["Pixel 7"])
        pg = await ctx.new_page(); cdp = await ctx.new_cdp_session(pg)
        await pg.goto(f"file://{SP}/wsp/compare/{nav}.html#{pid}"); await pg.wait_for_timeout(2200)
        st = lambda: pg.evaluate("[W.k, W.P.steps.length, Math.round(scrollY), !!W.busy]")
        vw = await pg.evaluate("[innerWidth, innerHeight]"); print("viewport", vw, "start", await st())
        async def swipe(x, y, dx, dy, n=8):
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
            for k in range(1, n + 1):
                await cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x + dx * k / n, "y": y + dy * k / n}]})
                await asyncio.sleep(0.012)
            await cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        out = []
        for i in range(1, 30):
            if nav == "tap": await swipe(vw[0] * 0.8, vw[1] * 0.88, -170, 0)    # a sideways swipe to the left
            else: await swipe(vw[0] / 2, vw[1] * 0.75, 0, -260)                # a normal upward flick
            await pg.wait_for_timeout(1600)
            s = await st(); out.append(f"{s[0]}@{s[2]}")
            if i == 4: await pg.screenshot(path=f"{SP}/swipe_{nav}_4.png")
            if s[0] == s[1] - 1 and not s[3]: break
        print("k@scrollY:", " ".join(out))
        await pg.screenshot(path=f"{SP}/swipe_{nav}_end.png")
        await b.close()
asyncio.run(main())
