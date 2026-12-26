"""Run from repository root with Chromium, Python Playwright and g++."""
import sys
version = "56" if "--v56" in sys.argv else "55"
from pathlib import Path
import subprocess, tempfile, shutil
from playwright.sync_api import sync_playwright

with tempfile.TemporaryDirectory() as d:
    binary = Path(d)/'frames'
    subprocess.run(['g++','-std=c++17','-x','c++','-','-o',binary],check=True,text=True,input=r'''
#include "firmware/display.hpp"
#include <iostream>
int main(){
 for(int t=0;t<=1700;t++){
  for(auto p:wl::jump("0.571024",t,0xfedcba98u))
   std::cout << (p==2?'.':char('0'+(p-2)%10));
  std::cout << '\n';
 }
}''')
    expected = subprocess.check_output([binary],text=True).splitlines()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    p = browser.new_page(viewport={'width':1200,'height':830})
    errors = []
    p.on('pageerror',lambda e: errors.append(str(e)))
    html = Path(f'firmware/v{version}/index.html').resolve()
    p.route('http://127.0.0.1/',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=html.read_text()))
    p.goto('http://127.0.0.1/')
    assert p.evaluate('Array.from({length:1701},(_,i)=>frame("0.571024",i,0xfedcba98))') == expected
    for width in [1200,375,320]:
        p.set_viewport_size({'width':width,'height':830})
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    p.click('nav button')
    p.wait_for_selector('canvas[aria-label="0.571024"]',timeout=3500)
    p.check('#instant')
    p.fill('#target','0.000001')
    p.click('#save')
    p.reload()
    assert p.get_attribute('canvas','aria-label')=='0.000001'
    p.fill('#target','1.23')
    assert not p.evaluate('document.querySelector("form").checkValidity()')
    p.click('#random')
    assert p.evaluate('valid(target.value)')
    # Mock HTTP for the embedded build, no device or port required.
    p.route('http://127.0.0.1:8080/',lambda r:r.fulfill(content_type='text/html; charset=utf-8',
        body=html.read_text().replace('DEVICE=false','DEVICE=true')))
    p.route('http://127.0.0.1:8080/state',lambda r:r.fulfill(json=dict(target='0.571024',elapsed=1680,seed=4,light=75,mute=1)))
    p.route('http://127.0.0.1:8080/set',lambda r:r.fulfill(json=dict(target='1.048596',elapsed=1680,seed=5,light=75,mute=1)))
    p.goto('http://127.0.0.1:8080/')
    p.wait_for_selector('canvas[aria-label="0.571024"]')
    if version=="56":
        assert p.input_value("#light")=="75" and p.is_disabled("#light")
        assert "静音" in p.inner_text("#status")
    with p.expect_request('http://127.0.0.1:8080/set') as req:
        p.click('nav button:nth-child(2)')
    assert 'target=1.048596' in req.value.post_data and req.value.headers['x-worldline']==version
    p.wait_for_selector('canvas[aria-label="1.048596"]')
    assert not errors, errors
    browser.close()
print(version, 'OK')
