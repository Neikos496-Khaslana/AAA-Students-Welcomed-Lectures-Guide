# -*- coding: utf-8 -*-
# verify_ch.py — 动态断言：SIM 可交互、PQ 揭示、双视口控制台零错、深色对比
# 用法: python3 tools/verify_ch.py <chapter.html>（支持 Windows / macOS / Linux Chrome/Chromium + playwright）
import json, os, shutil, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

def find_chrome():
    for env_key in ('CHROME_PATH', 'CHROMIUM_PATH'):
        val = os.environ.get(env_key)
        if val and os.path.exists(val):
            return val
    for cmd in ('chromium', 'chromium-browser', 'google-chrome', 'chrome'):
        found = shutil.which(cmd)
        if found:
            return found
    for candidate in (
        r'C:\Program Files\Google\Chrome\Application\chrome.exe',
        r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
        '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        '/usr/bin/chromium',
        '/usr/bin/google-chrome',
    ):
        if os.path.exists(candidate):
            return candidate
    return None

def verify(path):
    url = Path(path).resolve().as_uri()
    results = {}
    chrome_path = find_chrome()
    launch_kwargs = {'headless': True}
    if chrome_path:
        launch_kwargs['executable_path'] = chrome_path
    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        for tag, w, h in [('desktop', 1440, 900), ('mobile', 390, 844)]:
            page = browser.new_page(viewport={'width': w, 'height': h})
            errs = []
            page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            page.on('pageerror', lambda e: errs.append(str(e)))
            page.goto(url)
            page.wait_for_load_state('networkidle')
            try:
                page.wait_for_selector('mjx-container', timeout=20000)
                page.wait_for_timeout(1500)
            except Exception:
                pass
            sim = page.query_selector('[data-sim] .sim-step')
            if sim:
                before = page.evaluate("() => { const r = document.querySelector('.sim-readout'); return r ? r.textContent : ''; }")
                sim.click()
                page.wait_for_timeout(300)
                after = page.evaluate("() => { const r = document.querySelector('.sim-readout'); return r ? r.textContent : ''; }")
                results['sim_readout_changes'] = (before != after)
            else:
                results['sim_readout_changes'] = None
            pq = page.query_selector('.pq-card[data-truth] .pq-opts button')
            if pq:
                pq.click()
                page.wait_for_timeout(300)
                results['pq_reveal'] = page.evaluate("() => !!document.querySelector('.pq-card .pq-reveal:not([hidden])')")
            else:
                results['pq_reveal'] = None
            results[tag + '_mjx'] = page.evaluate("() => document.querySelectorAll('mjx-container').length")
            results[tag + '_merror'] = page.evaluate("() => document.querySelectorAll('merror,[data-mjx-error]').length")
            results[tag + '_console_errors'] = len(errs)
            if tag == 'mobile':
                results['mobile_overflow'] = page.evaluate("() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")
            page.close()
        page = browser.new_page(viewport={'width': 1150, 'height': 900})
        page.goto(url)
        page.wait_for_timeout(1000)
        page.evaluate("() => document.documentElement.classList.add('aaa-dark')")
        page.wait_for_timeout(300)
        results['dark_body_bg'] = page.evaluate("() => getComputedStyle(document.body).backgroundColor")
        page.close()
        browser.close()
    ok = (results.get('sim_readout_changes') is not False and
          results.get('pq_reveal') is not False and
          results.get('desktop_merror', 0) == 0 and
          results.get('mobile_merror', 0) == 0 and
          results.get('desktop_console_errors', 1) == 0 and
          results.get('mobile_console_errors', 1) == 0 and
          results.get('mobile_overflow') is not True)
    print(json.dumps(results, ensure_ascii=False, indent=1))
    print('VERIFY', 'PASS' if ok else 'FAIL')
    return ok

if __name__ == '__main__':
    sys.exit(0 if verify(sys.argv[1]) else 1)
