"""navtest.py <nav> <problem> [w h] : drive the player the way a person would and report what happens."""
import sys, asyncio, json
from playwright.async_api import async_playwright
SP = "/tmp/claude-1001/-home-san-projects-questions-extraction/3530a779-44e6-49e7-9696-53edddbee082/scratchpad"
nav, pid = sys.argv[1], sys.argv[2]
w, h = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (390, 844)
tag = f"{nav}_{pid}_{w}"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, has_touch=(w < 800), is_mobile=False)
        pg = await ctx.new_page()
        await pg.goto(f"file://{SP}/wsp/compare/{nav}.html#{pid}"); await pg.wait_for_timeout(2200)
        st = lambda: pg.evaluate("[W.k, W.P.steps.length, Math.round(scrollY), !!W.busy, Math.round(W.boardBox.getBoundingClientRect().height), Math.round(W.boardBox.getBoundingClientRect().top)]")
        print("start", await st()); await pg.screenshot(path=f"{SP}/{tag}_0.png")
        log = []
        for i in range(1, 60):
            if nav == "tap": await pg.mouse.click(w * 0.6, h * 0.8)
            else: await pg.mouse.move(w / 2, h * 0.7); await pg.mouse.wheel(0, 100)
            await pg.wait_for_timeout(1700)
            s = await st(); log.append(s[:4])
            if i in (3, 7): await pg.screenshot(path=f"{SP}/{tag}_{i}.png")
            if s[0] == s[1] - 1 and not s[3]: break
        print("steps", " ".join(f"{a}" for a, *_ in log))
        print("end", await st()); await pg.screenshot(path=f"{SP}/{tag}_end.png")
        if nav == "tap": await pg.keyboard.press("ArrowLeft"); await pg.keyboard.press("ArrowLeft")
        else: await pg.mouse.wheel(0, -100); await pg.wait_for_timeout(900); await pg.mouse.wheel(0, -100)
        await pg.wait_for_timeout(1500)
        print("back", await st()); await pg.screenshot(path=f"{SP}/{tag}_back.png")
        await b.close()
asyncio.run(main())
