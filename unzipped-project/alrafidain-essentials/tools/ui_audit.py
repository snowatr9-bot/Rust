"""Open every interface section in both languages in Chromium; report script errors, HTTP errors and error notices."""
import asyncio, io, json, os, subprocess, sys, tempfile, time, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tests")]
import ui_smoke as U
from PIL import Image
from conftest import synth_scene
from playwright.async_api import async_playwright


async def main():
    d = tempfile.mkdtemp()
    srv = subprocess.Popen([sys.executable, "-m", "snowfx", "serve", "--data", d, "--port", str(U.PORT)], cwd=ROOT,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(60):
            try: urllib.request.urlopen(U.B + "/api/status"); break
            except Exception: time.sleep(0.3)
        U.call("/setup", {"username": "admin1", "password": "a-long-password-1"})
        tok = U.call("/login", {"username": "admin1", "password": "a-long-password-1"})["token"]
        inv = U.call("/investigations", {"case_number": "A-1", "title": "audit"}, tok)["id"]
        buf = io.BytesIO(); Image.fromarray(synth_scene(512, 384, 9)).save(buf, "PNG")
        body, ct = U.multipart({"investigation_id": inv, "notes": ""}, "a.png", buf.getvalue())
        eid = U.call("/evidence/upload", None, tok, body, ct)["id"]
        src = open(os.path.join(ROOT, "web/js/main.js"), encoding="utf-8").read()
        src = src[src.index("const SECTIONS"):src.index("\n];", src.index("const SECTIONS"))]
        import re
        routes = []
        for block in re.split(r'\n\s*(?=\[")', src)[1:]:
            ids = re.findall(r'\["([a-z0-9_-]+)",', block)
            routes += [f"{ids[0]}/{t}" for t in ids[1:]]
        bad = []
        async with async_playwright() as p:
            b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1180, "height": 820})
            pg.on("pageerror", lambda e: bad.append((pg.url.split("#")[-1], "script", str(e)[:120])))
            pg.on("response", lambda r: r.status >= 400 and bad.append((pg.url.split("#")[-1], r.status, r.url.split("/api")[-1])))
            await pg.goto(U.B + "/"); await pg.wait_for_selector(".login")
            await pg.fill("input[aria-label=Username]", "admin1"); await pg.fill("input[aria-label=Password]", "a-long-password-1")
            await pg.keyboard.press("Enter"); await pg.locator(".login").wait_for(state="detached", timeout=8000)
            for lang in ("ar", "en"):
                await pg.evaluate(f"localStorage.setItem('alrafidain_prefs', JSON.stringify({{lang:'{lang}',mode:'advanced'}}))")
                await pg.goto(f"{U.B}/#{routes[0]}"); await pg.reload(); await pg.wait_for_timeout(900)
                label = await pg.locator("#guide-link").inner_text()
                if label != ("Guide" if lang == "en" else "الدليل"):
                    bad.append(("guide button", lang, label))
                await pg.locator("#guide-link").click(); await pg.wait_for_load_state()
                if await pg.locator("html").get_attribute("lang") != lang:
                    bad.append(("guide page", lang, pg.url))
                await pg.goto(U.B + "/")
                for r in routes:
                    await pg.goto(f"{U.B}/#{r}"); await pg.reload(); await pg.wait_for_timeout(700)
                    for t in await pg.locator(".notice[role=alert]").all_inner_texts():
                        bad.append((r, "notice", t[:120]))
                    if lang == "ar" and r == "history/facts":
                        sel = pg.locator("select").last
                        await sel.select_option(str(eid)); await pg.wait_for_selector("[data-categories] table", timeout=8000)
                        await pg.screenshot(path="/tmp/cats.png" if os.name != "nt" else "cats.png")
            await b.close()
        print("routes", len(routes), "problems", len(bad))
        for x in sorted(set(map(str, bad))): print(x)
    finally:
        srv.terminate(); srv.wait()


asyncio.run(main())
