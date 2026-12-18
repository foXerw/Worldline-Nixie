"""Optional offline page test. Needs Playwright and Chromium."""
from pathlib import Path
from shutil import which
from playwright.sync_api import sync_playwright

with sync_playwright() as api:
    browser=api.chromium.launch(executable_path=which('chromium'))
    page=browser.new_page()
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content((Path(__file__).resolve().parents[1]/'hardware/driver/study/lab.html').read_text(encoding='utf-8'))
    for width in (320,390,810,1280):
        page.set_viewport_size({'width':width,'height':900})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    for digit in range(10):
        page.locator('#keypad button').nth(digit).click()
        assert page.inner_text('#caption').endswith('D'+str(digit or 10))
    def slide(name,v):
        page.locator('#'+name).evaluate("(s,v)=>{s.value=v;s.dispatchEvent(new Event('input'))}",v)
    slide('err',220)
    assert '30 µA' in page.inner_text('#status')
    page.click('#point')
    assert page.inner_text('#caption').endswith('D11')
    assert page.is_hidden('#keypad') and '超出' in page.inner_text('#status')
    slide('err',100)
    slide('leak',100)
    assert '边界' in page.inner_text('#status')
    slide('leak',120)
    assert '0.280' in page.inner_text('#range') and '超出' in page.inner_text('#status')
    page.click('#num')
    assert '30 µA' in page.inner_text('#status')
    page.click('#reset')
    assert '150 µA' in page.inner_text('#status')
    assert not errors,errors
    browser.close()
    print('PASS: offline V1 / V2 display, all ten digits, margins, reset, four viewport widths')
