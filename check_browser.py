"""Optional browser check. Start the local server before running this script."""
import os

from playwright.sync_api import expect, sync_playwright


def check(page):
    page.goto("http://127.0.0.1:8000/")
    title = page.get_by_label("Issue title", exact=True)
    result = page.locator("output")
    submit = page.get_by_role("button", name="Suggest a label")
    page.get_by_role("button", name="New feature").click()
    expect(title).to_have_value("Add support for custom headers")
    submit.click()
    expect(result).to_contain_text("Feature request", timeout=30000)
    expect(result).to_contain_text("73.73%")
    expect(result).to_contain_text("support, add, headers")
    page.get_by_role("button", name="Short title").click()
    expect(result).to_be_empty()
    submit.click()
    expect(result).to_contain_text("Human review needed")
    expect(result).to_contain_text("40.84%")
    title.fill("[Bug]")
    submit.click()
    expect(result).to_contain_text("No words matched")
    expect(result.locator("meter")).to_have_count(0)
    title.fill("   ")
    submit.click()
    expect(title).to_have_attribute("aria-invalid", "true")
    page.get_by_role("button", name="Reset").click()
    expect(title).to_have_value("")
    expect(title).to_be_focused()
    expect(result).to_be_empty()
    expect(page.locator("#count")).to_have_text("0 / 500")
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")


if __name__ == "__main__":
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
        for width in [1280, 375]:
            tab = browser.new_page(viewport={"width": width, "height": 800})
            check(tab)
            tab.close()
            print(f"Passed at {width}px")
        browser.close()
