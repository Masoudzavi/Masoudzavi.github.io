from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
QA = Path("/tmp/portfolio-qa")
QA.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (390, 768, 1440):
        page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto((ROOT/"index.html").as_uri())
        assert page.title() == "Masoud Esmaeili | Robotics & Mechatronics Engineer"
        assert page.locator("h1").count() == 1
        assert page.locator("article").evaluate_all("(els) => els.map(e=>e.dataset.projectOrder)") == ["3", "2", "1"]
        assert page.locator("article.latest").count() == 1
        assert page.locator("article.latest").get_attribute("data-project-order") == "3"
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth"), f"Overflow at {width}px"
        for image in page.locator("article img").all():
            image.scroll_into_view_if_needed()
            image.evaluate("(e) => e.decode()")
            assert image.evaluate("(e)=>e.complete && e.naturalWidth>0 && Boolean(e.alt)")
        for href in ["#projects", "#research", "#contact"]:
            page.locator(f'nav a[href="{href}"]').click()
            assert page.evaluate("location.hash") == href
        page.goto((ROOT/"index.html").as_uri())
        page.keyboard.press("Tab")
        assert page.evaluate("document.activeElement.textContent.trim()") == "Skip to content"
        page.keyboard.press("Enter")
        assert page.evaluate("location.hash") == "#main"
        page.evaluate("window.scrollTo(0,0)")
        page.screenshot(path=str(QA/f"portfolio-{width}.png"),full_page=True)
        assert not errors, errors
        print(f"PASS {width}px: responsive layout, images, newest-first order, section navigation, keyboard skip, JS errors")
        page.close()
    browser.close()
