"""Regression coverage for source/checklist integrity, install fallback and contrast."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE=os.environ.get("FORMREADY_URL","http://127.0.0.1:4175/")
with sync_playwright() as p:
    opts={"headless":True,"args":["--no-sandbox","--disable-dev-shm-usage","--disable-gpu"]}
    if os.environ.get("CHROMIUM_PATH"): opts["executable_path"]=os.environ["CHROMIUM_PATH"]
    browser=p.chromium.launch(**opts)
    ctx=browser.new_context(viewport={"width":1280,"height":880},accept_downloads=True)
    ctx.add_init_script("window.addEventListener('beforeinstallprompt', e => {e.preventDefault();e.stopImmediatePropagation();}, true);")
    pg=ctx.new_page(); errors=[]
    pg.on("pageerror",lambda e:errors.append(str(e)))
    pg.goto(BASE)
    assert pg.locator("#filter").is_disabled()
    pg.locator("#demo").click()
    original=pg.locator("#requirements").input_value()
    assert pg.locator(".row").count()==7
    pg.locator("#value-4").fill("A carefully written draft remains here when the source changes.")
    old_draft=pg.locator("#value-4").input_value()
    new_source="Email address required\nPortfolio URL required"
    pg.locator("#requirements").fill(new_source)
    assert pg.locator("#sourceMismatch").is_visible()
    assert pg.locator("#checklistMismatch").is_visible()
    assert "Earlier checklist" in pg.locator("#headline").inner_text()
    assert pg.locator("#download").is_disabled()
    assert pg.locator("#filter").is_disabled()
    assert pg.locator("#includeLabels").is_disabled()
    assert pg.locator("#value-4").is_disabled()
    assert pg.locator("#status-4").is_disabled()
    pg.locator("#build").click()
    assert pg.locator("#replaceDialog").is_visible()
    assert pg.locator("#cancelReplace").evaluate("el=>el===document.activeElement")
    pg.locator("#cancelReplace").click()
    assert not pg.locator("#replaceDialog").is_visible()
    assert pg.locator("#requirements").input_value()==new_source
    assert pg.locator("#lineCount").inner_text()=="2 lines"
    assert pg.locator(".row").count()==7
    assert pg.locator("#value-4").input_value()==old_draft
    assert pg.locator("#download").is_disabled()
    pg.locator("#build").click()
    pg.keyboard.press("Escape")
    assert not pg.locator("#replaceDialog").is_visible()
    assert pg.locator("#requirements").input_value()==new_source
    assert pg.locator("#download").is_disabled()
    pg.locator("#restoreSource").click()
    assert pg.locator("#requirements").input_value()==original
    assert pg.locator("#download").is_enabled()
    assert pg.locator("#value-4").is_enabled()
    assert pg.locator("#value-4").input_value()==old_draft
    assert not pg.locator("#checklistMismatch").is_visible()
    with pg.expect_download() as d: pg.locator("#download").click()
    assert "Draft values omitted" in Path(d.value.path()).read_text()
    assert old_draft not in Path(d.value.path()).read_text()
    pg.locator("#requirements").fill(new_source)
    pg.locator("#build").click()
    pg.locator("#confirmReplace").click()
    assert pg.locator(".row").count()==2
    assert pg.locator("#download").is_enabled()
    assert pg.locator("#requirements").input_value()==new_source
    assert not pg.locator("#sourceMismatch").is_visible()
    pg.locator("#demo").click()
    pg.locator("#confirmReplace").click()
    # Contrast is computed from browser-rendered styles, not source literals.
    contrast=pg.evaluate(r"""() => {
      function rgba(s) { return s.match(/[\d.]+/g).map(Number).slice(0,3); }
      function lum(rgb){return rgb.map(v=>{v/=255;return v<=0.04045?v/12.92:Math.pow((v+0.055)/1.055,2.4)}).reduce((n,v,i)=>n+v*[.2126,.7152,.0722][i],0)}
      const selectors=['.eyebrow.muted','#summaryText','.ring small','.row-number','.brand small','.source-meta','footer'];
      return selectors.map(s=>{const el=document.querySelector(s),fg=lum(rgba(getComputedStyle(el).color));let a=el;while(a&&getComputedStyle(a).backgroundColor==='rgba(0, 0, 0, 0)')a=a.parentElement;const bg=lum(rgba(getComputedStyle(a).backgroundColor));return [s,(Math.max(fg,bg)+.05)/(Math.min(fg,bg)+.05)]})
    }""")
    assert all(ratio>=4.5 for _,ratio in contrast),contrast
    print("CONTRAST:",contrast)
    if os.environ.get("AXE_PATH"):
        pg.add_script_tag(path=os.environ["AXE_PATH"])
        violations=pg.evaluate("()=>axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}}).then(r=>r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)})))")
        assert not violations,violations
        print("AXE DESKTOP: zero WCAG A/AA violations")
    pg.locator("#install").click()
    assert pg.locator("#installDialog").is_visible()
    assert "iPhone/iPad" in pg.locator("#installDialog").inner_text()
    pg.locator("#doneInstall").click()
    pg.set_viewport_size({"width":390,"height":844})
    pg.locator("#menu").click()
    pg.locator("#mobileInstall").click()
    assert pg.locator("#installDialog").is_visible()
    pg.keyboard.press("Escape")
    assert not pg.locator("#installDialog").is_visible()
    assert pg.evaluate("document.documentElement.scrollWidth <= innerWidth")
    if os.environ.get("AXE_PATH"):
        violations=pg.evaluate("()=>axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}}).then(r=>r.violations.map(v=>({id:v.id,nodes:v.nodes.map(n=>n.target)})))")
        assert not violations,violations
        print("AXE MOBILE: zero WCAG A/AA violations")
    assert not errors,errors
    print("PASS: 7→2 cancel/Escape, dirty review/export lock, restore draft, replace, download privacy, 7 computed contrast checks, desktop/mobile install fallback, 390px layout; no page errors.")
    browser.close()
