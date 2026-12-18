"""Optional browser checks. Use Playwright with Chromium. No physical board needed."""
from pathlib import Path
import shutil
from playwright.sync_api import expect, sync_playwright


def test_page(page):
    page.set_default_timeout(6000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda req: errors.append(req.url))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    file = Path(__file__).resolve().parents[1] / "docs/practice/lab.html"
    page.set_content(file.read_text(encoding="utf-8"))
    serial = page.locator("#serial")
    for value in ["0.571024", "0.337187", "1.048596"]:
        page.click("#jump")
        expect(page.locator("#jump")).to_be_disabled()
        expect(serial).to_have_text(value)

    page.fill("#reading", "999.14")
    page.click("#send")
    expect(page.locator("#formHint")).to_have_class("bad")
    expect(serial).to_have_text("1.048596")
    page.fill("#reading", "0.012345")
    page.click("#send")
    expect(serial).to_have_text("0.012345")
    page.click("#test")
    expect(page.locator("#live")).to_have_text("TEST")
    expect(page.locator("#face")).to_have_attribute("aria-label", "1.234567", timeout=12000)
    expect(serial).to_have_text("0.012345")
    page.click("#jump")
    expect(serial).to_have_text("1.048596")
    print("PASS  presets, custom input and self-test")

    for width in [1280, 840, 390, 320]:
        page.set_viewport_size({"width": width, "height": 900})
        page.click("#reset")
        expect(page.locator("#jump")).to_be_disabled()
        page.click("#check")
        expect(page.locator("#guide")).to_contain_text("没接")
        page.click("#left0")
        page.click("#right1")
        page.click("#check")
        expect(page.locator("#guide")).to_contain_text("保持断电")
        expect(page.locator("#live")).to_have_text("OFF")
        for i in range(4):
            page.click(f"#left{i}")
            page.click(f"#right{i}")
        expect(page.locator("#leads path")).to_have_count(8)
        page.click("#check")
        expect(page.locator("#guide")).to_contain_text("接线通过")
        expect(serial).to_have_text("1.048596")
        page.click("#reset")
        page.click("#left2")
        page.click("#right3")
        page.click("#check")
        expect(page.locator("#guide")).to_contain_text("IO22 应接 SCL")
        page.click("#reset")
        expect(page.locator("#jump")).to_be_enabled()
        if not page.evaluate("document.documentElement.scrollWidth <= innerWidth"):
            raise RuntimeError(f"Horizontal overflow at {width}px")
        print(f"PASS  wiring, corrections and fit at {width}px")
    if errors:
        raise RuntimeError(errors)


if __name__ == "__main__":
    with sync_playwright() as browser_api:
        browser = browser_api.chromium.launch(executable_path=shutil.which("chromium"))
        try:
            test_page(browser.new_page())
        finally:
            browser.close()
