from playwright.sync_api import sync_playwright
import os

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    for w, h in [(1366, 850), (390, 844)]:
        t = b.new_page(viewport=dict(width=w, height=h))
        t.set_default_timeout(3000)
        errors = []
        t.on("pageerror", lambda error: errors.append(error))
        base = "http://127.0.0.1:8091/"
        t.goto(base)
        t.wait_for_selector("[data-price]:not(:empty)")

        def shot(n):
            assert t.evaluate("document.body.scrollWidth<=innerWidth")
            path = f"docs/{n}{w}.png"
            t.screenshot(path=path)

        shot("home")
        if w < 600:
            t.click("#menu")
            t.click("nav a")
            t.goto(base)
        t.click("#launch")
        t.click(".choices button:first-child")
        t.wait_for_selector(".msg button")
        t.click("[aria-label=Helpful]")
        t.wait_for_selector("text=Feedback saved.")
        shot("chat")
        t.click("#close")
        t.click("#launch")
        t.click("text=Expand")
        t.wait_for_selector(".msg button")
        t.fill("input", "What is hosting?")
        t.press("input", "Enter")
        t.wait_for_selector("text=Hosting stores")
        t.click("#clear")
        assert t.locator(".msg").count() == 1
        t.goto(base + "admin.html")
        t.fill("input", os.environ["ADMIN_TOKEN"])
        t.press("input", "Enter")
        t.wait_for_selector(".metrics")
        assert t.locator(".metrics b").count() == 8
        t.fill("input", "")
        shot("admin")
        assert not errors
        print(w, "passed")
