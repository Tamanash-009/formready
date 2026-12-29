"""Optional Chromium browser integration suite. Requires Python Playwright + Chromium."""
import os, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE=os.environ.get("FORMREADY_URL","http://127.0.0.1:4175/")
with sync_playwright() as p:
    opts={"headless":True,"args":["--no-sandbox","--disable-dev-shm-usage","--disable-gpu"]}
    if os.environ.get("CHROMIUM_PATH"): opts["executable_path"]=os.environ["CHROMIUM_PATH"]
    browser=p.chromium.launch(**opts)
    ctx=browser.new_context(viewport={"width":1440,"height":1000},accept_downloads=True)
    page=ctx.new_page()
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(BASE)
    page.locator("#demo").click()
    assert page.locator("#ready").inner_text()=="5"
    assert page.locator("#action").inner_text()=="2"
    page.evaluate("window.scrollTo(0,0)")
    if not os.environ.get("FORMREADY_NO_SCREENSHOTS"):page.screenshot(path="docs/preview-desktop.png")
    page.locator("#value-4").fill("I build accessible practical web applications for students and help communities share software skills together.")
    assert page.locator("#action").inner_text()=="1"
    page.locator("#status-6").select_option("done")
    assert page.locator("#action").inner_text()=="0"
    assert page.locator("#percent").inner_text()=="100%"
    page.locator("#filter").click()
    assert page.locator(".row:visible").count()==0
    page.locator("#filter").click()
    with page.expect_download() as d:
        page.locator("#download").click()
    content=Path(d.value.path()).read_text()
    assert "Alex Morgan" not in content and "alex@example.edu" not in content and "Portfolio URL" not in content
    assert "7/7 completed" in content
    page.locator("#requirements").fill("1. Essay required min 50 words max 10 words\n2. Email address required")
    page.locator("#build").click()
    page.locator("#confirmReplace").click()
    assert page.locator("#row-1 .badge").text_content()=="Conflict"
    assert page.locator("#row-2 .badge").text_content()=="Missing"
    page.locator("#requirements").fill("1. Essay (required, min 3000 characters)\n2. Portfolio link not required")
    page.locator("#build").click()
    page.locator("#confirmReplace").click()
    assert page.locator("#row-1 .badge").text_content()=="Confirm"
    assert "2,000-character draft capacity" in page.locator("#row-1 .issues").inner_text()
    assert page.locator("#value-1").count()==0
    assert page.locator("#row-2 .badge").text_content()=="Optional"
    page.locator("#status-2").select_option("skip")
    assert page.locator("#row-2 .badge").text_content()=="Skipped"
    page.locator("#status-1").select_option("done")
    assert page.locator("#percent").inner_text()=="100%"
    page.wait_for_function("navigator.serviceWorker.controller !== null")
    ctx.set_offline(True)
    page.reload()
    assert page.locator("#total").inner_text()=="0"
    assert page.locator("#requirements").input_value()==""
    page.locator("#demo").click()
    assert page.locator("#action").inner_text()=="2"
    ctx.set_offline(False)
    for width in [360,375,390,768]:
        page.set_viewport_size({"width":width,"height":870})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
    page.set_viewport_size({"width":390,"height":844})
    page.evaluate("window.scrollTo(0,0)")
    if not os.environ.get("FORMREADY_NO_SCREENSHOTS"):page.screenshot(path="docs/preview-mobile.png")
    page.locator("#headline").scroll_into_view_if_needed()
    if not os.environ.get("FORMREADY_NO_SCREENSHOTS"):page.screenshot(path="docs/preview-mobile-status.png")
    page.locator("#menu").click()
    page.locator("#mobileAbout").click()
    assert page.locator("#aboutDialog").is_visible()
    page.locator("#closeGuide").click()
    assert not page.locator("#aboutDialog").is_visible()
    assert not errors, errors
    browser.close()
print("PASS: demo, validation, review, filter, real export, contradiction, offline reload + privacy, 4 mobile viewports, menu/about; no page errors.")
